"""Spec_Lock.json and the pm7 evidence file stay out of the Event Authority source inventory (S11 cycle).

Plans/Spec_Lock.json pins Plans/.implementation_readiness/pnc019_certification_receipt.json, which binds
the Event Authority VALIDATOR_RECEIPT.json, which binds CURRENT_EVENT_SOURCE_INVENTORY.json. If the
inventory hashes Spec_Lock.json (or the generated governance evidence a reseal writes) the chain has no
fixed point. EA_SOURCE_EXCLUSIONS already says both are excluded; this checks the source set agrees.

The inventory digest is computed here the way scripts/pm-event-authority-currentness.py computes
`sources_sha256` (path, authority class, bytes, SHA-256 of every required source), on a temporary copy of
the required sources. PNC019_HELPER names another copy of pm_pnc019_currentness.py to test instead of the
one beside this file; TMPDIR places the temporary copy.
"""

import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HELPER_PATH = Path(os.environ.get("PNC019_HELPER") or ROOT / "scripts/pm_pnc019_currentness.py").resolve()
SPEC = importlib.util.spec_from_file_location("pnc019_currentness_under_test", HELPER_PATH)
HELPER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = HELPER  # dataclasses resolve the module through sys.modules
SPEC.loader.exec_module(HELPER)

SPEC_LOCK = "Plans/Spec_Lock.json"
PM7_EVIDENCE = "Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
CYCLE_TARGETS = (SPEC_LOCK, PM7_EVIDENCE)
EARLIER_DERIVED_OUTPUTS = (
    "Plans/.implementation_readiness/buildability_gate_report.json",
    "Plans/.plan_index/node_readiness_report.json",
    "Plans/.implementation_readiness/pnc019_certification_receipt.json",
)
GENUINE_SOURCES = (
    "Plans/Executor_Protocol.md",  # direct canonical prose
    "Plans/runtime_integration_disposition.json",  # explicit machine input
)


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def inventory_sha256(root):
    rows = []
    for path, authority_class in sorted(HELPER.event_authority_required_sources(root).items()):
        data = (root / path).read_bytes()
        rows.append({"path": path, "authority_class": authority_class, "bytes": len(data),
                     "sha256": hashlib.sha256(data).hexdigest()})
    return hashlib.sha256(canonical_json(rows)).hexdigest()


class DerivedOutputExclusionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="pm-ea-derived-outputs-"))
        cls.root = cls.tmp / "tree"
        wanted = {p.relative_to(ROOT).as_posix() for p in (ROOT / "Plans").glob("*.md") if p.is_file()}
        wanted |= HELPER.event_authority_machine_input_candidates(ROOT)
        wanted |= {HELPER.EA_HISTORICAL_INVENTORY_REL_PATH, HELPER.EVENT_FAMILY_REGISTRY_REL_PATH}
        for path in sorted(wanted):
            target = cls.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def edited_inventory(self, path):
        """The inventory digest before and after one valid-JSON-preserving edit of `path`, restored after."""
        target = self.root / path
        original = target.read_bytes()
        before = inventory_sha256(self.root)
        try:
            target.write_bytes(original + b"\n")
            after = inventory_sha256(self.root)
        finally:
            target.write_bytes(original)
        self.assertEqual(inventory_sha256(self.root), before)
        return before, after

    def test_cycle_targets_are_live_candidates(self):
        # Without this the exclusion tests below would pass vacuously.
        candidates = HELPER.event_authority_machine_input_candidates(self.root)
        for path in CYCLE_TARGETS:
            with self.subTest(path=path):
                self.assertIn(path, candidates)

    def test_cycle_targets_are_not_required_sources(self):
        required = HELPER.event_authority_required_sources(self.root)
        for path in CYCLE_TARGETS:
            with self.subTest(path=path):
                self.assertFalse(path in required, f"{path} is a required Event Authority source")

    def test_spec_lock_edit_leaves_inventory_unchanged(self):
        before, after = self.edited_inventory(SPEC_LOCK)
        self.assertEqual(after, before, "Spec_Lock.json moves the Event Authority inventory (S11 cycle)")

    def test_pm7_evidence_edit_leaves_inventory_unchanged(self):
        before, after = self.edited_inventory(PM7_EVIDENCE)
        self.assertEqual(after, before, "the pm7 governance evidence file moves the Event Authority inventory")

    def test_genuine_sources_still_move_inventory(self):
        for path in GENUINE_SOURCES:
            with self.subTest(path=path):
                self.assertIn(path, HELPER.event_authority_required_sources(self.root))
                before, after = self.edited_inventory(path)
                self.assertNotEqual(after, before)

    def test_the_source_set_drops_the_derived_outputs_and_the_declared_exclusions(self):
        derived = set(EARLIER_DERIVED_OUTPUTS) | set(CYCLE_TARGETS)
        self.assertEqual(sorted(HELPER.EA_DERIVED_VALIDATION_OUTPUTS), sorted(derived))
        candidates = HELPER.event_authority_machine_input_candidates(self.root)
        required = HELPER.event_authority_required_sources(self.root)
        machine = {p for p, cls in required.items() if cls == HELPER.EA_MACHINE_INPUT_CLASS}
        excluded = HELPER.event_authority_excluded_inputs(self.root, candidates)
        self.assertEqual(sorted(candidates - machine),
                         sorted((candidates & derived) | (candidates & excluded)),
                         "the required set drops more than the derived outputs and the declared exclusions")
        for path in self.exception_paths():
            with self.subTest(path=path):
                self.assertIn(path, required)
                self.assertNotIn(path, excluded)

    def exception_paths(self):
        found = sorted(HELPER._selector_hash_alias_exceptions(self.root))
        self.assertEqual(len(found), 2, f"the two index-named hash/alias inputs are not the exception set: {found}")
        return found

    def test_a_reading_matched_ledger_input_is_not_required(self):
        candidates = HELPER.event_authority_machine_input_candidates(self.root)
        required = HELPER.event_authority_required_sources(self.root)
        derived = set(HELPER.EA_DERIVED_VALIDATION_OUTPUTS)
        ledger = sorted(p for p in candidates if p.startswith("Plans/ledgers/") and p.endswith(".json"))
        self.assertTrue(ledger, "no Plans/ledgers candidate in the tree")
        dropped = [p for p in ledger if p not in required and p not in derived]
        self.assertTrue(dropped, "no reading-matched Plans/ledgers input was dropped from the required set")
        for path in dropped:
            with self.subTest(path=path):
                self.assertIn(path, candidates)
                self.assertNotIn(path, required)

    def test_a_candidate_matched_by_nothing_stays_required(self):
        path = "Plans/runtime_integration_disposition.json"
        candidates = HELPER.event_authority_machine_input_candidates(self.root)
        required = HELPER.event_authority_required_sources(self.root)
        self.assertIn(path, candidates)
        self.assertNotIn(path, set(HELPER.EA_DERIVED_VALIDATION_OUTPUTS))
        self.assertEqual(required.get(path), HELPER.EA_MACHINE_INPUT_CLASS)

    def test_exclusion_prose_already_names_both_targets(self):
        # The fix brings the source set in line with the recorded exclusions; their prose is unchanged.
        patterns = {row["pattern"] for row in HELPER.EA_SOURCE_EXCLUSIONS}
        self.assertIn("Plans/.evidence/**", patterns)
        self.assertIn("Plans/Spec_Lock.json, Plans/auto_decisions.jsonl", patterns)


if __name__ == "__main__":
    unittest.main()
