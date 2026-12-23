import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import BATCH  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryBatchValid(inventory_tests.DchInventoryTree):
    def test_the_refreshed_inventory_is_valid_for_batch_2(self):
        self.assertEqual(self._inventory_errors(self._refresh(self._checkout("batch", BATCH))), [])


if __name__ == "__main__":
    unittest.main()
