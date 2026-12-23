import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import INVENTORY_NAME, SECTIONS, _check_names  # noqa: E402
from test_pm_dch_stale_cases import assert_every_case_ran_or_is_named  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryStaleSections(inventory_tests.DchInventoryTree):
    def test_stale_validator_sections_named(self):
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        failures = _check_names(out)
        for section in SECTIONS:
            self.assertTrue(any(section in failure for failure in failures), (section, failures))
        assert_every_case_ran_or_is_named(self, failures)

    def test_inventory_missing_file(self):
        path = self.root / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.unlink()
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)


if __name__ == "__main__":
    unittest.main()
