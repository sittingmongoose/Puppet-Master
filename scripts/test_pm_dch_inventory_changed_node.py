import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import _check_names  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryChangedNode(inventory_tests.DchInventoryTree):
    def test_inventory_changed_node_digest(self):
        self._mutate_inventory(self._refreshed(), lambda inv: inv["nodes"][0].update(node_sha256="0" * 64))
        code, out, err = self._run(self.root)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        named = [f for f in failures if "date-time inventory" in f and "inventory_node_changed" in f]
        self.assertTrue(named, failures)
        self.assertIn('"field": "node_sha256"', named[0])
        self.assertNotIn('"field": "resource_sha256"', named[0])


if __name__ == "__main__":
    unittest.main()
