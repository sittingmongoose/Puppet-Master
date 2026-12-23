from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pm_mutation_tree import BROKEN_COPY, CAUGHT, MISSED, linked_tree, own_folder, verdict

SHARED = """import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
"""
CHECKER = """import sys
import shared
import lane_table
sys.exit(lane_table.VERDICT)
"""
SMALL_CHECKER = """import json, sys
try:
    refusals = [] if (3 < 5) else [["limit", "too_large"]]
except NameError as error:
    refusals = [["RAISED", str(error)]]
failures = [{"negative": "limit", "refusals": refusals}] if refusals else []
print(json.dumps({"status": "fail" if failures else "pass", "failures": failures}))
sys.exit(bool(failures))
"""
FAULTS = {"lower limit": "(7 < 5)", "same answer": "(4 < 5)", "missing bracket": "(3 < 5", "misspelled name": "(three < 5)"}
PROOF_PROGRAMS = {
    "pm-w3e-mutations.py": ("scripts/pm_w3e_event_oracles.py", "scripts/pm-w3e-table-generate.py"),
    "pm-w3i-mutations.py": ("scripts/pm_w3i_continuity_oracles.py", "scripts/pm-w3i-table-generate.py"),
}
PROOFS_WITH_A_SCRATCH_FOLDER = (*PROOF_PROGRAMS, "pm-grr-mutation-proof.py", "pm-w3b-mutation-proof.py", "pm-s4b-mutations.py")


