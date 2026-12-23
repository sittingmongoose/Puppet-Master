import json
import os
import site
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
sys.path.insert(0, str(REPO / "scripts"))

import pm_dch_events as events  # noqa: E402

FAMILY = "bundle.selection_forward_blocked"
INVENTORY = "stale date-time inventory"
SETS = ("round 5 oracles", "round 6 oracles", "round 7 oracles", "round 8 oracles", "shared: number corpus",
        "guard-table witnesses", "worktree checks", "worktree publication checks", "criterion-12 closure checks",
        "thread checks", "thread publication checks", "criterion-12 CH2 checks")


def collector():
    seen = []

    def check(ok, label):
        seen.append((bool(ok), label))

    return seen, check


def assert_every_case_ran_or_is_named(test, failures):
    for label in SETS:
        test.assertTrue(any(f.startswith(label + " requires a date-time validator: ") for f in failures), label)
    named = [f for f in failures if ": not run (date-time inventory " in f]
    test.assertGreater(len(named), 100)
    ran = [f for f in failures
           if f.startswith("shared: number corpus ") and ": not run (date-time inventory " not in f]
    test.assertTrue(ran)


class CorpusCases(unittest.TestCase):
    def test_each_case_is_run_or_named(self):
        seen, check = collector()

        def unbuildable():
            raise RuntimeError("no case list")

        def cases():
            def explode():
                raise ValueError("needs the validator")
            return [("case one", lambda: True), ("case two", lambda: False), ("case three", explode)]

        events.run_corpora([("first corpus", unbuildable), ("second corpus", cases)], check, True, INVENTORY)
        self.assertEqual(seen[0], (False, "first corpus requires a date-time validator: " + INVENTORY))
        self.assertEqual(seen[1], (False, "second corpus requires a date-time validator: " + INVENTORY))
        self.assertIn((True, "case one"), seen)
        self.assertIn((False, "case two"), seen)
        self.assertIn((False, "case three: not run (date-time inventory " + INVENTORY + "): ValueError"), seen)
        self.assertEqual(len(seen), 5)

    def test_fresh_path_is_unchanged(self):
        seen, check = collector()
        builders = [("corpus", lambda: [("case one", lambda: True), ("case two", lambda: False)])]
        events.run_corpora(builders, check, False, INVENTORY)
        self.assertEqual(seen, [(True, "case one"), (False, "case two")])

    def test_fresh_path_still_raises(self):
        seen, check = collector()

        def explode():
            raise ValueError("boom")

        with self.assertRaises(ValueError):
            events.run_corpora([("corpus", lambda: [("case", explode)])], check, False, INVENTORY)
        self.assertEqual(seen, [])


class StaleTreeRun(unittest.TestCase):
    def test_stale_tree_runs_or_names_every_case(self):
        scratch = tempfile.mkdtemp(prefix="dch-stale-")
        self.addCleanup(__import__("shutil").rmtree, scratch, ignore_errors=True)
        env = dict(os.environ, TMPDIR=scratch)
        with ThreadPoolExecutor(max_workers=1) as beside:
            checker = beside.submit(
                subprocess.run,
                [sys.executable, "-B", str(REPO / "scripts" / "pm_dch_events.py"), "--family", FAMILY],
                cwd=str(REPO), capture_output=True, text=True, timeout=1800, env=env)
            stale = events._inventory_error()
            proc = checker.result()
        self.assertNotIn("Traceback", proc.stderr)
        failures = json.loads(proc.stdout)["failures"]
        if stale is None:
            self.assertEqual(proc.returncode, 0, failures[:5])
            self.assertFalse([f for f in failures if "requires a date-time validator" in f], failures[:5])
            return
        self.assertEqual(proc.returncode, 1)
        assert_every_case_ran_or_is_named(self, failures)


if __name__ == "__main__":
    unittest.main()
