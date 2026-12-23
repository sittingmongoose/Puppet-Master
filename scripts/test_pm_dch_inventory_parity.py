import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryParity(inventory_tests.DchInventoryTree):
    def test_fresh_parity_with_original(self):
        (code, out, err), (original_code, original_out, original_err) = self._parity(self._refreshed())
        self.assertEqual(original_code, 0, original_err[-2000:])
        self.assertEqual((code, out), (original_code, original_out), err[-2000:])
        self.assertEqual(_check_names(out), [])


if __name__ == "__main__":
    unittest.main()
