import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_browser_event_admission import (  # noqa: E402
    CONTEXT,
    FIXTURES,
    GATE,
    ROOT,
    ROWS,
    all_prepared_snapshot,
    event,
    producer,
    registry_snapshot,
    synthetic_family,
)


class BrowserPreparedAdmissionTests(unittest.TestCase):
    def assert_quarantined_unchanged(self, oracle, value, context):
        before = copy.deepcopy(vars(oracle))
        self.assertEqual(oracle.consume(value, producer(value), context), "quarantined_without_checkpoint_advance")
        self.assertEqual(vars(oracle), before)

    def test_live_consistency_counts_match_exact_manifest_and_registry(self):
        report = GATE.validate()
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["failures"], [])
        admitted = {row["event_type"] for row in ROWS.values() if row["admission_status"] == "admitted_static_contract"}
        prepared = {row["event_type"] for row in ROWS.values() if row["admission_status"] == "prepared_not_admitted"}
        central = GATE.load_json("Plans/event_family_registry.json")["families"]
        central_browser = [row["event_type"] for row in central if row["event_type"] in ROWS]
        self.assertEqual(set(central_browser), admitted)
        self.assertEqual(len(central_browser), len(admitted))
        self.assertEqual(admitted | prepared, set(ROWS))
        self.assertEqual(report["prepared_scoped_event_families"], len(prepared))
        self.assertEqual(report["admitted_scoped_event_families"], len(admitted))
        # The only other additions are rows the coordination ledger marks admitted (Step 9 batch 2), the
        # three DL-300 families and rows their own DL-077 admission record pins (PNC-019 admission merges).
        coordination = GATE.admitted_coordination_rows()
        historical = set(CONTEXT[0]["preexisting_family_ids"]) | {GATE.COMPACTION_FAMILY}
        recorded = GATE.admitted_record_rows()
        record_pinned = [row for row in central
                         if row["family_id"] not in historical and row["event_type"] not in ROWS
                         and (row["family_id"], row["event_type"]) not in coordination
                         and row["family_id"] not in GATE.REVIEWED_DL300_FAMILIES
                         and recorded.get((row["family_id"], row["event_type"])) == GATE.dl077_row_sha256(row)]
        self.assertEqual(report["registry_family_count"],
                         40 + len(admitted) + len(coordination) + len(GATE.REVIEWED_DL300_FAMILIES) + len(record_pinned))
        self.assertEqual(report["admission_complete"], len(admitted) == 53)

    def test_isolated_prepared_consistency_is_not_admission_completion(self):
        context, registry = all_prepared_snapshot()
        with patch.object(GATE, "contract_context", return_value=context), registry_snapshot(registry):
            report = GATE.validate()
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["prepared_scoped_event_families"], 53)
        self.assertEqual(report["admitted_scoped_event_families"], 0)
        self.assertFalse(report["admission_complete"])

    def test_default_replay_quarantines_all_prepared_candidates_without_state_change(self):
        context, registry = all_prepared_snapshot()
        oracle = GATE.ReplayOracle()
        for ordinal, case in enumerate(FIXTURES["valid"], 1):
            value = GATE.fixture_event(case, ordinal)
            with self.subTest(event=value["event_type"]):
                with registry_snapshot(registry):
                    self.assertEqual(GATE.candidate_failures(value, producer(value), context), [])
                    self.assertEqual(GATE.event_failures(value, producer(value), context), ["event_not_admitted"])
                    self.assert_quarantined_unchanged(oracle, value, context)
        self.assertEqual(oracle.checkpoint, -1)
        self.assertEqual(oracle.projected_count, 0)
        self.assertEqual(oracle.executed_effects, 0)

    def test_admitted_manifest_label_cannot_bypass_absent_central_family(self):
        context, registry = all_prepared_snapshot()
        row = context[0]["rows"][0]
        row["admission_status"] = "admitted_static_contract"
        value = event(row["event_type"])
        self.assertTrue(GATE.event_failures(value, producer(value), context, families={}))
        with registry_snapshot(registry):
            self.assert_quarantined_unchanged(GATE.ReplayOracle(), value, context)

    def test_central_family_cannot_bypass_prepared_manifest_label(self):
        context, _ = all_prepared_snapshot()
        row = context[0]["rows"][0]
        value = event(row["event_type"])
        families = {row["event_type"]: synthetic_family(row)}
        self.assertIn("event_not_admitted", GATE.event_failures(value, producer(value), context, families=families))
        with registry_snapshot({"families": list(families.values())}):
            self.assert_quarantined_unchanged(GATE.ReplayOracle(), value, context)

    def test_isolated_mixed_subset_projects_only_exact_admitted_family(self):
        context, _ = all_prepared_snapshot()
        admitted, pending = context[0]["rows"][:2]
        admitted["admission_status"] = "admitted_static_contract"
        family = synthetic_family(admitted)
        value, sibling = event(admitted["event_type"]), event(pending["event_type"], 2)
        self.assertEqual(GATE.event_failures(value, producer(value), context, families={admitted["event_type"]: family}), [])
        with registry_snapshot({"families": [family]}):
            oracle = GATE.ReplayOracle()
            self.assertEqual(oracle.consume(value, producer(value), context), "projected_no_effect")
            self.assert_quarantined_unchanged(oracle, sibling, context)
            self.assertEqual(oracle.projected_count, 1)
            self.assertEqual(oracle.checkpoint, 1)
            self.assertEqual(oracle.executed_effects, 0)

    def test_mutated_central_binding_cannot_project_admitted_label(self):
        context = (copy.deepcopy(CONTEXT[0]), *CONTEXT[1:])
        row = context[0]["rows"][0]
        row["admission_status"] = "admitted_static_contract"
        value = event(row["event_type"])
        for field, replacement in (("family_id", "event-family-browser-wrong"),
                                   ("family_revision", "99.0.0"),
                                   ("payload_schema_id", "wrong"),
                                   ("scope_policy", "application_only"),
                                   ("retention_policy_ref", {}),
                                   ("payload_schema_ref", {}),
                                   ("semantic_owner_doc", "Plans/Contracts_V0.md#CV-001"),
                                   ("payload_owner_doc", row["semantic_owner_ref"]),
                                   ("source_refs", ["Plans/browser_event_admission.json#/rows/1", row["semantic_owner_ref"], row["payload_schema_ref"]["path"] + row["payload_schema_ref"]["json_pointer"]]),
                                   ("legacy", {})):
            with self.subTest(field=field):
                family = synthetic_family(row)
                family[field] = replacement
                self.assertTrue(GATE.event_failures(value, producer(value), context, families={row["event_type"]: family}))
                with registry_snapshot({"families": [family]}):
                    self.assert_quarantined_unchanged(GATE.ReplayOracle(), value, context)

    def test_unadmitted_legacy_transforms_and_missing_fields_cannot_project(self):
        context = (copy.deepcopy(CONTEXT[0]), *CONTEXT[1:])
        row = context[0]["rows"][0]
        row["admission_status"] = "admitted_static_contract"
        value = event(row["event_type"])
        for target in ("transform_id", "transform_version", "referenced_event_id_pointer", "missing_source_refs"):
            with self.subTest(target=target):
                family = synthetic_family(row)
                if target == "missing_source_refs":
                    del family["source_refs"]
                elif target == "referenced_event_id_pointer":
                    family["legacy"][target] = "/payload/event_id"
                else:
                    family["legacy"]["redaction"][target] = "unadmitted-transform"
                self.assertTrue(GATE.event_failures(value, producer(value), context, families={row["event_type"]: family}))
                with registry_snapshot({"families": [family]}):
                    self.assert_quarantined_unchanged(GATE.ReplayOracle(), value, context)

    def test_validate_cannot_hide_manifest_registry_mismatch_in_payloads_only_mode(self):
        for mutation in ("prepared_registered", "admitted_absent", "duplicate_central_family"):
            for payloads_only in (False, True):
                with self.subTest(mutation=mutation, payloads_only=payloads_only):
                    context, registry = all_prepared_snapshot()
                    row = context[0]["rows"][0]
                    if mutation == "prepared_registered":
                        registry["families"].append(synthetic_family(row))
                    elif mutation == "admitted_absent":
                        row["admission_status"] = "admitted_static_contract"
                    else:
                        registry["families"].append(copy.deepcopy(registry["families"][0]))
                    with patch.object(GATE, "contract_context", return_value=context), registry_snapshot(registry):
                        report = GATE.validate(payloads_only=payloads_only)
                    self.assertEqual(report["status"], "fail")
                    expected_error = "duplicate_central_event_family" if mutation == "duplicate_central_family" else "exact_admitted_subset_mismatch"
                    self.assertIn(expected_error, {failure["error"] for failure in report["failures"]})
                    self.assertFalse(report["admission_complete"])

    def test_validator_accepts_isolated_one_admitted_fifty_two_prepared_subset(self):
        context, registry = all_prepared_snapshot()
        row = context[0]["rows"][0]
        row["admission_status"] = "admitted_static_contract"
        registry["families"].append(synthetic_family(row))
        with patch.object(GATE, "contract_context", return_value=context), registry_snapshot(registry):
            report = GATE.validate()
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["admitted_scoped_event_families"], 1)
        self.assertEqual(report["prepared_scoped_event_families"], 52)
        self.assertEqual(report["registry_family_count"], 41)
        self.assertFalse(report["admission_complete"])

    def test_sibling_cannot_borrow_the_created_depth_binding(self):
        context, registry = all_prepared_snapshot()
        sibling = next(row for row in context[0]["rows"] if row["event_type"] == "browser.workspace.closed")
        sibling["admission_status"] = "admitted_static_contract"
        sibling["authority_contract_ref"] = "Plans/browser_workspace_created_contracts.schema.json#/x-pm-event-authority-binding"
        family = synthetic_family(sibling)
        value = event(sibling["event_type"])
        # browser.workspace.closed is one of the 51 Browser Program families, so it is judged by its own
        # per-family binding: without lane s4b's contracts it has none, and with them the borrowed
        # authority_contract_ref is not its own Storage unit. Either way it never binds through created's.
        own = ("browser_program_contract_missing" if not (ROOT / GATE.BROWSER_PROGRAM_CONTRACTS).is_file()
               else "browser_program_authority_contract")
        failures = GATE.event_failures(value, producer(value), context, families={sibling["event_type"]: family})
        self.assertIn(own, failures)
        self.assertNotIn("complete_browser_authority_binding_missing", failures)
        registry["families"].append(family)
        with patch.object(GATE, "contract_context", return_value=context), registry_snapshot(registry):
            report = GATE.validate()
        self.assertEqual(report["status"], "fail")
        self.assertIn(own, {row["error"] for row in report["failures"]})

    def test_created_requires_exact_depth_ref_beyond_label_and_central_row(self):
        context, _ = all_prepared_snapshot()
        row = context[0]["rows"][0]
        row["admission_status"] = "admitted_static_contract"
        row.pop("authority_contract_ref", None)
        value = event(row["event_type"])
        self.assertIn("browser_authority_contract_ref_missing_or_mismatched", GATE.event_failures(value, producer(value), context, families={row["event_type"]: synthetic_family(row)}))


if __name__ == "__main__":
    unittest.main()
