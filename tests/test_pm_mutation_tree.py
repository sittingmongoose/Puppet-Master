from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pm_mutation_tree import linked_tree

SHARED = """import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
"""
CHECKER = """import sys
import shared
import lane_table
sys.exit(lane_table.VERDICT)
"""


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
        for command in (["init", "--quiet"], ["add", "."],
                        ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "t"]):
            subprocess.run(["git", "-C", str(self.repo), *command], check=True)
        linked_tree(self.tree, self.repo, ("lane_",), ("scripts/lane_checker.py", "scripts/lane_table.py"))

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


if __name__ == "__main__":
    unittest.main()
