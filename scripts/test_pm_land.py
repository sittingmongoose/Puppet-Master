"""Remote check and read-only receipt verification with private Git fixtures."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("pm_land", Path(__file__).with_name("pm-land.py"))
land = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(land)

_REAL_SUBPROCESS_RUN = subprocess.run
_REAL_SUBPROCESS_POPEN = subprocess.Popen
_REAL_OS_SYSTEM = os.system
_REAL_OS_STAT = os.stat
_REAL_OS_OPEN = os.open
_REAL_PATH_OPEN = Path.open
_REAL_LOCK_DIR = str(land.LOCK_DIR)
_SSH_GUARDS = []


def _ssh_command(argv, shell=False):
    if isinstance(argv, str):
        parts = shlex.split(argv) if shell else []
    elif isinstance(argv, (list, tuple)) and argv:
        parts = [str(argv[0])]
    else:
        parts = []
    return bool(parts) and Path(parts[0]).name == "ssh"


def _guarded_subprocess_run(argv, *args, **kwargs):
    if _ssh_command(argv, kwargs.get("shell")):
        raise AssertionError(f"test started a real ssh subprocess: {argv}")
    return _REAL_SUBPROCESS_RUN(argv, *args, **kwargs)


def _guarded_subprocess_popen(argv, *args, **kwargs):
    if _ssh_command(argv, kwargs.get("shell")):
        raise AssertionError(f"test started a real ssh subprocess: {argv}")
    return _REAL_SUBPROCESS_POPEN(argv, *args, **kwargs)


def _guarded_os_system(command):
    if _ssh_command(command, True):
        raise AssertionError(f"test started a real ssh subprocess: {command}")
    return _REAL_OS_SYSTEM(command)


def _guarded_os_stat(path,*args,**kwargs):
    if str(path).startswith(_REAL_LOCK_DIR):
        raise AssertionError(f"test read the real landing lock: {path}")
    return _REAL_OS_STAT(path,*args,**kwargs)


def _guarded_os_open(path,*args,**kwargs):
    if str(path).startswith(_REAL_LOCK_DIR):
        raise AssertionError(f"test read the real landing lock: {path}")
    return _REAL_OS_OPEN(path,*args,**kwargs)


def _guarded_path_open(path,*args,**kwargs):
    if str(path).startswith(_REAL_LOCK_DIR):
        raise AssertionError(f"test read the real landing lock: {path}")
    return _REAL_PATH_OPEN(path,*args,**kwargs)


def setUpModule():
    for target, replacement in ((patch.object(subprocess, "run", side_effect=_guarded_subprocess_run), None),
                                (patch.object(subprocess, "Popen", side_effect=_guarded_subprocess_popen), None),
                                (patch.object(os, "system", side_effect=_guarded_os_system), None),
                                (patch.object(os, "stat", side_effect=_guarded_os_stat), None),
                                (patch.object(os, "open", side_effect=_guarded_os_open), None),
                                (patch.object(Path, "open", _guarded_path_open), None)):
        target.start()
        _SSH_GUARDS.append(target)


def tearDownModule():
    for guard in reversed(_SSH_GUARDS):
        guard.stop()
    _SSH_GUARDS.clear()


# The setsid cleanup tests scan the real /proc. Scope the test worker's process inventory
# to the fixture: descendants of the test process or the long-job runner, plus members of
# the job's process group/session. Unrelated host processes (an unreadable
# /proc/<pid>/environ among them) must not decide the fixture's cleanup. Production keeps
# the full scan and its conservative unreadable-means-unverified behaviour.
_FIXTURE_PROC_SCOPE = '''
_fixture_real_listdir = os.listdir
def _fixture_proc_pids(entries):
    stats = {}
    for entry in entries:
        if entry.isdigit():
            try:
                fields = Path(f"/proc/{entry}/stat").read_text(encoding="utf-8", errors="replace").rsplit(")", 1)[1].split()
                stats[int(entry)] = (int(fields[1]), int(fields[2]), int(fields[3]))
            except (OSError, IndexError, ValueError):
                continue
    roots = {FIXTURE_TEST_PID}
    groups, sessions = set(), set()
    try:
        meta = read_json(proc_file(worktree_path(None)))
        job_dir = Path(meta["long_job_dir"])
        run = read_json(job_dir / "run.json")
        job = read_json(job_dir / "job.json")
        runner = run.get("runner_pid") or job.get("runner_pid")
        if type(runner) is int and runner > 0:
            roots.add(runner)
        for value in (run.get("pgid") or runner, meta.get("pgid")):
            if type(value) is int and value > 0:
                groups.add(value)
        for value in (runner, meta.get("sid")):
            if type(value) is int and value > 0:
                sessions.add(value)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    keep = set()
    for pid, (ppid, pgid, sid) in stats.items():
        if pgid in groups or sid in sessions:
            keep.add(pid)
            continue
        ancestor = pid
        for _ in range(64):
            if ancestor in roots:
                keep.add(pid)
                break
            parent = stats.get(ancestor)
            if parent is None or parent[0] <= 1 or parent[0] == ancestor:
                break
            ancestor = parent[0]
    return keep
def _fixture_listdir(path):
    entries = _fixture_real_listdir(path)
    if path == "/proc":
        keep = _fixture_proc_pids(entries)
        return [entry for entry in entries if not entry.isdigit() or int(entry) in keep]
    return entries
os.listdir = _fixture_listdir
'''


def said_by(*keys, files=("Plans/evidence.md",), said="1"):
    return {key: {"says": [said * 64] * keys.count(key), "files": {path: "2" * 64 for path in files}} for key in keys}


def file_a_readers_word(test, keys=("row one",), word=(), review=(), build=(), name="1"):
    record = land.read_json(test.path)
    writer = land.FILED_RUNS / "vm.lead/runs/2026-12-26"
    writer.mkdir(parents=True, exist_ok=True)
    said = land.FILED_RUNS / f"word-{name}.json"
    land.write_json(said, {
        "schema_id": land.READERS_WORD_SCHEMA, "commit": record["head"], "base": record["base"],
        "receipt": str(test.path), "receipt_sha256": land.file_hash(test.path), "report_sha256": record["report_sha256"],
        "rows": [{"key": key, "reason": "the new name is meant", "place": "Plans/evidence.md:1"} for key in keys], **dict(word)})
    built = {"schema": land.RUN_SCHEMA, "id": "vm.lead--build-1", "task": {"id": "the author", "type": "build"}, **dict(build)}
    land.write_json(writer / "vm.lead--build-1.json", built)
    run = {"schema": land.RUN_SCHEMA, "id": f"vm.lead--review-{name}", "task": {"id": "the reader", "type": "review"},
           "outcome": "done", "review": {"of": "vm.lead--build-1", "verdict": "fail"},
           "evidence": [{"label": "T3 thread", "path": "thread:the reader"},
                        {"label": f"reader's word on the blocking rows, SHA-256 {land.file_hash(said)}", "path": str(said)}],
           **dict(review)}
    filed = writer / f"vm.lead--review-{name}.json"
    land.write_json(filed, run)
    return filed


class LandingFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="test-pm-land-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.shared = self.root / "shared"
        self.clone = self.root / "clone"
        self.origin = self.root / "origin.git"
        self.remote = self.root / "worker-tree"
        self.evidence = self.root / "evidence"
        self.runs = self.evidence / "scratch/landing-remote"
        self.folder = self.runs / "fixture-run"
        self.folder.mkdir(parents=True)
        self.path = self.folder / "record.json"
        self.branch = "fix/topic"
        self.ref = "refs/heads/" + self.branch
        self.ignore_file = "Plans/.audits/ignored.txt"
        self.raw_capture = f"{land.RAW_LINK}/capture.jsonl"
        settings = dict(
            EVIDENCE=self.evidence, RUNS=self.runs, SHARED=self.shared, CLONE=self.clone,
            LOCK_DIR=self.evidence / "scratch/landing-lock",
            MACHINES={host: socket.gethostname() for host in land.HOSTS},
        )
        if hasattr(land, "LEASE_DIR"):
            settings["LEASE_DIR"] = self.evidence / "scratch/landing-lease"
        settings["FILED_RUNS"] = self.root / "agent-reports/v1/writers"
        self.filed = []
        patches = patch.multiple(land, **settings)
        patches.start()
        self.addCleanup(patches.stop)
        self.held = self.evidence / "scratch/landing-lock/held"
        self.write_holder()
        # The ignored-input guard applies json_syntax's own capture rule against this evidence root.
        verifier = patch.object(land.raw_capture_verifier(), "RAW_EVIDENCE_DIRECTORY", self.evidence)
        verifier.start()
        self.addCleanup(verifier.stop)
        path_patcher = patch.object(land, "worktree_path", return_value=self.remote)
        path_patcher.start()
        self.addCleanup(path_patcher.stop)
        # The host lock: a worker started here locks a folder of this fixture, and `check` sees a free host
        # without ssh unless a test says otherwise.
        self.host_locks = self.root / "host-locks"
        lock_env = patch.dict(os.environ, {land.HOST_LOCK_DIR_ENV: str(self.host_locks)})
        lock_env.start()
        self.addCleanup(lock_env.stop)
        probe = patch.object(land, "probe_host_lock", return_value={"free": True, "holder": None})
        self.probe = probe.start()
        self.addCleanup(probe.stop)

        self.git(self.shared, "init", "-b", "main")
        self.git(self.shared, "config", "user.email", "fixture@example.invalid")
        self.git(self.shared, "config", "user.name", "Landing fixture")
        self.git(self.shared, "config", "core.hooksPath", str(self.root / "no-hooks"))
        self.put(self.shared, ".gitignore", "/Plans/.audits/\n/tests/agent_packet_restrictions\n")
        self.put(self.shared, "tracked.txt", "first\n")
        self.put(self.shared, "Plans/evidence.md", "tracked input\n")
        self.put(self.shared, land.RAW_MANIFEST, json.dumps({"entries": [{"path": self.raw_capture}]}))
        self.git(self.shared, "add", "--", ".gitignore", "tracked.txt", "Plans/evidence.md", land.RAW_MANIFEST)
        self.git(self.shared, "commit", "-m", "base")
        self.base = land.revision(self.shared, "HEAD")
        self.put(self.shared, "tracked.txt", "topic\n")
        self.git(self.shared, "commit", "-am", "candidate")
        self.head = land.revision(self.shared, "HEAD")
        self.tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.shared, "branch", self.branch)
        self.git(self.shared, "clone", "--bare", str(self.shared), str(self.origin))
        self.git(self.origin, "update-ref", land.MAIN_REF, self.base, self.head)
        self.git(self.shared, "remote", "add", "origin", str(self.origin))
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "reset", "--keep", self.base)
        self.git(self.shared, "clone", str(self.origin), str(self.clone))
        self.git(self.clone, "config", "core.hooksPath", str(self.root / "no-hooks"))

        self.put(self.shared, self.ignore_file, "audit notes\n")
        self.put(self.shared, "Plans/.audits/whole/included.json", "{}\n")
        self.put(self.evidence / "raw", "capture.jsonl", "{}\n")
        (self.shared / land.RAW_LINK).symlink_to(self.evidence / "raw", target_is_directory=True)
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base)
        self.record = self.make_record(1)

    def git(self, repository, *args, **kwargs):
        repository.mkdir(parents=True, exist_ok=True)
        return land.git(repository, *args, **kwargs)

    def put(self, root, name, content):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def write_holder(self, text=None):
        self.held.mkdir(parents=True, exist_ok=True)
        (self.held / "holder.txt").write_text(
            f"agent: fixture\nbranch: {self.branch}\ntime: {land.iso()}\n" if text is None else text,
            encoding="utf-8")
        return self.held

    def make_record(self, code, **changes):
        report = self.folder / "landing-check.json"
        land.write_json(report, {"schema_id": "pm.landing_check.report.v1", "commit": self.head,
                                 "base": self.base, "blocking": int(code == 2),
                                 "blocking_rows": ["row one"] if code == 2 else [],
                                 "blocking_evidence": said_by("row one") if code == 2 else {},
                                 "subcheck_timeout_seconds": land.TIMEOUT})
        record = {"schema": 2, "host": "nas1", "machine": socket.gethostname(), "topic": self.ref,
                  "worktree": str(self.remote), "full": True, "clean": True, "job": land.job_name(self.folder),
                  "head": self.head, "tree": self.tree, "base": self.base, "exit_code": code,
                  "report": str(report), "report_sha256": land.file_hash(report),
                  "row_report": None,
                  "row_report_sha256": None,
                  "started_utc": "2026-11-21T15:00:00+00:00", "ended_utc": "2026-11-21T15:20:00+00:00",
                  "ignored_inputs": self.manifest, "shard_exit_code": 0}
        record.update(changes)
        land.write_json(self.path, record)
        witness = land.receipt_witness(self.folder)
        witness.parent.mkdir(exist_ok=True)
        witness.write_text(land.file_hash(self.path) + "\n", encoding="ascii")
        return record

    def let_a_reader_judge(self, *args, **changes):
        self.filed = [file_a_readers_word(self, *args, **changes)]

    def receipt_of_another_landing(self, base, head):
        folder = self.runs / f"landing-{head}"
        folder.mkdir(exist_ok=True)
        report = folder / "landing-check.json"
        land.write_json(report, {**land.read_json(self.folder / "landing-check.json"), "commit": head, "base": base})
        path = folder / "record.json"
        land.write_json(path, {**land.read_json(self.path), "head": head, "base": base, "job": land.job_name(folder),
                               "tree": land.revision(self.shared, head + "^{tree}"), "report": str(report),
                               "report_sha256": land.file_hash(report)})
        return path

    def issue_lease(self, lease=None, commit=None):
        lease = self.base if lease is None else lease
        commit = self.head if commit is None else commit
        try:
            holder = land.require_held_lock(land.LOCK_DIR, "verify")
        except land.Refusal:
            pass
        else:
            path = self.path if commit == self.head else LandingFixture.receipt_of_another_landing(self, lease, commit)
            land.record_publish_lease(land.LOCK_DIR, lease, commit, land.hold_identity(land.LOCK_DIR, holder),
                                      path, path.read_bytes(), self.filed)
        return lease, commit

    def publish(self, lease=None, commit=None, **kwargs):
        lease, commit = self.issue_lease(lease, commit)
        return land.publish_main(self.shared, lease, commit, **kwargs)

    def local_verify(self, host, *args, **kwargs):
        self.assertEqual(host, "nas1")
        self.assertEqual(args[:3], ("python3", "-B", "-"))
        self.assertIn("def verify_worker(", kwargs["input_text"])
        self.assertEqual(args[3:5], (str(self.folder), "nas1"))
        land.remote_verify(self.folder, args[5])
        return subprocess.CompletedProcess(args, 0, "", "")

    def verify(self, commit=None, base=None):
        with patch.object(land, "ssh", side_effect=self.local_verify):
            return land.verify_receipt(self.path, commit, base, filed_runs=self.filed)

    def cleanup(self, state="done", status_exit=0, **status):
        name = land.job_name(self.folder)
        unit = f"long-job-{name}-000000"
        real_command = land.command

        def local_status(args, **kwargs):
            if args[0] == "long-job":
                self.assertEqual(args, ["long-job", "status", name, "--json"])
                return subprocess.CompletedProcess(
                    args, status_exit, json.dumps([{"name": name, "attempt": 1, "via": "systemd",
                                                   "unit": unit, "state": state, "code": 0,
                                                   "ended": "2026-11-21T15:20:00+00:00", **status}]),
                    "no job named " + name
                    if status_exit else "")
            if args[0] == "systemctl":
                return subprocess.CompletedProcess(
                    args, 0, "LoadState=not-found\nActiveState=inactive\nSubState=dead\nControlGroup=\n", "")
            return real_command(args, **kwargs)

        with patch.object(land, "command", side_effect=local_status):
            land.remote_cleanup(self.folder, "nas1")

    def test_public_cli_accepts_only_the_documented_subcommands(self):
        script = Path(__file__).with_name("pm-land.py")
        result = subprocess.run(["python3", "-B", str(script), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("{check,verify,batch-status,batch-check,publish,copy-inputs}", result.stdout)
        for command, option, purpose in (
                ("check", "--renewed-certificate DIR", "the check judges the branch with it, and publish installs exactly that one"),
                ("verify", "--readers-word RUN", "names the reader's word on the blocking rows; once for each review")):
            with (patch.dict(os.environ, {"COLUMNS": "4000"}), redirect_stdout(io.StringIO()) as told,
                  self.assertRaisesRegex(SystemExit, "^0$")):
                land.main([command, "--help"])
            self.assertRegex(told.getvalue(), f"\n  {option}\\s+.*{purpose}")
        for removed in ("run", "inventory", "preflight", "fetch-main", "push-main", "_remote"):
            with self.subTest(command=removed):
                result = subprocess.run(["python3", "-B", str(script), removed], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn("invalid choice", result.stderr)

    def test_check_defaults_to_nas1_and_supports_1070ti(self):
        for flags, host in (([], "nas1"), (["--on", "1070ti"], "1070ti")):
            with self.subTest(host=host), patch.object(land, "check_topic", return_value=0) as check:
                self.assertEqual(land.main(["check", self.branch, *flags]), 0)
                self.assertEqual(check.call_args.args[1:], (self.branch, host))

    def test_check_reports_every_recorded_checker_exit_as_a_successful_run(self):
        git = land.git
        operations = []

        def read_only_git(root, *args, **kwargs):
            operations.append(args[0])
            return git(root, *args, **kwargs)

        for code in (0, 1, 2, 3):
            with self.subTest(code=code):
                self.make_record(code)
                output = io.StringIO()
                with (patch.object(land, "git", side_effect=read_only_git),
                      patch.object(land, "new_run", return_value=self.folder),
                      patch.object(land, "start_remote_job") as start,
                      patch.object(land, "cleanup_after_check") as clean, redirect_stdout(output)):
                    self.assertEqual(land.check_topic(self.shared, self.branch, "nas1"), 0)
                start.assert_called_once_with(self.folder, "nas1", self.ref, self.head, self.tree, self.base, self.base,
                                              False)
                clean.assert_called_once_with(self.folder, "nas1")
                self.assertIn(str(self.path), output.getvalue())
                self.assertIn(f"Landing checker exit {code}", output.getvalue())
        self.assertEqual(set(operations), {"rev-parse", "ls-remote", "merge-base"})
        self.assertEqual(land.revision(self.shared, "HEAD"), self.base)

    def test_check_refuses_unpushed_or_moved_topic(self):
        self.git(self.origin, "update-ref", self.ref, self.base, self.head)
        with (patch.object(land, "new_run") as new_run,
              self.assertRaisesRegex(land.Refusal, "local topic .* origin is")):
            land.check_topic(self.shared, self.branch, "nas1")
        new_run.assert_not_called()

    # ------------------------------------------------------------------ one landing check per host
    def test_check_probes_the_host_and_runs_with_no_new_output_when_it_is_free(self):
        output = io.StringIO()
        with (patch.object(land, "new_run", return_value=self.folder), patch.object(land, "start_remote_job"),
              patch.object(land, "cleanup_after_check"), redirect_stdout(output)):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1"), 0)
        self.probe.assert_called_once_with("nas1")
        # Exactly the lines a check printed before host locks, with the temporary folder normalised (its name
        # may contain any word, "lock" and "busy" included).
        self.assertEqual(output.getvalue().replace(str(self.root), "<root>").splitlines(), [
            "Receipt: <root>/evidence/scratch/landing-remote/fixture-run/record.json",
            "Landing checker exit 1 (findings to read). Shard check exit 0. "
            "Report: <root>/evidence/scratch/landing-remote/fixture-run/landing-check.json"])
        self.assertEqual(land.read_json(self.folder / land.LANDER_FILE)["lander_machine"], socket.gethostname())

    def test_check_waits_for_a_busy_host_before_it_pins_and_then_runs(self):
        busy = {"free": False, "holder": lock_holder(job="pm-check-live")}
        self.probe.side_effect = [busy, busy, {"free": True, "holder": None}]
        output = io.StringIO()
        with (patch.object(land, "origin_refs", wraps=land.origin_refs) as pins,
              patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "start_remote_job") as start, patch.object(land, "cleanup_after_check"),
              patch.object(land, "lease_sleep", side_effect=lambda _s: self.assertEqual(pins.call_count, 0)),
              redirect_stdout(output)):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1"), 0)
        start.assert_called_once()
        self.assertEqual(output.getvalue().count("nas1 is busy: landing-check lock held by other-lander for fix/other "
                                                 "aaaaaaaaaaaa, job pm-check-live since "), 1)
        self.assertIn("nas1 is free. Starting the check.", output.getvalue())

    def test_a_job_that_finds_the_host_taken_does_nothing_and_check_waits_and_retries(self):
        lost = self.runs / "lost-run"
        lost.mkdir()

        def first_finds_it_taken(folder, *args):
            if folder == lost:
                land.write_json(folder / land.HOST_BUSY_FILE, {"holder": lock_holder(job="pm-check-winner")})

        output = io.StringIO()
        with (patch.object(land, "new_run", side_effect=[lost, self.folder]),
              patch.object(land, "start_remote_job", side_effect=first_finds_it_taken) as start,
              patch.object(land, "cleanup_after_check") as clean, patch.object(land, "lease_sleep"),
              redirect_stdout(output)):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1"), 0)
        self.assertEqual([c.args[0] for c in start.call_args_list], [lost, self.folder])
        clean.assert_called_once_with(self.folder, "nas1")
        self.assertIn(f"nas1 was taken by another check as this one started; nothing ran. Evidence: {lost}",
                      output.getvalue())
        self.assertIn("job pm-check-winner", output.getvalue())
        self.assertIn(f"Landing checker exit 1", output.getvalue())

    def test_a_busy_host_times_out_with_exit_three_and_runs_no_check(self):
        self.probe.return_value = {"free": False, "holder": lock_holder(job="pm-check-live")}
        stderr = io.StringIO()
        with (patch.object(land, "new_run") as new_run, patch.object(land, "lease_sleep"),
              redirect_stdout(io.StringIO()), redirect_stderr(stderr), working_directory(self.shared)):
            self.assertEqual(land.main(["check", self.branch, "--host-wait-minutes", "0"]), 3)
        new_run.assert_not_called()
        self.assertIn("nas1 stayed busy for 0 minutes: its landing-check lock is held by other-lander for fix/other "
                      "aaaaaaaaaaaa, job pm-check-live", stderr.getvalue())

    def test_check_without_on_probes_the_default_host_and_verify_probes_nothing(self):
        self.probe.side_effect = AssertionError("verify takes no lock")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.verify(self.head, self.base), 0)
        self.probe.side_effect = None
        with (patch.object(land, "new_run", return_value=self.folder), patch.object(land, "start_remote_job"),
              patch.object(land, "cleanup_after_check"), redirect_stdout(io.StringIO()),
              working_directory(self.shared)):
            self.assertEqual(land.main(["check", self.branch]), 0)
        self.probe.assert_called_once_with("nas1")
        source = Path(land.__file__).read_text(encoding="utf-8")
        self.assertEqual(source.count("hold_host_lock("), 2)  # its definition and the worker's one call
        self.assertEqual(source.count("probe_host_lock("), 2)  # its definition and HostWait's one call

    def test_nas1_refuses_a_non_holder_before_any_origin_ssh_or_cleanup(self):
        self.write_holder("agent: other\nbranch: fix/landing\ntime: now\n")
        with (patch.object(land, "origin_refs", side_effect=AssertionError("origin used")),
              patch.object(land, "ssh", side_effect=AssertionError("ssh used")),
              patch.object(land, "cleanup_after_check") as cleanup,
              self.assertRaisesRegex(land.Refusal, "other.*fix/landing.*1070ti")):
            land.check_topic(self.shared, self.branch, "nas1")
        cleanup.assert_not_called()

    def test_unreadable_holder_state_refuses_naming_why(self):
        self.write_holder("not a holder\n")
        with self.assertRaisesRegex(land.Refusal, "holder.txt"):
            land.host_check_admission(self.branch, "nas1", "other")
        error = PermissionError(13, "Permission denied")
        with patch.object(land.os, "stat", side_effect=error):
            with self.assertRaisesRegex(land.Refusal, "could not stat.*Permission denied"):
                land.host_check_admission(self.branch, "nas1", "other")

    def test_holder_proceeds_on_nas1_and_non_holder_on_1070ti(self):
        starts=[]
        def fake_start(folder, host, *args, **kwargs):
            starts.append(host); self.make_record(1, host=host)
        for host in ("nas1", "1070ti"):
            self.path.unlink(missing_ok=True)
            if host == "1070ti":
                self.write_holder("agent: other\nbranch: fix/landing\ntime: now\n")
            with (patch.object(land, "new_run", return_value=self.folder),
                  patch.object(land, "start_remote_job", side_effect=fake_start),
                  patch.object(land, "cleanup_after_check"), redirect_stdout(io.StringIO())):
                self.assertEqual(land.check_topic(self.shared, self.branch, host), 0)
        self.assertEqual(starts, ["nas1", "1070ti"])

    def test_a_failed_remote_job_preserves_its_cleanup_receipt(self):
        shutil.rmtree(self.held)
        result = subprocess.CompletedProcess([], 3, "", "cleanup failed")
        with (patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "start_remote_job", side_effect=land.Refusal("remote job failed")),
              patch.object(land, "ssh", return_value=result), redirect_stdout(io.StringIO()) as output,
              self.assertRaisesRegex(land.Refusal, "remote job failed")):
            land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head)
        self.expect_preservation(output.getvalue(), "unknown")

    def test_a_worker_refusal_makes_no_cleanup_call_or_busy_print(self):
        def refused(folder, host, *args, **kwargs):
            land.write_host_refusal(folder, host, "not holder")
        with (patch.object(land, "start_remote_job", side_effect=refused),
              patch.object(land, "cleanup_after_check") as cleanup,
              self.assertRaisesRegex(land.Refusal, "not holder")):
            land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head)
        cleanup.assert_not_called()

        def no_lock(folder, host, *args, **kwargs):
            land.write_host_refusal(folder, host, "not holder")
            return None
        output = io.StringIO()
        with (patch.object(land, "hold_host_lock", side_effect=no_lock),
              patch.object(land.Path, "absolute", return_value=self.folder / "worker.py"),
              redirect_stdout(output)):
            self.assertEqual(land.worker_main(["check", "nas1", self.ref, self.head, self.tree, self.base]), 0)
        self.assertEqual(output.getvalue(), "")

    def test_before_start_runs_immediately_before_launch(self):
        events = []
        def before():
            events.append("before")
        def start(folder, host, *args, **kwargs):
            events.append("start")
            self.make_record(1, host=host)
        with (patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "start_remote_job", side_effect=start),
              patch.object(land, "cleanup_after_check")):
            self.assertIsNone(land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head,
                                                before_start=before))
        self.assertEqual(events, ["before", "start"])

        def refuse_before_launch():
            raise land.Refusal("holder changed before launch")
        with (patch.object(land, "cleanup_after_check") as cleanup,
              self.assertRaisesRegex(land.Refusal, "holder changed before launch")):
            land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head,
                              before_start=refuse_before_launch)
        cleanup.assert_not_called()

    def test_concepts_origin_read_stays_after_admission(self):
        events = []
        real_admission = land.host_check_admission
        real_origins = land.origin_refs
        def admission(branch, host, lander):
            events.append("admission")
            return real_admission(branch, host, lander)
        def origins(*args):
            events.append("origin")
            return real_origins(*args)
        def stop(*args):
            raise land.Refusal("stop after ordering probe")
        with (patch.object(land, "host_check_admission", side_effect=admission),
              patch.object(land, "origin_refs", side_effect=origins),
              patch.object(land, "require_concepts_diff", side_effect=stop),
              self.assertRaisesRegex(land.Refusal, "stop after ordering probe")):
            land.check_topic(self.shared, self.branch, "nas1", concepts_only=True)
        self.assertEqual(events[:2], ["admission", "origin"])

    def test_an_empty_checked_branch_never_matches_an_empty_holder_branch(self):
        self.write_holder("agent: other\nbranch: \ntime: now\n")
        with self.assertRaisesRegex(land.Refusal, "not the holder"):
            land.host_check_admission("", "nas1", None)

    def real_worker_transport(self, host, worktree, mutate_lander=None):
        check_script = self.put(self.root, f"transport-check-{host}.py", f"""import json, subprocess
commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
print(json.dumps({{"schema_id": "pm.landing_check.report.v1", "commit": commit,
                   "base": {self.base!r}, "blocking": 0, "subcheck_timeout_seconds": {land.TIMEOUT}}}))
""")
        outcome = {}

        def fake_ssh(called_host, *argv, **kwargs):
            parts = [str(part) for part in argv]
            if parts[:2] == ["long-job", "start"]:
                separator = parts.index("--")
                command = parts[separator + 1:]
                worker = Path(command[2])
                folder = worker.parent
                self.prepare_setsid_worker(folder, worktree, check_script)
                if mutate_lander is not None:
                    mutate_lander(folder)
                worker_run = subprocess.run(command, capture_output=True, text=True, check=False)
                log = Path(parts[parts.index("--log") + 1])
                log.write_text(worker_run.stdout + worker_run.stderr, encoding="utf-8")
                outcome.update(folder=folder, worker=worker_run, argv=parts, log=log)
                return subprocess.CompletedProcess(argv, 0, "", "")
            if parts[:2] == ["long-job", "wait"]:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if len(parts) >= 4 and parts[0] == "python3" and parts[3] == "cleanup":
                return subprocess.CompletedProcess(argv, 0, "", "")
            raise AssertionError(f"unexpected ssh transport: {parts}")

        return fake_ssh, outcome

    def test_controller_transport_refuses_when_the_worker_lander_file_disagrees(self):
        self.write_holder("agent: fixture\nbranch: fix/other\ntime: now\n")

        def impostor(folder):
            land.write_json(folder / land.LANDER_FILE, {"lander": "impostor", "lander_machine": socket.gethostname()})

        transport, outcome = self.real_worker_transport("nas1", self.root / "impostor-tree", impostor)
        with (patch.dict(os.environ, {"PM_LAND_LANDER": "fixture"}), patch.object(land, "ssh", side_effect=transport),
              patch.object(land, "cleanup_after_check") as cleanup,
              self.assertRaisesRegex(land.Refusal, "not the holder")):
            land.check_topic(self.shared, self.branch, "nas1")
        cleanup.assert_not_called()
        self.assertEqual(outcome["worker"].returncode, 0, outcome["log"].read_text(encoding="utf-8"))
        self.assertTrue((outcome["folder"] / land.HOST_REFUSAL_FILE).exists())
        self.assertFalse((outcome["folder"] / "record.json").exists())
        self.assertNotIn("held by another landing check", outcome["log"].read_text(encoding="utf-8"))

    def test_dash_lander_uses_the_controller_worker_transport_on_both_hosts(self):
        shutil.rmtree(self.held)
        for host in land.HOSTS:
            with self.subTest(host=host):
                transport, outcome = self.real_worker_transport(host, self.root / f"dash-tree-{host}")
                with (patch.dict(os.environ, {"PM_LAND_LANDER": "-review"}),
                      patch.object(land, "ssh", side_effect=transport)):
                    self.assertEqual(land.check_topic(self.shared, self.branch, host), 0)
                self.assertEqual(outcome["worker"].returncode, 0, outcome["log"].read_text(encoding="utf-8"))
                self.assertNotIn("--worker-branch", outcome["argv"])
                self.assertNotIn("--worker-lander", outcome["argv"])
                self.assertNotIn("unrecognized arguments", outcome["log"].read_text(encoding="utf-8"))
                self.assertTrue((outcome["folder"] / "record.json").is_file())

        folder = self.folder
        self.prepare_setsid_worker(folder, self.root / "obsolete-tree",
                                   self.put(self.root, "obsolete-check.py", "print('{}')\n"))
        result = subprocess.run(["python3", "-B", str(folder / "worker.py"), "check", "nas1", self.ref, self.head,
                                 self.tree, self.base, "--worker-branch", "fix/other",
                                 "--worker-lander", "review"],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)

    def test_worker_holder_check_is_after_the_flock_and_legacy_shape_reads_lander_json(self):
        shutil.rmtree(self.held)
        real_try = land.try_lock
        def write_then_try(descriptor):
            self.write_holder("agent: confirmed\nbranch: fix/landing\ntime: now\n")
            return real_try(descriptor)
        land.write_json(self.folder / land.LANDER_FILE, {"lander": "other"})
        with patch.object(land, "try_lock", side_effect=write_then_try):
            self.assertIsNone(land.hold_host_lock(self.folder, "nas1", self.ref, self.head))
        self.assertTrue((self.folder / land.HOST_REFUSAL_FILE).exists())
        (self.folder / land.HOST_REFUSAL_FILE).unlink()
        land.write_json(self.folder / land.LANDER_FILE, {"lander": "confirmed"})
        lock = land.hold_host_lock(self.folder, "nas1", self.ref, self.head)
        self.assertIsNotNone(lock)
        lock.release()

    def test_the_worker_holds_the_host_lock_for_the_whole_check_and_frees_it_after(self):
        seen = {}

        def remote_check(folder, *args):
            seen.update(land.host_lock_state())

        land.write_json(self.folder / land.LANDER_FILE,
                        {"lander": "fixture", "lander_machine": "fixture-machine"})
        with (patch.object(land, "remote_check", side_effect=remote_check),
              patch.object(land.Path, "absolute", return_value=self.folder / "worker.py")):
            self.assertEqual(land.worker_main(["check", "nas1", self.ref, self.head, self.tree, self.base]), 0)
        self.assertFalse(seen["free"])
        self.assertEqual((seen["holder"]["topic"], seen["holder"]["commit"], seen["holder"]["job"],
                          seen["holder"]["lander"], seen["holder"]["lander_machine"]),
                         (self.ref, self.head, land.job_name(self.folder), "fixture", "fixture-machine"))
        self.assertTrue(land.host_lock_state()["free"])
        self.assertFalse((self.host_locks / land.HOST_LOCK_HOLDER).exists())
        self.assertFalse((self.folder / land.HOST_BUSY_FILE).exists())

    def test_remote_checkout_rejects_a_branch_that_moved_after_pin(self):
        self.git(self.origin, "update-ref", self.ref, self.base, self.head)
        with self.assertRaisesRegex(land.Refusal, "published topic .* moved before remote checkout"):
            land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base)

    def test_remote_check_runs_shard_and_checker_and_seals_receipt(self):
        self.cleanup()
        fresh_run = self.runs / "fresh"
        fresh_run.mkdir()
        calls = []

        def fake_capture(args, cwd, stdout, stderr):
            self.assertEqual(cwd, self.remote)
            calls.append(args)
            if args == land.SHARD:
                stdout.write_text("{}")
                return 0, 1
            land.write_json(stdout, {"schema_id": "pm.landing_check.report.v1", "commit": self.head,
                                     "base": self.base, "blocking": 1, "subcheck_timeout_seconds": 1800})
            return 2, 2

        with patch.object(land, "capture", side_effect=fake_capture):
            land.remote_check(fresh_run, "nas1", self.ref, self.head, self.tree, self.base)
        self.assertEqual(calls[0], land.SHARD)
        self.assertEqual(calls[1][:8], [*land.CHECK, "--base", self.base, "--subcheck-timeout-seconds", "1800", "--json"])
        path = fresh_run / "record.json"
        record = land.read_json(path)
        self.assertEqual((record["exit_code"], record["head"], record["tree"]), (2, self.head, self.tree))
        self.assertEqual(record["ignored_inputs"], self.manifest)
        self.assertEqual(record["cleanup_receipt"], str(fresh_run / "cleanup-receipt.json"))
        self.assertEqual(land.receipt_witness(fresh_run).read_text().strip(), land.file_hash(path))

    def test_a_batch_members_remote_check_asks_for_the_row_report_and_binds_it(self):
        self.cleanup()
        fresh_run = self.runs / "fresh-batch"
        fresh_run.mkdir()
        calls = []

        def fake_capture(args, cwd, stdout, stderr):
            calls.append(args)
            if args == land.SHARD:
                stdout.write_text("{}")
                return 0, 1
            if "--row-report" in args:
                rows = Path(args[args.index("--row-report") + 1])
                rows.write_text(json.dumps({"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {}}))
            land.write_json(stdout, {"schema_id": "pm.landing_check.report.v1", "commit": self.head,
                                     "base": self.base, "blocking": 0, "subcheck_timeout_seconds": 1800})
            return 0, 2

        # This runs in the test process: a child subreaper set here would reparent the setsid test's orphan.
        with patch.object(land, "capture", side_effect=fake_capture), \
                patch.object(land, "enable_child_subreaper", return_value=False):
            land.remote_check(fresh_run, "nas1", self.ref, self.head, self.tree, self.base, self.base, True)
        self.assertIn("--row-report", calls[1])
        path = fresh_run / "record.json"
        record = land.read_json(path)
        self.assertEqual(record["row_report"], str(fresh_run / "rows.json"))
        self.assertEqual(record["row_report_sha256"], land.file_hash(fresh_run / "rows.json"))
        land.verify_record(fresh_run, record, "nas1", self.ref, self.head, self.tree, self.base)
        (fresh_run / "rows.json").write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(land.Refusal, "row report path or SHA-256 changed"):
            land.verify_record(fresh_run, record, "nas1", self.ref, self.head, self.tree, self.base)

    def test_a_batch_members_remote_check_binds_every_kept_export(self):
        self.cleanup()
        fresh_run = self.runs / "fresh-exports"
        fresh_run.mkdir()

        def fake_capture(args, cwd, stdout, stderr):
            if args == land.SHARD:
                stdout.write_text("{}")
                return 0, 1
            if "--row-report" in args:
                rows = Path(args[args.index("--row-report") + 1])
                rows.write_text(json.dumps({"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {}}))
            exports = fresh_run / "subchecks" / "exports"
            exports.mkdir(parents=True, exist_ok=True)
            (exports / "validate-audit-closure.json").write_text(json.dumps({
                "argv": ["validate-audit-closure"], "report": {"failures": []}, "timed_out": False, "error": None}))
            (exports / "validate-evidence.json").write_text(json.dumps({
                "argv": ["validate-evidence"], "timed_out": True, "error": "subprocess_timeout", "report": None}))
            land.write_json(stdout, {"schema_id": "pm.landing_check.report.v1", "commit": self.head,
                                     "base": self.base, "blocking": 0, "subcheck_timeout_seconds": 1800,
                                     "exports": {"subchecks": [{"command": "validate-audit-closure", "keyed": True}]}})
            return 0, 2

        with patch.object(land, "capture", side_effect=fake_capture), \
                patch.object(land, "enable_child_subreaper", return_value=False):
            land.remote_check(fresh_run, "nas1", self.ref, self.head, self.tree, self.base, self.base, True)
        path = fresh_run / "record.json"
        record = land.read_json(path)
        export = fresh_run / "subchecks" / "exports" / "validate-audit-closure.json"
        self.assertEqual(record["export_reports"], [{"path": str(export), "sha256": land.file_hash(export)}])
        land.verify_record(fresh_run, record, "nas1", self.ref, self.head, self.tree, self.base)
        self.assertEqual(len(land.receipt_exports(record, "receipt", fresh_run)), 1)
        outside = self.runs / "outside-export.json"
        outside.write_text(export.read_text(encoding="utf-8"), encoding="utf-8")
        swapped = dict(record, export_reports=[{"path": str(outside), "sha256": land.file_hash(outside)}])
        with self.assertRaisesRegex(land.Refusal, "outside"):
            land.receipt_exports(swapped, "receipt", fresh_run)
        export.write_text(json.dumps({"argv": ["validate-audit-closure"], "report": {"failures": [{}]}}))
        with self.assertRaisesRegex(land.Refusal, "export"):
            land.receipt_exports(record, "receipt", fresh_run)

    def single_landing_verdict(self, folder, record):
        try:
            land.verify_record(folder, record, record["host"], record["topic"], record["head"], record["tree"],
                               record["base"])
        except land.Refusal as exc:
            return f"refused: {exc}"
        return "accepted"

    def test_a_single_landing_verify_reads_no_exports_present_or_missing(self):
        self.cleanup()
        fresh_run = self.runs / "fresh-single"
        fresh_run.mkdir()
        record = self.make_record(1)
        record = dict(record, job=land.job_name(fresh_run))
        report = fresh_run / "landing-check.json"
        report.write_bytes(Path(record["report"]).read_bytes())
        record["report"] = str(report)
        exports = fresh_run / "subchecks" / "exports"
        exports.mkdir(parents=True)
        export = exports / "validate-audit-closure.json"
        export.write_text(json.dumps({"argv": ["validate-audit-closure"], "report": {"failures": []},
                                      "timed_out": False, "error": None}), encoding="utf-8")
        bound = dict(record, export_reports=[{"path": str(export), "sha256": land.file_hash(export)}])
        main_shape = {key: value for key, value in record.items() if key != "export_reports"}
        self.assertEqual(self.single_landing_verdict(fresh_run, main_shape), "accepted")
        self.assertEqual(self.single_landing_verdict(fresh_run, bound), "accepted")
        export.unlink()
        self.assertEqual(self.single_landing_verdict(fresh_run, bound), "accepted")
        self.assertEqual(self.single_landing_verdict(fresh_run, main_shape), "accepted")
        with self.assertRaisesRegex(land.Refusal, "cannot read the receipt's bound export"):
            land.receipt_exports(bound, "receipt", fresh_run)

    def test_the_archived_bc7cb1e4a51e_single_landing_accepts_with_its_export_removed(self):
        archive = Path("/mnt/Cursor/PuppetMaster-Evidence/scratch/landing-remote/"
                       "plans-c-census-on-2b105e4b-bc7cb1e4a51e-62254f21faac")
        if not (archive / "record.json").is_file():
            self.skipTest("archived landing-remote receipt is not mounted")
        copied = self.runs / archive.name
        copied.mkdir()
        record = json.loads((archive / "record.json").read_text(encoding="utf-8"))
        for name in ("landing-check.json", "rows.json"):
            shutil.copyfile(archive / name, copied / name)
        record["report"] = str(copied / "landing-check.json")
        record["row_report"] = str(copied / "rows.json")
        record["host"], record["machine"] = "nas1", land.MACHINES["nas1"]
        self.assertEqual(self.single_landing_verdict(copied, record), "accepted")
        exports = copied / "subchecks" / "exports"
        exports.mkdir(parents=True)
        export = exports / "validate-plan-migration.json"
        shutil.copyfile(archive / "subchecks" / "exports" / "validate-plan-migration.json", export)
        bound = dict(record, export_reports=[{"path": str(export), "sha256": land.file_hash(export)}])
        self.assertEqual(self.single_landing_verdict(copied, bound), "accepted")
        export.unlink()
        self.assertEqual(self.single_landing_verdict(copied, bound), "accepted")

    def test_the_remote_check_is_run_with_the_renewed_certificate_and_only_when_asked(self):
        self.cleanup()
        for number, certificate in enumerate((None, "/mnt/renewed")):
            fresh_run = self.runs / f"fresh-{number}"
            fresh_run.mkdir()
            asked = []

            def fake_capture(args, cwd, stdout, stderr):
                asked.append(list(args))
                land.write_json(stdout, {"schema_id": "pm.landing_check.report.v1", "commit": self.head, "base": self.base,
                                         "blocking": 0, "subcheck_timeout_seconds": 1800})
                return 0, 1

            with patch.object(land, "capture", side_effect=fake_capture), \
                    patch.object(land, "enable_child_subreaper", return_value=False):
                land.remote_check(fresh_run, "nas1", self.ref, self.head, self.tree, self.base,
                                  renewed_certificate=certificate)
            self.git(self.clone, "worktree", "remove", "--force", str(self.remote))
            self.assertEqual(asked[1][-2:] == ["--renewed-certificate", certificate], certificate is not None, asked[1])
            record = land.read_json(fresh_run / "record.json")
            self.assertEqual("--renewed-certificate" in record["argv"], certificate is not None)
            self.assertIsInstance(record["shard_seconds"], (int, float))

    def test_the_renewed_certificate_goes_from_the_command_line_to_the_check_on_the_other_computer(self):
        folder = self.root / "renewed"
        for asked in ([], ["--renewed-certificate", os.path.relpath(folder)]):
            with self.subTest(asked=asked):
                with (patch.object(land, "check_topic", return_value=0) as check, redirect_stdout(io.StringIO())):
                    self.assertEqual(land.main(["check", self.branch, *asked]), 0)
                given = check.call_args.kwargs.get("renewed_certificate")
                self.assertEqual(given, folder if asked else None)
                with patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0)) as ssh:
                    land.start_remote_job(self.folder, "nas1", self.ref, self.head, self.tree, self.base,
                                          renewed_certificate=given)
                sent = [str(part) for part in ssh.call_args_list[0].args]
                sent = sent[sent.index("check"):]
                with (patch.object(land, "remote_check") as remote, redirect_stdout(io.StringIO()),
                      patch.object(land.Path, "absolute", return_value=self.folder / "worker.py")):
                    self.assertEqual(land.worker_main(sent), 0)
                self.assertEqual(remote.call_args.kwargs, {"renewed_certificate": str(folder)} if asked else {})

    def test_a_receipt_of_a_check_with_another_certificate_than_the_asked_one_is_refused(self):
        def ran_with(*certificate):
            def start(folder, host, *args, **kwargs):
                self.make_record(1)
                record = land.read_json(self.path)
                land.write_json(self.path, {**record, "argv": [*record.get("argv", []), *certificate]})
                land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")
            return start

        asked, other = ("--renewed-certificate", "/mnt/renewed"), ("--renewed-certificate", "/mnt/other")
        for ran, options, reason in (
                (asked, {"renewed_certificate": Path("/mnt/renewed")}, None), ((), {}, None),
                ((), {"renewed_certificate": Path("/mnt/renewed")}, "with None; asked was '/mnt/renewed'"),
                (asked, {}, "with '/mnt/renewed'; asked was None"),
                (other, {"renewed_certificate": Path("/mnt/renewed")}, "with '/mnt/other'; asked was '/mnt/renewed'")):
            with (self.subTest(ran=ran, options=options), patch.object(land, "new_run", return_value=self.folder),
                  patch.object(land, "start_remote_job", side_effect=ran_with(*ran)),
                  patch.object(land, "cleanup_after_check"), redirect_stdout(io.StringIO())):
                if reason is None:
                    land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head, **options)
                    continue
                with self.assertRaisesRegex(land.Refusal, reason):
                    land.pinned_check(self.shared, self.branch, "nas1", None, self.ref, self.head, **options)

    def test_transport_failure_preserves_evidence_and_avoids_cleanup(self):
        output = io.StringIO()
        with (redirect_stdout(output),patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "ssh", side_effect=[subprocess.CompletedProcess([], 255)] * 3) as ssh,
              patch.object(land.time, "sleep"), patch.object(land, "cleanup_after_check") as cleanup,
              self.assertRaisesRegex(land.TransportFailure, "--on 1070ti")):
            land.check_topic(self.shared, self.branch, "nas1")
        self.assertEqual(ssh.call_count, 3)
        cleanup.assert_not_called()
        self.assertEqual(land.read_json(self.folder / "transport-failure.json")["job"], land.job_name(self.folder))
        self.expect_preservation(output.getvalue(), "unknown")

    def test_wait_retry_resets_consecutive_transport_failures(self):
        statuses = (0, 255, 255, 124, 255, 255, 0)
        with (patch.object(land, "ssh", side_effect=[subprocess.CompletedProcess([], n) for n in statuses]) as ssh,
              patch.object(land.time, "sleep")):
            land.start_remote_job(self.folder, "nas1", self.ref, self.head, self.tree, self.base)
        self.assertEqual(ssh.call_count, len(statuses))
        self.assertEqual(ssh.call_args_list[0].args[1:4], ("long-job", "start", land.job_name(self.folder)))

    def test_sshed_cleanup_failure_preserves_success_and_reports_worktree(self):
        result = subprocess.CompletedProcess([], 3, "", f"preserving {self.remote}")
        output = io.StringIO()
        with (patch.object(land, "new_run", return_value=self.folder), patch.object(land, "start_remote_job"),
              patch.object(land, "ssh", return_value=result), redirect_stdout(output)):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1"), 0)
        self.expect_preservation(output.getvalue(), "unknown")
        self.assertIn(str(self.path), output.getvalue())

    def expect_preservation(self, output, state):
        receipt_path = self.folder / "cleanup-receipt.json"
        notice = (f"preserved remote copy: nas1:{self.remote} "
                  f"(job {land.job_name(self.folder)}, state {state})")
        removal = f"ssh nas1-agent 'git -C {self.clone} worktree remove --force {self.remote}'"
        self.assertIn(notice, output)
        self.assertIn(removal, output)
        self.assertIn(str(receipt_path), output)
        receipt = land.read_json(receipt_path)
        self.assertEqual(receipt["preserved_remote_copy"], notice)
        self.assertEqual(receipt["remove_by_hand"], removal)
        self.assertTrue(self.remote.is_dir())

    def test_cleanup_preserves_failed_signalled_lost_and_unknown_jobs(self):
        original_receipt = self.path.read_bytes()
        cases = (("failed", 0, {"code": 3}, "failed"),
                 ("failed", 0, {"code": None, "signal": 15}, "failed"),
                 ("starting", 0, {}, "starting"),
                 ("running", 0, {}, "running"),
                 ("partial", 0, {}, "partial"),
                 ("lost", 0, {}, "lost"),
                 ("stopped", 0, {}, "stopped"),
                 ("done", 0, {"ended": None}, "done"),
                 ("", 2, {}, "unknown"))
        for state, status_exit, fields, expected in cases:
            with self.subTest(state=state, fields=fields):
                with redirect_stdout(io.StringIO()) as output:
                    self.cleanup(state, status_exit, **fields)
                self.expect_preservation(output.getvalue(), expected)
                self.assertEqual(self.path.read_bytes(), original_receipt)
        self.assertEqual(self.verify(), 0)

    def test_cleanup_records_failed_job_without_a_checker_receipt(self):
        self.path.rename(self.root / "saved-record.json")
        with redirect_stdout(io.StringIO()) as output:
            self.cleanup("failed", code=3)
        self.expect_preservation(output.getvalue(), "failed")
        self.assertFalse(self.path.exists())

    def test_cleanup_removes_only_a_confirmed_successful_owned_worktree(self):
        with redirect_stdout(io.StringIO()) as output:
            self.cleanup()
        self.assertIn(f"Removed temporary remote worktree {self.remote}", output.getvalue())
        self.assertFalse(self.remote.exists())
        self.assertFalse((self.folder / "cleanup-receipt.json").exists())
        self.assertTrue(self.clone.is_dir())

    def test_cleanup_does_not_remove_a_tree_without_the_run_owner(self):
        land.owner_file(self.remote).write_text("another-run\n")
        with self.assertRaisesRegex(land.Refusal, "ownership"):
            self.cleanup()
        self.assertTrue(self.remote.is_dir())

    def test_cleanup_preserves_remote_copy_on_checker_exit_three_even_when_job_is_done(self):
        self.make_record(3)
        original_receipt = self.path.read_bytes()
        with redirect_stdout(io.StringIO()) as output:
            self.cleanup()
        self.expect_preservation(output.getvalue(), "checker-exit-3")
        self.assertEqual(self.path.read_bytes(), original_receipt)

        # Missing receipt even with long-job state=done must also preserve the copy.
        self.path.rename(self.root / "removed-record.json")
        (self.folder / "cleanup-receipt.json").unlink()
        with redirect_stdout(io.StringIO()) as output:
            self.cleanup()
        self.expect_preservation(output.getvalue(), "missing-receipt")

    def test_cleanup_checks_systemd_unit_and_cgroup_before_removal(self):
        name = land.job_name(self.folder)
        unit = f"long-job-{name}-abc123"
        fake_cgroup_root = self.root / "cgroup"
        unit_cg = f"/user.slice/user-1000.slice/{unit}.service"
        (fake_cgroup_root / unit_cg.lstrip("/")).mkdir(parents=True)
        real_command = land.command

        def run_with(status_payload, show_stdout="", show_exit=0):
            def fake_command(args, **kwargs):
                if args[0] == "long-job":
                    return subprocess.CompletedProcess(args, 0, json.dumps([status_payload]), "")
                if args[0] == "systemctl":
                    return subprocess.CompletedProcess(args, show_exit, show_stdout, "systemctl error" if show_exit else "")
                return real_command(args, **kwargs)

            output = io.StringIO()
            with (patch.object(land, "command", side_effect=fake_command),
                  patch.object(land, "CGROUP_FS_ROOT", fake_cgroup_root, create=True),
                  patch.object(land, "CLEANUP_DRAIN_SECONDS", 0.0, create=True),
                  redirect_stdout(output)):
                land.remote_cleanup(self.folder, "nas1")
            return output.getvalue()

        base_status = {"name": name, "attempt": 1, "state": "done", "code": 0,
                       "ended": "2026-11-21T15:20:00+00:00", "signal": None}
        # Missing or unknown via must preserve.
        for bad_via in ({}, {"via": "other"}, {"via": "systemd", "unit": ""}):
            with self.subTest(bad_via=bad_via):
                out = run_with({**base_status, **bad_via})
                self.expect_preservation(out, "unverified-processes")

        # systemctl failure, active/deactivating/failed states, and non-empty cgroup.procs must preserve.
        systemd_status = {**base_status, "via": "systemd", "unit": unit}
        out = run_with(systemd_status, show_stdout="", show_exit=1)
        self.expect_preservation(out, "unverified-processes")

        for active, sub, expected_state in (
            ("active", "running", "active-processes"),
            ("deactivating", "stop-sigterm", "active-processes"),
            ("failed", "failed", "unverified-processes"),
        ):
            with self.subTest(active=active, sub=sub):
                show = f"LoadState=loaded\nActiveState={active}\nSubState={sub}\nControlGroup={unit_cg}\n"
                out = run_with(systemd_status, show_stdout=show)
                self.expect_preservation(out, expected_state)

        procs_file = fake_cgroup_root / unit_cg.lstrip("/") / "cgroup.procs"
        procs_file.write_text("424242\n", encoding="ascii")
        show_inactive = f"LoadState=loaded\nActiveState=inactive\nSubState=dead\nControlGroup={unit_cg}\n"
        out = run_with(systemd_status, show_stdout=show_inactive)
        self.expect_preservation(out, "active-processes")

        # Once cgroup.procs is empty and unit is inactive/dead, cleanup removes the worktree.
        procs_file.write_text("", encoding="ascii")
        (self.folder / "cleanup-receipt.json").unlink()
        out = run_with(systemd_status, show_stdout=show_inactive)
        self.assertIn(f"Removed temporary remote worktree {self.remote}", out)
        self.assertFalse(self.remote.exists())
        self.assertFalse((self.folder / "cleanup-receipt.json").exists())

    def prepare_setsid_worker(self, folder, worktree, check_script):
        shard_script = self.put(self.root, f"fake-shard-{folder.name}.py", "print('{}')\n")
        source = Path(__file__).with_name("pm-land.py").read_text(encoding="utf-8")
        marker = 'if __name__ == "__main__":'
        overrides = (
            f"EVIDENCE = Path({str(self.evidence)!r})\n"
            f"RUNS = Path({str(self.runs)!r})\n"
            f"SHARED = Path({str(self.shared)!r})\n"
            f"CLONE = Path({str(self.clone)!r})\n"
            f"LOCK_DIR = Path({str(self.evidence / 'scratch/landing-lock')!r})\n"
            f"MACHINES['nas1'] = {socket.gethostname()!r}\n"
            f"MACHINES['1070ti'] = {socket.gethostname()!r}\n"
            f"SHARD = ({sys.executable!r}, '-B', {str(shard_script)!r})\n"
            f"CHECK = ({sys.executable!r}, '-B', {str(check_script)!r})\n"
            f"CLEANUP_DRAIN_SECONDS = 2.0\n"
            f"def worktree_path(_folder):\n    return Path({str(worktree)!r})\n"
            f"FIXTURE_TEST_PID = {os.getpid()}\n"
        ) + _FIXTURE_PROC_SCOPE
        worker = folder / "worker.py"
        worker.write_text(source.replace(marker, overrides + marker), encoding="utf-8")
        return worker

    def kill_pid_if_matches(self, pid, start):
        try:
            stat_text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
            cur_start = stat_text.rsplit(")", 1)[1].split()[19]
        except (OSError, IndexError):
            return
        if cur_start == start:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass

    def test_cleanup_preserves_setsid_job_while_detached_validator_descendant_is_alive(self):
        long_job = shutil.which("long-job")
        if not long_job or sys.platform != "linux":
            self.skipTest("installed long-job on Linux is required")
        lj_home = self.root / "long-job-home"
        lj_home.mkdir()
        env = {**os.environ, "LONG_JOB_HOME": str(lj_home)}

        # Case 1 (Astra finding 2): aggregate killed by SIGKILL while detached validator survives;
        # checker exits 3, worker records exit 3 and exits 0, long-job reports state=done code=0.
        folder1 = self.runs / "setsid-astra-f2"
        folder1.mkdir(parents=True)
        worktree1 = self.root / "setsid-tree-1"
        pidfile1 = self.root / "validator1.json"
        validator1 = self.put(self.root, "validator1.py", f"""import json, os, sys, time
from pathlib import Path
fh = open("tracked.txt", "rb")
start = Path(f"/proc/{{os.getpid()}}/stat").read_text().rsplit(")", 1)[1].split()[19]
Path({str(pidfile1)!r}).write_text(json.dumps({{"pid": os.getpid(), "start": start}}))
time.sleep(30)
fh.close()
""")
        aggregate1 = self.put(self.root, "aggregate1.py", f"""import subprocess, sys, time
subprocess.Popen([sys.executable, "-B", {str(validator1)!r}], start_new_session=True,
                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(30)
""")
        check1 = self.put(self.root, "check1.py", f"""import os, signal, subprocess, sys, time
from pathlib import Path
agg = subprocess.Popen([sys.executable, "-B", {str(aggregate1)!r}],
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
deadline = time.monotonic() + 10
while not Path({str(pidfile1)!r}).is_file() and time.monotonic() < deadline:
    time.sleep(0.05)
os.kill(agg.pid, signal.SIGKILL)
agg.wait()
sys.exit(3)
""")
        worker1 = self.prepare_setsid_worker(folder1, worktree1, check1)
        job1 = land.job_name(folder1)
        try:
            start_res = subprocess.run(
                [long_job, "start", job1, "--via", "setsid", "--log", str(folder1 / "check.log"), "--",
                 sys.executable, "-B", str(worker1), "check", "nas1", self.ref, self.head, self.tree, self.base],
                env=env, capture_output=True, text=True, check=False,
            )
            self.assertEqual(start_res.returncode, 0, start_res.stdout + start_res.stderr)
            wait_res = subprocess.run([long_job, "wait", job1, "--timeout", "60"], env=env,
                                      capture_output=True, text=True, check=False)
            self.assertEqual(wait_res.returncode, 0, wait_res.stdout + wait_res.stderr)
            info1 = json.loads(subprocess.run([long_job, "status", job1, "--json"], env=env,
                                              capture_output=True, text=True, check=True).stdout)[0]
            self.assertEqual((info1["via"], info1["state"], info1["code"], info1["signal"]), ("setsid", "done", 0, None))
            self.assertEqual(land.read_json(folder1 / "record.json")["exit_code"], 3)

            v1 = land.read_json(pidfile1)
            self.addCleanup(self.kill_pid_if_matches, v1["pid"], v1["start"])
            clean1 = subprocess.run([sys.executable, "-B", str(worker1), "cleanup", "nas1"],
                                    env=env, capture_output=True, text=True, check=False)
            self.assertEqual(clean1.returncode, 0, clean1.stdout + clean1.stderr)
            self.assertTrue(worktree1.is_dir(), "worktree was removed while validator was alive")
            self.assertEqual(os.readlink(f"/proc/{v1['pid']}/cwd"), os.path.realpath(worktree1))
            self.assertIn(f"preserved remote copy: nas1:{worktree1}", clean1.stdout)
            self.assertTrue((folder1 / "cleanup-receipt.json").is_file())
        finally:
            if pidfile1.is_file():
                v1 = land.read_json(pidfile1)
                self.kill_pid_if_matches(v1["pid"], v1["start"])

        # Case 2: checker exits 0 with valid report, yet a detached descendant that cleared env and chdir("/") survives.
        folder2 = self.runs / "setsid-stealth-exit0"
        folder2.mkdir(parents=True)
        worktree2 = self.root / "setsid-tree-2"
        pidfile2 = self.root / "validator2.json"
        validator2 = self.put(self.root, "validator2.py", f"""import json, os, time
from pathlib import Path
os.chdir("/")
start = Path(f"/proc/{{os.getpid()}}/stat").read_text().rsplit(")", 1)[1].split()[19]
Path({str(pidfile2)!r}).write_text(json.dumps({{"pid": os.getpid(), "start": start}}))
time.sleep(30)
""")
        check2 = self.put(self.root, "check2.py", f"""import json, subprocess, sys, time
from pathlib import Path
subprocess.Popen([sys.executable, "-B", {str(validator2)!r}], cwd="/", env={{}}, start_new_session=True,
                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
deadline = time.monotonic() + 10
while not Path({str(pidfile2)!r}).is_file() and time.monotonic() < deadline:
    time.sleep(0.05)
print(json.dumps({{"schema_id": "pm.landing_check.report.v1", "commit": {self.head!r},
                   "base": {self.base!r}, "blocking": 0, "subcheck_timeout_seconds": {land.TIMEOUT}}}))
""")
        worker2 = self.prepare_setsid_worker(folder2, worktree2, check2)
        job2 = land.job_name(folder2)
        try:
            start_res = subprocess.run(
                [long_job, "start", job2, "--via", "setsid", "--log", str(folder2 / "check.log"), "--",
                 sys.executable, "-B", str(worker2), "check", "nas1", self.ref, self.head, self.tree, self.base],
                env=env, capture_output=True, text=True, check=False,
            )
            self.assertEqual(start_res.returncode, 0, start_res.stdout + start_res.stderr)
            wait_res = subprocess.run([long_job, "wait", job2, "--timeout", "60"], env=env,
                                      capture_output=True, text=True, check=False)
            self.assertEqual(wait_res.returncode, 0, wait_res.stdout + wait_res.stderr)
            self.assertEqual(land.read_json(folder2 / "record.json")["exit_code"], 0)
            v2 = land.read_json(pidfile2)
            self.addCleanup(self.kill_pid_if_matches, v2["pid"], v2["start"])
            clean2 = subprocess.run([sys.executable, "-B", str(worker2), "cleanup", "nas1"],
                                    env=env, capture_output=True, text=True, check=False)
            self.assertEqual(clean2.returncode, 0, clean2.stdout + clean2.stderr)
            self.assertTrue(worktree2.is_dir(), "worktree was removed while stealth descendant was alive")
            self.assertIn(f"preserved remote copy: nas1:{worktree2}", clean2.stdout)
            self.assertTrue((folder2 / "cleanup-receipt.json").is_file())
        finally:
            if pidfile2.is_file():
                v2 = land.read_json(pidfile2)
                self.kill_pid_if_matches(v2["pid"], v2["start"])

    def test_cleanup_removes_setsid_job_once_all_descendants_proven_ended(self):
        long_job = shutil.which("long-job")
        if not long_job or sys.platform != "linux":
            self.skipTest("installed long-job on Linux is required")
        lj_home = self.root / "long-job-home-clean"
        lj_home.mkdir()
        env = {**os.environ, "LONG_JOB_HOME": str(lj_home)}
        folder = self.runs / "setsid-clean-exit0"
        folder.mkdir(parents=True)
        worktree = self.root / "setsid-tree-clean"
        check_ok = self.put(self.root, "check_ok.py", f"""import json, subprocess, sys
child = subprocess.Popen([sys.executable, "-c", "pass"], start_new_session=True)
child.wait()
print(json.dumps({{"schema_id": "pm.landing_check.report.v1", "commit": {self.head!r},
                   "base": {self.base!r}, "blocking": 0, "subcheck_timeout_seconds": {land.TIMEOUT}}}))
""")
        worker = self.prepare_setsid_worker(folder, worktree, check_ok)
        job = land.job_name(folder)
        start_res = subprocess.run(
            [long_job, "start", job, "--via", "setsid", "--log", str(folder / "check.log"), "--",
             sys.executable, "-B", str(worker), "check", "nas1", self.ref, self.head, self.tree, self.base],
            env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(start_res.returncode, 0, start_res.stdout + start_res.stderr)
        wait_res = subprocess.run([long_job, "wait", job, "--timeout", "60"], env=env,
                                  capture_output=True, text=True, check=False)
        self.assertEqual(wait_res.returncode, 0, wait_res.stdout + wait_res.stderr)
        self.assertTrue(worktree.is_dir())
        # First confirm that missing worker process metadata on a setsid job preserves the copy.
        meta_path = land.proc_file(worktree)
        saved_meta = meta_path.read_bytes()
        meta_path.unlink()
        clean_missing = subprocess.run([sys.executable, "-B", str(worker), "cleanup", "nas1"],
                                       env=env, capture_output=True, text=True, check=False)
        self.assertEqual(clean_missing.returncode, 0, clean_missing.stdout + clean_missing.stderr)
        self.assertTrue(worktree.is_dir())
        self.assertIn("state unverified-processes", clean_missing.stdout)
        meta_path.write_bytes(saved_meta)
        (folder / "cleanup-receipt.json").unlink()

        # Confirm that a live post-start process holding an open fd in the worktree also preserves the copy.
        holder = subprocess.Popen(
            [sys.executable, "-c", f"import time; fh = open({str(worktree / 'tracked.txt')!r}, 'rb'); time.sleep(30)"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        self.addCleanup(lambda: (holder.kill(), holder.wait()) if holder.poll() is None else None)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                if any(os.readlink(f"/proc/{holder.pid}/fd/{fd}") == os.path.realpath(worktree / "tracked.txt")
                       for fd in os.listdir(f"/proc/{holder.pid}/fd")):
                    break
            except OSError:
                pass
            time.sleep(0.05)
        clean_fd = subprocess.run([sys.executable, "-B", str(worker), "cleanup", "nas1"],
                                  env=env, capture_output=True, text=True, check=False)
        self.assertEqual(clean_fd.returncode, 0, clean_fd.stdout + clean_fd.stderr)
        self.assertTrue(worktree.is_dir())
        self.assertIn("state active-processes", clean_fd.stdout)
        holder.kill()
        holder.wait()
        (folder / "cleanup-receipt.json").unlink()

        # A fixture descendant whose environ is unreadable must still preserve the copy:
        # production treats unreadable as unverified, whatever the process inventory.
        unreadable_pidfile = self.root / "unreadable-child.json"
        unreadable = subprocess.Popen(
            [sys.executable, "-c",
             "import ctypes, json, os, time\n"
             "from pathlib import Path\n"
             "ctypes.CDLL('libc.so.6', use_errno=True).prctl(4, 0, 0, 0, 0)\n"
             f"Path({str(unreadable_pidfile)!r}).write_text(json.dumps({{'pid': os.getpid()}}))\n"
             "time.sleep(30)\n"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        self.addCleanup(lambda: (unreadable.kill(), unreadable.wait()) if unreadable.poll() is None else None)
        deadline = time.monotonic() + 5
        while not unreadable_pidfile.is_file() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertTrue(unreadable_pidfile.is_file())
        clean_unreadable = subprocess.run([sys.executable, "-B", str(worker), "cleanup", "nas1"],
                                          env=env, capture_output=True, text=True, check=False)
        self.assertEqual(clean_unreadable.returncode, 0, clean_unreadable.stdout + clean_unreadable.stderr)
        self.assertTrue(worktree.is_dir())
        self.assertIn("state unverified-processes", clean_unreadable.stdout)
        unreadable.kill()
        unreadable.wait()
        (folder / "cleanup-receipt.json").unlink()

        # An unrelated host process — orphaned to init, own session, unreadable environ —
        # must not decide this fixture's cleanup. This is the observed flake: the expected
        # process inventory ignores processes outside the fixture.
        orphan_pidfile = self.root / "orphan.json"
        orphan_launcher = subprocess.Popen(
            [sys.executable, "-c",
             "import ctypes, json, os, time\n"
             "from pathlib import Path\n"
             "if os.fork() != 0:\n"
             "    os._exit(0)\n"
             "os.setsid()\n"
             "os.chdir('/')\n"
             "ctypes.CDLL('libc.so.6', use_errno=True).prctl(4, 0, 0, 0, 0)\n"
             "start = Path(f'/proc/{os.getpid()}/stat').read_text().rsplit(')', 1)[1].split()[19]\n"
             f"Path({str(orphan_pidfile)!r}).write_text(json.dumps({{'pid': os.getpid(), 'start': start}}))\n"
             "time.sleep(30)\n"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        orphan_launcher.wait()
        deadline = time.monotonic() + 5
        while not orphan_pidfile.is_file() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertTrue(orphan_pidfile.is_file())
        orphan = land.read_json(orphan_pidfile)
        self.addCleanup(self.kill_pid_if_matches, orphan["pid"], orphan["start"])
        orphan_ppid = int(Path(f"/proc/{orphan['pid']}/stat").read_text().rsplit(")", 1)[1].split()[1])
        self.assertNotEqual(orphan_ppid, os.getpid())
        with self.assertRaises(PermissionError):
            Path(f"/proc/{orphan['pid']}/environ").read_bytes()

        clean = subprocess.run([sys.executable, "-B", str(worker), "cleanup", "nas1"],
                               env=env, capture_output=True, text=True, check=False)
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertIn(f"Removed temporary remote worktree {worktree}", clean.stdout)
        self.assertFalse(worktree.exists())
        self.assertFalse((folder / "cleanup-receipt.json").exists())

    def test_job_name_is_valid_with_long_mixed_case_branch(self):
        folder = land.new_run("fix/" + "Case" * 50, self.head)
        self.assertRegex(land.job_name(folder), r"^[a-z0-9][a-z0-9_.-]{0,63}$")

    def lease_after_verify(self):
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(self.verify(self.head, self.base), 0)
        self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())
        return output.getvalue()

    def assert_no_lease(self, reason):
        with redirect_stdout(io.StringIO()) as output, self.assertRaisesRegex(land.Refusal, reason) as refused:
            self.verify(self.head, self.base)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())
        self.git(self.shared, "merge", "--ff-only", self.head)
        with self.assertRaisesRegex(land.Refusal, "no `verify` recorded publication"):
            land.publish_main(self.shared, self.base, self.head)
        self.issue_lease()
        with self.assertRaisesRegex(land.Refusal, reason):
            land.publish_main(self.shared, self.base, self.head)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        land.lease_record_path(self.base, self.head).unlink()
        return str(refused.exception)

    def publish_after_merge(self):
        self.git(self.shared, "merge", "--ff-only", self.head)
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(land.publish_main(self.shared, self.base, self.head), 0)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.head)
        return output.getvalue()

    def test_publish_prints_and_keeps_the_readers_word_that_let_the_landing_through(self):
        self.make_blocked_record("row one", "row two")
        self.let_a_reader_judge(("row one", "row two"))
        self.lease_after_verify()
        (filed,), word = self.filed, land.FILED_RUNS / "word-1.json"
        self.assertNotIn("readers_words", land.read_json(land.lease_record_path(self.base, self.head)))
        said = self.publish_after_merge()
        for text in ("2 of 2 blocking rows land on the word of the reader the reader", str(filed), land.file_hash(word),
                     "row one: the new name is meant (Plans/evidence.md:1)", "row two: "):
            self.assertIn(text, said)
        self.assertEqual(land.read_json(land.lease_record_path(self.base, self.head))["readers_words"], [{
            "run": str(filed), "run_sha256": land.file_hash(filed), "reader": "the reader", "word": str(word),
            "sha256": land.file_hash(word), "commit": self.head, "base": self.base,
            "rows": [{"key": key, "reason": "the new name is meant", "place": "Plans/evidence.md:1"}
                     for key in ("row one", "row two")]}])

    def test_the_readers_word_is_kept_before_the_first_push(self):
        self.make_record(2)
        self.let_a_reader_judge()
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        with (patch.object(land, "push_targets", return_value=[(["gone"], str(self.root / "no-such.git"))]),
              redirect_stdout(io.StringIO()), self.assertRaisesRegex(land.Refusal, "push exited")):
            land.publish_main(self.shared, self.base, self.head)
        self.assertEqual(land.read_json(land.lease_record_path(self.base, self.head))["readers_words"][0]["reader"], "the reader")

    def test_publish_reads_the_review_and_the_readers_word_as_they_stand_then(self):
        self.make_record(2)
        self.let_a_reader_judge()
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        word, withdrawal = land.FILED_RUNS / "word-1.json", self.filed[0].with_name("vm.lead--review-1-withdrawn.json")
        kept = word.read_bytes()
        word.write_bytes(kept + b" ")
        with self.assertRaisesRegex(land.Refusal, "is not the one the run names"):
            land.publish_main(self.shared, self.base, self.head)
        word.write_bytes(kept)
        land.write_json(withdrawal, {**land.read_json(self.filed[0]), "id": withdrawal.stem, "corrects": "vm.lead--review-1",
                                     "void": {"reason": "read the wrong commit"}})
        with self.assertRaisesRegex(land.Refusal, "withdrawn or corrected by vm.lead--review-1-withdrawn"):
            land.publish_main(self.shared, self.base, self.head)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        withdrawal.unlink()
        self.publish_after_merge()

    def renewed(self, **files):
        folder = self.root / "renewed"
        for name, text in {"VALIDATOR_RECEIPT.json": "new", "closure/EVIDENCE.json": "new", **files}.items():
            self.put(folder, name, text)
        return {"folder": str(folder), "files": land.certificate_files(folder)}

    def make_certificate_record(self, code=1, **facts):
        self.installed = self.shared / land.READINESS
        self.put(self.installed, "VALIDATOR_RECEIPT.json", "old")
        self.make_record(code)
        report = self.folder / "landing-check.json"
        land.write_json(report, {**land.read_json(report), **facts})
        record = {**land.read_json(self.path), "report_sha256": land.file_hash(report),
                  "ignored_inputs": land.guarded_input_manifest(self.shared, self.head)}
        land.write_json(self.path, record)
        land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")
        self.git(self.clone, "worktree", "remove", "--force", str(self.remote))

    def test_publish_installs_exactly_the_renewed_certificate_the_check_judged_and_keeps_the_one_before(self):
        renewed = self.renewed()
        self.make_certificate_record(renewed_certificate=renewed)
        self.lease_after_verify()
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "old")
        said = self.publish_after_merge()
        self.assertEqual(land.certificate_files(self.installed), renewed["files"])
        before = land.LEASE_DIR / f"certificate-before-{self.head}"
        self.assertEqual((before / "VALIDATOR_RECEIPT.json").read_text(), "old")
        self.assertIn(f"Installed the renewed event certificate from {renewed['folder']}; the one before is in {before}", said)
        self.assertEqual(land.read_json(land.lease_record_path(self.base, self.head))["renewed_certificate"], renewed)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.publish_main(self.shared, self.base, self.head), 0)
        self.assertEqual((before / "VALIDATOR_RECEIPT.json").read_text(), "old")

    def test_a_renewed_certificate_that_is_not_the_judged_one_any_more_stops_the_landing(self):
        renewed = self.renewed()
        self.make_certificate_record(renewed_certificate=renewed)
        for change in (lambda folder: self.put(folder, "VALIDATOR_RECEIPT.json", "other"),
                       lambda folder: self.put(folder, "one-more.json", "{}"), shutil.rmtree):
            with self.subTest(change=change):
                change(Path(renewed["folder"]))
                self.assert_no_lease("is not the one the check judged: check the branch again")
                self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "old")
                self.git(self.shared, "reset", "--keep", self.base)
                shutil.rmtree(renewed["folder"], ignore_errors=True)
                self.assertEqual(self.renewed(), renewed)

    def publish_to(self, *targets):
        self.git(self.shared, "merge", "--ff-only", self.head)
        with (patch.object(land, "push_targets", return_value=[([name], str(url)) for name, url in targets]),
              redirect_stdout(io.StringIO()), self.assertRaises(land.Refusal) as refused):
            land.publish_main(self.shared, self.base, self.head)
        return str(refused.exception)

    def test_a_push_that_reached_nobody_puts_the_certificate_before_back(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        self.git(self.origin, "config", "receive.denyNonFastForwards", "true")
        hook = self.put(self.origin, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.assertIn("the certificate that was installed before is back", self.publish_to(("origin", self.origin)))
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "old")
        self.assertEqual([*land.LEASE_DIR.glob("certificate-*")], [])
        hook.unlink()
        self.publish_after_merge()
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "new")

    def test_a_push_that_reached_one_of_two_readable_targets_keeps_the_renewed_certificate(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        second = self.root / "second.git"
        self.git(self.root, "clone", "-q", "--bare", str(self.origin), str(second))
        hook = self.put(second, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.assertNotIn("is back", self.publish_to(("origin", self.origin), ("second", second)))
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "new")

    def test_a_certificate_that_stood_there_before_this_landing_stays_when_nothing_was_pushed(self):
        renewed = self.renewed()
        self.make_certificate_record(renewed_certificate=renewed)
        self.lease_after_verify()
        shutil.copytree(renewed["folder"], self.installed, dirs_exist_ok=True)
        hook = self.put(self.origin, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.assertNotIn("is back", self.publish_to(("origin", self.origin)))
        self.assertEqual(land.certificate_files(self.installed), renewed["files"])

    def test_the_renewed_certificate_is_not_installed_after_the_lock_changed_hands(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        real = land.require_publishable

        def then_somebody_else_holds_the_lock(*args):
            facts = real(*args)
            self.write_holder("agent: other\nbranch: fix/other\ntime: now\n")
            return facts

        with (patch.object(land, "require_publishable", side_effect=then_somebody_else_holds_the_lock),
              patch.object(land, "install_certificate") as install, redirect_stdout(io.StringIO()),
              self.assertRaisesRegex(land.Refusal, "before the renewed certificate is installed")):
            land.publish_main(self.shared, self.base, self.head)
        install.assert_not_called()

    def test_a_push_that_reached_one_target_or_an_unread_one_keeps_the_renewed_certificate(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        self.assertNotIn("is back", self.publish_to(("origin", self.origin), ("gone", self.root / "no-such.git")))
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "new")
        self.git(self.origin, "update-ref", land.MAIN_REF, self.base)
        self.assertNotIn("is back", self.publish_to(("gone", self.root / "no-such.git")))
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "new")

    def test_a_publish_that_died_around_the_swap_is_finished_or_undone_by_the_next_one(self):
        renewed = self.renewed()
        self.make_certificate_record(renewed_certificate=renewed)
        self.lease_after_verify()
        before = land.LEASE_DIR / f"certificate-before-{self.head}"
        self.installed.rename(before)
        hook = self.put(self.origin, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        for died in ("before the new one stood", "after it"):
            with self.subTest(died=died):
                self.assertIn("installed before is back", self.publish_to(("origin", self.origin)))
                self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "old")
                shutil.copytree(self.installed, before)
                shutil.copytree(renewed["folder"], self.installed, dirs_exist_ok=True)
        hook.unlink()
        self.publish_after_merge()
        self.assertEqual(land.certificate_files(self.installed), renewed["files"])
        self.assertEqual((before / "VALIDATOR_RECEIPT.json").read_text(), "old")

    def test_the_certificate_before_is_back_before_the_refused_one_is_deleted(self):
        renewed = self.renewed()
        installed, before = self.shared / land.READINESS, land.LEASE_DIR / f"certificate-before-{self.head}"
        shutil.copytree(renewed["folder"], installed)
        self.put(before, "VALIDATOR_RECEIPT.json", "old")
        with patch.object(land.shutil, "rmtree", side_effect=OSError("busy")), self.assertRaisesRegex(OSError, "busy"):
            land.put_certificate_back(before, renewed)
        self.assertEqual((installed / "VALIDATOR_RECEIPT.json").read_text(), "old")

    def test_the_certificate_before_is_not_put_over_one_that_somebody_else_installed(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        hook = self.put(self.origin, "hooks/pre-receive",
                        f"#!/bin/sh\necho other > {shlex.quote(str(self.installed / 'VALIDATOR_RECEIPT.json'))}\nexit 1\n")
        hook.chmod(0o755)
        self.assertIn("by now another certificate is installed", self.publish_to(("origin", self.origin)))
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "other\n")
        self.assertEqual((land.LEASE_DIR / f"certificate-before-{self.head}" / "VALIDATOR_RECEIPT.json").read_text(), "old")

    def test_a_certificate_that_cannot_be_put_in_place_stops_the_landing_before_the_push(self):
        self.make_certificate_record(renewed_certificate=self.renewed())
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        real = Path.rename

        def rename(path, target):
            if "incoming" in path.name:
                raise OSError("no room")
            return real(path, target)

        with patch.object(Path, "rename", rename), redirect_stdout(io.StringIO()), self.assertRaisesRegex(OSError, "no room"):
            land.publish_main(self.shared, self.base, self.head)
        with (patch.object(land.shutil, "copyfile", side_effect=lambda source, target: Path(target).write_text("torn")),
              redirect_stdout(io.StringIO()), self.assertRaisesRegex(land.Refusal, "is not the one the check judged; nothing was pushed")):
            land.publish_main(self.shared, self.base, self.head)
        self.assertEqual((self.installed / "VALIDATOR_RECEIPT.json").read_text(), "old")
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    def test_a_landing_that_leaves_a_lapsed_certificate_says_so_and_keeps_the_debt_in_its_record(self):
        lapsed = {"recorded_at": "2026-12-25T02:14:09Z", "since": "2026-12-26T00:00:00+00:00", "commit": self.head,
                  "age_days": 0.1, "documents": [{"path": "Plans/Decision_Log.md", "commit": self.head}]}
        self.make_certificate_record(code=1, lapsed_certificate=lapsed, renewed_certificate=None)
        self.lease_after_verify()
        self.assertIn("leaves an open debt: the event certificate has lapsed, 1 of its sources changed", self.publish_after_merge())
        kept = land.read_json(land.lease_record_path(self.base, self.head))
        self.assertEqual((kept["lapsed_certificate"], "renewed_certificate" in kept), (lapsed, False))

    def test_publish_refuses_a_receipt_or_report_changed_after_verify(self):
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        for path, reason in ((self.path, "changed after `verify` issued the lease"),
                             (self.folder / "landing-check.json", "path or SHA-256 changed")):
            with self.subTest(path=path.name):
                kept = path.read_bytes()
                path.write_bytes(kept + b"\n")
                with self.assertRaisesRegex(land.Refusal, reason):
                    land.publish_main(self.shared, self.base, self.head)
                path.write_bytes(kept)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        self.publish_after_merge()

    def test_publish_refuses_a_lease_whose_record_names_no_receipt_until_verify_runs_again(self):
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        path = land.lease_record_path(self.base, self.head)
        issued = land.read_json(path)
        for changes in ({"schema": "pm.land.publish_lease.v1"}, {"receipt": None}, {"receipt_sha256": None}):
            with self.subTest(changes=changes):
                land.write_json(path, {**issued, **changes})
                with self.assertRaisesRegex(land.Refusal, "Run `verify` immediately before publishing"):
                    land.publish_main(self.shared, self.base, self.head)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        self.lease_after_verify()
        self.publish_after_merge()

    def test_publish_takes_only_the_receipt_its_lease_was_issued_for(self):
        self.lease_after_verify()
        self.git(self.shared, "merge", "--ff-only", self.head)
        for receipt, reason in ((self.folder / "other.json", "is not the receipt this lease was issued for"),
                                (self.path, "expects a Concepts-only receipt")):
            with self.subTest(receipt=receipt.name), self.assertRaisesRegex(land.Refusal, reason):
                land.publish_main(self.shared, self.base, self.head, receipt=receipt)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    def test_publish_refuses_a_receipt_measured_against_a_commit_that_is_not_on_the_lease(self):
        lease = self.base
        self.base = self.git(self.shared, "commit-tree", f"{lease}^{{tree}}", "-p", lease, "-m", "beside main").stdout.strip()
        self.make_record(0)
        self.issue_lease(lease)
        self.git(self.shared, "merge", "--ff-only", self.head)
        with self.assertRaisesRegex(land.Refusal, f"receipt base {self.base} must be on the publication lease {lease}"):
            land.publish_main(self.shared, lease, self.head)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), lease)

    def refuse_a_file_that_changes_during_verify(self, changed, reason):
        kept = changed.read_bytes()

        def verify_then_change(host, *args, **kwargs):
            answer = self.local_verify(host, *args, **kwargs)
            changed.write_bytes(kept + b"\n")
            return answer

        with (patch.object(land, "ssh", side_effect=verify_then_change), redirect_stdout(io.StringIO()) as output,
              self.assertRaisesRegex(land.Refusal, reason)):
            land.verify_receipt(self.path, self.head, self.base)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())
        changed.write_bytes(kept)

    def test_verify_of_a_single_landing_refuses_a_report_that_changes_while_it_runs(self):
        rows = self.folder / "rows.json"
        land.write_json(rows, {"rows": []})
        self.make_record(0, row_report=str(rows), row_report_sha256=land.file_hash(rows))
        for report in (self.folder / "landing-check.json", rows):
            with self.subTest(report.name):
                self.refuse_a_file_that_changes_during_verify(
                    report, f"{report.name} no longer matches the SHA-256 its receipt records")
        self.lease_after_verify()

    def test_the_last_look_of_a_single_landing_reads_no_exports(self):
        export = self.folder / "subchecks" / "exports" / "validate-audit-closure.json"
        export.parent.mkdir(parents=True)
        export.write_text("{}", encoding="utf-8")
        self.make_record(0, export_reports=[{"path": str(export), "sha256": land.file_hash(export)}])

        def verify_then_remove(host, *args, **kwargs):
            answer = self.local_verify(host, *args, **kwargs)
            export.unlink()
            return answer

        with patch.object(land, "ssh", side_effect=verify_then_remove), redirect_stdout(io.StringIO()) as output:
            self.assertEqual(land.verify_receipt(self.path, self.head, self.base), 0)
        self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())

    def test_a_lease_that_was_not_recorded_is_not_announced(self):
        with (patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()) as output,
              patch.object(land, "record_publish_lease", side_effect=OSError("no room")), self.assertRaisesRegex(OSError, "no room")):
            land.verify_receipt(self.path)
        self.assertNotIn("Verified", output.getvalue())

    def test_verify_takes_a_receipt_named_through_a_parent_folder(self):
        recorded, self.path = self.path, self.folder / ".." / self.folder.name / self.path.name
        self.lease_after_verify()
        self.assertEqual(land.read_json(land.lease_record_path(self.base, self.head))["receipt"], str(recorded))
        self.publish_after_merge()

    def test_every_refusal_says_the_way_out(self):
        for code, shard, words in ((3, 0, ("could not run", ".stderr", "check it again")),
                                   (0, 1, ("shards.json", "regenerate the shards", "check it again")),
                                   (2, 0, ("Repair the branch", "--readers-word", "row one"))):
            with self.subTest(code=code, shard=shard):
                record = self.make_record(code, shard_exit_code=shard)
                with self.assertRaises(land.Refusal) as refused:
                    land.require_landable(self.folder, record, ())
                for word in words:
                    self.assertIn(word, str(refused.exception))

    def test_a_check_that_left_no_readable_report_is_refused_as_could_not_run(self):
        report = self.folder / "landing-check.json"
        report.write_text("", encoding="utf-8")
        for code in (0, 1, 2):
            with self.subTest(code=code), self.assertRaisesRegex(
                    land.Refusal, rf"exit {code} came without a readable report.*landing-check\.stderr and check again"):
                land.validate_check_report(report, self.head, self.base, code)

    def test_a_report_that_names_blocking_rows_does_not_pass_as_exit_zero_or_one(self):
        self.make_record(2)
        report = self.folder / "landing-check.json"
        document = land.read_json(report)
        for blocking, rows in ((0, ["row one"]), (1, [])):
            land.write_json(report, {**document, "blocking": blocking, "blocking_rows": rows})
            for code in (0, 1):
                with self.subTest(code=code, rows=rows), self.assertRaisesRegex(land.Refusal, "disagrees with the reported"):
                    land.validate_check_report(report, self.head, self.base, code)

    def test_verify_issues_the_lease_for_checker_exits_zero_and_one(self):
        for code in (0, 1):
            with self.subTest(code=code):
                self.make_record(code)
                self.lease_after_verify()

    def test_verify_refuses_a_check_that_could_not_run_even_with_a_readers_word(self):
        self.make_record(3)
        self.let_a_reader_judge()
        self.assert_no_lease("checker exit 3 blocks publication")

    def test_verify_refuses_a_red_shard_check_even_with_a_readers_word(self):
        for code in (0, 1, 2, 3):
            with self.subTest(code=code):
                self.make_record(code, shard_exit_code=1)
                self.let_a_reader_judge()
                self.assert_no_lease("shard check exit 1 blocks publication")

    def test_verify_refuses_checker_exit_two_without_a_readers_word_and_names_the_rows(self):
        self.make_record(2)
        self.assertIn("No word covers: row one", self.assert_no_lease("checker exit 2 blocks publication with 1 rows"))
        self.git(self.shared, "reset", "--keep", self.base)
        with (patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()),
              self.assertRaisesRegex(land.Refusal, "No word covers: row one")):
            land.verify_receipt(self.path)

    def make_blocked_record(self, *keys, evidence=None):
        self.make_record(2)
        report = self.folder / "landing-check.json"
        document = land.read_json(report)
        document.update(blocking=len(keys), blocking_rows=list(keys),
                        blocking_evidence=said_by(*keys) if evidence is None else evidence)
        land.write_json(report, document)
        record = land.read_json(self.path)
        record["report_sha256"] = land.file_hash(report)
        land.write_json(self.path, record)
        land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")

    def test_a_readers_word_on_every_blocking_row_issues_the_lease_whatever_the_review_says_of_the_change(self):
        self.make_blocked_record("row one", "row two", "row two")
        for verdict in ("pass", "fail"):
            with self.subTest(verdict=verdict):
                self.let_a_reader_judge(("row two", "row one"), review={"review": {"of": "vm.lead--build-1", "verdict": verdict}})
                self.assertIn("2 of 3 blocking rows land on the word of", self.lease_after_verify())

    def test_two_reviews_may_each_judge_a_part_of_the_rows(self):
        self.make_blocked_record("row one", "row two")
        self.filed = [file_a_readers_word(self, ("row one",)), file_a_readers_word(self, ("row two",), name="2")]
        self.lease_after_verify()
        for filed in ([self.filed[0]], [self.filed[1]]):
            with self.subTest(filed=filed), patch.object(self, "filed", filed):
                self.git(self.shared, "reset", "--keep", self.base)
                land.lease_record_path(self.base, self.head).unlink(missing_ok=True)
                self.assert_no_lease("No word covers: row " + ("two" if filed[0].stem.endswith("1") else "one"))

    def test_verify_takes_the_filed_reviews_from_the_command_line(self):
        self.make_blocked_record("row one", "row two")
        filed = [file_a_readers_word(self, ("row one",)), file_a_readers_word(self, ("row two",), name="2")]
        words = [part for run in filed for part in ("--readers-word", str(run))]
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["verify", "--receipt", str(self.path), *words]), 0)
        issued = land.read_json(land.lease_record_path(self.base, self.head))
        self.assertEqual((issued["readers_words_filed"], issued["lock_dir"]), ([*map(str, filed)], str(land.LOCK_DIR)))
        self.assertEqual(datetime.fromisoformat(issued["issued_utc"]).utcoffset(), timedelta(0))

    def test_a_readers_word_for_another_check_or_without_reason_and_place_is_refused(self):
        self.make_record(2)
        row = {"key": "row one", "reason": "meant", "place": "Plans/a.md:1"}
        for field, value, reason in (
                ("schema_id", "pm.landing_ruling.v1", "its schema_id is"), ("commit", self.base, "its commit is"),
                ("base", self.head, "its base is"), ("receipt_sha256", "0" * 64, "its receipt_sha256 is"),
                ("report_sha256", "0" * 64, "its report_sha256 is"), ("receipt", str(self.root / "record.json"), "outside the landing"),
                ("receipt", None, "TypeError"), ("rows", None, "TypeError"), ("rows", ["row one"], "AttributeError"),
                *(("rows", [{**row, part: value}], "no key, no reason or no place") for part in row for value in (None, "", " \n", 1)),
                ("rows", [{**row, "key": "row three"}], "a row that did not block: row three")):
            with self.subTest(field=field, value=value):
                self.let_a_reader_judge(word={field: value})
                self.assert_no_lease(f"does not cover them: .*{reason}")
                self.git(self.shared, "reset", "--keep", self.base)
        self.let_a_reader_judge()
        self.lease_after_verify()

    def test_only_a_finished_review_by_another_task_than_the_authors_counts(self):
        self.make_record(2)
        self.let_a_reader_judge()
        word = land.read_json(self.filed[0])["evidence"][1]
        reviewed = {"of": "vm.lead--build-1", "verdict": "pass"}
        for change, reason in (
                ({"review": {"task": {"id": "the reader", "type": "build"}}}, "not a finished review"),
                ({"review": {"outcome": "failed"}}, "not a finished review"),
                ({"review": {"review": {**reviewed, "verdict": "cannot-verify"}}}, "not a finished review"),
                ({"review": {"review": None}}, "not a finished review"),
                ({"review": {"void": {"reason": "wrong"}}}, "withdrawn or corrected"),
                ({"review": {"review": {**reviewed, "of": "vm.lead--build-2"}}}, "is not filed: vm.lead--build-2"),
                ({"review": {"review": {**reviewed, "of": "vm.lead--build-?"}}}, "is not filed"),
                ({"review": {"review": {**reviewed, "of": None}}}, "is not filed: None"),
                ({"review": {"task": {"id": "the author", "type": "review"}}}, "the reader's task is the author's or has no name"),
                ({"build": {"task": {"id": "the reader", "type": "build"}}}, "the reader's task is the author's or has no name"),
                ({"review": {"task": {"id": "", "type": "review"}}}, "the reader's task is the author's or has no name"),
                ({"review": {"schema": "agent-reports/run@2"}}, "not a run as agent-report files it"),
                ({"review": {"id": "vm.lead--review-9"}}, "not a run as agent-report files it"),
                ({"review": {"evidence": []}}, "names no single reader's word"),
                ({"review": {"evidence": [word, word]}}, "names no single reader's word"),
                ({"review": {"evidence": [{**word, "label": word["label"] + " or so"}]}}, "names no single reader's word"),
                ({"review": {"evidence": [{**word, "label": word["label"] + "0"}]}}, "names no single reader's word"),
                ({"review": {"evidence": [{**word, "label": word["label"][:-64] + "0" * 64}]}}, "is not the one the run names"),
                ({"review": {"evidence": [{**word, "path": str(self.root / "gone.json")}]}}, "FileNotFoundError")):
            with self.subTest(change=change):
                self.let_a_reader_judge(**change)
                self.assert_no_lease(f"does not cover them: .*{reason}")
                self.git(self.shared, "reset", "--keep", self.base)
        self.let_a_reader_judge()
        for broken, reason in (("{", "JSONDecodeError"), ("{}", "KeyError")):
            with self.subTest(broken=broken), patch.object(self, "filed", [self.put(self.filed[0].parent, "vm.lead--torn.json", broken)]):
                self.assert_no_lease(f"does not cover them: .*{reason}")
                self.git(self.shared, "reset", "--keep", self.base)
                self.filed[0].unlink()
        elsewhere = self.root / "elsewhere.json"
        shutil.copyfile(self.filed[0], elsewhere)
        self.filed = [elsewhere]
        self.assert_no_lease("it is not a filed run under")

    def test_no_filed_copy_of_the_reviewed_run_may_be_the_readers(self):
        self.make_record(2)
        self.let_a_reader_judge()
        built = land.read_json(self.filed[0].with_name("vm.lead--build-1.json"))
        for day in ("2026-12-25", "2026-12-27"):
            with self.subTest(day=day):
                copy = self.put(self.filed[0].parents[1], f"{day}/vm.lead--build-1.json",
                                json.dumps({**built, "task": {"id": "the reader", "type": "build"}}))
                self.assert_no_lease("the reader's task is the author's or has no name")
                self.git(self.shared, "reset", "--keep", self.base)
                copy.write_text(json.dumps(built))
        self.lease_after_verify()

    def test_a_correction_counts_on_whatever_day_it_is_filed(self):
        self.make_record(2)
        self.let_a_reader_judge()
        run = land.read_json(self.filed[0])
        for day in ("2026-12-25", "2026-12-26", "2026-12-27"):
            with self.subTest(day=day):
                correction = self.put(self.filed[0].parents[1], f"{day}/vm.lead--fix-1.json",
                                      json.dumps({**run, "id": "vm.lead--fix-1", "corrects": run["id"]}))
                self.assert_no_lease("withdrawn or corrected by vm.lead--fix-1")
                self.git(self.shared, "reset", "--keep", self.base)
                correction.unlink()
        self.lease_after_verify()

    def test_a_correction_of_another_run_leaves_the_review_alone(self):
        self.make_record(2)
        self.let_a_reader_judge()
        run = land.read_json(self.filed[0])
        land.write_json(self.filed[0].with_name("vm.lead--fix-2.json"), {**run, "corrects": "vm.lead--review-10", "note": run["id"]})
        self.put(self.filed[0].parents[1], "2026-12-25/torn.json", "{")
        self.lease_after_verify()

    def judged_again(self, evidence, key="row one", **landing):
        record = {**land.read_json(self.path), **landing}
        with redirect_stdout(io.StringIO()) as self.told:
            return land.require_readers_word(self.folder, record, {"blocking_rows": [key], "blocking_evidence": evidence}, self.filed)

    def test_the_word_holds_on_a_later_commit_while_the_row_and_the_files_it_names_say_the_same(self):
        self.make_record(2)
        self.let_a_reader_judge()
        later = "f" * 40
        (word,) = self.judged_again(said_by("row one"), head=later)
        self.assertEqual((word["commit"], [row["key"] for row in word["rows"]]), (self.head, ["row one"]))
        self.make_blocked_record("row one", "row two")
        self.let_a_reader_judge(("row one", "row two"))
        (word,) = self.judged_again(said_by("row one"), head=later)
        self.assertEqual([row["key"] for row in word["rows"]], ["row one"])
        self.assertNotIn("evidence", word)
        self.make_record(2)
        self.let_a_reader_judge()
        same = said_by("row one")["row one"]
        for name, evidence in (("the file changed", {**same, "files": {"Plans/evidence.md": "3" * 64}}),
                               ("a file is gone", {**same, "files": {}}),
                               ("it names one more", {**same, "files": {**same["files"], "Plans/b.md": "2" * 64}}),
                               ("it says another thing", {**same, "says": ["4" * 64]}),
                               ("it is there twice", {**same, "says": same["says"] * 2})):
            with self.subTest(name=name), self.assertRaisesRegex(land.Refusal, "No word covers: row one"):
                self.judged_again({"row one": evidence}, head=later)
        with self.assertRaisesRegex(land.Refusal, "No word covers: row two"):
            self.judged_again(said_by("row two"), key="row two", head=later)

    def test_the_record_names_only_the_reader_whose_word_still_holds(self):
        self.make_blocked_record("row one", evidence=said_by("row one", said="3"))
        self.let_a_reader_judge()
        with patch.object(self, "path", self.receipt_of_another_landing(self.base, self.base)):
            report = Path(land.read_json(self.path)["report"])
            land.write_json(report, {**land.read_json(report), "blocking_evidence": said_by("row one")})
            land.write_json(self.path, {**land.read_json(self.path), "report_sha256": land.file_hash(report)})
            self.filed.append(file_a_readers_word(self, name="2"))
        used = self.judged_again(said_by("row one"))
        self.assertEqual([(Path(word["run"]).stem, len(word["rows"])) for word in used],
                         [("vm.lead--review-2", 1)])
        self.assertEqual(re.findall(r"vm.lead--review-\d", self.told.getvalue()), ["vm.lead--review-2"])

    def test_the_word_on_a_row_that_names_no_file_holds_for_that_commit_and_base_alone(self):
        nowhere = said_by("row one", files=())
        self.make_blocked_record("row one", evidence=nowhere)
        self.let_a_reader_judge()
        self.assertEqual(len(self.judged_again(nowhere)), 1)
        for landing in ({"head": "f" * 40}, {"base": "f" * 40}):
            with self.subTest(landing=landing), self.assertRaisesRegex(land.Refusal, "No word covers: row one"):
                self.judged_again(nowhere, **landing)

    def test_rows_only_a_repair_lets_land_are_refused_before_any_word_is_read(self):
        page, plain = "run-gates|validate_pm7_canon|L-2||aa", "run-gates|lint_path_refs|missing|Plans/a.md|aa"
        cases = [(page, {}, "a page check always stops"), ("audit-governance|shards|shard_hash_stale|Plans/a.md|aa", {}, "generated again"),
                 ("run-gates|check_shards|shard_hash_stale|Plans/a.md|aa", {}, "generated again"),
                 ("run-gates|verify_spec_lock|missing|Plans/a.md|aa", {}, "not a reader's to judge"),
                 ("audit-governance|spec_lock|missing|Plans/a.md|aa", {}, "not a reader's to judge"),
                 ("run-gates|lint_path_refs|missing|Plans/Spec_Lock.json|aa", {}, "names a locked file"),
                 ("run-gates|lint_path_refs|missing|Plans/ledgers/p6/w-1/a.json|aa", {}, "names a locked file"),
                 (plain, {"Plans/ledgers/v2/pldg-1/state/deferred_item.json": "2" * 64}, "names a locked file"),
                 *((f"run-gates|lint_path_refs|{error}||aa", {}, "gave no answer") for error in land.PAGE_NO_ANSWER_ERRORS)]
        for key, files, reason in cases:
            with self.subTest(key=key, files=files), self.assertRaisesRegex(land.Refusal, f"Only a repair .*{re.escape(key)} .*{reason}"):
                land.require_readers_word(self.folder, self.record, {
                    "blocking_rows": [plain, key], "blocking_evidence": {plain: {"says": [], "files": {}}, key: {"says": [], "files": files}}}, ["unread"])
        with self.assertRaisesRegex(land.Refusal, "Only a repair .*the inventory is old .it is not a row of a check"):
            land.require_readers_word(self.folder, self.record, {"blocking_rows": ["the inventory is old"], "blocking_evidence": {}}, ["unread"])

    def test_the_audits_own_ledger_and_the_open_ledgers_are_a_readers_to_judge(self):
        for path in ("Plans/.audits/event-authority-2026-08-12/individual-disposition/LEDGER.jsonl",
                     "Plans/ledgers/v2/pldg-1/ledger.json", "Plans/Spec_Lock_Notes.md", "Plans/Spec_Lock.json.md"):
            key = f"audit-governance|implementation_readiness|a_row|{path}|aa"
            with self.subTest(path=path):
                self.assertIsNone(land.only_a_repair(key, {key: {"says": [], "files": {path: "2" * 64}}}))

    def test_a_report_without_named_blocking_rows_cannot_be_judged_by_a_reader(self):
        self.make_blocked_record()
        self.let_a_reader_judge(())
        self.assert_no_lease("does not name the blocking rows")
        record = land.read_json(self.path)
        for rows, evidence in ((None, {}), ([], {}), ("row one", {}), ({"row one": 1}, {}), ([1], {}), (["row one", None], {}),
                               ([{"key": "row one"}], {}), (["row one"], None)):
            with self.subTest(rows=rows, evidence=evidence):
                land.write_json(self.folder / "landing-check.json", {"blocking_rows": rows, "blocking_evidence": evidence})
                with self.assertRaisesRegex(land.Refusal, "does not name the blocking rows"):
                    land.require_landable(self.folder, record, ())

    def test_a_refusal_names_twenty_rows_and_counts_the_rest(self):
        rows = [f"row {number:02}" for number in range(25)]
        self.assertEqual(land.named_keys(land.Counter(rows[:20])), "; ".join(rows[:20]))
        self.assertEqual(land.named_keys(land.Counter(rows)), "; ".join(rows[:20]) + "; and 5 more")

    def test_only_a_full_check_that_ended_with_two_names_blocking_rows_of_a_concepts_landing(self):
        for code, rows, named in ((2, ["row two", "row one"], ["the full check's blocking rows: row one; row two"]),
                                  (2, [], []), (2, None, []), (3, ["row one"], [])):
            with self.subTest(code=code, rows=rows):
                land.write_json(self.folder / "landing-check.json", {"blocking_rows": rows})
                self.assertEqual(land.stopping_concepts_checks(
                    self.folder, {"kind": land.CONCEPTS_ONLY, "concepts_comparison": {}, "exit_code": code}), named)

    def test_verify_after_cleanup_is_read_only_for_a_judged_checker_exit_two(self):
        self.make_record(2)
        self.let_a_reader_judge()
        self.cleanup()
        self.assertFalse(self.remote.exists())
        self.assertTrue(land.receipt_witness(self.folder).is_file())
        files = [*self.folder.iterdir(), land.receipt_witness(self.folder), self.shared / ".git/index",
                 self.shared / ".git/FETCH_HEAD", self.clone / ".git/index"]
        before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}
        with patch.object(land, "ssh", side_effect=self.local_verify):
            self.assertEqual(land.main(["verify", "--receipt", str(self.path), "--readers-word", str(self.filed[0])]), 0)
        self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files})
        self.assertEqual(set(self.folder.iterdir()), set(files[:-4]))
        self.assertFalse(self.remote.exists())

    def test_verify_validates_both_shared_checkout_publication_states(self):
        self.assertEqual(self.verify(self.head, self.base), 0)
        self.git(self.shared, "merge", "--ff-only", self.head)
        self.assertEqual(self.verify(self.head, self.base), 0)

    def test_verify_uses_a_read_only_worker_stream_after_remote_cleanup(self):
        self.cleanup()
        source = Path(__file__).with_name("pm-land.py").read_text()
        start = 'if __name__ == "__main__":'
        setup = f"RUNS = Path({str(self.runs)!r})\nCLONE = Path({str(self.clone)!r})\n"
        setup += f"MACHINES['nas1'] = {socket.gethostname()!r}\n"
        setup += f"def worktree_path(_folder):\n    return Path({str(self.remote)!r})\n"
        source = source.replace(start, setup + start)
        result = subprocess.run(["python3", "-B", "-", str(self.folder), "nas1", land.file_hash(self.path)],
                                input=source, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(self.folder.iterdir()), {self.path, self.folder / "landing-check.json"})

    def test_verify_transport_failure_is_bounded_and_preserves_the_receipt(self):
        raw = self.path.read_bytes()
        with (patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 255, "", "disconnected")) as ssh,
              patch.object(land.time, "sleep"),
              self.assertRaisesRegex(land.Refusal, "could not verify.*disconnected")):
            land.verify_receipt(self.path)
        self.assertEqual(ssh.call_count, 3)
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(set(self.folder.iterdir()), {self.path, self.folder / "landing-check.json"})

    def test_verify_refuses_wrong_commit_tree_base_and_unattested_states(self):
        with self.assertRaisesRegex(land.Refusal, "receipt head"):
            self.verify(commit=self.base)
        with self.assertRaisesRegex(land.Refusal, "full 40-character"):
            self.verify(base=self.base[:12])
        with self.assertRaisesRegex(land.Refusal, "receipt base"):
            self.verify(base=self.head)
        for field, value, message in (("tree", self.head, "receipt tree"), ("full", False, "clean full"),
                                      ("clean", False, "clean full"), ("exit_code", 5, "exited unexpectedly")):
            with self.subTest(field=field):
                self.make_record(1, **{field: value})
                with self.assertRaisesRegex(land.Refusal, message):
                    self.verify()

    def test_verify_refuses_stale_tracking_base_and_moved_origin_even_if_tracking_still_matches(self):
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, self.head, self.base)
        with self.assertRaisesRegex(land.Refusal, "shared origin/main differs"):
            self.verify()
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, self.base, self.head)
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        with self.assertRaisesRegex(land.Refusal, "origin/main moved"):
            self.verify()

    def test_verify_detects_moved_topic_at_origin(self):
        self.git(self.origin, "update-ref", self.ref, self.base, self.head)
        with self.assertRaisesRegex(land.Refusal, "published topic .* changed"):
            self.verify()

    def test_verify_refuses_a_tampered_report_or_receipt(self):
        report = self.folder / "landing-check.json"
        report.write_bytes(report.read_bytes() + b" ")
        with self.assertRaisesRegex(land.Refusal, "report path or SHA-256 changed"):
            self.verify()
        self.make_record(1)
        self.path.write_bytes(self.path.read_bytes() + b" ")
        with self.assertRaisesRegex(land.Refusal, "receipt SHA-256 changed"):
            self.verify()

    def test_verify_rechecks_the_retained_remote_checkout(self):
        self.git(self.remote, "checkout", "--detach", self.base)
        with self.assertRaisesRegex(land.Refusal, "remote HEAD"):
            self.verify()
        self.git(self.remote, "checkout", "--detach", self.head)
        self.git(self.remote, "config", "core.sparseCheckout", "true")
        with self.assertRaisesRegex(land.Refusal, "sparse"):
            self.verify()
        self.git(self.remote, "config", "core.sparseCheckout", "false")
        self.put(self.remote, "tracked.txt", "dirty")
        with self.assertRaisesRegex(land.Refusal, "remote worktree is dirty"):
            self.verify()
        self.git(self.remote, "update-index", "--assume-unchanged", "--", "tracked.txt")
        with self.assertRaisesRegex(land.Refusal, "hidden entries.*tracked.txt"):
            self.verify()

    def test_shared_preflight_rejects_tracked_dirt_and_hidden_flags(self):
        name = "Plans/evidence.md"
        for state in ("unstaged", "staged", "skip-worktree", "assume-unchanged"):
            with self.subTest(state=state):
                if state in ("unstaged", "staged"):
                    self.put(self.shared, name, "another edition")
                    if state == "staged":
                        self.git(self.shared, "add", "--", name)
                else:
                    self.git(self.shared, "update-index", "--" + state, "--", name)
                reason = "has staged changes" if state == "staged" else "uncommitted changes or hidden index flags"
                with self.assertRaisesRegex(land.Refusal, f"{reason}.*{name}"):
                    self.verify()
                if state in ("unstaged", "staged"):
                    self.git(self.shared, "restore", "--source=HEAD", "--staged", "--worktree", "--", name)
                else:
                    self.git(self.shared, "update-index", "--no-" + state, "--", name)
                self.assertEqual(land.revision(self.shared, "HEAD"), self.base)

    def test_verify_preserves_unrelated_staged_and_working_edits_from_the_review(self):
        repo = Path(__file__).resolve().parents[1]
        readme = "README.md"
        rules = ".claude/CLAUDE.md"
        readme_base = self.git(repo, "show", f"b19f171724:{readme}").stdout
        readme_staged = self.git(repo, "show", f"83de797cb7:{readme}").stdout
        rules_base = self.git(repo, "show", f"b19f171724:{rules}").stdout
        rules_topic = self.git(repo, "show", f"22a1e3b754:{rules}").stdout
        self.assertNotEqual(readme_base, readme_staged)
        self.assertNotEqual(rules_base, rules_topic)

        previous_base, previous_tip = self.base, self.head
        target = self.put(self.shared, readme, readme_base)
        self.put(self.shared, rules, rules_base)
        self.git(self.shared, "add", "--", readme, rules)
        self.git(self.shared, "commit", "-m", "review base")
        self.base = land.revision(self.shared, "HEAD")
        self.put(self.shared, rules, rules_topic)
        self.git(self.shared, "commit", "-am", "topic changes only Claude rules")
        self.head = land.revision(self.shared, "HEAD")
        self.tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.origin, "fetch", str(self.shared), land.MAIN_REF)
        self.git(self.origin, "update-ref", land.MAIN_REF, self.base, previous_base)
        self.git(self.origin, "update-ref", self.ref, self.head, previous_tip)
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "reset", "--keep", self.base)
        self.cleanup()
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base)
        self.make_record(0)
        self.assertEqual(land.changed_paths(self.shared, self.base, self.head), {rules})
        target.write_text(readme_staged, encoding="utf-8")
        self.git(self.shared, "add", "--", readme)
        target.write_text(readme_base, encoding="utf-8")

        for shared_head in (self.base, self.head):
            with self.subTest(shared_head=shared_head):
                if shared_head == self.head:
                    self.git(self.shared, "merge", "--ff-only", "--no-overwrite-ignore", self.head)
                index = self.shared / ".git/index"
                before = (index.read_bytes(), index.stat().st_mtime_ns, target.read_bytes())
                self.assertEqual(self.git(self.shared, "status", "--porcelain").stdout, "MM README.md\n")
                with self.assertRaisesRegex(land.Refusal, "shared checkout has staged changes: README.md"):
                    self.verify()
                self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns, target.read_bytes()), before)
                self.assertEqual(self.git(self.shared, "show", ":README.md").stdout, readme_staged)
                self.assertEqual(land.revision(self.shared, "HEAD"), shared_head)

    def test_verify_names_all_staged_paths_including_intent_to_add(self):
        self.put(self.shared, "extra-a.txt", "staged")
        self.put(self.shared, "extra-b.txt", "intent to add")
        self.git(self.shared, "add", "--", "extra-a.txt")
        self.git(self.shared, "add", "-N", "--", "extra-b.txt")
        with self.assertRaisesRegex(land.Refusal, r"shared checkout has staged changes: extra-a\.txt, extra-b\.txt"):
            self.verify()

    def test_verify_refuses_deleted_claude_rules_on_the_historical_decision_log_topic(self):
        repo = Path(__file__).resolve().parents[1]
        rules = ".claude/CLAUDE.md"
        owner = "Plans/Decision_Log.md"
        self.put(self.shared, rules, self.git(repo, "show", f"516a7c96a2:{rules}").stdout)
        self.put(self.shared, owner, self.git(repo, "show", f"516a7c96a2:{owner}").stdout)
        self.git(self.shared, "add", "--", rules, owner)
        self.git(self.shared, "commit", "-m", "historical path-reference base")
        previous_base, previous_tip = self.base, self.head
        self.base = land.revision(self.shared, "HEAD")
        self.put(self.shared, owner, self.git(repo, "show", f"bf939041db:{owner}").stdout)
        self.git(self.shared, "commit", "-am", "historical decision log update")
        self.head = land.revision(self.shared, "HEAD")
        self.tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.origin, "fetch", str(self.shared), land.MAIN_REF)
        self.git(self.origin, "update-ref", land.MAIN_REF, self.base, previous_base)
        self.git(self.origin, "update-ref", self.ref, self.head, previous_tip)
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "reset", "--keep", self.base)
        self.cleanup()
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base)
        self.make_record(1)
        self.assertEqual(land.changed_paths(self.shared, self.base, self.head), {owner})
        self.assertEqual(self.verify(), 0)

        target = self.shared / rules
        saved = target.rename(self.root / "saved-claude.md")
        index = self.shared / ".git/index"
        before = (index.read_bytes(), index.stat().st_mtime_ns, saved.read_bytes())
        self.assertEqual(self.git(self.shared, "status", "--porcelain").stdout, f" D {rules}\n")
        with self.assertRaisesRegex(land.Refusal, r"\.claude/CLAUDE\.md"):
            self.verify()
        self.assertFalse(target.exists())
        self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns, saved.read_bytes()), before)
        self.assertEqual(land.revision(self.shared, "HEAD"), self.base)
        saved.rename(target)
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git(self.shared, "update-index", "--" + flag, "--", rules)
                with self.assertRaisesRegex(land.Refusal, r"hidden index flags: \.claude/CLAUDE\.md"):
                    self.verify()
                self.git(self.shared, "update-index", "--no-" + flag, "--", rules)

    def rollback_check(self, candidate, target):
        errors = io.StringIO()
        with redirect_stderr(errors):
            result = land.main(["verify", "--rollback-check", "--from", candidate, "--to", target])
        return result, errors.getvalue()

    def test_rollback_refuses_the_ignored_file_preserved_by_the_historical_fast_forward(self):
        repo = Path(__file__).resolve().parents[1]
        name = "Concepts/chat-assistant-concepts/5.6 Pro/tests/stop-chip-beat-verify.mjs"
        ignored = self.git(repo, "show", f"919945cd08:{name}").stdout
        restored = self.git(repo, "show", f"4c47382d36f9:{name}").stdout
        with (self.shared / ".gitignore").open("a", encoding="utf-8") as gitignore:
            gitignore.write(f"/{name}\n")
        self.git(self.shared, "commit", "-am", "older shared checkout ignores the local verifier")
        older = land.revision(self.shared, "HEAD")
        path = self.put(self.shared, name, restored)
        self.git(self.shared, "add", "-f", "--", name)
        self.git(self.shared, "commit", "-m", "primary tracks the verifier")
        target = land.revision(self.shared, "HEAD")
        self.assertEqual(land.revision(self.shared, f"{target}:{name}"), "9e07d1e784e6c4dc8880651692c7a24e54d1075d")
        self.git(self.shared, "rm", "--cached", "--", name)
        self.git(self.shared, "commit", "-m", "unpublished candidate drops the verifier")
        candidate = land.revision(self.shared, "HEAD")
        path.rename(self.root / "restored-verifier.mjs")
        self.git(self.shared, "reset", "--keep", older)
        self.put(self.shared, name, ignored)
        self.git(self.shared, "check-ignore", "--quiet", "--", name)
        self.git(self.shared, "merge", "--ff-only", "--no-overwrite-ignore", candidate)
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, target)
        self.assertEqual(self.git(self.shared, "status", "--porcelain").stdout, "")
        self.assertEqual(self.git(self.shared, "hash-object", "--", name).stdout.strip(),
                         "9618db6812213836b215250c17065d891cef504d")
        index = self.shared / ".git/index"
        before = (index.read_bytes(), index.stat().st_mtime_ns, path.read_bytes())

        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn(name, errors)
        self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns, path.read_bytes()), before)
        self.assertEqual(land.revision(self.shared, "HEAD"), candidate)
        path.rename(self.root / "preserved-verifier.mjs")
        self.assertEqual(self.rollback_check(candidate, target), (0, ""))

        path.mkdir()
        self.put(path, "local-notes.txt", "untracked directory contents\n")
        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn(name, errors)
        path.rename(self.root / "preserved-dir")
        path.parent.rename(self.root / "preserved-parent-dir")
        path.parent.write_text("untracked parent file\n", encoding="utf-8")
        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn(str(path.parent.relative_to(self.shared)), errors)
        self.assertEqual(path.parent.read_text(), "untracked parent file\n")
        path.parent.rename(self.root / "preserved-parent-file")

        self.put(self.shared, "tracked.txt", "staged before rollback\n")
        self.git(self.shared, "add", "--", "tracked.txt")
        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn("shared checkout has staged changes: tracked.txt", errors)
        self.assertEqual(self.git(self.shared, "show", ":tracked.txt").stdout, "staged before rollback\n")

    def test_rollback_refuses_unstaged_tracked_deletion_modification_and_hidden_flags(self):
        repo = Path(__file__).resolve().parents[1]
        name = ".github/workflows/assistant-v3-matrix-publication.yml"
        target_blob = self.git(repo, "show", f"8e27ca6832:{name}").stdout
        candidate_blob = self.git(repo, "show", f"8eacd40516:{name}").stdout
        self.assertNotEqual(target_blob, candidate_blob)

        self.put(self.shared, name, target_blob)
        self.git(self.shared, "add", "--", name)
        self.git(self.shared, "commit", "-m", "historical workflow target")
        target = land.revision(self.shared, "HEAD")
        self.put(self.shared, name, candidate_blob)
        self.git(self.shared, "commit", "-am", "historical workflow candidate")
        candidate = land.revision(self.shared, "HEAD")
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, target)
        self.assertEqual(self.rollback_check(candidate, target), (0, ""))

        workflow = self.shared / name
        saved = workflow.rename(self.root / "saved-workflow.yml")
        index = self.shared / ".git/index"
        before = (index.read_bytes(), index.stat().st_mtime_ns)
        self.assertEqual(self.git(self.shared, "status", "--porcelain").stdout, f" D {name}\n")
        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn(name, errors)
        self.assertFalse(workflow.exists())
        self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns), before)
        self.assertEqual(land.revision(self.shared, "HEAD"), candidate)

        saved.rename(workflow)
        workflow.write_text(candidate_blob + "\n# local edit\n", encoding="utf-8")
        self.assertEqual(self.git(self.shared, "status", "--porcelain").stdout, f" M {name}\n")
        result, errors = self.rollback_check(candidate, target)
        self.assertEqual(result, 3, errors)
        self.assertIn(name, errors)
        self.assertTrue(workflow.read_text(encoding="utf-8").endswith("# local edit\n"))
        self.assertEqual(land.revision(self.shared, "HEAD"), candidate)

        workflow.write_text(candidate_blob, encoding="utf-8")
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git(self.shared, "update-index", "--" + flag, "--", name)
                result, errors = self.rollback_check(candidate, target)
                self.assertEqual(result, 3, errors)
                self.assertIn(name, errors)
                self.git(self.shared, "update-index", "--no-" + flag, "--", name)
        self.assertEqual(self.rollback_check(candidate, target), (0, ""))

    def test_verify_refuses_dirty_shared_checkout_modified_deleted_staged_and_mid_scan(self):
        note = "notes.txt"
        self.put(self.shared, note, "base note\n")
        self.git(self.shared, "add", "--", note)
        self.git(self.shared, "commit", "-m", "add unrelated tracked file")
        previous_base, previous_tip = self.base, self.head
        self.base = land.revision(self.shared, "HEAD")
        self.put(self.shared, "tracked.txt", "topic edit\n")
        self.git(self.shared, "commit", "-am", "topic changes only tracked.txt")
        self.head = land.revision(self.shared, "HEAD")
        self.tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.origin, "fetch", str(self.shared), land.MAIN_REF)
        self.git(self.origin, "update-ref", land.MAIN_REF, self.base, previous_base)
        self.git(self.origin, "update-ref", self.ref, self.head, previous_tip)
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "reset", "--keep", self.base)
        self.cleanup()
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base)
        self.make_record(0)

        def run_verify():
            errors = io.StringIO()
            with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stderr(errors):
                return land.main(["verify", "--receipt", str(self.path)]), errors.getvalue()

        note_path = self.shared / note
        note_path.write_text("modified note\n", encoding="utf-8")
        code, errors = run_verify()
        self.assertEqual(code, 3, errors)
        self.assertIn(note, errors)
        self.assertEqual(note_path.read_text(encoding="utf-8"), "modified note\n")

        saved_note = note_path.rename(self.root / "saved-note.txt")
        code, errors = run_verify()
        self.assertEqual(code, 3, errors)
        self.assertIn(note, errors)
        self.assertFalse(note_path.exists())
        saved_note.rename(note_path)

        # Simultaneous staged addition, unstaged modification, and unstaged deletion: all paths named.
        self.put(self.shared, "staged-extra.txt", "staged\n")
        self.git(self.shared, "add", "--", "staged-extra.txt")
        note_path.write_text("modified while staged\n", encoding="utf-8")
        saved_tracked = (self.shared / "tracked.txt").rename(self.root / "saved-tracked.txt")
        code, errors = run_verify()
        self.assertEqual(code, 3, errors)
        for path in ("staged-extra.txt", note, "tracked.txt"):
            self.assertIn(path, errors)
        saved_tracked.rename(self.shared / "tracked.txt")
        self.git(self.shared, "rm", "-f", "--", "staged-extra.txt")
        note_path.write_text("base note\n", encoding="utf-8")
        self.assertEqual(run_verify(), (0, ""))

        # Mid-scan tracked modification and deletion during guarded_input_manifest.
        real_guarded = land.guarded_input_manifest
        for mode in ("modify", "delete"):
            with self.subTest(mid_scan=mode):
                def mutate_mid_scan(root, candidate, _mode=mode):
                    manifest = real_guarded(root, candidate)
                    if root == self.shared:
                        if _mode == "modify":
                            note_path.write_text("edited mid-scan\n", encoding="utf-8")
                        else:
                            note_path.rename(self.root / "mid-scan-deleted-note.txt")
                    return manifest

                with patch.object(land, "guarded_input_manifest", side_effect=mutate_mid_scan):
                    code, errors = run_verify()
                self.assertEqual(code, 3, errors)
                self.assertIn(note, errors)
                if mode == "delete":
                    (self.root / "mid-scan-deleted-note.txt").rename(note_path)
                else:
                    note_path.write_text("base note\n", encoding="utf-8")

    def test_pm_instructions_preserve_audited_safety_section(self):
        audit = Path(__file__).with_name("pm-audit-closure.py")
        refs = [f"{path}#section=Safety" for path in ("AGENTS.md", ".claude/CLAUDE.md", ".cursorrules")]
        result = subprocess.run([sys.executable, "-IB", str(audit), "anchor", *refs], capture_output=True, check=True)
        anchors = json.loads(result.stdout)["anchors"]
        expected = "38380b5a2834d1a384286618ea880756f4f9a37f0b8026a0b1d297aa08b54fb2"
        self.assertCountEqual([(row["ref"], row["sha256"]) for row in anchors], [(ref, expected) for ref in refs])

    def test_pm_instruction_visible_edition_and_page_seals(self):
        repo = Path(__file__).resolve().parents[1]
        edition = "2026-12-26.1"
        for path in ("AGENTS.md", ".claude/CLAUDE.md", ".cursorrules"):
            raw = (repo / path).read_text(encoding="utf-8")
            lines = raw.splitlines()
            self.assertEqual(lines[0], f"<!-- pm-instructions: {edition} start -->")
            self.assertEqual(lines[-1], f"<!-- pm-instructions: {edition} end -->")
            shown = re.sub(r"<!--.*?-->", "", raw, flags=re.S).strip().splitlines()
            self.assertEqual(shown, lines[1:-1])
            self.assertEqual(shown[0], f"PM {edition} {path} START")
            self.assertEqual(shown[-1], f"PM {edition} {path} END")
            visible = "\n".join(shown)
            self.assertIn("Check visible START and END lines", visible)
            self.assertIn("After a context summary, reread the guides needed for the current task", visible)
            self.assertEqual(shown.count("## Safety"), 1, f"{path}#section=Safety")
            self.assertIn("## Scope", visible)
            self.assertIn("## Task routes", visible)
            self.assertIn("Changes to `AGENTS.md`, `.cursorrules`, `.claude/**`, `.cursor/**` or `.gitignore` require explicit request", visible)
            for guide in ("`author`", "`browser`", "`ledger`", "scripts/pm-rules.py landing"):
                self.assertIn(guide, visible)
            if path != "AGENTS.md":
                name = "claude" if path == ".claude/CLAUDE.md" else "cursor"
                self.assertEqual(visible.count(f"python3 -B scripts/pm-rules.py starter --adapter {name}"), 1)
                self.assertIn("skip the second read", visible)
        command = [sys.executable, "-B", str(repo / "scripts/pm-rules.py")]
        for guide, source in (("starter", "AGENTS.md"), ("landing", "scripts/pm-rules/landing.md")):
            expected = (repo / source).read_bytes().replace(b"\r\n", b"\n")
            if guide == "landing":
                expected = expected[:21291]
            data = subprocess.run([*command, guide], check=True, capture_output=True).stdout
            header, _, payload = data.partition(b"\n")
            pages = re.findall(rb"^START PM ([^\n]+?) \| ([0-9]+) bytes \| SHA-256 ([0-9a-f]{64})\n"
                               rb"(.*?)\nEND PM \1\n", payload, re.M | re.S)
            self.assertEqual(header, (f"PM {edition} {guide} | All pages of {len(pages)} | {len(expected)} LF bytes | "
                                      f"SHA-256 {sha256(expected).hexdigest()}").encode())
            self.assertEqual(b"".join(part for _, _, _, part in pages), expected)
            for number, (label, size, seal, part) in enumerate(pages, 1):
                self.assertEqual(label, f"{edition} {guide} {number}/{len(pages)}".encode())
                self.assertEqual(int(size), len(part))
                self.assertLessEqual(len(part), 4096)
                self.assertEqual(seal, sha256(part).hexdigest().encode())

    def test_landing_rules_describe_the_remote_route_and_the_batch(self):
        repo = Path(__file__).resolve().parents[1]
        starters = []
        for path in ("AGENTS.md", ".claude/CLAUDE.md", ".cursorrules"):
            raw = (repo / path).read_text(encoding="utf-8")
            section = raw.split("### How to land on main\n", 1)[1].split("<!-- pm-instructions: ", 1)[0]
            body, ending = section.rsplit("PM ", 1)
            self.assertTrue(body.endswith("\n\n"))
            self.assertEqual(ending, f"2026-12-26.1 {path} END\n")
            self.assertIn("“as the next bullet says” points to “On the shared-checkout route” on page 5", body)
            starters.append(body)
        self.assertEqual(starters[0], starters[1])
        self.assertEqual(starters[0].split("\n\n")[0], starters[2].split("\n\n")[0])
        document = (repo / "scripts/pm-rules/landing.md").read_bytes().replace(b"\r\n", b"\n")
        landing, marker = document[:21291], document[21291:]
        self.assertEqual(marker, b"<!-- pm-landing: end -->\n")
        self.assertEqual(len(landing), 21291)
        digest = "14f49e8f4c71efd905324cf18245fbddb746b354c9f20414be3167694b553867"
        self.assertEqual(sha256(landing).hexdigest(), digest)
        for starter in starters:
            self.assertIn("python3 -B scripts/pm-rules.py landing", starter)
            self.assertIn("scripts/pm-rules/landing.md", starter)
            self.assertIn(digest, starter)
        command = [sys.executable, "-B", str(repo / "scripts/pm-rules.py")]
        subprocess.run([*command, "--check"], check=True, capture_output=True)
        delivery = subprocess.run([*command, "landing"], check=True, capture_output=True).stdout
        pages = re.findall(rb"^START PM [^\n]+\n(.*?)\nEND PM [^\n]+\n", delivery, re.M | re.S)
        self.assertGreater(len(pages), 1)
        sections = [landing.decode(), b"".join(pages).decode()]
        self.assertEqual(sections[0], sections[1])
        for phrase in ("check <branch> --on <host>", "PM_LAND_SCRIPT", "verify --receipt", "--no-overwrite-ignore",
                       "default `nas1`", "verify` exiting 0 confirms that", "A ruling on a blocked check", "every 25 minutes", "import os; os.mkdir(",
                       "commit", "tree", "base", "ignored-input inventory", "report SHA-256", "exit",
                       "Land in batches", "check <branch> --on nas1 --base <batch-start>",
                       "verify --receipt <path> --commit <full SHA> --batch-start <batch-start>",
                       "batch-start: <full SHA of origin/main before the batch's first landing>",
                       "batch-landing: <branch> <main SHA it pushed> <the record.json its check printed>",
                       "batch-check", "batch-status", "PUBLISH_LEASE",
                       "four landings and two hours", "never refresh the snapshot or baseline in the middle of a batch",
                       # Round 7: a renewal is atomic, and a holder caught mid-write refuses.
                       "renaming it over `holder.txt`", "`os.replace`", "refuse a holder they cannot read",
                       # Round 6: the single-landing route refuses inside an open batch, and the close has its own
                       # bound route; a handoff keeps the rows and the first push.
                       "A plain `verify --base <the current main>` is refused",
                       "verify --receipt <path> --commit <full SHA> --batch-close",
                       "`origin/main` must be its last `batch-landing` row",
                       "every `batch-landing` row and `batch-first-push` line, and the current UTC time",
                       # Round 5's strict rule, in both files' one section: identical, but for this landing's own
                       # fully printed staleness; an earlier batch-check is never enough.
                       "The strict rule, for the second and later landing",
                       "identical in every subcheck total, every bucket count, every row key",
                       "governance staleness in buckets that name a file this member's own branch touched",
                       "permanent sample", "judged alone",
                       "runs that same judgment itself under the lock", "an earlier `batch-check` result is never enough"):
            self.assertIn(phrase, sections[0])
        # The local-copy route and the scripted Plans follow-up move to the batching task (pm7-build, option B).
        self.assertNotIn("Checks on a local copy", sections[0])
        # The trigger list the strict rule replaces is gone from the rule text.
        for gone in ("(the previous rule)", "No trigger applies", "batch trigger"):
            self.assertNotIn(gone, sections[0])

    def test_ignored_input_membership_and_bytes_must_match_on_either_side(self):
        path = "Plans/.audits/usage-successor/governance/auto-decision-receipt.json"
        for root in (self.shared, self.remote):
            with self.subTest(root=root):
                added = self.put(root, path, '{"ref":"ContractName:Plans/Fixture.md"}')
                with self.assertRaisesRegex(land.Refusal, "ignored input mismatch:.*auto-decision-receipt"):
                    self.verify()
                added.unlink()
                edited = self.put(root, self.ignore_file, "new edition")
                with self.assertRaisesRegex(land.Refusal, "ignored input mismatch:.*ignored.txt"):
                    self.verify()
                edited.write_text("audit notes\n")
                edited.unlink()
                with self.assertRaisesRegex(land.Refusal, "ignored input mismatch:.*ignored.txt"):
                    self.verify()
                edited.write_text("audit notes\n")

    def test_changed_raw_capture_rehashed_even_though_both_links_share_the_target(self):
        self.put(self.evidence / "raw", "capture.jsonl", '{"new": true}\n')
        with self.assertRaisesRegex(land.Refusal, "ignored input mismatch:.*capture.jsonl"):
            self.verify()

    def test_guarded_verify_rescans_a_receipt_replaced_after_its_hash(self):
        name = f"{land.READINESS}/VALIDATOR_RECEIPT.json"
        later_name = f"{land.READINESS}/ZZ_LAST.json"
        archive = Path("/mnt/Cursor/PuppetMaster-Evidence/governance-reseal-20261114/currentness-final")
        approved = archive / "VALIDATOR_RECEIPT.json"
        original = approved.read_text() if approved.is_file() else '{"generated_at_utc":"previous"}\n'
        replacement = json.loads(original)
        replacement["generated_at_utc"] = "2026-11-21T20:49:00+00:00"
        for root in (self.shared, self.remote):
            self.put(root, name, original)
            self.put(root, later_name, "{}\n")
        self.manifest = land.guarded_input_manifest(self.remote, self.head)
        self.make_record(0)
        edited = self.put(self.root, "reissued.json", json.dumps(replacement))
        real_hash = land.regular_hash
        hashes = []

        def change_during_scan(root, current, **kwargs):
            digest = real_hash(root, current, **kwargs)
            if root == self.shared:
                if current == name:
                    hashes.append(digest)
                elif current == later_name and edited.exists():
                    self.assertEqual(hashes, [self.manifest[name]])
                    edited.replace(root / name)
            return digest

        with (patch.object(land, "regular_hash", side_effect=change_during_scan),
              self.assertRaisesRegex(land.Refusal, f"shared publication ignored input mismatch: {name}")):
            self.verify()
        self.assertEqual(hashes, [self.manifest[name], land.file_hash(self.shared / name)])

    def test_preflight_refuses_historical_ignored_schema_promotion(self):
        repo = Path(__file__).resolve().parents[1]
        path = "tests/fixtures/governance/raw_evidence_capture_modes.schema.json"
        commit = "289983decc7bbecb595d5de767647eb8c8bc4c8c"
        schema = self.git(repo, "show", f"{commit}:{path}", check=False)
        if schema.returncode:
            self.skipTest("fixture promotion history is unavailable")
        self.put(self.shared, ".gitignore", self.git(repo, "show", f"{commit}^:.gitignore").stdout)
        self.git(self.shared, "add", "--", ".gitignore")
        self.git(self.shared, "commit", "-m", "prior ignore policy")
        base = land.revision(self.shared, "HEAD")
        self.put(self.shared, ".gitignore", self.git(repo, "show", f"{commit}:.gitignore").stdout)
        self.put(self.shared, path, schema.stdout)
        self.git(self.shared, "add", "--", ".gitignore", path)
        self.git(self.shared, "commit", "-m", "promote schema")
        candidate = land.revision(self.shared, "HEAD")
        self.git(self.shared, "reset", "--keep", base)
        local = self.put(self.shared, path, "ignored local schema bytes\n")
        self.assertEqual(self.git(self.shared, "check-ignore", path).stdout.strip(), path)
        with self.assertRaisesRegex(land.Refusal, "candidate would overwrite ignored files:.*raw_evidence_capture"):
            land.publication_preflight(self.shared, base, candidate, {})
        self.assertEqual(local.read_text(), "ignored local schema bytes\n")

    def test_copy_discovers_nested_ignored_contract_inputs(self):
        self.put(self.shared, "Plans/.audits/later/new-notes.MD", "ContractName:Plans/Fixture.md")
        self.put(self.shared, "Plans/.audits/later/unused.mp4", "unread artifact")
        fresh = self.root / "fresh"
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), self.head)
        manifest = land.copy_inputs(self.shared, fresh)
        self.assertIn("Plans/.audits/later/new-notes.MD", manifest)
        self.assertEqual((fresh / "Plans/.audits/later/new-notes.MD").read_text(),
                         "ContractName:Plans/Fixture.md")
        self.assertNotIn("Plans/.audits/later/unused.mp4", manifest)

    def test_inventory_uses_gui_validator_selection_outside_test_fixtures(self):
        repo = Path(__file__).resolve().parents[1]
        name = "tests/test_v3_residuals.js"
        historical = self.git(repo, "show", f"956ce278dc:{name}", check=False)
        if historical.returncode:
            self.skipTest("historical GUI source is unavailable")
        self.put(self.shared, land.GUI_POLICY, (repo / land.GUI_POLICY).read_text())
        ignore = self.shared / ".gitignore"
        ignore.write_text(ignore.read_text() + f"/{name}\n/tests/node_modules/\n/tests/unchecked.txt\n")
        self.git(self.shared, "add", "--", land.GUI_POLICY, ".gitignore")
        self.git(self.shared, "commit", "-m", "GUI validator and ignore rules")
        self.put(self.shared, name, historical.stdout)
        self.put(self.shared, "tests/node_modules/generated.js", "excluded source")
        self.put(self.shared, "tests/unchecked.txt", "unselected file type")
        candidate = land.revision(self.shared, "HEAD")
        fresh = self.root / "gui-copy"
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), candidate)
        manifest = land.copy_inputs(self.shared, fresh)
        self.assertEqual((fresh / name).read_text(), historical.stdout)
        self.assertIn(name, manifest)
        self.assertNotIn("tests/node_modules/generated.js", manifest)
        self.assertNotIn("tests/unchecked.txt", manifest)
        self.assertEqual(land.input_manifest(self.shared, self.shared, land.tracklist(self.shared, candidate),
                                            candidate), manifest)

    def test_gui_sources_outside_tests_are_bound_when_ignored_and_refused_when_visible(self):
        repo = Path(__file__).resolve().parents[1]
        name = "src/gui/public/favicon.svg"
        historical = self.git(repo, "show", f"75362beb00:{name}", check=False)
        svg = historical.stdout if not historical.returncode else '<svg xmlns="http://www.w3.org/2000/svg"></svg>\n'
        self.put(self.shared, land.GUI_POLICY, (repo / land.GUI_POLICY).read_text())
        self.git(self.shared, "add", "--", land.GUI_POLICY)
        self.git(self.shared, "commit", "-m", "track the GUI validator")
        candidate = land.revision(self.shared, "HEAD")
        tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.origin, "fetch", str(self.shared), land.MAIN_REF)
        self.git(self.origin, "update-ref", land.MAIN_REF, candidate, self.base)
        self.git(self.origin, "update-ref", self.ref, candidate, self.head)
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "reset", "--keep", candidate)
        self.cleanup()
        self.base, self.head, self.tree = candidate, candidate, tree
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, candidate, tree, candidate)
        self.make_record(0)

        # Visible untracked GUI source outside tests/: verify must refuse it by path.
        self.put(self.shared, name, svg)
        with self.assertRaisesRegex(land.Refusal, r"uncommitted changes or hidden index flags:.*favicon\.svg"):
            self.verify()
        (self.shared / name).unlink()

        # Ignored through .git/info/exclude on both clones: the inventory must carry it, and a
        # receipt whose inventory predates it must be refused.
        rules = f"/{name}\n/src/node_modules/\n/src/gui/public/photo.png\n"
        for clone in (self.shared, self.clone):
            exclude = clone / ".git/info/exclude"
            exclude.write_text(exclude.read_text() + rules)
        self.put(self.shared, name, svg)
        self.put(self.shared, "src/node_modules/generated.js", "excluded source")
        self.put(self.shared, "src/gui/public/photo.png", "not a source extension")
        with self.assertRaisesRegex(land.Refusal, r"ignored input mismatch:.*favicon\.svg"):
            self.verify()
        self.manifest = land.guarded_input_manifest(self.shared, candidate)
        self.assertIn(name, self.manifest)
        self.assertNotIn("src/node_modules/generated.js", self.manifest)
        self.assertNotIn("src/gui/public/photo.png", self.manifest)
        self.cleanup()
        self.remote, self.manifest = land.prepare_remote(self.folder, self.ref, candidate, tree, candidate)
        self.make_record(0)
        self.assertEqual((self.remote / name).read_text(), svg)
        self.assertIn(name, self.manifest)
        self.assertNotIn("src/node_modules/generated.js", self.manifest)
        self.assertNotIn("src/gui/public/photo.png", self.manifest)
        self.assertEqual(self.verify(), 0)

    def test_inventory_includes_exact_artifacts_declared_by_validators(self):
        custody = "Plans/.audits/older/frozen.bin"
        lock_input = "Plans/.audits/lock-files/generated.bin"
        closure_input = "Plans/.audits/closure/generated.bin"
        evidence_input = "Plans/.audits/evidence/generated.bin"
        paths = (custody, lock_input, closure_input, evidence_input)
        for name in paths:
            self.put(self.shared, name, "ignored artifact with a non-text extension")
        declarations = {
            "Plans/.audits/_legacy_format_inventory.json": {"directories": {
                "older": {"files": {"frozen.bin": {"sha256": "x"}}}}},
            "Plans/.audits/_semantic_closure_registry.jsonl": {"hashes": {
                "owner_evidence_hashes": {closure_input + ":12": "x"}}},
            "Plans/Spec_Lock.json": {"canonical_ssot_hashes": {"files": [{"path": lock_input}]}},
            "Plans/.evidence/topic/evidence.json": {"artifacts": [{"path": evidence_input, "sha256": "x"}]},
        }
        for name, document in declarations.items():
            self.put(self.shared, name, land.json.dumps(document) + "\n")
        self.git(self.shared, "add", "--", "Plans/Spec_Lock.json", "Plans/.evidence/topic/evidence.json")
        self.git(self.shared, "commit", "-m", "declare exact artifacts")
        fresh = self.root / "fresh"
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), "HEAD")
        manifest = land.copy_inputs(self.shared, fresh)
        for name in paths:
            self.assertEqual(manifest[name], land.file_hash(fresh / name))

    def test_closure_inputs_split_the_registry_on_line_feeds_only(self):
        separated = {"closure_evidence": ["Plans/.audits/a\u2028b.bin#row"],
                     "hashes": {"owner_evidence_hashes": {"Plans/.audits/owner.bin:3": "x"}},
                     "note": "one\u2028two\x85three"}
        text = (land.json.dumps(separated, ensure_ascii=False) + "\r\n"
                + land.json.dumps({"closure_evidence": ["Plans/.audits/next.bin"]}) + "\n")
        self.assertEqual(land.closure_inputs(text),
                         {"Plans/.audits/a\u2028b.bin", "Plans/.audits/owner.bin", "Plans/.audits/next.bin"})

    def test_an_input_first_bound_by_lf_only_rows_names_the_receipt_compatibility_boundary(self):
        text = json.dumps({"closure_evidence": ["Plans/.audits/a\u2028b.bin"]}, ensure_ascii=False) + "\n"
        self.assertEqual(land.closure_inputs_legacy(text), set())
        self.assertEqual(land.closure_inputs(text), {"Plans/.audits/a\u2028b.bin"})
        with self.assertRaisesRegex(land.Refusal, "predates the LF-only closure-registry input binding.*needs a new check"):
            land.require_same_inputs({}, {"Plans/.audits/a\u2028b.bin": "0" * 64}, "fixture",
                                     lf_only_inputs={"Plans/.audits/a\u2028b.bin"})

    def test_counted_gui_fixture_membership_covers_other_extensions(self):
        self.put(self.shared, ".git/info/exclude", "/tests/fixtures/usage_gui/\n/tests/fixtures/pm7_shared/\n")
        names = ("tests/fixtures/usage_gui/cases/extra.bin", "tests/fixtures/pm7_shared/extra.bin")
        for name in names:
            self.put(self.shared, name, "fixture membership counts this file")
        fresh = self.root / "fresh"
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), self.head)
        manifest = land.copy_inputs(self.shared, fresh)
        for name in names:
            self.assertEqual(manifest[name], land.file_hash(fresh / name))

    # The guard pm-plan-index.py generate and pm-landing-check.py --record-baseline run, and the
    # copy-inputs command that answers it, read the one selection copy_inputs copies.
    def fresh_worktree(self, name="fresh"):
        fresh = self.root / name
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), self.head)
        return fresh

    def guard(self, worktree, **kwargs):
        stream = io.StringIO()
        code = land.ignored_input_guard("tool", "build", worktree, stream=stream, **kwargs)
        return code, stream.getvalue()

    def test_guard_refuses_missing_ignored_inputs_and_names_each(self):
        fresh = self.fresh_worktree()
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertIn("tool: refusing to build: 4 gitignored input(s)", text)
        lines = [line.strip() for line in text.splitlines() if line.startswith("  ")]
        self.assertEqual(lines, [f"{land.RAW_LINK} (missing, or a link that does not resolve from this tree to "
                                 "the evidence share; all 1 captures behind it)",
                                 "Plans/.audits/ignored.txt", "Plans/.audits/whole/ (all 1 inputs in it)"])
        self.assertIn(land.COPY_INPUTS_COMMAND, text)
        self.assertIn("--allow-missing-inputs", text)

    def test_guard_names_only_the_missing_file_of_a_partly_present_directory(self):
        self.put(self.shared, "Plans/.audits/whole/second.json", "{}\n")
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        (fresh / "Plans/.audits/whole/second.json").unlink()
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertEqual([line.strip() for line in text.splitlines() if line.startswith("  ")],
                         ["Plans/.audits/whole/second.json"])

    def test_guard_passes_silently_when_every_input_is_present(self):
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        self.assertEqual(self.guard(fresh, allow_missing=False), (None, ""))
        # The shared checkout holds its own inputs by definition.
        self.assertEqual(self.guard(self.shared, allow_missing=False), (None, ""))

    def test_guard_override_goes_on_with_a_loud_warning(self):
        fresh = self.fresh_worktree()
        code, text = self.guard(fresh, allow_missing=True)
        self.assertIsNone(code)
        self.assertIn("WARNING: --allow-missing-inputs", text)
        self.assertIn("NOT what the shared checkout produces", text)
        self.assertIn("Plans/.audits/ignored.txt", text)
        self.assertIn(land.COPY_INPUTS_COMMAND, text)

    def test_guard_prefixes_and_exclusions_narrow_the_same_list(self):
        fresh = self.fresh_worktree()
        selected, missing = land.missing_ignored_inputs(fresh, prefixes=("Plans",),
                                                        exclude=("Plans/.audits/whole",))
        self.assertEqual(selected, ["Plans/.audits/ignored.txt"])
        self.assertEqual(missing, selected)
        manifest = land.input_manifest(self.shared, fresh, land.tracklist(fresh))
        everything, _ = land.missing_ignored_inputs(fresh)
        # The guard's list is the copy manifest's, raw captures behind the link included.
        self.assertEqual(set(everything), set(manifest))

    def test_guard_refuses_when_the_shared_checkout_is_unreadable(self):
        fresh = self.fresh_worktree()
        code, text = self.guard(fresh, allow_missing=False, shared=self.root / "absent")
        self.assertEqual(code, 2)
        self.assertIn("cannot read the shared checkout", text)
        code, text = self.guard(fresh, allow_missing=True, shared=self.root / "absent")
        self.assertIsNone(code)
        self.assertIn("WARNING: --allow-missing-inputs", text)

    def test_copy_inputs_command_keeps_identical_inputs_and_refuses_different_ones(self):
        fresh = self.fresh_worktree()
        self.put(fresh, self.ignore_file, "audit notes\n")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
        self.assertEqual((fresh / "Plans/.audits/whole/included.json").read_text(), "{}\n")
        self.assertEqual((fresh / land.RAW_LINK).resolve(), (self.evidence / "raw").resolve())
        # Running it again changes nothing and still passes.
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
        other = self.fresh_worktree("other")
        self.put(other, self.ignore_file, "local edits\n")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(other)]), 3)
        self.assertIn("differ from the shared checkout's", stderr.getvalue())
        self.assertIn(self.ignore_file, stderr.getvalue())
        self.assertFalse((other / "Plans/.audits/whole/included.json").exists())
        self.assertEqual((other / self.ignore_file).read_text(), "local edits\n")

    def relative_raw_link(self, root):
        """Give root/tests the shared checkout's link as relative text, as in the Astra deep review."""
        link = root / land.RAW_LINK
        if link.is_symlink():
            link.unlink()
        link.symlink_to(os.path.relpath(self.evidence / "raw", self.shared / "tests"), target_is_directory=True)
        return link

    def test_the_copied_capture_link_is_the_one_the_verifier_reads(self):
        self.assertEqual(land.RAW_LINK, land.raw_capture_verifier().RAW_CAPTURE_LINK)

    def test_guard_refuses_a_verbatim_relative_raw_link_that_dangles_here(self):
        # The reviewer's case: the shared checkout's relative link copied into a tree at another depth.
        self.relative_raw_link(self.shared)
        fresh = self.fresh_worktree("deeper/fresh")
        land.copy_inputs(self.shared, fresh, keep_present=True)
        link = self.relative_raw_link(fresh)
        self.assertTrue(link.is_symlink())
        self.assertFalse(link.exists())
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertIn(f"{land.RAW_LINK} (missing, or a link that does not resolve", text)
        self.assertIn("all 1 captures behind it", text)
        # copy-inputs recreates it so it resolves from this tree, and the guard then passes.
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
        self.assertEqual(link.resolve(strict=True), (self.evidence / "raw").resolve())
        self.assertTrue(Path(os.readlink(link)).is_absolute())
        self.assertEqual(self.guard(fresh, allow_missing=False), (None, ""))

    def test_guard_passes_a_relative_raw_link_that_resolves_here(self):
        self.relative_raw_link(self.shared)
        fresh = self.fresh_worktree()  # same depth as the shared checkout, so the same text resolves
        land.copy_inputs(self.shared, fresh, keep_present=True)
        self.relative_raw_link(fresh)
        self.assertEqual((fresh / land.RAW_LINK).resolve(strict=True), (self.evidence / "raw").resolve())
        self.assertEqual(self.guard(fresh, allow_missing=False), (None, ""))
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
        self.assertFalse(Path(os.readlink(fresh / land.RAW_LINK)).is_absolute())  # kept as it was

    def test_guard_names_a_capture_missing_behind_a_resolving_link(self):
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        (self.evidence / "empty").mkdir()
        (fresh / land.RAW_LINK).unlink()
        (fresh / land.RAW_LINK).symlink_to(self.evidence / "empty", target_is_directory=True)
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertEqual([line.strip() for line in text.splitlines() if line.startswith("  ")],
                         [f"{self.raw_capture} (json_syntax cannot read it: absent, or behind a nested link)"])

    def nested_link_layout(self):
        """The Astra r1 deep review's layout: an in-share capture directory whose historical capture
        is a regular copy and whose live captures sit behind a nested directory link. Every byte
        matches the manifest; json_syntax still cannot read the two live ones."""
        live = ("live/a.json", "live/b.json")
        for name in live:
            self.put(self.evidence / "raw", name, "{}\n")
        entries = [{"path": self.raw_capture}, *({"path": f"{land.RAW_LINK}/{name}"} for name in live)]
        self.put(self.shared, land.RAW_MANIFEST, json.dumps({"entries": entries}))
        self.git(self.shared, "commit", "-qam", "three captures")
        fresh = self.root / "nested"
        self.git(self.shared, "worktree", "add", "--detach", str(fresh), "HEAD")
        land.copy_inputs(self.shared, fresh, keep_present=True)
        self.assertEqual(self.guard(fresh, allow_missing=False), (None, ""))  # control: the plain link passes
        alternate = self.evidence / "alternate"
        self.put(alternate, "capture.jsonl", (self.evidence / "raw/capture.jsonl").read_text())
        (alternate / "live").symlink_to(self.evidence / "raw/live", target_is_directory=True)
        (fresh / land.RAW_LINK).unlink()
        (fresh / land.RAW_LINK).symlink_to(alternate, target_is_directory=True)
        for name in live:
            self.assertTrue((fresh / land.RAW_LINK / name).is_file())  # is_file() alone would pass them
        return fresh, [f"{land.RAW_LINK}/{name}" for name in live]

    def test_guard_refuses_captures_behind_a_nested_link_and_names_them(self):
        fresh, unreadable = self.nested_link_layout()
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertIn("refusing to build: 2 gitignored input(s)", text)
        self.assertEqual([line.strip() for line in text.splitlines() if line.startswith("  ")],
                         [f"{name} (json_syntax cannot read it: absent, or behind a nested link)"
                          for name in unreadable])
        # The guard's verdict is the verifier's: it admits exactly the historical capture here.
        verifier = land.raw_capture_verifier()
        admitted = verifier.admitted_raw_captures(fresh, [self.raw_capture, *unreadable], self.evidence)
        self.assertEqual([path.relative_to(fresh).as_posix() for path in admitted], [self.raw_capture])

    def test_record_baseline_refuses_captures_behind_a_nested_link(self):
        fresh, unreadable = self.nested_link_layout()
        code, stderr, baseline = self.record_baseline(fresh)
        self.assertEqual(code, 2)
        for name in unreadable:
            self.assertIn(name, stderr)
        self.assertNotIn(f"  {self.raw_capture} ", stderr)
        self.assertFalse(baseline.exists())

    def record_baseline(self, fresh):
        spec = importlib.util.spec_from_file_location("pm_landing_check_guard",
                                                      Path(__file__).with_name("pm-landing-check.py"))
        check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(check)
        baseline = fresh / "baseline.json"
        stderr = io.StringIO()
        with patch.object(check, "SHARED_CHECKOUT", self.shared), patch.object(check, "_load_pm_land", return_value=land), \
             patch.object(sys, "argv", ["pm-landing-check.py", "--root", str(fresh), "--record-baseline",
                                        "--baseline", str(baseline)]), \
             patch.object(check, "readiness_source_identity", side_effect=AssertionError("ran past the guard")), \
             redirect_stderr(stderr), redirect_stdout(io.StringIO()):
            code = check.main()
        return code, stderr.getvalue(), baseline

    def linked_widget_report(self, target_text=None):
        """The Astra r2 deep review's case: an audit report that is a link to its archived copy.
        The bytes behind the link equal the shared checkout's; a validator that resolves the
        link lands outside the tree and crashes."""
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        name = "Plans/.audits/whole/included.json"
        archive = self.put(self.root / "archive", name, target_text or (self.shared / name).read_text())
        (fresh / name).unlink()
        (fresh / name).symlink_to(archive)
        self.assertTrue((fresh / name).is_file())  # is_file() alone would pass it
        return fresh, name, archive

    def test_guard_refuses_a_linked_input_and_names_it(self):
        fresh, name, _ = self.linked_widget_report()
        for kwargs in ({}, {"prefixes": ("Plans",)}):  # --record-baseline's list and generate's
            with self.subTest(**kwargs):
                code, text = self.guard(fresh, allow_missing=False, **kwargs)
                self.assertEqual(code, 2)
                self.assertIn("refusing to build: 1 gitignored input(s)", text)
                self.assertEqual([line.strip() for line in text.splitlines() if line.startswith("  ")],
                                 [f"{name} is a link; run {land.COPY_INPUTS_COMMAND} to replace links with "
                                  "real files"])

    def test_record_baseline_refuses_a_linked_input_and_writes_no_baseline(self):
        fresh, name, _ = self.linked_widget_report()
        code, stderr, baseline = self.record_baseline(fresh)
        self.assertEqual(code, 2)
        self.assertIn(f"{name} is a link", stderr)
        self.assertFalse(baseline.exists())

    def test_generate_refuses_a_linked_input(self):
        spec = importlib.util.spec_from_file_location("pm_plan_index_guard", Path(__file__).with_name("pm-plan-index.py"))
        index = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = index  # its dataclasses look their module up by name
        self.addCleanup(sys.modules.pop, spec.name, None)
        try:
            spec.loader.exec_module(index)
        except ModuleNotFoundError as exc:
            if exc.name != "yaml":
                raise
            self.skipTest("PyYAML is unavailable to this Python interpreter")
        fresh, name, _ = self.linked_widget_report()
        stderr = io.StringIO()
        with patch.object(index, "ROOT", fresh), patch.object(index, "_load_pm_land", return_value=land), \
             patch.object(index, "generate", side_effect=AssertionError("generated past the guard")), \
             patch.object(sys, "argv", ["pm-plan-index.py", "generate"]), redirect_stderr(stderr):
            self.assertEqual(index.main(), 2)
        self.assertIn("refusing to generate the plan index", stderr.getvalue())
        self.assertIn(f"{name} is a link", stderr.getvalue())

    def test_copy_inputs_replaces_a_linked_input_without_writing_its_target(self):
        for target_text in (None, "older archived bytes\n"):
            with self.subTest(target_text=target_text):
                fresh, name, archive = self.linked_widget_report(target_text)
                before = archive.read_bytes()
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
                self.assertFalse((fresh / name).is_symlink())
                self.assertEqual(land.file_hash(fresh / name), land.file_hash(self.shared / name))
                self.assertEqual(archive.read_bytes(), before)  # the link's target is never written
                self.assertEqual(self.guard(fresh, allow_missing=False), (None, ""))
                self.git(self.shared, "worktree", "remove", "--force", str(fresh))
                shutil.rmtree(self.root / "archive")

    def test_copy_inputs_replaces_a_dangling_input_link(self):
        fresh = self.fresh_worktree()
        (fresh / "Plans/.audits").mkdir(parents=True)
        (fresh / self.ignore_file).symlink_to(self.root / "nowhere.txt")
        code, text = self.guard(fresh, allow_missing=False)
        self.assertIn(f"{self.ignore_file} is a link", text)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 0)
        self.assertFalse((fresh / self.ignore_file).is_symlink())
        self.assertFalse((self.root / "nowhere.txt").exists())
        self.assertEqual((fresh / self.ignore_file).read_text(), "audit notes\n")

    def test_guard_names_a_linked_folder_once_and_says_to_move_it_aside(self):
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        archive = self.root / "archive-whole"
        shutil.copytree(fresh / "Plans/.audits/whole", archive)
        shutil.rmtree(fresh / "Plans/.audits/whole")
        (fresh / "Plans/.audits/whole").symlink_to(archive, target_is_directory=True)
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertEqual([line.strip() for line in text.splitlines() if line.startswith("  ")],
                         ["Plans/.audits/whole/ is a linked folder (or a file where a folder belongs); move it "
                          f"aside, then run {land.COPY_INPUTS_COMMAND}"])

    def test_guard_refuses_a_raw_link_outside_the_evidence_share(self):
        fresh = self.fresh_worktree()
        land.copy_inputs(self.shared, fresh, keep_present=True)
        outside = self.root / "elsewhere"
        self.put(outside, "capture.jsonl", "{}\n")
        (fresh / land.RAW_LINK).unlink()
        (fresh / land.RAW_LINK).symlink_to(outside, target_is_directory=True)
        code, text = self.guard(fresh, allow_missing=False)
        self.assertEqual(code, 2)
        self.assertIn(f"{land.RAW_LINK} (missing, or a link that does not resolve", text)

    def test_record_baseline_refuses_the_reviewers_case_and_writes_no_baseline(self):
        self.relative_raw_link(self.shared)
        fresh = self.fresh_worktree("deeper/fresh")
        land.copy_inputs(self.shared, fresh, keep_present=True)
        self.relative_raw_link(fresh)
        code, stderr, baseline = self.record_baseline(fresh)
        self.assertEqual(code, 2)
        self.assertIn("refusing to record a baseline", stderr)
        self.assertIn(land.RAW_LINK, stderr)
        self.assertFalse(baseline.exists())

    def test_copy_inputs_refuses_a_symlinked_folder_before_any_write(self):
        fresh = self.fresh_worktree()
        outside = self.root / "outside"
        outside.mkdir()
        (fresh / "Plans/.audits").mkdir(parents=True)
        (fresh / "Plans/.audits/whole").symlink_to(outside, target_is_directory=True)
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh)]), 3)
        self.assertIn("Plans/.audits/whole is a symlink or a file", stderr.getvalue())
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((fresh / self.ignore_file).exists())
        self.assertFalse((fresh / land.RAW_LINK).is_symlink())

    def test_copy_inputs_command_refuses_a_subdirectory_and_names_the_root(self):
        fresh = self.fresh_worktree()
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(fresh / "Plans")]), 3)
        self.assertIn("must name a worktree's root", stderr.getvalue())
        self.assertIn(f"its worktree root is {fresh.resolve()}", stderr.getvalue())
        self.assertFalse((fresh / self.ignore_file).exists())

    def test_exclusive_copy_never_replaces_a_file(self):
        source = self.put(self.root, "source.txt", "new\n")
        target = self.put(self.root, "target.txt", "kept\n")
        with self.assertRaises(FileExistsError):
            land.exclusive_copy(source, target)
        self.assertEqual(target.read_text(), "kept\n")

    def test_copy_inputs_command_refuses_the_shared_checkout(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(land.main(["copy-inputs", "--worktree", str(self.shared)]), 3)
        self.assertIn("this is the shared checkout", stderr.getvalue())


READINESS = "run-gates/validate_implementation_readiness"


def pre_row(bucket: str, baseline: int, count: int, fields: str = '{"n":1}', where: str = "(names src/x.txt)",
            tag: str = "pre-existing") -> str:
    return f"  [{tag:<12}] {bucket}  {baseline} -> {count}  {fields}  {where}"


def landing_report(pre=(), more: int = 0, counter=(), compare: int = 0, timeouts: int = 0, tail: str = "", gone: int = 0,
                   gone_ids=None, totals=None, counts=None, older: bool = False) -> str:
    """A landing check's text report, line for line as main() in scripts/pm-landing-check.py prints it. `older`: from
    before the lines for comparing one run with the next."""
    lines = ["pm-landing-check: baseline reports/landing-checks/baseline.json recorded at aaaaaaaaaaaa; this checkout is at bbbbbbbbbbbb",
             "  the baseline is current, so rule 2 applies: its commit aaaaaaaaaaaa is an ancestor of the base", "",
             "New since the baseline: 0",
             f"Pre-existing, in a baseline bucket whose count has not risen (never blocks): {len(pre) + more}"]
    if pre:
        lines.append("  counted against the baseline recorded at aaaaaaaaaaaa, not against main: a failure main fixed "
                     "after that commit and this branch brings back reads as pre-existing")
    lines += list(pre)
    if more:
        lines.append(f"  ... {more} more")
    lines += ["Checks whose failure count rose: 0", f"Subchecks reporting more failures than the baseline: {len(counter)}"]
    for name, was, now in counter:
        lines.append(f"  [staleness] {name}  {was} -> {now} (the readiness growth counter: its printed rows show stale "
                     "readiness rows growing on this branch's files and nothing else new)")
    lines += ["Naming a path this branch touches: 0",
              f"Infrastructure results, not failures of this tree (never new, growth or blocking): {timeouts}"]
    lines += [f"  [infrastructure] run-gates/x{index}  subprocess_timeout (lint-x)  killed after 600 s" for index in range(timeouts)]
    lines += [f"Gone since the baseline (nothing to do): {gone}"]
    lines += [f"  [gone] {name}" for name in gone_ids or []]
    if not older:
        lines.append(f"Subcheck totals this run: {len(totals or {})}")
        lines += [f"  [total] {name}  {'timed out' if total is None else total}" for name, total in (totals or {}).items()]
        lines.append(f"Bucket counts this run: {len(counts or {})}")
        lines += [f"  [count] {name}  {count}" for name, count in (counts or {}).items()]
    lines.append("")
    advice = []
    if pre and compare:
        advice.append(f"pre-existing failures whose count has not risen, {compare} of them with changed content on files this "
                      "branch touched, so compare those with the baseline's rows: the same count can hide one failure fixed "
                      "and another added")
    elif pre:
        advice.append("pre-existing failures whose count has not risen, so nothing for this branch to fix")
    if counter:
        advice.append("the readiness growth counter of stale readiness rows, so include it in the reseal request to Jared")
    if advice:
        lines.append("Nothing reported stops the landing: it is " + "; and ".join(advice) + ".")
    if tail:
        lines.append(tail)
    return "\n".join(lines)


def lock_holder(**fields):
    """The display record another check's worker would have written."""
    return {"schema": land.HOST_LOCK_SCHEMA, "host": "nas1", "machine": "ubuntu-agent-nas1",
            "topic": "refs/heads/fix/other", "commit": "a" * 40, "job": None, "run_folder": "/runs/other",
            "started_utc": land.iso(), "worker_pid": 1, "lander": "other-lander", "lander_machine": "vm", **fields}


class working_directory:
    def __init__(self, path):
        self.path = path

    def __enter__(self):
        self.previous = Path.cwd()
        os.chdir(self.path)

    def __exit__(self, *exc):
        os.chdir(self.previous)


class HostLockTests(unittest.TestCase):
    """One landing check per host: the worker's lock on the host's own disk, and the lander's wait."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="test-pm-land-lock-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.locks = self.root / "host-locks"
        env = patch.dict(os.environ, {land.HOST_LOCK_DIR_ENV: str(self.locks)})
        env.start()
        self.addCleanup(env.stop)
        landing = patch.object(land, "LOCK_DIR", self.root / "landing-lock")
        landing.start()
        self.addCleanup(landing.stop)
        self.folder = self.root / "run-a"
        self.folder.mkdir()
        self.clock = [1000.0]
        self.sleeps = []
        clock = patch.object(land, "lease_clock", side_effect=lambda: self.clock[0])
        clock.start()
        self.addCleanup(clock.stop)
        sleeper = patch.object(land, "lease_sleep", side_effect=self.sleep)
        sleeper.start()
        self.addCleanup(sleeper.stop)
        quick = patch.object(land, "HOST_LOCK_TRY_SECONDS", 0.1)
        quick.start()
        self.addCleanup(quick.stop)

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.clock[0] += seconds

    def test_the_ssh_guard_rejects_every_ssh_route(self):
        calls = (lambda: subprocess.run(["ssh", "x"]),
                 lambda: subprocess.run(["/usr/bin/ssh", "x"]),
                 lambda: subprocess.run("ssh x", shell=True),
                 lambda: subprocess.Popen(["ssh", "x"]),
                 lambda: os.system("ssh x"))
        for call in calls:
            with self.subTest(call=call), self.assertRaisesRegex(AssertionError, "real ssh subprocess"):
                call()

    def test_the_lock_guard_rejects_the_real_landing_lock(self):
        with self.assertRaisesRegex(AssertionError, "real landing lock"):
            os.stat(_REAL_LOCK_DIR)
        with self.assertRaisesRegex(AssertionError, "real landing lock"):
            Path(_REAL_LOCK_DIR).open()

    def test_the_lock_is_held_shown_and_freed_and_its_file_stays(self):
        self.assertEqual(land.host_lock_state(), {"free": True, "holder": None})
        land.write_json(self.folder / land.LANDER_FILE, {"lander": "me", "lander_machine": "vm"})
        lock = land.hold_host_lock(self.folder, "nas1", "refs/heads/fix/a", "b" * 40)
        state = land.host_lock_state()
        self.assertFalse(state["free"])
        self.assertEqual((state["holder"]["job"], state["holder"]["lander"], state["holder"]["worker_pid"]),
                         (land.job_name(self.folder), "me", os.getpid()))
        self.assertEqual(land.describe_holder(state["holder"])[:22], "me for fix/a bbbbbbbbb")
        lock.release()
        lock.release()  # a second release is a no-op
        self.assertEqual(land.host_lock_state(), {"free": True, "holder": None})
        self.assertTrue((self.locks / land.HOST_LOCK_NAME).exists())  # every job locks the same inode

    def test_a_second_job_finds_the_host_taken_and_records_who_has_it(self):
        first = land.hold_host_lock(self.folder, "nas1", "refs/heads/fix/a", "b" * 40)
        second = self.root / "run-b"
        second.mkdir()
        self.assertIsNone(land.hold_host_lock(second, "nas1", "refs/heads/fix/b", "c" * 40))
        busy = land.read_json(second / land.HOST_BUSY_FILE)
        self.assertEqual(busy["holder"]["job"], land.job_name(self.folder))
        first.release()
        third = land.hold_host_lock(second, "nas1", "refs/heads/fix/b", "c" * 40)
        self.assertIsNotNone(third)
        third.release()

    def test_the_holder_file_is_shown_but_never_decides(self):
        self.locks.mkdir()
        land.write_json(self.locks / land.HOST_LOCK_HOLDER, lock_holder(job="pm-check-crashed"))  # left by a dead job
        lock = land.hold_host_lock(self.folder, "nas1", "refs/heads/fix/a", "b" * 40)
        self.assertIsNotNone(lock)
        lock.release()
        self.assertEqual(land.describe_holder(None), "a check that has not written its holder file yet")

    def test_the_wait_repeats_its_notice_every_five_minutes_and_ends_in_host_busy(self):
        busy = {"free": False, "holder": lock_holder(job="pm-check-first")}
        output = io.StringIO()
        with (patch.object(land, "probe_host_lock", return_value=busy), redirect_stdout(output),
              self.assertRaisesRegex(land.HostBusy, "nas1 stayed busy for 12 minutes: its landing-check lock is held by "
                                                    "other-lander for fix/other aaaaaaaaaaaa, job pm-check-first")):
            land.HostWait("nas1", 12).until_free()
        self.assertEqual(sum(self.sleeps), 12 * 60)
        self.assertEqual(set(self.sleeps), {land.HOST_LEASE_POLL_SECONDS})
        self.assertEqual(output.getvalue().count("nas1 is busy:"), 3)  # at 0, 5 and 10 minutes

    def test_an_unreadable_probe_lets_the_job_decide(self):
        with patch.object(land, "probe_host_lock", return_value=None), redirect_stdout(io.StringIO()) as output:
            land.HostWait("nas1", 0).until_free()
        self.assertEqual((output.getvalue(), self.sleeps), ("", []))

    def test_a_lost_start_race_waits_on_the_same_deadline(self):
        waiter = land.HostWait("nas1", 1)
        land.write_json(self.folder / land.HOST_BUSY_FILE, {"holder": lock_holder(job="pm-check-winner")})
        with redirect_stdout(io.StringIO()) as output:
            waiter.lost_race(self.folder)
            waiter.lost_race(self.folder)
            with self.assertRaises(land.HostBusy):
                waiter.lost_race(self.folder)
        self.assertEqual(self.sleeps, [30, 30])
        self.assertIn("job pm-check-winner", output.getvalue())

    def test_probe_host_lock_reads_the_hosts_answer_and_nothing_else(self):
        answers = [subprocess.CompletedProcess([], 0, '{"free": false, "holder": null}\n', ""),
                   subprocess.CompletedProcess([], 255, "", "ssh: timed out"),
                   subprocess.CompletedProcess([], 0, "not json\n", ""),
                   subprocess.CompletedProcess([], 0, '{"free": "yes"}\n', "")]
        with patch.object(land, "ssh", side_effect=answers) as ssh:
            self.assertEqual(land.probe_host_lock("nas1"), {"free": False, "holder": None})
            self.assertEqual([land.probe_host_lock("nas1") for _ in range(3)], [None, None, None])
        self.assertEqual(ssh.call_args.args[:5], ("nas1", "python3", "-B", "-", "probe-host-lock"))
        self.assertIn("def probe_worker(", ssh.call_args.kwargs["input_text"])

    def test_the_cli_takes_a_finite_wait_and_refuses_the_rest(self):
        with patch.object(land, "check_topic", return_value=0) as check, \
                working_directory(Path(__file__).resolve().parent):
            self.assertEqual(land.main(["check", "fix/topic", "--on", "1070ti", "--host-wait-minutes", "5"]), 0)
        self.assertEqual(check.call_args.args[1:], ("fix/topic", "1070ti"))
        self.assertEqual(check.call_args.kwargs, {"host_wait_minutes": 5.0})
        for value in ("-1", "inf", "nan"):
            with self.subTest(value=value), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit), \
                    working_directory(Path(__file__).resolve().parent):
                land.main(["check", "fix/topic", "--host-wait-minutes", value])


# A real worker process for the lock tests: it loads this pm-land.py and takes the host lock with the real
# hold_host_lock, as the worker's check mode does first, in a run folder of its own.
#   hold: print HELD (or BUSY and exit 3), then hold until killed or stdin closes.
#   rounds <n>: run n jobs one after another, each retrying until it gets the lock. Inside, it creates
#   <locks>/inside with O_EXCL, so a second holder at the same time is seen; a marker left by a holder that was
#   SIGKILLed inside (its process is gone or a zombie) is counted apart.
LOCK_CHILD = r"""
import importlib.util, json, os, sys, time, uuid
from pathlib import Path
script, runs, mode, arg = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
spec = importlib.util.spec_from_file_location("pm_land", script)
land = importlib.util.module_from_spec(spec)
spec.loader.exec_module(land)
land.LOCK_DIR = runs.parent / "landing-lock"
land.HOST_LOCK_TRY_SECONDS = 0.0

folder = runs / uuid.uuid4().hex  # one run folder per worker: a busy attempt rewrites its host-busy.json
folder.mkdir(parents=True)

def job():
    return land.hold_host_lock(folder, "nas1", "refs/heads/fix/child", "c" * 40)

def alive(pid):
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return False
    return state not in ("Z", "X")

if mode == "hold":
    lock = job()
    if lock is None:
        print("BUSY", flush=True)
        sys.exit(3)
    print("HELD", flush=True)
    sys.stdin.read()
    lock.release()
    sys.exit(0)
# The kernel drops a SIGKILLed holder's flock while it closes its files, a moment before /proc shows it as a
# zombie. A marker whose owner still looks alive is counted as `dual` only if that owner then removes it
# itself, which a second live holder would do; if the owner turns out dead, it was that exit window.
counts = {"rounds": 0, "dual": 0, "killed_inside": 0, "exit_window": 0, "busy": 0}
marker = land.host_lock_dir() / "inside"
for _ in range(int(arg)):
    while (lock := job()) is None:
        counts["busy"] += 1
        time.sleep(0.001)
    seen = None
    while True:
        try:
            fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
            break
        except FileExistsError:
            try:
                other = int(marker.read_text() or "0")
            except (OSError, ValueError):
                continue
            if alive(other):
                seen = other
                time.sleep(0.001)
                continue
            counts["killed_inside"] += 1
            counts["exit_window"] += seen == other
            seen = None
            try:
                marker.unlink()
            except FileNotFoundError:
                pass
    counts["dual"] += seen is not None  # the marker went away while its owner was alive: it was inside too
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    time.sleep(0.002)
    marker.unlink(missing_ok=True)  # missing only when a second holder was inside too
    lock.release()
    counts["rounds"] += 1
print(json.dumps(counts), flush=True)
"""


class HostLockProcessTests(unittest.TestCase):
    """Real worker processes contending for one host's lock on its local disk."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="test-pm-land-lockproc-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.env = {**os.environ, land.HOST_LOCK_DIR_ENV: str(self.root / "host-locks")}

    def child(self, mode, arg=0):
        child = subprocess.Popen([sys.executable, "-B", "-c", LOCK_CHILD, str(Path(land.__file__)),
                                  str(self.root / "runs"), mode, str(arg)], env=self.env, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(self.end, child)
        return child

    @staticmethod
    def end(child):
        if child.poll() is None:
            child.kill()
        child.wait(30)
        for stream in (child.stdin, child.stdout, child.stderr):
            if stream and not stream.closed:
                stream.close()

    def holder(self):
        child = self.child("hold")
        self.assertEqual(child.stdout.readline().strip(), "HELD", child.stderr.read() if child.poll() else "")
        return child

    def contender(self):
        child = self.child("hold")
        line = child.stdout.readline().strip()
        if line == "HELD":
            child.stdin.close()
        self.assertEqual(child.wait(30), 0 if line == "HELD" else 3)
        return line

    def probe(self):
        """The real probe path: pm-land.py's source on stdin, as `check` sends it over ssh."""
        source = Path(land.__file__).read_text(encoding="utf-8").replace(
            'if __name__ == "__main__":', 'MACHINES = {host: socket.gethostname() for host in HOSTS}\n'
                                          'if __name__ == "__main__":')
        result = subprocess.run([sys.executable, "-B", "-", "probe-host-lock", "nas1"], input=source, env=self.env,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_two_jobs_contend_and_the_second_gets_the_lock_after_the_first_ends(self):
        self.assertEqual(self.probe(), {"free": True, "holder": None})
        first = self.holder()
        self.assertEqual(self.contender(), "BUSY")
        state = self.probe()
        self.assertFalse(state["free"])
        self.assertEqual(state["holder"]["worker_pid"], first.pid)
        first.stdin.close()
        self.assertEqual(first.wait(30), 0)
        self.assertEqual(self.contender(), "HELD")

    def test_sigkill_of_the_holding_job_frees_the_lock(self):
        first = self.holder()
        self.assertEqual(self.contender(), "BUSY")
        first.send_signal(signal.SIGKILL)
        first.wait(30)
        self.assertTrue(self.probe()["free"])
        self.assertEqual(self.contender(), "HELD")

    def test_jobs_started_together_let_exactly_one_check_run(self):
        children = [self.child("hold") for _ in range(8)]
        lines = [child.stdout.readline().strip() for child in children]
        self.assertEqual(sorted(lines), ["BUSY"] * 7 + ["HELD"])

    def test_no_two_holders_across_many_rounds_with_holders_killed(self):
        workers = [self.child("rounds", 15) for _ in range(6)]
        victims = [self.child("rounds", 10000) for _ in range(2)]
        time.sleep(1.0)
        for victim in victims:
            victim.send_signal(signal.SIGKILL)
            victim.wait(30)
        totals = {"rounds": 0, "dual": 0, "killed_inside": 0, "exit_window": 0, "busy": 0}
        for worker in workers:
            out, err = worker.communicate(timeout=300)
            self.assertEqual(worker.returncode, 0, err)
            for key, value in json.loads(out.strip().splitlines()[-1]).items():
                totals[key] += value
        self.assertEqual(totals["dual"], 0, totals)
        self.assertEqual(totals["rounds"], 6 * 15)
        self.assertGreater(totals["busy"], 0, totals)  # they did contend
        self.assertEqual(self.contender(), "HELD")

CRASH = 'Traceback (most recent call last):\n  File "scripts/pm-landing-check.py", line 9, in main\nKeyError: \'x\''


class ReportFormatTests(unittest.TestCase):
    """Hold what the tool reads to what the real landing check prints: a detector that silently stopped matching
    would wave through exactly what it exists to stop."""

    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("pm-landing-check.py")
        spec = importlib.util.spec_from_file_location("pm_landing_check_for_format", path)
        cls.real = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.real
        spec.loader.exec_module(cls.real)
        # The source with adjacent string literals joined, so a phrase split over two lines reads whole.
        cls.source = re.sub(r"\"\s*\n\s*f?\"", "", path.read_text(encoding="utf-8"))

    def item(self, **fields):
        return dict({"path": "src/x.txt", "check": "run-gates", "subcheck": "lint-x", "error": "missing_ref", "fields": {"n": 1},
                     "stale": False, "standing": "pre-existing", "baseline_count": 5, "count": 5}, **fields)

    def test_a_text_report_is_not_a_batch_report(self):
        """Batch comparisons are JSON only: text names a row by clipped display fields, JSON by its key."""
        self.assertIsNone(land.batch_report(landing_report(totals={"run-gates/lint-x": 2})))
        self.assertIsNone(land.batch_report("no such line"))

    def test_every_phrase_the_real_script_still_prints_for_people(self):
        for phrase in ("Infrastructure results, not failures of this tree (never new, growth or blocking): ",
                       "Pre-existing, in a baseline bucket whose count has not risen (never blocks): ",
                       "Checks whose failure count rose: ",
                       "Gone since the baseline (nothing to do): ",
                       'print(f"  [gone] {escape_newlines(name)}")',
                       'print(f"Subcheck totals this run: {len(totals)}")',
                       """print(f"  [total] {name}  {'timed out' if total is None else total}")""",
                       'print(f"Bucket counts this run: {len(seen_buckets)}")',
                       'print(f"  [count] {escape_newlines(name)}  {count}")',
                       "Nothing reported stops the landing: it is ",
                       "of them with changed content on files this branch touched, so compare those with the baseline's rows",
                       "{row['baseline_reported']} -> {row['reported']}{note}",
                       'tag = "staleness"',
                       "more\")"):
            self.assertIn(phrase, self.source, phrase)

    def test_the_json_report_is_read_as_the_lines_it_stands_for(self):
        """`check` writes `landing-check.json` (`--json`); a batch reads that, not its text rounding."""
        report = land.batch_report(json_report(compare=2, timeouts=3,
                                               gone_ids=["run-gates|lint-x|gone|src/g.txt"],
                                               totals={"run-gates/lint-x": 3, "run-gates/y-": None},
                                               counts={"run-gates|lint-x|missing_ref|src/x.txt": 2}))
        self.assertEqual(report["infrastructure"], 3)
        self.assertEqual(report["compare"], 2)
        self.assertEqual(report["crashed"], False)
        self.assertEqual(report["gone"], 1)
        self.assertEqual(report["gone_ids"], ["run-gates|lint-x|gone|src/g.txt"])
        self.assertEqual(report["totals"], {"run-gates/lint-x": 3, "run-gates/y-": None})
        self.assertEqual(report["bucket_counts"], {"run-gates|lint-x|missing_ref|src/x.txt": 2})
        self.assertFalse(report["ids_unread"])

    def test_a_paired_copy_and_a_sample_are_kept_apart_from_an_observed_zero(self):
        """F7: the report says which subchecks it left out, so a bucket it never printed is not a 0."""
        report = land.batch_report(json_report(
            totals={"run-gates/validate_audit_closure": 53}, counts={},
            pairs=[("validate_audit_closure", "validate_audit_closure")],
            partial=["lint-x"]))
        self.assertEqual(report["pairs"][("run-gates", "validate_audit_closure")],
                         ("audit-governance", "validate_audit_closure"))
        self.assertIn(("run-gates", "lint-x"), report["partial"])

    def digest(self, **kw):
        return land.batch_report(json_report(**kw))

    @staticmethod
    def entry(reported, rows=(), complete=True):
        return {"reported": reported, "complete": complete, "rows": list(rows)}

    @staticmethod
    def rows_doc(**subchecks):
        return {"schema_id": land.ROW_REPORT_SCHEMA, "base": "a" * 40,
                "subchecks": {name.replace("__", "/"): entry for name, entry in subchecks.items()}}

    @staticmethod
    def row(key, stale=False, kind_stale=False, grown_stale=False, names=()):
        return {"key": key, "stale": stale, "kind_stale": kind_stale, "grown_stale": grown_stale,
                "names": list(names)}

    def test_a_bucket_count_that_moved_with_no_row_to_show_is_a_difference(self):
        """R3-B1: a complete subcheck's absent bucket is an observed zero, and a count of 1 there has no row for it."""
        bucket = "run-gates|lint-x|missing_ref|Plans/B.md"
        earlier = self.digest(totals={"run-gates/lint-x": 1}, counts={})
        current = self.digest(totals={"run-gates/lint-x": 1}, counts={bucket: 1})
        elsewhere = self.row("run-gates|lint-x|missing_ref|src/y.txt|aaaaaaaaaaaa")
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(1, [elsewhere])})
        gap = land.strict_difference(current, rows, earlier, rows, (), 2)
        self.assertEqual(gap[0], "batch_buckets_differ", gap)
        self.assertIn(bucket, gap[1])

    def test_a_sample_in_one_report_and_every_row_in_the_other_is_a_difference(self):
        """R3-B1: a sample printed no buckets, so a bucket counted here cannot be told from a rise there."""
        bucket = "run-gates|lint-x|missing_ref|Plans/B.md"
        earlier = self.digest(totals={"run-gates/lint-x": 1}, counts={}, partial=["lint-x"])
        current = self.digest(totals={"run-gates/lint-x": 1}, counts={bucket: 1})
        gap = land.strict_difference(current, self.rows_doc(**{"run-gates__lint-x": self.entry(1)}), earlier,
                                     self.rows_doc(**{"run-gates__lint-x": self.entry(1, complete=False)}), (), 2)
        self.assertEqual(gap[0], "batch_status_differs", gap)
        self.assertIn("only a sample in the previous member's report", gap[1])

    def test_a_changed_key_in_the_same_bucket_is_a_difference(self):
        """A2-2: the count is unchanged, so only the row keys can show the replacement."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        counts = {bucket: 1}
        earlier = self.digest(totals={"run-gates/lint-x": 1}, counts=counts)
        current = self.digest(totals={"run-gates/lint-x": 1}, counts=counts)
        before = self.rows_doc(**{"run-gates__lint-x": self.entry(1, [self.row(f"{bucket}|aaaaaaaaaaaa")])})
        after = self.rows_doc(**{"run-gates__lint-x": self.entry(1, [self.row(f"{bucket}|bbbbbbbbbbbb")])})
        gap = land.strict_difference(current, after, earlier, before, (), 2)
        self.assertEqual(gap[0], "batch_rows_differ", gap)
        self.assertIn("is gone here", gap[1])
        self.assertIn(f"{bucket}|aaaaaaaaaaaa", gap[1])

    def test_a_partial_status_that_differs_between_the_two_reports_is_a_difference(self):
        """R7-N1: both row reports print every row, but only one report is compared by its total: its known status
        is not the same, so this is not the comparison the rule allows."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(1, [self.row(f"{bucket}|aaaaaaaaaaaa")])})
        earlier = self.digest(totals={"run-gates/lint-x": 1}, counts={bucket: 1})
        current = self.digest(totals={"run-gates/lint-x": 1}, counts={bucket: 1}, partial=["lint-x"])
        gap = land.strict_difference(current, rows, earlier, rows, (), 2)
        self.assertEqual(gap[0], "batch_status_differs", gap)
        self.assertIn("by its total only in this landing's report", gap[1])

    def test_every_row_with_a_key_must_be_this_landings_own_staleness(self):
        """R7-N2: a scrubbed key can repeat, and excusing only its first row would hide a second, non-stale one."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        key = f"{bucket}|aaaaaaaaaaaa"
        earlier = self.digest(totals={"run-gates/lint-x": 1}, counts={bucket: 1})
        current = self.digest(totals={"run-gates/lint-x": 2}, counts={bucket: 2})
        before = self.rows_doc(**{"run-gates__lint-x": self.entry(1, [self.row(key)])})
        after = self.rows_doc(**{"run-gates__lint-x": self.entry(2, [
            self.row(key, stale=True, kind_stale=True, names=["src/own.txt"]),
            self.row(key)])})
        gap = land.strict_difference(current, after, earlier, before, ("src/own.txt",), 2)
        self.assertEqual(gap[0], "batch_rows_differ", gap)
        self.assertIn(key, gap[1])

    def test_a_row_report_that_does_not_add_up_to_its_total_is_unknown(self):
        """R7-N2: `complete: true` promises one row per counted failure; a report that breaks that promise is corrupt."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        report = self.digest(totals={"run-gates/lint-x": 2}, counts={bucket: 1})
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(2, [self.row(f"{bucket}|aaaaaaaaaaaa")])})
        gap = land.strict_difference(report, rows, report, rows, (), 2)
        self.assertEqual(gap[0], "batch_counts_unknown", gap)
        self.assertIn("does not add up", gap[1])

    def test_a_permanent_sample_is_compared_by_its_total_and_nothing_else(self):
        """The one exception: a producer that names a validator writing no export leaves no row set to compare."""
        total = {"run-gates/lint-x": 4}
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(4, complete=False)})
        permanent = [self.digest(totals=total, counts={}, partial=["lint-x"],
                                 exports=[export_row("run-gates", "lint-x", "no_export")]) for _ in range(2)]
        self.assertIsNone(land.strict_difference(permanent[1], rows, permanent[0], rows, (), 2))
        changed = self.digest(totals={"run-gates/lint-x": 3}, counts={}, partial=["lint-x"],
                              exports=[export_row("run-gates", "lint-x", "no_export")])
        gap = land.strict_difference(changed, rows, permanent[0], rows, (), 2)
        self.assertEqual(gap[0], "batch_totals_differ", gap)

    def test_a_baseline_sampled_subcheck_is_compared_by_its_complete_rows(self):
        """Round 6: the batch-start baseline sampled it, so the JSON counts no buckets for it. This run printed every
        row, and the keys are the comparison: an unchanged key clears, a changed one is a difference."""
        bucket = "run-gates|validate_evidence|missing_ref|Plans/.evidence/e.json"
        key = f"{bucket}|1630f7fbda6c"
        earlier = self.digest(totals={"run-gates/validate_evidence": 1}, counts={}, partial=["validate_evidence"])
        current = self.digest(totals={"run-gates/validate_evidence": 1}, counts={}, partial=["validate_evidence"])
        same = self.rows_doc(**{"run-gates__validate_evidence": self.entry(1, [self.row(key)])})
        self.assertIsNone(land.strict_difference(current, same, earlier, same, (), 2))
        changed = self.rows_doc(**{"run-gates__validate_evidence": self.entry(1, [self.row(f"{bucket}|ffffffffffff")])})
        gap = land.strict_difference(current, changed, earlier, same, (), 2)
        self.assertEqual(gap[0], "batch_rows_differ", gap)

    def test_a_permanent_sample_sampled_differently_is_not_the_same_comparison(self):
        """The exception needs identical sampling: the same totals over a different sample are not a comparison."""
        total = {"run-gates/lint-x": 4}
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(4, complete=False)})
        first = export_row("run-gates", "lint-x", "no_export")
        second = dict(first, sampled=50)
        earlier = self.digest(totals=total, counts={}, partial=["lint-x"], exports=[first])
        current = self.digest(totals=total, counts={}, partial=["lint-x"], exports=[second])
        gap = land.strict_difference(current, rows, earlier, rows, (), 2)
        self.assertEqual(gap[0], "batch_status_differs", gap)
        self.assertIn("sampled differently", gap[1])

    def test_an_ambiguous_no_export_is_unknown_never_permanent(self):
        """A2-1: `no_export` with no command is the producer failing to read the mapping; it proves nothing."""
        total = {"run-gates/validate_evidence": 2861}
        row = {"check": "run-gates", "subcheck": "validate_evidence", "command": None, "reported": 2861,
               "sampled": 100, "keyed": False, "case": "no_export", "reason": "what it runs could not be read",
               "exported": None}
        report = self.digest(totals=total, counts={}, partial=["validate_evidence"], exports=[row])
        self.assertNotIn(("run-gates", "validate_evidence"), report["permanent"])
        rows = self.rows_doc(**{"run-gates__validate_evidence": self.entry(2861, complete=False)})
        gap = land.strict_difference(report, rows, report, rows, (), 2)
        self.assertEqual(gap[0], "batch_counts_unknown", gap)
        self.assertIn("no producer named a validator", gap[1])

    def test_an_export_that_failed_is_unknown_even_when_the_totals_agree(self):
        """R4-B1: the export is what can key the rows, so its failure leaves the counts unknown."""
        total = {"run-gates/validate_evidence": 2861}
        rows = self.rows_doc(**{"run-gates__validate_evidence": self.entry(2861, complete=False)})
        reports = [self.digest(totals=total, counts={}, partial=["validate_evidence"],
                               exports=[export_row("run-gates", "validate_evidence", "export_timeout")])
                   for _ in range(2)]
        gap = land.strict_difference(reports[1], rows, reports[0], rows, (), 2)
        self.assertEqual(gap[0], "batch_counts_unknown", gap)
        self.assertIn("export did not complete", gap[1])

    def test_a_timeout_is_unknown_in_either_report(self):
        rows = self.rows_doc(**{"run-gates__lint-x": self.entry(0, complete=False)})
        earlier = self.digest(totals={"run-gates/lint-x": None}, counts={})
        current = self.digest(totals={"run-gates/lint-x": 3}, counts={})
        gap = land.strict_difference(current, self.rows_doc(**{"run-gates__lint-x": self.entry(3)}), earlier, rows,
                                     (), 2)
        self.assertEqual(gap[0], "batch_counts_unknown", gap)
        self.assertIn("timed out in the previous member's report", gap[1])

    def test_an_export_that_failed_leaves_a_sample_unknown_and_a_permanent_one_known(self):
        """R4-B1: `exports.subchecks` says whether a sample is permanent or an export was tried and failed."""

        def report(case, command="validate-validate_evidence"):
            row = export_row("run-gates", "validate_evidence", case, keyed=case == "keyed")
            row["command"] = command
            return land.batch_report(json_report(
                totals={"run-gates/validate_evidence": 2861}, counts={}, partial=["validate_evidence"],
                exports=[row]))

        for case in ("export_timeout", "export_unreadable", "total_mismatch", "rows_mismatch"):
            with self.subTest(case=case):
                row = report(case)
                self.assertIn(("run-gates", "validate_evidence"), row["export_failed"])
                self.assertNotIn(("run-gates", "validate_evidence"), row["permanent"])
        # Only `no_export` from a producer that named the validator is permanent; `baseline_sample` is not (R5-B1).
        row = report("no_export")
        self.assertNotIn(("run-gates", "validate_evidence"), row["export_failed"])
        self.assertIn(("run-gates", "validate_evidence"), row["permanent"])
        self.assertNotIn(("run-gates", "validate_evidence"), report("no_export", command=None)["permanent"])
        self.assertNotIn(("run-gates", "validate_evidence"), report("baseline_sample")["permanent"])
        # An export that keyed every row made the subcheck complete, so it is neither unknown nor a sample.
        keyed = report("keyed")
        self.assertFalse(keyed["export_failed"] or keyed["permanent"])
        # A report written before the block existed says nothing about permanence: unknown, never known.
        old = land.batch_report(json_report(totals={"run-gates/validate_evidence": 2861}, counts={},
                                            partial=["validate_evidence"]))
        self.assertFalse(old["permanent"])

    def test_the_real_remote_receipts_json_report_is_read_not_refused(self):
        """The report `check` wrote for fix-land-fast-r11 at 0a3c65cab2, copied into the fixtures verbatim.

        It is the one real remote-route report in this repository: a reader that only knows the text
        report reads every field of it as absent, so a batch false-stops on every member.
        """
        path = Path(__file__).resolve().parents[1] / "tests/fixtures/landing_remote_receipt/landing-check.json"
        text = path.read_text(encoding="utf-8")
        report = land.batch_report(text)
        self.assertEqual(json.loads(text)["schema_id"], land.REPORT_SCHEMA)
        self.assertEqual((report["infrastructure"], report["compare"], report["crashed"]), (0, 0, False))
        self.assertEqual(report["gone_ids"], [])
        self.assertFalse(report["ids_unread"])
        # Written before the comparison lines existed: no totals, so no batch compares with it, and the reader
        # says so rather than reading the JSON text as a report with nothing in it.
        self.assertIsNone(report["totals"])
        self.assertFalse(land.shows_what_changed(report, []))

    def test_an_unaudited_command_is_not_a_permanent_sample(self):
        """R7-B2: `no_export` with a command the producer did not list in `no_complete_export` is unaudited.

        A validator added to the aggregates before it is read for its export (`validate-new-gate` in the review's
        repro) must not clear a batch as a permanent sample: its counts are unknown, so the landing is judged alone.
        """
        row = export_row("run-gates", "validate_new_gate", "no_export")
        row["command"] = "validate-new-gate"
        doc = json.loads(json_report(totals={"run-gates/validate_new_gate": 120}, counts={},
                                     partial=["validate_new_gate"], exports=[row], samplers={}))
        self.assertNotIn("validate-new-gate", doc["exports"]["no_complete_export"])
        report = land.batch_report(json.dumps(doc))
        self.assertNotIn(("run-gates", "validate_new_gate"), report["permanent"])
        self.assertNotIn(("run-gates", "validate_new_gate"), report["export_failed"])
        rows = self.rows_doc(**{"run-gates__validate_new_gate": self.entry(120, complete=False)})
        gap = land.strict_difference(report, rows, report, rows, (), 2)
        self.assertEqual(gap[0], "batch_counts_unknown", gap)

    def test_a_command_the_producer_could_not_read_is_unknown_not_a_failed_export(self):
        """`command_unread` says what it runs is unaudited: unknown, never an export that was tried and failed."""
        row = export_row("run-gates", "validate_new_gate", "command_unread")
        row["command"] = "validate-new-gate"
        report = land.batch_report(json_report(totals={"run-gates/validate_new_gate": 120}, counts={},
                                               partial=["validate_new_gate"], exports=[row]))
        self.assertFalse(report["permanent"] or report["export_failed"])

    def test_a_bucket_id_keeps_a_carriage_return_from_moving_the_cursor(self):
        self.assertEqual(self.real.escape_newlines("a\rb\nc\\d"), "a\\rb\\nc\\\\d")


def json_report(compare: int = 0, timeouts: int = 0, gone_ids=(), totals=None, counts=None,
                pairs=(), partial=(), exports=None, samplers=None, commit: str = "b" * 40,
                base: str = "a" * 40) -> str:
    """A `pm-landing-check.py --json` report: the keys a batch reads, in the shape `main()` writes them.

    `exports` is that block's `subchecks` list (`export_row` makes one), or None for a report written before the
    block existed: no sample it lists is then known to be permanent. `samplers` overrides `no_complete_export`;
    by default it names every `no_export` row's command, as the producer does when it decided that command writes
    no complete export.
    """
    doc = {
        "schema_id": land.REPORT_SCHEMA,
        "commit": commit,
        "base": base,
        "changed_on_branch": compare,
        "infrastructure": [{"check": "run-gates", "subcheck": f"x{index}", "error": "subprocess_timeout"}
                           for index in range(timeouts)],
        "resolved_buckets": None if gone_ids is None else list(gone_ids),
        "subcheck_totals": totals,
        "bucket_counts": counts,
        "validator_pairs": [{"run_gates": run, "audit_governance": audit, "paired": True}
                            for run, audit in pairs],
        "subchecks_compared_by_total_only": [name if "/" in name else f"run-gates/{name}" for name in partial],
    }
    if exports is not None:
        # The producer lists every command it decided writes no complete export beside the subcheck rows: only a
        # `no_export` row whose command is listed there is a permanent sample (review R7-B2).
        named = ({row["command"]: f"{row['command']} writes no complete export"
                  for row in exports
                  if isinstance(row, dict) and row.get("case") == "no_export"
                  and isinstance(row.get("command"), str) and row.get("command").strip()}
                 if samplers is None else dict(samplers))
        doc["exports"] = {"complete_export_commands": ["validate-evidence"], "no_complete_export": named,
                          "subchecks": [dict(row) for row in exports],
                          "compared_with_baseline_exports": []}
    return json.dumps(doc)


def export_row(check: str, subcheck: str, case: str, keyed: bool = False) -> dict:
    """One `exports.subchecks` row as `pm-landing-check.py` writes it, for a sample and what its export did."""
    return {"check": check, "subcheck": subcheck, "command": f"validate-{subcheck}", "reported": 2861,
            "sampled": 100, "keyed": keyed, "case": case, "reason": "", "exported": 2861 if keyed else None}


class BatchFixture(unittest.TestCase):
    """A small repository, the rule's lock directory, and reports written by hand: no remote, no lock, no push."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="test-pm-batch-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.shared = self.root / "shared"
        self.lock = self.root / "lock"
        self.shared.mkdir()
        self.git(self.shared, "init", "-q", "-b", "main")
        self.git(self.shared, "config", "user.email", "fixture@example.invalid")
        self.git(self.shared, "config", "user.name", "Batch fixture")
        self.git(self.shared, "config", "core.hooksPath", str(self.root / "no-hooks"))
        self.put("src/x.txt", "one\n")
        self.put("Plans/A.md", "# A\nbase\n")
        self.commit("base")
        self.base = self.rev("HEAD")
        self.set_main(self.base)
        self.reports = self.root / "reports"
        self.reports.mkdir()

    def git(self, repository, *args, env=None):
        return subprocess.run(["git", "-C", str(repository), *args], capture_output=True, text=True, check=True,
                              env={**os.environ, **(env or {})}).stdout

    def rev(self, ref):
        return self.git(self.shared, "rev-parse", ref).strip()

    def put(self, rel, text):
        path = self.shared / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def commit(self, message, env=None):
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-q", "--allow-empty", "-m", message, env=env)
        return self.rev("HEAD")

    def set_main(self, sha):
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, sha)

    def holder(self, start=None, rows=(), first_push=None, agent="fixture", time=None):
        held = self.lock / "held"
        held.mkdir(parents=True, exist_ok=True)
        lines = [f"agent: {agent}", "branch: fix/topic", f"time: {time or land.iso()}"]
        if start:
            lines.append(f"batch-start: {start}")
        if first_push:
            lines.append(f"batch-first-push: {first_push}")
        lines += [f"batch-landing: {row}" for row in rows]
        (held / "holder.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return held

    def age_holder(self, minutes):
        when = time.time() - minutes * 60
        for path in ((self.lock / "held" / "holder.txt"), (self.lock / "held")):
            os.utime(path, (when, when))

    def report_file(self, name, text):
        path = self.reports / name
        path.write_text(text, encoding="utf-8")
        return path

    def rows_file(self, name, subchecks, base=None):
        path = self.reports / name
        path.write_text(json.dumps({"schema_id": land.ROW_REPORT_SCHEMA, "base": base or self.base,
                                    "subchecks": subchecks}), encoding="utf-8")
        return path

    def rows_for(self, report, subchecks=None, name="record.rows.json", base=None):
        """A row report for every subcheck the report names, in the shape `--row-report` writes.

        A complete entry holds one row per counted failure (`write_row_report` writes `complete: true` only then):
        each counted bucket's rows carry its key, and any remainder its own `src/filler.txt` bucket, so the fixture's
        rows add up to its total as a real report's do. A sampled subcheck has no complete rows.
        """
        doc = json.loads(Path(report).read_text(encoding="utf-8"))
        totals = doc.get("subcheck_totals") or {}
        counts = doc.get("bucket_counts") or {}
        if subchecks is None:
            sampled = set(doc.get("subchecks_compared_by_total_only") or [])
            subchecks = {}
            for key, total in totals.items():
                complete = total is not None and key not in sampled
                rows = []
                if complete:
                    for bucket in sorted(bucket for bucket in counts if land.subcheck_of(bucket) == key):
                        rows += [self.row(f"{bucket}|{index:012x}") for index in range(int(counts[bucket]))]
                    filler = f"{key.replace('/', '|')}|missing_ref|src/filler.txt"
                    rows += [self.row(f"{filler}|{index:012x}") for index in range(int(total) - len(rows))]
                subchecks[key] = {"reported": None if total is None else int(total), "complete": complete, "rows": rows}
        return self.rows_file(name, subchecks, base=base or doc.get("base"))

    def source_file(self, marked=True, name="check.py"):
        marks = "--row-report grown_stale Subcheck totals this run Bucket counts this run" if marked else "an older check"
        path = self.reports / name
        path.write_text(marks + "\n", encoding="utf-8")
        return path

    def receipt(self, name, report, rows, head, base, code=0, export_docs=None, folder=None):
        """The record.json `check` prints: commit, base, report, row report, their digests and the checker exit."""
        path = (folder or self.reports) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        record = {"schema": 2, "host": "nas1", "head": head, "base": base, "exit_code": code,
                  "report": str(report), "report_sha256": land.file_hash(report),
                  "row_report": str(rows), "row_report_sha256": land.file_hash(rows),
                  "argv": ["python3", "-B", "scripts/pm-landing-check.py", "--base", base, "--json",
                           "--row-report", str(rows)]}
        if export_docs is not None:
            entries = []
            export_dir = path.parent / "subchecks" / "exports"
            export_dir.mkdir(parents=True, exist_ok=True)
            for export_name, document in sorted(export_docs.items()):
                export_path = export_dir / f"{name}.{export_name}"
                export_path.write_text(json.dumps(document), encoding="utf-8")
                entries.append({"path": str(export_path), "sha256": land.file_hash(export_path)})
            record["export_reports"] = entries
        land.write_json(path, record)
        return path

    def empty_rows(self, name="empty.rows.json"):
        return self.rows_file(name, {"run-gates/other": {"reported": 0, "complete": True, "rows": []}})

    def receipt_without_rows(self, name, report, head, base, code=0):
        path = self.reports / name
        land.write_json(path, {"schema": 2, "host": "nas1", "head": head, "base": base, "exit_code": code,
                               "report": str(report), "report_sha256": land.file_hash(report),
                               "row_report": None, "row_report_sha256": None})
        return path

    def member(self, name, *, head, base=None, code=0, totals=None, counts=None, subchecks=None, bound_exports=None,
               folder=None, **report):
        """One member's receipt, its bound JSON report and row report, as `check --base <batch-start>` writes them."""
        base = base or self.base
        report_path = self.report_file(f"{name}.json", json_report(
            totals=totals, counts=counts, commit=head, base=base, **report))
        rows_path = self.rows_for(report_path, subchecks, name=f"{name}.rows.json", base=base)
        return self.receipt(f"{name}.record.json", report_path, rows_path, head, base, code, bound_exports, folder)

    def row_line(self, branch, sha, name=None):
        """A `batch-landing` row with a receipt path, for tests that only read the holder."""
        path = self.reports / (name or f"{sha[:8]}.record.json")
        if not path.exists():
            path.write_text("{}\n", encoding="utf-8")
        return f"{branch} {sha} {path}"

    @staticmethod
    def row(key, stale=False, grown_stale=False, names=(), kind_stale=False):
        return {"key": key, "stale": stale, "kind_stale": kind_stale, "grown_stale": grown_stale,
                "names": list(names)}

    def triggers_in_report_order(self, out):
        lines = out.splitlines()
        triggers = [line for line in lines if line.startswith("TRIGGER ")]
        if triggers:
            self.assertEqual(lines[-2], triggers[-1], lines[-3:])
            self.assertTrue(lines[-1].startswith("this landing is judged alone"), lines[-1])
        return triggers[-1:] + triggers[:-1]

    def batch_check(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = land.main(["batch-check", *map(str, argv)])
        self.stderr = err.getvalue()
        return code, out.getvalue()

    def status(self):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = land.batch_status(self.shared, self.lock)
        return code, out.getvalue()


class BatchStatusTests(BatchFixture):
    def test_no_lock_is_no_batch(self):
        code, out = self.status()
        self.assertEqual(code, 0)
        self.assertIn("no batch is open", out)

    def test_a_held_batch_shows_its_landings_the_limits_and_the_follow_up(self):
        self.holder(start=self.base, rows=[self.row_line("fix/a", self.base)], first_push=land.iso())
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn(f"batch: open at batch-start {self.base}", out)
        self.assertIn("landings: 1 of 4", out)
        self.assertIn(f"[landing] fix/a {self.base}", out)
        self.assertIn("Plans/: no path changed since batch-start", out)

    def test_malformed_rows_are_named_not_dropped(self):
        self.holder(start=self.base, rows=[self.row_line("fix/a", self.base), "fix/b not-a-sha"])
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[unreadable]", out)
        self.assertIn("fix/b not-a-sha", out)
        self.assertIn("landings: 1 of 4", out)

    def test_main_past_the_start_with_no_rows_is_said_to_need_rows(self):
        member = self.commit("member 1")
        self.set_main(member)
        self.holder(start=self.base)
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[missing] 1 commit(s) on main since batch-start have no `batch-landing` row", out)
        self.assertIn(member[:12], out)

    def test_a_full_batch_and_a_past_two_hours_batch_say_the_next_is_judged_alone(self):
        rows = [self.row_line(f"fix/{index}", self.base) for index in range(4)]
        old = land.iso(datetime.now(timezone.utc) - timedelta(hours=3))
        self.holder(start=self.base, rows=rows, first_push=old)
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("landings: 4 of 4 (full: the next landing is judged alone)", out)
        self.assertIn("past the two hours: the next landing is judged alone", out)

    def test_the_first_pushes_time_stands_in_from_the_first_rows_commit_time(self):
        member = self.commit("member 1")
        self.set_main(member)
        self.holder(start=self.base, rows=[self.row_line("fix/a", member)])
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("from the first row's commit time: no batch-first-push line", out)

    def test_a_three_commit_landing_is_covered_by_its_one_row(self):
        for index in range(3):
            self.put("src/x.txt", f"version {index}\n")
            self.commit(f"member 1, commit {index}")
        member1 = self.rev("HEAD")
        self.set_main(member1)
        self.holder(start=self.base, rows=[self.row_line("fix/a", member1)])
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("landings: 1 of 4", out)
        self.assertNotIn("[missing]", out)

    def test_two_batch_start_lines_are_named_not_taken(self):
        other = self.commit("another main")
        held = self.lock / "held"
        held.mkdir(parents=True, exist_ok=True)
        (held / "holder.txt").write_text(
            f"agent: fixture\ntime: {land.iso()}\nbatch-start: {self.base}\nbatch-start: {other}\n", encoding="utf-8")
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("holder.txt names two batch-starts", out)

    def test_two_batch_first_push_lines_are_a_stop_not_the_first(self):
        """OPUS N3: taking the first line silently would let a newer one pass a batch past its two hours."""
        self.holder(start=self.base, rows=[self.row_line("fix/a", self.base)], first_push=land.iso())
        path = self.lock / "held" / "holder.txt"
        path.write_text(path.read_text(encoding="utf-8") + "batch-first-push: 2020-01-01T00:00:00Z\n",
                        encoding="utf-8")
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[stop] first push: holder.txt names two batch-first-push lines", out)

    def test_a_dead_holder_whose_batch_landed_is_closed_not_cleared(self):
        member = self.commit("member 1")
        self.set_main(member)
        self.holder(start=self.base, rows=[f"fix/a {member}"], time=land.iso(
            datetime.now(timezone.utc) - timedelta(minutes=100)))
        self.age_holder(100)
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("PROVEN DEAD", out)
        self.assertIn("it landed something, so it is closed, not cleared:", out)

    def test_a_baseline_near_the_seven_days_limit_at_the_batch_start_is_a_stop(self):
        """The check measures rule 2 from batch-start, so a batch opened within 2 h of the edge judges every member alone."""
        old = land.iso(datetime.now(timezone.utc) - timedelta(days=6, hours=23))
        self.put("src/x.txt", "the baseline's commit\n")
        recorded = self.commit("the baseline's commit", env={"GIT_COMMITTER_DATE": old, "GIT_AUTHOR_DATE": old})
        self.put("reports/landing-checks/baseline.json", json.dumps({"commit": recorded}))
        start = self.commit("batch-start")
        self.set_main(start)
        self.holder(start=start, rows=[])
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[stop] baseline: 6.96 days old at batch-start of the 7 rule 2 allows", out)
        self.assertIn("within 2 h of its seven-day edge: this landing is judged alone", out)

    def test_a_baseline_past_the_limit_at_the_batch_start_is_a_stop(self):
        old = land.iso(datetime.now(timezone.utc) - timedelta(days=8))
        self.put("src/x.txt", "the baseline's commit\n")
        recorded = self.commit("the baseline's commit", env={"GIT_COMMITTER_DATE": old, "GIT_AUTHOR_DATE": old})
        self.put("reports/landing-checks/baseline.json", json.dumps({"commit": recorded}))
        start = self.commit("batch-start")
        self.set_main(start)
        self.holder(start=start, rows=[])
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[stop] baseline: 8.00 days old at batch-start of the 7 rule 2 allows", out)
        self.assertIn("past its seven-day edge: this landing is judged alone", out)
        self.assertNotIn("within 2 h", out)


class BatchCheckTests(BatchFixture):
    """One member's receipt against its predecessor's: the strict rule of README, "The strict batch rule"."""

    def setUp(self):
        super().setUp()
        self.put("scripts/pm-landing-check.py", " ".join(land.BATCH_CHECK_MARKS) + "\n")
        self.commit("landing check with the comparison lines")
        self.base = self.rev("HEAD")
        self.set_main(self.base)
        self.member1 = self.commit("member 1")
        self.set_main(self.member1)
        self.put("src/own.txt", "own\n")
        self.head = self.commit("member 2")
        self.totals = {"run-gates/lint-x": 1}
        self.counts = {"run-gates|lint-x|missing_ref|src/x.txt": 1}
        self.m1 = self.member("m1", head=self.member1, totals=self.totals, counts=self.counts)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}"])

    def report(self, name, **kw):
        # The report a real `check` writes names the commit and base its receipt does; a report for another
        # commit is a refusal, not a comparison (review R3-N2).
        kw.setdefault("commit", self.head)
        kw.setdefault("base", self.base)
        return self.report_file(name, json_report(**kw))

    def current(self, report, rows=None, code=0, base=None, head=None):
        rows = rows if rows is not None else self.rows_for(report)
        return self.receipt("record.json", report, rows, head or self.head, base or self.base, code)

    def check(self, report, rows=None, code=0, source=True, base=None, lock=None, head=None, receipt=None):
        argv = ["--receipt", receipt or self.current(report, rows, code, base, head), "--repo", self.shared,
                "--lock-dir", lock or self.lock]
        if source is not None:
            argv += ["--check-source", self.source_file(marked=bool(source))]
        return self.batch_check(*argv)

    def test_batch_advice_covers_validators_killed_by_a_signal(self):
        self.set_main(self.base)
        self.holder(start=self.base)
        doc = json.loads(json_report(totals={"run-gates/lint-x": None}, counts={},
                                     commit=self.head, base=self.base))
        doc["infrastructure"] = [
            {"check": "run-gates", "subcheck": "lint-x",
             "error": "validator_killed_by_signal", "kind": "killed"},
        ]
        report = self.report_file("killed.json", json.dumps(doc))
        code, out = self.check(report, code=1)
        self.assertEqual(code, 1, out)
        self.assertIn("judge first: 1 subcheck(s) did not finish (timed out or were killed)", out)

    def test_the_first_member_may_stay_and_says_why(self):
        self.set_main(self.base)
        self.holder(start=self.base)
        code, out = self.check(self.report("m1.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 0, out)
        self.assertIn("first member of the batch", out)
        self.assertIn("[total] run-gates/lint-x  1", out)

    def test_a_receipt_report_that_shows_no_rise_keeps_the_landing(self):
        """What `check` actually writes: the receipt's JSON report, bound by SHA-256."""
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)
        self.assertIn("[total] run-gates/lint-x  1", out)
        self.assertIn("[count] run-gates|lint-x|missing_ref|src/x.txt  1", out)

    def test_a_rise_in_the_json_report_closes_the_batch(self):
        """The raised bucket carries the added row: a new row that is not this landing's own staleness stops it."""
        current = self.report("m2.json", totals={"run-gates/lint-x": 2},
                              counts={"run-gates|lint-x|missing_ref|src/x.txt": 2})
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("a new row is not governance staleness", out)

    def test_a_member_three_deep_compares_with_the_previous_members_receipt(self):
        """Member 3 is compared with member 2's receipt, the holder's last row; member 1's was enforced when it landed."""
        member2 = self.head
        self.set_main(member2)
        self.put("src/third.txt", "third\n")
        head3 = self.commit("member 3")
        m2 = self.member("m2", head=member2, totals=self.totals, counts=self.counts)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}", f"fix/b {member2} {m2}"])
        code, out = self.check(self.report("m3.json", totals=self.totals, counts=self.counts, commit=head3),
                               head=head3)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)

    def test_a_full_member_reads_the_receipt_of_every_earlier_member(self):
        rows, sha, receipts = [], self.member1, [self.m1]
        for number in (2, 3, 4):
            rows.append(f"fix/{number - 1} {sha} {receipts[-1]}")
            self.set_main(sha)
            self.put(f"src/{number}.txt", "more\n")
            sha = self.commit(f"member {number} of 4")
            receipts.append(self.member(f"m{number}", head=sha, totals=self.totals, counts=self.counts))
        self.holder(start=self.base, rows=rows)
        earlier, malformed = land.batch_rows(land.holder_verdict(self.lock)["fields"])
        self.assertEqual((len(earlier), malformed), (3, []))

        def judged():
            code, out = self.batch_check("--receipt", receipts[3], "--repo", self.shared, "--check-source", self.source_file(),
                                         "--lock-dir", self.lock)
            try:
                land.require_batch_judgment(self.shared, self.base, sha, earlier[-1]["sha"], land.read_json(Path(receipts[3])),
                                            earlier, 4, receipt_folder=Path(receipts[3]).parent)
            except land.Refusal as exc:
                return code, out, str(exc)
            return code, out, None

        code, out, refused = judged()
        self.assertEqual((code, refused), (0, None), out + self.stderr)
        for receipt in receipts[:2]:
            kept = Path(receipt).read_bytes()
            with self.subTest(receipt=receipt):
                Path(receipt).write_text("{", encoding="utf-8")
                code, out, refused = judged()
                self.assertEqual(code, 1, out)
                self.assertIn(f"its receipt {receipt} cannot be read", out)
                self.assertIn(f"its receipt {receipt} cannot be read", refused)
            Path(receipt).write_bytes(kept)

    def test_a_member_three_deep_names_its_predecessor_by_place(self):
        """The predecessor's place comes from the landings the batch has, not from the one receipt it reads: member 3
        names member 2 of 3 (review R7-N3)."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        member2 = self.head
        self.set_main(member2)
        head3 = self.commit("member 3")
        m2 = self.member("m2", head=member2, totals=self.totals, counts=self.counts)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}", f"fix/b {member2} {m2}"])
        rows = self.rows_file("m3.rows.json", {"run-gates/lint-x": {
            "reported": 1, "complete": True, "rows": [self.row(f"{bucket}|bbbbbbbbbbbb")]}})
        code, out = self.check(self.report("m3.json", totals=self.totals, counts=self.counts, commit=head3),
                               rows=rows, head=head3)
        self.assertEqual(code, 1, out)
        self.assertIn("member 2 of 3", out)

    def test_a_timeout_in_an_earlier_members_report_judges_this_landing_alone(self):
        """D5: a timed-out subcheck has no count there, so a number here is not a measured rise from zero."""
        member2 = self.head
        self.set_main(member2)
        head3 = self.commit("member 3")
        m2 = self.member("m2-timeout", head=member2, totals={"run-gates/lint-x": None}, counts={},
                         subchecks={"run-gates/lint-x": {"reported": None, "complete": False, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}", f"fix/b {member2} {m2}"])
        code, out = self.check(self.report("m3.json", totals={"run-gates/lint-x": 5}, counts={}, commit=head3),
                               head=head3)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("timed out in the previous member's report", out)

    def test_a_receipt_whose_commit_is_the_previous_main_is_refused(self):
        code, _out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts), head=self.member1)
        self.assertEqual(code, 3)
        self.assertIn("already on the fetched origin/main", self.stderr)

    def test_a_corrupt_row_report_this_member_needs_closes_the_batch(self):
        bad = self.reports / "bad.rows.json"
        bad.write_text("{corrupt json", encoding="utf-8")
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts), rows=bad)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)
        self.assertIn("this member's", out)

    def test_a_first_members_corrupt_row_report_is_not_a_success(self):
        """F6: a required row report is judged before the first-member success, not after it."""
        self.set_main(self.base)
        self.holder(start=self.base)
        bad = self.reports / "bad.rows.json"
        bad.write_text("{corrupt json", encoding="utf-8")
        code, out = self.check(self.report("m1.json", totals=self.totals, counts=self.counts), rows=bad)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)

    def test_a_row_report_missing_from_disk_closes_the_batch(self):
        rows = self.rows_file("m2.rows.json", {})
        receipt = self.current(self.report("m2.json", totals=self.totals, counts=self.counts), rows=rows)
        rows.unlink()
        code, out = self.batch_check("--receipt", receipt, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)

    def test_a_row_report_that_no_longer_matches_its_receipt_closes_the_batch(self):
        rows = self.rows_file("m2.rows.json", {})
        receipt = self.current(self.report("m2.json", totals=self.totals, counts=self.counts), rows=rows)
        rows.write_text(json.dumps({"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base,
                                    "subchecks": {"run-gates/x": {"reported": 0, "complete": True, "rows": []}}}),
                        encoding="utf-8")
        code, out = self.batch_check("--receipt", receipt, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)

    def test_a_row_report_written_against_another_base_closes_the_batch(self):
        rows = self.rows_file("m2.rows.json", {}, base=self.member1)
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts), rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)
        self.assertIn("written against", out)

    def test_an_earlier_receipt_whose_report_is_for_another_commit_is_not_compared(self):
        """D2/F4: a report is compared only for the member its row and receipt name."""
        other = self.report("other.json", totals=self.totals, counts=self.counts, commit=self.base)
        record = json.loads(Path(self.m1).read_text(encoding="utf-8"))
        record["report"], record["report_sha256"] = str(other), land.file_hash(other)
        land.write_json(Path(self.m1), record)
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_earlier_receipt_unreadable", out)
        self.assertIn("was written for commit", out)

    def test_an_earlier_receipt_that_cannot_be_read_judges_this_landing_alone(self):
        Path(self.m1).write_text("{not json", encoding="utf-8")
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_earlier_receipt_unreadable", out)

    def test_a_receipt_without_a_report_digest_binds_nothing(self):
        """R3-N1: stripping report_sha256 to null used to skip the check and clear the batch."""
        record = json.loads(Path(self.m1).read_text(encoding="utf-8"))
        record["report_sha256"] = None
        land.write_json(Path(self.m1), record)
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_earlier_receipt_unreadable", out)
        self.assertIn("records no SHA-256", out)

    def test_a_receipt_without_a_row_report_digest_cannot_be_compared(self):
        """R3-N1: a null row_report_sha256 bound nothing, so the row report was read unverified."""
        record = json.loads(Path(self.m1).read_text(encoding="utf-8"))
        record["row_report_sha256"] = None
        land.write_json(Path(self.m1), record)
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_earlier_receipt_unreadable", out)
        self.assertIn("row report that cannot be read", out)

    def test_this_members_own_receipt_without_a_digest_is_refused(self):
        """R3-N1: the candidate's receipt is held to the same binding as an earlier member's."""
        receipt = self.current(self.report("m2.json", totals=self.totals, counts=self.counts))
        record = json.loads(Path(receipt).read_text(encoding="utf-8"))
        record["report_sha256"] = None
        land.write_json(Path(receipt), record)
        code, _out = self.batch_check("--receipt", receipt, "--repo", self.shared,
                                      "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 3)
        self.assertIn("records no SHA-256", self.stderr)

    def test_a_pushed_member_missing_from_the_holder_refuses_and_asks_for_repair(self):
        """F3: member 1 is on main but absent from holder.txt; the next landing is not the first member."""
        self.holder(start=self.base)
        code, _out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 3)
        self.assertIn("have no `batch-landing` row", self.stderr)
        self.assertIn("repair the holder, then rerun", self.stderr)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}"])
        code, out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 0, out)

    def test_a_row_without_a_receipt_path_is_refused_to_repair(self):
        self.holder(start=self.base, rows=[f"fix/a {self.member1}"])
        code, _out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 3)
        self.assertIn("cannot read", self.stderr)
        self.assertIn("repair", self.stderr.lower())

    def test_the_previous_override_flags_are_gone(self):
        """D3/F5: the member's own range is the holder's last landing, never a caller's substitute."""
        receipt = self.current(self.report("m2.json", totals=self.totals, counts=self.counts))
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            land.main(["batch-check", "--receipt", str(receipt), "--own-base", self.base])

    def test_a_first_member_whose_report_has_no_comparison_lines_lands_alone(self):
        self.set_main(self.base)
        self.holder(start=self.base)
        code, out = self.check(self.report("m1.json"))
        self.assertEqual(code, 1, out)
        self.assertIn("no batch", out)
        self.assertIn("bucket counts", out)

    def test_a_member_whose_report_is_not_the_json_check_writes_lands_alone(self):
        current = self.report_file("m2.txt", landing_report(totals={"run-gates/lint-x": 2}))
        code, out = self.check(current, rows=self.empty_rows("m2-text.rows.json"))
        self.assertEqual(code, 1, out)
        self.assertIn("no batch", out)
        self.assertIn("not the JSON", out)

    def test_a_total_rise_with_no_row_to_show_is_a_difference(self):
        """A complete row report that does not add up to its total is corrupt: the counts are unknown, never clear."""
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        rows = self.rows_file("m2-short.rows.json", {"run-gates/lint-x": {
            "reported": 2, "complete": True, "rows": []}})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("does not add up", out)
        self.assertIn("judged alone", out)

    def stale_member(self, name, key, path):
        bucket = f"run-gates|lint-x|stale_hash|{path}"
        receipt = self.member(name, head=self.member1, totals={"run-gates/lint-x": 1}, counts={bucket: 1},
                              subchecks={"run-gates/lint-x": {
                                  "reported": 1, "complete": True,
                                  "rows": [self.row(key, stale=True, kind_stale=True, names=[path])]}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {receipt}"])
        return bucket

    def test_a_rise_that_is_only_this_members_own_staleness_keeps_the_landing(self):
        """A2-5: the added row is governance staleness by error kind, printed in full, on this member's own file."""
        key1 = "run-gates|lint-x|stale_hash|src/a.md|1"
        key2 = "run-gates|lint-x|stale_hash|src/own.txt|2"
        self.stale_member("m1-stale", key1, "src/a.md")
        rows = self.rows_file("m2.rows.json", {"run-gates/lint-x": {
            "reported": 2, "complete": True,
            "rows": [self.row(key1, stale=True, kind_stale=True, names=["src/a.md"]),
                     self.row(key2, stale=True, kind_stale=True, names=["src/own.txt"])]}})
        current = self.report("m2.json", totals={"run-gates/lint-x": 2},
                              counts={"run-gates|lint-x|stale_hash|src/a.md": 1,
                                      "run-gates|lint-x|stale_hash|src/own.txt": 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)
        self.assertIn("may stay", out)

    def test_a_kind_stale_row_is_excused_even_when_the_baseline_only_sampled_its_subcheck(self):
        """A2-5: `grown_stale` is false for a baseline-sampled subcheck, so the kind classification must carry it."""
        key1 = "run-gates|lint-x|stale_hash|src/a.md|1"
        key2 = "run-gates|lint-x|stale_hash|src/own.txt|2"
        self.stale_member("m1-sampled", key1, "src/a.md")
        rows = self.rows_file("m2.rows.json", {"run-gates/lint-x": {
            "reported": 2, "complete": True,
            "rows": [self.row(key1, stale=True, kind_stale=True, names=["src/a.md"]),
                     self.row(key2, stale=True, kind_stale=True, names=["src/own.txt"])]}})
        current = self.report("m2.json", totals={"run-gates/lint-x": 2},
                              counts={"run-gates|lint-x|stale_hash|src/a.md": 1,
                                      "run-gates|lint-x|stale_hash|src/own.txt": 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 0, out)

    def test_an_added_row_on_another_members_file_is_a_difference(self):
        key1 = "run-gates|lint-x|stale_hash|src/a.md|1"
        key2 = "run-gates|lint-x|stale_hash|src/other.txt|2"
        self.stale_member("m1-other", key1, "src/a.md")
        rows = self.rows_file("m2.rows.json", {"run-gates/lint-x": {
            "reported": 2, "complete": True,
            "rows": [self.row(key1, stale=True, kind_stale=True, names=["src/a.md"]),
                     self.row(key2, stale=True, kind_stale=True, names=["src/other.txt"])]}})
        current = self.report("m2.json", totals={"run-gates/lint-x": 2},
                              counts={"run-gates|lint-x|stale_hash|src/a.md": 1,
                                      "run-gates|lint-x|stale_hash|src/other.txt": 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("not governance staleness on a file this landing touched", out)

    def test_staleness_by_detail_text_alone_does_not_excuse_the_row(self):
        key1 = "run-gates|lint-x|stale_hash|src/a.md|1"
        key2 = "run-gates|lint-x|registry_entry_mismatch|src/own.txt|2"
        self.stale_member("m1-detail", key1, "src/a.md")
        rows = self.rows_file("m2.rows.json", {"run-gates/lint-x": {
            "reported": 2, "complete": True,
            "rows": [self.row(key1, stale=True, kind_stale=True, names=["src/a.md"]),
                     self.row(key2, stale=True, grown_stale=False, names=["src/own.txt"])]}})
        current = self.report("m2.json", totals={"run-gates/lint-x": 2},
                              counts={"run-gates|lint-x|stale_hash|src/a.md": 1,
                                      "run-gates|lint-x|registry_entry_mismatch|src/own.txt": 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("a new row is not governance staleness", out)

    def lapsed_case(self, name, error, extra_error=None, stale=(True,)):
        subcheck = "audit-governance/implementation_readiness"
        bucket = f"audit-governance|implementation_readiness|{error}|"
        key = f"{bucket}|28798c5094b8"
        rows = [self.row(key, stale=value) for value in stale]
        counts = {bucket: len(rows)}
        gone = [bucket]
        if extra_error:
            extra_bucket = f"audit-governance|implementation_readiness|{extra_error}|"
            rows.append(self.row(f"{extra_bucket}|aaaaaaaaaaaa", stale=True))
            counts[extra_bucket] = 1
            gone.append(extra_bucket)
        m1 = self.member(f"m1-{name}", head=self.member1, totals={subcheck: len(rows)}, counts=counts,
                         subchecks={subcheck: {"reported": len(rows), "complete": True, "rows": rows}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current_rows = self.rows_file(f"m2-{name}.rows.json", {
            subcheck: {"reported": 0, "complete": True, "rows": []}})
        current = self.report(f"m2-{name}.json", totals={subcheck: 0}, counts={}, gone_ids=gone)
        return current, current_rows, key

    def test_a_lapsed_certificate_row_that_is_gone_or_new_leaves_the_batch_together(self):
        for error in ("event_authority_closure_frozen_pin_stale", "event_authority_closure_token_ledger_stale"):
            with self.subTest(error=error):
                current, rows, _key = self.lapsed_case(error.split("closure_")[-1], error)
                code, out = self.check(current, rows=rows)
                self.assertEqual(code, 0, out)
                self.assertIn("no trigger", out)

    def test_the_same_row_knocks_out_when_the_check_did_not_call_it_stale(self):
        for name, stale in (("wrong", (False,)), ("one-of-two", (True, False))):
            with self.subTest(name=name):
                current, rows, key = self.lapsed_case(name, "event_authority_closure_frozen_pin_stale", stale=stale)
                code, out = self.check(current, rows=rows)
                self.assertEqual(code, 1, out)
                self.assertIn("TRIGGER batch_rows_differ", out)
                self.assertIn(key, out)

    def test_a_key_the_reports_give_no_row_for_does_not_say_that_the_certificate_lapsed(self):
        key = "audit-governance|implementation_readiness|event_authority_closure_frozen_pin_stale||1"
        for rows, expected in ((None, False), ([], False), ([{"stale": True}], True)):
            self.assertEqual(land.says_the_certificate_lapsed(rows, key), expected, rows)

    def test_a_stale_row_of_a_third_error_kind_still_knocks_out(self):
        current, rows, _key = self.lapsed_case(
            "third-kind", "event_authority_closure_token_ledger_stale", "audit_closure_validator_error")
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("audit_closure_validator_error", out)

    def test_a_total_beyond_the_excused_buckets_net_change_knocks_out(self):
        subcheck = "audit-governance/implementation_readiness"
        error = "event_authority_closure_token_ledger_stale"
        bucket = f"audit-governance|implementation_readiness|{error}|"
        key = f"{bucket}|28798c5094b8"
        m1 = self.member("m1-lapsed-total", head=self.member1, totals={subcheck: 0}, counts={},
                         subchecks={subcheck: {"reported": 0, "complete": True, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current_rows = self.rows_file("m2-lapsed-total.rows.json", {
            subcheck: {"reported": 3, "complete": True, "rows": [self.row(key, stale=True)] * 3}})
        current = self.report("m2-lapsed-total.json", totals={subcheck: 3}, counts={bucket: 2})
        code, out = self.check(current, rows=current_rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_buckets_differ", out)
        self.assertIn(bucket, out)

    def test_a_lapsed_certificate_key_counted_twice_prints_twice_before_the_verdict(self):
        subcheck = "audit-governance/implementation_readiness"
        bucket = "audit-governance|implementation_readiness|event_authority_closure_token_ledger_stale|"
        key = f"{bucket}|28798c5094b8"
        m1 = self.member("m1-lapsed-twice", head=self.member1, totals={subcheck: 2}, counts={bucket: 2},
                         subchecks={subcheck: {"reported": 2, "complete": True, "rows": [self.row(key, stale=True)] * 2}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current_rows = self.rows_file("m2-lapsed-twice.rows.json", {
            subcheck: {"reported": 0, "complete": True, "rows": []}})
        current = self.report("m2-lapsed-twice.json", totals={subcheck: 0}, counts={}, gone_ids=[bucket])
        code, out = self.check(current, rows=current_rows)
        self.assertEqual(code, 0, out)
        lines = out.splitlines()
        self.assertEqual(lines.count(f"excused by the lapsed-certificate rule: {key}"), 2, out)
        self.assertTrue(lines[-1].startswith("no trigger: "), lines[-1])
        self.assertEqual(lines[-2], f"excused by the lapsed-certificate rule: {key}", lines[-3:])

    def test_a_refused_batch_prints_the_counts_of_the_excused_rows_then_the_first_difference_last(self):
        subcheck = "audit-governance/implementation_readiness"
        bucket = "audit-governance|implementation_readiness|event_authority_closure_token_ledger_stale|"
        key = f"{bucket}|28798c5094b8"
        third = "audit-governance|implementation_readiness|audit_closure_validator_error|"
        m1 = self.member("m1-lapsed-third", head=self.member1, totals={subcheck: 3}, counts={bucket: 2, third: 1},
                         subchecks={subcheck: {"reported": 3, "complete": True,
                                               "rows": [*[self.row(key, stale=True)] * 2, self.row(f"{third}|aaaaaaaaaaaa")]}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current_rows = self.rows_file("m2-lapsed-third.rows.json", {
            subcheck: {"reported": 0, "complete": True, "rows": []}})
        current = self.report("m2-lapsed-third.json", totals={subcheck: 0}, counts={}, gone_ids=[bucket, third])
        code, out = self.check(current, rows=current_rows)
        self.assertEqual(code, 1, out)
        lines = out.splitlines()
        self.assertEqual(lines.count(f"excused by the lapsed-certificate rule: {key}"), 2, out)
        self.assertEqual(lines[-3], "excused rows: 2 lapsed-certificate", lines[-4:])
        self.assertTrue(lines[-2].startswith("TRIGGER batch_rows_differ: "), lines[-2])
        self.assertIn(third, lines[-2])
        self.assertTrue(lines[-1].startswith("this landing is judged alone"), lines[-1])

    def verify_route(self, receipt, pinned=None, head=None):
        record = json.loads(Path(receipt).read_text(encoding="utf-8"))
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                land.require_verified_batch_member(self.shared, self.base, pinned or self.member1, head or self.head,
                                                   record, land.holder_verdict(self.lock),
                                                   receipt_folder=Path(receipt).parent)
        except land.Refusal as exc:
            return str(exc)
        return None

    def test_lapsed_certificate_bucket_counts_that_trade_places_knock_out(self):
        subcheck = "audit-governance/implementation_readiness"
        token = "audit-governance|implementation_readiness|event_authority_closure_token_ledger_stale|"
        frozen = "audit-governance|implementation_readiness|event_authority_closure_frozen_pin_stale|"
        rows = [self.row(f"{token}|111111111111", stale=True), self.row(f"{frozen}|222222222222", stale=True)]
        m1 = self.member("m1-lapsed-trade", head=self.member1, totals={subcheck: 2}, counts={token: 1, frozen: 1},
                         subchecks={subcheck: {"reported": 2, "complete": True, "rows": rows}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current_rows = self.rows_file("m2-lapsed-trade.rows.json", {
            subcheck: {"reported": 2, "complete": True, "rows": rows}})
        current = self.report("m2-lapsed-trade.json", totals={subcheck: 2}, counts={token: 2}, gone_ids=[frozen])
        receipt = self.current(current, current_rows)
        code, out = self.check(current, rows=current_rows, receipt=receipt)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_buckets_differ", out)
        self.assertIn(token, out)
        self.assertIn(frozen, out)
        refusal = self.verify_route(receipt)
        self.assertIsNotNone(refusal)
        self.assertIn("bucket", refusal)

    def test_a_batch_row_has_a_full_commit(self):
        for commit, known in ((self.member1, True), (self.member1[:12], False), ("HEAD", False)):
            rows, malformed = land.batch_rows({"batch-landing": [f"fix/a {commit} {self.m1}"]})
            self.assertEqual((bool(rows), bool(malformed)), (known, not known), commit)

    def test_a_torn_receipt_of_the_landing_before_is_told_once(self):
        current = self.report("m2.json", totals=self.totals, counts=self.counts)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}"])
        receipt = self.current(current)
        Path(self.m1).write_text("{", encoding="utf-8")
        code, out = self.check(current, receipt=receipt)
        self.assertEqual(code, 1, out)
        for told in (out, self.verify_route(receipt)):
            self.assertEqual(told.count(str(self.m1)), 1, told)

    def test_a_fourth_batch_row_token_is_refused(self):
        current = self.report("m2.json", totals=self.totals, counts=self.counts)
        for token in ("sometimes", "drift-standing"):
            with self.subTest(token=token):
                row = f"fix/a {self.member1} {self.m1} {token}"
                self.holder(start=self.base, rows=[row])
                code, _out = self.check(current)
                self.assertEqual(code, 3)
                self.assertIn("cannot read", self.stderr)
                self.assertIn(row, self.stderr)

    def test_a_member_whose_receipt_records_no_row_report_cannot_batch(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        receipt = self.receipt_without_rows("no-rows.record.json", current, self.head, self.base)
        code, out = self.check(current, receipt=receipt)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_row_report_unreadable", out)
        self.assertIn("does not record", out)

    def test_a_candidate_report_written_for_another_commit_is_refused(self):
        """R3-N2: the candidate's report is held to the receipt's commit and base, as an earlier member's is."""
        report = self.report("m2-other.json", totals=self.totals, counts=self.counts, commit=self.member1)
        rows = self.empty_rows("m2-other.rows.json")
        receipt = self.receipt("m2-other.record.json", report, rows, self.head, self.base)
        code, _out = self.batch_check("--receipt", receipt, "--repo", self.shared,
                                      "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 3)
        self.assertIn("does not bind this report", self.stderr)

    def test_a_report_without_the_comparison_lines_lands_alone(self):
        current = self.report("m2.json")
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        self.assertIn("no batch", out)
        self.assertIn("does not print the subcheck totals and bucket counts", out)

    def test_a_row_that_returns_to_the_batch_starts_fingerprint_is_a_difference(self):
        """A2-3: the bucket's count is 1 -> 1, but the row is not the one the previous member's report holds."""
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        old_key = f"{bucket}|ffffffffffff"
        new_key = f"{bucket}|1630f7fbda6c"
        m1 = self.member("m1-return", head=self.member1, totals={"run-gates/lint-x": 1}, counts={bucket: 1},
                         subchecks={"run-gates/lint-x": {
                             "reported": 1, "complete": True,
                             "rows": [self.row(old_key, names=["src/x.txt"])]}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        rows = self.rows_file("m2.rows.json", {"run-gates/lint-x": {
            "reported": 1, "complete": True, "rows": [self.row(new_key, names=["src/x.txt"])]}})
        current = self.report("m2.json", totals={"run-gates/lint-x": 1}, counts={bucket: 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("is gone here", out)

    def test_a_changed_key_in_a_bucket_of_the_same_size_is_a_difference(self):
        """A2-2: a replaced row leaves the bucket's count unchanged, so only the keys can show it."""
        bucket = "run-gates|validate_audit_closure|audit_closure_validator_error|Plans/registry.jsonl"
        m1 = self.member("m1-keys", head=self.member1, totals={"run-gates/validate_audit_closure": 1},
                         counts={bucket: 1},
                         subchecks={"run-gates/validate_audit_closure": {
                             "reported": 1, "complete": True,
                             "rows": [self.row(f"{bucket}|aaaaaaaaaaaa", names=["Plans/registry.jsonl"])]}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        rows = self.rows_file("m2.rows.json", {"run-gates/validate_audit_closure": {
            "reported": 1, "complete": True,
            "rows": [self.row(f"{bucket}|bbbbbbbbbbbb", names=["Plans/registry.jsonl"])]}})
        current = self.report("m2.json", totals={"run-gates/validate_audit_closure": 1}, counts={bucket: 1})
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)

    def test_gone_ids_that_do_not_add_up_are_a_difference(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts, gone_ids=None)
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        self.assertIn("do not add up", out)

    def test_a_paired_copy_printed_in_full_is_not_growth_from_zero(self):
        """F7: the earlier report left the run-gates copy out because its audit twin judged it; that is not a 0.

        The twin's rows are the comparison, so the copy's own export failing changes nothing: `exports.subchecks`
        records it, and reading it as an unknown count would false-stop every batch that has a healthy pair.
        """
        twin = "audit-governance|validate_audit_closure|audit_closure_validator_error|Plans/x.json"
        totals = {"run-gates/validate_audit_closure": 53, "audit-governance/validate_audit_closure": 53}
        pairs = [("validate_audit_closure", "validate_audit_closure")]
        m1 = self.member("m1-paired", head=self.member1, totals=totals, counts={twin: 1}, pairs=pairs,
                         exports=[export_row("run-gates", "validate_audit_closure", "export_timeout")])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2.json", totals=totals, counts={twin: 1}, pairs=pairs,
                              exports=[export_row("run-gates", "validate_audit_closure", "export_timeout")])
        code, out = self.check(current)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)

    def test_a_pairing_that_differs_between_the_two_reports_is_a_difference(self):
        """Which rows are compared cannot be read when the reports pair different validators."""
        totals = {"run-gates/validate_audit_closure": 53, "audit-governance/validate_audit_closure": 53}
        m1 = self.member("m1-paired", head=self.member1, totals=totals, counts={},
                         pairs=[("validate_audit_closure", "validate_audit_closure")])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2.json", totals=totals, counts={})
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_mapping_unreadable", out)

    def test_a_total_that_falls_with_the_same_rows_is_a_difference(self):
        """R5-B1's replay (2,861 -> 2,859) was a false pass at 3d7d55b5c8: the strict rule refuses any movement, and
        a fall is as much a difference as a rise: two rows the previous member's report holds are gone here."""
        bucket = "run-gates|validate_evidence|missing_ref|Plans/.evidence/e.json"
        m1 = self.member("m1-fall", head=self.member1, totals={"run-gates/validate_evidence": 2861},
                         counts={bucket: 178})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2.json", totals={"run-gates/validate_evidence": 2859}, counts={bucket: 176})
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("is gone here", out)

    def test_a_current_members_failed_export_is_never_read_as_a_known_count(self):
        """R4-B1, the review's repro 1: member 1's export succeeded and lowered the bucket (the real
        validate-evidence replay), member 2's export timed out. Its buckets are absent from the report while the
        total falls, so 178 -> 180 cannot be compared with member 1; alone, after the follow-up baseline records
        that export in full, it exits 2. This must stop, never read the sample as a fall.
        """
        bucket = ("run-gates|validate_evidence|missing_ref|"
                  "Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json")
        m1 = self.member("m1-complete", head=self.member1, totals={"run-gates/validate_evidence": 2861},
                         counts={bucket: 178}, exports=[])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals={"run-gates/validate_evidence": 2859}, counts={},
                                           partial=["validate_evidence"],
                                           exports=[export_row("run-gates", "validate_evidence", "export_timeout")]))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("run-gates/validate_evidence", out)
        self.assertIn("this landing's report", out)

    def test_two_members_compared_by_total_only_after_failed_exports_stop_the_batch(self):
        """R4-B1, the review's repro 2: both members' exports timed out on a subcheck the baseline holds in full.

        Member 1's follow-up baseline records its export in full, so member 2 alone exits 2 on the same rows: two
        totals alone cannot clear what neither member's rows could show.
        """
        totals = {"run-gates/validate_evidence": 2861}
        m1 = self.member("m1-sample", head=self.member1, totals=totals, counts={}, partial=["validate_evidence"],
                         exports=[export_row("run-gates", "validate_evidence", "export_timeout")])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals={"run-gates/validate_evidence": 2859}, counts={},
                                           partial=["validate_evidence"],
                                           exports=[export_row("run-gates", "validate_evidence", "export_timeout")]))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("run-gates/validate_evidence's export did not complete in this landing's report", out)

    def test_a_permanent_sample_in_every_member_is_compared_by_its_total(self):
        """The one exception to R4-B1's rule: a subcheck no export can complete (it writes none) has no row set
        anywhere, so its printed total is the whole comparison, as in the landing check: batches stay possible."""
        totals = {"run-gates/lint-x": 4}
        m1 = self.member("m1-permanent", head=self.member1, totals=totals, counts={}, partial=["lint-x"],
                         exports=[export_row("run-gates", "lint-x", "no_export")])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals=totals, counts={}, partial=["lint-x"],
                                           exports=[export_row("run-gates", "lint-x", "no_export")]))
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)
        self.assertIn("[total] run-gates/lint-x  4", out)

    def test_a_sample_with_no_export_evidence_is_unknown(self):
        """A2-1: a subcheck compared by its total only with no export row is not a permanent sample: nothing said
        why its export is missing, and an ambiguous sample is judged alone, never cleared by its total."""
        totals = {"run-gates/lint-x": 4}
        m1 = self.member("m1-baseline-sample", head=self.member1, totals=totals, counts={}, partial=["lint-x"],
                         exports=[])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals=totals, counts={}, partial=["lint-x"], exports=[]))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("no producer named a validator", out)

    def test_an_ambiguous_no_export_is_not_a_permanent_sample(self):
        """A2-1's induced case: `case=no_export` with `command=null` is the producer failing to read the mapping,
        so two reports that agree only in totals must not clear the batch."""
        totals = {"run-gates/validate_evidence": 2861}
        row = {"check": "run-gates", "subcheck": "validate_evidence", "command": None, "reported": 2861,
               "sampled": 100, "keyed": False, "case": "no_export",
               "reason": "what it runs could not be read", "exported": None}
        m1 = self.member("m1-ambiguous", head=self.member1, totals=totals, counts={},
                         partial=["validate_evidence"], exports=[row])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals=totals, counts={}, partial=["validate_evidence"],
                                           exports=[row]))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("no producer named a validator", out)

    def test_an_unaudited_command_at_an_unchanged_total_stops_the_batch(self):
        """R7-B2: the review's repro — a validator added to the aggregates before it is read for its export.

        The producer writes `case=no_export` and names the command, but does not list it in `no_complete_export`.
        Two reports agreeing only in the total must not clear: the sample is unaudited, so its counts are unknown.
        """
        totals = {"run-gates/validate_new_gate": 120}
        row = export_row("run-gates", "validate_new_gate", "no_export")
        row["command"] = "validate-new-gate"
        m1 = self.member("m1-unaudited", head=self.member1, totals=totals, counts={}, partial=["validate_new_gate"],
                         exports=[row], samplers={})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals=totals, counts={}, partial=["validate_new_gate"],
                                           exports=[dict(row)], samplers={}))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_counts_unknown", out)
        self.assertIn("no producer named a validator", out)

    def test_a_sample_in_the_previous_report_makes_this_reports_buckets_unknown(self):
        """R3-B1: member 1's validate-evidence export timed out (compared by total only), so member 2's buckets are
        unknown against it even though its total fell: the real 0a3c65cab2 -> 87cd6daac0 replay exits 2 alone."""
        bucket = "run-gates|validate_evidence|missing_ref|Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
        audit = "audit-governance|evidence|missing_ref|Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
        later = {"run-gates/validate_evidence": 2859, "audit-governance/evidence": 2859}
        m1 = self.member("m1-sample", head=self.member1, totals={"run-gates/validate_evidence": 2861,
                                                                 "audit-governance/evidence": 2861},
                         counts={}, partial=["validate_evidence", "audit-governance/evidence"])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals=later, counts={bucket: 180, audit: 180}))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_status_differs", out)
        self.assertIn("and only a sample in the previous member's report", out)

    def test_a_gone_bucket_is_not_skipped_when_this_report_is_a_sample(self):
        """R3-B1: member 1 said the bucket was gone; member 2's export fell back to a sample, so whether it returned
        cannot be told, and the batch stops. `partial` is never the paired twin's "not printed".

        R4-B1: the counts rule now runs first, so this stops as `batch_counts_unknown` — member 2 printed only a
        total while member 1 printed the subcheck in full — rather than at the gone-bucket comparison below it.
        """
        bucket = "run-gates|validate_evidence|missing_ref|Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
        m1 = self.member("m1-gone", head=self.member1, totals={"run-gates/validate_evidence": 2683}, counts={},
                         gone_ids=[bucket])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        code, out = self.check(self.report("m2.json", totals={"run-gates/validate_evidence": 2663}, counts={},
                                           partial=["validate_evidence"]))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_status_differs", out)
        self.assertIn("only a sample in this landing's report", out)

    def test_a_landing_check_that_cannot_batch_lands_alone_or_closes(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        code, out = self.check(current, source=False)
        self.assertEqual(code, 1, out)
        self.assertIn("judged alone", out)
        self.set_main(self.base)
        self.holder(start=self.base)
        code, out = self.check(current, source=False)
        self.assertEqual(code, 1, out)
        self.assertIn("land it alone", out)

    def test_the_landing_checks_own_exit_decides_when_it_is_not_zero_or_one(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        for exit_code in (2, 3):
            with self.subTest(exit_code=exit_code):
                code, out = self.check(current, code=exit_code)
                self.assertEqual(code, 1, out)
                self.assertIn(f"the landing check exited {exit_code}", out)

    def test_the_base_must_be_a_full_sha(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        code, _out = self.check(current, base="origin/main")
        self.assertEqual(code, 3)

    def test_no_open_batch_is_refused(self):
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        code, _out = self.check(current, lock=self.root / "free-lock")
        self.assertEqual(code, 3)
        self.assertIn("no batch is open", self.stderr)

    def test_a_holder_being_rewritten_is_refused_not_read_as_no_batch(self):
        """R7: a renewal truncates holder.txt for an instant; an empty file must refuse, never read as no batch."""
        held = self.holder()
        (held / "holder.txt").write_text("", encoding="utf-8")
        code, _out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 3)
        self.assertIn("being written or is broken", self.stderr)

    def test_the_base_must_be_the_open_batch(self):
        self.holder(start=self.member1, rows=[])
        current = self.report("m2.json", totals={"run-gates/lint-x": 2}, counts=self.counts)
        code, _out = self.check(current)
        self.assertEqual(code, 3)

    def test_two_batch_first_push_lines_refuse_the_member(self):
        """OPUS N3: the first line winning is a way past the two hours; two lines are refused, never read."""
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {self.m1}"], first_push=land.iso())
        path = self.lock / "held" / "holder.txt"
        path.write_text(path.read_text(encoding="utf-8") + "batch-first-push: 2020-01-01T00:00:00Z\n",
                        encoding="utf-8")
        code, _out = self.check(self.report("m2.json", totals=self.totals, counts=self.counts))
        self.assertEqual(code, 3)
        self.assertIn("two batch-first-push lines", self.stderr)

    def test_the_check_source_defaults_to_the_script_at_the_members_commit(self):
        current = self.report("m2.json", totals=self.totals, counts=self.counts)
        code, out = self.check(current, source=None)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)

    def copy_archived_pair(self, prev_name, curr_name, own_paths, fallback_prev, fallback_curr):
        archive = Path("/mnt/Cursor/PuppetMaster-Evidence/scratch/landing-remote")
        prev_dir, curr_dir = archive / prev_name, archive / curr_name
        if (prev_dir / "landing-check.json").is_file() and (curr_dir / "landing-check.json").is_file():
            prev_rep = json.loads((prev_dir / "landing-check.json").read_text(encoding="utf-8"))
            curr_rep = json.loads((curr_dir / "landing-check.json").read_text(encoding="utf-8"))
            prev_rows = json.loads((prev_dir / "rows.json").read_text(encoding="utf-8"))
            curr_rows = json.loads((curr_dir / "rows.json").read_text(encoding="utf-8"))
            paths = list(own_paths) if own_paths is not None else list(curr_rep.get("branch_paths") or [])
        else:
            prev_rep, prev_rows = fallback_prev
            curr_rep, curr_rows = fallback_curr
            paths = list(own_paths or ())
        self.git(self.shared, "reset", "--hard", self.member1)
        for rel in paths:
            if rel != "scripts/pm-landing-check.py":
                self.put(rel, "changed\n")
        head = self.commit("archived member 2")
        prev_rep["commit"], prev_rep["base"] = self.member1, self.base
        curr_rep["commit"], curr_rep["base"] = head, self.base
        prev_rows["base"], curr_rows["base"] = self.base, self.base
        prev_report_path = self.report_file(f"{prev_name}.json", json.dumps(prev_rep))
        prev_rows_path = self.report_file(f"{prev_name}.rows.json", json.dumps(prev_rows))
        prev_receipt = self.receipt(f"{prev_name}.record.json", prev_report_path, prev_rows_path,
                                    self.member1, self.base, code=1)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {prev_receipt}"])
        curr_report_path = self.report_file(f"{curr_name}.json", json.dumps(curr_rep))
        curr_rows_path = self.report_file(f"{curr_name}.rows.json", json.dumps(curr_rows))
        curr_receipt = self.receipt(f"{curr_name}.record.json", curr_report_path, curr_rows_path,
                                    head, self.base, code=1)
        return self.batch_check("--receipt", curr_receipt, "--repo", self.shared,
                                "--check-source", self.source_file(), "--lock-dir", self.lock)

    def build_archived_pair_with_bound_exports(self, prev_name, curr_name, own_paths, fixture_key,
                                               solo_name=None, verifiable_edges=True, certificate_lapsed=False):
        archive = Path("/mnt/Cursor/PuppetMaster-Evidence/scratch/landing-remote")
        prev_dir, curr_dir = archive / prev_name, archive / curr_name
        if not ((prev_dir / "landing-check.json").is_file() and (curr_dir / "landing-check.json").is_file()
                and (prev_dir / "subchecks/exports").is_dir() and (curr_dir / "subchecks/exports").is_dir()):
            self.skipTest("archived landing-remote pair is not mounted")
        prev_rep = json.loads((prev_dir / "landing-check.json").read_text(encoding="utf-8"))
        curr_rep = json.loads((curr_dir / "landing-check.json").read_text(encoding="utf-8"))
        prev_rows = json.loads((prev_dir / "rows.json").read_text(encoding="utf-8"))
        curr_rows = json.loads((curr_dir / "rows.json").read_text(encoding="utf-8"))
        if own_paths is not None:
            paths = list(own_paths)
        elif solo_name and (archive / solo_name / "landing-check.json").is_file():
            paths = list(json.loads((archive / solo_name / "landing-check.json").read_text(encoding="utf-8")).get("branch_paths") or [])
        else:
            paths = list(curr_rep.get("branch_paths") or [])
        wanted = ("validate-audit-closure.json", "validate-plan-migration.json")
        exports_prev = {name: json.loads((prev_dir / "subchecks/exports" / name).read_text(encoding="utf-8"))
                        for name in wanted if (prev_dir / "subchecks/exports" / name).is_file()}
        exports_curr = {name: json.loads((curr_dir / "subchecks/exports" / name).read_text(encoding="utf-8"))
                        for name in wanted if (curr_dir / "subchecks/exports" / name).is_file()}
        fixture = json.loads((Path(__file__).parent / "fixtures/pm-land-batch-classes.json").read_text(encoding="utf-8"))[fixture_key]
        self.git(self.shared, "reset", "--hard", self.member1)
        outer_head = None
        outer = Path(__file__).resolve().parents[1]
        try:
            git_dir = subprocess.run(["git", "-C", str(outer), "rev-parse", "--git-common-dir"],
                                     capture_output=True, text=True, check=True).stdout.strip()
            objects = (outer / git_dir).resolve() / "objects"
            if objects.is_dir():
                info = self.shared / ".git" / "objects" / "info"
                info.mkdir(parents=True, exist_ok=True)
                (info / "alternates").write_text(str(objects) + "\n", encoding="utf-8")
                outer_head = subprocess.run(["git", "-C", str(outer), "rev-parse", "--verify", "HEAD^{commit}"],
                                            capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            pass
        registry_rows = {}
        for piece in fixture["added"]:
            for row in [piece.get("predecessor_row"), *(piece.get("member_chain") or [])]:
                if row:
                    copied = dict(row)
                    line = copied.pop("_line", None)
                    if line:
                        registry_rows[line] = copied
        for row in fixture.get("aggregate_rows") or []:
            copied = dict(row)
            registry_rows.setdefault(copied.pop("_line"), copied)
        raw_lines = {int(line): text for line, text in (fixture.get("raw_registry_lines") or {}).items()}
        anchored_history = False
        if verifiable_edges and (fixture.get("reaudit_records") or {}):
            prefetched = set()
            for texts in (fixture.get("reaudit_records") or {}).values():
                for text in texts:
                    try:
                        record = json.loads(text)
                    except ValueError:
                        continue
                    recheck = record.get("recheck_commit") if isinstance(record, dict) else None
                    dependencies = record.get("dependencies") if isinstance(record, dict) else None
                    if not isinstance(recheck, str) or not isinstance(dependencies, list):
                        continue
                    for ref in dependencies:
                        if not isinstance(ref, str):
                            continue
                        path = ref.split("#", 1)[0]
                        key = (recheck, path)
                        if key not in prefetched:
                            subprocess.run(["git", "-C", str(outer), "cat-file", "blob", f"{recheck}:{path}"],
                                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                            prefetched.add(key)
            for record_ref, texts in (fixture.get("reaudit_records") or {}).items():
                committed = None
                if outer_head:
                    blob = subprocess.run(["git", "-C", str(outer), "cat-file", "blob", f"{outer_head}:{record_ref}"],
                                          capture_output=True, check=False)
                    if blob.returncode == 0:
                        committed = blob.stdout
                if committed is not None:
                    target = self.shared / record_ref
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(committed)
                    anchored_history = True
                else:
                    self.put(record_ref, "".join(text + "\n" for text in texts))
        width = max(registry_rows, default=0)
        registry = "".join((raw_lines[line] if line in raw_lines
                            else json.dumps(registry_rows.get(line), separators=(",", ":")) if line in registry_rows
                            else "") + "\n"
                           for line in range(1, width + 1))
        self.put(land.CLOSURE_REGISTRY, registry)
        self.put(land.PNC019_RECEIPT, json.dumps({"source_hashes": fixture["pnc_source_hashes"]}) + "\n")
        run = fixture["current_run"]
        self.put(land.CURRENT_RUN_POINTER, json.dumps({"run_id": run, "run_path": f"Plans/.plan_migration/{run}"}) + "\n")
        self.put(f"Plans/.plan_migration/{run}/inventory.json",
                 json.dumps({"docs": [{"path": path} for path in fixture["inventory_docs"]]}) + "\n")
        if anchored_history and outer_head:
            self.git(self.shared, "add", "-A")
            tree = self.git(self.shared, "write-tree").strip()
            self.base = self.git(self.shared, "commit-tree", tree, "-p", outer_head,
                                 "-m", "archived batch-start state").strip()
            self.git(self.shared, "reset", "--soft", self.base)
        else:
            self.base = self.commit("archived batch-start state")
        predecessor = self.commit("archived predecessor state")
        self.set_main(predecessor)
        for rel in paths:
            if rel != "scripts/pm-landing-check.py":
                self.put(rel, "changed\n")
        head = self.commit("archived member 2")
        prev_rep["commit"], prev_rep["base"] = predecessor, self.base
        curr_rep["commit"], curr_rep["base"] = head, self.base
        prev_rows["base"], curr_rows["base"] = self.base, self.base
        if certificate_lapsed:
            for entry in (*prev_rows["subchecks"].values(), *curr_rows["subchecks"].values()):
                for row in entry.get("rows") or []:
                    if land.error_of_bucket(land.bucket_of_key(row["key"])) in land.LAPSED_CERTIFICATE_ERRORS:
                        row["stale"] = True
        prev_report_path = self.report_file(f"{prev_name}.bound.json", json.dumps(prev_rep))
        prev_rows_path = self.report_file(f"{prev_name}.bound.rows.json", json.dumps(prev_rows))
        prev_receipt = self.receipt(f"{prev_name}.bound.record.json", prev_report_path, prev_rows_path,
                                    predecessor, self.base, code=1, export_docs=exports_prev)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {prev_receipt}"])
        curr_report_path = self.report_file(f"{curr_name}.bound.json", json.dumps(curr_rep))
        curr_rows_path = self.report_file(f"{curr_name}.bound.rows.json", json.dumps(curr_rows))
        curr_receipt = self.receipt(f"{curr_name}.bound.record.json", curr_report_path, curr_rows_path,
                                    head, self.base, code=1, export_docs=exports_curr)
        return curr_receipt

    def run_bound_pair_check(self, curr_receipt):
        return self.batch_check("--receipt", curr_receipt, "--repo", self.shared,
                                "--check-source", self.source_file(), "--lock-dir", self.lock)

    def test_dec3_wizard_gaps_real_pair_lists_token_ledger_and_historical_successor(self):
        own_paths = (
            "Plans/PRD_Builder.md",
            "Plans/Planning_Ledger_System.md",
            "Plans/Planning_Wizard.md",
            "Plans/_shards/prd_planning_runtime_contracts/00-index.md",
            "Plans/_shards/prd_planning_runtime_contracts/001-lines-1-200.md",
            "Plans/_shards/prd_planning_runtime_contracts/002-lines-201-238.md",
            "Plans/_shards/prd_planning_runtime_contracts/manifest.json",
            "Plans/interview-subagent-integration.md",
            "Plans/plans_to_code_handoff.schema.json",
            "Plans/prd_planning_runtime_contracts.json",
        )
        token_b = "audit-governance|implementation_readiness|event_authority_closure_token_ledger_stale|"
        hist_b = ("audit-governance|plan_migration|historical_successor_terminal_current_snapshot_invalid|"
                  "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json")
        rg_token_b = "run-gates|validate_implementation_readiness|event_authority_closure_token_ledger_stale|"
        rg_hist_b = ("run-gates|validate_plan_migration|historical_successor_terminal_current_snapshot_invalid|"
                     "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json")
        totals = {
            "audit-governance/implementation_readiness": 1,
            "audit-governance/plan_migration": 1,
            "run-gates/validate_implementation_readiness": 1,
            "run-gates/validate_plan_migration": 1,
        }
        counts = {token_b: 1, hist_b: 1, rg_token_b: 1, rg_hist_b: 1}
        fallback_prev = (
            json.loads(json_report(totals=totals, counts=counts)),
            {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {
                "audit-governance/implementation_readiness": {"reported": 1, "complete": True,
                                                              "rows": [self.row(f"{token_b}|28798c5094b8")]},
                "audit-governance/plan_migration": {"reported": 1, "complete": True,
                                                    "rows": [self.row(f"{hist_b}|01944e033f73")]},
                "run-gates/validate_implementation_readiness": {"reported": 1, "complete": True,
                                                                "rows": [self.row(f"{rg_token_b}|28798c5094b8")]},
                "run-gates/validate_plan_migration": {"reported": 1, "complete": True,
                                                      "rows": [self.row(f"{rg_hist_b}|01944e033f73")]},
            }},
        )
        fallback_curr = (
            json.loads(json_report(totals=totals, counts=counts)),
            {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {
                "audit-governance/implementation_readiness": {"reported": 1, "complete": True,
                                                              "rows": [self.row(f"{token_b}|8a3a81287514")]},
                "audit-governance/plan_migration": {"reported": 1, "complete": True,
                                                    "rows": [self.row(f"{hist_b}|1c53dcb22927")]},
                "run-gates/validate_implementation_readiness": {"reported": 1, "complete": True,
                                                                "rows": [self.row(f"{rg_token_b}|8a3a81287514")]},
                "run-gates/validate_plan_migration": {"reported": 1, "complete": True,
                                                      "rows": [self.row(f"{rg_hist_b}|1c53dcb22927")]},
            }},
        )
        code, out = self.copy_archived_pair(
            "plans-c-census-on-2b105e4b-bc7cb1e4a51e-62254f21faac",
            "plans-wizard-gaps-464c1f9a-24d5730986b7-f2b9239942aa",
            own_paths, fallback_prev, fallback_curr,
        )
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 8, out)
        self.assertIn("8 differences; the first decides", out)
        self.assertIn(f"{token_b}|28798c5094b8", trigger_lines[0])
        self.assertIn("event_authority_closure_token_ledger_stale", out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)
        self.assertIn(f"{hist_b}|01944e033f73", trigger_lines[2])
        self.assertIn(f"{rg_hist_b}|1c53dcb22927", trigger_lines[7])

    def test_dec3_wizard_gaps_real_pair_stays_with_bound_exports_and_a_lapsed_certificate(self):
        own_paths = (
            "Plans/PRD_Builder.md",
            "Plans/Planning_Ledger_System.md",
            "Plans/Planning_Wizard.md",
            "Plans/_shards/prd_planning_runtime_contracts/00-index.md",
            "Plans/_shards/prd_planning_runtime_contracts/001-lines-1-200.md",
            "Plans/_shards/prd_planning_runtime_contracts/002-lines-201-238.md",
            "Plans/_shards/prd_planning_runtime_contracts/manifest.json",
            "Plans/interview-subagent-integration.md",
            "Plans/plans_to_code_handoff.schema.json",
            "Plans/prd_planning_runtime_contracts.json",
        )
        build = lambda lapsed: self.build_archived_pair_with_bound_exports(
            "plans-c-census-on-2b105e4b-bc7cb1e4a51e-62254f21faac",
            "plans-wizard-gaps-464c1f9a-24d5730986b7-f2b9239942aa",
            own_paths, "wizard_gaps", certificate_lapsed=lapsed)
        code, out = self.run_bound_pair_check(build(True))
        self.assertEqual(code, 1, out)
        self.assertNotIn("TRIGGER ", out)
        self.assertIn("no trigger", out)
        self.assertIn("excused by the snapshot-lag rule", out)
        self.assertIn("excused by the lapsed-certificate rule", out)
        self.assertIn("excused by the own-file staleness, lapsed-certificate and snapshot-lag rules, so this landing may "
                      "stay.", out)
        code, out = self.run_bound_pair_check(build(False))
        triggers = [line for line in out.splitlines() if line.startswith("TRIGGER ")]
        self.assertEqual(code, 1, out)
        self.assertTrue(triggers, out)
        self.assertIn("excused by the snapshot-lag rule", out)
        self.assertTrue(all("event_authority_closure_token_ledger_stale" in line
                            or "event_authority_closure_frozen_pin_stale" in line for line in triggers), out)

    def test_dec3_c_census_real_pair_lists_all_thirteen_differences(self):
        closure_b = ("audit-governance|audit_closure|audit_closure_reopened_rows_present|"
                     "Plans/.audits/_semantic_closure_registry.jsonl")
        token_b = "audit-governance|implementation_readiness|event_authority_closure_token_ledger_stale|"
        hist_b = ("audit-governance|plan_migration|historical_successor_terminal_current_snapshot_invalid|"
                  "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json")
        pilot_b = ("plan-migration-validate||current_snapshot_pilot_report_json_exact_mismatch|"
                   "Plans/.plan_migration/pds-20261203-004-current-planunit-snapshot/pilot_report.json")
        rg_closure_b = ("run-gates|validate_audit_closure|audit_closure_reopened_rows_present|"
                        "Plans/.audits/_semantic_closure_registry.jsonl")
        rg_token_b = "run-gates|validate_implementation_readiness|event_authority_closure_token_ledger_stale|"
        rg_hist_b = ("run-gates|validate_plan_migration|historical_successor_terminal_current_snapshot_invalid|"
                     "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json")
        prev_totals = {
            "audit-governance/audit_closure": 1,
            "audit-governance/implementation_readiness": 1,
            "audit-governance/plan_migration": 1,
            "plan-migration-validate/-": 0,
            "run-gates/validate_audit_closure": 1,
            "run-gates/validate_implementation_readiness": 1,
            "run-gates/validate_plan_migration": 1,
        }
        curr_totals = dict(prev_totals, **{"plan-migration-validate/-": 1})
        prev_counts = {closure_b: 1, token_b: 1, hist_b: 1, rg_closure_b: 1, rg_token_b: 1, rg_hist_b: 1}
        curr_counts = dict(prev_counts, **{pilot_b: 1})
        fallback_prev = (
            json.loads(json_report(totals=prev_totals, counts=prev_counts)),
            {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {
                "audit-governance/audit_closure": {"reported": 1, "complete": True,
                                                   "rows": [self.row(f"{closure_b}|23f92541a247")]},
                "audit-governance/implementation_readiness": {"reported": 1, "complete": True,
                                                              "rows": [self.row(f"{token_b}|549a460308e9")]},
                "audit-governance/plan_migration": {"reported": 1, "complete": True,
                                                    "rows": [self.row(f"{hist_b}|b722ba91384c")]},
                "plan-migration-validate/-": {"reported": 0, "complete": True, "rows": []},
                "run-gates/validate_audit_closure": {"reported": 1, "complete": True,
                                                     "rows": [self.row(f"{rg_closure_b}|23f92541a247")]},
                "run-gates/validate_implementation_readiness": {"reported": 1, "complete": True,
                                                                "rows": [self.row(f"{rg_token_b}|549a460308e9")]},
                "run-gates/validate_plan_migration": {"reported": 1, "complete": True,
                                                      "rows": [self.row(f"{rg_hist_b}|b722ba91384c")]},
            }},
        )
        fallback_curr = (
            json.loads(json_report(totals=curr_totals, counts=curr_counts)),
            {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {
                "audit-governance/audit_closure": {"reported": 1, "complete": True,
                                                   "rows": [self.row(f"{closure_b}|d1acfbcf3cd8")]},
                "audit-governance/implementation_readiness": {"reported": 1, "complete": True,
                                                              "rows": [self.row(f"{token_b}|28798c5094b8")]},
                "audit-governance/plan_migration": {"reported": 1, "complete": True,
                                                    "rows": [self.row(f"{hist_b}|385c07926be3")]},
                "plan-migration-validate/-": {"reported": 1, "complete": True,
                                              "rows": [self.row(f"{pilot_b}|-")]},
                "run-gates/validate_audit_closure": {"reported": 1, "complete": True,
                                                     "rows": [self.row(f"{rg_closure_b}|d1acfbcf3cd8")]},
                "run-gates/validate_implementation_readiness": {"reported": 1, "complete": True,
                                                                "rows": [self.row(f"{rg_token_b}|28798c5094b8")]},
                "run-gates/validate_plan_migration": {"reported": 1, "complete": True,
                                                      "rows": [self.row(f"{rg_hist_b}|385c07926be3")]},
            }},
        )
        code, out = self.copy_archived_pair(
            "plans-ea-census-a-ab238e76-d782a9a06755-c9b3ef335a77",
            "plans-c-census-on-2b105e4b-b06a295182fd-cd7ed8ed66ce",
            None, fallback_prev, fallback_curr,
        )
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 13, out)
        self.assertIn("13 differences; the first decides", out)
        self.assertIn("audit_closure_reopened_rows_present", trigger_lines[0])
        self.assertIn("event_authority_closure_token_ledger_stale", out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)
        self.assertIn("current_snapshot_pilot_report_json_exact_mismatch", out)

    def test_dec3_c_census_real_pair_stays_with_bound_exports_and_a_lapsed_certificate(self):
        build = lambda lapsed: self.build_archived_pair_with_bound_exports(
            "plans-ea-census-a-ab238e76-d782a9a06755-c9b3ef335a77",
            "plans-c-census-on-2b105e4b-b06a295182fd-cd7ed8ed66ce",
            None, "c_census", solo_name="plans-c-census-on-2b105e4b-bc7cb1e4a51e-62254f21faac",
            certificate_lapsed=lapsed)
        code, out = self.run_bound_pair_check(build(True))
        self.assertEqual(code, 1, out)
        self.assertNotIn("TRIGGER ", out)
        self.assertIn("no trigger", out)
        self.assertIn("excused by the reopened closure-row rule (5 PNC-019, 7 own-edit staleness)", out)
        self.assertIn("excused by the snapshot-lag rule", out)
        self.assertIn("excused by the lapsed-certificate rule", out)
        self.assertIn("excused by the own-file staleness, lapsed-certificate, reopened closure-row and snapshot-lag rules, "
                      "so this landing may stay.", out)
        code, out = self.run_bound_pair_check(build(False))
        triggers = [line for line in out.splitlines() if line.startswith("TRIGGER ")]
        self.assertEqual(code, 1, out)
        self.assertTrue(triggers, out)
        self.assertIn("excused by the reopened closure-row rule (5 PNC-019, 7 own-edit staleness)", out)
        self.assertIn("excused by the snapshot-lag rule", out)
        self.assertTrue(all("event_authority_closure_token_ledger_stale" in line
                            or "event_authority_closure_frozen_pin_stale" in line for line in triggers), out)

    def test_dec3_c_census_real_pair_without_its_reaudit_records_knocks_out_on_its_successor_traced_rows(self):
        curr_receipt = self.build_archived_pair_with_bound_exports(
            "plans-ea-census-a-ab238e76-d782a9a06755-c9b3ef335a77",
            "plans-c-census-on-2b105e4b-b06a295182fd-cd7ed8ed66ce",
            None, "c_census", solo_name="plans-c-census-on-2b105e4b-bc7cb1e4a51e-62254f21faac",
            verifiable_edges=False, certificate_lapsed=True)
        code, out = self.run_bound_pair_check(curr_receipt)
        triggers = [line for line in out.splitlines() if line.startswith("TRIGGER ")]
        self.assertEqual(code, 1, out)
        self.assertTrue(triggers, out)
        self.assertTrue(all("a closure row already reopened at the batch-start is stale on no file this landing touched"
                            in line for line in triggers), triggers)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertNotIn("no trigger", out)

    def test_three_differences_print_in_report_order_with_first_deciding(self):
        bucket_a = "run-gates|a-rows|missing_ref|src/a.txt"
        bucket_b = "run-gates|b-buckets|missing_ref|src/b.txt"
        old_totals = {"run-gates/a-rows": 1, "run-gates/b-buckets": 1, "run-gates/c-permanent": 4}
        new_totals = {"run-gates/a-rows": 2, "run-gates/b-buckets": 1, "run-gates/c-permanent": 5}
        exp = [export_row("run-gates", "c-permanent", "no_export")]
        subchecks_old = {
            "run-gates/a-rows": {"reported": 1, "complete": True, "rows": [self.row(f"{bucket_a}|111111111111")]},
            "run-gates/b-buckets": {"reported": 1, "complete": True, "rows": [self.row(f"{bucket_b}|222222222222")]},
            "run-gates/c-permanent": {"reported": 4, "complete": False, "rows": []},
        }
        subchecks_new = {
            "run-gates/a-rows": {"reported": 2, "complete": True,
                                 "rows": [self.row(f"{bucket_a}|111111111111"), self.row(f"{bucket_a}|333333333333")]},
            "run-gates/b-buckets": {"reported": 1, "complete": True, "rows": [self.row(f"{bucket_b}|222222222222")]},
            "run-gates/c-permanent": {"reported": 5, "complete": False, "rows": []},
        }
        m1 = self.member("m1-three", head=self.member1, totals=old_totals, counts={bucket_a: 1, bucket_b: 1},
                         partial=["c-permanent"], exports=exp, subchecks=subchecks_old)
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2-three.json", totals=new_totals, counts={bucket_a: 2, bucket_b: 2},
                              partial=["c-permanent"], exports=exp)
        rows = self.rows_file("m2-three.rows.json", subchecks_new)
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        lines = out.splitlines()
        triggers = self.triggers_in_report_order(out)
        self.assertEqual(len(triggers), 3, lines)
        self.assertTrue(triggers[0].startswith("TRIGGER batch_rows_differ: "), triggers[0])
        self.assertIn(f"{bucket_a}|333333333333", triggers[0])
        header = lines.index("3 differences; the first decides")
        self.assertEqual(lines[header + 1], triggers[1])
        self.assertTrue(triggers[1].startswith("TRIGGER batch_buckets_differ: "), triggers[1])
        self.assertIn(bucket_b, triggers[1])
        self.assertEqual(lines[header + 2], triggers[2])
        self.assertTrue(triggers[2].startswith("TRIGGER batch_totals_differ: "), triggers[2])
        self.assertIn("run-gates/c-permanent", triggers[2])
        self.assertEqual(lines[header + 3], "excused rows: none")
        prev_doc = land.batch_report(Path(json.loads(Path(m1).read_text(encoding="utf-8"))["report"]).read_text(encoding="utf-8"))
        curr_doc = land.batch_report(current.read_text(encoding="utf-8"))
        prev_rows = json.loads(Path(json.loads(Path(m1).read_text(encoding="utf-8"))["row_report"]).read_text(encoding="utf-8"))
        curr_rows = json.loads(rows.read_text(encoding="utf-8"))
        self.assertEqual(land.strict_difference(curr_doc, curr_rows, prev_doc, prev_rows, ("src/own.txt",), 2)[0],
                         "batch_rows_differ")
        self.assertEqual([item[0] for item in land.strict_differences(curr_doc, curr_rows, prev_doc, prev_rows, ("src/own.txt",), 2)],
                         ["batch_rows_differ", "batch_buckets_differ", "batch_totals_differ"])

    def test_guard_differences_stop_whole_comparison_and_print_alone(self):
        bucket = "run-gates|z-extra|missing_ref|src/z.txt"
        totals = {"run-gates/validate_audit_closure": 1, "audit-governance/validate_audit_closure": 1,
                  "run-gates/z-extra": 1}
        m1 = self.member("m1-guard", head=self.member1, totals=totals, counts={bucket: 1},
                         pairs=[("validate_audit_closure", "validate_audit_closure")])
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2-guard.json",
                              totals={"run-gates/validate_audit_closure": 1,
                                      "audit-governance/validate_audit_closure": 1,
                                      "run-gates/z-extra": 2},
                              counts={bucket: 2})
        code, out = self.check(current)
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 1, out)
        self.assertTrue(trigger_lines[0].startswith("TRIGGER batch_mapping_unreadable: "))
        self.assertNotIn("differences; the first decides", out)
        self.assertNotIn("z-extra", trigger_lines[0])
        prev_doc = land.batch_report(Path(json.loads(Path(m1).read_text(encoding="utf-8"))["report"]).read_text(encoding="utf-8"))
        curr_doc = land.batch_report(current.read_text(encoding="utf-8"))
        self.assertEqual(len(land.strict_differences(curr_doc, None, prev_doc, None, (), 2)), 1)

        unread = self.report("m2-unread.json", totals={"run-gates/z-extra": 2}, counts={bucket: 2}, gone_ids=None)
        code, out = self.check(unread)
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 1, out)
        self.assertTrue(trigger_lines[0].startswith("TRIGGER batch_counts_unknown: "))
        self.assertNotIn("differences; the first decides", out)

    def test_per_subcheck_stop_ends_that_subcheck_and_continues_to_later_subchecks(self):
        bucket_a = "run-gates|a-corrupt|missing_ref|src/a.txt"
        bucket_b = "run-gates|b-later|missing_ref|src/b.txt"
        m1 = self.member(
            "m1-stop", head=self.member1,
            totals={"run-gates/a-corrupt": 1, "run-gates/b-later": 1},
            counts={bucket_a: 1, bucket_b: 1},
            subchecks={
                "run-gates/a-corrupt": {"reported": 1, "complete": True, "rows": [self.row(f"{bucket_a}|111111111111")]},
                "run-gates/b-later": {"reported": 1, "complete": True, "rows": [self.row(f"{bucket_b}|222222222222")]},
            },
        )
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report("m2-stop.json", totals={"run-gates/a-corrupt": 2, "run-gates/b-later": 2},
                              counts={bucket_a: 2, bucket_b: 2})
        rows = self.rows_file("m2-stop.rows.json", {
            "run-gates/a-corrupt": {"reported": 2, "complete": True, "rows": [self.row(f"{bucket_a}|111111111111")]},
            "run-gates/b-later": {"reported": 2, "complete": True,
                                  "rows": [self.row(f"{bucket_b}|222222222222"), self.row(f"{bucket_b}|333333333333")]},
        })
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 2, out)
        self.assertIn("2 differences; the first decides", out)
        self.assertTrue(trigger_lines[0].startswith("TRIGGER batch_counts_unknown: "))
        self.assertIn("run-gates/a-corrupt's row report does not add up", trigger_lines[0])
        self.assertTrue(trigger_lines[1].startswith("TRIGGER batch_rows_differ: "))
        self.assertIn(f"{bucket_b}|333333333333", trigger_lines[1])

    def test_more_than_fifty_differences_caps_output_and_prints_remaining_count(self):
        bucket = "run-gates|lint-x|missing_ref|src/x.txt"
        m1 = self.member("m1-cap", head=self.member1, totals={"run-gates/lint-x": 0}, counts={},
                         subchecks={"run-gates/lint-x": {"reported": 0, "complete": True, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        added_rows = [self.row(f"{bucket}|{index:012x}") for index in range(53)]
        current = self.report("m2-cap.json", totals={"run-gates/lint-x": 53}, counts={bucket: 53})
        rows = self.rows_file("m2-cap.rows.json", {
            "run-gates/lint-x": {"reported": 53, "complete": True, "rows": added_rows},
        })
        code, out = self.check(current, rows=rows)
        self.assertEqual(code, 1, out)
        trigger_lines = self.triggers_in_report_order(out)
        self.assertEqual(len(trigger_lines), 50, out)
        self.assertIn("53 differences; the first decides", out)
        self.assertIn(f"{bucket}|{0:012x}", trigger_lines[0])
        self.assertIn(f"{bucket}|{49:012x}", trigger_lines[49])
        self.assertNotIn(f"{bucket}|{50:012x}", out)
        self.assertIn("3 more differences", out)


class BatchClassRuleTests(BatchFixture):
    def export_doc(self, command, failures, **report_fields):
        argv = [command]
        report = {"failures": failures, **report_fields}
        if command == "validate-plan-migration":
            run = "pds-20260611-002-atomize-planunits"
            argv = [command, "--run-dir", f"Plans/.plan_migration/{run}", "--subcheck-timeout-seconds", "1800"]
            report = {"schema_id": "pm.plan_migration.validation_report.v1", "run_id": run,
                      "status": "pass" if not failures else "fail", "failures": failures, "checks": {},
                      **report_fields}
        return {"argv": argv, "report": report, "error": None, "timed_out": False, "elapsed_seconds": 0.1}

    def export_entry(self, command, failures, **report_fields):
        return {"path": f"{command}.json", "sha256": "0" * 64,
                "document": self.export_doc(command, failures, **report_fields)}

    def evidence(self, exports=(), previous_exports=(), head=None, batch_start=None, own=()):
        return land.BatchEvidence(self.shared, head or self.rev("HEAD"), batch_start or self.base, own,
                                  list(exports), list(previous_exports))

    def prepare_snapshot_commits(self, touched=True, checker=False):
        run = "run-fixture"
        if checker:
            self.commit_marked_checker()
        self.put(land.CURRENT_RUN_POINTER, json.dumps({"run_id": run, "run_path": f"Plans/.plan_migration/{run}"}) + "\n")
        self.put(f"Plans/.plan_migration/{run}/inventory.json", json.dumps({"docs": [{"path": "Plans/A.md"}]}) + "\n")
        predecessor = self.commit("snapshot predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md" if touched else "src/x.txt", "member edit\n")
        member = self.commit("snapshot member")
        return predecessor, member, run

    def snapshot_case(self, touched=True, exports=True, terminal_run=None, exact_run=None):
        predecessor, member, run = self.prepare_snapshot_commits(touched)
        path = "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json"
        error = "historical_successor_terminal_current_snapshot_invalid"
        old_failure = {"error": error, "path": path, "historical_run_id": "pds-20260611-002-atomize-planunits",
                       "terminal_run_id": terminal_run or run, "terminal_failure_count": 10,
                       "terminal_failure_errors": []}
        new_failure = {**old_failure, "terminal_failure_count": 11}
        old_key = land.export_failure_key("audit-governance", "plan_migration", old_failure)
        new_key = land.export_failure_key("audit-governance", "plan_migration", new_failure)
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{exact_run or run}/inventory.json"
        exact_key = f"plan-migration-validate||{exact_error}|{exact_path}|-"
        exports_list = [self.export_entry("validate-plan-migration",
                                          [new_failure, {"error": exact_error, "path": exact_path}])] if exports else []
        previous_exports = [self.export_entry("validate-plan-migration", [old_failure])] if exports else []
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        return evidence, old_key, new_key, exact_key

    def run_snapshot_batch_check(self, name, *, touched=True, bind_exports=True, terminal_run=None, exact_run=None,
                                 extra_new_rows=(), duplicate_hist=False, extra_bucket_count=0,
                                 tamper_member_export=False, tamper_predecessor_export=False,
                                 escape_predecessor_export=False, link_parent=None, routes=False,
                                 same_hist=False, drop_member_hist=False):
        predecessor, member, run = self.prepare_snapshot_commits(touched, checker=routes)
        folders = {side: self.reports / f"{name}-{side}" for side in ("predecessor", "member")}
        path = "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json"
        error = "historical_successor_terminal_current_snapshot_invalid"
        hist_bucket = f"audit-governance|plan_migration|{error}|{path}"
        exact_error = "current_snapshot_pilot_report_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{exact_run or run}/pilot_report.json"
        exact_bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        exact_key = f"{exact_bucket}|-"
        old_failure = {"error": error, "path": path, "historical_run_id": "pds-20260611-002-atomize-planunits",
                       "terminal_run_id": terminal_run or run, "terminal_failure_count": 10,
                       "terminal_failure_errors": []}
        new_failure = dict(old_failure) if same_hist else {**old_failure, "terminal_failure_count": 11}
        old_key = land.export_failure_key("audit-governance", "plan_migration", old_failure)
        new_key = land.export_failure_key("audit-governance", "plan_migration", new_failure)
        prev_exports = {"validate-plan-migration.json": self.export_doc("validate-plan-migration", [old_failure])} if bind_exports else None
        curr_exports = {"validate-plan-migration.json": self.export_doc(
            "validate-plan-migration", [new_failure, {"error": exact_error, "path": exact_path}])} if bind_exports else None
        m1 = self.member(
            f"m1-{name}", head=predecessor,
            totals={"audit-governance/plan_migration": 1, "plan-migration-validate/-": 0},
            counts={hist_bucket: 1},
            subchecks={
                "audit-governance/plan_migration": {"reported": 1, "complete": True, "rows": [self.row(old_key)]},
                "plan-migration-validate/-": {"reported": 0, "complete": True, "rows": []},
            },
            bound_exports=prev_exports, folder=folders["predecessor"],
        )
        if tamper_predecessor_export:
            rec = json.loads(Path(m1).read_text(encoding="utf-8"))
            Path(rec["export_reports"][0]["path"]).write_text("{\"tampered\":true}\n", encoding="utf-8")
        if escape_predecessor_export:
            rec = json.loads(Path(m1).read_text(encoding="utf-8"))
            outside = self.root / f"{name}-outside-export.json"
            outside.write_text(Path(rec["export_reports"][0]["path"]).read_text(encoding="utf-8"), encoding="utf-8")
            rec["export_reports"] = [{"path": str(outside), "sha256": land.file_hash(outside)}]
            land.write_json(Path(m1), rec)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        pm_rows = ([] if drop_member_hist else [self.row(new_key)] + ([self.row(new_key)] if duplicate_hist else [])
                   + [self.row(k) for k in extra_new_rows])
        pm_counts = {hist_bucket: (0 if drop_member_hist else (2 if duplicate_hist else 1)) + extra_bucket_count,
                     exact_bucket: 1}
        for k in extra_new_rows:
            b = land.bucket_of_key(k)
            pm_counts[b] = pm_counts.get(b, 0) + 1
        m2 = self.member(
            f"m2-{name}", head=member,
            totals={"audit-governance/plan_migration": len(pm_rows), "plan-migration-validate/-": 1},
            counts=pm_counts,
            subchecks={
                "audit-governance/plan_migration": {"reported": len(pm_rows), "complete": True, "rows": pm_rows},
                "plan-migration-validate/-": {"reported": 1, "complete": True, "rows": [self.row(exact_key)]},
            },
            bound_exports=curr_exports, folder=folders["member"],
        )
        if tamper_member_export:
            rec = json.loads(Path(m2).read_text(encoding="utf-8"))
            Path(rec["export_reports"][0]["path"]).write_text("{\"tampered\":true}\n", encoding="utf-8")
        if link_parent is not None:
            side, component = link_parent
            linked = folders[side] / "subchecks" / ("exports" if component == "exports" else "")
            linked = linked if component == "exports" else folders[side] / "subchecks"
            moved = self.root / f"{name}-moved-{component}"
            linked.rename(moved)
            linked.symlink_to(moved, target_is_directory=True)
        if routes:
            return self.both_routes(m2, predecessor, member), old_key, new_key, exact_key
        return self.batch_check("--receipt", m2, "--repo", self.shared,
                                "--check-source", self.source_file(), "--lock-dir", self.lock), old_key, new_key, exact_key

    def test_an_unchanged_snapshot_export_row_cannot_excuse_its_row_report_drop(self):
        (code, out, refusal), old_key, _new_key, _exact_key = self.run_snapshot_batch_check(
            "snap-drop-same", routes=True, same_hist=True, drop_member_hist=True)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(old_key, out)
        self.assertNotIn(f"excused by the snapshot-lag rule: {old_key}", out)
        self.assertIsNotNone(refusal)

    def test_a_snapshot_exact_replacement_still_in_the_member_export_knocks_out_on_both_routes(self):
        predecessor, member, run = self.prepare_snapshot_commits(checker=True)
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{run}/inventory.json"
        bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        direct_failure = {"error": exact_error, "path": exact_path}
        hist_failure = {"error": "historical_successor_terminal_current_snapshot_invalid",
                        "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
                        "historical_run_id": "pds-20260611-002-atomize-planunits",
                        "terminal_run_id": run, "terminal_failure_count": 1,
                        "terminal_failure_errors": [exact_error]}
        direct_key = f"{bucket}|deadbeef1234"
        terminal_key = f"{bucket}|-"
        prev_docs = {"validate-plan-migration.json": self.export_doc("validate-plan-migration", [direct_failure])}
        m1 = self.member("m1-exact-replacement", head=predecessor,
                         totals={"plan-migration-validate/-": 1}, counts={bucket: 1},
                         subchecks={"plan-migration-validate/-": {"reported": 1, "complete": True,
                                                                  "rows": [self.row(direct_key)]}},
                         bound_exports=prev_docs)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        now_docs = {"validate-plan-migration.json": self.export_doc("validate-plan-migration",
                                                                    [direct_failure, hist_failure])}
        m2 = self.member("m2-exact-replacement", head=member,
                         totals={"plan-migration-validate/-": 1}, counts={bucket: 1},
                         subchecks={"plan-migration-validate/-": {"reported": 1, "complete": True,
                                                                  "rows": [self.row(terminal_key)]}},
                         bound_exports=now_docs)
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(direct_key, out)
        self.assertNotIn(f"excused by the snapshot-lag rule: {terminal_key}", out)
        self.assertNotIn(f"excused by the snapshot-lag rule: {direct_key}", out)
        self.assertIsNotNone(refusal)
        self.assertIn(direct_key, refusal)

    def test_a_dropped_snapshot_row_without_a_member_export_knocks_out_on_both_routes(self):
        predecessor, member, run = self.prepare_snapshot_commits(checker=True)
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{run}/inventory.json"
        bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        direct_failure = {"error": exact_error, "path": exact_path}
        direct_key = land.export_failure_key("plan-migration-validate", "", direct_failure)
        prev_docs = {"validate-plan-migration.json": self.export_doc("validate-plan-migration", [direct_failure])}
        m1 = self.member("m1-unbound-snapshot", head=predecessor,
                         totals={"plan-migration-validate/-": 1}, counts={bucket: 1},
                         subchecks={"plan-migration-validate/-": {"reported": 1, "complete": True,
                                                                  "rows": [self.row(direct_key)]}},
                         bound_exports=prev_docs)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-unbound-snapshot", head=member,
                         totals={"plan-migration-validate/-": 0}, counts={},
                         subchecks={"plan-migration-validate/-": {"reported": 0, "complete": True, "rows": []}})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(direct_key, out)
        self.assertNotIn("excused by the snapshot-lag rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn(direct_key, refusal)

    def test_a_duplicated_opposite_snapshot_key_knocks_out_for_dropped_and_added_on_both_routes(self):
        predecessor, member, run = self.prepare_snapshot_commits(checker=True)
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{run}/inventory.json"
        bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        direct_failure = {"error": exact_error, "path": exact_path}
        direct_key = land.export_failure_key("plan-migration-validate", "", direct_failure)
        hist_failure = {"error": "historical_successor_terminal_current_snapshot_invalid",
                        "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
                        "historical_run_id": "pds-20260611-002-atomize-planunits",
                        "terminal_run_id": run, "terminal_failure_count": 1,
                        "terminal_failure_errors": [exact_error]}
        hist_bucket = ("audit-governance|plan_migration|historical_successor_terminal_current_snapshot_invalid|"
                       "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json")
        hist_key = land.export_failure_key("audit-governance", "plan_migration", hist_failure)
        terminal_key = f"{bucket}|-"
        cases = (
            ("dropped-direct", "plan-migration-validate/-", bucket, direct_key,
             [direct_failure], [direct_failure, direct_failure], [direct_key], []),
            ("added-direct", "plan-migration-validate/-", bucket, direct_key,
             [direct_failure, direct_failure], [direct_failure], [], [direct_key]),
            ("dropped-terminal-exact", "plan-migration-validate/-", bucket, terminal_key,
             [hist_failure], [hist_failure, hist_failure], [terminal_key], []),
            ("added-terminal-exact", "plan-migration-validate/-", bucket, terminal_key,
             [hist_failure, hist_failure], [hist_failure], [], [terminal_key]),
            ("dropped-historical", "audit-governance/plan_migration", hist_bucket, hist_key,
             [hist_failure], [hist_failure, hist_failure], [hist_key], []),
            ("added-historical", "audit-governance/plan_migration", hist_bucket, hist_key,
             [hist_failure, hist_failure], [hist_failure], [], [hist_key]),
        )
        for slug, subcheck, row_bucket, key, prev_failures, now_failures, prev_rows, now_rows in cases:
            with self.subTest(case=slug):
                prev_docs = {"validate-plan-migration.json": self.export_doc("validate-plan-migration", prev_failures)}
                now_docs = {"validate-plan-migration.json": self.export_doc("validate-plan-migration", now_failures)}
                m1 = self.member(f"m1-dup-{slug}", head=predecessor,
                                 totals={subcheck: len(prev_rows)},
                                 counts={row_bucket: len(prev_rows)} if prev_rows else {},
                                 subchecks={subcheck: {"reported": len(prev_rows), "complete": True,
                                                       "rows": [self.row(item) for item in prev_rows]}},
                                 bound_exports=prev_docs)
                self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
                m2 = self.member(f"m2-dup-{slug}", head=member,
                                 totals={subcheck: len(now_rows)},
                                 counts={row_bucket: len(now_rows)} if now_rows else {},
                                 subchecks={subcheck: {"reported": len(now_rows), "complete": True,
                                                       "rows": [self.row(item) for item in now_rows]}},
                                 bound_exports=now_docs)
                code, out, refusal = self.both_routes(m2, predecessor, member)
                self.assertEqual(code, 1, out)
                self.assertIn("TRIGGER batch_rows_differ", out)
                self.assertIn(key, out)
                self.assertNotIn(f"excused by the snapshot-lag rule: {key}", out)
                self.assertIsNotNone(refusal)
                self.assertIn(key, refusal)

    def test_snapshot_lag_rows_are_excused_when_the_member_touched_a_covered_plan(self):
        (code, out), old_key, new_key, exact_key = self.run_snapshot_batch_check("snap-ok")
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)
        self.assertIn(f"excused by the snapshot-lag rule: {new_key}", out)
        self.assertIn(f"excused by the snapshot-lag rule: {old_key}", out)
        self.assertIn(f"excused by the snapshot-lag rule: {exact_key}", out)

    def test_snapshot_lag_rows_knock_out_when_member_changed_no_plans_path(self):
        (code, out), _old_key, new_key, exact_key = self.run_snapshot_batch_check("snap-no-plans", touched=False)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(new_key, out)
        self.assertIn(exact_key, out)

    def test_snapshot_lag_rows_knock_out_under_a_pointer_whose_run_path_disagrees_with_its_run_id(self):
        evidence, _old_key, new_key, exact_key = self.snapshot_case()
        self.assertTrue(evidence.snapshot_key_excused(new_key))
        self.assertTrue(evidence.snapshot_key_excused(exact_key))
        run = "run-fixture"
        for run_path in ("Plans/.plan_migration/run-other", "Plans/.plan_migration/run-fixture/", None):
            pointer = {"run_id": run} if run_path is None else {"run_id": run, "run_path": run_path}
            self.put(land.CURRENT_RUN_POINTER, json.dumps(pointer) + "\n")
            self.put("Plans/A.md", f"member edit {run_path}\n")
            member = self.commit(f"inconsistent pointer {run_path}")
            moved = land.BatchEvidence(self.shared, member, evidence.batch_start, evidence.own,
                                       evidence.exports, evidence.previous_exports)
            self.assertIsNone(moved.current_run_id(), run_path)
            self.assertFalse(moved.snapshot_key_excused(new_key), run_path)
            self.assertFalse(moved.snapshot_key_excused(exact_key), run_path)

    def test_snapshot_lag_rows_knock_out_for_a_different_run_than_current_run_json(self):
        (code, out), _old_key, new_key, exact_key = self.run_snapshot_batch_check(
            "snap-wrong-run", terminal_run="run-other", exact_run="run-other")
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(new_key, out)
        self.assertIn(exact_key, out)

    def test_unbound_export_gives_no_snapshot_or_closure_excuse_and_tampered_export_refuses(self):
        (code, out), _old_key, new_key, _exact_key = self.run_snapshot_batch_check("snap-unbound", bind_exports=False)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(new_key, out)
        (code_m, _out_m), *_ = self.run_snapshot_batch_check("snap-tamper-m", tamper_member_export=True)
        self.assertEqual(code_m, 3)
        self.assertIn("no longer matches the SHA-256", self.stderr)
        (code_p, _out_p), *_ = self.run_snapshot_batch_check("snap-tamper-p", tamper_predecessor_export=True)
        self.assertEqual(code_p, 3)
        self.assertIn("no longer matches the SHA-256", self.stderr)

    def test_an_unbound_exact_mismatch_row_alone_knocks_out(self):
        predecessor, member, run = self.prepare_snapshot_commits(True)
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{run}/inventory.json"
        exact_bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        exact_key = f"{exact_bucket}|-"
        m1 = self.member("m1-exact-unbound", head=predecessor,
                         totals={"plan-migration-validate/-": 0}, counts={},
                         subchecks={"plan-migration-validate/-": {"reported": 0, "complete": True, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-exact-unbound", head=member,
                         totals={"plan-migration-validate/-": 1}, counts={exact_bucket: 1},
                         subchecks={"plan-migration-validate/-": {
                             "reported": 1, "complete": True, "rows": [self.row(exact_key)]}})
        self.assertNotIn("export_reports", json.loads(Path(m1).read_text(encoding="utf-8")))
        self.assertNotIn("export_reports", json.loads(Path(m2).read_text(encoding="utf-8")))
        code, out = self.batch_check("--receipt", m2, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(exact_key, out)
        self.assertNotIn(f"excused by the snapshot-lag rule: {exact_key}", out)

    def test_an_export_behind_a_symlinked_parent_is_refused_for_member_and_predecessor(self):
        (control, *_rest) = self.run_snapshot_batch_check("snap-link-control", routes=True)
        self.assertEqual(control[0], 0, control[1])
        self.assertIsNone(control[2])
        for side in ("member", "predecessor"):
            for component in ("exports", "subchecks"):
                with self.subTest(side=side, component=component):
                    self.put("Plans/A.md", f"before {side} {component}\n")
                    (code, out, refusal), *_keys = self.run_snapshot_batch_check(
                        f"snap-link-{side}-{component}", link_parent=(side, component), routes=True)
                    self.assertEqual(code, 3, out)
                    self.assertIn("symlink", self.stderr)
                    self.assertIsNotNone(refusal)
                    self.assertIn("symlink", refusal)

    def test_a_predecessor_export_outside_its_folder_is_refused_by_batch_check(self):
        (code, _out), *_ = self.run_snapshot_batch_check("snap-outside-p", escape_predecessor_export=True)
        self.assertEqual(code, 3)
        self.assertIn("outside", self.stderr)

    def test_a_total_or_bucket_moving_by_more_than_excused_rows_knocks_out(self):
        (code_dup, out_dup), _old_key, new_key, _exact_key = self.run_snapshot_batch_check(
            "snap-dup-total", duplicate_hist=True)
        self.assertEqual(code_dup, 1, out_dup)
        self.assertIn("TRIGGER batch_rows_differ", out_dup)
        self.assertIn(new_key, out_dup)
        (code_b, out_b), *_ = self.run_snapshot_batch_check("snap-extra-bucket", extra_bucket_count=1)
        self.assertEqual(code_b, 1, out_b)
        self.assertIn("TRIGGER batch_buckets_differ", out_b)

    def test_a_third_row_still_knocks_out_and_prints_alongside_excused_differences(self):
        third_key = f"audit-governance|plan_migration|missing_ref|src/other.txt|{'d' * 12}"
        (code, out), old_key, new_key, exact_key = self.run_snapshot_batch_check(
            "snap-third", extra_new_rows=(third_key,))
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(third_key, out)
        self.assertIn(f"excused by the snapshot-lag rule: {new_key}", out)
        self.assertIn(f"excused by the snapshot-lag rule: {old_key}", out)
        self.assertIn(f"excused by the snapshot-lag rule: {exact_key}", out)

    def test_own_file_staleness_prints_one_line_per_bucket_with_its_count_and_the_files_it_names(self):
        self.put("src/a.txt", "one\n")
        predecessor = self.commit("bucket member 1")
        self.set_main(predecessor)
        self.put("src/own.txt", "two\n")
        self.put("src/own2.txt", "two\n")
        member = self.commit("bucket member 2")
        bucket = "run-gates|lint-x|stale_hash|src/own.txt"
        other = "run-gates|lint-x|stale_hash|src/own2.txt"
        rows = [self.row(f"{bucket}|111111111111", stale=True, kind_stale=True, names=["src/own.txt"]),
                self.row(f"{bucket}|222222222222", stale=True, kind_stale=True, names=["src/own.txt", "src/own2.txt"]),
                self.row(f"{other}|333333333333", stale=True, kind_stale=True, names=["src/own2.txt"])]
        m1 = self.member("m1-buckets", head=predecessor, totals={"run-gates/lint-x": 0}, counts={},
                         subchecks={"run-gates/lint-x": {"reported": 0, "complete": True, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-buckets", head=member, totals={"run-gates/lint-x": 3}, counts={bucket: 2, other: 1},
                         subchecks={"run-gates/lint-x": {"reported": 3, "complete": True, "rows": rows}})
        code, out = self.batch_check("--receipt", m2, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 0, out)
        excused = [line for line in out.splitlines() if line.startswith("excused by the ")]
        self.assertEqual(excused, [
            f"excused by the own-file staleness rule: run-gates/lint-x bucket {bucket}: 2 rows naming src/own.txt, "
            "src/own2.txt",
            f"excused by the own-file staleness rule: run-gates/lint-x bucket {other}: 1 row naming src/own2.txt",
        ], out)
        self.assertNotIn("111111111111", out)
        self.assertTrue(out.splitlines()[-1].startswith("no trigger: "), out)

    def test_ordinary_batch_with_no_new_classes_prints_its_own_file_staleness_as_excused(self):
        self.put("src/a.txt", "one\n")
        predecessor = self.commit("plain member 1")
        self.set_main(predecessor)
        self.put("src/own.txt", "two\n")
        member = self.commit("plain member 2")
        bucket = "run-gates|lint-x|stale_hash|src/own.txt"
        key = f"{bucket}|111111111111"
        m1 = self.member("m1-plain", head=predecessor, totals={"run-gates/lint-x": 0}, counts={},
                         subchecks={"run-gates/lint-x": {"reported": 0, "complete": True, "rows": []}})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-plain", head=member, totals={"run-gates/lint-x": 1}, counts={bucket: 1},
                         subchecks={"run-gates/lint-x": {
                             "reported": 1, "complete": True,
                             "rows": [self.row(key, stale=True, kind_stale=True, names=["src/own.txt"])],
                         }})
        code, out = self.batch_check("--receipt", m2, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)
        self.assertIn(f"excused by the own-file staleness rule: run-gates/lint-x bucket {bucket}: 1 row naming src/own.txt",
                      out)
        self.assertEqual(len([line for line in out.splitlines() if line.startswith("excused by the ")]), 1, out)
        self.assertIn("excused by the own-file staleness rule, so this landing may stay.", out)
        self.assertNotIn("lapsed-certificate", out)
        self.assertNotIn("snapshot-lag", out)

    def test_a_closing_successor_counts_only_through_an_edge_that_verifies_by_the_validators_rules(self):
        module = land.load_audit_closure_module()

        def broken(name):
            target = {"closure_id": "old-closure", "finding_key": "finding", "closure_status": "reopened"}
            leaf = {"closure_id": "leaf-closure", "finding_key": "finding", "closure_status": "repaired"}
            record = self.verified_edge(target, leaf)
            if name == "string line":
                leaf["supersedes"]["line"] = "1"
            elif name == "boolean line":
                leaf["supersedes"]["line"] = True
            elif name == "row digest":
                leaf["supersedes"]["row_sha256"] = "0" * 64
            elif name == "claimed closure_id":
                leaf["supersedes"]["closure_id"] = "another-closure"
            elif name == "finding identity":
                leaf["finding_key"] = "another-finding"
            elif name == "closed_by_audit_id":
                leaf["closed_by_audit_id"] = "another-reaudit"
            elif name == "hash scope":
                leaf["hashes"]["hash_scope"] = "legacy"
            elif name == "record digest":
                leaf["reaudit"]["record_sha256"] = "0" * 64
            elif name == "record outside Plans/.audits":
                leaf["reaudit"]["record"] = "src/records.jsonl"
            elif name == "missing record":
                self.put(self.REAUDIT_RECORDS, json.dumps({**record, "closure_id": "other"}) + "\n")
            elif name == "verdict":
                record["verdict"] = "superseded_by_later_closure"
                leaf["reaudit"]["record_sha256"] = module.reaudit_record_sha256(record)
                self.put(self.REAUDIT_RECORDS, json.dumps(record) + "\n")
            elif name == "status":
                leaf["closure_status"] = "verified"
            elif name in {"record schema", "record reaudit", "record line", "record row digest", "record outcome", "record shape"}:
                if name == "record schema":
                    record["schema_id"] = "wrong"
                elif name == "record reaudit":
                    record["reaudit_id"] = "wrong"
                elif name == "record line":
                    record["line"] = 999
                elif name == "record row digest":
                    record["row_sha256"] = "0" * 64
                elif name == "record outcome":
                    leaf["reaudit"]["outcome"] = "not_supported"
                elif name == "record shape":
                    record.pop("schema_id")
                leaf["reaudit"]["record_sha256"] = module.reaudit_record_sha256(record)
                self.put(self.REAUDIT_RECORDS, json.dumps(record) + "\n")
            self.write_registry([target, leaf])
            head = self.commit(f"edge {name}")
            evidence = self.evidence([], [], head, head)
            return evidence.verified_successor_leaf(evidence.registry_rows(head)[0])

        self.assertEqual((broken("none") or {}).get("closure_id"), "leaf-closure")
        for name in ("string line", "boolean line", "row digest", "claimed closure_id", "finding identity",
                     "closed_by_audit_id", "hash scope", "record digest", "record outside Plans/.audits",
                     "missing record", "verdict", "status", "record schema", "record reaudit", "record line",
                     "record row digest", "record outcome", "record shape"):
            with self.subTest(name=name):
                self.assertIsNone(broken(name))

    def test_a_standalone_pm_land_copy_carries_the_successor_edge_implementation(self):
        copy = self.root / "alone" / "pm-land.py"
        copy.parent.mkdir()
        copy.write_bytes((Path(__file__).with_name("pm-land.py")).read_bytes())
        spec = importlib.util.spec_from_file_location("pm_land_alone", copy)
        alone = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(alone)
        module = alone.load_audit_closure_module()
        self.assertIsNotNone(module)
        target = {"closure_id": "old-closure", "finding_key": "finding", "closure_status": "reopened"}
        leaf = {"closure_id": "leaf-closure", "finding_key": "finding", "closure_status": "repaired"}
        row_digest = module.sha256_text(json.dumps(target, separators=(",", ":")))
        recheck = self.rev("HEAD")
        dependency = "Plans/A.md#section=A"
        stored = land.load_audit_closure_module().CommitResolver(self.shared, recheck).sha256(dependency)
        record = {"schema_id": module.REAUDIT_RECORD_SCHEMA, "reaudit_id": "fixture-reaudit",
                  "closure_id": "old-closure", "line": 1, "row_sha256": row_digest,
                  "recheck_commit": recheck, "verdict": "resolved_differently", "status_now": "repaired",
                  "claim": "fixture claim", "rationale": "fixture rationale", "dependencies": [dependency],
                  "dependency_hashes_at_recheck": {dependency: stored}, "evidence": [],
                  "stale_hashes_at_recheck": [], "stale_ref_dispositions": [], "reviews": {}}
        leaf["supersedes"] = {"closure_id": "old-closure", "line": 1, "row_sha256": row_digest}
        leaf["reaudit"] = {"reaudit_id": "fixture-reaudit", "record": self.REAUDIT_RECORDS,
                           "record_sha256": module.reaudit_record_sha256(record),
                           "recheck_commit": recheck, "outcome": "resolved_differently"}
        leaf["closed_by_audit_id"] = "fixture-reaudit"
        leaf["hashes"] = {"hash_scope": module.ANCHOR_SCOPE, "owner_evidence_hashes": {dependency: stored}}
        self.put(self.REAUDIT_RECORDS, json.dumps(record) + "\n")
        self.write_registry([target, leaf])
        head = self.commit("standalone successor edge")
        evidence = alone.BatchEvidence(self.shared, head, head, (), [], [])
        self.assertEqual((evidence.verified_successor_leaf(evidence.registry_rows(head)[0]) or {}).get("closure_id"),
                         "leaf-closure")

    def write_registry(self, rows):
        self.put(land.CLOSURE_REGISTRY, "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows))

    REAUDIT_RECORDS = "Plans/.audits/fixture-reaudit-records.jsonl"

    def verified_edge(self, target, successor, *, line=1, verdict="resolved_differently", status_now="repaired",
                      recheck=None, record_update=None, duplicate_verdict=False):
        module = land.load_audit_closure_module()
        row_digest = module.sha256_text(json.dumps(target, separators=(",", ":")))
        recheck = recheck or self.rev("HEAD")
        successor_hashes = successor.get("hashes") if isinstance(successor.get("hashes"), dict) else {}
        pins = successor_hashes.get("owner_evidence_hashes")
        if isinstance(pins, dict) and len(pins) == 1:
            dependency, stored = next(iter(pins.items()))
        else:
            dependency = "Plans/A.md#section=A"
            stored = self.anchor_hash_at(dependency, recheck)
            successor_hashes["owner_evidence_hashes"] = {dependency: stored}
            successor["hashes"] = successor_hashes
        record = {"schema_id": module.REAUDIT_RECORD_SCHEMA, "reaudit_id": "fixture-reaudit",
                  "closure_id": target["closure_id"], "line": line, "row_sha256": row_digest,
                  "recheck_commit": recheck, "verdict": verdict, "status_now": status_now,
                  "claim": "fixture claim", "rationale": "fixture rationale", "dependencies": [dependency],
                  "dependency_hashes_at_recheck": {dependency: stored}, "evidence": [],
                  "stale_hashes_at_recheck": [], "stale_ref_dispositions": [], "reviews": {}}
        if record_update:
            record.update(record_update)
        successor["supersedes"] = {"closure_id": target["closure_id"], "line": line, "row_sha256": row_digest}
        successor["reaudit"] = {"reaudit_id": "fixture-reaudit", "record": self.REAUDIT_RECORDS,
                                "record_sha256": module.reaudit_record_sha256(record),
                                "recheck_commit": recheck, "outcome": verdict}
        successor["closed_by_audit_id"] = "fixture-reaudit"
        successor.setdefault("hashes", {})["hash_scope"] = module.ANCHOR_SCOPE
        record_json = json.dumps(record)
        if duplicate_verdict:
            record_json = '{"verdict":"not_supported",' + record_json[1:]
        self.put(self.REAUDIT_RECORDS, record_json + "\n")
        return record

    def anchor_hash_at(self, ref, commit):
        module = land.load_audit_closure_module()
        try:
            return module.CommitResolver(self.shared, commit).sha256(ref)
        except Exception:
            return "0" * 64

    def closure_fixture(self, leaf_ref, export_detail=True, predecessor_reopened=True, *,
                        predecessor_text=None, member_text="member edit\n", recorded_hash=None,
                        row_count=None, gone_from_member=False, pnc_pin_hash=None, edges=None,
                        leaf_finding_key="finding", row_ref=None, recheck=None, record_update=None,
                        duplicate_verdict=False, base_after_registry=False):
        target_path = leaf_ref.split("#", 1)[0]
        if predecessor_text is not None:
            self.put(target_path, predecessor_text)
            recheck = recheck or self.commit("closure recheck anchor")
        else:
            recheck = recheck or self.rev("HEAD")
        stored = recorded_hash if recorded_hash is not None else self.anchor_hash_at(leaf_ref, recheck)
        target = {"closure_id": "old-closure", "finding_key": "finding",
                  "closure_status": "reopened" if predecessor_reopened else "repaired",
                  "hashes": {"owner_evidence_hashes": {row_ref or leaf_ref: stored}}}
        leaf = {"closure_id": "leaf-closure", "finding_key": leaf_finding_key, "closure_status": "repaired",
                "supersedes": {"closure_id": "old-closure", "line": 1},
                "hashes": {"owner_evidence_hashes": {leaf_ref: stored}}}
        if edges is not False:
            self.verified_edge(target, leaf, recheck=recheck, record_update=record_update,
                               duplicate_verdict=duplicate_verdict)
        self.write_registry([target, leaf])
        self.put(land.PNC019_RECEIPT, json.dumps(
            {"source_hashes": {"Plans/Pinned.md": pnc_pin_hash if pnc_pin_hash is not None else "1" * 64}}) + "\n")
        if base_after_registry:
            self.base = self.commit("closure batch-start")
        predecessor = self.commit("closure predecessor")
        self.set_main(predecessor)
        if not predecessor_reopened:
            rows = json.loads((self.shared / land.CLOSURE_REGISTRY).read_text(encoding="utf-8").splitlines()[0])
            rows["closure_status"] = "reopened"
            lines = (self.shared / land.CLOSURE_REGISTRY).read_text(encoding="utf-8").splitlines()
            lines[0] = json.dumps(rows, separators=(",", ":"))
            self.put(land.CLOSURE_REGISTRY, "\n".join(lines) + "\n")
        self.put(target_path, member_text)
        member = self.commit("closure member")
        rows = [{"closure_id": "old-closure", "finding_key": "finding", "line": 1}]
        if gone_from_member:
            previous_failures = [{"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                                  "rows": rows, "row_count": 1}]
            failures = []
        else:
            previous_failures = []
            item = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY, "rows": rows,
                    "row_count": len(rows) if row_count is None else row_count}
            failures = [item]
            if export_detail:
                failures.append({"error": "audit_closure_validator_error",
                                 "detail": (f"{land.CLOSURE_REGISTRY}:2: owner_evidence_hashes for {leaf_ref} "
                                            f"is stale (stored {'0' * 64}, current {'f' * 64})")})
        exports_list = [self.export_entry("validate-audit-closure", failures)]
        previous_exports = [self.export_entry("validate-audit-closure", previous_failures)]
        return predecessor, member, exports_list, previous_exports

    def test_a_reopened_row_is_excused_by_a_pnc019_trace_on_a_member_only_path(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture("Plans/Pinned.md", export_detail=False)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual((state, reasons), ("excused", []))
        self.assertEqual(evidence.closure_excuse_summary(), " (1 PNC-019)")

    def test_a_repinned_pnc019_trace_is_not_excused(self):
        current = land.hashlib.sha256(b"member edit\n").hexdigest()
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/Pinned.md", export_detail=False, recorded_hash=current, pnc_pin_hash=current)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])
        self.assertEqual(evidence.closure_excuse_summary(), "")

    def test_an_uppercase_repinned_pnc019_trace_is_not_excused(self):
        current = land.hashlib.sha256(b"member edit\n").hexdigest()
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/Pinned.md", export_detail=False, recorded_hash=current, pnc_pin_hash=current.upper())
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        self.assertNotIn("Plans/Pinned.md", evidence.pnc_stale_pins())
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])
        self.assertEqual(evidence.closure_excuse_summary(), "")

    def test_a_reopened_row_is_excused_by_its_closing_leafs_own_edit_staleness(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture("Plans/A.md")
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual((state, reasons), ("excused", []))
        self.assertEqual(evidence.closure_excuse_summary(), " (1 own-edit staleness)")

    def test_a_reopened_row_is_excused_by_fallback_anchor_staleness_when_anchor_changed(self):
        predecessor_text = json.dumps({"evidence": "old fact", "other": "keep"}) + "\n"
        member_text = json.dumps({"evidence": "new fact", "other": "keep"}) + "\n"
        stored = land.hashlib.sha256(b'"old fact"').hexdigest()
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.json#json=/evidence", export_detail=False,
            predecessor_text=predecessor_text, member_text=member_text, recorded_hash=stored)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual((state, reasons), ("excused", []))

    def test_an_unchanged_anchor_on_a_changed_file_is_not_excused_as_fallback_staleness(self):
        predecessor_text = json.dumps({"evidence": "same fact", "other": "old"}) + "\n"
        member_text = json.dumps({"evidence": "same fact", "other": "new"}) + "\n"
        stored = land.hashlib.sha256(b'"same fact"').hexdigest()
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.json#json=/evidence", export_detail=False,
            predecessor_text=predecessor_text, member_text=member_text, recorded_hash=stored)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])

    def test_an_already_reopened_row_stale_on_no_member_path_is_not_excused(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture("src/x.txt", export_detail=False)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor, set())
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])

    def test_an_anchor_hash_alone_is_not_blob_staleness_fallback_evidence(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.md#section=Evidence", export_detail=False,
            predecessor_text="# Evidence\nold\n", member_text="member edit\n")
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])

    def test_a_newly_reopened_row_without_a_pnc019_trace_is_not_excused(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "src/x.txt", export_detail=False, predecessor_reopened=False)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("no PNC-019 trace", reasons[0])

    def test_a_row_reopened_after_the_batch_start_knocks_out_without_a_pnc019_trace(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture("Plans/A.md")
        command = "validate-audit-closure"
        export_name = f"{command}.json"
        previous_docs = {export_name: previous_exports[0]["document"]}
        current_docs = {export_name: exports_list[0]["document"]}
        subcheck = "audit-governance/audit_closure"
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        key = land.export_failure_key("audit-governance", "audit_closure",
                                      exports_list[0]["document"]["report"]["failures"][0])
        m1 = self.member("m1-reopened-after-start", head=predecessor,
                         totals={subcheck: 0}, counts={},
                         subchecks={subcheck: {"reported": 0, "complete": True, "rows": []}},
                         bound_exports=previous_docs)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-reopened-after-start", head=member,
                         totals={subcheck: 1}, counts={bucket: 1},
                         subchecks={subcheck: {"reported": 1, "complete": True, "rows": [self.row(key)]}},
                         bound_exports=current_docs)
        code, out = self.batch_check("--receipt", m2, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("no PNC-019 trace", out)

    def test_a_gone_reopened_row_knocks_out_and_names_the_row(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.md", export_detail=False, gone_from_member=True)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("gone from this member's bound export", reasons[0])
        self.assertIn("old-closure", reasons[0])

    def test_a_truncated_reopened_row_export_knocks_out(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/Pinned.md", export_detail=False, row_count=51)
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("truncated", reasons[0])

    def test_an_unbound_closure_export_gives_no_reopened_row_excuse(self):
        predecessor, member, _exports, _previous = self.closure_fixture("Plans/Pinned.md", export_detail=False)
        evidence = self.evidence([], [], member, predecessor, set(land.changed_paths(self.shared, predecessor, member)))
        self.assertEqual(evidence.closure_comparison(), ("unbound", []))
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        old_key = f"{bucket}|{'a' * 12}"
        new_key = f"{bucket}|{'b' * 12}"
        m1 = self.member("m1-unbound-closure", head=predecessor,
                         totals={"audit-governance/audit_closure": 1}, counts={bucket: 1},
                         subchecks={"audit-governance/audit_closure": {
                             "reported": 1, "complete": True, "rows": [self.row(old_key)]}})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-unbound-closure", head=member,
                         totals={"audit-governance/audit_closure": 1}, counts={bucket: 1},
                         subchecks={"audit-governance/audit_closure": {
                             "reported": 1, "complete": True, "rows": [self.row(new_key)]}})
        code, out = self.batch_check("--receipt", m2, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(new_key, out)

    def commit_marked_checker(self):
        self.put("scripts/pm-landing-check.py", self.source_file().read_text(encoding="utf-8"))

    def both_routes(self, receipt, predecessor, head):
        code, out = self.batch_check("--receipt", receipt, "--repo", self.shared,
                                     "--check-source", self.source_file(), "--lock-dir", self.lock)
        batch_code = code
        record = json.loads(Path(receipt).read_text(encoding="utf-8"))
        refusal = None
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                land.require_verified_batch_member(self.shared, self.base, predecessor, head, record,
                                                   land.holder_verdict(self.lock), receipt_folder=Path(receipt).parent)
        except land.Refusal as exc:
            refusal = str(exc)
        return batch_code, out, refusal

    def closure_rows_pair(self, name, predecessor, member, previous_failures, failures, *, old_rows=(), new_rows=(),
                          old_counts=None, new_counts=None):
        command = "validate-audit-closure"
        subcheck = "audit-governance/audit_closure"
        m1 = self.member(f"m1-{name}", head=predecessor,
                         totals={subcheck: len(old_rows)}, counts=old_counts or {},
                         subchecks={subcheck: {"reported": len(old_rows), "complete": True,
                                               "rows": [self.row(key) for key in old_rows]}},
                         bound_exports={f"{command}.json": self.export_doc(command, previous_failures)})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        return self.member(f"m2-{name}", head=member,
                           totals={subcheck: len(new_rows)}, counts=new_counts or {},
                           subchecks={subcheck: {"reported": len(new_rows), "complete": True,
                                                 "rows": [self.row(key) for key in new_rows]}},
                           bound_exports={f"{command}.json": self.export_doc(command, failures)})

    def standalone_land(self):
        copy = self.root / "pm-land-alone.py"
        shutil.copyfile(Path(__file__).with_name("pm-land.py"), copy)
        spec = importlib.util.spec_from_file_location("pm_land_alone_batch", copy)
        alone = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(alone)
        return alone

    def standalone_both_routes(self, alone, receipt, predecessor, head):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = alone.main(["batch-check", "--receipt", str(receipt), "--repo", str(self.shared),
                               "--check-source", str(self.source_file()), "--lock-dir", str(self.lock)])
        record = json.loads(Path(receipt).read_text(encoding="utf-8"))
        refusal = None
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                alone.require_verified_batch_member(self.shared, self.base, predecessor, head, record,
                                                    alone.holder_verdict(self.lock), receipt_folder=Path(receipt).parent)
        except alone.Refusal as exc:
            refusal = str(exc)
        return code, out.getvalue() + err.getvalue(), refusal

    def closure_edge_receipt(self, name, **fixture_kwargs):
        self.commit_marked_checker()
        leaf_ref = fixture_kwargs.pop("leaf_ref", "Plans/A.md")
        predecessor, member, _exports_list, _previous_exports = self.closure_fixture(
            leaf_ref, export_detail=False, row_ref="Plans/Missing.md", base_after_registry=True, **fixture_kwargs)
        aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                     "rows": [{"closure_id": "old-closure", "finding_key": "finding", "line": 1}], "row_count": 1}
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
        receipt = self.closure_rows_pair(name, predecessor, member, [], [aggregate],
                                         new_rows=[key], new_counts={bucket: 1})
        return receipt, predecessor, member

    def assert_edge_rejected_in_both_layouts(self, receipt, predecessor, member):
        code, out, refusal = self.both_routes(receipt, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        alone = self.standalone_land()
        alone_code, alone_out, alone_refusal = self.standalone_both_routes(alone, receipt, predecessor, member)
        self.assertEqual(alone_code, 1, alone_out)
        self.assertIn("TRIGGER batch_rows_differ", alone_out)
        self.assertNotIn("excused by the reopened closure-row rule", alone_out)
        self.assertIsNotNone(alone_refusal)

    def test_anchor_fallback_reads_only_the_member_commit_on_both_routes(self):
        receipt, predecessor, member = self.closure_edge_receipt(
            "pinned-anchor-reads", leaf_ref="Plans/A.md#section=A",
            predecessor_text="# A\nold\n", member_text="# A\nnew\n")
        self.put(self.REAUDIT_RECORDS, '{"dirty":true}\n')
        real_run = subprocess.run
        real_read_bytes = Path.read_bytes
        real_read_text = Path.read_text
        real_open = Path.open
        calls = []
        opened = []
        root = self.shared.resolve()

        def record_run(argv, *args, **kwargs):
            calls.append([str(part) for part in argv])
            return real_run(argv, *args, **kwargs)

        def record_path(path):
            try:
                Path(path).resolve().relative_to(root)
            except (ValueError, OSError):
                return
            opened.append(str(path))

        def read_bytes(path, *args, **kwargs):
            record_path(path)
            return real_read_bytes(path, *args, **kwargs)

        def read_text(path, *args, **kwargs):
            record_path(path)
            return real_read_text(path, *args, **kwargs)

        def open_path(path, *args, **kwargs):
            record_path(path)
            return real_open(path, *args, **kwargs)

        with patch.object(subprocess, "run", record_run), patch.object(Path, "read_bytes", read_bytes), \
                patch.object(Path, "read_text", read_text), patch.object(Path, "open", open_path):
            code, out, refusal = self.both_routes(receipt, predecessor, member)
        self.assertEqual(code, 0, out)
        self.assertIn("excused by the reopened closure-row rule", out)
        self.assertIsNone(refusal)
        git_calls = [argv for argv in calls if argv and argv[0] == "git"]
        moving = [argv for argv in git_calls if any(part == "HEAD" or part.startswith("HEAD^{") or part == "main"
                                                   or part.startswith("main^{") for part in argv)]
        ls_tree_head = [argv for argv in git_calls if "ls-tree" in argv and "HEAD" in argv]
        self.assertEqual(moving, [])
        self.assertEqual(ls_tree_head, [])
        self.assertEqual(opened, [])

    def closure_edge_dependency_fixture(self, name, correct):
        dependency = "Plans/A.md#section=A"
        self.put("Plans/A.md", "# A\nbase\n")
        recheck = self.commit("recheck dependency snapshot")
        stored = "0" * 64
        if correct:
            module = land.load_audit_closure_module()
            stored = module.CommitResolver(self.shared, recheck).sha256(dependency)
        receipt, predecessor, member = self.closure_edge_receipt(
            name, leaf_ref=dependency, predecessor_text="# A\nold\n", member_text="# A\nnew\n",
            recorded_hash=stored, recheck=recheck,
            record_update={"dependency_hashes_at_recheck": {dependency: stored}})
        return receipt, predecessor, member

    def test_a_wrong_recheck_dependency_snapshot_cannot_lend_staleness_in_either_runner_layout(self):
        receipt, predecessor, member = self.closure_edge_dependency_fixture("wrong-dependency-digest", correct=False)
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_a_correct_recheck_dependency_snapshot_lends_staleness_in_either_runner_layout(self):
        receipt, predecessor, member = self.closure_edge_dependency_fixture("correct-dependency-digest", correct=True)
        code, out, refusal = self.both_routes(receipt, predecessor, member)
        self.assertEqual(code, 0, out)
        self.assertIn("excused by the reopened closure-row rule", out)
        self.assertIsNone(refusal)
        alone = self.standalone_land()
        alone_code, alone_out, alone_refusal = self.standalone_both_routes(alone, receipt, predecessor, member)
        self.assertEqual(alone_code, 0, alone_out)
        self.assertIn("excused by the reopened closure-row rule", alone_out)
        self.assertIsNone(alone_refusal)

    def test_an_absent_recheck_commit_cannot_lend_staleness_in_either_runner_layout(self):
        receipt, predecessor, member = self.closure_edge_receipt("absent-recheck", recheck="f" * 40)
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_an_unrelated_recheck_commit_cannot_lend_staleness_in_either_runner_layout(self):
        root_commit = self.rev("HEAD")
        self.git(self.shared, "checkout", "-q", "-b", "side-recheck", root_commit)
        self.put("src/side.txt", "side branch commit\n")
        side_recheck = self.commit("unrelated side-branch recheck")
        self.git(self.shared, "checkout", "-q", "main")
        receipt, predecessor, member = self.closure_edge_receipt("unrelated-recheck", recheck=side_recheck)
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_a_modified_reaudit_record_cannot_lend_staleness_in_either_runner_layout(self):
        self.put(self.REAUDIT_RECORDS, '{"placeholder":true}\n')
        self.commit("initial records file before recheck")
        recheck = self.rev("HEAD")
        receipt, predecessor, member = self.closure_edge_receipt("modified-record", recheck=recheck)
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_a_malformed_reaudit_record_is_rejected_in_either_runner_layout(self):
        receipt, predecessor, member = self.closure_edge_receipt(
            "malformed-record",
            record_update={"fix": "not-an-object", "dependency_hashes_at_recheck": {"Plans/A.md#section=A": 123},
                           "evidence": ["not-an-object"], "reviews": {"r1": "not-a-dict"}})
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_a_duplicate_reaudit_record_key_is_rejected_in_either_runner_layout(self):
        receipt, predecessor, member = self.closure_edge_receipt("duplicate-record-key", duplicate_verdict=True)
        self.assert_edge_rejected_in_both_layouts(receipt, predecessor, member)

    def test_the_standalone_record_shape_and_json_parser_match_the_validator(self):
        real = land.load_audit_closure_module()
        alone = self.standalone_land()
        fallback = alone.load_audit_closure_module()
        base = {"schema_id": real.REAUDIT_RECORD_SCHEMA, "reaudit_id": "audit", "closure_id": "closure",
                "line": 1, "row_sha256": "0" * 64, "recheck_commit": "0" * 40,
                "verdict": "resolved_differently", "status_now": "repaired", "claim": "claim",
                "rationale": "rationale", "dependencies": ["Plans/A.md"],
                "dependency_hashes_at_recheck": {"Plans/A.md": "0" * 64},
                "evidence": [{"ref": "Plans/A.md", "quote": "twelve characters or more"}],
                "stale_hashes_at_recheck": [{"group": "owner_evidence_hashes", "ref": "Plans/A.md", "stored": "0" * 64}],
                "stale_ref_dispositions": [{"ref": "Plans/A.md", "disposition": "dependency",
                                            "anchors": ["Plans/A.md"], "note": "note"}],
                "reviews": {"worker": {"evidence_path": "Plans/evidence.json", "evidence_sha256": "0" * 64}}}
        mutations = [
            {"status_now": 42},
            {"later_closure_id": 42},
            {"fix": "not-an-object"},
            {"fix": {"description": 42}},
            {"dependency_hashes_at_recheck": {"Plans/A.md": 123}},
            {"evidence": ["not-an-object"]},
            {"evidence": [{"ref": "Plans/A.md"}]},
            {"evidence": [{"ref": "Plans/A.md", "quote": 42}]},
            {"stale_hashes_at_recheck": [{"group": "owner_evidence_hashes", "ref": "Plans/A.md"}]},
            {"stale_ref_dispositions": [{"ref": "Plans/A.md", "disposition": 42}]},
            {"stale_ref_dispositions": [{"ref": "Plans/A.md", "disposition": "dependency", "anchors": "Plans/A.md"}]},
            {"reviews": {"worker": "not-an-object"}},
            {"reviews": {"worker": {"evidence_path": 42}}},
            {"owner_decision": {"rule": "split_majority_of_three"}},
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                record = {**base, **mutation}
                self.assertEqual(fallback.reaudit_record_shape_problems(record),
                                 real.reaudit_record_shape_problems(record))
                self.assertNotEqual(real.reaudit_record_shape_problems(record), [])
        duplicate = '{"verdict":"not_supported","verdict":"resolved_differently"}'
        with self.assertRaises(Exception):
            fallback.strict_json_loads(duplicate)
        with self.assertRaises(Exception):
            real.strict_json_loads(duplicate)
        with self.assertRaises(Exception):
            fallback.strict_json_loads('{"value": NaN}')
        with self.assertRaises(Exception):
            real.strict_json_loads('{"value": NaN}')

    def test_a_u2028_registry_string_cannot_shift_a_reopened_row_onto_another_rows_staleness(self):
        self.commit_marked_checker()
        registry = [
            {"closure_id": "wrapped-closure", "finding_key": "wrapped", "closure_status": "repaired",
             "closure_reason": "before\u2028after"},
            {"closure_id": "reopened-closure", "finding_key": "reopened", "closure_status": "reopened",
             "hashes": {"owner_evidence_hashes": {"Plans/Other.md": "0" * 64}}},
            {"closure_id": "unrelated-closure", "finding_key": "unrelated", "closure_status": "repaired",
             "hashes": {"owner_evidence_hashes": {"Plans/A.md": "0" * 64}}},
        ]
        self.put(land.CLOSURE_REGISTRY, "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
                                                for row in registry))
        self.assertIn("\u2028", (self.shared / land.CLOSURE_REGISTRY).read_text(encoding="utf-8"))
        self.base = self.commit("registry at the batch-start")
        predecessor = self.commit("u2028 predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "member edit\n")
        member = self.commit("u2028 member")
        stale = {"error": "audit_closure_validator_error", "path": land.CLOSURE_REGISTRY,
                 "detail": (f"{land.CLOSURE_REGISTRY}:3: owner_evidence_hashes for Plans/A.md is stale "
                            f"(stored {'0' * 64}, current {'f' * 64})")}
        aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY, "row_count": 1,
                     "rows": [{"closure_id": "reopened-closure", "finding_key": "reopened", "line": 2}]}
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
        m2 = self.closure_rows_pair("u2028", predecessor, member, [stale], [stale, aggregate],
                                    new_rows=[key], new_counts={bucket: 1})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("stale on no file this landing touched", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn("stale on no file this landing touched", refusal)
        parsed = {row["closure_id"]: row["_line"] for row in land.BatchEvidence(
            self.shared, member, self.base, (), [], []).registry_rows(member)}
        self.assertEqual((parsed["reopened-closure"], parsed["unrelated-closure"]), (2, 3))

    def test_an_exported_reopened_row_on_another_registry_line_is_not_excused(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture("Plans/A.md")
        exports_list[0]["document"]["report"]["failures"][0]["rows"][0]["line"] = 2
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("different registry line", reasons[0])

    def test_a_registry_self_anchor_excludes_its_own_row_in_staleness_fallback(self):
        module = land.load_audit_closure_module()
        ref = f"{land.CLOSURE_REGISTRY}#jsonlset=finding_key=sfk-1"
        row = {"closure_id": "CL-2", "finding_key": "sfk-1", "closure_status": "repaired", "reaudit": {},
               "hashes": {"hash_scope": module.ANCHOR_SCOPE,
                          "registry_self_anchor": {"path": land.CLOSURE_REGISTRY, "scope": module.REGISTRY_SELF_ANCHOR_SCOPE},
                          "owner_evidence_hashes": {ref: module.sha256_text("[]")}}}
        self.write_registry([row])
        head = self.commit("self anchor fixture")
        evidence = self.evidence([], [], head, head, {land.CLOSURE_REGISTRY})
        self.assertEqual(evidence.registry_staleness_hits([row]), [])

    def test_a_registry_self_marked_row_gets_no_staleness_fallback_on_both_routes(self):
        self.commit_marked_checker()
        self.put("Plans/A.md", "# A\nold\n")
        module = land.load_audit_closure_module()
        row = {"closure_id": "self-marked", "finding_key": "finding", "closure_status": "reopened", "reaudit": {},
               "hashes": {"hash_scope": module.ANCHOR_SCOPE,
                          "registry_self_anchor": {"path": land.CLOSURE_REGISTRY, "scope": module.REGISTRY_SELF_ANCHOR_SCOPE},
                          "owner_evidence_hashes": {"Plans/A.md#section=A": "0" * 64}}}
        self.write_registry([row])
        self.base = self.commit("self-marked batch-start")
        predecessor = self.commit("self-marked predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "# A\nnew\n")
        member = self.commit("self-marked member")
        aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                     "rows": [{"closure_id": "self-marked", "finding_key": "finding", "line": 1}], "row_count": 1}
        key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        m2 = self.closure_rows_pair("self-marked", predecessor, member, [], [aggregate],
                                    new_rows=[key], new_counts={bucket: 1})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("stale on no file this landing touched", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn("stale on no file this landing touched", refusal)

    def test_unmarked_registry_batch_successors_get_no_staleness_fallback_on_both_routes(self):
        self.commit_marked_checker()
        self.put("Plans/A.md", "# A\nold\n")
        module = land.load_audit_closure_module()
        t1 = {"closure_id": "CL-1", "finding_key": "f1", "closure_status": "reopened",
              "hashes": {"owner_evidence_hashes": {"Plans/Untouched.md": "0" * 64}}}
        t2 = {"closure_id": "CL-X", "finding_key": "f1", "closure_status": "reopened",
              "hashes": {"owner_evidence_hashes": {"Plans/Untouched.md": "0" * 64}}}
        self.write_registry([t1, t2])
        self.base = self.commit("unmarked batch start")
        predecessor = self.commit("unmarked batch predecessor")
        self.set_main(predecessor)
        recheck = predecessor
        reg_ref = f"{land.CLOSURE_REGISTRY}#jsonlset=finding_key=f1"
        sec_ref = "Plans/A.md#section=A"
        records = []
        successors = []
        for idx, (target, cid) in enumerate(((t1, "CL-2"), (t2, "CL-3")), 1):
            row_digest = module.sha256_text(json.dumps(target, separators=(",", ":")))
            deps = [reg_ref, sec_ref] if idx == 1 else [sec_ref]
            snap = {ref: "0" * 64 for ref in deps}
            record = {"schema_id": module.REAUDIT_RECORD_SCHEMA, "reaudit_id": "batch-reaudit",
                      "closure_id": target["closure_id"], "line": idx, "row_sha256": row_digest,
                      "recheck_commit": recheck, "verdict": "resolved_differently", "status_now": "repaired",
                      "claim": "batch claim", "rationale": "batch rationale", "dependencies": deps,
                      "dependency_hashes_at_recheck": snap, "evidence": [],
                      "stale_hashes_at_recheck": [], "stale_ref_dispositions": [], "reviews": {}}
            records.append(record)
            successors.append({
                "closure_id": cid, "finding_key": "f1", "closure_status": "repaired",
                "closed_by_audit_id": "batch-reaudit",
                "supersedes": {"closure_id": target["closure_id"], "line": idx, "row_sha256": row_digest},
                "reaudit": {"reaudit_id": "batch-reaudit", "record": self.REAUDIT_RECORDS,
                            "record_sha256": module.reaudit_record_sha256(record),
                            "recheck_commit": recheck, "outcome": "resolved_differently"},
                "hashes": {"hash_scope": module.ANCHOR_SCOPE, "owner_evidence_hashes": snap},
            })
        self.put(self.REAUDIT_RECORDS, "".join(json.dumps(rec) + "\n" for rec in records))
        self.write_registry([t1, t2, *successors])
        self.put("Plans/A.md", "# A\nnew\n")
        member = self.commit("unmarked batch member")
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        for slug, target_id, line in (("direct-reg-pin", "CL-1", 1), ("sibling-reg-pin", "CL-X", 2)):
            with self.subTest(case=slug):
                aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                             "rows": [{"closure_id": target_id, "finding_key": "f1", "line": line}], "row_count": 1}
                key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
                m2 = self.closure_rows_pair(f"unmarked-batch-{slug}", predecessor, member, [], [aggregate],
                                            new_rows=[key], new_counts={bucket: 1})
                for checkout in (predecessor, member):
                    self.git(self.shared, "checkout", "-q", checkout)
                    code, out, refusal = self.both_routes(m2, predecessor, member)
                    self.assertEqual(code, 1, out)
                    self.assertIn("stale on no file this landing touched", out)
                    self.assertNotIn("excused by the reopened closure-row rule", out)
                    self.assertIsNotNone(refusal)
                    self.assertIn("stale on no file this landing touched", refusal)
        self.git(self.shared, "checkout", "-q", "main")

    def test_unmarked_reopened_registry_batch_row_without_successor_knocks_out_on_both_routes(self):
        self.commit_marked_checker()
        self.put("Plans/A.md", "# A\nold\n")
        module = land.load_audit_closure_module()
        t1 = {"closure_id": "CL-0A", "finding_key": "f1", "closure_status": "repaired",
              "hashes": {"owner_evidence_hashes": {"Plans/Untouched.md": "0" * 64}}}
        t2 = {"closure_id": "CL-0B", "finding_key": "f1", "closure_status": "repaired",
              "hashes": {"owner_evidence_hashes": {"Plans/Untouched.md": "0" * 64}}}
        self.write_registry([t1, t2])
        recheck = self.commit("unmarked control recheck")
        reg_ref = f"{land.CLOSURE_REGISTRY}#jsonlset=finding_key=f1"
        sec_ref = "Plans/A.md#section=A"
        records = []
        reopened = []
        for idx, (target, cid) in enumerate(((t1, "CL-1"), (t2, "CL-2")), 1):
            row_digest = module.sha256_text(json.dumps(target, separators=(",", ":")))
            deps = [reg_ref, sec_ref]
            snap = {ref: "0" * 64 for ref in deps}
            record = {"schema_id": module.REAUDIT_RECORD_SCHEMA, "reaudit_id": "control-reaudit",
                      "closure_id": target["closure_id"], "line": idx, "row_sha256": row_digest,
                      "recheck_commit": recheck, "verdict": "not_supported", "status_now": None,
                      "fix": {"description": "reopen"}, "claim": "control claim", "rationale": "control rationale",
                      "dependencies": deps, "dependency_hashes_at_recheck": snap, "evidence": [],
                      "stale_hashes_at_recheck": [], "stale_ref_dispositions": [], "reviews": {}}
            records.append(record)
            reopened.append({
                "closure_id": cid, "finding_key": "f1", "closure_status": "reopened",
                "closed_by_audit_id": "control-reaudit",
                "supersedes": {"closure_id": target["closure_id"], "line": idx, "row_sha256": row_digest},
                "reaudit": {"reaudit_id": "control-reaudit", "record": self.REAUDIT_RECORDS,
                            "record_sha256": module.reaudit_record_sha256(record),
                            "recheck_commit": recheck, "outcome": "not_supported"},
                "hashes": {"hash_scope": module.ANCHOR_SCOPE, "owner_evidence_hashes": snap},
            })
        self.put(self.REAUDIT_RECORDS, "".join(json.dumps(rec) + "\n" for rec in records))
        self.write_registry([t1, t2, *reopened])
        self.base = self.commit("unmarked control batch-start")
        predecessor = self.commit("unmarked control predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "# A\nnew\n")
        member = self.commit("unmarked control member")
        aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                     "rows": [{"closure_id": "CL-1", "finding_key": "f1", "line": 3}], "row_count": 1}
        key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        m2 = self.closure_rows_pair("unmarked-control", predecessor, member, [], [aggregate],
                                    new_rows=[key], new_counts={bucket: 1})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("stale on no file this landing touched", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn("stale on no file this landing touched", refusal)

    def test_a_registry_file_anchor_gets_no_staleness_fallback(self):
        module = land.load_audit_closure_module()
        ref = f"{land.CLOSURE_REGISTRY}#jsonlset=finding_key=finding"
        row = {"closure_id": "registry-ref", "finding_key": "finding", "closure_status": "reopened",
               "hashes": {"hash_scope": module.ANCHOR_SCOPE, "owner_evidence_hashes": {ref: "0" * 64}}}
        self.write_registry([row])
        head = self.commit("registry anchor fixture")
        evidence = self.evidence([], [], head, head, {land.CLOSURE_REGISTRY})
        self.assertEqual(evidence.registry_staleness_hits([row]), [])

    def test_a_whole_file_closure_registry_pin_gets_no_staleness_fallback_in_either_scope_on_both_routes(self):
        module = land.load_audit_closure_module()
        initial = self.rev("HEAD")
        for label, hashes in (
            ("legacy", {"owner_evidence_hashes": {land.CLOSURE_REGISTRY: "0" * 64}}),
            ("anchor-v1", {"hash_scope": module.ANCHOR_SCOPE,
                           "owner_evidence_hashes": {land.CLOSURE_REGISTRY: "0" * 64}}),
        ):
            with self.subTest(scope=label):
                self.git(self.shared, "reset", "-q", "--hard", initial)
                self.commit_marked_checker()
                row = {"closure_id": f"reg-whole-{label}", "finding_key": "finding",
                       "closure_status": "reopened", "hashes": hashes}
                self.write_registry([row])
                self.base = self.commit(f"reg whole {label} batch-start")
                predecessor = self.commit(f"reg whole {label} predecessor")
                self.set_main(predecessor)
                extra = {"closure_id": f"reg-extra-{label}", "finding_key": "other", "closure_status": "repaired"}
                self.write_registry([row, extra])
                member = self.commit(f"reg whole {label} member")
                aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                             "rows": [{"closure_id": row["closure_id"], "finding_key": "finding", "line": 1}],
                             "row_count": 1}
                key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
                bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
                m2 = self.closure_rows_pair(f"reg-whole-{label}", predecessor, member, [], [aggregate],
                                            new_rows=[key], new_counts={bucket: 1})
                code, out, refusal = self.both_routes(m2, predecessor, member)
                self.assertEqual(code, 1, out)
                self.assertIn("stale on no file this landing touched", out)
                self.assertNotIn("excused by the reopened closure-row rule", out)
                self.assertIsNotNone(refusal)
                self.assertIn("stale on no file this landing touched", refusal)

    def test_an_unknown_registry_hash_scope_gives_no_staleness_on_both_routes(self):
        self.commit_marked_checker()
        row = {"closure_id": "unknown-scope", "finding_key": "finding", "closure_status": "reopened",
               "hashes": {"hash_scope": "bogus.v99", "owner_evidence_hashes": {"Plans/A.md": "0" * 64}}}
        self.write_registry([row])
        self.base = self.commit("unknown-scope batch-start")
        predecessor = self.commit("unknown-scope predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "member edit\n")
        member = self.commit("unknown-scope member")
        aggregate = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                     "rows": [{"closure_id": "unknown-scope", "finding_key": "finding", "line": 1}], "row_count": 1}
        key = land.export_failure_key("audit-governance", "audit_closure", aggregate)
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        m2 = self.closure_rows_pair("unknown-scope", predecessor, member, [], [aggregate],
                                    new_rows=[key], new_counts={bucket: 1})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("stale on no file this landing touched", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn("stale on no file this landing touched", refusal)

    def test_legacy_and_anchored_registry_pins_use_their_own_hash_scope(self):
        module = land.load_audit_closure_module()
        self.put("Plans/Legacy.json", json.dumps({"evidence": 1, "adjacent": 2}) + "\n")
        head = self.commit("legacy hash fixture")
        whole = land.file_hash(self.shared / "Plans/Legacy.json")
        anchored = module.sha256_text(module.canonical_json(1))
        rows = [
            {"closure_id": "legacy", "hashes": {"owner_evidence_hashes": {"Plans/Legacy.json#json=/evidence": whole}}},
            {"closure_id": "anchored-current", "hashes": {"hash_scope": module.ANCHOR_SCOPE,
                 "owner_evidence_hashes": {"Plans/Legacy.json#json=/evidence": anchored}}},
            {"closure_id": "anchored-stale", "hashes": {"hash_scope": module.ANCHOR_SCOPE,
                 "owner_evidence_hashes": {"Plans/Legacy.json#json=/evidence": "0" * 64}}},
        ]
        evidence = self.evidence([], [], head, head, {"Plans/Legacy.json"})
        self.assertEqual(evidence.registry_staleness_hits(rows[:1]), [])
        self.assertEqual(evidence.registry_staleness_hits(rows[1:2]), [])
        self.assertEqual(evidence.registry_staleness_hits(rows[2:]), ["Plans/Legacy.json"])

    def test_a_verified_closing_leaf_alone_carries_the_reopened_rows_staleness(self):
        self.put("Plans/other.md", "other\n")
        target = {"closure_id": "old-closure", "finding_key": "finding", "closure_status": "reopened",
                  "hashes": {"owner_evidence_hashes": {"Plans/own.md": "0" * 64}}}
        dependency = "Plans/A.md#section=A"
        leaf = {"closure_id": "leaf-closure", "finding_key": "finding", "closure_status": "repaired",
                "hashes": {"owner_evidence_hashes": {dependency: self.anchor_hash_at(dependency, self.rev("HEAD"))}}}
        self.verified_edge(target, leaf)
        self.write_registry([target, leaf])
        self.base = self.commit("closure batch-start")
        predecessor = self.commit("closure predecessor")
        self.set_main(predecessor)
        self.put("Plans/own.md", "member edit\n")
        member = self.commit("closure member")
        evidence = self.evidence([], [], member, predecessor, set(land.changed_paths(self.shared, predecessor, member)))
        ok, why = evidence.reopened_row_excused({"closure_id": "old-closure", "finding_key": "finding", "line": 1})
        self.assertFalse(ok)
        self.assertIn("stale on no file this landing touched", why)

    def test_a_closing_successor_whose_edge_does_not_verify_gives_no_own_edit_staleness(self):
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.md#section=A", row_ref="src/untouched.txt",
            predecessor_text="# A\nold\n", member_text="# A\nnew\n")
        control = self.evidence(exports_list, previous_exports, member, predecessor,
                                set(land.changed_paths(self.shared, predecessor, member)))
        self.assertEqual(control.closure_comparison(), ("excused", []))
        self.git(self.shared, "reset", "-q", "--hard", self.base)
        predecessor, member, exports_list, previous_exports = self.closure_fixture(
            "Plans/A.md", edges=False, row_ref="src/untouched.txt")
        evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                 set(land.changed_paths(self.shared, predecessor, member)))
        state, reasons = evidence.closure_comparison()
        self.assertEqual(state, "invalid")
        self.assertIn("stale on no file this landing touched", reasons[0])

    def test_a_foreign_claimed_successor_gives_no_own_edit_staleness(self):
        for edges in (False, True):
            with self.subTest(edges=edges):
                self.git(self.shared, "reset", "-q", "--hard", self.base)
                predecessor, member, exports_list, previous_exports = self.closure_fixture(
                    "Plans/A.md", edges=edges, leaf_finding_key="another-finding", row_ref="src/untouched.txt")
                evidence = self.evidence(exports_list, previous_exports, member, predecessor,
                                         set(land.changed_paths(self.shared, predecessor, member)))
                state, reasons = evidence.closure_comparison()
                self.assertEqual(state, "invalid")
                self.assertIn("stale on no file this landing touched", reasons[0])
                self.assertEqual(evidence.closure_excuse_summary(), "")

    def retained_closure_pair(self, name, member_registry_line, member_export_line):
        self.commit_marked_checker()
        self.base = self.commit("checker at the batch-start")
        self.set_main(self.base)
        row = {"closure_id": "kept-closure", "finding_key": "kept-finding", "closure_status": "reopened"}
        filler = {"closure_id": "filler-closure", "finding_key": "filler-finding", "closure_status": "repaired"}
        self.write_registry([row])
        predecessor = self.commit("retained predecessor")
        self.set_main(predecessor)
        self.write_registry([filler] * (member_registry_line - 1) + [row] if member_registry_line > 1 else [row])
        self.put("src/unrelated.txt", "member edit\n")
        member = self.commit("retained member")
        command = "validate-audit-closure"
        old_failure = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                       "rows": [{"closure_id": "kept-closure", "finding_key": "kept-finding", "line": 1}],
                       "row_count": 1}
        new_failure = {**old_failure, "rows": [{"closure_id": "kept-closure", "finding_key": "kept-finding",
                                                "line": member_export_line}]}
        old_key = land.export_failure_key("audit-governance", "audit_closure", old_failure)
        new_key = land.export_failure_key("audit-governance", "audit_closure", new_failure)
        self.assertNotEqual(old_key, new_key)
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        m2 = self.closure_rows_pair(name, predecessor, member, [old_failure], [new_failure],
                                    old_rows=[old_key], new_rows=[new_key],
                                    old_counts={bucket: 1}, new_counts={bucket: 1})
        return self.both_routes(m2, predecessor, member), old_key, new_key

    def test_a_reopened_aggregate_on_another_path_with_extra_fields_or_no_rows_knocks_out(self):
        self.commit_marked_checker()
        self.base = self.commit("checker at the batch-start")
        self.set_main(self.base)
        self.write_registry([{"closure_id": "kept-closure", "finding_key": "kept-finding", "closure_status": "reopened"}])
        predecessor = self.commit("shape predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "member edit\n")
        member = self.commit("shape member")
        row = {"closure_id": "kept-closure", "finding_key": "kept-finding", "line": 1}
        old_failure = {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                       "rows": [row], "row_count": 1}
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        cases = {
            "another path": ([old_failure], {**old_failure, "path": "Plans/OTHER.jsonl"}, "not the registry's"),
            "extra field": ([old_failure], {**old_failure, "extra": "tamper"}, "not the registry's"),
            "no rows": ([], {**old_failure, "rows": [], "row_count": 0}, "with no rows"),
        }
        for name, (previous_failures, new_failure, reason) in cases.items():
            with self.subTest(name=name):
                old_keys = [land.export_failure_key("audit-governance", "audit_closure", failure)
                            for failure in previous_failures]
                new_key = land.export_failure_key("audit-governance", "audit_closure", new_failure)
                new_bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{new_failure['path']}"
                m2 = self.closure_rows_pair(f"shape-{name.replace(' ', '-')}", predecessor, member, previous_failures,
                                            [new_failure], old_rows=old_keys, new_rows=[new_key],
                                            old_counts={bucket: len(old_keys)} if old_keys else {},
                                            new_counts={new_bucket: 1})
                code, out, refusal = self.both_routes(m2, predecessor, member)
                self.assertEqual(code, 1, out)
                self.assertIn("TRIGGER batch_rows_differ", out)
                self.assertNotIn(f"excused by the reopened closure-row rule: {new_key}", out)
                self.assertIsNotNone(refusal)

    def closure_consistency_case(self, name, old_export_rows, new_export_rows, old_report_keys, new_report_keys):
        rows = [
            {"closure_id": "R1", "finding_key": "F1", "closure_status": "reopened", "owner_docs": ["Plans/Pinned.md"]},
            {"closure_id": "R2", "finding_key": "F2", "closure_status": "reopened", "owner_docs": ["Plans/Pinned.md"]},
        ]
        self.write_registry(rows)
        self.put("Plans/Pinned.md", "before\n")
        self.put(land.PNC019_RECEIPT, json.dumps({"source_hashes": {"Plans/Pinned.md": "1" * 64}}) + "\n")
        predecessor = self.commit("closure consistency predecessor")
        self.set_main(predecessor)
        self.put("Plans/Pinned.md", "member edit\n")
        member = self.commit("closure consistency member")
        def aggregate(export_rows):
            return {"error": "audit_closure_reopened_rows_present", "path": land.CLOSURE_REGISTRY,
                    "rows": export_rows, "row_count": len(export_rows)}
        old_failure = aggregate(old_export_rows)
        new_failure = aggregate(new_export_rows)
        key1 = land.export_failure_key("audit-governance", "audit_closure", old_failure)
        key2 = land.export_failure_key("audit-governance", "audit_closure", new_failure)
        keys = {"old": key1, "new": key2}
        old_keys = [keys[item] for item in old_report_keys]
        new_keys = [keys[item] for item in new_report_keys]
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        m2 = self.closure_rows_pair(name, predecessor, member, [old_failure], [new_failure],
                                    old_rows=old_keys, new_rows=new_keys,
                                    old_counts={bucket: len(old_keys)} if old_keys else {},
                                    new_counts={bucket: len(new_keys)} if new_keys else {})
        return self.both_routes(m2, predecessor, member)

    def test_closure_row_report_keys_must_agree_with_the_bound_aggregates(self):
        r1 = {"closure_id": "R1", "finding_key": "F1", "line": 1}
        r2 = {"closure_id": "R2", "finding_key": "F2", "line": 2}
        cases = [
            ("drop-same", [r1], [r1], ["old"], []),
            ("keep-old-plus-new", [r1], [r1, r2], ["old"], ["old", "new"]),
            ("drop-old-no-new", [r1], [r1, r2], ["old"], []),
        ]
        for name, old_export, new_export, old_keys, new_keys in cases:
            with self.subTest(name=name):
                self.git(self.shared, "reset", "-q", "--hard", self.base)
                code, out, refusal = self.closure_consistency_case(name, old_export, new_export, old_keys, new_keys)
                self.assertEqual(code, 1, out)
                self.assertIn("contradicts the bound validate-audit-closure export", out)
                self.assertIsNotNone(refusal)

    def concepts_receipt(self, name, head, concepts_base):
        report = self.report_file(f"{name}.concepts.json", "{}")
        record = {"schema": 2, "host": "nas1", "kind": land.CONCEPTS_ONLY, "head": head, "base": self.base,
                  "exit_code": 0, "report": str(report), "report_sha256": land.file_hash(report),
                  "concepts_base": concepts_base, "shard_exit_code": 0}
        path = self.reports / f"{name}.record.json"
        land.write_json(path, record)
        return path

    def test_concepts_only_members_read_every_older_receipt_before_either_judgment(self):
        self.put("Concepts/a.html", "a\n")
        member1 = self.commit("concepts member 1")
        self.put("Concepts/b.html", "b\n")
        member2 = self.commit("concepts member 2")
        self.set_main(member2)
        self.put("Concepts/c.html", "c\n")
        member3 = self.commit("concepts member 3")
        first = self.concepts_receipt("concepts-1", member1, self.base)
        second = self.concepts_receipt("concepts-2", member2, member1)
        third = self.concepts_receipt("concepts-3", member3, member2)
        self.holder(start=self.base, rows=[f"fix/a {member1} {first}", f"fix/b {member2} {second}"])
        for readable in (True, False):
            with self.subTest(readable=readable):
                if not readable:
                    first.write_text("{", encoding="utf-8")
                judged = []
                with patch.object(land, "require_concepts_batch", side_effect=lambda *args: judged.append(args)):
                    code, out = self.batch_check("--receipt", third, "--repo", self.shared, "--lock-dir", self.lock)
                    rows, malformed = land.batch_rows(land.holder_verdict(self.lock)["fields"])
                    self.assertEqual(malformed, [])
                    verified = None
                    try:
                        land.require_batch_judgment(self.shared, self.base, member3, member2,
                                                    json.loads(third.read_text(encoding="utf-8")), rows, 3,
                                                    receipt_folder=third.parent)
                    except land.Refusal as exc:
                        verified = str(exc)
                self.assertEqual((code, len(judged)), (0, 2) if readable else (1, 0), out + self.stderr)
                self.assertEqual(verified is None, readable, verified)
                if not readable:
                    self.assertIn(f"its receipt {first} cannot be read", out + self.stderr)
                    self.assertIn(f"its receipt {first} cannot be read", verified)

    def test_check_topic_forwards_the_renewed_certificate_and_refuses_it_for_the_light_check(self):
        self.put("scripts/a.py", "a\n")
        head = self.commit("full topic")
        self.git(self.shared, "branch", "-f", "fix/full", head)
        seen = []

        class FreeHost:
            def __init__(self, *args):
                pass

            def until_free(self):
                pass

        with (patch.object(land, "origin_refs", return_value={land.MAIN_REF: self.base}),
              patch.object(land, "host_check_admission"), patch.object(land, "HostWait", FreeHost),
              patch.object(land, "require_concepts_diff"),
              patch.object(land, "pinned_check", side_effect=lambda *args, **kwargs: seen.append(kwargs))):
            for asked in ({}, {"renewed_certificate": "/mnt/renewed"}):
                self.assertEqual(land.check_topic(self.shared, "fix/full", "nas1", **asked), 0)
                self.assertEqual(seen.pop().get("renewed_certificate"), asked.get("renewed_certificate"))
            with self.assertRaisesRegex(land.Refusal, "renewed certificate"):
                land.check_topic(self.shared, "fix/full", "nas1", concepts_only=True, renewed_certificate="/mnt/renewed")
        self.assertEqual(seen, [])

    def test_a_retained_reopened_row_that_moved_with_the_registry_stays(self):
        (code, out, refusal), old_key, new_key = self.retained_closure_pair("line-move", 3, 3)
        self.assertEqual(code, 0, out)
        self.assertNotIn("TRIGGER ", out)
        self.assertIn(f"excused by the reopened closure-row rule: {new_key}", out)
        self.assertIn(f"excused by the reopened closure-row rule: {old_key}", out)
        self.assertIsNone(refusal)

    def test_a_retained_reopened_row_whose_exported_line_disagrees_with_the_registry_knocks_out(self):
        (code, out, refusal), _old_key, new_key = self.retained_closure_pair("line-lie", 1, 3)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn("different registry line (3)", out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn("different registry line (3)", refusal)

    def test_a_historical_snapshot_row_is_excused_only_by_the_export_row_with_its_identity(self):
        self.commit_marked_checker()
        self.base = self.commit("checker at the batch-start")
        self.set_main(self.base)
        predecessor, member, run = self.prepare_snapshot_commits(True)
        command = "validate-plan-migration"
        path = "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json"
        error = "historical_successor_terminal_current_snapshot_invalid"
        bucket = f"audit-governance|plan_migration|{error}|{path}"
        row_failure = {"error": error, "path": path, "historical_run_id": "pds-20260611-002-atomize-planunits",
                       "terminal_run_id": "other-run", "terminal_failure_count": 3,
                       "terminal_failure_errors": []}
        export_failure = {**row_failure, "terminal_run_id": run}
        key = land.export_failure_key("audit-governance", "plan_migration", row_failure)
        self.assertNotEqual(key, land.export_failure_key("audit-governance", "plan_migration", export_failure))
        m1 = self.member("m1-other-identity", head=predecessor,
                         totals={"audit-governance/plan_migration": 0}, counts={},
                         subchecks={"audit-governance/plan_migration": {"reported": 0, "complete": True, "rows": []}},
                         bound_exports={f"{command}.json": self.export_doc(command, [])})
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = self.member("m2-other-identity", head=member,
                         totals={"audit-governance/plan_migration": 1}, counts={bucket: 1},
                         subchecks={"audit-governance/plan_migration": {
                             "reported": 1, "complete": True, "rows": [self.row(key)]}},
                         bound_exports={f"{command}.json": self.export_doc(command, [export_failure])})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(key, out)
        self.assertNotIn("excused by the snapshot-lag rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn(key, refusal)

    def test_two_closure_exports_without_a_reopened_aggregate_excuse_no_reopened_key(self):
        self.commit_marked_checker()
        self.base = self.commit("checker at the batch-start")
        predecessor = self.commit("no-aggregate predecessor")
        self.set_main(predecessor)
        self.put("Plans/A.md", "member edit\n")
        member = self.commit("no-aggregate member")
        bucket = f"audit-governance|audit_closure|audit_closure_reopened_rows_present|{land.CLOSURE_REGISTRY}"
        key = f"{bucket}|{'c' * 12}"
        m2 = self.closure_rows_pair("no-aggregate", predecessor, member, [], [], new_rows=[key],
                                    new_counts={bucket: 1})
        code, out, refusal = self.both_routes(m2, predecessor, member)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(key, out)
        self.assertNotIn("excused by the reopened closure-row rule", out)
        self.assertIsNotNone(refusal)
        self.assertIn(key, refusal)

    def snapshot_exact_shape_receipt(self, name, direction, opposite_shape, opposite_document=None, commits=None):
        predecessor, member, run = commits or self.prepare_snapshot_commits(checker=True)
        command = "validate-plan-migration"
        exact_error = "current_snapshot_inventory_json_exact_mismatch"
        exact_path = f"Plans/.plan_migration/{run}/inventory.json"
        bucket = f"plan-migration-validate||{exact_error}|{exact_path}"
        exact_key = f"{bucket}|-"
        direct = {"error": exact_error, "path": exact_path}
        historical = {"error": "historical_successor_terminal_current_snapshot_invalid",
                      "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
                      "historical_run_id": "pds-20260611-002-atomize-planunits",
                      "terminal_run_id": run, "terminal_failure_count": 1,
                      "terminal_failure_errors": [exact_error]}
        present = [direct, historical]
        if opposite_shape == "string-terminal-kinds":
            opposite = [{**historical, "terminal_failure_errors": exact_error}]
        elif opposite_shape == "object-terminal-kinds":
            opposite = [{**historical, "terminal_failure_errors": [{"error": exact_error}]}]
        elif opposite_shape == "mixed-terminal-kinds":
            opposite = [{**historical, "terminal_failure_errors": ["other_kind", [exact_error]]}]
        elif opposite_shape == "missing-terminal-run":
            opposite = [{key: value for key, value in historical.items() if key != "terminal_run_id"}]
        elif opposite_shape == "list-terminal-run":
            opposite = [{**historical, "terminal_run_id": [run]}]
        elif opposite_shape == "non-object-failure":
            opposite = [None]
        elif opposite_shape == "list-typed-path":
            opposite = [{"error": exact_error, "path": [exact_path]}]
        elif opposite_shape == "detail-extra":
            opposite = [{"error": exact_error, "path": exact_path, "detail": "x"}]
        elif opposite_shape == "sha-extra":
            opposite = [{"error": exact_error, "path": exact_path, "expected_sha256": "a" * 64}]
        elif opposite_shape == "noncanonical-path":
            opposite = [{"error": exact_error, "path": f"Plans/.plan_migration/{run}/./inventory.json"}]
        elif opposite_shape == "volatile-extra":
            opposite = [{"error": exact_error, "path": exact_path,
                         "generated_at_utc": "2026-12-06T00:00:00Z"}]
        elif opposite_shape == "terminal-list-covers":
            opposite = [historical]
        else:
            opposite = []
        if opposite_document is None:
            opposite_document = self.export_doc(command, opposite)
            if opposite_shape == "timed-out-with-report":
                opposite_document["timed_out"] = True
            elif opposite_shape == "error-with-report":
                opposite_document["error"] = "boom"
        dropped = direction == "dropped"
        previous_failures, now_failures = (present, opposite) if dropped else (opposite, present)
        previous_rows = [exact_key] if dropped else []
        now_rows = [] if dropped else [exact_key]

        def one_side(side, head, failures, rows):
            document = opposite_document if failures is opposite else self.export_doc(command, failures)
            folder = Path(tempfile.mkdtemp(prefix=f"{side}-{name}-{direction}-{opposite_shape}-", dir=self.root))
            record = self.member(f"{side}-{name}-{direction}-{opposite_shape}", head=head,
                                 totals={"plan-migration-validate/": len(rows)},
                                 counts={bucket: len(rows)} if rows else {},
                                 subchecks={"plan-migration-validate/": {
                                     "reported": len(rows), "complete": True,
                                     "rows": [self.row(key) for key in rows]}},
                                 bound_exports={f"{command}.json": document}, folder=folder)
            record_path = Path(record)
            receipt_document = json.loads(record_path.read_text(encoding="utf-8"))
            for entry in receipt_document.get("export_reports", []):
                source = Path(entry["path"])
                target = source.with_name(f"{command}.json")
                if source != target:
                    source.rename(target)
                    entry["path"] = str(target)
            record_path.write_text(json.dumps(receipt_document), encoding="utf-8")
            return record

        m1 = one_side("m1", predecessor, previous_failures, previous_rows)
        self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
        m2 = one_side("m2", member, now_failures, now_rows)
        return m2, predecessor, member, exact_key

    def snapshot_exact_shape_pair(self, name, direction, opposite_shape):
        m2, predecessor, member, exact_key = self.snapshot_exact_shape_receipt(name, direction, opposite_shape)
        return self.both_routes(m2, predecessor, member), exact_key

    def assert_snapshot_exact_shape_rejection(self, result, exact_key):
        code, out, refusal = result
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_rows_differ", out)
        self.assertIn(exact_key, out)
        self.assertNotIn(f"excused by the snapshot-lag rule: {exact_key}", out)
        self.assertIsNotNone(refusal)
        self.assertIn(exact_key, refusal)

    def assert_snapshot_exact_shape_rejected(self, shape, direction):
        m2, predecessor, member, exact_key = self.snapshot_exact_shape_receipt(f"r7a-{shape}", direction, shape)
        for layout in ("adjacent", "standalone"):
            with self.subTest(layout=layout):
                if layout == "adjacent":
                    result = self.both_routes(m2, predecessor, member)
                else:
                    result = self.standalone_both_routes(self.standalone_land(), m2, predecessor, member)
                self.assert_snapshot_exact_shape_rejection(result, exact_key)

    def assert_snapshot_exact_shape_allowed(self, shape, direction):
        (code, out, refusal), exact_key = self.snapshot_exact_shape_pair(f"r7a-{shape}", direction, shape)
        self.assertEqual(code, 0, out)
        self.assertIn(f"excused by the snapshot-lag rule: {exact_key}", out)
        self.assertIsNone(refusal)

    def test_a_string_typed_terminal_kind_list_proves_no_added_snapshot_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("string-terminal-kinds", "added")

    def test_a_string_typed_terminal_kind_list_proves_no_dropped_snapshot_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("string-terminal-kinds", "dropped")

    def test_a_non_object_snapshot_export_failure_proves_no_added_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("non-object-failure", "added")

    def test_a_non_object_snapshot_export_failure_proves_no_dropped_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("non-object-failure", "dropped")

    def test_a_terminal_kind_list_of_objects_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("object-terminal-kinds", "added")

    def test_a_terminal_kind_list_of_objects_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("object-terminal-kinds", "dropped")

    def test_a_mixed_or_nested_terminal_kind_list_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("mixed-terminal-kinds", "added")

    def test_a_mixed_or_nested_terminal_kind_list_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("mixed-terminal-kinds", "dropped")

    def test_a_missing_terminal_run_id_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("missing-terminal-run", "added")

    def test_a_missing_terminal_run_id_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("missing-terminal-run", "dropped")

    def test_a_list_terminal_run_id_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("list-terminal-run", "added")

    def test_a_list_terminal_run_id_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("list-terminal-run", "dropped")

    def test_a_genuinely_empty_opposite_snapshot_export_proves_an_added_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_allowed("empty-export", "added")

    def test_a_genuinely_empty_opposite_snapshot_export_proves_a_dropped_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_allowed("empty-export", "dropped")

    def test_a_covering_terminal_kind_list_refuses_an_added_snapshot_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("terminal-list-covers", "added")

    def test_a_covering_terminal_kind_list_refuses_a_dropped_snapshot_absence_on_both_routes(self):
        self.assert_snapshot_exact_shape_rejected("terminal-list-covers", "dropped")

    def wrong_json_values(self, correct):
        values = (("null", None), ("boolean", True), ("number", 1), ("string", "wrong"), ("array", []), ("object", {}))
        return [(kind, value) for kind, value in values if kind != correct]

    def mutate_json_value(self, document, path, replacement, remove=False):
        changed = json.loads(json.dumps(document))
        target = changed
        for part in path[:-1]:
            target = target[part]
        if remove:
            target.pop(path[-1])
        else:
            target[path[-1]] = replacement
        return changed

    def test_every_strict_migration_export_shape_mutation_is_judged_alone(self):
        predecessor, member, run = self.prepare_snapshot_commits(checker=True)
        command = "validate-plan-migration"
        target_error = "current_snapshot_inventory_json_exact_mismatch"
        other_error = "current_snapshot_pilot_report_json_exact_mismatch"
        other_path = f"Plans/.plan_migration/{run}/pilot_report.json"
        other_direct = {"error": other_error, "path": other_path}
        historical = {"error": "historical_successor_terminal_current_snapshot_invalid",
                      "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
                      "historical_run_id": "pds-20260611-002-atomize-planunits",
                      "terminal_run_id": "other-run", "terminal_failure_count": 1,
                      "terminal_failure_errors": ["other_kind"]}
        genuine = self.export_doc(command, [other_direct, historical])
        for direction in ("added", "dropped"):
            for layout in ("adjacent", "standalone"):
                with self.subTest(control=True, direction=direction, layout=layout):
                    m2, predecessor, member, exact_key = self.snapshot_exact_shape_receipt(
                        "strict-control", direction, "custom", genuine, (predecessor, member, run))
                    if layout == "adjacent":
                        result = self.both_routes(m2, predecessor, member)
                    else:
                        result = self.standalone_both_routes(self.standalone_land(), m2, predecessor, member)
                    code, out, refusal = result
                    self.assertEqual(code, 0, out)
                    self.assertIn(f"excused by the snapshot-lag rule: {exact_key}", out)
                    self.assertIsNone(refusal)
        fields = [
            (("argv",), "array", True),
            (("argv", 0), "string", True), (("argv", 1), "string", True), (("argv", 2), "string", True),
            (("argv", 3), "string", True), (("argv", 4), "string", True),
            (("timed_out",), "boolean", True), (("error",), "null", True),
            (("elapsed_seconds",), "number", True), (("report",), "object", True),
            (("report", "schema_id"), "string", True), (("report", "run_id"), None, True),
            (("report", "status"), "string", True), (("report", "failures"), "array", True),
            (("report", "checks"), "object", True),
            (("report", "failures", 0), "object", False),
            (("report", "failures", 0, "path"), "string", True),
            (("report", "failures", 0, "error"), "string", True),
            (("report", "failures", 1, "historical_run_id"), "string", True),
            (("report", "failures", 1, "terminal_run_id"), "string", True),
            (("report", "failures", 1, "terminal_failure_count"), "number", True),
            (("report", "failures", 1, "terminal_failure_errors"), "array", True),
            (("report", "failures", 1, "terminal_failure_errors", 0), "string", False),
        ]
        cases = []
        for path, correct, removable in fields:
            if correct is not None:
                for wrong_kind, value in self.wrong_json_values(correct):
                    cases.append(("type", path, wrong_kind, value, False))
            if removable:
                cases.append(("remove", path, "missing", None, True))
        cases += [
            ("value", ("timed_out",), "true", True, False),
            ("value", ("argv", 0), "wrong-command", "validate-audit-closure", False),
            ("value", ("report", "schema_id"), "wrong-schema", "wrong", False),
            ("value", ("report", "status"), "wrong-status", "unknown", False),
            ("value", ("report", "failures", 0, "path"), "empty", "", False),
            ("value", ("report", "failures", 0, "error"), "empty", "", False),
            ("value", ("report", "failures", 1, "terminal_run_id"), "empty", "", False),
            ("value", ("report", "failures", 1, "terminal_failure_count"), "float", 1.5, False),
            ("value", ("report", "failures", 1, "terminal_failure_count"), "negative", -1, False),
            ("value", ("report", "failures", 1, "terminal_failure_errors"), "unsorted", ["z", "a"], False),
            ("value", ("report", "failures", 1, "terminal_failure_errors"), "duplicate", ["a", "a"], False),
        ]
        for index, (mode, path, label, value, remove) in enumerate(cases):
            with self.subTest(mode=mode, path=path, label=label):
                mutated = self.mutate_json_value(genuine, path, value, remove)
                m2, predecessor, member, exact_key = self.snapshot_exact_shape_receipt(
                    f"strict-mutant-{index}", "added", "custom", mutated, (predecessor, member, run))
                self.assert_snapshot_exact_shape_rejection(self.both_routes(m2, predecessor, member), exact_key)

    def test_a_timed_out_opposite_snapshot_export_with_a_report_proves_no_added_absence(self):
        self.assert_snapshot_exact_shape_rejected("timed-out-with-report", "added")

    def test_a_timed_out_opposite_snapshot_export_with_a_report_proves_no_dropped_absence(self):
        self.assert_snapshot_exact_shape_rejected("timed-out-with-report", "dropped")

    def test_an_errored_opposite_snapshot_export_with_a_report_proves_no_added_absence(self):
        self.assert_snapshot_exact_shape_rejected("error-with-report", "added")

    def test_an_errored_opposite_snapshot_export_with_a_report_proves_no_dropped_absence(self):
        self.assert_snapshot_exact_shape_rejected("error-with-report", "dropped")

    def test_a_list_typed_exact_failure_path_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("list-typed-path", "added")

    def test_a_list_typed_exact_failure_path_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("list-typed-path", "dropped")

    def test_a_detail_extra_on_an_exact_failure_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("detail-extra", "added")

    def test_a_detail_extra_on_an_exact_failure_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("detail-extra", "dropped")

    def test_a_sha_extra_on_an_exact_failure_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("sha-extra", "added")

    def test_a_sha_extra_on_an_exact_failure_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("sha-extra", "dropped")

    def test_a_noncanonical_exact_failure_path_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("noncanonical-path", "added")

    def test_a_noncanonical_exact_failure_path_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("noncanonical-path", "dropped")

    def test_a_volatile_extra_on_an_exact_failure_proves_no_added_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("volatile-extra", "added")

    def test_a_volatile_extra_on_an_exact_failure_proves_no_dropped_absence_in_either_runner_layout(self):
        self.assert_snapshot_exact_shape_rejected("volatile-extra", "dropped")

    def test_an_exact_mismatch_row_is_excused_only_on_its_kinds_own_artifact(self):
        predecessor, member, run = self.prepare_snapshot_commits(True)
        own = set(land.changed_paths(self.shared, predecessor, member))
        for artifact, excused in (("inventory.json", True), ("pilot_report.json", False),
                                  ("inventory.json.bak", False)):
            with self.subTest(artifact=artifact):
                error = "current_snapshot_inventory_json_exact_mismatch"
                path = f"Plans/.plan_migration/{run}/{artifact}"
                exports = [self.export_entry("validate-plan-migration", [{"error": error, "path": path}])]
                evidence = self.evidence(exports, [], member, predecessor, own)
                self.assertIs(evidence.snapshot_key_excused(f"plan-migration-validate||{error}|{path}|-"), excused)


    def test_an_exact_mismatch_counts_occurrences_of_its_kind_in_each_form(self):
        predecessor, member, run = self.prepare_snapshot_commits(True)
        own = set(land.changed_paths(self.shared, predecessor, member))
        error = "current_snapshot_inventory_json_exact_mismatch"
        path = f"Plans/.plan_migration/{run}/inventory.json"
        key = f"plan-migration-validate||{error}|{path}|-"
        hist_path = "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json"

        def historical(*kinds, terminal_run=None):
            return {"error": "historical_successor_terminal_current_snapshot_invalid", "path": hist_path,
                    "historical_run_id": "pds-20260611-002-atomize-planunits",
                    "terminal_run_id": terminal_run or run, "terminal_failure_count": len(kinds),
                    "terminal_failure_errors": list(kinds)}

        direct = {"error": error, "path": path}
        cases = (
            ("one terminal occurrence", [historical(error)], True),
            ("one direct row", [direct], True),
            ("one in each form", [direct, historical(error)], True),
            ("the kind twice in one terminal list", [historical(error, error)], False),
            ("the kind in two terminal lists", [historical(error), historical(error)], False),
            ("two direct rows of the kind", [direct, {"error": error, "path": path + ".copy"}], False),
            ("one direct and the kind twice in terminal lists", [direct, historical(error, error)], False),
            ("another run's terminal list", [historical(error, terminal_run="other-run")], False),
        )
        for name, failures, excused in cases:
            with self.subTest(name=name):
                exports = [self.export_entry("validate-plan-migration", failures)]
                evidence = self.evidence(exports, [], member, predecessor, own)
                self.assertIs(evidence.snapshot_key_excused(key), excused)

    def test_an_exact_mismatch_key_needs_its_export_rows_fingerprint_and_one_row_excuses_one_key(self):
        predecessor, member, run = self.prepare_snapshot_commits(True)
        own = set(land.changed_paths(self.shared, predecessor, member))
        error = "current_snapshot_inventory_json_exact_mismatch"
        path = f"Plans/.plan_migration/{run}/inventory.json"
        dash = f"plan-migration-validate||{error}|{path}|-"
        other = f"plan-migration-validate||{error}|{path}|deadbeef1234"
        hist = {"error": "historical_successor_terminal_current_snapshot_invalid",
                "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
                "historical_run_id": "pds-20260611-002-atomize-planunits",
                "terminal_run_id": run, "terminal_failure_count": 1, "terminal_failure_errors": [error]}
        direct = {"error": error, "path": path}
        evidence = self.evidence([self.export_entry("validate-plan-migration", [hist])], [], member, predecessor, own)
        self.assertFalse(evidence.snapshot_key_excused(other))
        self.assertTrue(evidence.snapshot_key_excused(dash))
        evidence = self.evidence([self.export_entry("validate-plan-migration", [direct])], [],
                                 member, predecessor, own)
        self.assertFalse(evidence.snapshot_key_excused(other))
        self.assertTrue(evidence.snapshot_key_excused(dash))
        evidence = self.evidence([self.export_entry("validate-plan-migration", [direct, hist])], [],
                                 member, predecessor, own)
        self.assertFalse(evidence.snapshot_key_excused(other))
        self.assertTrue(evidence.snapshot_key_excused(dash))
        noncanonical = {"error": error, "path": f"Plans/.plan_migration/{run}/./inventory.json"}
        evidence = self.evidence([self.export_entry("validate-plan-migration", [noncanonical])], [],
                                 member, predecessor, own)
        self.assertFalse(evidence.snapshot_key_excused(dash))

    def test_two_exact_mismatch_keys_on_one_export_row_knock_out_on_both_routes(self):
        self.commit_marked_checker()
        self.base = self.commit("checker at the batch-start")
        self.set_main(self.base)
        predecessor, member, run = self.prepare_snapshot_commits(True)
        error = "current_snapshot_inventory_json_exact_mismatch"
        path = f"Plans/.plan_migration/{run}/inventory.json"
        dash = f"plan-migration-validate||{error}|{path}|-"
        other = f"plan-migration-validate||{error}|{path}|deadbeef1234"
        bucket = f"plan-migration-validate||{error}|{path}"
        command = "validate-plan-migration"
        cases = (
            ("one carried, one added through the terminal list", [dash], [dash, other],
             [{"error": "historical_successor_terminal_current_snapshot_invalid",
               "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
               "historical_run_id": "pds-20260611-002-atomize-planunits",
               "terminal_run_id": run, "terminal_failure_count": 1, "terminal_failure_errors": [error]}]),
            ("two added on one direct row", [], [dash, other], [{"error": error, "path": path}]),
        )
        for name, old_rows, new_rows, failures in cases:
            with self.subTest(name=name):
                slug = name.replace(" ", "-").replace(",", "")
                m1 = self.member(f"m1-{slug}", head=predecessor,
                                 totals={"plan-migration-validate/": len(old_rows)},
                                 counts={bucket: len(old_rows)} if old_rows else {},
                                 subchecks={"plan-migration-validate/": {
                                     "reported": len(old_rows), "complete": True,
                                     "rows": [self.row(key) for key in old_rows]}},
                                 bound_exports={f"{command}.json": self.export_doc(command, failures)})
                self.holder(start=self.base, rows=[f"fix/a {predecessor} {m1}"])
                m2 = self.member(f"m2-{slug}", head=member,
                                 totals={"plan-migration-validate/": len(new_rows)}, counts={bucket: len(new_rows)},
                                 subchecks={"plan-migration-validate/": {
                                     "reported": len(new_rows), "complete": True,
                                     "rows": [self.row(key) for key in new_rows]}},
                                 bound_exports={f"{command}.json": self.export_doc(command, failures)})
                code, out, refusal = self.both_routes(m2, predecessor, member)
                self.assertEqual(code, 1, out)
                self.assertIn("TRIGGER batch_rows_differ", out)
                self.assertIn(other, out)
                self.assertIsNotNone(refusal)


class PutBackTests(BatchFixture):
    def test_a_path_in_the_members_own_range_that_the_batch_diff_lacks_closes_it(self):
        self.put("scripts/pm-landing-check.py", " ".join(land.BATCH_CHECK_MARKS) + "\n")
        self.put("src/a.txt", "one\n")
        self.commit("landing check and the file")
        self.base = self.rev("HEAD")
        self.set_main(self.base)
        self.put("src/a.txt", "two\n")
        self.member1 = self.commit("member 1 changes it")
        self.set_main(self.member1)
        self.put("src/a.txt", "one\n")
        self.head = self.commit("member 2 puts it back")
        m1 = self.member("m1", head=self.member1, totals={"run-gates/lint-x": 1},
                         counts={"run-gates|lint-x|missing_ref|src/x.txt": 1})
        self.holder(start=self.base, rows=[f"fix/a {self.member1} {m1}"])
        current = self.report_file("m2.json", json_report(
            totals={"run-gates/lint-x": 1}, counts={"run-gates|lint-x|missing_ref|src/x.txt": 1},
            commit=self.head, base=self.base))
        # The shared checkout is still at member 1: only the receipt names member 2's commit.
        receipt = self.receipt("record.json", current, self.rows_for(current, name="m2.rows.json"),
                               self.head, self.base)
        code, out = self.batch_check("--receipt", receipt, "--repo", self.shared, "--lock-dir", self.lock)
        self.assertEqual(code, 1, out)
        self.assertIn("TRIGGER batch_reverted_path", out)
        self.assertIn("src/a.txt", out)


class BatchLimitTests(BatchFixture):
    """The rule's four limits: batch-check refuses what batch-status shows as a [stop], one test for each."""

    def setUp(self):
        super().setUp()
        self.put("src/own.txt", "own\n")
        self.head = self.commit("member 2")
        self.holder(start=self.base, rows=[])
        self.report = self.report_file("m2.json", json_report(
            totals={"run-gates/lint-x": 1}, counts={"run-gates|lint-x|missing_ref|src/x.txt": 1},
            commit=self.head, base=self.base))
        self.rows = self.empty_rows("m2.rows.json")

    def current(self, base=None):
        return self.receipt("record.json", self.report, self.rows, self.head, base or self.base)

    def judge(self, receipt=None):
        return self.batch_check("--receipt", receipt or self.current(), "--repo", self.shared,
                                "--check-source", self.source_file(), "--lock-dir", self.lock)

    def assert_stopped(self, phrase):
        code, _out = self.judge()
        self.assertEqual(code, 3)
        self.assertIn("the batch cannot take this landing", self.stderr)
        self.assertIn(phrase, self.stderr)
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[stop]", out)
        self.assertIn(phrase.split(":")[0], out)

    def test_a_full_batch_refuses_the_next_landing(self):
        self.holder(start=self.base, rows=[self.row_line(f"fix/{index}", self.base) for index in range(4)])
        self.assert_stopped("full: the next landing is judged alone")

    def test_past_the_two_hours_the_next_landing_is_refused(self):
        old = land.iso(datetime.now(timezone.utc) - timedelta(hours=3))
        self.holder(start=self.base, rows=[self.row_line("fix/a", self.base)], first_push=old)
        self.assert_stopped("past the two hours")

    def test_a_dead_holder_refuses_the_next_landing(self):
        self.holder(start=self.base, rows=[self.row_line("fix/a", self.base)],
                    time=land.iso(datetime.now(timezone.utc) - timedelta(minutes=100)))
        self.age_holder(100)
        self.assert_stopped("the holder is dead")

    def test_a_batch_started_inside_the_baselines_last_two_hours_is_refused(self):
        old = land.iso(datetime.now(timezone.utc) - timedelta(days=6, hours=23))
        self.put("src/x.txt", "the baseline's commit\n")
        recorded = self.commit("the baseline's commit", env={"GIT_COMMITTER_DATE": old, "GIT_AUTHOR_DATE": old})
        self.put("reports/landing-checks/baseline.json", json.dumps({"commit": recorded}))
        start = self.commit("batch-start")
        self.set_main(start)
        self.put("src/own.txt", "own\n")
        self.head = self.commit("member 2")
        self.holder(start=start, rows=[])
        code, _out = self.judge(self.current(base=start))
        self.assertEqual(code, 3)
        self.assertIn("within 2 h of its seven-day edge", self.stderr)
        code, out = self.status()
        self.assertEqual(code, 0, out)
        self.assertIn("[stop] baseline: 6.96 days old at batch-start", out)


class BatchVerifyTests(unittest.TestCase):
    """Batch mode: a member's receipt base is its batch-start, accepted only while the rule's record names it and
    lists every commit main has landed since. The fixture's setUp and helpers, not its tests."""

    setUp = LandingFixture.setUp
    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder

    def setUp(self):
        LandingFixture.setUp(self)
        self.lock = self.root / "lock"
        # The landing check that writes the reports a batch compares, at the batch-start commit: `verify` reads
        # `scripts/pm-landing-check.py` at the candidate to learn what its report carries.
        self.put(self.shared, "scripts/pm-landing-check.py", " ".join(land.BATCH_CHECK_MARKS) + "\n")
        self.git(self.shared, "add", "--", "scripts/pm-landing-check.py")
        self.git(self.shared, "commit", "-qm", "landing check with the comparison lines")
        self.base = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "-f", "origin", f"{self.base}:{land.MAIN_REF}")
        self.git(self.shared, "fetch", "origin")

    def history(self, commits: int = 1):
        """Member 1 lands `commits` commits on main as one landing; the candidate is a commit on top of it; the
        shared checkout stays at base."""
        for index in range(commits):
            self.put(self.shared, "tracked.txt", f"member one, commit {index}\n")
            self.git(self.shared, "commit", "-am", f"member 1, commit {index}")
        member1 = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{member1}:{land.MAIN_REF}")
        self.put(self.shared, "tracked.txt", "member two\n")
        self.git(self.shared, "commit", "-am", "member 2")
        head = land.revision(self.shared, "HEAD")
        self.git(self.shared, "branch", "-f", self.branch, head)
        self.git(self.shared, "push", "-f", "origin", f"{head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", self.base)
        return member1, head

    def holder(self, start=None, rows=(), text=None):
        held = self.lock / "held"
        held.mkdir(parents=True, exist_ok=True)
        if text is not None:
            (held / "holder.txt").write_text(text, encoding="utf-8")
            return
        lines = ["agent: fixture", "branch: fix/topic", f"time: {land.iso()}"]
        if start:
            lines.append(f"batch-start: {start}")
        lines += [f"batch-landing: {row}" for row in rows]
        (held / "holder.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def earlier_receipt(self, sha):
        """The predecessor's receipt, readable by the under-lock judgment: an empty report and row report.

        `verify --batch-start` judges the candidate itself against this receipt, so the row it is named in must bind
        a report and a row report the way `check` writes them (review ASTRA A2-4).
        """
        report = self.folder / "earlier.landing-check.json"
        land.write_json(report, {"schema_id": "pm.landing_check.report.v1", "commit": sha, "base": self.base,
                                 "subcheck_totals": {}, "bucket_counts": {}, "resolved_buckets": []})
        rows = self.folder / "earlier.rows.json"
        land.write_json(rows, {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base, "subchecks": {}})
        record = self.folder / "earlier.record.json"
        land.write_json(record, {"schema": 2, "host": "nas1", "head": sha, "base": self.base, "exit_code": 0,
                                 "report": str(report), "report_sha256": land.file_hash(report),
                                 "row_report": str(rows), "row_report_sha256": land.file_hash(rows)})
        return record

    def row(self, branch, sha):
        """A `batch-landing` row: verify reads the chain and, under the lock, the receipt it names."""
        self.earlier_receipt(sha)
        return f"{branch} {sha} {self.folder / 'earlier.record.json'}"

    def receipt(self, head, base=None, rows=True, code=0, totals=None, counts=None, subchecks=None):
        base = base or self.base
        report = self.folder / "landing-check.json"
        land.write_json(report, {"schema_id": "pm.landing_check.report.v1", "commit": head, "base": base,
                                 "blocking": 0, "subcheck_timeout_seconds": land.TIMEOUT,
                                 "subcheck_totals": totals or {}, "bucket_counts": counts or {},
                                 "resolved_buckets": []})
        row_report = self.folder / "rows.json"
        if rows:
            land.write_json(row_report, {"schema_id": land.ROW_REPORT_SCHEMA, "base": base,
                                         "subchecks": subchecks or {}})
        tree = land.revision(self.shared, head + "^{tree}")
        record = {"schema": 2, "host": "nas1", "machine": socket.gethostname(), "topic": self.ref,
                  "worktree": str(self.remote), "full": True, "clean": True, "job": land.job_name(self.folder),
                  "head": head, "tree": tree, "base": base, "exit_code": code,
                  "report": str(report), "report_sha256": land.file_hash(report),
                  "row_report": str(row_report) if rows else None,
                  "row_report_sha256": land.file_hash(row_report) if rows else None,
                  "started_utc": "2026-11-21T15:00:00+00:00", "ended_utc": "2026-11-21T15:20:00+00:00",
                  "ignored_inputs": self.manifest, "shard_exit_code": 0}
        land.write_json(self.path, record)
        witness = land.receipt_witness(self.folder)
        witness.parent.mkdir(exist_ok=True)
        witness.write_text(land.file_hash(self.path) + "\n", encoding="ascii")
        return record

    def verify(self, batch_start=None):
        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", ""))):
            return land.verify_receipt(self.path, None, None, batch_start or self.base)

    def test_a_member_whose_base_is_the_batch_start_and_whose_landings_are_listed_is_verified(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.verify(), 0)
        self.assertIn(f"Verified {head} against batch-start {self.base}", output.getvalue())

    def test_a_batch_takes_no_landing_that_installs_a_renewed_certificate(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        renewed = self.root / "renewed"
        self.put(renewed, "VALIDATOR_RECEIPT.json", "new")
        self.receipt(head)
        report = self.folder / "landing-check.json"
        land.write_json(report, {**land.read_json(report), "renewed_certificate": {
            "folder": str(renewed), "files": land.certificate_files(renewed)}})
        land.write_json(self.path, {**land.read_json(self.path), "report_sha256": land.file_hash(report)})
        land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")
        with redirect_stdout(io.StringIO()), self.assertRaisesRegex(land.Refusal, "is never part of a batch"):
            self.verify()

    def test_a_member_after_a_three_commit_landing_is_accepted(self):
        """One `batch-landing` row names one landing, whatever the fast-forward carried: member 1 pushed 3 commits."""
        member1, head = self.history(commits=3)
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.verify(), 0)

    def test_verify_refuses_a_landing_the_batch_limits_do_not_allow(self):
        member1, head = self.history()
        self.holder(self.base, [self.row(f"fix/{index}", member1) for index in range(4)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "the batch cannot take this landing"):
            self.verify()

    def test_an_unlisted_commit_on_top_of_the_last_listed_landing_is_refused(self):
        member1, head = self.history()
        self.git(self.shared, "reset", "--keep", member1)
        self.put(self.shared, "tracked.txt", "a landing nobody wrote down\n")
        self.git(self.shared, "commit", "-am", "unlisted landing")
        unlisted = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{unlisted}:{land.MAIN_REF}")
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "not listed as a `batch-landing"):
            self.verify()

    def test_a_listed_sha_that_is_not_on_main_is_refused(self):
        member1, head = self.history()
        self.git(self.shared, "checkout", "-q", "-B", "side", self.base)
        self.put(self.shared, "side.txt", "side\n")
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-qm", "side landing, never pushed to main")
        side = land.revision(self.shared, "HEAD")
        self.git(self.shared, "checkout", "-q", "main")
        self.holder(self.base, [self.row("fix/side", side)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "is not on the fetched origin/main"):
            self.verify()

    def test_a_commit_on_main_that_no_batch_landing_row_names_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "not listed as a `batch-landing"):
            self.verify()

    def test_a_receipt_whose_check_exited_two_is_not_a_batch_member(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, code=2)
        with self.assertRaisesRegex(land.Refusal, "may only stay on exit 0 or 1"):
            self.verify()

    def test_a_shared_head_on_an_unpublished_intermediate_commit_is_refused(self):
        """Batch mode compares the shared HEAD with main, not with the candidate: an intermediate commit is not main."""
        member1, first = self.history()
        self.git(self.shared, "reset", "--keep", first)
        self.put(self.shared, "tracked.txt", "member 2, commit 2\n")
        self.git(self.shared, "commit", "-am", "member 2, commit 2")
        head = land.revision(self.shared, "HEAD")
        self.git(self.shared, "branch", "-f", self.branch, head)
        self.git(self.shared, "push", "-f", "origin", f"{head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", first)
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "is inconsistent with base"):
            self.verify()

    def test_a_batch_start_that_is_not_the_open_batch_is_refused(self):
        member1, head = self.history()
        self.holder(member1, [self.row("fix/a", member1)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "is not the open batch's batch-start"):
            self.verify()

    def test_a_closed_or_missing_batch_is_refused(self):
        member1, head = self.history()
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "verify --batch-start runs only while the landing lock is held"):
            self.verify()

    def test_a_moving_name_instead_of_a_full_sha_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "must be a full 40-character commit or tree SHA"):
            self.verify("origin/main")

    def test_a_receipt_whose_base_is_not_the_batch_start_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, base=member1)
        with self.assertRaisesRegex(land.Refusal, "receipt base is .*--batch-start is"):
            self.verify()

    def test_a_candidate_that_does_not_contain_main_is_refused(self):
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(self.head)  # the fixture's original candidate, a child of base only
        with self.assertRaisesRegex(land.Refusal, "is not an ancestor of the checked commit"):
            self.verify()

    def test_a_receipt_with_no_row_report_cannot_be_a_batch_member(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, rows=False)
        with self.assertRaisesRegex(land.Refusal, "records no row report"):
            self.verify()

    def test_two_batch_first_push_lines_are_refused(self):
        """OPUS N3: a rewritten holder can keep the old first push; which two hours apply must not be a guess."""
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        path = self.lock / "held" / "holder.txt"
        path.write_text(path.read_text(encoding="utf-8")
                        + f"batch-first-push: {land.iso()}\nbatch-first-push: 2020-01-01T00:00:00Z\n",
                        encoding="utf-8")
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "two batch-first-push lines"):
            self.verify()

    def test_a_malformed_batch_landing_row_is_refused_not_dropped(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1), "fix/b nope"])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "cannot read"):
            self.verify()

    def test_verify_batch_start_refuses_a_predecessor_export_outside_its_folder(self):
        member1, head = self.history()
        row = self.row("fix/a", member1)
        record_path = self.folder / "earlier.record.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        outside = self.runs / "outside-predecessor-export.json"
        outside.write_text(json.dumps({"argv": ["validate-plan-migration"], "report": {"failures": []},
                                       "error": None, "timed_out": False}), encoding="utf-8")
        record["export_reports"] = [{"path": str(outside), "sha256": land.file_hash(outside)}]
        land.write_json(record_path, record)
        self.holder(self.base, [row])
        self.receipt(head)
        with self.assertRaisesRegex(land.Refusal, "outside"):
            self.verify()

    def test_a_before_the_lock_admission_is_judged_again_under_the_lock(self):
        """A2-4: the same receipt that cleared as the first member is refused once the predecessor's report is the
        one it must match. `verify` never reuses an earlier `batch-check` result."""
        member1, head = self.history()
        self.receipt(head, totals={"run-gates/lint-x": 1})
        source = self.folder / "check-source.py"
        source.write_text(" ".join(land.BATCH_CHECK_MARKS) + "\n", encoding="utf-8")
        # Before the lock: main is still the batch-start and the holder has no row, so the receipt is a first member.
        self.git(self.shared, "push", "-f", "origin", f"{self.base}:{land.MAIN_REF}")
        self.git(self.shared, "fetch", "origin")
        self.holder(self.base, [])
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(land.batch_check(self.shared, self.lock, self.path, source), 0)
        self.assertIn("first member of the batch", output.getvalue())
        # The handoff: the predecessor lands and the holder names it. The same receipt is now member 2, and its
        # report is not the predecessor's.
        self.git(self.shared, "push", "-f", "origin", f"{member1}:{land.MAIN_REF}")
        self.git(self.shared, "fetch", "origin")
        self.holder(self.base, [self.row("fix/a", member1)])
        with self.assertRaisesRegex(land.Refusal, "cannot stay in the batch: run-gates/lint-x is in this landing's "
                                                  "report and not in the previous member's report"):
            self.verify()

    def test_a_plain_verify_is_refused_while_the_batch_is_open(self):
        """OPUS A1: the single-landing route must not skip the batch judgment.

        Once a member has landed, `origin/main` is past the batch-start, and the ordinary
        `verify --base <current main>` is refused: a member passes `--batch-start`, the close passes
        `--batch-close`, and nothing else lands until the batch closes.
        """
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, base=member1)
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with self.assertRaisesRegex(land.Refusal, "names an open batch at batch-start"):
                land.verify_receipt(self.path, None, None)

    def test_a_batch_that_has_landed_nothing_lets_the_ordinary_route_through(self):
        """A batch still at its batch-start has no member to skip: its first landing is judged as a single one."""
        self.holder(self.base, [])
        _member1, head = self.history(commits=0)
        self.receipt(head)
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(land.verify_receipt(self.path, None, None), 0)

    def test_a_holder_being_rewritten_is_refused_by_plain_verify(self):
        """R7: at ea25dfecbe an empty holder.txt read as a holder with no batch, so plain verify passed."""
        self.holder(self.base, [])
        _member1, head = self.history(commits=0)
        self.receipt(head)
        path = self.lock / "held" / "holder.txt"
        for text in ("", "agent fixture\n"):
            with self.subTest(text=text):
                path.write_text(text, encoding="utf-8")
                with patch.object(land, "LOCK_DIR", self.lock), \
                        patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
                    with self.assertRaisesRegex(land.Refusal, "being written or is broken"):
                        land.verify_receipt(self.path, None, None)

    def test_an_empty_batch_line_is_a_broken_holder(self):
        """R8-N1: an empty `batch-start:` or `batch-landing:` line must refuse, never read as no batch."""
        self.holder(self.base, [])
        _member1, head = self.history(commits=0)
        self.receipt(head)
        path = self.lock / "held" / "holder.txt"
        for line in ("batch-start: ", "batch-landing: "):
            with self.subTest(line=line):
                path.write_text(f"agent: fixture\ntime: {land.iso()}\n{line}\n", encoding="utf-8")
                with patch.object(land, "LOCK_DIR", self.lock), \
                        patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
                    with self.assertRaisesRegex(land.Refusal, "empty `batch-"):
                        land.verify_receipt(self.path, None, None)

    def test_plain_verify_refuses_batch_lines_without_batch_start(self):
        """R9-N1: a holder with batch-landing or batch-first-push but a dropped batch-start must refuse."""
        member1, head = self.history()
        self.holder(self.base, [])
        self.receipt(head, base=member1)
        path = self.lock / "held" / "holder.txt"
        cases = (
            f"batch-landing: {self.row('fix/a', member1)}",
            f"batch-first-push: {land.iso()}",
            f"batch-first-push: {land.iso()}\nbatch-first-push: 2026-11-23T00:00:00Z",
        )
        for extra in cases:
            with self.subTest(extra=extra):
                path.write_text(f"agent: fixture\ntime: {land.iso()}\n{extra}\n", encoding="utf-8")
                with patch.object(land, "LOCK_DIR", self.lock), \
                        patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
                    with self.assertRaisesRegex(land.Refusal, "without a `batch-start:`"):
                        land.verify_receipt(self.path, None, None)

    def follow_up(self, member1, paths=("Plans/.plan_migration/snapshot-1/current_run.json",
                                        "reports/landing-checks/baseline.json")):
        """The batch's closing follow-up: a commit on top of the last landing, changing its own artifacts only."""
        self.git(self.shared, "reset", "--keep", member1)
        for name in paths:
            self.put(self.shared, name, "{}\n")
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-qm", "the batch's closing follow-up")
        head = land.revision(self.shared, "HEAD")
        self.git(self.shared, "branch", "-f", self.branch, head)
        self.git(self.shared, "push", "-f", "origin", f"{head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", self.base)
        self.receipt(head, base=member1)
        return head

    def test_the_batchs_closing_follow_up_is_verified_against_its_last_landing(self):
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.follow_up(member1)
        output = io.StringIO()
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with redirect_stdout(output):
                self.assertEqual(land.verify_receipt(self.path, None, None, None, True), 0)
        self.assertIn("closing follow-up of the batch at", output.getvalue())
        self.assertIn(f"PUBLISH_LEASE={member1}", output.getvalue())

    def judged(self, closing, filed_runs=()):
        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
              redirect_stdout(io.StringIO())):
            return land.verify_receipt(self.path, None, None, None if closing else self.base, closing, filed_runs)

    def change_receipt(self, code, shard=0):
        report = self.folder / "landing-check.json"
        rows = ["row one"] if code == 2 else []
        land.write_json(report, {**land.read_json(report), "blocking": len(rows), "blocking_rows": rows,
                                 "blocking_evidence": said_by(*rows)})
        record = {**land.read_json(self.path), "exit_code": code, "shard_exit_code": shard,
                  "report_sha256": land.file_hash(report)}
        land.write_json(self.path, record)
        land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")

    def test_no_batch_step_lets_a_blocked_receipt_through(self):
        member1, member_head = self.history()
        row = self.row("fix/a", member1)
        for closing in (False, True):
            self.holder(self.base, [row])
            head = self.follow_up(member1) if closing else member_head
            if not closing:
                self.receipt(head)
            for code, shard, reason in ((0, 1, "shard check exit 1 blocks publication"),
                                        (2, 0, "checker exit 2"), (3, 0, "checker exit 3")):
                with self.subTest(closing=closing, code=code, shard=shard):
                    self.change_receipt(code, shard)
                    with self.assertRaisesRegex(land.Refusal, reason):
                        self.judged(closing)
                    self.assertFalse(land.lease_record_path(member1, head).exists())
            self.change_receipt(1)
            self.assertEqual(self.judged(closing), 0)

    def test_a_readers_word_covers_a_closing_follow_up_but_no_member(self):
        member1, member_head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        for closing in (False, True):
            self.head, base = (self.follow_up(member1), member1) if closing else (member_head, self.base)
            if not closing:
                self.receipt(self.head)
            self.change_receipt(2)
            filed = [file_a_readers_word(self)]
            with self.subTest(closing=closing):
                if closing:
                    self.assertEqual(self.judged(closing, filed_runs=filed), 0)
                else:
                    with self.assertRaisesRegex(land.Refusal, "may only stay on exit 0 or 1"):
                        self.judged(closing, filed_runs=filed)

    def test_a_closing_follow_up_may_not_carry_another_landing(self):
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.follow_up(member1, ("Plans/.plan_migration/snapshot-1/current_run.json", "src/extra.txt"))
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with self.assertRaisesRegex(land.Refusal, "closing follow-up changes only"):
                land.verify_receipt(self.path, None, None, None, True)

    def test_a_closing_follow_up_needs_a_landing_to_close(self):
        _member1, head = self.history(commits=0)
        self.holder(self.base, [])
        self.receipt(head)
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with self.assertRaisesRegex(land.Refusal, "there is nothing to close"):
                land.verify_receipt(self.path, None, None, None, True)

    def test_a_closing_follow_up_needs_the_open_batch(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, base=member1)
        with patch.object(land, "LOCK_DIR", self.root / "free-lock"), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with self.assertRaisesRegex(land.Refusal, "verify --batch-close runs only while the landing lock is held"):
                land.verify_receipt(self.path, None, None, None, True)

    def test_a_closing_follow_up_must_change_something(self):
        """R8-N2: an empty diff is not the batch's one follow-up."""
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        with patch.object(land, "LOCK_DIR", self.lock):
            with self.assertRaisesRegex(land.Refusal, "changes nothing"):
                land.require_batch_close(self.shared, member1, member1)

    def test_a_closing_follow_up_must_include_the_baseline(self):
        """R8-N2: a snapshot alone leaves the batch's landings judged against a baseline the close never wrote."""
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        head = self.follow_up(member1, ("Plans/.plan_migration/snapshot-1/current_run.json",))
        with patch.object(land, "LOCK_DIR", self.lock):
            with self.assertRaisesRegex(land.Refusal, "must include reports/landing-checks/baseline.json"):
                land.require_batch_close(self.shared, member1, head)

    def plans_history(self):
        self.put(self.shared, "Plans/A.md", "member one edits a plan\n")
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-qm", "member 1 edits a plan")
        member1 = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{member1}:{land.MAIN_REF}")
        self.git(self.shared, "reset", "--keep", self.base)
        return member1

    def test_a_baseline_only_close_of_a_batch_that_changed_plans_is_refused(self):
        member1 = self.plans_history()
        self.holder(self.base, [self.row("fix/a", member1)])
        head = self.follow_up(member1, ("reports/landing-checks/baseline.json",))
        self.assertEqual(land.changed_paths(self.shared, member1, head), {"reports/landing-checks/baseline.json"})
        with patch.object(land, "LOCK_DIR", self.lock):
            with self.assertRaisesRegex(land.Refusal, "a batch that changed Plans/ closes with snapshot-current"):
                land.require_batch_close(self.shared, member1, head)

    def test_a_close_of_a_batch_that_changed_plans_is_accepted_with_snapshot_current(self):
        member1 = self.plans_history()
        self.holder(self.base, [self.row("fix/a", member1)])
        head = self.follow_up(member1, (land.CURRENT_RUN_POINTER, "Plans/.plan_migration/run-2/inventory.json",
                                        "reports/landing-checks/baseline.json"))
        with patch.object(land, "LOCK_DIR", self.lock):
            self.assertEqual(land.require_batch_close(self.shared, member1, head), self.base)

    def test_a_baseline_only_close_of_a_batch_without_plans_is_still_accepted(self):
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        head = self.follow_up(member1, ("reports/landing-checks/baseline.json",))
        with patch.object(land, "LOCK_DIR", self.lock):
            self.assertEqual(land.require_batch_close(self.shared, member1, head), self.base)

    def test_a_holder_cleared_during_the_witness_refuses_the_close(self):
        """R8-N3: the witness runs for a while; the close must be bound to the holder it read."""
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.follow_up(member1)

        def cleared(*_args, **_kwargs):
            (self.lock / "held" / "holder.txt").write_text("agent: someone else\n", encoding="utf-8")
            return subprocess.CompletedProcess([], 0, "", "")

        with patch.object(land, "LOCK_DIR", self.lock), patch.object(land, "ssh", side_effect=cleared):
            with self.assertRaisesRegex(land.Refusal, "names no batch-start"):
                land.verify_receipt(self.path, None, None, None, True)

    def test_batch_verify_refuses_takeover_during_the_witness(self):
        member1, member_head = self.history()
        row = self.row("fix/a", member1)
        for closing in (False, True):
            with self.subTest(closing=closing):
                self.holder(self.base, [row])
                head = self.follow_up(member1) if closing else member_head
                if not closing:
                    self.receipt(head)
                held = self.lock / "held"

                def take_over(*_args, **_kwargs):
                    held.rename(self.root / f"previous-held-{closing}")
                    self.holder(self.base, [row])
                    path = held / "holder.txt"
                    path.write_text(path.read_text().replace("agent: fixture", "agent: next-lander"))
                    return subprocess.CompletedProcess([], 0, "", "")

                output = io.StringIO()
                args = ["verify", "--receipt", str(self.path)]
                args += ["--batch-close"] if closing else ["--batch-start", self.base]
                with (patch.object(land, "LOCK_DIR", self.lock),
                      patch.object(land, "ssh", side_effect=take_over),
                      redirect_stdout(output), redirect_stderr(io.StringIO())):
                    code = land.main(args)
                self.assertEqual(code, 3)
                self.assertNotIn("PUBLISH_LEASE=", output.getvalue())
                self.assertFalse(land.lease_record_path(member1, head).exists())

    def test_batch_verify_refuses_takeover_after_the_final_batch_read(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        check_batch = land.require_open_batch
        reads = []

        def check_then_take_over(*args, **kwargs):
            rows = check_batch(*args, **kwargs)
            reads.append(rows)
            if len(reads) == 3:
                (self.lock / "held").rename(self.root / "previous-held")
                self.holder(text=f"agent: outsider\nbranch: fix/unrelated\ntime: {land.iso()}\n")
            return rows

        output = io.StringIO()
        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "require_open_batch", side_effect=check_then_take_over),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
              redirect_stdout(output), redirect_stderr(io.StringIO())):
            code = land.main(["verify", "--batch-start", self.base, "--receipt", str(self.path)])
        self.assertEqual(len(reads), 3)
        self.assertEqual(code, 3)
        self.assertNotIn("PUBLISH_LEASE=", output.getvalue())
        self.assertFalse(land.lease_record_path(member1, head).exists())

    def test_batch_close_refuses_an_expired_hold_before_the_witness(self):
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        head = self.follow_up(member1)
        held = self.lock / "held"
        path = held / "holder.txt"
        when = land.now_utc() - timedelta(minutes=95)
        text = path.read_text()
        path.write_text(text.replace(next(line for line in text.splitlines() if line.startswith("time:")),
                                     f"time: {land.iso(when)}"))
        for item in (path, held):
            os.utime(item, (when.timestamp(), when.timestamp()))
        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")) as witness,
              redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO())):
            code = land.main(["verify", "--batch-close", "--receipt", str(self.path)])
        self.assertEqual(code, 3)
        self.assertEqual(witness.call_count, 0)
        self.assertFalse(land.lease_record_path(member1, head).exists())

    def test_batch_close_reports_the_final_reread_batch_start(self):
        """R9-N2: verify --batch-close preserves require_batch_close's returned start on re-reads."""
        member1, _head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.follow_up(member1)
        reread_start = "1" * 40
        returns = iter([self.base, self.base, reread_start])
        output = io.StringIO()
        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")), \
                patch.object(land, "require_batch_close", side_effect=lambda *a, **k: next(returns)):
            with redirect_stdout(output):
                self.assertEqual(land.verify_receipt(self.path, None, None, None, True), 0)
        self.assertIn(f"closing follow-up of the batch at {reread_start}.", output.getvalue())

    def test_batch_close_with_batch_start_is_an_argparse_error(self):
        """R8-N4: a closing follow-up is one landing, never a batch member; argparse refuses the pair."""
        with self.assertRaises(SystemExit) as caught, redirect_stderr(io.StringIO()):
            land.main(["verify", "--receipt", str(self.path), "--batch-close", "--batch-start", self.base])
        self.assertEqual(caught.exception.code, 2)

    def test_an_empty_row_list_refuses_a_member_past_the_batch_start(self):
        """R7-B1: the judgment reads the rows `require_open_batch` validated, and an empty list is a first member
        only when the pinned predecessor is the batch-start. Anything else refuses instead of demoting it."""
        member1, head = self.history()
        self.receipt(head, base=member1)
        record = json.loads(self.path.read_text(encoding="utf-8"))
        with self.assertRaisesRegex(land.Refusal, "lists no `batch-landing`"):
            land.require_batch_judgment(self.shared, self.base, head, member1, record, [], 2,
                                        receipt_folder=self.folder)

    def test_a_holder_cleared_before_the_judgment_cannot_demote_a_member(self):
        """R7-B1's end-to-end shape: the holder loses its rows after the last validated read, and the judgment must
        still be the one about member 2 — never "first member", which would clear a report that differs."""
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, base=self.base, totals={"run-gates/lint-x": 5},
                     counts={"run-gates|lint-x|missing_ref|src/x.txt": 5})
        real = land.require_open_batch
        calls = []

        def clearing(*args):
            rows = real(*args)
            calls.append(rows)
            if len(calls) == 3:
                (self.lock / "held" / "holder.txt").write_text("agent: someone else\n", encoding="utf-8")
            return rows

        with patch.object(land, "LOCK_DIR", self.lock), \
                patch.object(land, "require_open_batch", side_effect=clearing), \
                patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")):
            with self.assertRaisesRegex(land.Refusal, "cannot stay in the batch"):
                land.verify_receipt(self.path, None, None, self.base)

    def test_verify_prints_the_pinned_publication_lease(self):
        """The hand push leases on this exact value, never on a reread of origin/main (D1/F2)."""
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.verify(), 0)
        self.assertIn(f"PUBLISH_LEASE={member1}", output.getvalue())

    def test_verify_batch_start_refusal_carries_the_counts_and_the_first_difference_last(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head, totals={"run-gates/a": 1, "run-gates/b": 1, "run-gates/c": 1})
        with self.assertRaises(land.Refusal) as caught:
            self.verify()
        lines = str(caught.exception).splitlines()
        self.assertEqual(lines[:2], ["3 differences; the first decides", "excused rows: none"], lines)
        self.assertTrue(lines[2].startswith("this landing cannot stay in the batch: run-gates/a is in this landing's report"),
                        lines)
        self.assertIn("Close the batch with its follow-up", lines[2])
        self.assertEqual(len(lines), 3, lines)
        self.assertNotIn("TRIGGER ", str(caught.exception))

        totals_51 = {f"run-gates/s{index:02d}": 1 for index in range(51)}
        self.receipt(head, totals=totals_51)
        with self.assertRaises(land.Refusal) as caught_cap:
            self.verify()
        cap_lines = str(caught_cap.exception).splitlines()
        self.assertEqual(cap_lines[:2], ["51 differences; the first decides", "excused rows: none"], cap_lines)
        self.assertIn("run-gates/s00 is in this landing's report", cap_lines[-1])
        self.assertEqual(len(cap_lines), 3, cap_lines)
        self.assertNotIn("run-gates/s01", str(caught_cap.exception))

    def test_main_moving_during_the_witness_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)

        def moved(*_args, **_kwargs):
            self.git(self.shared, "push", "-f", "origin", f"{head}:{land.MAIN_REF}")
            return subprocess.CompletedProcess([], 0, "", "")

        try:
            with (patch.object(land, "LOCK_DIR", self.lock), patch.object(land, "ssh", side_effect=moved)):
                with self.assertRaisesRegex(land.Refusal, "origin/main moved from .* during verification"):
                    land.verify_receipt(self.path, None, None, self.base)
        finally:
            self.git(self.shared, "push", "-f", "origin", f"{member1}:{land.MAIN_REF}")
            self.git(self.shared, "fetch", "origin")

    def test_main_moving_during_the_preflight_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        real = land.publication_preflight

        def move(*args, **kwargs):
            self.git(self.shared, "push", "-f", "origin", f"{head}:{land.MAIN_REF}")
            self.git(self.shared, "fetch", "origin")
            return real(*args, **kwargs)

        try:
            with (patch.object(land, "LOCK_DIR", self.lock),
                  patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
                  patch.object(land, "publication_preflight", side_effect=move)):
                with self.assertRaisesRegex(land.Refusal, "origin/main moved from .* during verification"):
                    land.verify_receipt(self.path, None, None, self.base)
        finally:
            self.git(self.shared, "push", "-f", "origin", f"{member1}:{land.MAIN_REF}")
            self.git(self.shared, "fetch", "origin")

    def test_a_row_report_changed_during_the_preflight_is_refused(self):
        """F6: the final pass re-hashes the report and row bytes, not only the receipt."""
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        rows = self.folder / "rows.json"
        real = land.publication_preflight

        def damage(*args, **kwargs):
            rows.write_text(rows.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            return real(*args, **kwargs)

        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
              patch.object(land, "publication_preflight", side_effect=damage)):
            with self.assertRaisesRegex(land.Refusal, "row report .* no longer matches"):
                land.verify_receipt(self.path, None, None, self.base)

    def test_a_report_changed_during_the_preflight_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        report = self.folder / "landing-check.json"
        real = land.publication_preflight

        def damage(*args, **kwargs):
            report.write_text(report.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            return real(*args, **kwargs)

        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
              patch.object(land, "publication_preflight", side_effect=damage)):
            with self.assertRaisesRegex(land.Refusal, "report .* no longer matches"):
                land.verify_receipt(self.path, None, None, self.base)

    def test_a_bound_export_changed_during_the_preflight_is_refused(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        record = self.receipt(head)
        exports = self.folder / "subchecks" / "exports"
        exports.mkdir(parents=True, exist_ok=True)
        export = exports / "validate-audit-closure.json"
        export.write_text(json.dumps({"argv": ["validate-audit-closure"], "report": {"failures": []},
                                      "error": None, "timed_out": False}), encoding="utf-8")
        record["export_reports"] = [{"path": str(export), "sha256": land.file_hash(export)}]
        land.write_json(self.path, record)
        land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")
        real = land.publication_preflight

        def damage(*args, **kwargs):
            export.write_text(export.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            return real(*args, **kwargs)

        with (patch.object(land, "LOCK_DIR", self.lock),
              patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 0, "", "")),
              patch.object(land, "publication_preflight", side_effect=damage)):
            with self.assertRaisesRegex(land.Refusal, "export .* no longer matches .* it changed during verification"):
                land.verify_receipt(self.path, None, None, self.base)

    def test_verify_batch_start_prints_excused_snapshot_lag_and_blocks_third_kind(self):
        run = "run-verify"
        self.put(self.shared, land.CURRENT_RUN_POINTER, json.dumps({"run_id": run, "run_path": f"Plans/.plan_migration/{run}"}) + "\n")
        self.put(self.shared, f"Plans/.plan_migration/{run}/inventory.json",
                 json.dumps({"docs": [{"path": "Plans/A.md"}]}) + "\n")
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-qm", "member 1 snapshot")
        member1 = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "-f", "origin", f"{member1}:{land.MAIN_REF}")
        self.put(self.shared, "Plans/A.md", "member 2 edit\n")
        self.git(self.shared, "add", "-A")
        self.git(self.shared, "commit", "-qm", "member 2 plan edit")
        head = land.revision(self.shared, "HEAD")
        self.git(self.shared, "branch", "-f", self.branch, head)
        self.git(self.shared, "push", "-f", "origin", f"{head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", member1)
        self.git(self.shared, "fetch", "origin")

        exact_path = f"Plans/.plan_migration/{run}/pilot_report.json"
        exact_bucket = f"plan-migration-validate||current_snapshot_pilot_report_json_exact_mismatch|{exact_path}"
        exact_key = f"{exact_bucket}|-"
        earlier = self.earlier_receipt(member1)
        earlier_rep = self.folder / "earlier.landing-check.json"
        land.write_json(earlier_rep, {"schema_id": "pm.landing_check.report.v1", "commit": member1, "base": self.base,
                                      "subcheck_totals": {"plan-migration-validate/-": 0}, "bucket_counts": {},
                                      "resolved_buckets": []})
        earlier_rows = self.folder / "earlier.rows.json"
        land.write_json(earlier_rows, {"schema_id": land.ROW_REPORT_SCHEMA, "base": self.base,
                                       "subchecks": {"plan-migration-validate/-": {"reported": 0, "complete": True, "rows": []}}})
        land.write_json(earlier, {"schema": 2, "host": "nas1", "head": member1, "base": self.base, "exit_code": 0,
                                  "report": str(earlier_rep), "report_sha256": land.file_hash(earlier_rep),
                                  "row_report": str(earlier_rows), "row_report_sha256": land.file_hash(earlier_rows)})
        self.holder(self.base, [f"fix/a {member1} {earlier}"])

        def bind_exact_export(record):
            exports = self.folder / "subchecks" / "exports"
            exports.mkdir(parents=True, exist_ok=True)
            export = exports / "validate-plan-migration.json"
            export.write_text(json.dumps({"argv": ["validate-plan-migration", "--run-dir",
                                                   "Plans/.plan_migration/pds-20260611-002-atomize-planunits",
                                                   "--subcheck-timeout-seconds", "1800"],
                                          "report": {"schema_id": "pm.plan_migration.validation_report.v1",
                                                     "run_id": "pds-20260611-002-atomize-planunits", "status": "fail",
                                                     "failures": [{"error": "current_snapshot_pilot_report_json_exact_mismatch",
                                                                   "path": exact_path}],
                                                     "checks": {}},
                                          "error": None, "timed_out": False, "elapsed_seconds": 0.1}), encoding="utf-8")
            record["export_reports"] = [{"path": str(export), "sha256": land.file_hash(export)}]
            land.write_json(self.path, record)
            land.receipt_witness(self.folder).write_text(land.file_hash(self.path) + "\n", encoding="ascii")

        bind_exact_export(self.receipt(head, totals={"plan-migration-validate/-": 1}, counts={exact_bucket: 1},
                     subchecks={"plan-migration-validate/-": {
                         "reported": 1, "complete": True,
                         "rows": [{"key": exact_key, "stale": False, "kind_stale": False, "grown_stale": False, "names": []}],
                     }}))
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.verify(), 0)
        self.assertEqual(output.getvalue().count(f"excused by the snapshot-lag rule: {exact_key}"), 1, output.getvalue())
        self.assertEqual(output.getvalue().count("no trigger: "), 1, output.getvalue())
        printed = output.getvalue().splitlines()
        self.assertTrue(printed[printed.index(f"excused by the snapshot-lag rule: {exact_key}") + 1]
                        .startswith("no trigger: "), printed)
        self.assertTrue(printed[-2].startswith("Verified "), printed)
        self.assertTrue(printed[-1].startswith("PUBLISH_LEASE="), printed)

        third_bucket = "plan-migration-validate||missing_ref|src/other.txt"
        third_key = f"{third_bucket}|{'d' * 12}"
        bind_exact_export(self.receipt(head, totals={"plan-migration-validate/-": 2}, counts={exact_bucket: 1, third_bucket: 1},
                     subchecks={"plan-migration-validate/-": {
                         "reported": 2, "complete": True,
                         "rows": [
                             {"key": exact_key, "stale": False, "kind_stale": False, "grown_stale": False, "names": []},
                             {"key": third_key, "stale": False, "kind_stale": False, "grown_stale": False, "names": []},
                         ],
                     }}))
        with self.assertRaises(land.Refusal) as caught:
            self.verify()
        self.assertIn(third_key, str(caught.exception).splitlines()[-1])
        self.assertNotIn(f"excused by the snapshot-lag rule: {exact_key}", str(caught.exception))
        self.assertIn("excused rows: 1 snapshot-lag", str(caught.exception))

    def test_after_verify_a_moved_main_fails_the_printed_lease(self):
        member1, head = self.history()
        self.holder(self.base, [self.row("fix/a", member1)])
        self.receipt(head)
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.verify(), 0)
        lease = next(line.split("=", 1)[1] for line in output.getvalue().splitlines()
                     if line.startswith("PUBLISH_LEASE="))
        self.assertEqual(lease, member1)
        self.git(self.shared, "reset", "--keep", member1)
        self.put(self.shared, "tracked.txt", "someone else's landing\n")
        self.git(self.shared, "commit", "-am", "someone else")
        other = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "-f", "origin", f"{other}:{land.MAIN_REF}")
        push = land.git(self.shared, "push", f"--force-with-lease=refs/heads/main:{lease}", "origin",
                        f"{head}:refs/heads/main", check=False)
        self.assertNotEqual(push.returncode, 0)


class CheckBatchBaseTests(unittest.TestCase):
    setUp = LandingFixture.setUp
    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder

    def test_check_measures_a_member_against_its_batch_start_on_main(self):
        self.put(self.shared, "tracked.txt", "member one\n")
        self.git(self.shared, "commit", "-am", "member 1")
        member1 = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{member1}:{land.MAIN_REF}")
        self.git(self.shared, "reset", "--keep", self.base)
        with (patch.object(land, "start_remote_job") as start, patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "cleanup_after_check")):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1", self.base), 0)
        start.assert_called_once_with(self.folder, "nas1", self.ref, self.head, self.tree, self.base, member1, False)

    def test_a_batch_capable_check_is_asked_for_its_row_report(self):
        self.put(self.shared, "tracked.txt", "member one\n")
        self.git(self.shared, "commit", "-am", "member 1")
        member1 = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{member1}:{land.MAIN_REF}")
        self.put(self.shared, "scripts/pm-landing-check.py", " ".join(land.BATCH_CHECK_MARKS) + "\n")
        self.git(self.shared, "add", "scripts/pm-landing-check.py")
        self.git(self.shared, "commit", "-qm", "the comparison lines")
        head = land.revision(self.shared, "HEAD")
        tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.shared, "branch", "-f", self.branch, head)
        self.git(self.shared, "push", "-f", "origin", f"{head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", self.base)
        self.head, self.tree = head, tree
        self.make_record(1)
        with (patch.object(land, "start_remote_job") as start, patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "cleanup_after_check")):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1", self.base), 0)
        start.assert_called_once_with(self.folder, "nas1", self.ref, head, tree, self.base, member1, True)

    def test_a_moving_base_name_is_refused_not_pinned(self):
        with self.assertRaisesRegex(land.Refusal, "never a moving name"):
            land.commit_or_refuse(self.shared, "origin/main", "checked base")

    def test_a_base_that_is_not_on_main_is_refused(self):
        with self.assertRaisesRegex(land.Refusal, "is not on the fetched origin/main"):
            land.check_topic(self.shared, self.branch, "nas1", self.head)


class ConceptsLandingTests(unittest.TestCase):
    setUp = LandingFixture.setUp
    let_a_reader_judge = LandingFixture.let_a_reader_judge
    publish = LandingFixture.publish
    issue_lease = LandingFixture.issue_lease
    git = LandingFixture.git
    put = LandingFixture.put
    cleanup = LandingFixture.cleanup
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder
    local_verify = LandingFixture.local_verify
    verify = LandingFixture.verify

    def topic(self, *paths):
        for path in paths:
            self.put(self.shared, path, "candidate\n")
            self.git(self.shared, "add", "--", path)
        self.git(self.shared, "commit", "-m", "Concepts candidate")
        self.head = land.revision(self.shared, "HEAD")
        self.tree = land.revision(self.shared, "HEAD^{tree}")
        self.git(self.shared, "branch", "-f", self.branch, self.head)
        self.git(self.shared, "push", "--force", "origin", f"{self.head}:{self.ref}")
        self.git(self.shared, "reset", "--keep", self.base)

    def page_output(self, name, stdout):
        code, text = self.pages.get(name, (0, json.dumps({"status": "pass", "failures": []})))
        stdout.write_text(text, encoding="utf-8")
        return code, 2

    def concept_receipt(self, *, lint=0, shard=0, full=None, main=None, pages=()):
        self.cleanup()
        self.folder = self.runs / f"concepts-run-{len(list(self.runs.iterdir()))}"
        self.folder.mkdir()
        self.path = self.folder / "record.json"
        self.pages = dict(pages)
        calls = []
        page_calls = []

        def capture(args, root, stdout, stderr):
            self.assertEqual(root, self.remote)
            for name in land.PAGE_CHECKS:
                if tuple(args) == land.page_command(name):
                    page_calls.append(name)
                    return self.page_output(name, stdout)
            if tuple(args) == land.SHARD:
                calls.append("shards")
                land.write_json(stdout, {"status": "pass" if not shard else "fail"})
                return shard, 1
            if tuple(args) == ("python3", "-B", "scripts/pm-plans-verify.py", "lint-path-refs"):
                calls.append("paths")
                land.write_json(stdout, {"check": "lint-path-refs", "status": "pass" if not lint else "fail",
                                         "failures": [] if not lint else [{"error": "missing_ref"}]})
                return lint, 2
            self.assertIsNotNone(full)
            self.assertEqual(tuple(args[:len(land.CHECK)]), land.CHECK)
            calls.append("full")
            land.write_json(stdout, {"schema_id": "pm.landing_check.report.v1", "commit": self.head,
                                     "base": self.base, "blocking": int(full == 2),
                                     "blocking_rows": ["row one"] if full == 2 else [],
                                     "subcheck_timeout_seconds": land.TIMEOUT})
            return full, 3

        with (patch.object(land, "capture", side_effect=capture),
              patch.object(land, "enable_child_subreaper", return_value=False)):
            land.remote_check(self.folder, "nas1", self.ref, self.head, self.tree, self.base,
                              main=main, concepts_only=True, compare_full=full is not None)
        self.assertEqual(calls, ["shards", "paths"] + (["full"] if full is not None else []))
        self.assertEqual(sorted(page_calls), sorted(land.PAGE_CHECKS))
        return land.read_json(self.path)

    def test_check_refuses_mixed_topic_before_waiting(self):
        self.topic("Concepts/page.html", "scripts/also.py")
        with (patch.object(land, "start_remote_job") as start,
              self.assertRaisesRegex(land.Refusal, "outside Concepts/: scripts/also.py")):
            land.check_topic(self.shared, self.branch, "nas1", concepts_only=True)
        self.probe.assert_not_called()
        start.assert_not_called()

    def test_cross_directory_move_checks_both_sides(self):
        (self.shared / "Concepts").mkdir()
        self.git(self.shared, "mv", "tracked.txt", "Concepts/page.txt")
        self.git(self.shared, "commit", "-m", "move into Concepts")
        with self.assertRaisesRegex(land.Refusal, "outside Concepts/: tracked.txt"):
            land.require_concepts_diff(self.shared, self.base, land.revision(self.shared, "HEAD"))

    def test_worker_refuses_mixed_topic_before_checkout(self):
        self.topic("Concepts/page.html", "Plans/also.md")
        self.cleanup()
        with self.assertRaisesRegex(land.Refusal, "outside Concepts/: Plans/also.md"):
            land.prepare_remote(self.folder, self.ref, self.head, self.tree, self.base, concepts_only=True)
        self.assertFalse(self.remote.exists())

    def test_light_check_passes_and_verifies_and_publishes_to_private_remote(self):
        self.topic("Concepts/page.html")
        record = self.concept_receipt()
        self.assertEqual((record["kind"], record["exit_code"], record["check_seconds"]), ("concepts-only", 0, 5))
        self.assertEqual(record["concepts_base"], self.base)
        self.assertIsNone(record["row_report"])
        self.assertNotIn("concepts_comparison", record)
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.verify(self.head, self.base), 0)
        self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())
        self.assertIn(f"--receipt {self.path}", output.getvalue())
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with patch.object(land, "ssh", side_effect=self.local_verify):
            self.assertEqual(self.publish(self.base, self.head, receipt=self.path), 0)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.head)
        self.assertNotIn("readers_words", land.read_json(land.lease_record_path(self.base, self.head)))

    def test_a_concepts_landing_published_without_its_receipt_option_is_judged_the_same(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with patch.object(land, "ssh", return_value=subprocess.CompletedProcess([], 1, "", "no witness")), \
                self.assertRaisesRegex(land.Refusal, "could not verify the receipt witness"):
            self.publish(self.base, self.head)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        with patch.object(land, "ssh", side_effect=self.local_verify):
            self.assertEqual(self.publish(self.base, self.head), 0)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.head)

    def test_publish_takes_its_receipt_named_through_a_parent_folder(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with patch.object(land, "ssh", side_effect=self.local_verify):
            self.assertEqual(self.publish(self.base, self.head,
                                          receipt=self.folder / ".." / self.folder.name / self.path.name), 0)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.head)

    def test_verify_refuses_a_page_report_that_changes_while_it_runs_in_the_short_form_and_beside_a_full_check(self):
        self.topic("Concepts/page.html")
        for full in (None, 0):
            self.concept_receipt(full=full)
            for name in land.PAGE_CHECKS:
                with self.subTest(full=full, page=name):
                    LandingFixture.refuse_a_file_that_changes_during_verify(
                        self, self.folder / f"{name}.json", "page_checks disagrees with the receipt")

    def test_light_failure_is_a_blocker_and_publish_stops(self):
        self.topic("Concepts/page.html")
        record = self.concept_receipt(lint=1)
        self.assertEqual(record["exit_code"], 2)
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with self.assertRaisesRegex(land.Refusal, "checker exit 2 blocks publication"):
            self.publish(self.base, self.head, receipt=self.path)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    def test_light_publication_refuses_a_holder_that_expired_during_the_receipt_checks(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        self.git(self.shared, "merge", "--ff-only", self.branch)
        real = land.verify_witness

        def witness_then_age(*args, **kwargs):
            result = real(*args, **kwargs)
            age_holder(self.held)
            return result

        with patch.object(land, "ssh", side_effect=self.local_verify), \
                patch.object(land, "verify_witness", side_effect=witness_then_age):
            with self.assertRaisesRegex(land.Refusal, "hold ended before main is pushed to"):
                self.publish(self.base, self.head, receipt=self.path)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    RED = json.dumps({"status": "fail", "failures": ["L-2 busy-button/thinking source sizes differ"]})
    GREEN = json.dumps({"status": "pass", "failures": []})

    def assert_page_stop(self, code, reason, **options):
        self.assertEqual(self.concept_receipt(**options)["exit_code"], code)
        self.let_a_reader_judge()
        with redirect_stdout(io.StringIO()) as output, self.assertRaisesRegex(land.Refusal, reason):
            self.verify(self.head, self.base)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())
        self.git(self.shared, "merge", "--ff-only", self.branch)
        for options in ({}, {"receipt": self.path}):
            with self.assertRaisesRegex(land.Refusal, reason):
                self.publish(self.base, self.head, **options)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)
        self.git(self.shared, "reset", "--keep", self.base)

    def test_each_red_page_check_stops_the_short_form(self):
        self.topic("Concepts/page.html")
        for name in land.PAGE_CHECKS:
            with self.subTest(name=name):
                self.assert_page_stop(2, rf"checker exit 2 blocks publication; {name}: fail \(exit 1\)\. No reader's word covers",
                                      pages={name: (1, self.RED)})

    def test_the_full_check_alone_judges_a_red_page_it_was_asked_about(self):
        self.topic("Concepts/page.html")
        red = {land.PAGE_CHECKS[1]: (1, self.RED)}
        self.assert_page_stop(2, "checker exit 2 blocks publication; the full check's blocking rows: row one. No reader's word",
                              full=2, pages=red)
        record = self.concept_receipt(full=1, pages=red)
        self.assertEqual((record["exit_code"], record["concepts_comparison"]["exit_code"]), (1, 2))
        self.assertEqual(self.verify(self.head, self.base), 0)

    def test_a_page_check_without_a_clear_answer_could_not_run(self):
        name = land.PAGE_CHECKS[1]
        cases = [(0, self.GREEN, "pass"), (1, self.RED, "fail"),
                 (0, '{"status": "pass", "failures": [], "returncode": 0}', "pass"),
                 (1, '{"status": "fail", "failures": ["one", {"error": ["of its own"]}], "returncode": 1}', "fail")]
        cases += [(code, text, "could not run") for code, text in (
            (1, ""), (0, ""), (124, ""), (-9, self.GREEN), (0, self.RED), (1, self.GREEN), (2, self.RED),
            (0, '{"status": "pass"}'), (1, '{"status": "fail", "failures": []}'), (0, "[]"),
            (0, '{"status": "pass", "failures": ["one"]}'), (1, '{"status": "pass", "failures": ["one"]}'),
            (0, '{"status": "fail", "failures": []}'), (1, '{"status": "red", "failures": ["one"]}'),
            (1, '{"failures": ["one"]}'), (1, '{"status": ["fail"], "failures": ["one"]}'),
            (0, "null"), (0, '"pass"'), (0, "0"), (0, '{"status": "pass", "failures": null}'),
            (0, '{"status": "pass", "failures": ""}'), (1, '{"status": "fail", "failures": "bad"}'),
            (1, '{"status": "fail", "failures": {"one": 1}}'), (1, '{"status": "fail", "failures": 1}'),
            (True, self.RED), (False, self.GREEN),
            *((1, json.dumps({"status": "fail", "failures": ["one"], "returncode": code})) for code in (0, 2, None, True)),
            *((0, json.dumps({"status": "pass", "failures": [], "returncode": code})) for code in (1, -9, None, False)),
            *((1, json.dumps({"status": "fail", "failures": ["one", {"error": error}]})) for error in (
                "subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal", "validator_no_output",
                "validator_output_not_json", "validator_failed_without_reported_failures",
                "validator_output_contract_invalid", "subcheck_exception")))]
        for code, text, expected in cases:
            with self.subTest(code=code, text=text):
                (self.folder / f"{name}.json").write_text(text, encoding="utf-8")
                self.assertEqual(land.page_result(self.folder, name, code)["result"], expected)

    def test_the_total_that_came_with_a_page_answer_has_to_fit_its_rows(self):
        rows = [f"finding {number}" for number in range(land.PAGE_ROWS_IN_RUN_GATES)]
        for listed, count, expected in ((0, 0, "pass"), (1, 1, "fail"), (50, 50, "fail"), (50, 60, "fail"),
                                        (0, 1, "could not run"), (1, 0, "could not run"), (1, 2, "could not run"),
                                        (49, 60, "could not run"), (0, -1, "could not run"), (0, None, "could not run"),
                                        (0, False, "could not run"), (1, True, "could not run"), (1, "1", "could not run"),
                                        (0, 0.0, "could not run"), (1, 1.0, "could not run")):
            with self.subTest(listed=listed, count=count):
                document = {"status": "fail" if listed else "pass", "failures": rows[:listed]}
                self.assertEqual(land.page_answer(document, counts=(count,)), expected)
                complete = "could not run" if (listed, count) == (50, 60) else expected
                self.assertEqual(land.page_answer(document, counts=(count,), rows_kept=None), complete)

    def assert_unanswered_page_stops(self, text):
        self.topic("Concepts/page.html")
        name = land.PAGE_CHECKS[1]
        self.assert_page_stop(3, f"{name}: could not run \\(exit 1\\).*read the reports and the \\.stderr files",
                              pages={name: (1, text)})

    def test_a_page_check_that_could_not_run_stops_the_landing_as_exit_three(self):
        self.assert_unanswered_page_stops("")

    def test_a_page_check_that_could_not_run_and_left_its_reason_in_its_report_sends_the_lander_there(self):
        self.assert_unanswered_page_stops(json.dumps({"status": "fail", "failures": [{"error": "validator_no_output"}]}))

    def test_a_page_check_that_could_not_run_outranks_a_red_one(self):
        self.topic("Concepts/page.html")
        self.assert_page_stop(3, "checker exit 3 blocks publication", pages={
            land.PAGE_CHECKS[0]: (1, self.RED), land.PAGE_CHECKS[3]: (1, "")})

    def test_a_page_report_changed_after_the_check_or_missing_from_the_receipt_is_refused(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        report = self.folder / f"{land.PAGE_CHECKS[2]}.json"
        kept = report.read_text(encoding="utf-8")
        for swapped in (self.RED, self.GREEN + "\n"):
            with self.subTest(swapped=swapped):
                self.assertNotEqual(swapped, kept)
                report.write_text(swapped, encoding="utf-8")
                with self.assertRaisesRegex(land.Refusal, "disagrees with the receipt"):
                    self.verify(self.head, self.base)
        report.write_text(kept, encoding="utf-8")
        self.assertEqual(self.verify(self.head, self.base), 0)
        light = land.read_json(self.folder / "concepts-check.json")
        light.pop("page_checks")
        land.write_json(self.folder / "concepts-check.json", light)
        with self.assertRaisesRegex(land.Refusal, "SHA-256|four page checks"):
            self.verify(self.head, self.base)

    def test_a_report_that_does_not_record_the_four_page_checks_with_their_exit_codes_is_refused_by_that_name(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        path = self.folder / "concepts-check.json"
        report = land.read_json(path)
        first, *others = land.PAGE_CHECKS
        pages = report["page_checks"]

        def judge(recorded):
            land.write_json(path, {**report, "page_checks": recorded})
            land.validate_concepts_report(self.folder, {"report": str(path), "report_sha256": land.file_hash(path),
                                                        "exit_code": 0}, self.head, self.base, 0)

        judge(pages)
        for recorded in (None, "pass", 4, [], list(land.PAGE_CHECKS), {}, {name: pages[name] for name in others},
                         {**pages, "a-fifth": pages[first]}, {**pages, first: "pass"}, {**pages, first: None},
                         *({**pages, first: {**pages[first], "exit_code": code}} for code in (None, "0", False, 0.0))):
            with self.subTest(recorded=recorded), self.assertRaisesRegex(land.Refusal, "does not record the four page checks"):
                judge(recorded)

    def test_the_exit_code_of_the_short_form_for_every_answer_of_its_checks(self):
        for shard, lint, results, expected in (
                (0, 0, ("pass", "pass"), 0), (1, 0, ("pass", "pass"), 2), (0, 1, ("pass", "pass"), 2),
                (0, 0, ("pass", "fail"), 2), (1, 1, ("fail", "fail"), 2), (0, 0, ("fail", "could not run"), 3),
                (1, 1, ("could not run", "pass"), 3), *((code, 0, ("pass", "pass"), 3) for code in (2, 3, 124, -9)),
                *((0, code, ("pass", "pass"), 3) for code in (2, 3, 124, -9))):
            with self.subTest(shard=shard, lint=lint, results=results):
                pages = {name: {"result": result} for name, result in zip(land.PAGE_CHECKS, results)}
                self.assertEqual(land.concepts_exit(shard, lint, pages), expected)

    def test_a_page_report_changed_under_a_full_comparison_is_refused_where_the_check_ends(self):
        self.topic("Concepts/page.html")
        record = self.concept_receipt(full=0)
        verified = lambda: land.verify_record(self.folder, record, "nas1", self.ref, self.head, self.tree, self.base)
        verified()
        report = self.folder / f"{land.PAGE_CHECKS[2]}.json"
        for swapped, field in ((self.RED, "exit_code"), (self.GREEN + "\n", "page_checks")):
            with self.subTest(swapped=swapped):
                report.write_text(swapped, encoding="utf-8")
                with self.assertRaisesRegex(land.Refusal, f"{field} disagrees with the receipt"):
                    verified()

    def test_a_red_path_check_is_named_with_the_way_out(self):
        self.topic("Concepts/page.html")
        self.assert_page_stop(2, r"checker exit 2 blocks publication; lint-path-refs: exit 1\. No reader's word covers", lint=1)

    def test_page_checks_run_at_the_same_time_as_run_gates_runs_them(self):
        together = threading.Barrier(len(land.PAGE_CHECKS), timeout=20)

        def capture(args, root, stdout, stderr):
            self.assertEqual(args, ("python3", "-B", "scripts/pm-plans-verify.py", stdout.stem))
            together.wait()
            stdout.write_text(self.GREEN, encoding="utf-8")
            return 0, 1

        with patch.object(land, "capture", side_effect=capture):
            pages, seconds = land.run_page_checks(self.folder, self.remote)
        self.assertEqual({name: page["result"] for name, page in pages.items()}, dict.fromkeys(land.PAGE_CHECKS, "pass"))
        self.assertEqual(seconds, 1)

    def test_failed_shard_check_also_blocks_light_mode(self):
        self.topic("Concepts/page.html")
        self.assertEqual(self.concept_receipt(shard=1)["exit_code"], 2)

    def test_comparison_binds_both_reports_and_uses_the_full_verdict(self):
        self.topic("Concepts/page.html")
        record = self.concept_receipt(lint=1, full=0)
        self.assertEqual(record["kind"], "concepts-only")
        self.assertEqual(record["exit_code"], 0)
        self.assertEqual(record["concepts_comparison"]["exit_code"], 2)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.verify(self.head, self.base), 0)
        (self.folder / "path-refs.json").write_text("{}")
        with self.assertRaisesRegex(land.Refusal, "path_ref_report_sha256"):
            self.verify(self.head, self.base)

    def test_verify_and_publish_reject_scope_even_with_a_matching_receipt(self):
        def lint(args, root, out, err):
            if tuple(args) != land.PATH_LINT:
                return self.page_output(out.stem, out)
            land.write_json(out, {"check": "lint-path-refs", "status": "pass", "failures": []})
            return 0, 1

        self.pages = {}
        with patch.object(land, "capture", side_effect=lint):
            fields = land.run_concepts_check(self.folder, self.remote, self.head, self.base, 0, 1)
        self.make_record(fields.pop("exit_code"), **fields, kind="concepts-only", concepts_base=self.base)
        with (patch.object(land, "ssh") as witness,
              self.assertRaisesRegex(land.Refusal, "outside Concepts/: tracked.txt")):
            land.verify_receipt(self.path, self.head, self.base)
        witness.assert_not_called()
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with self.assertRaisesRegex(land.Refusal, "outside Concepts/: tracked.txt"):
            self.publish(self.base, self.head, receipt=self.path)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    def test_pinned_check_transports_comparison_options(self):
        self.topic("Concepts/page.html")
        self.concept_receipt(full=0)
        with (patch.object(land, "new_run", return_value=self.folder),
              patch.object(land, "start_remote_job") as start,
              patch.object(land, "cleanup_after_check"), redirect_stdout(io.StringIO()) as output):
            self.assertEqual(land.check_topic(self.shared, self.branch, "nas1",
                                              concepts_only=True, compare_full=True), 0)
        start.assert_called_once_with(self.folder, "nas1", self.ref, self.head, self.tree,
                                      self.base, self.base, False, concepts_only=True, compare_full=True)
        self.assertIn("Landing checker exit 0", output.getvalue())
        self.assertIn("Concepts-only comparison exit 0", output.getvalue())

    def test_publish_rejects_light_member_after_a_full_batch_predecessor(self):
        self.put(self.shared, "scripts/first.py", "full check\n")
        self.git(self.shared, "add", "--", "scripts/first.py")
        self.git(self.shared, "commit", "-m", "first batch member requires the full check")
        predecessor = land.revision(self.shared, "HEAD")
        self.git(self.shared, "push", "origin", f"{predecessor}:{land.MAIN_REF}")
        self.git(self.shared, "fetch", "origin")
        self.topic("Concepts/page.html")
        self.concept_receipt(main=predecessor)
        self.lock = land.LOCK_DIR
        BatchVerifyTests.earlier_receipt(self, predecessor)
        BatchVerifyTests.holder(self, self.base,
                                [f"fix/first {predecessor} {self.folder / 'earlier.record.json'}"])
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with patch.object(land, "ssh", side_effect=self.local_verify):
            reason = "the previous member has a full landing report"
            with self.assertRaisesRegex(land.Refusal, reason):
                land.verify_receipt(self.path, self.head, batch_start=self.base)
            with self.assertRaisesRegex(land.Refusal, reason):
                self.publish(predecessor, self.head, receipt=self.path)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), predecessor)

    def test_publish_rechecks_batch_age_after_verify(self):
        self.topic("Concepts/page.html")
        self.concept_receipt()
        self.lock = land.LOCK_DIR
        BatchVerifyTests.holder(self, self.base)
        self.git(self.shared, "merge", "--ff-only", self.branch)
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()):
            self.assertEqual(land.verify_receipt(self.path, self.head, batch_start=self.base), 0)
            held = self.lock / "held/holder.txt"
            first_push = land.iso(land.now_utc() - timedelta(hours=3))
            held.write_text(held.read_text() + f"batch-first-push: {first_push}\n", encoding="utf-8")
            with self.assertRaisesRegex(land.Refusal, "past the two hours"):
                self.publish(self.base, self.head, receipt=self.path)
        self.assertEqual(land.revision(self.origin, land.MAIN_REF), self.base)

    def test_light_members_compare_passing_results_in_a_batch(self):
        self.topic("Concepts/first.html")
        prior_head = self.head
        prior = self.concept_receipt()
        land.require_batch_judgment(self.shared, self.base, prior_head, self.base, prior, [], 1,
                                    receipt_folder=self.folder)
        prior_path = self.path
        self.git(self.shared, "merge", "--ff-only", self.branch)
        self.put(self.shared, "Concepts/second.html", "second\n")
        self.git(self.shared, "add", "--", "Concepts/second.html")
        self.git(self.shared, "commit", "-m", "second member")
        head = land.revision(self.shared, "HEAD")
        second = self.runs / "second"
        second.mkdir()

        def lint(args, root, out, err):
            if tuple(args) != land.PATH_LINT:
                return self.page_output(out.stem, out)
            land.write_json(out, {"check": "lint-path-refs", "status": "pass", "failures": []})
            return 0, 1

        self.pages = {}
        with patch.object(land, "capture", side_effect=lint):
            current = land.run_concepts_check(second, self.shared, head, prior_head, 0, 1)
        current.update(kind="concepts-only", concepts_base=prior_head, shard_exit_code=0)
        rows, malformed = land.batch_rows({"batch-landing": [f"fix/first {prior_head} {prior_path}"]})
        self.assertEqual(malformed, [])
        land.require_batch_judgment(self.shared, self.base, head, prior_head, current, rows, 2,
                                    receipt_folder=second)
        prior.pop("kind")
        land.write_json(prior_path, prior)
        with self.assertRaisesRegex(land.Refusal, "use --compare-full"):
            land.require_batch_judgment(self.shared, self.base, head, prior_head, current, rows, 2,
                                        receipt_folder=second)


def age_holder(held, minutes=100):
    when = time.time() - minutes * 60
    moment = land.iso(datetime.fromtimestamp(when, timezone.utc))
    (held / "holder.txt").write_text(f"agent: fixture\ntime: {moment}\n", encoding="utf-8")
    for path in (held / "holder.txt", held):
        os.utime(path, (when, when))


class LandingLockTests(unittest.TestCase):

    setUp = LandingFixture.setUp
    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder
    local_verify = LandingFixture.local_verify
    verify = LandingFixture.verify
    rollback_check = LandingFixture.rollback_check

    def free_lock(self):
        path = self.root / "free-lock"
        path.mkdir(exist_ok=True)
        return path

    def test_verify_refuses_a_free_landing_lock(self):
        self.make_record(1)
        with patch.object(land, "LOCK_DIR", self.free_lock()), \
                patch.object(land, "ssh", side_effect=self.local_verify) as ssh:
            with self.assertRaisesRegex(land.Refusal, "verify runs only while the landing lock is held"):
                land.verify_receipt(self.path)
        ssh.assert_not_called()
        errors = io.StringIO()
        with patch.object(land, "LOCK_DIR", self.free_lock()), redirect_stderr(errors):
            self.assertEqual(land.main(["verify", "--receipt", str(self.path)]), 3)
        self.assertIn("verify runs only while the landing lock is held", errors.getvalue())

    def test_verify_refuses_a_holder_it_cannot_read(self):
        self.make_record(1)
        (self.held / "holder.txt").unlink()
        with self.assertRaisesRegex(land.Refusal, "holder.txt cannot be read"):
            land.verify_receipt(self.path)
        for text in ("", "agent fixture\n"):
            with self.subTest(text=text):
                (self.held / "holder.txt").write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(land.Refusal, "being written or is broken"):
                    land.verify_receipt(self.path)

    def test_verify_refuses_a_holder_whose_90_minutes_ran_out(self):
        self.make_record(1)
        when = time.time() - 100 * 60
        moment = land.iso(datetime.fromtimestamp(when, timezone.utc))
        (self.held / "holder.txt").write_text(f"agent: fixture\ntime: {moment}\n", encoding="utf-8")
        for path in (self.held / "holder.txt", self.held):
            os.utime(path, (when, when))
        with self.assertRaisesRegex(land.Refusal, "nothing written for 100 min"):
            land.verify_receipt(self.path)
        with patch.object(land, "LOCK_DIR", self.root / "free-lock"):
            with self.assertRaisesRegex(land.Refusal, "cannot be read"):
                land.verify_receipt(self.path)
        self.write_holder()
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()):
            self.assertEqual(land.verify_receipt(self.path), 0)

    def test_verify_runs_while_the_lock_is_held(self):
        self.make_record(1)
        output = io.StringIO()
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(output):
            self.assertEqual(land.verify_receipt(self.path), 0)
        self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())

    def test_rollback_check_refuses_a_free_landing_lock(self):
        with patch.object(land, "LOCK_DIR", self.free_lock()):
            code, errors = self.rollback_check("a" * 40, "b" * 40)
        self.assertEqual(code, 3)
        self.assertIn("verify --rollback-check runs only while the landing lock is held", errors)

    def witness_then(self, action):
        def witness(*args, **kwargs):
            result = self.local_verify(*args, **kwargs)
            action()
            return result
        return witness

    def test_verify_refuses_a_lock_that_vanishes_during_the_witness(self):
        self.make_record(1)
        output = io.StringIO()
        with patch.object(land, "ssh",
                          side_effect=self.witness_then(lambda: self.held.rename(self.root / "held-released"))), \
                redirect_stdout(output):
            with self.assertRaisesRegex(land.Refusal, "hold ended before the lease is printed.*cannot be read"):
                land.verify_receipt(self.path)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())

    def test_verify_rereads_the_single_landing_admission_after_the_witness(self):
        self.make_record(1)

        def two_batches():
            (self.held / "holder.txt").write_text(
                f"agent: fixture\nbatch-start: {self.base}\nbatch-start: {'f' * 40}\ntime: {land.iso()}\n",
                encoding="utf-8")

        with patch.object(land, "ssh", side_effect=self.witness_then(two_batches)):
            with self.assertRaisesRegex(land.Refusal, "names two batch-starts"):
                land.verify_receipt(self.path)

    def test_verify_refuses_a_holder_that_expires_during_the_witness(self):
        self.make_record(1)
        output = io.StringIO()
        with patch.object(land, "ssh", side_effect=self.witness_then(lambda: age_holder(self.held))), \
                redirect_stdout(output):
            with self.assertRaisesRegex(land.Refusal,
                                        "hold ended before the lease is printed.*nothing written for 100 min"):
                land.verify_receipt(self.path)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())

    def test_rollback_check_refuses_a_holder_that_expires_during_the_path_check(self):
        self.put(self.shared, "tracked.txt", "rollback target\n")
        self.git(self.shared, "commit", "-am", "rollback target")
        target = land.revision(self.shared, "HEAD")
        self.put(self.shared, "tracked.txt", "rollback candidate\n")
        self.git(self.shared, "commit", "-am", "rollback candidate")
        candidate = land.revision(self.shared, "HEAD")
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, target)
        self.assertEqual(self.rollback_check(candidate, target), (0, ""))
        real = land.tracklist

        def tracklist_then_age(root, rev):
            names = real(root, rev)
            age_holder(self.held)
            return names

        with patch.object(land, "tracklist", side_effect=tracklist_then_age):
            code, errors = self.rollback_check(candidate, target)
        self.assertEqual(code, 3)
        self.assertIn("the landing lock's hold ended before the rollback is reported safe", errors)
        self.assertIn("nothing written for 100 min", errors)
        self.assertEqual(land.revision(self.shared, "HEAD"), candidate)


class PublishAllTargetsTests(unittest.TestCase):
    """publish pushes the landed SHA to every configured push target under one lease and verifies each."""

    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    publish = LandingFixture.publish
    issue_lease = LandingFixture.issue_lease

    def setUp(self):
        LandingFixture.setUp(self)
        self.git(self.shared, "merge", "--ff-only", self.head)

    write_holder = LandingFixture.write_holder

    def bare(self, name, main):
        path = self.root / name
        self.git(self.shared, "clone", "--bare", str(self.shared), str(path))
        self.git(path, "update-ref", land.MAIN_REF, main)
        return path

    def tip(self, bare):
        return land.git(bare, "rev-parse", land.MAIN_REF).stdout.strip()

    def two_push_urls(self):
        nas = self.bare("nas.git", self.base)
        self.git(self.shared, "config", "--add", "remote.origin.pushurl", str(self.origin))
        self.git(self.shared, "config", "--add", "remote.origin.pushurl", str(nas))
        return nas

    def test_publish_reaches_every_push_url(self):
        nas = self.two_push_urls()
        self.git(self.shared, "remote", "add", "pm-land-push-probe", str(nas))
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.publish(self.base, self.head), 0)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)
        self.assertIn(str(self.origin), output.getvalue())
        self.assertIn(str(nas), output.getvalue())

    def test_publish_refuses_a_free_landing_lock_before_it_pushes(self):
        nas = self.two_push_urls()
        with patch.object(land, "LOCK_DIR", self.root / "free-lock"):
            with self.assertRaisesRegex(land.Refusal, "publish runs only while the landing lock is held"):
                self.publish(self.base, self.head)
        self.assertEqual(self.tip(self.origin), self.base)
        self.assertEqual(self.tip(nas), self.base)

    def test_publish_pushes_every_target_while_the_lock_is_held(self):
        nas = self.two_push_urls()
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.publish(self.base, self.head), 0)
        self.assertEqual((self.tip(self.origin), self.tip(nas)), (self.head, self.head))
        self.assertEqual(output.getvalue().count("main verified"), 2)

    def test_publish_uses_commit_id_when_branch_has_the_same_name(self):
        nas = self.two_push_urls()
        self.git(self.shared, "update-ref", f"refs/heads/{self.head}", self.base)

        self.assertEqual(self.publish(self.base, self.head), 0)

        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)

    def test_publish_uses_git_push_urls_after_a_list_reset(self):
        retired = self.bare("retired.git", self.base)
        self.git(self.shared, "config", "--add", "remote.origin.pushurl", str(retired))
        self.git(self.shared, "config", "--add", "remote.origin.pushurl", "")
        nas = self.two_push_urls()

        self.assertEqual(self.publish(self.base, self.head), 0)

        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)
        self.assertEqual(self.tip(retired), self.base)

    def test_publish_refuses_endpoint_rewrites_before_any_push(self):
        nas = self.two_push_urls()
        other = self.bare("other.git", self.base)
        redirected = self.bare("redirected.git", self.base)
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        push_rewrite = f"url.{other}.pushInsteadOf"
        fetch_rewrite = f"url.{other}.insteadOf"
        second_rewrite = f"url.{redirected}.insteadOf"
        for rules in (((push_rewrite, self.origin),),
                      ((fetch_rewrite, self.origin), (second_rewrite, other))):
            with self.subTest(rules=rules):
                for key, alias in rules:
                    self.git(self.shared, "config", key, str(alias))
                try:
                    with patch.object(land, "git", wraps=land.git) as git:
                        with self.assertRaisesRegex(land.Refusal, "would rewrite push target"):
                            self.publish(self.base, self.head)
                        self.assertFalse(any(call.args[1] == "push" for call in git.call_args_list))
                    for bare in (nas, other, redirected):
                        self.assertEqual(self.tip(bare), self.base)
                finally:
                    for key, _ in rules:
                        self.git(self.shared, "config", "--unset", key)

    def test_publish_refuses_a_commit_other_than_the_checkout_main(self):
        nas = self.two_push_urls()
        self.git(self.shared, "commit", "--allow-empty", "-m", "next landing")
        current_main = land.revision(self.shared, land.MAIN_REF)

        with self.assertRaises(land.Refusal) as refusal:
            self.publish(self.base, self.head)

        self.assertIn(f"landed commit {self.head} differs from {land.MAIN_REF} at {current_main}",
                      str(refusal.exception))
        self.assertEqual(self.tip(self.origin), self.base)
        self.assertEqual(self.tip(nas), self.base)

    def test_publish_refuses_tag_object_ids_without_pushing(self):
        nas = self.two_push_urls()
        self.git(self.shared, "tag", "-a", "lease-tag", self.base, "-m", "tagged lease")
        self.git(self.shared, "tag", "-a", "commit-tag", self.head, "-m", "tagged candidate")
        lease_tag = land.revision(self.shared, "refs/tags/lease-tag")
        commit_tag = land.revision(self.shared, "refs/tags/commit-tag")

        for label, lease, commit in (("publication lease", lease_tag, self.head),
                                     ("landed commit", self.base, commit_tag)):
            with self.subTest(argument=label), patch.object(land, "git", wraps=land.git) as git:
                with self.assertRaisesRegex(land.Refusal, f"{label} is not a commit"):
                    self.publish(lease, commit)
                self.assertFalse(any(call.args[1] == "push" for call in git.call_args_list))
                self.assertEqual(self.tip(self.origin), self.base)
                self.assertEqual(self.tip(nas), self.base)

    def test_verified_publish_updates_both_named_tracking_refs(self):
        nas = self.two_push_urls()
        self.git(self.shared, "remote", "add", "truenas-backup", str(nas))
        self.git(self.shared, "fetch", "truenas-backup")
        # Both targets are at the lease, with a stale local backup tracking ref.
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        self.git(nas, "update-ref", land.MAIN_REF, self.head, self.base)
        self.git(self.shared, "fetch", "origin")
        self.git(self.shared, "commit", "--allow-empty", "-m", "next landing")
        landed = land.revision(self.shared, land.MAIN_REF)

        self.assertEqual(self.publish(self.head, landed), 0)

        self.assertEqual(land.full_main(self.shared), landed)
        self.assertEqual(land.revision(self.shared, "refs/remotes/truenas-backup/main"), landed)

    def test_publish_only_updates_tracking_refs_for_verified_fetch_endpoints(self):
        nas = self.two_push_urls()
        fetch_only = self.bare("fetch-only.git", self.base)
        self.git(self.shared, "remote", "set-url", "origin", str(fetch_only))
        self.git(self.shared, "remote", "add", "backup", "backup-alias")
        self.git(self.shared, "config", f"url.{nas}.insteadOf", "backup-alias")
        output = io.StringIO()

        with redirect_stdout(output):
            self.assertEqual(self.publish(self.base, self.head), 0)

        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)
        self.assertEqual(self.tip(fetch_only), self.base)
        self.assertEqual(land.revision(self.shared, "refs/remotes/origin/main"), self.base)
        self.assertEqual(land.revision(self.shared, "refs/remotes/backup/main"), self.head)
        self.assertIn("fetch origin before the next verify", output.getvalue())

    def test_a_rejected_push_fails_loudly_naming_that_remote(self):
        diverged = self.git(self.shared, "commit-tree", self.tree, "-p", self.base,
                            "-m", "someone else's landing").stdout.strip()
        nas = self.bare("nas.git", diverged)
        self.git(self.shared, "remote", "add", "truenas-backup", str(nas))
        with self.assertRaisesRegex(land.Refusal, "truenas-backup"):
            self.publish(self.base, self.head)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), diverged)

    def test_failed_push_counts_as_landed_when_main_reads_back_at_commit(self):
        nas = self.two_push_urls()
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        self.git(self.origin, "config", "receive.hideRefs", land.MAIN_REF)
        self.git(self.shared, "remote", "add", "backup", str(nas))
        output, errors = io.StringIO(), io.StringIO()

        with redirect_stdout(output), redirect_stderr(errors):
            self.assertEqual(self.publish(self.base, self.head), 0)

        self.assertIn(f"Published {self.head} to remote origin ({self.origin}): main verified",
                      output.getvalue())
        self.assertIn("failed to push some refs", errors.getvalue())
        self.assertEqual(self.tip(nas), self.head)
        for name in ("origin", "backup"):
            self.assertEqual(land.revision(self.shared, f"refs/remotes/{name}/main"), self.head)

    def test_partial_publish_refusal_lists_verified_and_failed_targets(self):
        nas = self.two_push_urls()
        rejected = self.bare("rejected.git", self.base)
        self.git(self.shared, "remote", "add", "rejecting", str(rejected))
        hook = self.put(rejected, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.git(rejected, "config", "core.hooksPath", str(hook.parent))
        errors = io.StringIO()
        self.issue_lease()

        with redirect_stderr(errors):
            self.assertEqual(land.main(["publish", "--repo", str(self.shared),
                                        "--lease", self.base, "--commit", self.head]), 3)

        report = errors.getvalue()
        for target in (self.origin, nas):
            self.assertIn(f"Published {self.head} to remote origin ({target}): main verified", report)
            self.assertEqual(self.tip(target), self.head)
        self.assertIn(f"remote rejecting ({rejected}): push exited 1", report)
        self.assertIn("the landed targets are published; fix the failing one and rerun publish "
                      "with the same arguments (landed targets report up to date)", report)
        self.assertEqual(self.tip(rejected), self.base)

    def test_behind_target_refuses_with_a_leased_catch_up_command(self):
        nas = self.bare("behind mirror.git", self.base)
        self.git(self.shared, "remote", "add", "truenas-backup", str(nas))
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        self.git(self.shared, "update-ref", f"refs/heads/{self.head}", self.base)
        self.git(self.shared, "commit", "--allow-empty", "-m", "next landing")
        landed = land.revision(self.shared, land.MAIN_REF)

        with self.assertRaises(land.Refusal) as refusal:
            self.publish(self.head, landed)

        self.assertEqual(self.tip(self.origin), landed)
        self.assertEqual(self.tip(nas), self.base)
        self.assertIn(f"remote truenas-backup ({nas}): main at {self.base} is behind "
                      f"publication lease {self.head}", str(refusal.exception))
        repair = next(line for line in str(refusal.exception).splitlines() if line.startswith("git -C "))
        args = shlex.split(repair)
        self.assertEqual(args, ["git", "-C", str(self.shared), "push", "--no-follow-tags",
                                f"--force-with-lease={land.MAIN_REF}:{self.base}",
                                "--", str(nas), f"{self.head}^{{commit}}:{land.MAIN_REF}"])

        land.command(args)
        self.assertEqual(self.tip(nas), self.head)
        self.assertEqual(self.publish(self.head, landed), 0)
        self.assertEqual(self.tip(nas), landed)

    def test_publish_and_catch_up_do_not_follow_annotated_tags(self):
        nas = self.two_push_urls()
        self.git(self.origin, "update-ref", land.MAIN_REF, self.head, self.base)
        self.git(self.shared, "tag", "-a", "local-tag", self.head, "-m", "do not publish")
        self.git(self.shared, "config", "push.followTags", "true")
        self.git(self.shared, "commit", "--allow-empty", "-m", "next landing")
        landed = land.revision(self.shared, land.MAIN_REF)

        with self.assertRaises(land.Refusal) as refusal:
            self.publish(self.head, landed)

        repair = next(line for line in str(refusal.exception).splitlines() if line.startswith("git -C "))
        land.command(shlex.split(repair))
        self.assertEqual(self.tip(self.origin), landed)
        self.assertEqual(self.tip(nas), self.head)
        for target in (self.origin, nas):
            with self.subTest(target=target):
                result = self.git(target, "show-ref", "--verify", "--quiet", "refs/tags/local-tag", check=False)
                self.assertEqual(result.returncode, 1)

    def test_every_push_carries_the_same_safety_lease(self):
        nas = self.two_push_urls()
        real = land.git
        pushes = []

        def recording(root, *args, **kwargs):
            if args and args[0] == "push":
                pushes.append(args)
            return real(root, *args, **kwargs)

        with patch.object(land, "git", side_effect=recording):
            self.assertEqual(self.publish(self.base, self.head), 0)
        self.assertEqual(len(pushes), 2)
        for args in pushes:
            self.assertIn(f"--force-with-lease={land.MAIN_REF}:{self.base}", args)
            self.assertIn(f"{self.head}^{{commit}}:{land.MAIN_REF}", args)
        self.assertEqual({args[-2] for args in pushes}, {str(self.origin), str(nas)})

    def test_publish_lists_deduplicated_targets_before_the_first_push(self):
        nas = self.two_push_urls()
        self.git(self.shared, "config", "--add", "remote.origin.pushurl", str(nas))
        self.git(self.shared, "remote", "add", "truenas-backup", str(nas))
        real = land.git
        output = io.StringIO()
        previews = []

        def recording(root, *args, **kwargs):
            if args[0] == "push":
                previews.append(output.getvalue())
            return real(root, *args, **kwargs)

        with redirect_stdout(output), patch.object(land, "git", side_effect=recording):
            self.assertEqual(self.publish(self.base, self.head), 0)

        self.assertEqual(len(previews), 2)
        self.assertEqual(previews[0].splitlines(), [
            "Push targets:",
            f"  remote origin ({self.origin})",
            f"  remote origin, truenas-backup ({nas})",
        ])

    def test_a_target_whose_main_differs_after_the_push_is_named(self):
        nas = self.two_push_urls()
        real = land.pushed_main

        def unmoved(root, url):
            if url == str(nas):
                return self.base
            return real(root, url)

        with patch.object(land, "pushed_main", side_effect=unmoved):
            with self.assertRaisesRegex(land.Refusal, re.escape(str(nas))):
                self.publish(self.base, self.head)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)

    def test_publish_rereads_the_hold_before_each_push_target(self):
        nas = self.two_push_urls()
        real, pushes = land.git, []

        def git_then_age(root, *args, **kwargs):
            result = real(root, *args, **kwargs)
            if args and args[0] == "push":
                pushes.append(args)
                if len(pushes) == 1:
                    age_holder(self.held)
            return result

        errors = io.StringIO()
        self.issue_lease()
        with patch.object(land, "git", side_effect=git_then_age), redirect_stderr(errors):
            self.assertEqual(land.main(["publish", "--repo", str(self.shared), "--lease", self.base,
                                        "--commit", self.head]), 3)

        report = errors.getvalue()
        self.assertIn("the landing lock's hold ended before main is pushed to", report)
        self.assertIn("nothing written for 100 min", report)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.base)
        self.assertIn(f"Published {self.head} to remote origin ({self.origin}): main verified", report)

    def test_partial_publish_retries_with_the_original_lease_and_prints_the_command(self):
        nas = self.two_push_urls()
        rejected = self.bare("rejected.git", self.base)
        self.git(self.shared, "remote", "add", "rejecting", str(rejected))
        hook = self.put(rejected, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.git(rejected, "config", "core.hooksPath", str(hook.parent))
        errors = io.StringIO()
        self.issue_lease()

        with redirect_stderr(errors):
            self.assertEqual(land.main(["publish", "--repo", str(self.shared), "--lease", self.base,
                                        "--commit", self.head]), 3)

        report = errors.getvalue()
        self.assertIn(f"--lease {self.base} --commit {self.head}", report)
        self.assertIn("rerun publish with the same arguments", report)
        self.assertEqual(self.tip(self.origin), self.head)
        self.git(self.shared, "fetch", "origin")
        with self.assertRaisesRegex(land.Refusal, "shared origin/main differs from the receipt base"):
            land.verify_receipt(self.path)
        hook.unlink()
        self.assertEqual(self.publish(self.base, self.head), 0)
        for bare in (self.origin, nas, rejected):
            self.assertEqual(self.tip(bare), self.head)


class LandingHoldIdentityTests(unittest.TestCase):

    setUp = LandingFixture.setUp
    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder
    local_verify = LandingFixture.local_verify
    verify = LandingFixture.verify
    publish = LandingFixture.publish
    issue_lease = LandingFixture.issue_lease
    rollback_check = LandingFixture.rollback_check
    bare = PublishAllTargetsTests.bare
    tip = PublishAllTargetsTests.tip
    two_push_urls = PublishAllTargetsTests.two_push_urls

    UTC_RENEWALS = (
        ("Python ISO with microseconds", "2026-12-01T19:00:00.123456+00:00", "2026-12-01T19:25:00.654321+00:00"),
        ("date -u -Iseconds", "2026-12-01T19:00:00+00:00", "2026-12-01T19:25:00+00:00"),
        ("date -u", "Tue Dec  1 19:00:00 UTC 2026", "Tue Dec  1 19:25:00 UTC 2026"),
        ("explicit UTC", "2026-12-01 19:00:00 UTC", "2026-12-01 19:25:00 UTC"),
        ("JavaScript ISO", "2026-12-01T19:00:00.123Z", "2026-12-01T19:25:00.456Z"),
        ("ISO with a note", "2026-12-01T19:00:00Z (initial)", "2026-12-01T19:25:00Z (renewed)"),
    )

    def timed_holder(self, timestamp):
        return f"agent: fixture\nbranch: {self.branch}\ntime: {timestamp}\n"

    def renew_holder(self, text):
        self.put(self.held, "holder.tmp", text).replace(self.held / "holder.txt")

    CLOCK_EPOCHS = (1764698400, 1764699900)
    CLOCK_SPELLINGS = (
        ("date -u -Ins", ("-u", "-Ins"), None, r"\d{2}:\d{2}:\d{2},\d+",
         ("2025-12-02T18:00:00,000000000+00:00", "2025-12-02T18:25:00,000000000+00:00")),
        ("Odroid 12-hour date -u", ("-u",), None, r"\d{2}:\d{2}:\d{2} [AP]M UTC",
         ("Tue Dec  1 08:28:16 PM UTC 2026", "Tue Dec  1 08:53:16 PM UTC 2026")),
        ("French date -u", ("-u",), {"LC_ALL": "fr_FR.UTF-8"}, r"[^\x00-\x7f]",
         ("mar.  1 déc. 2026 20:28:16 UTC", "mar.  1 déc. 2026 20:53:16 UTC")),
    )

    def real_clock_pair(self, arguments, env, shape):
        written = []
        for epoch in self.CLOCK_EPOCHS:
            for stamp in (("-d", f"@{epoch}"), ("-r", str(epoch))):
                try:
                    result = subprocess.run(["date", *arguments, *stamp], text=True, timeout=60, capture_output=True,
                                            env={**os.environ, **(env or {})}, check=False)
                except (OSError, subprocess.SubprocessError):
                    return None
                value = result.stdout.strip()
                if result.returncode == 0 and re.search(shape, value):
                    break
            else:
                return None
            written.append(value)
        return (written[0], written[1]) if written[0] != written[1] else None

    def clock_renewals(self):
        renewals = []
        for label, arguments, env, shape, recorded in self.CLOCK_SPELLINGS:
            renewals.append((label, *(self.real_clock_pair(arguments, env, shape) or recorded)))
        return renewals

    def renewal_holders(self):
        renewals = []
        for label, before, after in self.clock_renewals():
            renewals.append((f"{label}, unkeyed",
                             f"agent: fixture\nbranch: {self.branch}\n{before}\n",
                             f"agent: fixture\nbranch: {self.branch}\n{after}\n"))
            renewals.append((f"{label}, under utc:",
                             f"agent: fixture\nbranch: {self.branch}\nutc: {before}\n",
                             f"agent: fixture\nbranch: {self.branch}\nutc: {after}\n"))
        then, now = land.iso(land.now_utc() - timedelta(minutes=25)), land.iso()
        renewals.append(("reseal holder, utc: and phase:",
                         "agent: codex-reseal\nbranch: plans/governance-reseal-20261019\n"
                         f"utc: {then}\nphase: first check saved\n",
                         "agent: codex-reseal\nbranch: plans/governance-reseal-20261019\n"
                         f"utc: {now}\nphase: first push\n"))
        return renewals

    def test_verify_accepts_honest_progress_renewals_during_the_witness(self):
        for label, before, after in self.renewal_holders():
            with self.subTest(renewal=label):
                self.write_holder(before)

                def witness_then_renew(host, *args, **kwargs):
                    result = self.local_verify(host, *args, **kwargs)
                    self.renew_holder(after)
                    return result

                output, errors = io.StringIO(), io.StringIO()
                with (patch.object(land, "ssh", side_effect=witness_then_renew),
                      redirect_stdout(output), redirect_stderr(errors)):
                    code = land.main(["verify", "--receipt", str(self.path), "--commit", self.head,
                                      "--base", self.base])
                self.assertEqual(code, 0, f"{label}: {errors.getvalue()}")
                self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())

    def test_partial_publish_retry_accepts_honest_progress_renewals(self):
        nas = self.two_push_urls()
        self.git(self.shared, "merge", "--ff-only", self.head)
        publish_args = ["publish", "--repo", str(self.shared), "--lease", self.base, "--commit", self.head]
        hook = nas / "hooks/pre-receive"
        self.git(nas, "config", "core.hooksPath", str(hook.parent))

        for label, before, after in self.renewal_holders():
            with self.subTest(renewal=label):
                for remote in (self.origin, nas):
                    self.git(remote, "update-ref", land.MAIN_REF, self.base)
                self.git(self.shared, "fetch", "origin")
                self.put(nas, "hooks/pre-receive", "#!/bin/sh\nexit 1\n").chmod(0o755)
                self.write_holder(before)
                self.issue_lease()

                errors = io.StringIO()
                with redirect_stderr(errors):
                    self.assertEqual(land.main(publish_args), 3)
                self.assertIn("rerun publish with the same arguments", errors.getvalue())
                self.assertEqual((self.tip(self.origin), self.tip(nas)), (self.head, self.base))
                self.git(self.shared, "fetch", "origin")
                with self.assertRaisesRegex(land.Refusal, "shared origin/main differs from the receipt base"):
                    self.verify()

                hook.unlink()
                self.renew_holder(after)
                errors = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(errors):
                    code = land.main(publish_args)
                self.assertEqual(code, 0, f"{label}: {errors.getvalue()}")
                self.assertEqual((self.tip(self.origin), self.tip(nas)), (self.head, self.head))

    def test_rollback_check_accepts_honest_progress_renewals_during_the_path_check(self):
        self.git(self.shared, "merge", "--ff-only", self.head)
        tracklist = land.tracklist
        for label, before, after in self.renewal_holders():
            with self.subTest(renewal=label):
                self.write_holder(before)

                def tracklist_then_renew(root, rev):
                    names = tracklist(root, rev)
                    self.renew_holder(after)
                    return names

                with patch.object(land, "tracklist", side_effect=tracklist_then_renew), redirect_stdout(io.StringIO()):
                    code, errors = self.rollback_check(self.head, self.base)
                self.assertEqual(code, 0, f"{label}: {errors}")

    def test_holder_identity_binds_the_keyed_owner_lines_and_not_free_text(self):
        owner = f"agent: fixture\nbranch: {self.branch}\n"
        for label, before, after in self.clock_renewals():
            with self.subTest(spelling=label):
                stable = land.holder_identity_lines(f"{owner}{before}\n")
                self.assertEqual(stable, [f"agent: fixture", f"branch: {self.branch}"])
                self.assertEqual(stable, land.holder_identity_lines(f"{owner}{after}\n"))
                self.assertEqual(land.holder_identity_lines(f"{owner}utc: {before}\n"),
                                 land.holder_identity_lines(f"{owner}utc: {after}\n"))

    def test_holder_identity_binds_the_progress_keys_only_beside_an_owner_line(self):
        first, second = self.clock_renewals()[0][1:]
        reseal = ("agent: codex-reseal\nbranch: plans/governance-reseal-20261019\n"
                  f"utc: {first}\nphase: first check saved\n")
        self.assertEqual(land.holder_identity_lines(reseal),
                         land.holder_identity_lines(reseal.replace(first, second).replace("first check saved",
                                                                                          "first push")))
        self.assertNotEqual(land.holder_identity_lines(f"lander: alice\nphase: first check saved\n"),
                            land.holder_identity_lines(f"lander: alice\nphase: first push\n"))

    def test_holder_identity_binds_every_other_key_beside_an_owner_line(self):
        for before, after in (
            ("agent: alice\nbranch: fix/a", "agent: bob\nbranch: fix/a"),
            ("agent: alice\nbranch: fix/a", "agent: alice\nbranch: fix/b"),
            ("agent: alice\nagent: alice\nbranch: fix/a", "agent: alice\nagent: bob\nbranch: fix/a"),
            ("agent: alice\nbranch: fix/a\npid-start: 2026-12-01T19:00:00Z",
             "agent: alice\nbranch: fix/a\npid-start: 2026-12-01T19:25:00+00:00"),
            ("agent: alice\nbranch: fix/a\nbatch-start: 2026-12-01T19:00:00Z",
             "agent: alice\nbranch: fix/a\nbatch-start: 2026-12-01T19:25:00Z"),
            ("agent: alice\nbranch: fix/a\ntool: pm-land", "agent: alice\nbranch: fix/a\ntool: other"),
        ):
            with self.subTest(before=before):
                self.assertNotEqual(land.holder_identity_lines(before), land.holder_identity_lines(after))

    def test_holder_identity_keeps_free_text_when_no_owner_line_names_one(self):
        for label, before, after in self.clock_renewals()[:2]:
            with self.subTest(spelling=label):
                self.assertEqual(land.holder_identity_lines(f"alice fix/topic {before}\n"), ["alice fix/topic"])
                self.assertEqual(land.holder_identity_lines(f"alice fix/topic {after}\n"), ["alice fix/topic"])
        french_before, french_after = self.clock_renewals()[2][1:]
        self.assertNotEqual(land.holder_identity_lines(f"alice fix/topic {french_before}\n"),
                            land.holder_identity_lines(f"alice fix/topic {french_after}\n"))

    def test_holder_identity_survives_the_reseal_holder_s_progress_milestone(self):
        then, now = land.now_utc() - timedelta(minutes=25), land.now_utc()
        self.write_holder(f"agent: codex-reseal\nbranch: plans/governance-reseal-20261019\n"
                          f"utc: {land.iso(then)}\nphase: first check saved\n")
        entry = land.require_held_lock(land.LOCK_DIR, "verify")
        renewed = self.held / "renewed"
        renewed.write_text(f"agent: codex-reseal\nbranch: plans/governance-reseal-20261019\n"
                           f"utc: {land.iso(now)}\nphase: first push\n", encoding="utf-8")
        os.replace(renewed, self.held / "holder.txt")
        current = land.require_held_lock(land.LOCK_DIR, "verify")
        self.assertEqual(land.hold_identity(land.LOCK_DIR, entry), land.hold_identity(land.LOCK_DIR, current))

    def test_hold_birth_token_prefers_the_platform_s_own_birth_time(self):
        self.assertEqual(land.hold_birth_token(types.SimpleNamespace(st_birthtime_ns=1764698400123456789)),
                         "1764698400123456789")
        self.assertEqual(land.hold_birth_token(types.SimpleNamespace(st_birthtime=1764698400.0)),
                         "1764698400000000000")
        self.assertIsNone(land.hold_birth_token(types.SimpleNamespace()))

    def test_hold_creation_reads_the_device_and_inode_without_running_stat(self):
        info = types.SimpleNamespace(st_dev=66, st_ino=12345, st_birthtime_ns=1764698400123456789)
        with patch.object(land.os, "stat", return_value=info), patch.object(land, "command") as gnu:
            self.assertEqual(land.hold_creation(land.LOCK_DIR), "66:12345:1764698400123456789")
        gnu.assert_not_called()

    def test_hold_creation_reads_the_same_directory_with_a_stat_that_has_no_printf(self):
        refused = subprocess.CompletedProcess(["stat"], 1, "", "stat: illegal option -- -\n")
        with patch.object(land, "command", return_value=refused):
            before = land.hold_creation(land.LOCK_DIR)
            self.assertIsNotNone(before)
            self.renew_holder("agent: fixture\nbranch: fix/topic\nutc: 2026-12-01T19:00:00Z\n")
            self.assertEqual(before, land.hold_creation(land.LOCK_DIR))

    def test_verify_accepts_common_utc_renewals_during_the_witness(self):
        for label, before, after in self.UTC_RENEWALS:
            with self.subTest(format=label):
                self.write_holder(self.timed_holder(before))

                def witness_then_renew(host, *args, **kwargs):
                    result = self.local_verify(host, *args, **kwargs)
                    self.renew_holder(self.timed_holder(after))
                    return result

                output, errors = io.StringIO(), io.StringIO()
                with (patch.object(land, "ssh", side_effect=witness_then_renew),
                      redirect_stdout(output), redirect_stderr(errors)):
                    code = land.main(["verify", "--receipt", str(self.path), "--commit", self.head,
                                      "--base", self.base])
                self.assertEqual(code, 0, errors.getvalue())
                self.assertIn(f"PUBLISH_LEASE={self.base}", output.getvalue())

    def test_partial_publish_retry_accepts_common_utc_renewals(self):
        nas = self.two_push_urls()
        self.git(self.shared, "merge", "--ff-only", self.head)
        publish_args = ["publish", "--repo", str(self.shared), "--lease", self.base, "--commit", self.head]
        hook = nas / "hooks/pre-receive"
        self.git(nas, "config", "core.hooksPath", str(hook.parent))

        for label, before, after in self.UTC_RENEWALS:
            with self.subTest(format=label):
                for remote in (self.origin, nas):
                    self.git(remote, "update-ref", land.MAIN_REF, self.base)
                self.git(self.shared, "fetch", "origin")
                self.put(nas, "hooks/pre-receive", "#!/bin/sh\nexit 1\n").chmod(0o755)
                self.write_holder(self.timed_holder(before))
                self.issue_lease()

                errors = io.StringIO()
                with redirect_stderr(errors):
                    self.assertEqual(land.main(publish_args), 3)
                self.assertIn("rerun publish with the same arguments", errors.getvalue())
                self.assertEqual((self.tip(self.origin), self.tip(nas)), (self.head, self.base))
                self.git(self.shared, "fetch", "origin")
                with self.assertRaisesRegex(land.Refusal, "shared origin/main differs from the receipt base"):
                    self.verify()

                hook.unlink()
                self.renew_holder(self.timed_holder(after))
                errors = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(errors):
                    code = land.main(publish_args)
                self.assertEqual(code, 0, errors.getvalue())
                self.assertEqual((self.tip(self.origin), self.tip(nas)), (self.head, self.head))

    def test_rollback_check_accepts_common_utc_renewals_during_the_path_check(self):
        self.git(self.shared, "merge", "--ff-only", self.head)
        tracklist = land.tracklist
        for label, before, after in self.UTC_RENEWALS:
            with self.subTest(format=label):
                self.write_holder(self.timed_holder(before))

                def tracklist_then_renew(root, rev):
                    names = tracklist(root, rev)
                    self.renew_holder(self.timed_holder(after))
                    return names

                with patch.object(land, "tracklist", side_effect=tracklist_then_renew), redirect_stdout(io.StringIO()):
                    code, errors = self.rollback_check(self.head, self.base)
                self.assertEqual(code, 0, errors)

    def test_holder_identity_prefers_explicit_clock_keys_and_preserves_other_fields(self):
        old, new = self.UTC_RENEWALS[-1][1:]
        for key in ("time", "utc", "updated", "renewed", "timestamp", "heartbeat"):
            with self.subTest(key=key):
                self.assertEqual(land.holder_identity_lines(f"agent: alice\n{key}: {old}\n"),
                                 land.holder_identity_lines(f"agent: alice\n{key}: {new}\n"))

        for before, after in (
            ("alice: 2026-12-01T19:00:00Z", "bob: 2026-12-01T19:25:00Z"),
            ("agent: alice\nagent: alice", "agent: alice\nagent: bob"),
            ("pid-start: 2026-12-01T19:00:00Z", "pid-start: 2026-12-01T19:25:00+00:00"),
        ):
            with self.subTest(before=before):
                self.assertNotEqual(land.holder_identity_lines(before), land.holder_identity_lines(after))

    def test_holder_identity_preserves_free_text_around_a_utc_renewal(self):
        extra_formats = (
            ("explicit UTC without seconds", "2026-12-01 19:00 UTC", "2026-12-01 19:25 UTC"),
            ("ISO with a compact offset", "2026-12-01T19:00:00+0000", "2026-12-01T19:25:00+0000"),
        )
        for label, before, after in self.UTC_RENEWALS[:-1] + extra_formats:
            with self.subTest(format=label):
                self.assertEqual(land.holder_identity_lines(f"alice fix/topic {before}\n"), ["alice fix/topic"])
                self.assertEqual(land.holder_identity_lines(f"alice fix/topic {after}\n"), ["alice fix/topic"])
                self.assertEqual(land.holder_identity_lines(f"{after}\n"), [])

    def takeover(self, agent="next-lander", branch="fix/next"):
        shutil.move(str(self.held), str(self.root / f"released-hold-{agent}"))
        self.write_holder(f"agent: {agent}\nbranch: {branch}\ntime: {land.iso()}\n")
        return self.held

    def test_publish_refuses_a_hold_that_replaced_the_one_that_issued_the_lease(self):
        nas = self.two_push_urls()
        self.git(self.shared, "merge", "--ff-only", self.head)
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()):
            self.assertEqual(land.verify_receipt(self.path), 0)
        self.takeover()

        with self.assertRaisesRegex(land.Refusal, "runs only under the hold its lease came from") as refusal:
            land.publish_main(self.shared, self.base, self.head)

        self.assertIn("next-lander", str(refusal.exception))
        self.assertIn("agent fixture", str(refusal.exception))
        self.assertEqual(self.tip(self.origin), self.base)
        self.assertEqual(self.tip(nas), self.base)

    def test_publish_refuses_a_lease_that_no_verify_recorded(self):
        nas = self.two_push_urls()
        with self.assertRaisesRegex(land.Refusal, "no `verify` recorded publication"):
            land.publish_main(self.shared, self.base, self.head)
        self.assertEqual(self.tip(self.origin), self.base)
        self.assertEqual(self.tip(nas), self.base)

    def test_publish_runs_after_the_rule_s_own_renewal_of_holder_txt(self):
        nas = self.two_push_urls()
        self.git(self.shared, "merge", "--ff-only", self.head)
        with patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(io.StringIO()):
            self.assertEqual(land.verify_receipt(self.path), 0)
        temporary = self.held / "holder.tmp"
        temporary.write_text(f"agent: fixture\nbranch: {self.branch}\ntime: {land.iso()}\n", encoding="utf-8")
        os.replace(temporary, self.held / "holder.txt")

        self.assertEqual(land.publish_main(self.shared, self.base, self.head), 0)

        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)

    def test_verify_refuses_a_hold_removed_after_the_admission_read(self):
        self.make_record(1)
        real = land.require_hold_at
        removed = []

        def read_then_release(lock_dir, route, boundary):
            holder = real(lock_dir, route, boundary)
            if not removed:
                removed.append(boundary)
                shutil.move(str(self.held), str(self.root / "released-hold"))
            return holder

        output = io.StringIO()
        with patch.object(land, "require_hold_at", side_effect=read_then_release), \
                patch.object(land, "ssh", side_effect=self.local_verify), redirect_stdout(output):
            with self.assertRaisesRegex(land.Refusal, "hold ended before the lease is issued"):
                land.verify_receipt(self.path)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())

    def test_verify_refuses_a_hold_that_was_replaced_while_the_witness_ran(self):
        self.make_record(1)
        output = io.StringIO()

        def witness_then_takeover(host, *args, **kwargs):
            result = self.local_verify(host, *args, **kwargs)
            self.takeover()
            return result

        with patch.object(land, "ssh", side_effect=witness_then_takeover), redirect_stdout(output):
            with self.assertRaisesRegex(land.Refusal, "runs only under the hold its lease came from"):
                land.verify_receipt(self.path)
        self.assertNotIn("PUBLISH_LEASE", output.getvalue())

    def test_verify_refuses_same_inode_takeover_in_alternate_holder_formats(self):
        formats = (
            ("lander: alice\ntopic: fix/alice", "lander: bob\ntopic: fix/bob"),
            ("alice fix/alice", "bob fix/bob"),
            ("tool: pm-land\nhost: fixture\npid: 1001", "tool: pm-land\nhost: fixture\npid: 2002"),
            ("agent: alice\nagent: alice", "agent: alice\nagent: bob"),
            ("pid-start: 2026-12-01T19:00:00Z", "pid-start: 2026-12-01T19:25:00+00:00"),
            ("alice: 2026-12-01T19:00:00Z", "bob: 2026-12-01T19:25:00Z"),
            ("agent: alice\nbranch: fix/alice", "agent: bob\nbranch: fix/alice"),
            ("agent: alice\nbranch: fix/alice", "agent: alice\nbranch: fix/bob"),
            ("agent: alice\nbranch: fix/alice\ntool: pm-land", "agent: alice\nbranch: fix/alice\ntool: other"),
            ("agent: alice\nbranch: fix/alice\npid-start: 2026-12-01T19:00:00Z",
             "agent: alice\nbranch: fix/alice\npid-start: 2026-12-01T19:25:00+00:00"),
        )
        for before, after in formats:
            with self.subTest(before=before):
                self.write_holder(f"{before}\ntime: {land.iso()}\n")

                def witness_then_retake(host, *args, **kwargs):
                    result = self.local_verify(host, *args, **kwargs)
                    shutil.rmtree(self.held)
                    self.write_holder(f"{after}\ntime: {land.iso()}\n")
                    return result

                output = io.StringIO()
                with (patch.object(land, "hold_creation", return_value="same-directory-metadata"),
                      patch.object(land, "ssh", side_effect=witness_then_retake), redirect_stdout(output)):
                    with self.assertRaisesRegex(land.Refusal, "runs only under the hold its lease came from"):
                        land.verify_receipt(self.path)
                self.assertNotIn("PUBLISH_LEASE=", output.getvalue())
                self.assertFalse(land.lease_record_path(self.base, self.head).exists())

    def test_verify_refuses_a_real_release_and_retake_with_identical_holder_text(self):
        text = f"lander: alice\ntopic: fix/alice\ntime: {land.iso()}\n"
        self.write_holder(text)

        def witness_then_retake(host, *args, **kwargs):
            result = self.local_verify(host, *args, **kwargs)
            shutil.rmtree(self.held)
            self.write_holder(text)
            return result

        output = io.StringIO()
        with patch.object(land, "ssh", side_effect=witness_then_retake), redirect_stdout(output):
            with self.assertRaisesRegex(land.Refusal, "runs only under the hold its lease came from"):
                land.verify_receipt(self.path)
        self.assertNotIn("PUBLISH_LEASE=", output.getvalue())

    def test_holder_identity_survives_timestamp_renewal_and_batch_bookkeeping(self):
        fields = f"lander: alice\ntopic: fix/alice\nbatch-start: {self.base}\n"
        then = land.now_utc() - timedelta(minutes=25)
        self.write_holder(fields + f"{land.iso(then)}\nupdated: {land.iso(then)}\n")
        entry = land.require_held_lock(land.LOCK_DIR, "verify")
        renewed = self.held / "renewed"
        renewed.write_text(fields + f"{land.iso()}\nupdated: {land.iso()}\n"
                           f"batch-first-push: {land.iso()}\n"
                           f"batch-landing: fix/a {self.head} {self.path}\n", encoding="utf-8")
        os.replace(renewed, self.held / "holder.txt")
        current = land.require_held_lock(land.LOCK_DIR, "verify")
        self.assertEqual(land.hold_identity(land.LOCK_DIR, entry), land.hold_identity(land.LOCK_DIR, current))

    def test_rollback_check_refuses_a_hold_replaced_during_the_path_check(self):
        self.put(self.shared, "tracked.txt", "rollback target\n")
        self.git(self.shared, "commit", "-am", "rollback target")
        target = land.revision(self.shared, "HEAD")
        self.put(self.shared, "tracked.txt", "rollback candidate\n")
        self.git(self.shared, "commit", "-am", "rollback candidate")
        candidate = land.revision(self.shared, "HEAD")
        self.git(self.shared, "update-ref", land.ORIGIN_MAIN, target)
        self.assertEqual(self.rollback_check(candidate, target), (0, ""))
        real = land.tracklist

        def tracklist_then_takeover(root, rev):
            names = real(root, rev)
            self.takeover()
            return names

        with patch.object(land, "tracklist", side_effect=tracklist_then_takeover):
            code, errors = self.rollback_check(candidate, target)
        self.assertEqual(code, 3)
        self.assertIn("runs only under the hold its lease came from", errors)
        self.assertEqual(land.revision(self.shared, "HEAD"), candidate)

    def test_rollback_check_refuses_a_new_directory_with_the_same_holder_text(self):
        self.git(self.shared, "merge", "--ff-only", self.head)
        real = land.tracklist
        holder_text = (self.held / "holder.txt").read_text(encoding="utf-8")
        original_inode = self.held.stat().st_ino

        def tracklist_then_replace(root, rev):
            names = real(root, rev)
            if self.held.stat().st_ino == original_inode:
                self.held.rename(self.root / "previous-held")
                self.write_holder(holder_text)
            return names

        with patch.object(land, "tracklist", side_effect=tracklist_then_replace):
            code, errors = self.rollback_check(self.head, self.base)
        self.assertNotEqual(self.held.stat().st_ino, original_inode)
        self.assertEqual(code, 3)
        self.assertIn("runs only under the hold its lease came from", errors)


class LandingHelperTests(unittest.TestCase):

    setUp = LandingFixture.setUp
    git = LandingFixture.git
    put = LandingFixture.put
    make_record = LandingFixture.make_record
    write_holder = LandingFixture.write_holder
    local_verify = LandingFixture.local_verify
    bare = PublishAllTargetsTests.bare
    tip = PublishAllTargetsTests.tip
    two_push_urls = PublishAllTargetsTests.two_push_urls

    def helper_block(self):
        readme = (Path(__file__).resolve().parents[1] / "reports/landing-checks/README.md").read_text(
            encoding="utf-8")
        block = readme.split("```sh\nverify_checked() {", 1)[1].split("\n}\n```", 1)[0]
        return "verify_checked() {" + block + "\n}\n"

    def wrapper(self):
        script = Path(__file__).with_name("pm-land.py").resolve()
        (self.root / "wrapper.json").write_text(json.dumps(
            {"script": str(script), "shared": str(self.shared), "clone": str(self.clone),
             "evidence": str(self.evidence), "remote": str(self.remote), "folder": str(self.folder)}),
            encoding="utf-8")
        path = self.root / "wrapper.py"
        path.write_text(WRAPPER, encoding="utf-8")
        return path

    def environment(self):
        return {**os.environ, "PM_LAND_SCRIPT": str(self.wrapper()),
                "PM_LAND_WRAPPER_CONFIG": str(self.root / "wrapper.json"),
                "PM_LAND_VERIFY_LOG": str(self.root / "verify.log"), "PM_LAND_RECEIPT": str(self.path),
                "PM_LAND_COMMIT": self.head, "PM_LAND_BASE": self.base}

    def run_helper(self, body, environment=None):
        helper = self.root / "helper.sh"
        helper.write_text(self.helper_block(), encoding="utf-8")
        script = f"set -u\n. {shlex.quote(str(helper))}\n{body}\n"
        return subprocess.run(["sh", "-c", script], cwd=self.shared, env=environment or self.environment(),
                              capture_output=True, text=True)

    def test_first_publication_verifies_immediately_before_it_pushes(self):
        nas = self.two_push_urls()
        self.make_record(0)
        result = self.run_helper("fast_forward_checked || exit 9\n"
                                 "printf '%s\\n' 'late ignored input change' >> Plans/.audits/ignored.txt\n"
                                 "publish_checked")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("ignored input mismatch", result.stderr + result.stdout)
        self.assertNotIn("Push targets:", result.stdout)
        self.assertEqual(self.tip(self.origin), self.base)
        self.assertEqual(self.tip(nas), self.base)

    def test_first_publication_verifies_twice_before_it_publishes(self):
        nas = self.two_push_urls()
        self.make_record(0)
        result = self.run_helper("fast_forward_checked || exit 9\npublish_checked")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("PUBLISH_LEASE="), 2, result.stdout)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)

    def test_the_printed_retry_finishes_a_partial_publication(self):
        nas = self.two_push_urls()
        rejected = self.bare("rejected.git", self.base)
        self.git(self.shared, "remote", "add", "rejecting", str(rejected))
        hook = self.put(rejected, "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.git(rejected, "config", "core.hooksPath", str(hook.parent))
        self.make_record(0)
        result = self.run_helper("fast_forward_checked || exit 9\npublish_checked")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertEqual(self.tip(self.origin), self.head)
        self.assertEqual(self.tip(nas), self.head)
        self.assertEqual(self.tip(rejected), self.base)
        retry = [line for line in result.stderr.splitlines() if line.startswith("python3 -B ")]
        self.assertEqual(len(retry), 1, result.stderr)
        self.assertIn(f"--lease {self.base} --commit {self.head}", retry[0])
        self.assertEqual(self.tip(rejected), self.base)
        hook.unlink()
        command = shlex.split(retry[0])
        self.assertEqual(command[:3], ["python3", "-B", str(Path(__file__).with_name("pm-land.py").resolve())])
        command[2] = str(self.wrapper())
        finished = subprocess.run(command, cwd=self.shared, env=self.environment(),
                                  capture_output=True, text=True)
        self.assertEqual(finished.returncode, 0, finished.stdout + finished.stderr)
        self.assertEqual(self.tip(rejected), self.head)


WRAPPER = '''"""Run the reviewed pm-land.py against one test fixture: what the README's helper calls."""

import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

config = json.loads(Path(os.environ["PM_LAND_WRAPPER_CONFIG"]).read_text())
spec = importlib.util.spec_from_file_location("pm_land_fixture", config["script"])
land = importlib.util.module_from_spec(spec)
spec.loader.exec_module(land)
shared, evidence = Path(config["shared"]), Path(config["evidence"])
land.SHARED = shared
# The checking host's own clone: the receipt witness is written under its common git directory.
land.CLONE = Path(config["clone"])
land.EVIDENCE = evidence
land.RUNS = evidence / "scratch/landing-remote"
land.LOCK_DIR = evidence / "scratch/landing-lock"
land.LEASE_DIR = evidence / "scratch/landing-lease"
land.MACHINES = {host: socket.gethostname() for host in land.HOSTS}
land.worktree_path = lambda folder: Path(config["remote"])
land.raw_capture_verifier().RAW_EVIDENCE_DIRECTORY = evidence


def local_verify(host, *args, **kwargs):
    """The witness in this process: the worker's own reader, not an ssh to a real host."""
    land.remote_verify(Path(config["folder"]), args[5])
    return subprocess.CompletedProcess(args, 0, "", "")


land.ssh = local_verify
raise SystemExit(land.main(sys.argv[1:]))
'''



if __name__ == "__main__":
    unittest.main()
