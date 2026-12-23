import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_goal_own_c3_w12_oracles as W12
import pm_goal_own_c3_w34_oracles as W34
import pm_goal_own_c3_w5_oracles as W5
from pm_goal_own_c_oracles import Refusal
from pm_goal_own_c_roots import OriginalBank

SUCCESSOR = "Plans/goal_own_c_contracts/w12-successor-v2/"
STARTED = "Plans/goal_run_started_consumer_schema_resources.json"
CANCELLED = "Plans/goal_run_cancelled_consumer_schema_resources.json"
UPDATE = "Plans/goal_update_schema_resources.json"
CERTIFIED = "Plans/goal_run_certified_consumer_contracts/"
EXPANSION = "Plans/shared_integration_runtime_expansion_contracts.schema.json"


def read(path):
    return json.loads((ROOT / path).read_bytes())


def recorded(node):
    if isinstance(node, dict):
        if isinstance(node.get("path"), str) and isinstance(node.get("sha256"), str):
            yield node["path"], node["sha256"]
        for value in node.values():
            yield from recorded(value)
    elif isinstance(node, list):
        for value in node:
            yield from recorded(value)


def lost_originals(locations, banks):
    lost = set()
    for bank in banks:
        for path, sha256 in set(recorded(read(bank))):
            selected = ROOT / locations.get(f"{path}@{sha256}", path)
            if not selected.is_file() or hashlib.sha256(selected.read_bytes()).hexdigest() != sha256:
                lost.add(f"{path}@{sha256}")
    return sorted(lost)


def location_lists():
    successor = read(SUCCESSOR + "whole-resource-locations.v2.json")["whole_resource_locations"]
    return {
        "first goal banks": (
            read("Plans/goal_own_c_contracts/whole-root-banks.json")["whole_resource_locations"],
            [UPDATE, *(path for _, path, _ in W12.SELECTED_BANKS)],
        ),
        "goal.cancelled successor": (
            successor,
            [row["path"] for row in read(SUCCESSOR + "cancel-methods.v2.json")["resource_selections"]],
        ),
        "projection references": (
            read("Plans/goal_run_projection_reference_contracts/original-locations.json"),
            [STARTED, CANCELLED],
        ),
        "goal_run.started and cancelled": (W34.LOCATIONS, [STARTED, CANCELLED]),
        "goal_run.certified": (
            json.loads(W5.LOCATIONS.read_bytes())["whole_resource_locations"],
            [
                *(f"Plans/{package}/resource-realms.json" for package in W5.PACKAGES),
                CERTIFIED + "source-package.v2/resource-realms.json",
            ],
        ),
    }


class OriginalLocationTests(unittest.TestCase):
    def test_every_recorded_original_is_found_with_its_recorded_bytes(self):
        for name, (locations, banks) in location_lists().items():
            with self.subTest(name):
                self.assertEqual(lost_originals(locations, banks), [])

    def test_an_original_whose_location_is_missing_is_named_in_every_list(self):
        for name, (locations, banks) in location_lists().items():
            key = next(key for key in locations if key.startswith(EXPANSION + "@"))
            without = {other: place for other, place in locations.items() if other != key}
            with self.subTest(name):
                self.assertEqual(lost_originals(without, banks), [key])

    def test_the_loaders_refuse_todays_file_in_place_of_the_recorded_original(self):
        lists = location_lists()
        locations, _ = lists["first goal banks"]
        key = next(key for key in locations if key.startswith(EXPANSION + "@"))
        OriginalBank(read(UPDATE), locations)
        with self.assertRaisesRegex(Refusal, "roots/whole_resource_hash/" + EXPANSION):
            OriginalBank(read(UPDATE), {**locations, key: EXPANSION})
        certified, _ = lists["goal_run.certified"]
        W5.OriginalPrecondition(W5.PACKAGES[0], certified)
        with self.assertRaisesRegex(ValueError, "whole original bytes mismatched: " + EXPANSION):
            W5.OriginalPrecondition(W5.PACKAGES[0], {**certified, key: EXPANSION})


if __name__ == "__main__":
    unittest.main()
