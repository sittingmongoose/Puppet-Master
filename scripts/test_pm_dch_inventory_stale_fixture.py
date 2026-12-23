import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import FAMILY, FIXTURES, _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryStaleFixture(inventory_tests.DchInventoryTree):
    def test_stale_changed_fixture_instance(self):
        def mutate(data):
            for case in data:
                if case["event_type"] == FAMILY and case["edition"] == "application":
                    case["storage_instance_id"] = "00000000-0000-4000-8000-000000000002"
        self._mutate_json(self.root, FIXTURES, mutate)
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any(f == FAMILY + ": actual Storage fixture instance" for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
