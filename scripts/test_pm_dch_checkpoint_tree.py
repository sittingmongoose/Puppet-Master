import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_checkpoint_physical_first as physical  # noqa: E402
from test_pm_dch_checkpoint_physical_first import CHECKOUT_WORKERS, PIN, temp_root  # noqa: E402


class PinnedTreeTests(physical.PinnedTree):
    def test_the_tree_is_under_the_configured_temp_root(self):
        self.assertTrue(Path(self.scratch).is_dir())
        self.assertEqual(temp_root(), Path(self.scratch).parent)

    def test_tree_is_the_pinned_commit(self):
        self.assertEqual(PIN, self._git(self.root, "rev-parse", "HEAD"))
        self.assertIn(PIN, self.git_argvs["tree"])
        self.assertNotIn("origin/main", self.git_argvs["tree"])

    def test_the_default_ref_is_a_commit_not_a_branch(self):
        self.assertRegex(type(self).pinned_ref, r"\A[0-9a-f]{40}\Z")
        self.assertEqual(PIN, type(self).pinned_ref)

    def test_a_moving_ref_is_refused_not_built(self):
        for ref in ("origin/main", "main", "HEAD", "HEAD~1", "@", ""):
            with self.assertRaises(ValueError, msg=ref):
                self._checkout("moving", ref=ref)
            self.assertNotIn("moving", self.git_argvs, ref)
        self.assertFalse((self.scratch / "moving").exists())

    def test_the_checkout_asks_for_parallel_workers(self):
        self.assertIn("checkout.workers=" + str(CHECKOUT_WORKERS), self.git_argvs["tree"])
        self.assertEqual(CHECKOUT_WORKERS, min(16, os.cpu_count() or 1))
        self.assertLessEqual(CHECKOUT_WORKERS, 16)
        self.assertLessEqual(CHECKOUT_WORKERS, os.cpu_count() or 1)

    def test_a_second_tree_is_the_whole_pin_on_its_own_files(self):
        tree = self._checkout("second")
        self.assertIn("checkout.workers=" + str(CHECKOUT_WORKERS), self.git_argvs["second"])
        self.assertEqual(PIN, self._git(tree, "rev-parse", "HEAD"))
        self.assertNotEqual(self._git(self.root, "rev-parse", "--git-dir"),
                            self._git(tree, "rev-parse", "--git-dir"))
        self.assertEqual(len(self._git(self.root, "ls-files").splitlines()),
                         len(self._git(tree, "ls-files").splitlines()))
        dirty = [line for line in self._git(tree, "status", "--porcelain").splitlines()
                 if not line.endswith("scripts/pm_dch_events.py")]
        self.assertEqual([], dirty)
        rel = Path("scripts") / "pm_dch_events.py"
        self.assertNotEqual((self.root / rel).stat().st_ino, (tree / rel).stat().st_ino)

    def test_a_moved_main_does_not_change_the_built_tree(self):
        fake = Path(self.scratch) / "moving-main"
        (fake / "scripts").mkdir(parents=True)
        (fake / "scripts" / "note.txt").write_text("one\n")
        identity = ["-c", "user.email=pm@example.invalid", "-c", "user.name=pm"]
        self._git(fake, "init", "--quiet")
        self._git(fake, *identity, "add", "--all")
        self._git(fake, *identity, "commit", "--quiet", "-m", "one")
        first = self._git(fake, "rev-parse", "HEAD")
        (fake / "scripts" / "note.txt").write_text("two\n")
        self._git(fake, *identity, "add", "--all")
        self._git(fake, *identity, "commit", "--quiet", "-m", "two")
        moved = self._git(fake, "rev-parse", "HEAD")
        self._git(fake, "update-ref", "refs/remotes/origin/main", moved)
        with mock.patch.object(type(self), "pinned_ref", first):
            built = self._checkout("moved-main-tree", repo=fake)
        self.assertEqual(first, self.git_argvs["moved-main-tree"][-1])
        self.assertNotIn("origin/main", self.git_argvs["moved-main-tree"])
        self.assertEqual((first, moved), (self._git(built, "rev-parse", "HEAD"),
                                          self._git(fake, "rev-parse", "origin/main")))


if __name__ == "__main__":
    unittest.main()
