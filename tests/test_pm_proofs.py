from __future__ import annotations

import contextlib
import dataclasses
import importlib.util
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("pm_proofs_under_test", ROOT / "scripts/pm-proofs.py")
runner = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = runner
spec.loader.exec_module(runner)
import pm_proof_catalog as catalog

PASSES = "report(dict(killed=3, total=3))"


class ProofRunnerTests(unittest.TestCase):
    def setUp(self):
        kept = tempfile.TemporaryDirectory()
        self.addCleanup(kept.cleanup)
        self.root = Path(kept.name)
        (self.root / "scripts").mkdir()
        self.scratch = self.root / "scratch"
        self.scratch.mkdir()

    def proof(self, name, body, **given):
        path = self.root / "scripts" / given.pop("script", f"pm-{name}-mutations.py")
        path.write_text(textwrap.dedent('''
            import json, os, subprocess, sys, time
            def report(value): open(sys.argv[1], "w").write(json.dumps(value))
            if __name__ == "__main__":
        ''') + textwrap.indent(textwrap.dedent(body), "    ") + "\n")
        fixed = dict(at_least=3, memory_mb=400, tally=catalog.counted("killed", "total"))
        return catalog.Proof(name, f"scripts/{path.name}", (("{scratch}/report.json",),), **{**fixed, **given})

    def run_all(self, *proofs, argv=(), not_a_proof=None, no_row_yet=()):
        printed = io.StringIO()
        saved = self.root / "results.json"
        previous = {number: signal.getsignal(number) for number in (signal.SIGINT, signal.SIGTERM)}
        try:
            with contextlib.redirect_stdout(printed):
                code = runner.main(["--scratch", str(self.scratch), "--json", str(saved), *argv],
                                   root=self.root, proofs=proofs, not_a_proof=not_a_proof or {}, no_row_yet=no_row_yet)
        finally:
            for number, handler in previous.items():
                signal.signal(number, handler)
        rows = {row["name"]: row for row in json.loads(saved.read_text())}
        left = {path.name for path in self.scratch.iterdir()}
        self.assertEqual({name for name in left if not name.startswith("pm-proof-red-")}, set())
        for name, row in rows.items():
            self.assertEqual(f"pm-proof-red-{name}-{os.getpid()}" in left, row["ran"] and not row["green"], row)
        return code, rows, printed.getvalue()

    def assert_red(self, proof, reason, **given):
        code, rows, printed = self.run_all(self.proof("good", PASSES), proof, **given)
        self.assertEqual(code, 1)
        self.assertTrue(rows["good"]["green"], rows["good"])
        self.assertFalse(rows[proof.name]["green"])
        self.assertIn(reason, rows[proof.name]["reason"])
        self.assertIn(f"RED   {proof.name}", printed)
        return rows[proof.name]

    def test_a_complete_proof_is_green_with_its_cost(self):
        code, rows, printed = self.run_all(self.proof("good", "held = bytearray(60_000_000)\nsum(range(9_000_000))\n" + PASSES))
        self.assertEqual(code, 0)
        self.assertEqual((rows["good"]["killed"], rows["good"]["total"]), (3, 3))
        self.assertGreater(rows["good"]["cpu_seconds"], 0.05)
        self.assertGreater(rows["good"]["memory_mb"], 50)
        self.assertRegex(printed, r"green good +3 of 3 killed +\d+ s +\d+ CPU s +\d+ MB")

    def test_a_fault_nobody_caught_is_red(self):
        self.assert_red(self.proof("weak", "report(dict(killed=2, total=3))"), "1 planted faults were not caught")

    def test_a_red_proof_keeps_the_reports_that_name_its_faults_until_it_is_green(self):
        weak = "report(dict(killed=2, total=3, missed=['W7'])); os.mkdir(os.path.dirname(sys.argv[1]) + '/work')"
        row = self.assert_red(self.proof("weak", weak), "pm-proof-red-weak")
        kept = Path(row["reason"].rpartition(": ")[2])
        self.assertEqual(sorted(path.name for path in kept.iterdir()), ["output.txt", "report.json"])
        self.assertEqual(json.loads((kept / "report.json").read_text())["missed"], ["W7"])
        self.assertEqual(self.run_all(self.proof("good", PASSES), self.proof("weak", PASSES))[0], 0)

    def test_the_results_so_far_are_saved_while_another_proof_still_runs(self):
        saved = self.root / "results.json"
        waits = f"""
            until = time.monotonic() + 20
            while time.monotonic() < until and not any(row["green"] for row in json.load(open({str(saved)!r}))): time.sleep(0.05)
            report(dict(killed=int(time.monotonic() < until), total=1))
        """
        code, rows, _printed = self.run_all(self.proof("quick", PASSES), self.proof("long", waits, at_least=1))
        self.assertEqual((code, rows["long"]["killed"]), (0, 1), rows["long"])

    def test_a_dead_baseline_is_red_even_when_the_script_exits_zero(self):
        for name, value in (("dead", dict(baseline_clean=False, killed=3, total=3)),
                            ("deader", dict(baseline="baseline_fail", killed=3, total=3))):
            with self.subTest(name):
                self.assert_red(self.proof(name, f"report({value!r})"), "the unchanged copy already fails")

    def test_a_proof_that_was_not_found_is_red(self):
        gone = self.proof("gone", PASSES)
        (self.root / gone.script).unlink()
        self.assertFalse(self.assert_red(gone, "not found")["ran"])

    def test_a_proof_without_a_report_is_red(self):
        self.assert_red(self.proof("silent", "pass"), "no readable report")

    def test_a_report_that_lost_its_counts_is_red(self):
        self.assert_red(self.proof("vague", "report(dict(status='pass'))"), "has no killed")

    def test_a_failing_exit_is_red_although_the_counts_agree(self):
        self.assert_red(self.proof("crash", PASSES + "\nprint('why')\nsys.exit(7)"), "exit 7: why")

    def test_a_proof_that_is_killed_after_a_good_report_is_red(self):
        self.assert_red(self.proof("killed", PASSES + "\nsys.stdout.flush()\nos.kill(os.getpid(), 9)"), "exit -9")

    def test_a_short_use_of_too_much_memory_is_red_when_nobody_saw_it(self):
        with mock.patch.object(runner, "MEMORY_SAMPLE_SECONDS", 60):
            self.assert_red(self.proof("spike", "held = bytearray(300_000_000)\n" + PASSES, memory_mb=120), "of its 120 MB")

    def test_a_proof_that_cannot_be_watched_is_stopped_and_red(self):
        def unavailable(_group):
            raise subprocess.CalledProcessError(1, "ps")

        with mock.patch.object(runner, "MEMORY_SAMPLE_SECONDS", 0.05), mock.patch.object(runner, "group_memory_mb", unavailable):
            _code, rows, _printed = self.run_all(self.proof("unseen", "time.sleep(60)"))
        self.assertIn("could not be watched", rows["unseen"]["reason"])
        self.assertLess(rows["unseen"]["seconds"], 30)

    def start_run(self, folder, name, body):
        here = self.root / folder
        here.mkdir()
        proof = self.proof(name, body)
        program = here / "run.py"
        program.write_text(textwrap.dedent(f"""
            import importlib.util, pathlib, sys
            sys.path.insert(0, {str(ROOT / "scripts")!r})
            spec = importlib.util.spec_from_file_location("runner", {str(ROOT / "scripts/pm-proofs.py")!r})
            runner = importlib.util.module_from_spec(spec); sys.modules["runner"] = runner; spec.loader.exec_module(runner)
            import pm_proof_catalog as catalog
            kinds = [catalog.Proof(name, script, (("{{scratch}}/report.json",),), catalog.counted("killed", "total"), 3, 400)
                     for name, script in {[(proof.name, proof.script), ("good", self.proof("good", PASSES).script)]!r}]
            sys.exit(runner.main(["--scratch", {str(self.scratch)!r}, "--json", {str(here / "results.json")!r}, "--jobs", "1"],
                                 root=pathlib.Path({str(self.root)!r}), proofs=tuple(kinds), not_a_proof={{}}, no_row_yet=()))
        """))
        return subprocess.Popen([sys.executable, "-B", str(program)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT), here / "results.json"

    def test_two_runs_at_once_with_the_same_red_proof_both_keep_their_results_and_reports(self):
        meets = f"""
            open({str(self.root)!r} + "/here-" + str(os.getpid()), "w").close()
            while len([name for name in os.listdir({str(self.root)!r}) if name.startswith("here-")]) < 2: time.sleep(0.02)
            report(dict(killed=2, total=3))
        """
        runs = [self.start_run(folder, "weak", meets) for folder in ("one", "two")]
        kept = set()
        for run, saved in runs:
            printed = run.communicate(timeout=60)[0].decode()
            rows = {row["name"]: row for row in json.loads(saved.read_text())}
            self.assertEqual((run.returncode, rows["good"]["green"], rows["weak"]["green"]), (1, True, False), printed)
            kept.add(rows["weak"]["reason"].rpartition(": ")[2])
        self.assertEqual(len(kept), 2)

    def test_a_stopped_run_ends_with_an_error_and_names_what_never_ran(self):
        started = self.root / "started"
        os.mkfifo(started)
        run, saved = self.start_run("stopped", "long", f"open({str(started)!r}, 'w').close(); time.sleep(60)")
        self.addCleanup(run.stdout.close)
        started.read_text()
        run.terminate()
        self.assertEqual(run.wait(30), 128 + signal.SIGTERM)
        rows = {row["name"]: row for row in json.loads(saved.read_text())}
        self.assertEqual({name: row["green"] for name, row in rows.items() if not row["green"]}, {"long": False} | (
            {} if rows["good"]["green"] else {"good": False}))
        self.assertIn("not run", rows["long"]["reason"])

    def test_a_proof_without_a_row_yet_is_named_and_never_counts(self):
        self.proof("waiting", PASSES, script="pm-waiting-guard-tables.py")
        code, rows, _printed = self.run_all(self.proof("good", PASSES))
        self.assertIn("not in the catalog", rows["scripts/pm-waiting-guard-tables.py"]["reason"])
        code, rows, printed = self.run_all(self.proof("good", PASSES), no_row_yet=("scripts/pm-waiting-guard-tables.py",))
        self.assertEqual((code, rows["scripts/pm-waiting-guard-tables.py"]["green"]), (1, False))
        self.assertIn("RED   scripts/pm-waiting-guard-tables.py", printed)

    def test_fewer_faults_than_before_is_red(self):
        self.assert_red(self.proof("thin", "report(dict(killed=2, total=2))"), "only 2 planted faults, it had 3")

    def test_a_proof_script_nobody_listed_is_red(self):
        self.proof("stray", PASSES)
        code, rows, _printed = self.run_all(self.proof("good", PASSES))
        self.assertEqual(code, 1)
        self.assertIn("not in the catalog", rows["scripts/pm-stray-mutations.py"]["reason"])
        code, _rows, _printed = self.run_all(self.proof("good", PASSES),
                                             not_a_proof={"scripts/pm-stray-mutations.py": "for this test"})
        self.assertEqual(code, 0)

    def test_a_proof_left_out_by_choice_is_red(self):
        code, rows, _printed = self.run_all(self.proof("good", PASSES), self.proof("rest", PASSES), argv=["--only", "good"])
        self.assertEqual(code, 1)
        self.assertTrue(rows["good"]["green"])
        self.assertEqual((rows["rest"]["green"], rows["rest"]["ran"]), (False, False))

    def test_a_proof_over_its_memory_is_stopped_with_its_children(self):
        mark = self.root / "alive"
        body = f"""
            subprocess.Popen([sys.executable, "-c", "import time,pathlib; held = bytearray(200_000_000); time.sleep(6); pathlib.Path({str(mark)!r}).touch()"])
            time.sleep(6)
            report(dict(killed=3, total=3))
        """
        started = time.monotonic()
        self.assert_red(self.proof("greedy", body, memory_mb=120), "of its 120 MB")
        self.assertLess(time.monotonic() - started, 6)
        self.assertFalse(mark.exists())

    def test_a_proof_that_needs_more_than_the_limit_is_red_and_not_run(self):
        self.assertFalse(self.assert_red(self.proof("large", PASSES, memory_mb=7000), "limit is 6000 MB")["ran"])

    def test_a_proof_waits_while_another_one_uses_the_memory(self):
        body = "time.sleep(0.5); report(dict(killed=1, total=1))"
        proofs = [self.proof(name, body, memory_mb=600) for name in ("first", "second")]
        code, rows, _printed = self.run_all(*(dataclasses.replace(proof, at_least=1) for proof in proofs),
                                            argv=["--memory-mb", "1000"])
        self.assertEqual((code, rows["first"]["ran"], rows["second"]["ran"]), (0, True, True), rows)

    def test_a_proof_takes_no_more_processes_than_the_limit(self):
        for limit, given in ((1, 1), (2, 2), (4, 2)):
            with self.subTest(limit):
                proof = self.proof("wide", "report(dict(killed=int(sys.argv[-1]), total=int(sys.argv[-1])))", jobs=2)
                proof = dataclasses.replace(proof, at_least=1, steps=((*proof.steps[0], "{jobs}"),))
                code, rows, _printed = self.run_all(proof, argv=["--jobs", str(limit)])
                self.assertEqual((code, rows["wide"]["total"]), (0, given), rows["wide"])

    def test_a_limit_of_no_process_runs_nothing(self):
        _code, rows, _printed = self.run_all(self.proof("good", PASSES), argv=["--jobs", "0"])
        self.assertEqual((rows["good"]["green"], rows["good"]["ran"]), (False, False))

    def test_a_proof_that_never_ends_is_stopped(self):
        self.assert_red(self.proof("stuck", "time.sleep(60)"), "did not finish in time", argv=["--limit-minutes", "0.05"])

    def test_reservations_never_pass_the_limits_and_still_overlap(self):
        shared, lock = runner.Reservations(1000, 3), threading.Lock()
        together = threading.Barrier(2, timeout=20)
        held, most = [], []

        def hold(memory_mb, jobs, meet):
            with shared.held(catalog.Proof("x", "x", (), None, 1, memory_mb, jobs)):
                with lock:
                    held.append((memory_mb, jobs))
                    most.append((sum(m for m, _j in held), sum(j for _m, j in held)))
                if meet:
                    together.wait()
                with lock:
                    held.remove((memory_mb, jobs))

        threads = [threading.Thread(target=hold, args=given)
                   for given in ((400, 1, True), (400, 1, True), (900, 1, False), (100, 3, False))]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
        self.assertEqual(len(most), 4)
        self.assertTrue(all(memory <= 1000 and jobs <= 3 for memory, jobs in most), most)
        self.assertGreaterEqual(max(memory for memory, _jobs in most), 800)


class CatalogTests(unittest.TestCase):
    def test_every_proof_script_of_this_repository_is_listed_once(self):
        self.assertEqual(catalog.unlisted_scripts(ROOT, catalog.PROOFS, (*catalog.NOT_A_PROOF, *catalog.NO_ROW_YET)), [])
        self.assertEqual([p.script for p in catalog.PROOFS if not (ROOT / p.script).is_file()], [])
        self.assertEqual([script for script in catalog.NOT_A_PROOF if not (ROOT / script).is_file()], [])
        self.assertEqual(len({p.name for p in catalog.PROOFS}), len(catalog.PROOFS))

    def test_the_list_of_proofs_without_a_row_only_gets_shorter(self):
        lanes = ("card2", "collab", "dch", "dcw", "dg6a", "dg6b", "ds", "ds15", "dt", "executor", "filemanager", "filesafe",
                 "goal-gc", "grr", "memory", "runtime-artifact", "s2", "small-owner", "w3a", "w3b", "w3c", "w3f", "w3g", "w3h")
        self.assertLessEqual(set(catalog.NO_ROW_YET), {f"scripts/pm-{lane}-guard-tables.py" for lane in lanes})
        self.assertEqual(set(catalog.NO_ROW_YET) & {proof.script for proof in catalog.PROOFS}, set())
        self.assertEqual([script for script in catalog.NO_ROW_YET if not (ROOT / script).is_file()], [])

    def test_every_reader_refuses_what_its_script_writes_for_a_failure(self):
        def tally(reader, name, value):
            with tempfile.TemporaryDirectory() as folder:
                Path(folder, name).write_text(json.dumps(value))
                return reader(Path(folder))

        self.assertEqual(tally(catalog.bsd_groups, "report.json",
                               {"groups": {"own": {"killed": 1, "total": 2}, "recheck": {"killed": 3, "total": 3}}}), (4, 5))
        with self.assertRaisesRegex(catalog.ProofError, "unchanged copy"):
            tally(catalog.bsd_groups, "report.json", {"status": "fail", "baseline_errors": ["x"]})
        self.assertEqual(tally(catalog.bsd_derivations, "report.json", {"counts": {
            "killed": 5, "killed_joint": 2, "gate": 4, "entailed": 1, "not_mutated": 1, "survived": 1, "controls_changed": 1}}), (7, 9))
        with self.assertRaisesRegex(catalog.ProofError, "unchanged copy"):
            tally(catalog.datetime_mutations, "report.json", {"intact_failures": ["x"], "intact_errors": [], "totals": {}})
        self.assertEqual(tally(catalog.certification_mutations, "mutations.json", {
            "killed": 3, "mutations": [1, 2, 3, 4, 5, 6], "expected_invalid_diagnostics": ["a", "b"]}), (3, 4))
        self.assertEqual(tally(catalog.schema_mutations, "schema-mutations.json", {
            "killed": 1, "invalid": 1, "mutations": [{"status": "killed"}, {"status": "INVALID"}]}), (1, 2))
        self.assertEqual(tally(catalog.certification_isolation, "guard-summary.json", {
            "tables": [{"proved": ["a"], "unproved": ["b"]}, {"proved": ["c"], "unproved": []}]}), (2, 3))
        self.assertEqual(tally(catalog.guard_rows, "summary.json", {
            "proved": 7, "rows": 9, "unproved_with_proof": {"a": "written"}}), (7, 8))
        self.assertEqual(tally(catalog.trials, "report.json", {"cases": [{"passed": True}, {"passed": False}]}), (1, 2))
        done, suites = tally(catalog.orchestrator_suites, "none.json", {})
        self.assertEqual(done, 0)
        self.assertGreaterEqual(suites, 132)


if __name__ == "__main__":
    unittest.main()
