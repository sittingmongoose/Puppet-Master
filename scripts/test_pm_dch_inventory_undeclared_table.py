import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import TABLE_PHASES, _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryUndeclaredTable(inventory_tests.DchInventoryTree):
    def test_fresh_undeclared_table_module(self):
        module = self._refreshed() / "scripts" / "pm_dch_table_sd_complete.py"
        copy_path = self.root / "scripts" / "pm_dch_table_review_unregistered.py"
        shutil.copy2(module, copy_path)
        self.addCleanup(copy_path.unlink)
        (code, out, err), (original_code, original_out, original_err) = self._parity(self.root)
        self.assertEqual(code, 1, err)
        self.assertEqual((code, out), (original_code, original_out), original_err[-2000:])
        self.assertTrue(any(TABLE_PHASES in failure for failure in _check_names(out)), out)


if __name__ == "__main__":
    unittest.main()
