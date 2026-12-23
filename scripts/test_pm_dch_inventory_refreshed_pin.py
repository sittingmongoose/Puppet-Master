import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pm_dch_pinned_inventory as pinned  # noqa: E402
import test_pm_dch_events_inventory as inventory_tests  # noqa: E402
from test_pm_dch_events_inventory import INVENTORY_NAME  # noqa: E402

setUpModule = inventory_tests.setUpModule
tearDownModule = inventory_tests.tearDownModule


class InventoryRefreshedPin(inventory_tests.DchInventoryTree):
    def test_the_refreshed_inventory_is_the_pinned_one(self):
        content = pinned.require_refreshed(pinned.projected_inventory(self.root))
        pinned.install_refreshed_inventory(self.root, content)
        module = pinned.inventory_module(self.root)
        self.assertEqual(module.derived_inventory_pin(json.loads(content), self.root), pinned.REFRESHED_INVENTORY_PIN)

    def test_planted_projection_change_moves_the_derived_pin(self):
        module = pinned.inventory_module(self._refreshed())
        inventory = json.loads((self.root / "Plans" / INVENTORY_NAME).read_text())
        row = inventory["nodes"][0]
        single = dict(inventory, nodes=[row])
        before = module.derived_inventory_pin(single, self.root)
        path = self.root / row["path"]
        saved = path.read_bytes()
        self.addCleanup(path.write_bytes, saved)
        document = json.loads(saved)
        module.at(document, row["resource_pointer"])["title"] = "planted projection change"
        path.write_text(json.dumps(document, indent=2) + "\n")
        projected = module.source_inventory_projection(single, self.root)["nodes"][0]
        self.assertNotEqual(projected["resource_sha256"], row["resource_sha256"])
        self.assertEqual(projected["role_evidence"]["resource_title"], "planted projection change")
        self.assertNotEqual(module.derived_inventory_pin(single, self.root), before)
        self.assertFalse(module.derived_inventory_pin(single, self.root).startswith(before))


if __name__ == "__main__":
    unittest.main()
