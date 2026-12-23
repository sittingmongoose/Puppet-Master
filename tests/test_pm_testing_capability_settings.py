import copy
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "planning.testing.cap-"
SWITCHES_PER_UNIT = {"ATS-406": 8, "ATS-407": 7}


def unit_text(unit):
    text = (ROOT / "Plans/Automated_Testing_System.md").read_text(encoding="utf-8")
    start = text.index(f"\n### {unit} ")
    return text[start:text.index("\nContractRef:", start)]


def named_switches(text):
    return re.findall(re.escape(PREFIX) + r"[a-z-]*[a-z]", text)


def id_lists(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from id_lists(value)
    elif isinstance(node, list):
        if PREFIX + "security" in node:
            yield node
        else:
            for value in node:
                yield from id_lists(value)


def faults(named, rows, lists):
    by_id = {row["id"]: row for row in rows}
    found = [f"{switch} has no row" for switch in named if switch not in by_id]
    for switch in named:
        row = by_id.get(switch, {})
        if row and (row["options"] != ["Auto", "On", "Off"] or row["scope"] != ["global", "project"]):
            found.append(f"{switch} does not offer Auto, On and Off for all projects and for one")
    capability_rows = [row["id"] for row in rows if row["id"].startswith(PREFIX)]
    for number, ids in enumerate(lists):
        found += [f"{switch} stands {ids.count(switch)} times in id list {number}"
                  for switch in capability_rows if ids.count(switch) != 1]
    return found


class TestingCapabilitySettings(unittest.TestCase):
    def setUp(self):
        self.named = {unit: named_switches(unit_text(unit)) for unit in SWITCHES_PER_UNIT}
        self.all_named = [switch for switches in self.named.values() for switch in switches]
        self.rows = json.loads((ROOT / "Plans/settings_inventory.json").read_text(encoding="utf-8"))["settings"]
        contracts = json.loads((ROOT / "Plans/settings_system_contracts.schema.json").read_text(encoding="utf-8"))
        self.lists = list(id_lists(contracts))

    def test_each_check_and_practice_names_its_own_switch(self):
        self.assertEqual({unit: len(set(switches)) for unit, switches in self.named.items()}, SWITCHES_PER_UNIT)
        self.assertEqual(len(self.all_named), len(set(self.all_named)))

    def test_each_named_switch_has_a_row_and_stands_in_each_id_list(self):
        self.assertTrue(self.lists)
        self.assertEqual(faults(self.all_named, self.rows, self.lists), [])

    def test_a_missing_row_is_named(self):
        gone = self.all_named[0]
        rows = [row for row in self.rows if row["id"] != gone]
        self.assertEqual(faults(self.all_named, rows, self.lists), [f"{gone} has no row"])

    def test_a_switch_missing_from_one_id_list_is_named(self):
        lists = copy.deepcopy(self.lists)
        lists[-1].remove(self.all_named[-1])
        self.assertEqual(faults(self.all_named, self.rows, lists),
                         [f"{self.all_named[-1]} stands 0 times in id list {len(lists) - 1}"])


if __name__ == "__main__":
    unittest.main()
