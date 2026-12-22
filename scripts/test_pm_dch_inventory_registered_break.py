import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import FAMILY, REGISTERED, REGISTRY, _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryRegisteredBreak(inventory_tests.DchInventoryTree):
    def test_fresh_planted_registered_break(self):
        self._mutate_json(self._refreshed(), REGISTRY, lambda data: next(
            family for family in data["families"]
            if family["value_schema_id"] == "pm.storage_value.dch_" + FAMILY.replace(".", "_") + "_checkpoint.v1"
        ).update(schema_version="9.9.9-planted"))
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        self.assertEqual(_check_names(out), [FAMILY + ": " + REGISTERED])


if __name__ == "__main__":
    unittest.main()
