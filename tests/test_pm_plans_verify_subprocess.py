from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import os
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import contextmanager
from unittest import mock
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts/pm-plans-verify.py"
SPEC = importlib.util.spec_from_file_location("pm_plans_verify", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
pm_plans_verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pm_plans_verify)
pm_tree_reads = sys.modules["pm_tree_reads"]
pm_shared_runs = sys.modules["pm_shared_runs"]
pm_validator_answers = sys.modules["pm_validator_answers"]
RUN_COST_FIELDS = pm_shared_runs.RUN_COST_FIELDS
RAW_CAPTURE_LINK = pm_tree_reads.RAW_CAPTURE_LINK


def setUpModule() -> None:
    without_a_landing = mock.patch.dict(os.environ)
    without_a_landing.start()
    unittest.addModuleCleanup(without_a_landing.stop)
    os.environ.pop(pm_shared_runs.SHARED_RUNS_DIR_ENV, None)


def write_stub_validator(path: Path, body: str) -> None:
    """Write an executable python stub the helper can invoke as a subprocess."""
    path.write_text("#!/usr/bin/env python3\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)


class RunValidatorSubprocessTests(unittest.TestCase):
    """Covers run_validator_subprocess + the gates routed through it (Task 5)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_normal_exit_returns_completed_process(self) -> None:
        stub = self.tmp / "ok_validator.py"
        write_stub_validator(stub, "import json,sys; json.dump({'status':'pass'}, sys.stdout)\n")
        proc, timeout_report = pm_plans_verify.run_validator_subprocess(
            "ok-check",
            [sys.executable, str(stub)],
            timeout_seconds=10,
        )
        self.assertIsNone(timeout_report)
        assert proc is not None
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout), {"status": "pass"})

    def test_timeout_returns_structured_failure(self) -> None:
        stub = self.tmp / "slow_validator.py"
        write_stub_validator(stub, "import time; time.sleep(30)\n")
        started = time.monotonic()
        proc, timeout_report = pm_plans_verify.run_validator_subprocess(
            "slow-check",
            [sys.executable, str(stub)],
            timeout_seconds=1,
        )
        elapsed = time.monotonic() - started
        self.assertIsNone(proc)
        assert timeout_report is not None
        self.assertEqual(timeout_report["status"], "fail")
        self.assertEqual(timeout_report["check"], "slow-check")
        failures = timeout_report["failures"]
        self.assertEqual(len(failures), 1)
        self.assertEqual(failures[0]["error"], "subprocess_timeout")
        self.assertEqual(failures[0]["timeout_seconds"], 1)
        # Must return promptly, not hang for the full 30s sleep.
        self.assertLess(elapsed, 8.0)

    def test_post_kill_cleanup_never_uses_blocking_pipe_reads(self) -> None:
        fake_proc = mock.Mock()
        fake_proc.pid = 1234
        fake_proc.returncode = None
        fake_proc.stdout = mock.Mock()
        fake_proc.stderr = mock.Mock()
        fake_proc.stdout.read.side_effect = AssertionError("stdout.read() must not be called")
        fake_proc.stderr.read.side_effect = AssertionError("stderr.read() must not be called")
        fake_proc.communicate.side_effect = [
            subprocess.TimeoutExpired(["validator"], 30),
            subprocess.TimeoutExpired(
                ["validator"],
                1,
                output=b"partial stdout",
                stderr=b"partial stderr",
            ),
        ]
        fake_proc.wait.return_value = -signal.SIGKILL

        with (
            mock.patch.object(pm_plans_verify.subprocess, "Popen", return_value=fake_proc),
            mock.patch.object(
                pm_plans_verify,
                "_terminate_process_group",
                return_value=(True, "os.killpg(1234, SIGKILL)"),
            ),
        ):
            proc, timeout_report = pm_plans_verify.run_validator_subprocess(
                "cleanup-check",
                ["validator"],
                timeout_seconds=30,
            )

        self.assertIsNone(proc)
        assert timeout_report is not None
        failure = timeout_report["failures"][0]
        self.assertEqual(failure["error"], "subprocess_timeout")
        self.assertEqual(failure["stdout_excerpt"], "partial stdout")
        self.assertEqual(failure["stderr_excerpt"], "partial stderr")
        fake_proc.communicate.assert_has_calls([mock.call(timeout=30), mock.call(timeout=1)])
        fake_proc.stdout.close.assert_called_once_with()
        fake_proc.stderr.close.assert_called_once_with()
        fake_proc.stdout.read.assert_not_called()
        fake_proc.stderr.read.assert_not_called()
        fake_proc.wait.assert_called_once_with(timeout=1)

    def test_process_group_killed_when_child_holds_pipe(self) -> None:
        # Parent stub spawns a grandchild that inherits stdout/stderr and sleeps. Without
        # process-group kill, the grandchild keeps the pipe open and communicate() hangs.
        stub = self.tmp / "spawner.py"
        grandchild = self.tmp / "grandchild.py"
        write_stub_validator(
            grandchild,
            "import time; time.sleep(60)\n",
        )
        # The stub prints its report, then forks a grandchild that outlives it holding stdout.
        write_stub_validator(
            stub,
            (
                "import json, os, sys\n"
                "json.dump({'status':'pass'}, sys.stdout); sys.stdout.flush()\n"
                f"os.spawnlp(os.P_NOWAIT, {sys.executable!r}, {sys.executable!r}, {str(grandchild)!r})\n"
                "import time; time.sleep(60)\n"
            ),
        )
        started = time.monotonic()
        # Identify grandchildren by snapshotting the stub's process group after spawn.
        proc, timeout_report = pm_plans_verify.run_validator_subprocess(
            "spawner-check",
            [sys.executable, str(stub)],
            timeout_seconds=2,
        )
        elapsed = time.monotonic() - started
        self.assertIsNone(proc)
        assert timeout_report is not None
        self.assertEqual(timeout_report["status"], "fail")
        failures = timeout_report["failures"]
        self.assertEqual(failures[0]["error"], "subprocess_timeout")
        # On POSIX the whole process group must be killed so the pipe is released.
        self.assertTrue(failures[0]["process_group_killed"])
        self.assertIn("killpg", failures[0]["kill_mechanism"])
        self.assertIn("SIGKILL", failures[0]["kill_mechanism"])
        # Helper must return within bound, proving the grandchild did not strand communicate().
        self.assertLess(elapsed, 8.0)
        # Best-effort: confirm no lingering python processes from this test group. We cannot
        # know the grandchild pid directly, so we rely on the bounded elapsed time above as
        # the structural proof that the process group was reaped.

    def test_wrapper_timeout_kills_the_nested_validator_in_its_process_group(self) -> None:
        nested = self.tmp / "nested.py"
        wrapper = self.tmp / "wrapper.py"
        nested_state = self.tmp / "nested_state.json"
        wrapper_state = self.tmp / "wrapper_state.json"
        socket_path = str(self.tmp / "nested.sock")
        write_stub_validator(
            nested,
            (
                "import json, os, socket\n"
                "from pathlib import Path\n"
                f"Path({str(nested_state)!r}).write_text("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()}), encoding='utf-8')\n"
                "with socket.socket(socket.AF_UNIX) as alive:\n"
                f"    alive.connect({socket_path!r})\n"
                "    alive.recv(1)\n"
            ),
        )
        write_stub_validator(
            wrapper,
            (
                "import importlib.util, json, os, sys\n"
                "from pathlib import Path\n"
                f"Path({str(wrapper_state)!r}).write_text("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()}), encoding='utf-8')\n"
                f"spec = importlib.util.spec_from_file_location('nested_pm_plans_verify', {str(MODULE_PATH)!r})\n"
                "module = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(module)\n"
                f"module.run_validator_subprocess('nested', [sys.executable, {str(nested)!r}], timeout_seconds=60)\n"
            ),
        )

        real_popen = subprocess.Popen
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(socket_path)
            listener.listen(1)
            listener.settimeout(15)

            def start_when_nested_is_ready(*args, **kwargs):
                proc = real_popen(*args, **kwargs)
                try:
                    connection, _ = listener.accept()
                except OSError:
                    pm_plans_verify._terminate_process_group(proc)
                    proc.communicate(timeout=3)
                    raise
                self.addCleanup(connection.close)
                connections.append(connection)
                return proc

            connections = []
            # Start the real communicate timeout after the nested validator has joined the group.
            with mock.patch.object(pm_plans_verify.subprocess, "Popen", start_when_nested_is_ready):
                proc, timeout_report = pm_plans_verify.run_validator_subprocess(
                    "aggregate-wrapper",
                    [sys.executable, str(wrapper)],
                    timeout_seconds=1,
                    aggregate_child=True,
                )

        self.assertIsNone(proc)
        assert timeout_report is not None
        self.assertEqual(timeout_report["failures"][0]["error"], "subprocess_timeout")
        self.assertTrue(timeout_report["failures"][0]["process_group_killed"])
        wrapper_process = json.loads(wrapper_state.read_text(encoding="utf-8"))
        nested_process = json.loads(nested_state.read_text(encoding="utf-8"))
        self.assertEqual(wrapper_process["pid"], wrapper_process["pgid"])
        self.assertEqual(nested_process["pgid"], wrapper_process["pgid"])

        connection, = connections
        connection.settimeout(3)
        # EOF observes exit even if the adopting process has yet to reap the child's PID.
        self.assertEqual(connection.recv(1), b"")

    def test_gui_asset_policy_gate_honors_timeout(self) -> None:
        """cmd_validate_gui_asset_policy must respect subcheck_timeout_seconds (regression)."""
        import argparse

        # With no validator override the gate runs the real scripts/pm-gui-asset-policy.py.
        # A normal run must still pass and not depend on a timeout; this asserts the gate
        # reads subcheck_timeout_seconds without crashing (previously it ignored it entirely).
        ns = argparse.Namespace(subcheck_timeout_seconds=120)
        report = pm_plans_verify.cmd_validate_gui_asset_policy(ns)
        self.assertEqual(report["check"], "validate-gui-asset-policy")
        self.assertIn(report["status"], {"pass", "fail"})


class ClassifyValidatorResultTests(unittest.TestCase):
    """Covers the signal-death / no-output classification (Task 4 + 1).

    A validator killed by a signal (e.g. -9 / OOM) must be reported as
    validator_killed_by_signal, NOT mislabeled as validator_output_not_json.
    """

    def _proc(self, returncode: int, stdout: str = "", stderr: str = ""):
        return subprocess.CompletedProcess(args=["x"], returncode=returncode, stdout=stdout, stderr=stderr)

    def test_signal_death_classified_explicitly(self) -> None:
        proc = self._proc(returncode=-9, stdout="", stderr="")
        report = pm_validator_answers.classify_validator_result(
            "validate-plan-migration", proc, extra_failure_fields={"run_dir": "Plans/x"}
        )
        assert report is not None
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["check"], "validate-plan-migration")
        failure = report["failures"][0]
        self.assertEqual(failure["error"], "validator_killed_by_signal")
        self.assertEqual(failure["signal"], 9)
        self.assertEqual(failure["signal_name"], "SIGKILL")
        self.assertEqual(failure["returncode"], -9)
        self.assertEqual(failure["likely_cause"], "external_oom_or_signal_kill")
        self.assertEqual(failure["run_dir"], "Plans/x")

    def test_a_signal_without_a_name_is_called_by_its_number(self) -> None:
        row, = pm_plans_verify.parse_validator_json("x-check", self._proc(returncode=-40))["failures"]
        self.assertEqual((row["signal"], row["signal_name"]), (40, "SIG40"))

    def test_no_output_classified_explicitly(self) -> None:
        proc = self._proc(returncode=0, stdout="   \n  ", stderr="boom")
        report = pm_validator_answers.classify_validator_result("x-check", proc)
        assert report is not None
        failure = report["failures"][0]
        self.assertEqual(failure["error"], "validator_no_output")
        self.assertEqual(failure["returncode"], 0)
        self.assertIn("boom", failure["stderr_excerpt"])

    def test_json_output_returns_none_for_caller_to_parse(self) -> None:
        proc = self._proc(returncode=0, stdout='{"status":"pass"}')
        self.assertIsNone(pm_validator_answers.classify_validator_result("x-check", proc))

    def test_parse_validator_json_handles_signal_death(self) -> None:
        proc = self._proc(returncode=-9, stdout="", stderr="")
        report = pm_plans_verify.parse_validator_json("x-check", proc)
        self.assertEqual(report["failures"][0]["error"], "validator_killed_by_signal")

    def test_parse_validator_json_keeps_genuine_parse_error_distinct(self) -> None:
        proc = self._proc(returncode=0, stdout="not json at all {")
        report = pm_plans_verify.parse_validator_json("x-check", proc)
        failure = report["failures"][0]
        self.assertEqual(failure["error"], "validator_output_not_json")
        self.assertIn("not json at all {", failure["stdout_excerpt"])


class AggregateSubcheckSubprocessTests(unittest.TestCase):
    """Covers run_named_check running every aggregate subcheck as a subprocess.

    Proves: a normal aggregate subcheck returns its report; a slow in-process-style
    check returns a structured subprocess_timeout (instead of hanging the aggregate);
    the report carries the exact subcheck name and bounded excerpts.
    """

    def test_run_named_check_normal_subprocess_return(self) -> None:
        """A bounded real custody subcheck returns a structured report.

        Repository-wide JSON scanning is an integration gate, not a stable
        unit-test workload: retained evidence can grow independently of this test.
        """
        import argparse

        ns = argparse.Namespace()
        started = time.monotonic()
        name, report = pm_plans_verify.run_named_check(
            "validate_forge_backup_acceptance",
            pm_plans_verify.cmd_validate_forge_backup_acceptance,
            ns,
            progress=False,
            timeout_seconds=120,
        )
        elapsed = time.monotonic() - started
        self.assertEqual(name, "validate_forge_backup_acceptance")
        self.assertEqual(report["check"], "validate-forge-backup-acceptance")
        self.assertIn(report["status"], {"pass", "fail"})
        # The subprocess route must not hang and must be bounded.
        self.assertLess(elapsed, 60.0)

    def test_run_named_check_slow_subprocess_returns_structured_timeout(self) -> None:
        """A slow aggregate subcheck returns subprocess_timeout, not a hang.

        json_syntax scans every JSON/JSONL file in the repo (~2s). With a 1s bound it
        must be killed via the process group and surface a structured subprocess_timeout
        with process_group_killed=True and the kill mechanism recorded.

        This is also the regression test for review B1: with a cache inherited from the
        environment the child answered from it in 0.26 s instead of scanning, and the
        test failed. The child must run, so it must take longer than the bound.
        """
        import argparse

        ns = argparse.Namespace()
        started = time.monotonic()
        name, report = pm_plans_verify.run_named_check(
            "json_syntax",
            pm_plans_verify.cmd_json_syntax,
            ns,
            progress=False,
            timeout_seconds=1,
        )
        elapsed = time.monotonic() - started
        self.assertEqual(report["check"], "json-syntax")
        self.assertEqual(report["status"], "fail")
        self.assertEqual(len(report["failures"]), 1)
        failure = report["failures"][0]
        self.assertEqual(failure["error"], "subprocess_timeout")
        self.assertEqual(failure["timeout_seconds"], 1)
        self.assertTrue(failure["process_group_killed"])
        self.assertIn("SIGKILL", failure["kill_mechanism"])
        # Bounded excerpts are present and are strings.
        self.assertIsInstance(failure["stdout_excerpt"], str)
        self.assertIsInstance(failure["stderr_excerpt"], str)
        # Must return promptly, proving the stuck child was reaped instead of hanging.
        self.assertLess(elapsed, 8.0)

    def test_a_sleeping_stub_subprocess_is_killed_at_its_bound(self) -> None:
        """The same process-group kill, with a child whose runtime cannot depend on the repo."""
        import argparse

        ns = argparse.Namespace()
        with tempfile.TemporaryDirectory() as scratch:
            stub = Path(scratch) / "slow_subcheck.py"
            write_stub_validator(stub, "import time; time.sleep(30)\n")
            started = time.monotonic()
            with mock.patch.object(pm_plans_verify.sys, "executable", str(stub)):
                name, report = pm_plans_verify.run_named_check(
                    "json_syntax",
                    pm_plans_verify.cmd_json_syntax,
                    ns,
                    progress=False,
                    timeout_seconds=1,
                )
        elapsed = time.monotonic() - started
        self.assertEqual(report["check"], "json-syntax")
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["failures"][0]["error"], "subprocess_timeout")
        self.assertTrue(report["failures"][0]["process_group_killed"])
        self.assertLess(elapsed, 8.0)

    def test_run_named_check_inprocess_allowlist_uses_alarm_backstop(self) -> None:
        """verify_spec_lock is allowlisted to run in-process but still has a SIGALRM bound.

        A cheap in-process check with a generous timeout returns normally; this confirms
        the in-process path (the only non-subprocess path) is the small allowlist.
        """
        import argparse

        ns = argparse.Namespace()
        name, report = pm_plans_verify.run_named_check(
            "verify_spec_lock",
            pm_plans_verify.cmd_verify_spec_lock,
            ns,
            progress=False,
            timeout_seconds=120,
        )
        self.assertEqual(name, "verify_spec_lock")
        # In-process checks keep the underscore name (not normalized to hyphen).
        self.assertEqual(report["check"], "verify-spec-lock")
        self.assertIn(report["status"], {"pass", "fail"})


class AggregateCommandMappingTests(unittest.TestCase):
    """Covers aggregate subcheck name -> standalone CLI command routing."""

    def _capture_aggregate_names(self, aggregate_func):
        import argparse

        captured: list[str] = []

        def fake_run_named_check(name, func, namespace, *, progress, timeout_seconds):
            captured.append(name)
            return name, {"check": name.replace("_", "-"), "status": "pass", "failures": []}

        args = argparse.Namespace(subcheck_timeout_seconds=17, quiet_progress=True)
        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=fake_run_named_check):
            report = aggregate_func(args)

        self.assertEqual(report["status"], "pass")
        self.assertGreater(len(captured), 0)
        return captured

    def test_run_gates_canonical_subchecks_map_to_registered_commands(self) -> None:
        names = self._capture_aggregate_names(pm_plans_verify.cmd_run_gates)

        for name in names:
            command_id = pm_plans_verify._aggregate_subcheck_command_id(name)
            self.assertIn(command_id, pm_plans_verify.COMMANDS, name)

    def test_audit_governance_alias_subchecks_map_to_registered_commands(self) -> None:
        names = self._capture_aggregate_names(pm_plans_verify.cmd_audit_governance)

        for name in names:
            command_id = pm_plans_verify._aggregate_subcheck_command_id(name)
            self.assertIn(command_id, pm_plans_verify.COMMANDS, name)

    def test_audit_governance_returns_compact_entry_for_every_subcheck(self) -> None:
        names = self._capture_aggregate_names(pm_plans_verify.cmd_audit_governance)

        import argparse

        def fake_run_named_check(name, func, namespace, *, progress, timeout_seconds):
            return name, {"check": name.replace("_", "-"), "status": "pass", "failures": []}

        args = argparse.Namespace(subcheck_timeout_seconds=17, quiet_progress=True)
        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=fake_run_named_check):
            report = pm_plans_verify.cmd_audit_governance(args)

        self.assertIn("plan_migration", names)
        for name in names:
            self.assertIn(name, report)
            self.assertEqual(
                report[name],
                {"status": "pass", "failures": 0, "failure_samples": []},
                name,
            )

    def test_a_report_in_the_wrong_form_is_a_finding_of_its_own_and_a_missing_list_stays_visible(self) -> None:
        def answer(document, returncode=0):
            return pm_plans_verify.parse_validator_json(
                "some-check", subprocess.CompletedProcess([], returncode, json.dumps(document), ""))

        for document in ([], None, "pass", 0, *({"status": "pass", "failures": wrong} for wrong in (None, "", "bad", {}, 0))):
            with self.subTest(document=document):
                finding, = answer(document)["failures"]
                self.assertEqual((finding["error"], finding["returncode"]), ("validator_output_contract_invalid", 0))
        for document, count, samples in (({"status": "pass", "failures": []}, 0, []), ({"status": "pass"}, 0, None),
                                         ({"status": "fail", "failures": ["a", "b"]}, 2, ["a", "b"])):
            with self.subTest(document=document):
                self.assertEqual(answer(document), document)
                self.assertEqual(pm_plans_verify.compact_gate_report(answer(document)),
                                 {"status": document["status"], "failures": count, "failure_samples": samples})
        cost = {"returncode": 0, "elapsed_seconds": 1.5, "cpu_seconds": 1.0, "peak_memory_mb": 40, "reused_run": False}
        self.assertEqual(pm_plans_verify.compact_gate_report({"status": "pass", "failures": [], "ids": 4, **cost}),
                         {"status": "pass", "failures": 0, "failure_samples": [], **cost})

    def test_what_the_program_adds_to_a_report_stands_before_the_cut_of_every_list(self) -> None:
        for count in (0, 1, 50, 60):
            rows = [f"finding {number}" for number in range(count)]
            with self.subTest(count=count):
                report = pm_plans_verify.parse_validator_json("some-check", subprocess.CompletedProcess(
                    [], 1, json.dumps({"status": "pass", "failures": rows}), ""))
                own, *others = report["failures"]
                self.assertEqual((own["error"], own["returncode"], own["report_says"], others, report["status"]),
                                 ("validator_failed_without_reported_failures", 1, '"pass" {}', rows, "fail"))

    def test_a_page_check_reports_the_exit_code_of_its_script_and_run_gates_passes_it_on(self) -> None:
        import argparse

        for returncode, status, failures in ((0, "pass", []), (1, "fail", ["a"]), (0, "fail", ["a"])):
            proc = subprocess.CompletedProcess([], returncode, json.dumps({"status": status, "failures": failures}), "")
            with (self.subTest(returncode=returncode, status=status),
                  mock.patch.object(pm_plans_verify, "run_validator_subprocess", return_value=(proc, None))):
                report = pm_plans_verify.cmd_validate_pm7_canon(argparse.Namespace(subcheck_timeout_seconds=600))
                self.assertEqual(report["returncode"], returncode)
                self.assertEqual(pm_plans_verify.compact_gate_report(report)["returncode"], returncode)

    def test_audit_governance_aliases_do_not_emit_invalid_choice_validator_no_output(self) -> None:
        import argparse

        names = self._capture_aggregate_names(pm_plans_verify.cmd_audit_governance)

        def fake_run_validator_subprocess(
            check_name, argv, *, timeout_seconds, extra_failure_fields=None, aggregate_child=False
        ):
            command_id = argv[2]
            if command_id not in pm_plans_verify.COMMANDS:
                return (
                    subprocess.CompletedProcess(
                        args=argv,
                        returncode=2,
                        stdout="",
                        stderr=f"argument command: invalid choice: {command_id!r}",
                    ),
                    None,
                )
            return (
                subprocess.CompletedProcess(
                    args=argv,
                    returncode=0,
                    stdout=json.dumps({"check": command_id, "status": "pass", "failures": []}),
                    stderr="",
                ),
                None,
            )

        with mock.patch.object(pm_plans_verify, "run_validator_subprocess", side_effect=fake_run_validator_subprocess):
            for name in names:
                if name in pm_plans_verify._INPROCESS_AGGREGATE_CHECKS:
                    continue
                _, report = pm_plans_verify.run_named_check(
                    name,
                    lambda ns: {"check": name, "status": "pass", "failures": []},
                    argparse.Namespace(),
                    progress=False,
                    timeout_seconds=17,
                )
                failures = report.get("failures", [])
                self.assertFalse(
                    any(
                        failure.get("error") == "validator_no_output"
                        and "invalid choice" in failure.get("stderr_excerpt", "")
                        for failure in failures
                    ),
                    name,
                )

    def test_aggregate_subcheck_cli_args_use_effective_timeout_for_empty_namespace(self) -> None:
        import argparse

        captured_argvs: list[list[str]] = []

        def fake_run_validator_subprocess(
            check_name, argv, *, timeout_seconds, extra_failure_fields=None, aggregate_child=False
        ):
            captured_argvs.append(argv)
            return (
                subprocess.CompletedProcess(
                    args=argv,
                    returncode=0,
                    stdout=json.dumps({"check": argv[2], "status": "pass", "failures": []}),
                    stderr="",
                ),
                None,
            )

        with mock.patch.object(pm_plans_verify, "run_validator_subprocess", side_effect=fake_run_validator_subprocess):
            for name in (
                "validate_plan_migration",
                "plan_migration",
                "validate_audit_closure",
                "audit_closure",
                "validate_audit_status_index",
                "audit_status_index",
                "validate_implementation_readiness",
                "implementation_readiness",
                "validate_gui_asset_policy",
                "gui_asset_policy",
                "check_shards",
                "shards",
                "validate_prd_planning_runtime_contracts",
                "prd_planning_runtime_contracts",
            ):
                pm_plans_verify.run_named_check(
                    name,
                    lambda ns: {"check": name, "status": "pass", "failures": []},
                    argparse.Namespace(),
                    progress=False,
                    timeout_seconds=17,
                )

        self.assertEqual(len(captured_argvs), 14)
        for argv in captured_argvs:
            timeout_flag_index = argv.index("--subcheck-timeout-seconds")
            self.assertEqual(argv[timeout_flag_index + 1], "17", argv)


if __name__ == "__main__":
    unittest.main()


class OneAfterTheOther:
    def __init__(self, **_how):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_raised):
        return None

    def submit(self, work, *given):
        from concurrent.futures import Future

        done = Future()
        done.set_result(work(*given))
        return done


class AggregateParallelismTests(unittest.TestCase):
    """--jobs: the same results in the same order, with the waiting overlapped."""

    def specs(self):
        import argparse

        return [
            ("first", None, argparse.Namespace()),
            ("second", None, argparse.Namespace()),
            ("third", None, argparse.Namespace()),
        ]

    def fake_runner(self, delays, active, peak):
        import threading

        lock = threading.Lock()

        def run(name, func, namespace, *, progress, timeout_seconds):
            with lock:
                active["now"] += 1
                peak["now"] = max(peak["now"], active["now"])
            try:
                time.sleep(delays[name])
                return name, {"check": name, "status": "pass", "failures": []}
            finally:
                with lock:
                    active["now"] -= 1

        return run

    def test_jobs_one_is_the_serial_loop(self):
        active, peak = {"now": 0}, {"now": 0}
        with mock.patch.object(
            pm_plans_verify,
            "run_named_check",
            side_effect=self.fake_runner({"first": 0.03, "second": 0.02, "third": 0.01}, active, peak),
        ):
            results = pm_plans_verify.run_aggregate_checks(
                self.specs(), progress=False, timeout_seconds=10, jobs=1)
        self.assertEqual([name for name, _ in results], ["first", "second", "third"])
        self.assertEqual(peak["now"], 1)

    def test_parallel_results_keep_the_spec_order(self):
        active, peak = {"now": 0}, {"now": 0}
        with mock.patch.object(
            pm_plans_verify,
            "run_named_check",
            side_effect=self.fake_runner({"first": 0.06, "second": 0.01, "third": 0.02}, active, peak),
        ):
            results = pm_plans_verify.run_aggregate_checks(
                self.specs(), progress=False, timeout_seconds=10, jobs=3)
        self.assertEqual([name for name, _ in results], ["first", "second", "third"])
        self.assertGreater(peak["now"], 1)

    def test_the_in_process_check_stays_on_the_main_thread(self):
        import threading

        seen = {}

        def run(name, func, namespace, *, progress, timeout_seconds):
            seen[name] = threading.current_thread().name
            return name, {"check": name, "status": "pass", "failures": []}

        specs = [("verify_spec_lock", None, None), ("other", None, None)]
        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=run):
            results = pm_plans_verify.run_aggregate_checks(
                specs, progress=False, timeout_seconds=10, jobs=2)
        self.assertEqual([name for name, _ in results], ["verify_spec_lock", "other"])
        self.assertEqual(seen["verify_spec_lock"], "MainThread")

    def test_the_longest_measured_validators_start_first(self):
        started = []

        def run(name, func, namespace, *, progress, timeout_seconds):
            started.append(name)
            time.sleep(0.05)
            return name, {"check": name, "status": "pass", "failures": []}

        names = ["validate_prd_planning_runtime_contracts", "lint_path_refs", "validate_implementation_readiness",
                 "a_validator_nobody_measured"]
        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=run):
            results = pm_plans_verify.run_aggregate_checks(
                [(name, None, None) for name in names], progress=False, timeout_seconds=10, jobs=2)
        self.assertEqual([name for name, _ in results], names)
        self.assertEqual(set(started[:2]), {"a_validator_nobody_measured", "validate_implementation_readiness"})

    def test_a_validator_measured_at_no_time_at_all_starts_last(self):
        started = []

        def run(name, func, namespace, *, progress, timeout_seconds):
            started.append(name)
            return name, {"check": name, "status": "pass", "failures": []}

        seconds = {"instant": 0.0, "brief": 0.5, "long": 9.0}
        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=run), \
                mock.patch.object(pm_plans_verify, "measured_cost", lambda name, field: seconds.get(name)), \
                mock.patch.object(pm_plans_verify, "ThreadPoolExecutor", OneAfterTheOther):
            pm_plans_verify.run_aggregate_checks(
                [(name, None, None) for name in ("instant", "brief", "unmeasured", "long")],
                progress=False, timeout_seconds=10, jobs=2)
        self.assertEqual(started, ["unmeasured", "long", "brief", "instant"])

    def test_a_timeout_report_passes_through_unchanged(self):
        timeout_report = {
            "check": "second",
            "status": "fail",
            "failures": [{"check": "second", "error": "subprocess_timeout", "timeout_seconds": 10}],
        }

        def run(name, func, namespace, *, progress, timeout_seconds):
            if name == "second":
                return name, timeout_report
            return name, {"check": name, "status": "pass", "failures": []}

        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=run):
            results = pm_plans_verify.run_aggregate_checks(
                self.specs(), progress=False, timeout_seconds=10, jobs=3)
        self.assertIs(results[1][1], timeout_report)

    def test_a_failure_is_not_hidden(self):
        def run(name, func, namespace, *, progress, timeout_seconds):
            if name == "second":
                raise RuntimeError("second could not be read")
            return name, {"check": name, "status": "pass", "failures": []}

        with mock.patch.object(pm_plans_verify, "run_named_check", side_effect=run):
            with self.assertRaises(RuntimeError) as raised:
                pm_plans_verify.run_aggregate_checks(
                    self.specs(), progress=False, timeout_seconds=10, jobs=3)
        self.assertEqual(str(raised.exception), "second could not be read")


class SharedValidatorCommandLinesTests(unittest.TestCase):
    def test_the_shared_validators_map_to_one_command_line_each(self):
        import argparse

        timeout_seconds = 1800
        namespace = argparse.Namespace(subcheck_timeout_seconds=timeout_seconds)

        def command_line(name):
            return (
                pm_plans_verify._aggregate_subcheck_command_id(name),
                tuple(pm_plans_verify._aggregate_subcheck_cli_args(
                    name, namespace, timeout_seconds=timeout_seconds)),
            )

        run_names = [name for name, _, _ in pm_plans_verify.run_gates_check_specs(timeout_seconds)]
        audit_names = [name for name, _, _ in pm_plans_verify.audit_governance_check_specs(timeout_seconds)]
        audit_lines = {command_line(name) for name in audit_names}
        shared = [name for name in run_names if command_line(name) in audit_lines]
        # verify_spec_lock is the one exception: run-gates runs it in-process, not as a command.
        self.assertIn("verify_spec_lock", shared)
        shared_commands = [name for name in shared if name != "verify_spec_lock"]
        self.assertEqual(len(shared_commands), 34)
        for name in shared_commands:
            self.assertIn(command_line(name), audit_lines)


COUNTING_VALIDATOR = """
import json, os, signal, sys, time
from pathlib import Path
starts = Path(os.environ["PROBE_STARTS"])
with starts.open("a") as handle:
    handle.write(sys.argv[2] + "\\n")
watched = Path("Plans/watched.txt")
seen = watched.read_text()
behavior = os.environ.get("PROBE_BEHAVIOR", "")
if behavior == "killed":
    os.kill(os.getpid(), signal.SIGKILL)
if behavior == "hangs":
    time.sleep(60)
if behavior == "edits_its_input":
    watched.write_text(seen + "+")
report = {"status": "fail", "failures": [{"error": "seen", "text": seen}], "generated_at_utc": str(time.time_ns())}
Path(sys.argv[sys.argv.index("--report") + 1]).write_text(json.dumps(report))
"""


class SharedRunsOfOneTree(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        folder = Path(self._tmp.name)
        self.tree = folder / "tree"
        (self.tree / "Plans").mkdir(parents=True)
        self.watched = self.tree / "Plans/watched.txt"
        self.watched.write_text("one", encoding="utf-8")
        self.runs = folder / "runs"
        self.runs.mkdir()
        self.starts = folder / "starts"
        self.starts.touch()
        stub = folder / "counting_validator.py"
        write_stub_validator(stub, COUNTING_VALIDATOR)
        for patch in (
            mock.patch.object(pm_plans_verify, "ROOT", self.tree),
            mock.patch.object(pm_plans_verify.sys, "executable", str(stub)),
            mock.patch.dict(os.environ, {
                "PM_LANDING_CHECK_SHARED_RUNS_DIR": str(self.runs), "PM_LANDING_READINESS_REPO": str(self.tree),
                "PM_LANDING_READINESS_SNAPSHOT": str(folder / "no-edition"), "PROBE_STARTS": str(self.starts)}),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def use(self, name="lint_path_refs", timeout_seconds=30):
        import argparse

        return pm_plans_verify.run_named_check(
            name, None, argparse.Namespace(), progress=False, timeout_seconds=timeout_seconds)[1]

    def started(self):
        return self.starts.read_text(encoding="utf-8").split()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.tree), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                       check=True, capture_output=True, stdin=subprocess.DEVNULL)


class OneRunServesEveryUseTests(SharedRunsOfOneTree):
    def test_two_uses_of_one_validator_start_it_once(self):
        first, second = self.use(), self.use()
        self.assertEqual(self.started(), ["lint-path-refs"])
        per_use = {"reused_run": None, "elapsed_ms": None}
        self.assertEqual({**first, **per_use}, {**second, **per_use})
        self.assertEqual((first["reused_run"], second["reused_run"]), (False, True))

    def test_two_uses_at_the_same_time_start_it_once(self):
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(4) as pool:
            reports = list(pool.map(lambda _index: self.use(), range(4)))
        self.assertEqual(self.started(), ["lint-path-refs"])
        self.assertEqual(len({report["generated_at_utc"] for report in reports}), 1)

    def test_the_audit_name_of_the_same_command_keeps_its_own_check_name(self):
        run_gates, audit = self.use("validate_auto_decisions"), self.use("auto_decisions")
        self.assertEqual(self.started(), ["validate-auto-decisions"])
        self.assertEqual((run_gates["check"], audit["check"]), ("validate-auto-decisions", "auto-decisions"))

    def test_an_input_changed_between_two_uses_is_read_again(self):
        old = self.watched.stat()
        first = self.use()
        for text in ("two", "one"):
            self.watched.write_text(text, encoding="utf-8")
            os.utime(self.watched, ns=(old.st_atime_ns, old.st_mtime_ns))
            self.assertEqual(self.use()["failures"], [{"error": "seen", "text": text}])
        self.assertEqual(first["failures"], [{"error": "seen", "text": "one"}])
        self.assertEqual(len(self.started()), 3)

    def test_a_link_that_leads_nowhere_is_not_a_link_to_an_empty_folder(self):
        folder = self.tree.parent / "elsewhere"
        (self.tree / "Plans/linked").symlink_to(folder, target_is_directory=True)
        self.use()
        folder.mkdir()
        self.use()
        self.assertEqual(len(self.started()), 2)
        self.assertTrue(self.use()["reused_run"])
        folder.rmdir()
        self.use()
        self.assertEqual(len(self.started()), 3)

    def test_a_link_to_an_empty_folder_that_stood_still_serves_every_use(self):
        folder = self.tree.parent / "elsewhere"
        folder.mkdir()
        (self.tree / "Plans/linked").symlink_to(folder, target_is_directory=True)
        self.use()
        self.assertTrue(self.use()["reused_run"])

    def test_a_file_added_or_removed_between_two_uses_starts_it_again(self):
        self.use()
        added = self.tree / "Plans/added.txt"
        added.touch()
        self.use()
        added.unlink()
        self.use()
        self.assertEqual(len(self.started()), 3)

    def commit(self, *args, at=None):
        dated = {} if at is None else {"GIT_COMMITTER_DATE": f"{at} +0000", "GIT_AUTHOR_DATE": f"{at} +0000"}
        with mock.patch.dict(os.environ, dated):
            self.git("commit", "-q", "--allow-empty", "-m", "one", *args)

    def used_once_in_a_repository(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "Plans/watched.txt")
        self.commit(at=1_700_000_000)
        self.git("worktree", "add", "-q", "-b", "other", str(self.tree.parent / "other"))
        self.use()
        self.use()
        self.assertEqual(len(self.started()), 1)

    def on_the_other_branch(self, action):
        tree, self.tree = self.tree, self.tree.parent / "other"
        try:
            action()
        finally:
            self.tree = tree

    def test_a_commit_or_ignore_rule_added_between_two_uses_starts_it_again(self):
        self.used_once_in_a_repository()
        self.commit()
        self.use()
        self.assertEqual(len(self.started()), 2)
        with (self.tree / ".git/info/exclude").open("a", encoding="utf-8") as ignored:
            ignored.write("Plans/watched.txt\n")
        self.use()
        self.assertEqual(len(self.started()), 3)

    def test_a_file_staged_before_the_first_commit_starts_it_again(self):
        self.git("init", "-q", "-b", "main")
        self.use()
        self.use()
        self.assertEqual(len(self.started()), 1)
        self.git("add", "Plans/watched.txt")
        self.git("rm", "-q", "--cached", "Plans/watched.txt")
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_an_older_commit_that_arrives_after_the_run_started_starts_it_again(self):
        self.used_once_in_a_repository()
        self.on_the_other_branch(lambda: self.commit(at=1_700_000_500))
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_an_older_commit_that_arrives_in_a_pack_starts_it_again(self):
        self.used_once_in_a_repository()
        self.on_the_other_branch(lambda: (self.commit(at=1_700_000_500), self.git("repack", "-adq")))
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_a_commit_dated_ahead_that_arrives_after_the_run_started_starts_it_again(self):
        self.used_once_in_a_repository()
        self.on_the_other_branch(lambda: self.commit(at=int(time.time()) + 3600))
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_a_file_or_folder_object_that_arrives_after_the_run_started_starts_it_again(self):
        self.used_once_in_a_repository()
        arriving = self.tree.parent / "arriving.txt"
        arriving.write_text("new bytes", encoding="utf-8")
        for expected, store in enumerate((lambda: self.git("hash-object", "-w", str(arriving)),
                                          lambda: self.on_the_other_branch(self.write_the_index_as_a_folder)), 2):
            store()
            self.use()
            self.use()
            self.assertEqual(len(self.started()), expected)

    def write_the_index_as_a_folder(self):
        (self.tree / "Plans/more.txt").write_text("more", encoding="utf-8")
        self.git("add", "Plans/more.txt")
        self.git("write-tree")

    def test_the_same_objects_in_a_repository_nobody_wrote_to_are_no_reason_to_start_it_again(self):
        self.used_once_in_a_repository()
        self.on_the_other_branch(lambda: self.git("status"))
        self.use()
        self.assertEqual(len(self.started()), 1)

    def borrow_objects_from(self, name, listed):
        lender = self.tree.parent / name
        subprocess.run(["git", "init", "-q", str(lender)], check=True, stdin=subprocess.DEVNULL)
        (self.tree / ".git/objects/info/alternates").write_text(listed.format(lender / ".git/objects"), encoding="utf-8")
        return lender

    def arrives_in(self, lender):
        arriving = lender / "arriving.txt"
        arriving.write_text("lent bytes", encoding="utf-8")
        subprocess.run(["git", "-C", str(lender), "hash-object", "-w", "arriving.txt"], check=True,
                       capture_output=True, stdin=subprocess.DEVNULL)

    def test_an_object_that_arrives_in_a_borrowed_store_starts_it_again(self):
        for name, listed in (("plain", "{}\n"), ("with a blank line", "\n{}\n\n"), ("with a comment", "# lent\n{}\n")):
            with self.subTest(name):
                self.setUp()
                self.git("init", "-q", "-b", "main")
                lender = self.borrow_objects_from("lender", listed)
                self.use()
                self.use()
                self.assertEqual(len(self.started()), 1)
                self.arrives_in(lender)
                self.use()
                self.assertEqual(len(self.started()), 2)

    def test_an_object_that_arrives_in_a_store_the_environment_lends_starts_it_again(self):
        self.git("init", "-q", "-b", "main")
        lender = self.tree.parent / "lender"
        subprocess.run(["git", "init", "-q", str(lender)], check=True, stdin=subprocess.DEVNULL)
        with mock.patch.dict(os.environ, {"GIT_ALTERNATE_OBJECT_DIRECTORIES": str(lender / ".git/objects")}):
            self.use()
            self.use()
            self.assertEqual(len(self.started()), 1)
            self.arrives_in(lender)
            self.use()
        self.assertEqual(len(self.started()), 2)

    def test_a_commit_removed_after_the_run_started_starts_it_again(self):
        self.used_once_in_a_repository()
        objects = self.tree / ".git/objects"
        next(path for path in objects.glob("[0-9a-f][0-9a-f]/*")).unlink()
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_a_file_or_folder_that_vanishes_while_the_tree_is_read_is_no_error(self):
        tree = pm_tree_reads.Reach(self.tree)
        (self.tree / "Plans/folder").mkdir()
        listdir = os.listdir

        def listed_with_what_just_vanished(folder):
            return [*listdir(folder), "vanished.txt"] if Path(folder).name == "Plans" else listdir(folder)

        with mock.patch.object(os, "listdir", listed_with_what_just_vanished):
            during = pm_tree_reads.tree_inputs(tree)
        self.assertFalse(pm_tree_reads.tree_unchanged(during, tree))
        self.assertTrue(pm_tree_reads.tree_unchanged(pm_tree_reads.tree_inputs(tree), tree))

    def link(self, at):
        behind = self.tree.parent / "behind"
        (behind / "deeper").mkdir(parents=True)
        (behind / "deeper/row.json").write_text("{}", encoding="utf-8")
        linked = self.tree / at
        linked.parent.mkdir(parents=True, exist_ok=True)
        linked.symlink_to(behind, target_is_directory=True)
        return behind / "deeper/row.json"

    def test_a_file_changed_behind_a_linked_folder_starts_it_again(self):
        for at in ("Plans/linked", pm_plans_verify.AUDIT_REL, f"{pm_plans_verify.AUDIT_REL}/adjudication"):
            with self.subTest(at):
                self.setUp()
                row = self.link(at)
                self.use()
                self.use()
                self.assertEqual(len(self.started()), 1)
                row.write_text("[]", encoding="utf-8")
                self.use()
                self.assertEqual(len(self.started()), 2)

    def test_a_file_changed_behind_a_link_inside_a_linked_folder_starts_it_again(self):
        row = self.link("Plans/linked")
        beyond = self.tree.parent / "beyond"
        beyond.mkdir()
        (beyond / "far.json").write_text("{}", encoding="utf-8")
        (row.parent / "onward").symlink_to(beyond, target_is_directory=True)
        self.use()
        self.use()
        self.assertEqual(len(self.started()), 1)
        (beyond / "far.json").write_text("[]", encoding="utf-8")
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_links_that_lead_back_or_nowhere_end_the_walk(self):
        row = self.link("Plans/linked")
        (row.parent / "back").symlink_to(self.tree, target_is_directory=True)
        (self.tree / "Plans/itself").symlink_to("itself")
        (self.tree / "Plans/nowhere").symlink_to("missing")
        self.use()
        self.use()
        self.assertEqual(len(self.started()), 1)
        row.write_text("[]", encoding="utf-8")
        self.use()
        self.assertEqual(len(self.started()), 2)

    def test_the_validator_that_reads_the_raw_captures_serves_every_use_too(self):
        self.link(RAW_CAPTURE_LINK)
        self.use("json_syntax")
        self.use("json_syntax")
        self.assertEqual(self.started(), ["json-syntax"])

    def test_the_base_moved_between_two_uses_starts_it_again(self):
        self.used_once_in_a_repository()
        self.commit()
        self.git("branch", "base", "HEAD~1")
        with mock.patch.dict(os.environ, {"PM_LANDING_CHECK_BASE": "base"}):
            self.use()
            self.use()
            self.assertEqual(len(self.started()), 2)
            self.git("branch", "-f", "base", "HEAD")
            self.use()
            self.assertEqual(len(self.started()), 3)

    def test_another_branch_moved_between_two_uses_is_no_reason_to_start_it_again(self):
        self.used_once_in_a_repository()
        self.commit()
        self.git("branch", "elsewhere", "HEAD~1")
        self.git("branch", "base", "HEAD~1")
        with mock.patch.dict(os.environ, {"PM_LANDING_CHECK_BASE": "base"}):
            self.use()
            self.assertEqual(len(self.started()), 2)
            self.git("branch", "-f", "elsewhere", "HEAD")
            self.use()
        self.assertEqual(len(self.started()), 2)

    def test_an_input_changed_while_the_validator_ran_is_read_again(self):
        with mock.patch.dict(os.environ, {"PROBE_BEHAVIOR": "edits_its_input"}):
            seen = [self.use()["failures"][0]["text"] for _use in range(3)]
        self.assertEqual(seen, ["one", "one+", "one++"])

    def test_a_validator_killed_by_a_signal_is_started_again(self):
        with mock.patch.dict(os.environ, {"PROBE_BEHAVIOR": "killed"}):
            reports = [self.use(), self.use()]
        self.assertEqual([report["failures"][0]["error"] for report in reports], ["validator_killed_by_signal"] * 2)
        self.assertEqual(len(self.started()), 2)

    def test_a_validator_that_ran_out_of_time_is_started_again(self):
        with mock.patch.dict(os.environ, {"PROBE_BEHAVIOR": "hangs"}):
            reports = [self.use(timeout_seconds=1), self.use(timeout_seconds=1)]
        self.assertEqual([report["failures"][0]["error"] for report in reports], ["subprocess_timeout"] * 2)
        self.assertEqual(len(self.started()), 2)

    def the_kept_run(self):
        return next(path for path in self.runs.iterdir() if path.suffix == ".json")

    def test_a_kept_run_that_cannot_be_read_counts_as_not_there(self):
        self.use()
        whole = self.the_kept_run().read_text(encoding="utf-8")
        parts = json.loads(whole)
        unreadable = [whole[:len(whole) // 2], "", "{}", "[]", *(
            json.dumps({**parts, "inputs": {name: said for name, said in parts["inputs"].items() if name != lost}})
            for lost in parts["inputs"]), json.dumps({"inputs": parts["inputs"]}), *(
            json.dumps({**parts, "inputs": {**parts["inputs"], name: other}})
            for name, said in parts["inputs"].items() for other in (None, 1, "", [], {}) if type(other) is not type(said)),
            *(json.dumps({**parts, "report": other}) for other in (None, 1, "", [], {})),
            *(json.dumps({**parts, "inputs": other}) for other in (None, 1, "", [], {}))]
        for number, text in enumerate(unreadable, 2):
            with self.subTest(text=text[:40]):
                self.the_kept_run().write_text(text, encoding="utf-8")
                self.assertEqual(self.use()["failures"], [{"error": "seen", "text": "one"}])
                self.assertEqual(len(self.started()), number)
        self.assertTrue(self.use()["reused_run"])

    def test_a_writer_killed_in_the_middle_leaves_no_half_run(self):
        self.use()
        before = self.the_kept_run().read_text(encoding="utf-8")
        self.watched.write_text("two", encoding="utf-8")
        write_text = Path.write_text

        def killed_in_the_middle(path, text, **how):
            write_text(path, text[:len(text) // 2], **how)
            raise KeyboardInterrupt

        with mock.patch.object(Path, "write_text", killed_in_the_middle), self.assertRaises(KeyboardInterrupt):
            self.use()
        self.assertEqual(self.the_kept_run().read_text(encoding="utf-8"), before)
        self.assertEqual(self.use()["failures"], [{"error": "seen", "text": "two"}])

    def shared_in_a_landing_of(self, tree, snapshot):
        tree.mkdir(exist_ok=True)
        env = {"PM_LANDING_CHECK_SHARED_RUNS_DIR": str(self.runs), "PM_LANDING_READINESS_REPO": str(tree),
               "PM_LANDING_READINESS_SNAPSHOT": str(snapshot)}
        return pm_plans_verify.SharedRuns.from_environment(tree, env), env

    def answers(self, shared, env, command=("lint-path-refs",)):
        ran = []

        def run(about_to_start):
            about_to_start()
            ran.append(True)
            return {"status": "pass", "failures": []}

        shared.report(list(command), env, run)
        return bool(ran)

    def test_a_folder_or_file_named_on_the_command_line_is_read_wherever_it_is(self):
        landing = self.shared_in_a_landing_of(self.tree.parent / "landed", self.tree.parent / "none")
        (self.tree.parent / "run/deeper").mkdir(parents=True)
        report = self.tree.parent / "run/deeper/report.json"
        for named in (str(self.tree.parent / "run"), "../run", str(report)):
            with self.subTest(named=named):
                report.write_text("{}", encoding="utf-8")
                command = ("validate-plan-migration", "--run-dir", named)
                self.assertEqual([self.answers(*landing, command) for _use in range(2)], [True, False])
                report.write_text("[1]", encoding="utf-8")
                self.assertEqual([self.answers(*landing, command) for _use in range(2)], [True, False])

    def test_two_landings_do_not_answer_for_each_other(self):
        landings = [self.shared_in_a_landing_of(self.tree.parent / name, self.tree.parent / "none")
                    for name in ("first", "second")]
        self.assertEqual([self.answers(*landing) for landing in (*landings, landings[0])], [True, True, False])

    def test_the_snapshot_and_the_edition_in_the_tree_are_both_read(self):
        landed, snapshot = self.tree.parent / "landed", self.tree.parent / "snapshot"
        landing = self.shared_in_a_landing_of(landed, snapshot)
        for folder in (snapshot, landed / pm_plans_verify.AUDIT_REL):
            folder.mkdir(parents=True)
            (folder / "row.json").write_text("{}", encoding="utf-8")
            self.assertEqual([self.answers(*landing), self.answers(*landing)], [True, False])
            with (folder / "row.json").open("a", encoding="utf-8") as row:
                row.write(" ")
            self.assertEqual([self.answers(*landing), self.answers(*landing)], [True, False])

    def test_a_tree_the_landing_does_not_check_starts_every_validator(self):
        with mock.patch.dict(os.environ, {"PM_LANDING_READINESS_REPO": str(self.tree.parent / "landed")}):
            self.use()
            self.use()
        self.assertEqual(len(self.started()), 2)

    def test_another_command_or_environment_has_its_own_run(self):
        self.use()
        self.use("lint_contractrefs")
        with mock.patch.dict(os.environ, {"PM_ANOTHER_INPUT": "1"}):
            self.use()
        self.assertEqual(self.started(), ["lint-path-refs", "lint-contractrefs", "lint-path-refs"])

    def test_a_verifier_used_alone_starts_every_validator(self):
        del os.environ["PM_LANDING_CHECK_SHARED_RUNS_DIR"]
        self.use()
        self.use()
        self.assertEqual(len(self.started()), 2)


STARTS = {"run_validator_subprocess", "Popen", "run", "check_output"}


def places_that_read_an_answer(source):
    places = set()
    for function in ast.walk(ast.parse(source)):
        if not isinstance(function, ast.FunctionDef):
            continue
        calls = [call for call in ast.walk(function) if isinstance(call, ast.Call)]
        named = [(getattr(call.func, "attr", getattr(call.func, "id", "")), call) for call in calls]
        text = ast.unparse(function)
        starts_a_script = any(name in STARTS for name, _call in named) and "sys.executable" in text
        for name, call in named:
            reads_what_a_program_printed = ".stdout" in ast.unparse(call) and "['git', " not in text
            if name in {"loads", "load", "load_json"} and (starts_a_script or reads_what_a_program_printed):
                places.add(function.name)
    return places


def functions_behind(command, seen):
    codes, names = [command.__code__], set()
    while codes:
        code = codes.pop()
        names.update(code.co_names)
        codes.extend(part for part in code.co_consts if hasattr(part, "co_names"))
    for name in names - seen:
        seen.add(name)
        used = vars(pm_plans_verify).get(name)
        if hasattr(used, "__code__"):
            functions_behind(used, seen)
    return seen


class ARedCheckWithoutFindingsTests(unittest.TestCase):
    ERROR = "validator_failed_without_reported_failures"
    RED = ((1, {"status": "fail"}), (1, {"status": "fail", "failures": []}), (0, {"status": "fail", "failures": []}),
           (0, {}), (0, {"status": "skipped"}), (1, {"status": "pass"}), (1, {"status": "pass", "failures": []}))
    WRONG_FORM = (*((code, {"status": status, "failures": wrong, "errors": wrong})
                    for code in (0, 1) for status in ("pass", "fail") for wrong in (123, "bad", {"a": 1}, None)),
                  (0, []), (1, []), (0, None), (1, "pass"))
    AGGREGATES = ((pm_plans_verify.cmd_run_gates, pm_plans_verify.run_gates_check_specs),
                  (pm_plans_verify.cmd_audit_governance, pm_plans_verify.audit_governance_check_specs))
    REPORTS_TO_A_FILE = "--report"

    def aggregate(self, command, answer):
        arguments = argparse.Namespace(subcheck_timeout_seconds=17, quiet_progress=True, jobs=1)
        answers, _scripts = self.script_answers(int(answer.get("status") != "pass"), json.dumps(answer))
        with answers, mock.patch.object(pm_plans_verify, "cmd_verify_spec_lock", side_effect=lambda _arguments: dict(answer)):
            return command(arguments)

    def script_answers(self, returncode, text):
        scripts = []

        def run(_name, argv, **_how):
            scripts.append(next(Path(part).name for part in argv[1:] if part.endswith(".py")))
            printed = text
            if self.REPORTS_TO_A_FILE in argv:
                Path(argv[argv.index(self.REPORTS_TO_A_FILE) + 1]).write_text(text, encoding="utf-8")
                printed = "checked\n"
            return subprocess.CompletedProcess(argv, returncode, printed, "its last words"), None

        return mock.patch.object(pm_plans_verify, "run_validator_subprocess", side_effect=run), scripts

    def commands_that_read_a_script(self):
        return {name: (command, namespace) for name, command, namespace in pm_plans_verify.run_gates_check_specs(17)
                if "run_validator_subprocess" in functions_behind(command, set())}

    def answered(self, command, namespace, returncode, text):
        answers, scripts = self.script_answers(returncode, text)
        with answers:
            report = command(argparse.Namespace(**vars(namespace)))
        script, = scripts
        self.assertTrue(Path(ROOT, "scripts", script).is_file(), script)
        return report, f"scripts/{script}"

    def parsed(self, document, returncode=1, **how):
        return pm_plans_verify.parse_validator_json(
            "some-check", subprocess.CompletedProcess([], returncode, json.dumps(document), ""),
            extra_failure_fields={"path": "scripts/some-check.py"}, **how)

    def finding(self, document, returncode=1, **how):
        row, = self.parsed(document, returncode, **how)["failures"]
        return row

    def test_every_check_of_both_programs_gets_one_finding_that_is_counted_and_names_this_program(self):
        for command, specs in self.AGGREGATES:
            names = [name for name, _command, _namespace in specs(17)]
            for _code, answer in self.RED[:5]:
                with self.subTest(command=command.__name__, answer=answer):
                    report = self.aggregate(command, answer)
                    self.assertEqual([block["check"] for block in report["failures"]], names)
                    self.assertEqual(
                        {tuple((row["error"], row["path"], row["command_id"]) for row in block["failures"])
                         for block in report["failures"]},
                        {((self.ERROR, "scripts/pm-plans-verify.py", pm_plans_verify._aggregate_subcheck_command_id(name)),)
                         for name in names})
                    entries = report.get("checks", report)
                    self.assertEqual({entries[name]["failures"] for name in names}, {1})

    def test_a_green_check_without_a_list_and_a_red_one_with_findings_stay_as_they_are(self):
        for answer, rows in (({"status": "pass"}, None), ({"status": "pass", "failures": []}, None),
                             ({"status": "fail", "failures": ["a", {"error": "b"}]}, ["a", {"error": "b"}])):
            for command, _specs in self.AGGREGATES:
                with self.subTest(command=command.__name__, answer=answer):
                    report = self.aggregate(command, answer)
                    self.assertEqual(report["status"], answer["status"])
                    self.assertTrue(all(block["failures"] == rows for block in report["failures"]))
                    self.assertEqual(bool(report["failures"]), rows is not None)
            self.assertEqual(self.parsed(answer, returncode=int(rows is not None)), answer)

    def test_every_command_that_starts_a_script_is_found_also_behind_a_helper(self):
        commands = self.commands_that_read_a_script()
        self.assertGreater(len(commands), 20)
        self.assertLess({"validate_pm7_canon", "check_shards", "validate_touch_closure"}, set(commands))
        for name, command, _namespace in pm_plans_verify.run_gates_check_specs(17):
            if name not in commands:
                self.assertNotIn("executable", functions_behind(command, set()), name)

    def test_every_command_that_reads_a_script_names_the_script_and_its_exit_code(self):
        for name, (command, namespace) in self.commands_that_read_a_script().items():
            for returncode, document in self.RED:
                with self.subTest(name, returncode=returncode, document=document):
                    report, script = self.answered(command, namespace, returncode, json.dumps(document))
                    self.assertNotEqual(report.get("status"), "pass")
                    row = next(row for row in report["failures"] if row["error"] == self.ERROR)
                    self.assertEqual((row["path"], row["returncode"]), (script, returncode))
                    self.assertIn("report_says", row)

    def test_every_command_hands_on_a_script_that_ran_out_of_time_and_names_it(self):
        late = {"status": "fail", "failures": [{"error": "subprocess_timeout"}]}
        for name, (command, namespace) in self.commands_that_read_a_script().items():
            with (self.subTest(name),
                  mock.patch.object(pm_plans_verify, "run_validator_subprocess", return_value=(None, late)) as started):
                self.assertIs(command(argparse.Namespace(**{**vars(namespace), "subcheck_timeout_seconds": 17})), late)
                (_name, argv), how = started.call_args
                script = next(Path(part).name for part in argv[1:] if part.endswith(".py"))
                self.assertEqual(how["extra_failure_fields"]["path"], f"scripts/{script}")
                self.assertEqual(how["timeout_seconds"], 300 if name == "validate_pm7_gui_fixtures" else 17)

    def test_every_command_calls_a_killed_silent_or_malformed_script_by_its_own_name(self):
        killed = [("validator_killed_by_signal", -9, text) for text in ("", '{"status": "pass", "valid": true, "failures": []}')]
        silent = [("validator_no_output", code, " \n") for code in (0, 1)]
        no_json = [("validator_output_not_json", code, text) for code in (0, 1) for text in ('{"status": "pass", "fail', "[" * 200_000)]
        wrong = [("validator_output_contract_invalid", code, json.dumps(document)) for code, document in self.WRONG_FORM]
        for name, (command, namespace) in self.commands_that_read_a_script().items():
            for error, returncode, text in (*killed, *silent, *no_json, *wrong):
                if error == "validator_no_output" and name == "check_shards":
                    error = "validator_output_not_json"
                with self.subTest(name, returncode=returncode, text=text[:90]):
                    report, script = self.answered(command, namespace, returncode, text)
                    self.assertEqual(report["status"], "fail")
                    row, = report["failures"]
                    self.assertEqual((row["error"], row["path"], row["returncode"]), (error, script, returncode))

    def test_no_answer_is_read_beside_the_one_door(self):
        for program, places in (("pm-plans-verify.py", set()), ("pm-landing-check.py", set()), ("pm_validator_answers.py", {"read_answer"})):
            with self.subTest(program):
                self.assertEqual(places_that_read_an_answer(Path(ROOT, "scripts", program).read_text(encoding="utf-8")), places)

    def test_an_answer_read_beside_the_door_is_found_in_every_way_it_can_be_written(self):
        start = "    proc, late = run_validator_subprocess('x', [sys.executable, 'scripts/x.py'], timeout_seconds=1)\n"
        for body in (start + "    return json.loads(proc.stdout)", start + "    return load_json(report_file)",
                     start + "    text = proc.stdout\n    return json.loads(text)",
                     start + "    return json.load(open('report.json'))",
                     "    proc = subprocess.run([sys.executable, 'scripts/x.py'], capture_output=True)\n    return json.loads(proc.stdout)",
                     "    return json.loads(finished.stdout or '{}')"):
            with self.subTest(body):
                self.assertEqual(places_that_read_an_answer(f"def cmd_new(finished):\n{body}\n"), {"cmd_new"})
        for body in (start + "    return parse_validator_json('x', proc)",
                     "    shown = subprocess.run(['git', 'show', 'HEAD:a.json'], capture_output=True)\n    return json.loads(shown.stdout)"):
            self.assertEqual(places_that_read_an_answer(f"def cmd_new():\n{body}\n"), set())

    def test_the_finding_says_what_the_report_says_without_the_parts_that_passed(self):
        broken = {"name": "links", "status": "fail", "detail": ["family a is gone"]}
        for document, said in (
            ({"checks": [{"name": "ids", "status": "pass"}, broken], "schema_ref": "Plans/a.json"},
             '"fail" {"checks":[{"detail":["family a is gone"],"name":"links","status":"fail"}],"schema_ref":"Plans/a.json"}'),
            ({"unexpected_error": "KeyError('id')"}, '"fail" {"unexpected_error":"KeyError(\'id\')"}'),
            ({"ids": ["a", 1]}, '"fail" {"ids":["a",1]}'),
        ):
            with self.subTest(document=document):
                row = self.finding({"status": "fail", **document})
                self.assertEqual(row, {"error": self.ERROR, "path": "scripts/some-check.py", "returncode": 1,
                                       "report_says": said, "report_digest": row["report_digest"]})
                self.assertRegex(row["report_digest"], "^[0-9a-f]{12}$")
        self.assertEqual(self.finding({"schema_id": "pm.some.v1", "check": "some-check", "status": "fail", "failures": []})["report_says"],
                         '"fail" {}')
        self.assertNotIn("returncode", pm_plans_verify.with_a_finding_for_red({"status": "fail"})["failures"][0])

    def test_a_report_says_what_it_is_and_when_it_was_made(self):
        before = pm_validator_answers.utc_now()
        report = pm_plans_verify.report_status("some-check", ["a"], count=4)
        self.assertRegex(before, r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertLessEqual(before, report.pop("generated_at_utc"))
        self.assertEqual(report, {"schema_id": "pm.plans_verify.report.v1", "check": "some-check", "status": "fail", "failures": ["a"], "count": 4})

    def test_two_runs_of_one_fault_are_compared_without_what_every_run_measures_anew(self):
        kinds = (None, "<null>"), (True, "<bool>"), (4, "<number>"), (4.5, "<number>"), ("a", "<string>"), ([1], "<list>"), ({"a": 1}, "<object>")
        for value, kind in kinds:
            for field in ("actual", "expected", "actual_count", "expected_count"):
                with self.subTest(field, value=value):
                    self.assertEqual(pm_validator_answers.scrub({field: value}, ROOT), {field: kind})
                    said = value if isinstance(value, (str, list, dict)) else kind
                    self.assertEqual(pm_validator_answers.scrub({field: value}, ROOT, keep_said_values=True), {field: said})
        for nested in ([{"actual": "a"}], {"row": {"actual": "a"}}):
            self.assertEqual(pm_validator_answers.scrub(nested, ROOT, keep_said_values=True), nested)
        measured = dict.fromkeys(("generated_at_utc", "read_at_utc", "timestamp", "duration_seconds", "elapsed_ms", *RUN_COST_FIELDS), 4)
        self.assertEqual(pm_validator_answers.scrub({**measured, "count": 4, "nested": [measured]}, ROOT), {"count": 4, "nested": [{}]})

    def test_a_moment_is_a_moment_in_every_way_it_is_written(self):
        for moment in ("2026-12-25T20:00:00Z", "2026-12-25 20:00:00", "2026-12-25T20:00:00.123456+00:00", "2026-12-25T20:00:00-0500",
                       "2026-12-25T20:00:00.1", "2026-12-25T20:00:00+05:30"):
            self.assertEqual(pm_validator_answers.scrub(f"seen {moment}, once", ROOT), "seen <time>, once")
        for other in ("2026-12-25", "20:00:00", "2026-12-25T20:00"):
            self.assertEqual(pm_validator_answers.scrub(other, ROOT), other)

    def test_an_aggregate_that_measures_other_costs_says_the_same(self):
        def said(cost, **changed):
            entry = {"status": "fail", "failures": 1, "returncode": 1, **dict.fromkeys(RUN_COST_FIELDS, cost), **changed}
            passed = {"status": "pass", "failures": 0, "failure_samples": [], "words": cost, **dict.fromkeys(RUN_COST_FIELDS, cost)}
            return [self.finding({"status": "fail", "failures": [], **where, "elapsed_ms": cost})
                    for where in ({"checks": {"links": entry, "ids": passed}}, {"links": entry, "ids": passed})]
        self.assertEqual(said(1), said(2.5))
        self.assertEqual([row["report_says"] for row in said(1)],
                         ['"fail" {"checks":{"links":{"failures":1,"returncode":1,"status":"fail"}}}',
                          '"fail" {"links":{"failures":1,"returncode":1,"status":"fail"}}'])
        for one, other in zip(said(1), said(1, failures=2)):
            self.assertNotEqual(one["report_digest"], other["report_digest"])

    def test_another_fault_is_another_finding(self):
        long = "the same first words " * 40
        reports = [(1, {"status": "fail", "why": why}) for why in ("one", "two", long + "one", long + "two")]
        reports += [(1, {"status": status, "why": "one"}) for status in (None, "error", "pass")]
        reports += [(1, {"status": "fail", "found": [{"name": "a", "status": "fail"}]}), (1, {"status": "fail", "found": []}),
                    (1, {"status": "fail", "actual": "a", "expected": "b"}), (1, {"status": "fail", "actual": "c", "expected": "b"})]
        rows = [json.dumps(self.finding(document, code), sort_keys=True) for code, document in reports]
        rows += [json.dumps(self.finding({"status": "fail", "why": "one"}, code), sort_keys=True) for code in (0, 2)]
        self.assertEqual(len(set(rows)), len(rows))
        first_words = self.finding(reports[2][1])["report_says"]
        self.assertEqual((first_words, len(first_words)), (self.finding(reports[3][1])["report_says"], 600))

    def test_the_same_fault_in_another_folder_or_at_another_time_is_the_same_finding(self):
        def seen(folder, moment, digest, cost):
            root = Path("/work", folder)
            return self.finding({
                "schema_id": "pm.some.v1", "check": "some-check", "status": "fail", "failures": [], "why": "one",
                "registry": f"{root}/Plans/a.json", "by_file": {f"{root}/Plans/a.json": ["gone"]}, "checked": moment,
                "read_at_utc": cost, "nested": [{"at": f"seen {moment}", "timestamp": cost, "sha": digest * 64, "actual_count": cost}],
                **dict.fromkeys(("generated_at_utc", "elapsed_seconds", "elapsed_ms", "cpu_seconds", "peak_memory_mb", "reused_run",
                                 "returncode", "command_exit_code", "stderr", "stdout_excerpt", "stderr_excerpt"), cost)}, root=root)
        first = seen("one", "2026-12-25T20:00:00Z", "a", 1)
        self.assertEqual(first, seen("another", "2026-12-26 05:11:22", "b", 2))
        self.assertIn('"registry":"Plans/a.json"', first["report_says"])
        for document in (lambda root: [f"{root}/Plans/a.json", f"in {root}"], lambda root: {"failures": f"{root}/Plans/a.json is gone from {root}"}):
            one, another = (self.finding(document(root), root=root) for root in (Path("/work/one"), Path("/work/another")))
            self.assertEqual(one, another)
            self.assertNotIn("/work", one["report_says"])

    def test_a_finding_stays_small_whatever_the_report_holds(self):
        rows = [{"path": f"Plans/doc_{number}.md", "state": "checked"} for number in range(5000)]
        for name, (command, namespace) in self.commands_that_read_a_script().items():
            for code, field in ((1, {"rows": rows}), (1, {"why": "\\\"" * 9000}), (1, {"why": "\U0001f600" * 9000}),
                                (1, {"\\" * 9000: 1}), (0, {"status": "\"" * 9000}), (1, {"failures": {"\\" * 9000: rows}}),
                                (1, {"errors": "\"" * 9000, "failures": "\"" * 9000}),
                                (1, {"checks": [{"name": "a", "status": "fail", "detail": ["\"" * 9000]}]})):
                with self.subTest(name, field=str(field)[:40]):
                    report, script = self.answered(command, namespace, code, json.dumps({"status": "fail", **field}))
                    row = next(row for row in report["failures"] if row["path"] == script)
                    self.assertLessEqual(len(json.dumps(row, indent=2)), 2048)
                    self.assertIn("report_digest", row)

    def test_the_report_keeps_its_other_fields_and_its_own_word_for_red(self):
        for returncode, document, status in ((1, {"status": "fail", "ids": 4}, "fail"), (0, {"status": "skipped", "ids": 4}, "skipped"),
                                             (1, {"status": "pass", "ids": 4}, "fail"), (0, {"status": "pass", "ids": 4, "failures": ["a"]}, "fail")):
            with self.subTest(document=document):
                report = self.parsed(document, returncode)
                self.assertEqual((report["status"], report["ids"], report["failures"][0]["returncode"]), (status, 4, returncode))
        self.assertNotIn("status", self.parsed({"ids": 4}))

    def test_a_script_that_printed_no_json_is_quoted_with_the_end_of_what_it_said(self):
        row, = pm_plans_verify.parse_validator_json(
            "some-check", subprocess.CompletedProcess([], 1, "a" + "b" * 8000, "c" + "d" * 8000))["failures"]
        self.assertEqual((row["stdout_excerpt"], row["stderr_excerpt"]), ("b" * 8000, "d" * 8000))

    def test_findings_beside_a_green_status_are_red_and_kept_whatever_the_exit_code(self):
        for returncode in (0, 1):
            report = self.parsed({"status": "pass", "failures": ["a"]}, returncode)
            own, kept = report["failures"]
            self.assertEqual((own["error"], own["returncode"], own["report_says"], kept, report["status"]),
                             (self.ERROR, returncode, '"pass" {}', "a", "fail"))

    def test_a_report_that_brings_its_own_stderr_keeps_it(self):
        report = pm_plans_verify.parse_validator_json(
            "some-check", subprocess.CompletedProcess([], 0, '{"status": "pass", "stderr": "its own"}', "of the process"))
        self.assertEqual(report["stderr"], "its own")

    def test_the_words_a_script_leaves_on_stderr_stay_with_the_report(self):
        for stderr, kept in (("x" * 9000, "x" * 8000), ("", None)):
            report = pm_plans_verify.parse_validator_json(
                "some-check", subprocess.CompletedProcess([], 0, '{"status": "pass"}', stderr))
            self.assertEqual((report["status"], report.get("stderr")), ("pass", kept))

    def child_answers(self, body):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "scripts").mkdir()
            write_stub_validator(Path(folder, "scripts/pm-plans-verify.py"),
                                 "import json, os, sys\nreport = sys.argv[sys.argv.index('--report') + 1]\n" + body)
            with mock.patch.object(pm_plans_verify, "ROOT", Path(folder)):
                _name, report = pm_plans_verify.run_named_check(
                    "check_shards", pm_plans_verify.cmd_check_shards, argparse.Namespace(), progress=False, timeout_seconds=30)
        return report

    def test_a_child_that_ends_badly_after_its_report_has_not_answered(self):
        green = "open(report, 'w').write(json.dumps({'status': 'pass', 'failures': []}))\n"
        for ending, error in (("os.kill(os.getpid(), 9)\n", "validator_killed_by_signal"), ("raise SystemExit(3)\n", self.ERROR),
                              ("raise ValueError('late')\n", self.ERROR)):
            with self.subTest(ending):
                report = self.child_answers(green + ending)
                row, = report["failures"]
                self.assertEqual((report["status"], row["error"], row["path"], row["command_id"]),
                                 ("fail", error, "scripts/pm-plans-verify.py", "check-shards"))
        report = self.child_answers(green)
        self.assertEqual((report["status"], report["failures"]), ("pass", []))

    def test_a_child_and_the_script_it_starts_never_share_a_report_file(self):
        with tempfile.TemporaryDirectory() as folder:
            of_the_child = Path(folder, "child.json")
            started = []

            def run(_name, argv, **_how):
                started.append(Path(argv[argv.index("--report") + 1]))
                started[0].write_text('{"status": "pass", "failures": []}', encoding="utf-8")
                return subprocess.CompletedProcess(argv, 0, "", ""), None

            with mock.patch.object(pm_plans_verify, "run_validator_subprocess", side_effect=run):
                report = pm_plans_verify.cmd_check_shards(argparse.Namespace(report=str(of_the_child)))
            self.assertEqual((report["check"], report["status"], of_the_child.exists(), started[0].exists()),
                             ("check-shards", "pass", False, False))
            self.assertNotEqual(started, [of_the_child])
            self.assertRegex(str(started[0]), "/pm-shard-check-[^/]+/report.json$")

    def test_a_report_file_that_holds_nothing_leaves_the_printed_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder, "report.json")
            proc = subprocess.CompletedProcess(["x"], 5, "printed", "stderr")
            for written, answer in ((None, "printed"), (" \n", "printed"), ("{}", "{}")):
                if written is not None:
                    file.write_text(written, encoding="utf-8")
                read = pm_plans_verify.with_its_report_file(proc, file)
                self.assertEqual((read.stdout, read.returncode, read.stderr, read.args), (answer, 5, "stderr", ["x"]))
            file.write_bytes(b"\xff{}")
            self.assertEqual(pm_plans_verify.parse_validator_json("x", pm_plans_verify.with_its_report_file(proc, file))
                             ["failures"][0]["error"], "validator_output_not_json")


class ScriptsWithTheirOwnWordForGreenTests(unittest.TestCase):
    ERROR = ARedCheckWithoutFindingsTests.ERROR

    def whole_answer(self, command, document, returncode, **arguments):
        proc = subprocess.CompletedProcess([], returncode, json.dumps(document), "")
        with mock.patch.object(pm_plans_verify, "run_validator_subprocess", return_value=(proc, None)):
            return command(argparse.Namespace(subcheck_timeout_seconds=17, **arguments))

    def answer(self, *how, **arguments):
        report = self.whole_answer(*how, **arguments)
        return report["status"], report["failures"]

    def test_touch_closure_is_green_only_when_valid_status_and_exit_code_agree(self):
        command = pm_plans_verify.cmd_validate_touch_closure
        for document in ({"valid": True, "failures": []}, {"valid": True, "status": "pass", "failures": []}):
            self.assertEqual(self.answer(command, document, 0), ("pass", []))
        for code, document in ((1, {"valid": True}), (0, {"valid": True, "status": None}),
                               (0, {"valid": True, "status": "fail"}), (0, {"valid": False, "status": "pass"}),
                               (0, {"valid": 1}), (0, {}), (1, {"valid": False, "failures": []})):
            with self.subTest(code=code, document=document):
                status, (row,) = self.answer(command, document, code)
                self.assertEqual((status, row["error"], row["returncode"]), ("fail", self.ERROR, code))
        report = self.whole_answer(command, {"valid": False, "failures": ["a", "b"], "checked": 4}, 1)
        self.assertEqual(report, {"check": "validate-touch-closure", "valid": False, "raw_status": None, "status": "fail",
                                  "failures": ["a", "b"], "checked": 4})
        words = [self.answer(command, {"valid": False, "status": status}, 1)[1][0]["report_says"] for status in ("fail", "skipped")]
        self.assertEqual(words, [f'"fail" {{"raw_status":"{status}","valid":false}}' for status in ("fail", "skipped")])

    def test_the_picture_policy_counts_not_applicable_as_green_and_keeps_its_own_row(self):
        command = pm_plans_verify.cmd_validate_gui_asset_policy
        for status in ("pass", "not_applicable"):
            self.assertEqual(self.answer(command, {"status": status, "failures": []}, 0), ("pass", []))
            red, (row,) = self.answer(command, {"status": status, "failures": []}, 1)
            self.assertEqual((red, row["error"], row["returncode"]), ("fail", self.ERROR, 1))
        found = [{"path": f"icon-{number}.svg", "policy": "no_icon"} for number in range(60)]
        self.assertEqual(self.answer(command, {"status": "fail", "policy_state": "active", "failures": found}, 1), ("fail", [
            {"path": "scripts/pm-gui-asset-policy.py", "error": "gui_asset_policy_failed", "status": "fail", "policy_state": "active",
             "failures": found[:50]}]))
        for status in ("blocked", "not_applicable"):
            report = self.whole_answer(command, {"status": status, "failures": found[:1]}, 1)
            self.assertEqual((report["raw_status"], report["status"], report["failures"][-1]["status"]), (status, "fail", status))
        self.assertEqual(self.whole_answer(command, {"status": "pass", "policy_state": "active"}, 0)["policy_state"], "active")

    def test_the_notebook_check_hands_in_every_part_that_did_not_pass(self):
        command = pm_plans_verify.cmd_validate_working_notebook_contracts
        about = {"path": "scripts/pm-working-notebook-contracts.py", "error": "working_notebook_check_failed", "reads": [
            "Plans/working_notebook_contracts.schema.json", "Plans/working_notebook_contract_fixtures.json", "Plans/storage_value_registry.json"]}
        passed, broken = {"name": "a", "status": "pass"}, {"name": "b", "status": "fail", "detail": "Plans/a.md"}
        several = {**broken, "detail": ["Plans/a.md", {"id": 4}]}
        for document, faults in (
                ({"checks": [passed, broken, {"name": "c"}, "d"]}, [broken, {"name": "c"}, "d"]),
                ({"checks": [several, {**broken, "detail": []}]}, [broken, {**broken, "detail": {"id": 4}}, {**broken, "detail": []}]),
                ({"checks": [passed, broken], "unexpected_error": "KeyError"}, [broken, {"unexpected_error": "KeyError"}]),
                ({"unexpected_error": "KeyError"}, [{"unexpected_error": "KeyError"}])):
            with self.subTest(document=document):
                report = self.whole_answer(command, {"status": "fail", **document}, 1)
                self.assertEqual(report, {"status": "fail", **document, "failures": [{**about, "failed": fault} for fault in faults]})
        for length, field in ((599, "failed"), (601, "report_says")):
            (row,) = self.answer(command, {"status": "fail", "checks": ["x" * (length - 1)]}, 1)[1]
            self.assertEqual({*row} - {*about}, {field} | ({"report_digest"} if field == "report_says" else set()))
        (row,) = self.answer(command, {"status": "fail", "checks": [f"{pm_plans_verify.ROOT}/Plans/a.md " + "x" * 600]}, 1)[1]
        self.assertTrue(row["report_says"].startswith('"Plans/a.md xxx'), row["report_says"])
        self.assertEqual(self.answer(command, {"status": "pass", "checks": [passed]}, 0), ("pass", []))
        self.assertEqual(self.answer(command, {"status": "fail", "checks": [broken], "failures": ["e"]}, 1), ("fail", ["e"]))
        for checks, error in ((4, "validator_output_contract_invalid"), ([passed], self.ERROR)):
            status, (row,) = self.answer(command, {"status": "fail", "checks": checks, "stopped_at": "Plans/a.md"}, 1)
            self.assertEqual((status, row["error"], row["reads"]), ("fail", error, about["reads"]))
            self.assertIn('"stopped_at":"Plans/a.md"', row["report_says"])
            self.assertEqual(row.get("detail"), "its failures are a int, not a list" if checks == 4 else None)
        red, rows = self.answer(command, {"status": "pass", "checks": [broken]}, 0)
        self.assertEqual((red, [row["error"] for row in rows]), ("fail", [self.ERROR, about["error"]]))

    def test_the_closure_check_hands_its_whole_report_in(self):
        command = pm_plans_verify.cmd_validate_audit_closure
        with tempfile.TemporaryDirectory() as folder:
            registry = Path(folder, "registry.jsonl")
            registry.write_text('{"closure_status": "reopened", "closure_id": "a", "finding_key": "b\u2028\u00e9"}\n\n{"closure\n'
                                + "[" * 200_000 + '\n{"closure_status": "closed", "closure_id": "c"}\n',
                                encoding="utf-8")
            with mock.patch.object(pm_plans_verify, "ROOT", Path(folder)):
                def rows(document, returncode=1):
                    status, failures = self.answer(command, document, returncode, registry=str(registry))
                    self.assertEqual(status, "fail")
                    return failures
                own, broken, nested = rows({"status": "fail", "errors": [], "unexpected_error": "fault A", "registry": {"open_rows": []}})
                self.assertEqual((own["error"], own["path"], own["reads"], own["registry"], own["returncode"]),
                                 (self.ERROR, "scripts/pm-audit-closure.py", ["registry.jsonl"], "registry.jsonl", 1))
                self.assertIn('"unexpected_error":"fault A"', own["report_says"])
                self.assertEqual((broken["path"], broken["error"]), ("registry.jsonl:3", "json_parse_failed"))
                self.assertIn("Unterminated string", broken["detail"])
                self.assertEqual((nested["path"], nested["error"]), ("registry.jsonl:4", "json_parse_failed"))
                for registry_answer in (None, 4, [], {"open_rows": 1}):
                    *unread, reopened = rows({"status": "pass", "errors": [], "registry": registry_answer}, 0)
                    self.assertEqual(unread, [broken, nested])
                    self.assertEqual((reopened["error"], reopened["rows"]), (
                        "audit_closure_reopened_rows_present", [{"line": 1, "closure_id": "a", "finding_key": "b\u2028\u00e9"}]))
                self.assertEqual([row["error"] for row in rows({"status": "pass", "errors": 4}, 0)], ["validator_output_contract_invalid"])
                counted = {"row_count": 4, "status_counts": {"closed": 4}}
                registry.write_text("", encoding="utf-8")
                report = self.whole_answer(command, {"status": "pass", "errors": [], "registry": counted}, 0, registry=str(registry))
                del report["schema_id"], report["generated_at_utc"]
                self.assertEqual(report, {"check": "validate-audit-closure", "status": "pass", "failures": [], "raw_status": "pass",
                                          "registry": "registry.jsonl", **counted})

    def test_every_ledger_answers_through_the_door(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "Plans/ledgers/v2/pldg-a").mkdir(parents=True)

            def answer(returncode, text):
                with (mock.patch.object(pm_plans_verify, "ROOT", Path(folder)), mock.patch.object(pm_plans_verify, "PLANS", Path(folder, "Plans")),
                      mock.patch.object(pm_plans_verify.subprocess, "run", return_value=subprocess.CompletedProcess([], returncode, text, ""))):
                    report = pm_plans_verify.cmd_validate_bootstrap_ledgers(argparse.Namespace())
                self.assertLessEqual({error["path"] for row in report["failures"] for error in row["errors"] if isinstance(error, dict)},
                                     {"scripts/pm-bootstrap-ledger-validate.py"})
                return report["status"], report["ledgers"][0], [
                    {**row, "errors": [error if isinstance(error, str) else error["error"] for error in row["errors"]]}
                    for row in report["failures"]]

            many = ["a"] * 60
            for code, text, errors, warnings in (
                    (1, '{"status": "fail", "errors": ["a", "b"], "warnings": ["c"]}', ["a", "b"], ["c"]),
                    (1, json.dumps({"status": "blocked", "errors": many, "warnings": many}), many, many),
                    (1, '{"status": "pass", "errors": []}', [self.ERROR], []), (0, "{}", [self.ERROR], []),
                    (1, "INVALID", ["validator_output_not_json"], []), (1, "", ["validator_no_output"], []),
                    (-9, '{"status": "pass"}', ["validator_killed_by_signal"], []), (0, '{"errors": 4}', ["validator_output_contract_invalid"], [])):
                with self.subTest(text, code=code):
                    status, ledger, rows = answer(code, text)
                    red = json.loads(text)["status"] if errors is many else ledger["status"]
                    self.assertNotEqual(red, "pass")
                    self.assertEqual((status, rows), ("fail", [{
                        "ledger_id": "pldg-a", "path": "Plans/ledgers/v2/pldg-a", "status": red, "returncode": code,
                        "errors": errors[:50], "warnings": warnings[:50]}]))
                    self.assertEqual(ledger, {"ledger_id": "pldg-a", "status": red, "errors": len(errors), "warnings": len(warnings)})
            self.assertEqual(answer(0, '{"status": "pass", "errors": [], "warnings": ["c"]}'),
                             ("pass", {"ledger_id": "pldg-a", "status": "pass", "errors": 0, "warnings": 1}, []))


class RawCapturesBetweenTwoWalksTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "tree"
        self.captures = Path(self._tmp.name) / "share"
        for name in ("case-0/capture.json", "case-1/deeper/capture.json"):
            self.write(name, "{}")
        self.link = self.root / RAW_CAPTURE_LINK
        self.link.parent.mkdir(parents=True)
        self.link.symlink_to(self.captures, target_is_directory=True)

    def write(self, name, text):
        (self.captures / name).parent.mkdir(parents=True, exist_ok=True)
        (self.captures / name).write_text(text, encoding="utf-8")

    def changed_by(self, action):
        before = pm_tree_reads.raw_capture_inputs(self.root)
        action()
        return [str(Path(path).relative_to(self.link)) for path in pm_tree_reads.changed_raw_captures(before, self.root)]

    def test_captures_nobody_wrote_to_are_unchanged(self):
        self.assertEqual(self.changed_by(lambda: (self.captures / "case-0/capture.json").read_text()), [])

    def test_an_edited_an_added_and_a_removed_capture_are_named(self):
        self.assertEqual(self.changed_by(lambda: self.write("case-1/deeper/capture.json", "{\"a\": 1}")),
                         ["case-1/deeper/capture.json"])
        self.assertEqual(self.changed_by(lambda: self.write("case-2/capture.json", "{}")),
                         ["case-2", "case-2/capture.json"])
        self.assertEqual(self.changed_by((self.captures / "case-0/capture.json").unlink), ["case-0/capture.json"])

    def test_a_capture_edited_to_the_same_size_with_its_old_times_is_named(self):
        old = (self.captures / "case-0/capture.json").stat()

        def edit():
            self.write("case-0/capture.json", "[]")
            os.utime(self.captures / "case-0/capture.json", ns=(old.st_atime_ns, old.st_mtime_ns))

        self.assertEqual(self.changed_by(edit), ["case-0/capture.json"])

    def test_a_capture_edited_twice_within_one_tick_of_the_clock_is_named(self):
        before = pm_tree_reads.raw_capture_inputs(self.root)
        self.write("case-0/capture.json", "[]")
        capture = str(self.link / "case-0/capture.json")
        before["files"][capture] = pm_tree_reads.identity_digest(pm_tree_reads.entry_at(capture))
        self.assertEqual(pm_tree_reads.changed_raw_captures(before, self.root), [capture])

    def test_a_link_among_the_captures_that_leads_elsewhere_is_named_with_what_is_behind_it(self):
        beyond = self.captures.parent / "beyond"
        beyond.mkdir()
        (beyond / "far.json").write_text("{}", encoding="utf-8")
        (self.captures / "onward").symlink_to(beyond, target_is_directory=True)
        self.assertEqual(self.changed_by(lambda: (beyond / "far.json").write_text("[1]")), ["onward/far.json"])
        other = self.captures.parent / "other"
        other.mkdir()

        def lead_elsewhere():
            (self.captures / "onward").unlink()
            (self.captures / "onward").symlink_to(other, target_is_directory=True)

        self.assertEqual(self.changed_by(lead_elsewhere), ["onward", "onward/far.json"])

    def test_a_link_that_led_nowhere_and_now_to_an_empty_folder_is_named_once(self):
        self.assertEqual(self.changed_by(lambda: None), [])
        nowhere = self.captures.parent / "nowhere"
        (self.captures / "onward").symlink_to(nowhere, target_is_directory=True)
        self.assertEqual(self.changed_by(nowhere.mkdir), ["onward"])
        self.assertEqual(self.changed_by(nowhere.rmdir), ["onward"])
        self.assertEqual(self.changed_by(lambda: None), [])

    def test_without_the_link_there_is_nothing_to_compare(self):
        self.link.unlink()
        self.assertEqual(self.changed_by(lambda: self.write("case-0/capture.json", "[1]")), [])


class PersonalGitSettingsBetweenTwoUsesTests(SharedRunsOfOneTree):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "one")
        self.home = self.tree.parent / "home"
        self.home.mkdir()
        self.settings, self.excludes = self.home / "settings", self.home / "excludes"
        self.excludes.write_text("private.json\n", encoding="utf-8")
        self.settings.write_text(f"[core]\n\texcludesFile = {self.excludes}\n", encoding="utf-8")
        patch = mock.patch.dict(os.environ, {"HOME": str(self.home), "GIT_CONFIG_GLOBAL": str(self.settings)})
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop("XDG_CONFIG_HOME", None)

    def starts_again_after(self, change):
        self.use()
        self.assertTrue(self.use()["reused_run"])
        change()
        again = not self.use()["reused_run"]
        self.assertTrue(self.use()["reused_run"])
        return again

    def test_the_excludes_file_that_the_settings_name(self):
        self.assertTrue(self.starts_again_after(lambda: self.excludes.write_text("", encoding="utf-8")))

    def test_the_settings_file_that_the_environment_names(self):
        self.assertTrue(self.starts_again_after(lambda: self.settings.write_text("[core]\n", encoding="utf-8")))

    def test_a_settings_file_that_another_one_includes(self):
        included = self.home / "included"
        included.write_text("[core]\n", encoding="utf-8")
        self.settings.write_text("[include]\n\tpath = included\n", encoding="utf-8")
        self.assertTrue(self.starts_again_after(
            lambda: included.write_text(f"[core]\n\texcludesFile = {self.excludes}\n", encoding="utf-8")))

    def test_the_settings_of_this_worktree_alone(self):
        self.git("config", "extensions.worktreeConfig", "true")
        self.assertTrue(self.starts_again_after(
            lambda: self.git("config", "--worktree", "core.excludesFile", str(self.home / "other"))))

    def test_the_excludes_file_git_reads_when_no_setting_names_one(self):
        self.settings.write_text("", encoding="utf-8")
        usual = self.home / ".config/git/ignore"
        usual.parent.mkdir(parents=True)
        self.assertTrue(self.starts_again_after(lambda: usual.write_text("private.json\n", encoding="utf-8")))

    def test_a_file_that_no_setting_names_is_no_reason_to_start_it_again(self):
        self.assertFalse(self.starts_again_after(lambda: (self.home / "other").write_text("x", encoding="utf-8")))

    def test_an_object_store_named_only_in_the_environment_of_the_validator(self):
        lent = self.tree.parent / "lent"
        (lent / "pack").mkdir(parents=True)
        given = {**os.environ, "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(lent)}
        shared = pm_shared_runs.SharedRuns.from_environment(self.tree, given)

        def reused():
            return shared.report(["lint-path-refs"], given,
                                 lambda about_to_start: about_to_start() or {"status": "pass", "failures": []})[1]

        self.assertEqual((reused(), reused()), (False, True))
        (lent / "pack/new.idx").write_bytes(b"idx")
        self.assertEqual((reused(), reused()), (False, True))


class FullTemporaryDiskTests(SharedRunsOfOneTree):
    @contextmanager
    def no_space_for(self, ending):
        import errno

        def refusing(real):
            def called(path, *args, **kwargs):
                if path.name.endswith(ending):
                    raise OSError(errno.ENOSPC, "No space left on device")
                return real(path, *args, **kwargs)
            return called

        with mock.patch.object(Path, "write_text", refusing(Path.write_text)), \
                mock.patch.object(Path, "open", refusing(Path.open)):
            yield

    def used_without_space_for(self, ending):
        import contextlib
        import io

        said = io.StringIO()
        with self.no_space_for(ending), contextlib.redirect_stderr(said):
            reports = [self.use(), self.use()]
        self.assertEqual([report["failures"] for report in reports], [[{"error": "seen", "text": "one"}]] * 2)
        self.assertEqual([report["reused_run"] for report in reports], [False, False])
        self.assertEqual(len(self.started()), 2)
        return said.getvalue().splitlines()

    def test_a_run_that_cannot_be_kept_is_reported_and_serves_no_later_use(self):
        said = self.used_without_space_for(".unfinished")
        self.assertEqual(len(said), 2)
        self.assertIn("no later use can share this run of lint-path-refs", said[0])
        self.assertIn("No space left on device", said[0])
        self.assertEqual([path.suffix for path in self.runs.iterdir()], [".lock"])

    def test_a_run_that_cannot_be_locked_is_reported_and_serves_no_later_use(self):
        self.assertEqual(len(self.used_without_space_for(".lock")), 2)

    def test_with_space_again_the_next_run_is_kept(self):
        self.used_without_space_for(".unfinished")
        self.assertEqual([self.use()["reused_run"], self.use()["reused_run"]], [False, True])


class Pm7FixtureValidatorTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "scripts").mkdir()
        patch = mock.patch.object(pm_plans_verify, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def report_of(self, program):
        (self.root / "scripts/pm-validate-pm7-gui-fixtures.py").write_text(program, encoding="utf-8")
        return pm_plans_verify.cmd_validate_pm7_gui_fixtures(None)

    def test_a_killed_run_says_so_and_is_not_a_finished_one(self):
        report = self.report_of("import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n")
        self.assertEqual([row["error"] for row in report["failures"]], ["validator_killed_by_signal"])
        self.assertFalse(pm_shared_runs.finished(report))

    def test_a_run_without_a_readable_report_is_not_a_finished_one(self):
        for program, error in (("", "validator_no_output"), ("print('oops')\n", "validator_output_not_json")):
            report = self.report_of(program)
            self.assertEqual([row["error"] for row in report["failures"]], [error])
            self.assertFalse(pm_shared_runs.finished(report))

    def test_what_a_finished_run_found_and_counted_is_reported_as_before(self):
        rows = [{"error": "missing_fixture", "path": "Plans/A.json"}]
        for failures, status, code in (([], "pass", 0), (rows, "fail", 1)):
            counted = {"usage_fixture_file_count": 2, "usage_fixture_count": 3, "shared_fixture_file_count": 4,
                       "workspace_event_valid_count": 5, "context_compaction_event_family_count": 6}
            said = json.dumps({"status": status, "failures": failures, **counted})
            report = self.report_of(f"import sys\nprint({said!r})\nsys.exit({code})\n")
            self.assertEqual((report["status"], report["failures"]), (status, failures))
            self.assertEqual({field: report[field] for field in counted}, counted)
            self.assertEqual(report["check"], "validate-pm7-gui-fixtures")
            self.assertTrue(pm_shared_runs.finished(report))
        report = self.report_of("print('{\"status\": \"pass\"}')\n")
        self.assertEqual((report["status"], report["failures"]), ("pass", []))


class Pm7PageCheckGateTests(unittest.TestCase):
    PAGE_CHECKS = {
        "validate_pm7_build": "pm7-build-check.py",
        "validate_pm7_canon": "pm7-canon-check.py",
        "validate_pm7_demo_canon": "pm7-demo-canon-check.py",
        "validate_pm7_onboarding_rulings": "pm7-onboarding-rulings-check.py",
    }

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "scripts").mkdir()
        for script in self.PAGE_CHECKS.values():
            self.say(script, [])
        patch = mock.patch.object(pm_plans_verify, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def say(self, script, failures):
        said = json.dumps({"status": "fail" if failures else "pass", "failures": failures})
        (self.root / "scripts" / script).write_text(
            f"import sys\nprint({said!r})\nsys.exit({int(bool(failures))})\n", encoding="utf-8")

    def page_gates(self):
        reports = {}
        for name, _, namespace in pm_plans_verify.run_gates_check_specs(60):
            if name in self.PAGE_CHECKS:
                command = pm_plans_verify._aggregate_subcheck_command_id(name)
                reports[name] = pm_plans_verify.COMMANDS[command](namespace)["failures"]
        return reports

    def test_run_gates_runs_the_four_page_checks(self):
        self.assertEqual(self.page_gates(), {name: [] for name in self.PAGE_CHECKS})

    def test_a_red_page_check_turns_its_own_gate_red_and_no_other(self):
        for red, script in self.PAGE_CHECKS.items():
            with self.subTest(check=script):
                self.say(script, ["Shared status vocabulary differs"])
                self.assertEqual(self.page_gates(), {
                    name: ["Shared status vocabulary differs"] if name == red else [] for name in self.PAGE_CHECKS})
                self.say(script, [])


class OutgrownReservationTests(unittest.TestCase):
    def said_about(self, peak_mb):
        import contextlib
        import io

        said = io.StringIO()
        with mock.patch.object(pm_plans_verify, "measured_cost", lambda label, field: 1000), \
                contextlib.redirect_stderr(said):
            pm_plans_verify.report_outgrown_reservation("lint-path-refs", {"peak_memory_mb": peak_mb})
        return said.getvalue()

    def test_a_validator_that_outgrew_its_reservation_is_named(self):
        self.assertIn("lint-path-refs used 1200 MB, more than the 1000 MB reserved", self.said_about(1200))

    def test_a_validator_within_its_reservation_or_without_a_reading_is_not(self):
        self.assertEqual((self.said_about(1050), self.said_about(None)), ("", ""))


class ValidatorPeakTests(unittest.TestCase):
    VERIFIER = """
import importlib.util, subprocess, sys
spec = importlib.util.spec_from_file_location("verifier", sys.argv[1])
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)
{work}
print(verifier.process_cost()["peak_memory_mb"])
"""
    HOLD_300_MB = "bytes(bytearray(b'x') * (300 * 2**20))"

    def peak_mb(self, work="", starter_holds_mb=0):
        held = bytearray(b"x") * (starter_holds_mb * 2**20)
        said = subprocess.run(
            [sys.executable, "-B", "-c", self.VERIFIER.format(work=work), pm_plans_verify.__file__],
            check=True, capture_output=True, text=True)
        self.assertEqual(len(held), starter_holds_mb * 2**20)
        return int(said.stdout)

    def test_the_memory_of_the_program_that_starts_a_validator_is_not_in_its_peak(self):
        self.assertLess(self.peak_mb(starter_holds_mb=400), 300)

    def test_what_a_validator_or_a_program_it_starts_holds_is_in_its_peak(self):
        self.assertGreater(self.peak_mb(self.HOLD_300_MB), 300)
        self.assertGreater(self.peak_mb(f"subprocess.run([sys.executable, '-c', {self.HOLD_300_MB!r}], check=True)"), 300)


class ExactPathTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "Plans/nested").mkdir(parents=True)
        for index in range(20):
            (self.root / f"Plans/nested/file-{index}.md").touch()
        long_ago = time.time_ns() - 60_000_000_000
        for folder in (self.root, self.root / "Plans", self.root / "Plans/nested"):
            os.utime(folder, ns=(long_ago, long_ago))
        patch = mock.patch.object(pm_plans_verify, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    @contextmanager
    def counted_listings(self):
        listings = []

        def counting(real):
            def listed(path):
                listings.append(str(path))
                return real(path)
            return listed

        with mock.patch.object(os, "listdir", counting(os.listdir)), \
                mock.patch.object(os, "scandir", counting(os.scandir)):
            yield listings

    def resolve_all(self):
        return [pm_plans_verify.exact_path(f"Plans/nested/file-{index}.md")[1] for index in range(20)]

    def test_references_into_one_directory_list_it_once(self):
        later = mock.patch.object(time, "time_ns", return_value=time.time_ns() + 60_000_000_000)
        with later, self.counted_listings() as listings:
            self.assertEqual(self.resolve_all(), [None] * 20)
        self.assertEqual(len(listings), 3)

    def test_a_directory_changed_between_two_references_is_listed_again(self):
        later = mock.patch.object(time, "time_ns", return_value=time.time_ns() + 60_000_000_000)
        with later:
            self.assertEqual(self.resolve_all(), [None] * 20)
            (self.root / "Plans/nested/file-3.md").rename(self.root / "Plans/nested/File-3.md")
            errors = [error for error in self.resolve_all() if error]
        self.assertEqual(errors, [{
            "path": "Plans/nested/file-3.md", "error": "case_mismatched_ref", "actual": "Plans/nested/File-3.md"}])

    def test_a_directory_that_just_changed_is_never_remembered(self):
        with self.counted_listings() as listings:
            self.resolve_all()
        self.assertEqual(len(listings), 60)


SLOT_PROBE = """
import importlib.util, os, sys, time
spec = importlib.util.spec_from_file_location("v", __MODULE__)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
with v.validator_slot("probe"):
    with open(sys.argv[1], "a", encoding="utf-8") as handle:
        handle.write("start %.6f %d\\n" % (time.time(), os.getpid()))
    time.sleep(float(sys.argv[2]))
    with open(sys.argv[1], "a", encoding="utf-8") as handle:
        handle.write("end %.6f %d\\n" % (time.time(), os.getpid()))
