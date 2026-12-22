import contextlib
import json
import os
import re
import shutil
import site
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
sys.path.insert(0, str(REPO / "scripts"))

import pm_ea_admission_mode as admission_mode  # noqa: E402
import pm_ea_postfix_corrections as corrections  # noqa: E402
from pm_checker_parts import share_of  # noqa: E402

FAMILIES = ("config.migrated", "run.background_enqueued", "tool.denied", "tool.execution_completed",
            "tool.execution_started", "tool.invoked", "usage.event")
CORRECTED = FAMILIES[0]
RECORD = admission_mode.RECORD_DIR + "/" + CORRECTED + ".json"
REFUSED = {"GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"}
TRUSTED = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": str(REPO)}
REAL_GIT = shutil.which("git")


def warning_git(scratch):
    bindir = Path(scratch) / "warning-bin"
    bindir.mkdir(parents=True, exist_ok=True)
    exe = bindir / "git"
    exe.write_text("#!/bin/sh\nprintf 'warning: refname main is ambiguous\\n' >&2\nexec " + str(REAL_GIT) + ' "$@"\n')
    exe.chmod(0o755)
    return bindir


@contextlib.contextmanager
def git_env(trust):
    with tempfile.TemporaryDirectory(prefix="pm-dch-git-trust-") as scratch:
        empty = Path(scratch) / "gitconfig"
        empty.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG_")}
        env.update({"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1"}, **trust)
        with mock.patch.dict(os.environ, env, clear=True):
            yield env


def git(args, cwd):
    return subprocess.run(["git"] + args, cwd=str(cwd), capture_output=True, text=True)


def small_tree(scratch, family, repository=True):
    root = Path(scratch) / (family + ("-repo" if repository else "-plain"))
    for rel in admission_mode.inputs([family], REPO):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / rel, root / rel)
    if repository:
        git(["init", "--quiet"], root)
        git(["-c", "user.email=pm@example.invalid", "-c", "user.name=pm", "add", "--all"], root)
        git(["-c", "user.email=pm@example.invalid", "-c", "user.name=pm", "commit", "--quiet", "-m", "tree"], root)
    return root


CONTRACTS_PARTS = 4


def contract_families():
    return [contract["event_type"] for contract in json.loads((REPO / "Plans/dt_event_contracts.json").read_text())["families"]]


def contracts_share(part):
    return share_of(contract_families(), part, CONTRACTS_PARTS)


def check_contracts_script_part(test, part):
    with tempfile.TemporaryDirectory(prefix="pm-dch-git-refusal-") as scratch, git_env(dict(REFUSED, TMPDIR=scratch)) as env:
        proc = subprocess.run([sys.executable, "-B", str(REPO / "scripts" / "pm-dt-event-contracts.py"),
                               "--part", f"{part}/{CONTRACTS_PARTS}"],
                              cwd=str(REPO), capture_output=True, text=True, timeout=1800, env=env)
    test.assertEqual(1, proc.returncode, proc.stderr[-2000:])
    report = json.loads(proc.stdout)
    test.assertEqual([part, CONTRACTS_PARTS], report["part"])
    test.assertEqual(contracts_share(part), list(report["per_family_checks"]))
    refused = [failure.split(":", 1)[0] for failure in report["failures"]]
    test.assertEqual([family for family in contracts_share(part) if family in FAMILIES], refused)
    for failure in report["failures"]:
        test.assertIn("git_refused", failure, failure)
        test.assertIn("dubious ownership", failure, failure)
        test.assertNotIn("registry_after_mismatch", failure, failure)


