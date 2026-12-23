import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryDuplicateRow(inventory_tests.DchInventoryTree):
    def test_fresh_duplicate_inventory_row(self):
        self._mutate_inventory(self._refreshed(), lambda inv: inv.update(nodes=inv["nodes"][:1] + inv["nodes"]))
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        failures = _check_names(out)
        self.assertTrue(any(f.startswith("shared: date-time inventory") and "duplicate_inventory_node" in f
                            for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
