import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
PLANS = ROOT / "Plans"
sys.path.insert(0, str(ROOT / "scripts"))
import pm_approval_scope_resources as approval_scope  # noqa: E402

SHARED_REGISTRY = approval_scope.with_shared()


def bundle_validator(schema: dict) -> Draft202012Validator:
    return Draft202012Validator(schema, registry=SHARED_REGISTRY)
MATERIALIZED_FAMILY_IDS = (
    "runtime_topology_projection",
    "installation_lifecycle_record",
    "environment_connection_state",
    "environment_domain_sync_state",
    "runtime_resource_admission",
    "observable_work_projection",
    "operational_awareness_projection",
    "prompt_runtime_projection",
    "permission_snapshot_record",
    "provider_dispatch_admission_receipt",
    "installation_inventory_record",
    "capability_provisioning_operation",
    "conditional_rule_record",
    "conditional_rule_intervention_receipt",
    "runtime_resource_lease",
    "bsd_runtime_record",
    "dev_session_record",
    "eval_session_record",
    "thread_command_outbox_record",
    "replay_snapshot_checkpoint",
    "stream_coalescing_record",
    "thread_shell_projection",
    "pinned_summary_projection",
    "thread_detail_projection",
    "mcp_server_lifecycle_record",
    "operational_attribution_record",
    "goal_runtime_lineage_record",
)
RUNTIME_DISPOSITION_COUNTS = Counter(
    {
        "return_named_owner": 84,
        "adapt_existing_owner": 52,
        "adopt_here": 21,
        "already_covered_with_evidence": 6,
    }
)
RECLASSIFIED_ALREADY_COVERED_IDS = {
    "CTX-001",
    "PRM-001",
    "PRM-002",
    "PRM-004",
    "PRM-006",
    "ONB-001",
    "PROC-001",
    "PROC-002",
    "PROC-009",
    "PROC-010",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class SharedRuntimeStorageContractsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shared = load_json(PLANS / "shared_runtime_contracts.schema.json")
        cls.goal_lineage = load_json(PLANS / "goal_runtime_lineage.schema.json")
        cls.registry = load_json(PLANS / "storage_value_registry.json")
        cls.registry_schema = load_json(PLANS / "storage_value_registry.schema.json")
        cls.disposition = load_json(PLANS / "runtime_integration_disposition.json")
        cls.rows_by_id = {
            row["family_id"]: row for row in cls.registry["families"]
        }
        cls.inline_schemas = {
            family_id: cls.rows_by_id[family_id]["value_schema"]
            for family_id in MATERIALIZED_FAMILY_IDS
        }

    @staticmethod
    def permission_snapshot() -> dict:
        return {
            "schema_id": "pm.storage_value.permission_snapshot_record.v1",
            "schema_version": "1.0.0",
            "project_id": "project-1",
            "snapshot_id": "snapshot-1",
            "attempt_id": "attempt-1",
            "node_id": "node-1",
            "run_id": None,
            "blocked_sequence": None,
            "captured_at_utc": "2026-08-13T00:00:00Z",
            "approval_scope_key": None,
            "approval_target_ref": None,
            "requested_account_binding": None,
            "effective_account_binding": None,
            "account_switch_event_ref": None,
            "permission_decision_context": {
                "decision_context_ref": None,
                "mode_override": None,
                "preflight_snapshot_ref": None,
                "policy_source_ref": None,
            },
            "actor_surface_context": {
                "actor_kind": "system",
                "execution_role": None,
                "surface_id": None,
                "surface_route": None,
                "project_id": None,
                "thread_id": None,
                "run_id": None,
            },
            "runtime_identity_context": {
                "requested_platform": "local",
                "effective_platform": "local",
                "provider_family_id": None,
                "requested_runtime_identity": None,
                "effective_runtime_identity": None,
                "host_ref": None,
                "transport_host_ref": None,
                "upstream_provider_ref": None,
                "repo_id": None,
                "worktree_id": None,
            },
            "resolved_permissions": {
                "filesystem.read": {
                    "requested_permission_state": "allow",
                    "effective_permission_state": "allow",
                    "downgrade_reason": None,
                    "resolution": "allow",
                    "source": "preset",
                    "effective_value": True,
                }
            },
            "source_event_ref": "event:permission-snapshot-1",
            "redaction_profile": "default",
            "integrity_sha256": "a" * 64,
            "integrity_ref": "integrity:permission-snapshot-1",
        }

    @staticmethod
    def dispatch_receipt() -> dict:
        return {
            "schema_id": "pm.shared_runtime.provider_dispatch_admission_receipt.v1",
            "schema_version": "1.0.0",
            "receipt_id": "receipt-1",
            "operation_id": "operation-1",
            "attempt_id": "attempt-1",
            "provider_request_attempt_id": "provider-attempt-1",
            "final_request_sha256": "b" * 64,
            "prompt_capsule_ref": "prompt-capsule:1",
            "structured_attachment_manifest_sha256": "c" * 64,
            "structured_attachment_manifest_ref": "attachment-manifest:1",
            "packet_admission_decision_ref": "packet-admission:1",
            "runtime_resource_admission_ref": "resource-admission:1",
            "context_epoch": 0,
            "route_ref": "route:1",
            "model_ref": "model:1",
            "requested_account_ref": None,
            "effective_account_ref": None,
            "project_id": "project-1",
            "thread_id": None,
            "goal_id": None,
            "run_id": None,
            "node_id": None,
            "agent_id": None,
            "execution_host_id": None,
            "execution_environment_id": None,
            "permission_snapshot_id": "snapshot-1",
            "filesafe_receipt_refs": [],
            "mutation_capable": False,
            "policy_generation_refs": [],
            "topology_generation": 0,
            "issued_at_utc": "2026-08-13T00:00:00Z",
            "expires_at_utc": "2026-08-13T00:05:00Z",
            "single_use": True,
            "consumed_at_utc": None,
            "consumption_evidence_ref": None,
            "issuer_service": "ProviderDispatchAdmissionService",
            "network_transmission_allowed": True,
        }

    def assert_rejected(self, family_id: str, instance: dict) -> None:
        errors = list(
            bundle_validator(self.inline_schemas[family_id]).iter_errors(instance)
        )
        self.assertTrue(errors, f"{family_id} unexpectedly accepted {instance!r}")

    def test_shared_schema_and_storage_registry_are_draft_2020_12_valid(self) -> None:
        draft_uri = "https://json-schema.org/draft/2020-12/schema"
        self.assertEqual(self.shared["$schema"], draft_uri)
        self.assertEqual(self.registry_schema["$schema"], draft_uri)
        Draft202012Validator.check_schema(self.shared)
        Draft202012Validator.check_schema(self.registry_schema)
        Draft202012Validator(self.registry_schema).validate(self.registry)
        for schema in self.inline_schemas.values():
            self.assertEqual(schema["$schema"], draft_uri)
            Draft202012Validator.check_schema(schema)

    def test_registry_has_exact_family_and_status_counts(self) -> None:
        # Re-pinned 2026-09-24 (reports/storage-owner-closeout-20260924/REPORT.md, Task 2) to the
        # landed, recorded registry. The earlier pin, 84 families (66 materialized, 17 deferred,
        # 1 alias), was the registry as of dc3a300310. 99a3c7db9d added the four deferred Working
        # Notebook families (Plans/storage-plan.md, Working Notebook And Context Transition Storage
        # Addendum, SP-255 to SP-257), giving 88. The 26 recorded commits af6856d039 to f6350caf27
        # named in the census comment of scripts/pm-implementation-readiness.py then added 206
        # materialized families and removed none; f6350caf27 moved the count last.
        # Re-pinned 2026-09-25 (SP-320, DL-045; branch plans/ea-s09-coordination-prep-20260925):
        # coordination_event_records and coordination_read_model_projections are materialized in place
        # as SP-320 keyed value compositions, so 272 materialized and 21 deferred become 274 and 19.
        # SP-322 adds one Release-owned schedule family after this SP-320 pin.
        # Re-pinned 2026-11-04 to the registry on main, following the readiness census re-pins in
        # scripts/pm-implementation-readiness.py (STORAGE_VALUE_REGISTRY_EXPECTED_FAMILY_COUNT = 344), which this
        # test had not followed since SP-322: SP-323 (project_automation_pause) and SP-330/SP-332
        # (home_workspace_layout_v2) add two materialized families; SP-249/SP-330 (dashboard_board_layout,
        # widget_presets), SP-331 (terminal_appearance_presets) and SP-330 (home_named_layouts) add four
        # deferred_not_build_blocking families; the projects/settings refresh (SP-337..SP-353, DL-280..DL-300)
        # adds 41 materialized families and the 2026-11-04 full-review fix (finding 14) two more. None was removed.
        # 275 + 2 + 43 = 320 materialized, 19 + 4 = 23 deferred, 1 alias: 344.
        # Re-pinned on plans/ea-w2-orchestrator-20261104: SP-723/CV-740 adds crew_board_message_application_v2,
        # one materialized family, to main's 344. 321 materialized, 23 deferred, 1 alias: 345.
        # Re-pinned once at batch-2 integration from the merged registry, following the readiness census:
        # main's 344 + 152 lane rows = 496; 465 materialized, 30 deferred, 1 alias.
        self.assertEqual(len(self.registry["families"]), 496)
        self.assertEqual(
            Counter(row["status"] for row in self.registry["families"]),
            Counter(
                {
                    "materialized": 465,
                    "deferred_not_build_blocking": 30,
                    "compatibility_alias": 1,
                }
            ),
        )

    def test_board_member_with_stored_schema_id_is_refused(self) -> None:
        # SP-320 (Plans/storage-plan.md section 2.3.1): an EventRecord payload member carries schema_version and
        # no schema_id, because the envelope's payload_schema_id names it. One negative per SP-720..722 family:
        # the stored header is the only defect, so the row's field list names it too.
        spec = importlib.util.spec_from_file_location(
            "storage_readiness_board_members", ROOT / "scripts/pm-implementation-readiness.py"
        )
        readiness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(readiness)
        row = next(row for row in self.registry["families"] if row["family_id"] == "coordination_event_records")
        self.assertEqual(readiness.storage_value_keyed_composition_failures(row, row_path="live"), [])
        for member in ("crew_board_message_posted", "crew_board_message_read", "crew_board_messages_archived"):
            with self.subTest(member=member):
                bad = copy.deepcopy(row)
                bad["value_schema"]["$defs"][member]["properties"]["schema_id"] = {"const": f"pm.event_payload.{member}.v1"}
                bad["optional_fields"] = bad["optional_fields"] + ["schema_id"]
                failures = readiness.storage_value_keyed_composition_failures(bad, row_path="negative")
                self.assertEqual(
                    [(failure["error"], failure["member"]) for failure in failures],
                    [("storage_value_registry_keyed_composition_payload_member_has_stored_header", member)],
                )

    def test_live_registry_satisfies_readiness_census_and_value_contracts(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "storage_readiness_census", ROOT / "scripts/pm-implementation-readiness.py"
        )
        readiness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(readiness)
        self.assertEqual(readiness.storage_value_registry_data_failures(
            self.registry, path_label="Plans/storage_value_registry.json"
        ), [])

    def test_closed_shared_runtime_families_are_materialized_exactly_once(self) -> None:
        for family_id in MATERIALIZED_FAMILY_IDS:
            with self.subTest(family_id=family_id):
                matches = [
                    row
                    for row in self.registry["families"]
                    if row["family_id"] == family_id
                    and row["status"] == "materialized"
                ]
                self.assertEqual(len(matches), 1)

    def test_inline_schemas_equal_owner_definitions_and_primitive_dependencies(self) -> None:
        for family_id in MATERIALIZED_FAMILY_IDS:
            with self.subTest(family_id=family_id):
                row = self.rows_by_id[family_id]
                schema_path, fragment = row["value_schema_ref"].split("#/$defs/", 1)
                owner_schema = load_json(ROOT / schema_path)
                inline = copy.deepcopy(self.inline_schemas[family_id])
                inline_defs = inline.pop("$defs")
                inline.pop("$schema")
                inline.pop("$id")
                self.assertEqual(inline, owner_schema["$defs"][fragment])
                self.assertTrue(inline_defs)
                for name, definition in inline_defs.items():
                    self.assertEqual(definition, owner_schema["$defs"][name])

    def test_minimal_permission_snapshot_and_dispatch_receipt_are_valid(self) -> None:
        bundle_validator(
            self.inline_schemas["permission_snapshot_record"]
        ).validate(self.permission_snapshot())
        bundle_validator(
            self.inline_schemas["provider_dispatch_admission_receipt"]
        ).validate(self.dispatch_receipt())

    def test_permission_snapshot_bundle_resolves_the_shared_approval_scope_key(self) -> None:
        schema = self.inline_schemas["permission_snapshot_record"]
        self.assertEqual(
            schema["properties"]["approval_scope_key"],
            {"anyOf": [{"$ref": approval_scope.KEY_REF}, {"type": "null"}]},
        )
        self.assertIn("approval_scope_key", schema["required"])
        validator = bundle_validator(schema)
        for accepted in (None, "approval:1", "a", "A" * 256, "v.1:k.x_2d1:sh.0f"):
            with self.subTest(accepted=accepted):
                snapshot = self.permission_snapshot()
                snapshot["approval_scope_key"] = accepted
                validator.validate(snapshot)
        for refused in ("", "A" * 257, "_a", ".a", "a b", "a\n", "a\r", "a\u2028", True, 7, ["a"], {}):
            with self.subTest(refused=refused):
                snapshot = self.permission_snapshot()
                snapshot["approval_scope_key"] = refused
                self.assertTrue(list(validator.iter_errors(snapshot)))
        missing = self.permission_snapshot()
        missing.pop("approval_scope_key")
        self.assertTrue(list(validator.iter_errors(missing)))

    def test_missing_required_and_extra_keys_are_rejected(self) -> None:
        cases = (
            ("permission_snapshot_record", self.permission_snapshot(), "snapshot_id"),
            (
                "provider_dispatch_admission_receipt",
                self.dispatch_receipt(),
                "receipt_id",
            ),
        )
        for family_id, valid, required_key in cases:
            with self.subTest(family_id=family_id, mutation="missing_required"):
                missing = copy.deepcopy(valid)
                missing.pop(required_key)
                self.assert_rejected(family_id, missing)
            with self.subTest(family_id=family_id, mutation="extra_key"):
                extra = copy.deepcopy(valid)
                extra["unexpected"] = True
                self.assert_rejected(family_id, extra)

    def test_dispatch_rejects_mutation_without_filesafe_receipts(self) -> None:
        invalid = self.dispatch_receipt()
        invalid["mutation_capable"] = True
        invalid["filesafe_receipt_refs"] = []
        self.assert_rejected("provider_dispatch_admission_receipt", invalid)

    def test_dispatch_rejects_consumption_without_evidence(self) -> None:
        invalid = self.dispatch_receipt()
        invalid["consumed_at_utc"] = "2026-08-13T00:01:00Z"
        invalid["consumption_evidence_ref"] = None
        self.assert_rejected("provider_dispatch_admission_receipt", invalid)

    def test_raw_secret_and_request_bytes_fields_are_rejected(self) -> None:
        cases = (
            ("permission_snapshot_record", self.permission_snapshot(), "raw_secret"),
            (
                "provider_dispatch_admission_receipt",
                self.dispatch_receipt(),
                "raw_request_bytes",
            ),
        )
        for family_id, valid, forbidden_key in cases:
            with self.subTest(family_id=family_id, forbidden_key=forbidden_key):
                invalid = copy.deepcopy(valid)
                invalid[forbidden_key] = "forbidden-raw-value"
                self.assert_rejected(family_id, invalid)

    def test_provider_request_permit_is_not_a_storage_family(self) -> None:
        normalized_ids = {
            "".join(character for character in row["family_id"].casefold() if character.isalnum())
            for row in self.registry["families"]
        }
        self.assertNotIn("providerrequestpermit", normalized_ids)

    def test_dev_session_key_is_split_from_deferred_tooling_group(self) -> None:
        grouped = self.rows_by_id["tooling_skill_debug_families"]["key_shape"]
        self.assertNotIn("dev_session_record.v1", grouped)
        self.assertEqual(
            self.rows_by_id["dev_session_record"]["key_shape"],
            "dev_session_record.v1:{project_id}:{dev_session_id}",
        )

    def test_dev_workflow_value_does_not_require_a_fabricated_dap_identity(self) -> None:
        fixtures = load_json(PLANS / "ds15_value_contract_fixtures.json")
        workflow = fixtures[0]["positive"]
        self.assertIsNone(workflow["dap"])
        self.assertEqual(workflow["workflow"]["state"], "running")
        bundle_validator(self.inline_schemas["dev_session_record"]).validate(workflow)
        self.assert_rejected("dev_session_record", {**workflow, "dap_session_id": "fabricated"})
        self.assert_rejected("dev_session_record", {**workflow, "workflow": None})

    def test_dev_value_version_and_legacy_dap_definition_are_preserved(self) -> None:
        row = self.rows_by_id["dev_session_record"]
        self.assertEqual(row["schema_version"], "2.0.0")
        self.assertEqual(row["value_schema"]["properties"]["schema_version"]["const"], "2.0.0")
        self.assertEqual(row["value_schema"]["$defs"]["dap_record_v1"], self.shared["$defs"]["dev_session_record"])
        self.assertTrue(row["recovery_disposition"]["backup_required"])

    def test_ds15_census_still_rejects_a_missing_physical_family(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "ds15_census_negative", ROOT / "scripts/pm-implementation-readiness.py"
        )
        readiness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(readiness)
        mutated = copy.deepcopy(self.registry)
        mutated["families"] = [row for row in mutated["families"]
                               if row["family_id"] != "ds15_preview_session_refreshed_checkpoint"]
        errors = readiness.storage_value_registry_data_failures(mutated, path_label="DS15:negative")
        self.assertTrue(any(e["error"] == "storage_value_registry_family_count_mismatch" for e in errors))

    def test_ds15_full_semantic_and_migration_oracles(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/pm-ds15-event-contracts.py")],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["families"], 16)
        self.assertGreaterEqual(report["semantic_oracles"], 11776)
        self.assertGreaterEqual(report["value_oracles"], 49)
        self.assertGreaterEqual(report["guard_proof_oracles"], 247)
        self.assertGreaterEqual(report["numeric_oracles"], 3488)
        self.assertEqual(report["native_execution"], "NOT_RUN")

    def test_materializer_check_is_current(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "scripts/pm-shared-runtime-storage-materialize.py",
                "check",
            ],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("shared_runtime_storage_materialization_current", proc.stdout)

    def test_registry_bytes_match_materializer_render_behind_pending_retention(self) -> None:
        # `check` refuses PENDING_RETENTION_DECISION before it compares bytes, so pending rows hide a stale
        # registry: DS15's first commit escaped two non-ASCII strings and no check could see it. Compare the
        # bytes without that one refusal; the retention rows stay refused by test_materializer_check_is_current.
        spec = importlib.util.spec_from_file_location(
            "storage_materializer_render", ROOT / "scripts/pm-shared-runtime-storage-materialize.py"
        )
        materializer = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = materializer
        self.addCleanup(sys.modules.pop, spec.name, None)
        spec.loader.exec_module(materializer)
        current = (ROOT / "Plans/storage_value_registry.json").read_text(encoding="utf-8")
        with mock.patch.object(materializer, "validate_registry_semantics", lambda registry: None):
            expected = materializer.expected_registry(json.loads(current))
        rendered = json.dumps(expected, indent=2, ensure_ascii=False) + "\n"
        self.assertTrue(rendered == current, "registry bytes differ from the materializer's rendering")

    def test_shared_runtime_semantic_validator_self_test_passes(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "scripts/pm-shared-runtime-contracts.py",
                "--self-test",
            ],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["failures"], [])

    def test_runtime_disposition_register_is_exact_and_fail_closed(self) -> None:
        items = self.disposition["items"]
        self.assertEqual(len(items), 163)
        self.assertEqual(len({row["item_id"] for row in items}), 163)
        self.assertEqual(Counter(row["disposition"] for row in items), RUNTIME_DISPOSITION_COUNTS)
        self.assertEqual(
            Counter(row["implementation_status"] for row in items),
            Counter({"not_started": 163}),
        )
        self.assertEqual(
            self.disposition["validation_summary"]["native_runtime_proof_rows"],
            0,
        )
        self.assertEqual(self.disposition["closure_audit"]["unresolved_non_pnc_canon_defects"], 0)
        self.assertEqual(self.disposition["closure_audit"]["product_decisions_required"], 0)

    def test_runtime_disposition_owner_and_evidence_closure(self) -> None:
        items = self.disposition["items"]
        adopted = [row for row in items if row["disposition"] == "adopt_here"]
        self.assertEqual(len(adopted), 21)
        self.assertTrue(
            all(
                row["canonical_owner"]["primary"] == "Plans/Shared_Integration_Runtime.md"
                and row["evidence"].get("exact_live_plan_anchors")
                for row in adopted
            )
        )
        for row in items:
            with self.subTest(item_id=row["item_id"]):
                primary = row["canonical_owner"]["primary"].split("#", 1)[0]
                self.assertTrue((ROOT / primary).is_file(), primary)
        self.assertEqual(
            sum(bool(row["evidence"].get("exact_live_plan_anchors")) for row in items),
            163,
        )
        self.assertTrue(all(not row["unresolved_conflicts"] for row in items))
        self.assertTrue(all(not row["evidence"]["implementation_evidence"] for row in items))
        self.assertEqual(
            next(row for row in items if row["item_id"] == "AGT-012")["disposition"],
            "adapt_existing_owner",
        )


RETENTION_ANCHORS = (
    "creation",
    "last_observation",
    "last_access",
    "run_completion",
    "thread_last_activity",
    "terminal_transition",
    "reference_release",
    "migration_completion",
    "explicit_delete",
    "resolution",
    "source_record",
)


class RetentionPolicyLaterOfTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = load_json(PLANS / "storage_value_registry.schema.json")
        cls.policy_schema = cls.schema["$defs"]["retention_policy"]
        cls.validator = Draft202012Validator(
            {"$ref": "#/$defs/retention_policy", "$defs": cls.schema["$defs"]}
        )

    @staticmethod
    def anchored_policy(**overrides) -> dict:
        policy = {
            "policy_id": "RP-WORKTREE-TOMBSTONE-365D",
            "retention_mode": "anchored_then_ttl",
            "anchor_kind": "reference_release",
            "retain_indefinitely": False,
            "ttl_seconds": 31536000,
            "source_policy_ref": None,
            "max_cardinality": 100000,
            "cardinality_scope": "project",
            "additional_cardinality_limits": [],
            "max_bytes": None,
            "overflow_action": "evict_oldest_eligible",
            "hold_eligible": True,
            "expiry_action": "compact",
            "policy_version": "1.0.0",
        }
        policy.update(overrides)
        return policy

    def assert_accepted(self, policy: dict) -> None:
        self.assertEqual([error.message for error in self.validator.iter_errors(policy)], [])

    def assert_refused(self, policy: dict) -> None:
        self.assertNotEqual([error.message for error in self.validator.iter_errors(policy)], [])

    def test_anchor_kind_enum_is_the_existing_eleven(self) -> None:
        self.assertEqual(
            tuple(self.policy_schema["properties"]["anchor_kind"]["enum"]),
            RETENTION_ANCHORS,
        )

    def test_later_of_with_two_anchors_is_accepted(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        policy["later_of"] = ["reference_release", "run_completion"]
        self.assert_accepted(policy)

    def test_later_of_with_three_anchors_is_accepted(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        policy["later_of"] = ["creation", "reference_release", "run_completion"]
        self.assert_accepted(policy)

    def test_later_of_with_one_anchor_is_refused(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        policy["later_of"] = ["reference_release"]
        self.assert_refused(policy)

    def test_later_of_with_a_repeated_anchor_is_refused(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        policy["later_of"] = ["reference_release", "reference_release"]
        self.assert_refused(policy)

    def test_later_of_with_an_unknown_anchor_is_refused(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        policy["later_of"] = ["reference_release", "lane_end"]
        self.assert_refused(policy)

    def test_later_of_together_with_anchor_kind_is_refused(self) -> None:
        policy = self.anchored_policy()
        policy["later_of"] = ["reference_release", "run_completion"]
        self.assert_refused(policy)

    def test_a_policy_with_neither_anchor_kind_nor_later_of_is_refused(self) -> None:
        policy = self.anchored_policy()
        del policy["anchor_kind"]
        self.assert_refused(policy)

    def test_single_anchor_policies_are_unchanged(self) -> None:
        self.assert_accepted(self.anchored_policy())
        self.assert_accepted(
            self.anchored_policy(
                policy_id="RP-RUNTIME-365D",
                retention_mode="fixed_ttl",
                anchor_kind="run_completion",
            )
        )

    def test_source_policy_ref_rule_is_unchanged(self) -> None:
        self.assert_accepted(
            self.anchored_policy(
                policy_id="RP-SOURCE-COUPLED",
                retention_mode="source_coupled",
                ttl_seconds=None,
                source_policy_ref="RP-RUNTIME-365D",
            )
        )
        self.assert_refused(
            self.anchored_policy(
                policy_id="RP-SOURCE-COUPLED",
                retention_mode="source_coupled",
                ttl_seconds=None,
                source_policy_ref=None,
            )
        )
        self.assert_refused(self.anchored_policy(source_policy_ref="RP-RUNTIME-365D"))

    def test_later_of_states_the_ttl_counts_from_the_latest_anchor(self) -> None:
        description = self.policy_schema["properties"]["later_of"].get("description", "")
        self.assertIn("latest anchor", description)


class RetentionModeBoundaryTest(unittest.TestCase):
    SINGLE_ANCHOR_POLICIES = {
        "indefinite": "RP-AUTHORITY-INDEFINITE",
        "fixed_ttl": "RP-DELIVERY-365D",
        "source_coupled": "RP-EVENT-INDEX-SOURCE",
        "current_plus_history": "RP-PROJECTION-3GEN",
    }

    @classmethod
    def setUpClass(cls) -> None:
        schema = load_json(PLANS / "storage_value_registry.schema.json")
        cls.validator = Draft202012Validator(
            {"$ref": "#/$defs/retention_policy", "$defs": schema["$defs"]}
        )
        registry = load_json(PLANS / "storage_value_registry.json")
        cls.policies = {
            policy["policy_id"]: policy for policy in registry["retention_policies"]
        }

    def policy(self, policy_id: str) -> dict:
        return copy.deepcopy(self.policies[policy_id])

    def errors(self, policy: dict) -> list:
        return [error.message for error in self.validator.iter_errors(policy)]

    def assert_refused(self, policy: dict) -> list:
        messages = self.errors(policy)
        self.assertNotEqual(messages, [], f"{policy['policy_id']} was accepted")
        return messages

    def assert_names_anchor_kind(self, policy: dict) -> None:
        messages = self.assert_refused(policy)
        self.assertTrue(
            any("anchor_kind" in message for message in messages), messages
        )

    def test_the_real_registry_policies_are_all_accepted(self) -> None:
        self.assertEqual(len(self.policies), 41)
        for policy_id, policy in self.policies.items():
            with self.subTest(policy_id=policy_id):
                self.assertEqual(self.errors(policy), [])

    def test_anchored_then_ttl_accepts_the_single_anchor_and_the_later_of(self) -> None:
        self.assertEqual(
            self.policy("RP-SAFEPOINT-90D-AFTER-RELEASE")["retention_mode"],
            "anchored_then_ttl",
        )
        self.assertEqual(self.errors(self.policy("RP-SAFEPOINT-90D-AFTER-RELEASE")), [])
        self.assertEqual(self.errors(self.policy("RP-WORKTREE-TOMBSTONE-365D")), [])

    def test_later_of_is_refused_outside_anchored_then_ttl(self) -> None:
        for mode, policy_id in self.SINGLE_ANCHOR_POLICIES.items():
            with self.subTest(mode=mode, policy_id=policy_id):
                policy = self.policy(policy_id)
                self.assertEqual(policy["retention_mode"], mode)
                anchor = policy.pop("anchor_kind")
                policy["later_of"] = [anchor, "run_completion"]
                self.assert_names_anchor_kind(policy)

    def test_later_of_beside_anchor_kind_is_refused_outside_anchored_then_ttl(
        self,
    ) -> None:
        for mode, policy_id in self.SINGLE_ANCHOR_POLICIES.items():
            with self.subTest(mode=mode, policy_id=policy_id):
                policy = self.policy(policy_id)
                policy["later_of"] = [policy["anchor_kind"], "run_completion"]
                self.assertNotEqual(self.errors(policy), [])

    def test_the_other_four_modes_keep_the_single_anchor_requirement(self) -> None:
        for mode, policy_id in self.SINGLE_ANCHOR_POLICIES.items():
            with self.subTest(mode=mode, policy_id=policy_id):
                policy = self.policy(policy_id)
                del policy["anchor_kind"]
                self.assert_refused(policy)
                policy["later_of"] = ["terminal_transition", "run_completion"]
                self.assert_refused(policy)


if __name__ == "__main__":
    unittest.main()
