import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESTORE = "catalog.backup_policy_update"


def outdated_result_names(entries):
    return sorted(
        entry_id for entry_id, entry in entries.items()
        for name in entry["effect_contract"].get("receipt_or_event_refs", [])
        if f"{name}_v2" == entry.get("result_schema_ref")
    )


class WiringResultNames(unittest.TestCase):
    def setUp(self):
        table = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text(encoding="utf-8"))
        self.entries = table["entries"]

    def test_the_effect_names_the_same_result_version_as_the_entry(self):
        self.assertEqual(outdated_result_names(self.entries), [])

    def test_the_earlier_name_in_one_entry_is_found(self):
        entries = copy.deepcopy(self.entries)
        effect = entries[RESTORE]["effect_contract"]
        effect["receipt_or_event_refs"] = [name.removesuffix("_v2") for name in effect["receipt_or_event_refs"]]
        self.assertEqual(outdated_result_names(entries), [RESTORE])

    def test_an_entry_whose_result_has_one_version_passes(self):
        single = {
            entry_id: entry for entry_id, entry in self.entries.items()
            if entry.get("result_schema_ref") in entry["effect_contract"].get("receipt_or_event_refs", [])
            and not entry["result_schema_ref"].endswith("_v2")
        }
        self.assertTrue(single)
        self.assertEqual(outdated_result_names(single), [])


if __name__ == "__main__":
    unittest.main()
