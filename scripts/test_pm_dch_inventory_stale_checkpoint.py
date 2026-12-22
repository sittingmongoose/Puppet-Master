import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import INVENTORY_NAME, _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryStaleCheckpoint(inventory_tests.DchInventoryTree):
    def test_stale_inventory_runs_registered_check(self):
        self._assert_named_checkpoint_failure(self.root)

    def test_inventory_malformed_json(self):
        path = self.root / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.write_text("{not json")
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)


if __name__ == "__main__":
    unittest.main()