class GitRefusalNaming(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.mkdtemp(prefix="pm-dch-git-refusal-")
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        admission_mode.reset_caches()
        corrections.git_bytes.cache_clear()

    def tearDown(self):
        admission_mode.reset_caches()
        corrections.git_bytes.cache_clear()

    def test_untrusted_tree_is_named_git_refused(self):
        root = small_tree(self.scratch, CORRECTED)
        with git_env(REFUSED):
            verdict = admission_mode.verdict(CORRECTED, root=root)
        self.assertEqual("refused", verdict["mode"], verdict)
        self.assertEqual("git_refused", verdict["code"], verdict)
        self.assertEqual("refused", verdict["detail"]["git"], verdict)
        self.assertIn("dubious ownership", verdict["detail"]["reason"], verdict)

    def test_the_part_files_together_run_the_contracts_script_for_every_family(self):
        run_parts = [re.findall(r"check_contracts_script_part\(self, (\d+)\)", path.read_text(encoding="utf-8"))
                     for path in sorted(Path(__file__).parent.glob("test_pm_dch_git_refusal_contracts_*.py"))]
        self.assertEqual(run_parts, [[str(part)] for part in range(1, CONTRACTS_PARTS + 1)])
        shares = [name for part in range(1, CONTRACTS_PARTS + 1) for name in contracts_share(part)]
        self.assertEqual(sorted(shares), sorted(contract_families()))
        self.assertEqual(len(set(shares)), len(shares))
        self.assertLessEqual(set(FAMILIES), set(shares))

    def test_directory_that_is_not_a_repository_is_named(self):
        root = small_tree(self.scratch, CORRECTED, repository=False)
        verdict = admission_mode.verdict(CORRECTED, root=root)
        self.assertEqual("refused", verdict["mode"], verdict)
        self.assertEqual("registry_after_mismatch", verdict["code"], verdict)
        self.assertEqual("not_a_repository", verdict["detail"]["git"], verdict)
        self.assertIn("not a git repository", verdict["detail"]["reason"], verdict)
        self.assertEqual("postfix_correction", verdict["detail"]["route"], verdict)

    def test_missing_revision_is_named(self):
        root = small_tree(self.scratch, CORRECTED)
        with self.assertRaises(corrections.GitUnavailable) as caught:
            corrections.git_bytes(str(root), "0" * 40, admission_mode.REGISTRY)
        self.assertEqual("missing_revision", caught.exception.condition)
        self.assertIsNone(caught.exception.code)
        self.assertIn("exists on disk, but not in", caught.exception.message)
        record = json.loads((root / RECORD).read_text())
        document = root / record["postfix_correction"]
        edited = json.loads(document.read_text())
        edited["source_commit"] = "0" * 40
        document.write_text(json.dumps(edited, indent=2) + "\n")
        admission_mode.reset_caches()
        verdict = admission_mode.verdict(CORRECTED, root=root)
        self.assertEqual("refused", verdict["mode"], verdict)
        self.assertEqual("registry_after_mismatch", verdict["code"], verdict)
        self.assertEqual("missing_revision", verdict["detail"]["git"], verdict)
        self.assertIn("exists on disk, but not in", verdict["detail"]["reason"], verdict)

    def test_dch_family_note_names_git_refusal(self):
        import pm_dch_events as events
        registry = json.loads((REPO / "Plans" / "event_family_registry.json").read_text())
        with git_env(REFUSED):
            note = events.registration_refusal(CORRECTED, registry)
        self.assertIsNotNone(note)
        self.assertTrue(note.startswith(" (admission mode refused: "), note)
        self.assertIn("git_refused", note)
        self.assertIn("dubious ownership", note)

    def test_trusted_tree_gives_the_same_results(self):
        with git_env(TRUSTED):
            for family in FAMILIES:
                verdict = admission_mode.verdict(family)
                self.assertEqual("admitted", verdict["mode"], (family, verdict))
        registry = json.loads((REPO / "Plans" / "event_family_registry.json").read_text())
        import pm_dch_events as events
        with git_env(TRUSTED):
            self.assertIsNone(events.registration_refusal(CORRECTED, registry))

    def test_a_warning_before_the_refusal_is_still_named(self):
        raw = ("warning: refname 'main' is ambiguous.\n"
               "fatal: detected dubious ownership in repository at '/x'\n")
        message = corrections.git_message(raw.encode())
        self.assertEqual("refused", corrections.git_condition(message))
        self.assertIn("dubious ownership", message)

    def test_a_warning_before_a_missing_repository_is_still_named(self):
        raw = "warning: deprecated option ignored\nfatal: not a git repository (or any of the parent directories): .git\n"
        message = corrections.git_message(raw.encode())
        self.assertEqual("not_a_repository", corrections.git_condition(message))
        self.assertIn("not a git repository", message)

    def test_a_warning_free_message_is_unchanged(self):
        refusal = "fatal: detected dubious ownership in repository at '/x'"
        self.assertEqual(refusal, corrections.git_message((refusal + "\n").encode()))
        self.assertEqual("git failed", corrections.git_message(b"\n  \n"))

    def test_git_output_that_starts_with_a_warning_is_still_named_refused(self):
        root = small_tree(self.scratch, CORRECTED)
        bindir = warning_git(self.scratch)
        with git_env(dict(REFUSED, PATH=str(bindir) + os.pathsep + os.environ.get("PATH", ""))):
            verdict = admission_mode.verdict(CORRECTED, root=root)
        self.assertEqual("refused", verdict["mode"], verdict)
        self.assertEqual("git_refused", verdict["code"], verdict)
        self.assertIn("dubious ownership", verdict["detail"]["reason"], verdict)


if __name__ == "__main__":
    unittest.main()
