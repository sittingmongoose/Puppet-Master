import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import BATCH, FAMILY, REGISTERED, _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryBatchParity(inventory_tests.DchInventoryTree):
    def test_fresh_batch2_registered_break_parity(self):
        batch = self._refresh(self._checkout("batch", BATCH))
        (code, out, err), (original_code, original_out, original_err) = self._parity(batch)
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        self.assertEqual((code, out), (original_code, original_out), original_err[-2000:])
        self.assertEqual(_check_names(out), [FAMILY + ": " + REGISTERED])


if __name__ == "__main__":
    unittest.main()