"""


class MemoryReadingTests(unittest.TestCase):
    def test_meminfo_kib_is_read_as_mib(self):
        with tempfile.TemporaryDirectory() as folder:
            meminfo = Path(folder) / "meminfo"
            meminfo.write_text("MemAvailable:    6291456 kB\n", encoding="utf-8")
            self.assertEqual(pm_plans_verify.memory_available_mb(str(meminfo)), 6144)


GIB = 1024


class ValidatorSlotsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.directory = Path(self._tmp.name) / "slots"
        self.directory.mkdir()

    def pool(self, count, floor_mb=0, available=None, sleep=None, headroom_mb=0,
             settle_seconds=0.0, clock=None):
        import fcntl

        return pm_plans_verify.ValidatorSlots(
            self.directory, count, floor_mb, fcntl_module=fcntl,
            available=available or (lambda: 32 * GIB), sleep=sleep or time.sleep,
            headroom_mb=headroom_mb, settle_seconds=settle_seconds,
            clock=clock or time.monotonic)

    def measure(self, pools, workers_per_pool, delay, label="probe"):
        """Run `workers_per_pool` holders on each pool and return the peak active in their bodies."""
        import threading

        locked = threading.Lock()
        state = {"now": 0, "peak": 0}
        start = threading.Barrier(len(pools) * workers_per_pool)

        def work(pool):
            start.wait(timeout=30)
            with pool.hold(label):
                with locked:
                    state["now"] += 1
                    state["peak"] = max(state["peak"], state["now"])
                try:
                    time.sleep(delay)
                finally:
                    with locked:
                        state["now"] -= 1

        threads = [threading.Thread(target=work, args=(pool,))
                   for pool in pools for _ in range(workers_per_pool)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=60)
            self.assertFalse(thread.is_alive(), "a validator never started: the run made no progress")
        return state["peak"]

    def test_at_five_gib_validators_run_one_at_a_time_and_the_run_finishes(self):
        # 5 GiB is under the 6 GiB floor: the first validator still starts, so the run is serial
        # rather than waiting, and every validator finishes.
        pool = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 5 * GIB)
        self.assertEqual(self.measure([pool], 4, 0.05), 1)

    def test_two_run_at_once_with_room_for_both_and_the_floor_and_not_with_less(self):
        for available_mb, at_once in ((10 * GIB - 1, 1), (10 * GIB, 2), (12 * GIB - 1, 2), (12 * GIB, 3)):
            with self.subTest(available_mb=available_mb):
                pool = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: available_mb)
                self.assertEqual(self.measure([pool], 6, 0.1), at_once)

    def test_at_twenty_gib_four_run_at_once(self):
        pool = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 20 * GIB)
        self.assertEqual(self.measure([pool], 8, 0.1), 4)

    def test_two_aggregates_share_one_start_lock(self):
        pools = [self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 7 * GIB)
                 for _ in range(2)]
        self.assertEqual(self.measure(pools, 4, 0.05), 1)
        self.assertTrue((self.directory / pm_plans_verify.START_LOCK_NAME).is_file())
        self.assertTrue((self.directory / pm_plans_verify.LAST_START_NAME).is_file())

    def test_the_settle_time_is_honoured(self):
        import threading

        clock = {"now": 100.0}
        slept = []

        def sleep(seconds):
            slept.append(seconds)
            clock["now"] += seconds

        pool = self.pool(2, floor_mb=0, headroom_mb=0, available=lambda: 32 * GIB,
                         sleep=sleep, settle_seconds=10.0, clock=lambda: clock["now"])
        first_holds = threading.Event()
        release_first = threading.Event()
        second_holds = threading.Event()

        def first():
            with pool.hold("first"):
                first_holds.set()
                release_first.wait(10)

        def second():
            with pool.hold("second"):
                second_holds.set()
                release_first.wait(10)

        holder = threading.Thread(target=first)
        waiter = threading.Thread(target=second)
        holder.start()
        self.assertTrue(first_holds.wait(5))
        waiter.start()
        self.assertTrue(second_holds.wait(5), "the second start never happened")
        self.assertEqual(slept, [10.0])
        release_first.set()
        holder.join(timeout=10)
        waiter.join(timeout=10)
        self.assertEqual(float((self.directory / pm_plans_verify.LAST_START_NAME).read_text()), 110.0)

    def test_measured_validators_reserve_their_own_peak(self):
        pool = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 7 * GIB)
        self.assertEqual(self.measure([pool], 8, 0.1, label="lint-path-refs"), 4)

    def started_beside_readiness(self, label, available_mb):
        pools = [self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: available_mb) for _ in range(2)]
        with pools[0].hold("validate-implementation-readiness"):
            slot = pools[1]._try_start(label)
            if slot is not None:
                slot.close()
            return slot is not None

    def test_a_start_needs_room_for_its_own_peak_as_well(self):
        running, large, small = (pm_plans_verify.reserved_memory_mb(name, 0) for name in (
            "validate-implementation-readiness", "validate-audit-closure", "lint-path-refs"))
        self.assertLess(0, small)
        self.assertLess(small, large)
        room_beside_it = 6 * GIB + running
        self.assertFalse(self.started_beside_readiness("lint-path-refs", room_beside_it + small - 1))
        self.assertTrue(self.started_beside_readiness("lint-path-refs", room_beside_it + small))
        self.assertFalse(self.started_beside_readiness("validate-audit-closure", room_beside_it + small))
        self.assertFalse(self.started_beside_readiness("validate-audit-closure", room_beside_it + large - 1))
        self.assertTrue(self.started_beside_readiness("validate-audit-closure", room_beside_it + large))

    def test_a_slot_whose_reservation_cannot_be_written_is_held_and_given_back(self):
        import contextlib
        import errno
        import io

        class FullDisk(io.FileIO):
            def write(self, _data):
                raise OSError(errno.ENOSPC, "No space left on device")

        pool = self.pool(1, headroom_mb=2 * GIB)
        said = io.StringIO()
        with mock.patch.object(Path, "open", lambda path, *_mode, **_how: FullDisk(path, "a+")), \
                contextlib.redirect_stderr(said), pool.hold("lint-path-refs"):
            self.assertEqual(self.pool(1, headroom_mb=2 * GIB)._running_reservations(), [2 * GIB])
        self.assertEqual(self.pool(1)._running_reservations(), [])
        self.assertIn("lint-path-refs", said.getvalue())
        self.assertIn("No space left on device", said.getvalue())
        with pool.hold("lint-path-refs"):
            self.assertEqual(self.pool(1)._running_reservations(), [pm_plans_verify.reserved_memory_mb("lint-path-refs", 0)])

    def test_a_validator_larger_than_the_free_memory_still_starts_when_nothing_runs(self):
        pool = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 1)
        with pool.hold("validate-audit-closure"):
            self.assertEqual(len(pool._running_reservations()), 1)

    def test_a_large_measured_validator_holds_back_the_next_start(self):
        import contextlib
        import io

        pools = [self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 7 * GIB) for _ in range(2)]
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors), pools[0].hold("validate-implementation-readiness"):
            self.assertIsNone(pools[1]._try_start("lint-path-refs"))
        peak_mb = pm_plans_verify.measured_cost("validate-implementation-readiness", "peak_memory_mb")
        self.assertGreater(peak_mb, GIB)
        own_mb = pm_plans_verify.measured_cost("lint-path-refs", "peak_memory_mb")
        self.assertIn(f"+ {own_mb / 1024:.1f} GiB for this one, need {(6 * GIB + peak_mb + own_mb) / 1024:.1f} GiB",
                      errors.getvalue())

    def test_a_measured_start_needs_no_settle_time(self):
        slept = []
        pools = [self.pool(2, sleep=slept.append, settle_seconds=10.0) for _ in range(2)]
        with pools[0].hold("lint-path-refs"), pools[1].hold("lint-path-refs"):
            self.assertEqual(slept, [])

    def test_a_held_back_start_says_so_once_a_minute(self):
        import contextlib
        import io

        clock = {"now": 0.0}

        def sleep(seconds):
            clock["now"] += seconds

        def pool():
            return self.pool(2, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 5 * GIB,
                             sleep=sleep, clock=lambda: clock["now"])

        outer, inner = pool(), pool()
        lines = []
        with outer.hold("outer"):
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                # hold() calls _try_start, then sleeps 0.25 s, until it can start.
                for _ in range(241):
                    self.assertIsNone(inner._try_start("inner"))
                    sleep(pm_plans_verify.START_RETRY_SECONDS)
        lines = [line for line in errors.getvalue().splitlines() if "holding back" in line]
        self.assertEqual(len(lines), 2, errors.getvalue())
        self.assertIn("need 10.0 GiB", lines[0])
        self.assertIn("1 running validator(s)", lines[0])

    def test_the_budget_is_shared_by_every_holder_in_one_process(self):
        import threading

        active = {"now": 0, "peak": 0}
        lock = threading.Lock()

        def work():
            with self.pool(2).hold("probe"):
                with lock:
                    active["now"] += 1
                    active["peak"] = max(active["peak"], active["now"])
                time.sleep(0.05)
                with lock:
                    active["now"] -= 1

        threads = [threading.Thread(target=work) for _ in range(6)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=60)
        self.assertGreater(active["peak"], 1)
        self.assertLessEqual(active["peak"], 2)

    def test_the_budget_is_shared_across_processes(self):
        script = self.directory.parent / "slot_probe.py"
        script.write_text(SLOT_PROBE.replace("__MODULE__", repr(str(MODULE_PATH))), encoding="utf-8")
        events = self.directory.parent / "events.log"
        env = dict(os.environ, **{pm_plans_verify.SLOTS_DIR_ENV: str(self.directory),
                                  pm_plans_verify.SLOTS_COUNT_ENV: "2",
                                  pm_plans_verify.MEMORY_FLOOR_MB_ENV: "0",
                                  pm_plans_verify.START_SETTLE_SECONDS_ENV: "0"})
        processes = [subprocess.Popen([sys.executable, str(script), str(events), "0.4"],
                                      cwd=ROOT, env=env) for _ in range(4)]
        self.assertEqual([process.wait(timeout=60) for process in processes], [0, 0, 0, 0])
        spans = []
        for line in events.read_text(encoding="utf-8").splitlines():
            kind, at, pid = line.split()
            spans.append((float(at), 1 if kind == "start" else -1))
        active = peak = 0
        for _at, change in sorted(spans):
            active += change
            peak = max(peak, active)
        self.assertEqual(peak, 2)

    def test_memory_below_the_floor_holds_the_second_start_and_says_so(self):
        import contextlib
        import io

        outer = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 5 * GIB)
        inner = self.pool(4, floor_mb=6 * GIB, headroom_mb=2 * GIB, available=lambda: 5 * GIB)
        errors = io.StringIO()
        with outer.hold("a-validator-nobody-measured"):
            with contextlib.redirect_stderr(errors):
                self.assertIsNone(inner._try_start("validate-plan-graph"))
        self.assertIn("holding back validate-plan-graph", errors.getvalue())
        own_mb = pm_plans_verify.measured_cost("validate-plan-graph", "peak_memory_mb")
        self.assertIn(f"need {(8 * GIB + own_mb) / 1024:.1f} GiB", errors.getvalue())

    def test_a_permanent_flock_error_refuses_start_without_retrying(self):
        import errno

        retry = mock.Mock(side_effect=AssertionError("retried a permanent lock failure"))
        pool = self.pool(2, sleep=retry)
        fcntl = pool.fcntl
        real_flock = fcntl.flock
        for fail_start in (True, False):
            with self.subTest(fail_start=fail_start):
                def lock(fd, mode):
                    if fail_start or mode & fcntl.LOCK_NB:
                        raise OSError(errno.ENOLCK, "No locks available")
                    return real_flock(fd, mode)

                with mock.patch.object(fcntl, "flock", side_effect=lock), \
                        self.assertRaisesRegex(RuntimeError, "shared validator budget.*No locks available"):
                    with pool.hold("probe"):
                        self.fail("started without a working lock")
        retry.assert_not_called()

    def test_a_missing_slot_directory_refuses_start(self):
        pool = pm_plans_verify.ValidatorSlots(
            self.directory / "absent", 2, 0, fcntl_module=__import__("fcntl"))
        with self.assertRaisesRegex(RuntimeError, "shared validator budget"):
            with pool.hold("probe"):
                self.fail("started without a working lock")

    def test_a_standalone_run_has_no_budget(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(pm_plans_verify.ValidatorSlots.from_environment())

    def test_the_environment_carries_the_headroom_and_the_settle(self):
        with mock.patch.dict(os.environ, {
                pm_plans_verify.SLOTS_DIR_ENV: str(self.directory),
                pm_plans_verify.SLOTS_COUNT_ENV: "4",
                pm_plans_verify.MEMORY_FLOOR_MB_ENV: "6144",
                pm_plans_verify.MEMORY_HEADROOM_MB_ENV: "1024",
                pm_plans_verify.START_SETTLE_SECONDS_ENV: "2.5"}, clear=True):
            pool = pm_plans_verify.ValidatorSlots.from_environment()
        self.assertEqual((pool.count, pool.floor_mb, pool.headroom_mb, pool.settle_seconds),
                         (4, 6144, 1024, 2.5))
        with mock.patch.dict(os.environ, {pm_plans_verify.SLOTS_DIR_ENV: str(self.directory),
                                          pm_plans_verify.SLOTS_COUNT_ENV: "4"}, clear=True):
            pool = pm_plans_verify.ValidatorSlots.from_environment()
        self.assertEqual(pool.headroom_mb, pm_plans_verify.DEFAULT_MEMORY_HEADROOM_MB)
        self.assertEqual(pool.settle_seconds, pm_plans_verify.DEFAULT_START_SETTLE_SECONDS)

    def test_the_standalone_aggregate_runs_one_subcheck_at_a_time(self):
        import argparse

        self.assertEqual(pm_plans_verify.default_jobs(), 1)
        self.assertEqual(pm_plans_verify.aggregate_jobs(argparse.Namespace()), 1)
        self.assertEqual(pm_plans_verify.aggregate_jobs(argparse.Namespace(jobs=4)), 4)
        self.assertEqual(pm_plans_verify.aggregate_jobs(argparse.Namespace(jobs=99)), pm_plans_verify.MAX_JOBS)


class SlotWaitAndTimeoutTests(unittest.TestCase):
    """Deep review 2, D2-2: waiting for a start is outside the subcheck's own bound.

    The slot is taken inside `_run_subprocess_check` before `run_validator_subprocess` opens the
    process, so a validator held back for longer than its bound still gets the whole bound once it
    runs; the timeout clock starts at Popen.
    """

    def test_a_slot_wait_does_not_count_against_the_subcheck_timeout(self):
        import argparse
        import contextlib

        @contextlib.contextmanager
        def held(seconds):
            time.sleep(seconds)
            yield

        with tempfile.TemporaryDirectory() as scratch:
            stub = Path(scratch) / "quick_subcheck.py"
            write_stub_validator(
                stub,
                "import json, sys\n"
                "path = sys.argv[sys.argv.index('--report') + 1]\n"
                "json.dump({'status': 'pass', 'failures': []}, open(path, 'w'))\n",
            )
            started = time.monotonic()
            with mock.patch.object(pm_plans_verify.sys, "executable", str(stub)), \
                    mock.patch.object(pm_plans_verify, "validator_slot", lambda name: held(1.5)):
                _name, report = pm_plans_verify.run_named_check(
                    "json_syntax", pm_plans_verify.cmd_json_syntax, argparse.Namespace(),
                    progress=False, timeout_seconds=1)
        elapsed = time.monotonic() - started
        self.assertEqual((report["status"], report["failures"]), ("pass", []))
        self.assertGreaterEqual(elapsed, 1.5, "the wait did not happen, so this proves nothing")
        self.assertLess(elapsed, 8.0)


class AuditClosureCompleteExportTests(unittest.TestCase):
    """cmd_validate_audit_closure emits every pm-audit-closure.py error without a 200 cap."""

    def _run_closure_with_raw_report(self, raw_report: dict, registry_rows: list[dict]) -> dict:
        import argparse

        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            registry = root / "Plans" / ".audits" / "_semantic_closure_registry.jsonl"
            registry.parent.mkdir(parents=True)
            registry.write_text(
                "".join(json.dumps(row, sort_keys=True) + "\n" for row in registry_rows),
                encoding="utf-8",
            )
            fake_proc = subprocess.CompletedProcess(
                args=["python3", "scripts/pm-audit-closure.py", "validate"],
                returncode=1 if raw_report.get("errors") else 0,
                stdout=json.dumps(raw_report),
                stderr="",
            )
            with (
                mock.patch.object(pm_plans_verify, "ROOT", root),
                mock.patch.object(pm_plans_verify, "run_validator_subprocess", return_value=(fake_proc, None)),
            ):
                return pm_plans_verify.cmd_validate_audit_closure(
                    argparse.Namespace(registry=str(registry), subcheck_timeout_seconds=60)
                )

    def test_cmd_validate_audit_closure_emits_all_errors_past_200_cap(self) -> None:
        errors = [
            f"Plans/.audits/_semantic_closure_registry.jsonl:{1000 + n}: "
            f"owner_evidence_hashes for Plans/Doc_{n:03d}.md#unit=U-{n:03d} is stale "
            f"(stored {'a' * 64}, current {'b' * 64})"
            for n in range(290)
        ]
        open_rows = [
            {"line": 1, "closure_id": "closure-reopened-001", "finding_key": "sfk-001", "closure_status": "reopened"}
        ]
        registry_rows = [
            {"closure_id": "closure-reopened-001", "finding_key": "sfk-001", "closure_status": "reopened"}
        ]
        raw_report = {
            "schema_id": "pm.audit_closure.validator_report.v1",
            "status": "fail",
            "errors": errors,
            "warnings": [],
            "audit_dirs": [],
            "registry": {
                "row_count": 1,
                "status_counts": {"reopened": 1},
                "open_rows": open_rows,
            },
        }
        report = self._run_closure_with_raw_report(raw_report, registry_rows)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(len(report["failures"]), 291)
        validator_errors = [f for f in report["failures"] if f["error"] == "audit_closure_validator_error"]
        self.assertEqual(len(validator_errors), 290)
        self.assertEqual([f["detail"] for f in validator_errors], errors)
        self.assertTrue(all(f["path"] == "Plans/.audits/_semantic_closure_registry.jsonl" for f in validator_errors))
        reopened = [f for f in report["failures"] if f["error"] == "audit_closure_reopened_rows_present"]
        self.assertEqual(len(reopened), 1)
        self.assertEqual(reopened[0]["row_count"], 1)

    def test_cmd_validate_audit_closure_replays_c_290_error_json_without_truncation(self) -> None:
        evidence = Path(
            "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/fix79/landcheck/"
            "validate-audit-closure-207887b456.json"
        )
        if not evidence.is_file():
            self.skipTest("stream C fix79 evidence JSON is not mounted here")
        raw_report = json.loads(evidence.read_text(encoding="utf-8"))
        open_rows = raw_report["registry"]["open_rows"]
        max_line = max(row["line"] for row in open_rows)
        by_line = {row["line"]: row for row in open_rows}
        registry_rows = [
            by_line.get(line, {"closure_id": f"pad-{line}", "finding_key": f"sfk-{line}", "closure_status": "repaired"})
            for line in range(1, max_line + 1)
        ]
        report = self._run_closure_with_raw_report(raw_report, registry_rows)
        self.assertEqual(len(raw_report["errors"]), 290)
        self.assertEqual(len(report["failures"]), 291)
        validator_errors = [f for f in report["failures"] if f["error"] == "audit_closure_validator_error"]
        self.assertEqual(len(validator_errors), 290)
        self.assertEqual(validator_errors[-1]["detail"], raw_report["errors"][-1])

    def test_cmd_validate_audit_closure_preserves_stable_shape_under_200(self) -> None:
        errors = [
            f"Plans/.audits/_semantic_closure_registry.jsonl:{10 + n}: "
            f"owner_evidence_hashes for Plans/Base.md is stale (stored {'a' * 64}, current {'b' * 64})"
            for n in range(39)
        ]
        open_rows = [
            {"line": 1, "closure_id": "closure-reopened-001", "finding_key": "sfk-001", "closure_status": "reopened"}
        ]
        registry_rows = [
            {"closure_id": "closure-reopened-001", "finding_key": "sfk-001", "closure_status": "reopened"}
        ]
        raw_report = {
            "schema_id": "pm.audit_closure.validator_report.v1",
            "status": "fail",
            "errors": errors,
            "warnings": [],
            "audit_dirs": [],
            "registry": {"row_count": 1, "status_counts": {"reopened": 1}, "open_rows": open_rows},
        }
        report = self._run_closure_with_raw_report(raw_report, registry_rows)
        self.assertEqual(len(report["failures"]), 40)
        self.assertEqual(
            report["failures"][0],
            {
                "path": "Plans/.audits/_semantic_closure_registry.jsonl",
                "error": "audit_closure_validator_error",
                "detail": errors[0],
            },
        )
        self.assertEqual(report["failures"][-1]["error"], "audit_closure_reopened_rows_present")

    def test_run_gates_help_advertises_complete_closure_export_capability(self) -> None:
        for columns in ("60", "80", "120"):
            with self.subTest(columns=columns):
                proc = subprocess.run(
                    [sys.executable, "-B", str(MODULE_PATH), "run-gates", "--help"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "COLUMNS": columns},
                    check=True,
                )
                self.assertIn("landing_closure_export_v1", proc.stdout)