def proof_program(name):
    spec = importlib.util.spec_from_file_location("proof_under_test_" + name.replace("-", "_")[:-3], ROOT / "scripts" / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MutationTreeTests(unittest.TestCase):
    def setUp(self):
        kept = tempfile.TemporaryDirectory()
        self.addCleanup(kept.cleanup)
        self.repo, self.tree = Path(kept.name, "repo"), Path(kept.name, "tree")
        for name, text in (("scripts/shared.py", SHARED), ("scripts/lane_checker.py", CHECKER),
                           ("scripts/lane_table.py", "VERDICT = 0\n"), ("Plans/plan.md", "plan\n"),
                           ("reports/report.md", "report\n")):
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.commit()
        linked_tree(self.tree, self.repo, ("lane_",), ("scripts/lane_checker.py", "scripts/lane_table.py"))

    def commit(self):
        for command in (["init", "--quiet"], ["add", "."],
                        ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "t"]):
            subprocess.run(["git", "-C", str(self.repo), *command], check=True)

    def verdict(self):
        return subprocess.run([sys.executable, "-B", "scripts/lane_checker.py"], cwd=self.tree).returncode

    def test_a_planted_fault_is_judged_although_a_shared_program_puts_its_own_folder_first(self):
        self.assertEqual(self.verdict(), 0)
        (self.tree / "scripts/lane_table.py").write_text("VERDICT = 3\n")
        self.assertEqual(self.verdict(), 3)

    def test_a_program_changed_in_the_tree_leaves_the_repository_as_it_was(self):
        (self.tree / "scripts/shared.py").write_text("raise SystemExit(9)\n")
        self.assertEqual(self.verdict(), 9)
        self.assertEqual((self.repo / "scripts/shared.py").read_text(), SHARED)

    def test_plans_and_reports_stay_links_to_the_repository(self):
        for name in ("Plans", "reports"):
            self.assertEqual((self.tree / name).resolve(), (self.repo / name).resolve())

    def test_the_lanes_own_programs_come_only_as_the_copies_named_for_them(self):
        (self.repo / "scripts/lane_old_table.py").write_text("VERDICT = 0\n")
        linked_tree(self.tree, self.repo, ("lane_",), ("scripts/lane_checker.py",))
        self.assertEqual(sorted(path.name for path in (self.tree / "scripts").iterdir()), ["lane_checker.py", "shared.py"])

    def run_proof(self, name, scratch, *arguments, **replaced):
        program = proof_program(name)
        report = self.repo.parent / "report.json"
        with (mock.patch.multiple(program, ROOT=self.repo, **replaced), contextlib.redirect_stderr(io.StringIO()),
              contextlib.redirect_stdout(io.StringIO()),
              mock.patch.object(sys, "argv", [name, "--scratch", str(scratch), "--json", str(report), *arguments])):
            code = program.main()
        return code, json.loads(report.read_text())

    def small_proof(self, name, faults):
        checker, maker = PROOF_PROGRAMS[name]
        (self.repo / checker).write_text(SMALL_CHECKER)
        (self.repo / maker).write_text("import ast, pathlib\nast.parse(pathlib.Path(%r).read_text())\n" % checker)
        planted = [(fault, fault, "limit", "(3 < 5)", FAULTS[fault]) for fault in faults]
        return dict(MUTATIONS=planted)

    def test_a_copy_that_breaks_is_not_a_caught_fault(self):
        for name in PROOF_PROGRAMS:
            with self.subTest(name):
                code, report = self.run_proof(name, self.repo.parent / "work", **self.small_proof(name, FAULTS))
                self.assertEqual({row["id"]: row.get("verdict") for row in report["results"][1:]},
                                 {"lower limit": CAUGHT, "same answer": MISSED,
                                  "missing bracket": BROKEN_COPY, "misspelled name": BROKEN_COPY})
                self.assertEqual((code, report["killed"], report["broken_copies"]), (1, 1, 2))
                self.assertEqual(self.run_proof(name, self.repo.parent / "work", **self.small_proof(name, ["lower limit"]))[0], 0)

    def test_a_refusal_of_another_row_still_counts_and_any_other_ending_does_not(self):
        other_row = {"negative": "retained_order", "refusals": [["retained_dispatcher_verdict", "dispatch_refused"]]}
        self.assertEqual(verdict(0, 1, other_row), CAUGHT)
        for maker, checker, refusal in ((0, 1, None), (0, 2, other_row), (0, -9, other_row), (1, None, None), (1, 1, other_row)):
            with self.subTest(maker=maker, checker=checker):
                self.assertEqual(verdict(maker, checker, refusal), BROKEN_COPY)

    def test_a_proof_deletes_nothing_but_the_folder_it_made(self):
        beside = self.repo.parent / "my-notes.txt"
        beside.write_text("notes\n")
        filled = self.repo.parent / "work"
        for folder in ("BASE", "C01", "tree-0"):
            (filled / folder).mkdir(parents=True)
            (filled / folder / "mine.txt").write_text("mine\n")
        before = sorted(str(path) for path in self.repo.parent.rglob("*") if ".git/" not in str(path))
        for name in PROOFS_WITH_A_SCRATCH_FOLDER:
            for scratch in (filled, self.repo.parent):
                with self.subTest(name, scratch=scratch.name):
                    small = self.small_proof(name, ["lower limit"]) if name in PROOF_PROGRAMS else dict(MUTATIONS=[])
                    if name in PROOF_PROGRAMS:
                        self.run_proof(name, scratch, **small)
                        for path in PROOF_PROGRAMS[name]:
                            (self.repo / path).unlink()
                    else:
                        with contextlib.suppress(FileNotFoundError):
                            self.run_proof(name, scratch, **small)
                    (self.repo.parent / "report.json").unlink(missing_ok=True)
                    self.assertEqual(sorted(str(path) for path in self.repo.parent.rglob("*") if ".git/" not in str(path)), before)

    def test_the_own_folder_goes_also_after_an_error(self):
        beside = self.repo.parent / "work/mine.txt"
        beside.parent.mkdir()
        beside.write_text("mine\n")
        with self.assertRaises(ZeroDivisionError), own_folder(beside.parent, "trees") as made:
            (made / "tree-0").mkdir()
            1 / 0
        self.assertEqual([path.name for path in beside.parent.iterdir()], ["mine.txt"])


if __name__ == "__main__":
    unittest.main()
