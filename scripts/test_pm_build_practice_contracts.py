from copy import deepcopy
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest


V = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("pm-prd-planning-runtime-validate.py"))))
SCHEMA = V.load_json(V.HANDOFF_SCHEMA_PATH)


class Handoff(unittest.TestCase):
    def setUp(self):
        self.fixture = V.load_json(V.BUILD_FIXTURES)
        self.source = self.fixture["source"]
        self.receipt = self.fixture["receipt"]
        self.approval = self.fixture["acceptance"]
        self.builds = self.fixture["builds"]
        self.refresh()

    def refresh(self):
        self.requests = V.sample_build_requests(self.fixture)
        self.read = self.requests["read"]
        self.store = self.requests["store"]
        self.entries = self.read["test_binding"]["check_entries"]

    def prove(self):
        return V.validate_bound_run(SCHEMA, list(self.requests.values()), self.source, self.receipt,
                                    self.approval, self.builds)

    def check_batch(self):
        return V.validate_binding_set(SCHEMA, list(self.requests.values()), self.source)

    def receipt_issues(self):
        return V.validate_handoff_fixture(SCHEMA, "test_run_receipt", self.receipt)

    def test_ingress_does_not_turn_legacy_data_into_evidence(self):
        self.assertEqual(self.prove(), [])
        for field in ("check_execution", "test_run_id", "adapter_id", "test_kind", "target_ref", "started_at_utc",
                      "ended_at_utc", "status", "passed_count", "failed_count", "error_count", "skipped_count",
                      "log_artifact_refs", "failure_refs", "schema_version", "containerized_host"):
            del self.receipt[field]
        self.assertEqual(self.receipt_issues(), [])
        self.assertTrue(self.prove())
        self.receipt["status"] = "passed"
        self.assertTrue(self.receipt_issues())

    def test_uncertain_outcomes_have_no_legacy_pass_projection(self):
        for status in ("cancelled", "inconclusive", "queued", "running"):
            with self.subTest(status=status):
                self.setUp()
                self.receipt["status"] = status
                if status == "cancelled":
                    self.receipt["cleanup_receipt_ref"] = "retained"
                if status in ("queued", "running"):
                    self.receipt["ended_at_utc"] = None
                self.assertTrue(self.receipt_issues())
                self.receipt.pop("result")
                self.assertEqual(self.receipt_issues(), [])
                self.assertTrue(self.prove())

    def test_blocked_is_live_and_preserves_actions(self):
        self.receipt.update(status="blocked", result="blocked")
        self.assertTrue(self.receipt_issues())
        self.receipt.update(ended_at_utc=None, blocked_reason_code="missing_driver", allowed_action_ids=["retry", "cancel"])
        self.assertEqual(self.receipt_issues(), [])
        self.assertFalse(V.PRACTICES.project_status(self.receipt)["terminal"])
        self.assertTrue(self.prove())
        del self.receipt["blocked_reason_code"]
        self.assertTrue(self.receipt_issues())

    def test_cancellation_in_container_preserves_partial_counts_and_cleanup(self):
        self.receipt.update(status="cancelled", containerized_host=True, failed_count=1, skipped_count=2, error_count=1)
        self.receipt.pop("result")
        self.assertTrue(self.receipt_issues())
        self.receipt["host"] = {
            "host_capability_ref":"container", "host_instance_id":"host", "host_assignment_ref":"assignment",
            "runtime_family":"runtime", "runtime_context_ref":"context", "image_build_refs":["image"],
            "port_access_refs":[], "preflight_receipt_ref":"ready", "launch_receipt_ref":"launched",
            "harness_probe_receipt_ref":"observed", "cleanup_receipt_ref":"retained", "retain_on_failure":True,
        }
        self.assertTrue(self.receipt_issues())
        self.receipt["cleanup_receipt_ref"] = "retained"
        self.assertTrue(self.receipt_issues())
        self.receipt["host"]["host_requirement_shape"] = {"kind": "container"}
        self.assertEqual(self.receipt_issues(), [])
        del self.receipt["host"]["host_requirement_shape"]
        self.receipt["host"]["host_profile_id"] = "linux-v2"
        before = deepcopy(self.receipt)
        self.assertEqual(self.receipt_issues(), [])
        self.assertEqual(self.receipt, before)
        self.assertTrue(V.PRACTICES.project_status(self.receipt)["terminal"])
        self.receipt["cleanup_receipt_ref"] = "foreign"
        self.assertTrue(self.receipt_issues())
        self.receipt["cleanup_receipt_ref"] = "retained"
        del self.receipt["host"]["host_instance_id"]
        self.assertTrue(self.receipt_issues())

    def test_receipt_times_id_aliases_and_provenance(self):
        alterations = [
            ("receipt_id", "run:5"), ("ended_at_utc", "2025-01-01T00:00:00Z"),
            ("visual_artifact_refs", ["different"]), ("target_ref", "older-build"),
            ("test_strategy_ref", "strategy:old"), ("test_case_refs", ["unapproved"]),
            ("generated_test_ids", ["test:journey", "test:export", "bonus"]),
            ("reused_test_ids", ["test:journey"]), ("automation_surface", "browser"),
            ("test_level", "unit"), ("failed_count", 1), ("passed_count", 0),
        ]
        for field, value in alterations:
            with self.subTest(field=field):
                self.setUp()
                self.receipt[field] = value
                self.assertTrue(self.prove())

    def test_missing_output_does_not_crash(self):
        del self.builds["store"]
        self.assertIn("incomplete independent build", str(self.prove()))

    def test_no_reviewer_or_wrong_owner(self):
        for field, value in (("accepted","false"), ("reviewer_session_ref","author"), ("reviewer_session_ref",""),
                            ("plan_snapshot_ref","foreign"), ("worknode_ref","store"), ("item_ref","read-note")):
            with self.subTest(field=field):
                self.setUp()
                self.approval[field] = value
                self.assertTrue(self.prove())

    def test_public_paths_only_in_published_mode(self):
        rule = self.source["units"]["read"]["unit_stage_card"]["comment_rule"]
        for mode in ("off", "default"):
            rule["mode"] = mode
            rule["published_api_paths"] = ["src/api"]
            self.refresh()
            self.assertTrue(self.check_batch())
            del rule["published_api_paths"]
            self.refresh()
            self.assertEqual(self.check_batch(), [])
        rule["mode"] = "published_api"
        for paths in ([], ["../a"], ["/abs"], ["a/../b"], ["C:/else"], ["a", "a"], ["a\\b"]):
            rule["published_api_paths"] = paths
            self.refresh()
            self.assertTrue(self.check_batch(), paths)

    def test_declined_layout_keeps_decision(self):
        for spec in self.source["units"].values():
            spec["feature_folder"] = {"kind":"not_applicable", "decision_ref":"small script"}
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        del self.store["feature_folder"]["decision_ref"]
        self.assertTrue(self.check_batch())

    def test_driver_must_be_bound_to_its_own_prerequisite(self):
        units = self.source["units"]
        units["read"]["unit_stage_card"]["driver"] = {
            "kind":"prerequisite", "command":"notes --local", "driver_request_ref":"store"}
        self.refresh()
        self.assertTrue(self.check_batch())
        units["store"]["unit_stage_card"]["driver"] = {"kind":"driver_unit","command":"notes --local"}
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        units["read"]["ordering"]["depends_on"] = []
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_unreachable_records_block_without_false_pass(self):
        item = self.source["items"]["read-note"]
        item["binding"] = {
            "check_id":"check:read-note", "acceptance_item_ref":"read-note", "approved_item_ref":"pack:save-v3/read-note",
            "surface":"notes show", "not_run_ref":"record:unreachable", "blocker_ref":"capability:read"}
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.assertEqual(self.read["status"], "blocked")
        self.assertTrue(self.prove())
        self.read["status"] = "accepted_by_executor"
        self.assertTrue(self.check_batch())

    def test_sibling_needs_no_replay(self):
        self.assertEqual(self.check_batch(), [])
        self.store["test_binding"]["check_entries"].append(self.entries[-1])
        self.assertTrue(self.check_batch())

    def test_missing_or_wrong_journey_member(self):
        self.source["items"]["save-and-reopen"]["binding"]["journey"]["sibling_request_refs"] = []
        self.refresh()
        self.assertIn("every sibling", str(self.check_batch()))

    def test_journey_cannot_cross_phase_backwards_or_cycle(self):
        before = self.source["units"]["store"]["ordering"]
        before["build_phase"] = "promotion"
        self.refresh()
        self.assertIn("phase order", str(self.check_batch()))
        before["build_phase"] = "features"
        before["depends_on"] = ["read"]
        self.refresh()
        self.assertIn("cycle", str(self.check_batch()))

    def test_independent_roster_still_required_after_scope_removal(self):
        for request in self.requests.values():
            del request["feature_folder"]
            del request["unit_stage_card"]
            del request["test_binding"]["check_entries"]
            self.assertEqual(V.validate_handoff_fixture(SCHEMA, "worknode_request", request), [])
        self.assertTrue(self.check_batch())

    def test_rule_fixture_cannot_move_to_reused_or_disappear(self):
        binding = self.store["test_binding"]
        binding["generated_test_ids"].remove("rule:scope")
        self.assertTrue(self.check_batch())
        binding["reused_test_ids"].append("rule:scope")
        self.assertTrue(self.check_batch())

    def test_extra_check_cannot_replace_secondary_observation(self):
        joined = self.entries[-1]
        joined["additional_observations"] = []
        joined["expected_result"]["result"] = "observed text"
        self.assertTrue(self.prove())

    def test_distinct_ids_with_identical_results(self):
        second = self.source["items"]["read-note"]["binding"]
        other = self.source["items"]["save-note"]["binding"]
        second["expected_result"] = deepcopy(other["expected_result"])
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        second["check_id"] = other["check_id"]
        self.refresh()
        self.assertIn("more than once", str(self.check_batch()))

    def test_incomplete_approval_inputs_are_diagnosed(self):
        for fields in (("items",), ("features",), ("units",), ("plan_snapshot_ref",),
                       ("items", "read-note", "binding"), ("units", "read", "ordering", "depends_on"),
                       ("units", "read", "feature_folder"), ("features", "notes", "journey_item_ref")):
            with self.subTest(path=fields):
                self.setUp()
                owner = self.source
                for field in fields[:-1]:
                    owner = owner[field]
                del owner[fields[-1]]
                self.assertTrue(self.prove())

    def test_auditor_note_does_not_invent_a_still_works_requirement(self):
        del self.source["items"]["read-note"]["binding"]["still_works"]
        self.refresh()
        self.assertEqual(self.prove(), [])
        self.entries[0]["still_works"] = "invented"
        self.assertTrue(self.check_batch())

    def test_existing_oracle_has_reused_provenance(self):
        binding = self.read["test_binding"]
        self.assertIn("oracle:read", binding["reused_test_ids"])
        self.assertEqual(self.prove(), [])
        binding["reused_test_ids"].clear()
        binding["generated_test_ids"].append("oracle:read")
        self.assertTrue(self.check_batch())

    def make_exception(self):
        item = self.source["items"]["read-note"]
        item["binding"] = {
            "check_id": "check:read-note", "acceptance_item_ref": "read-note", "approved_item_ref": "pack:save-v3/read-note",
            "surface": "notes show", "not_run_ref": "record:unreachable", "blocker_ref": "capability:read",
            "testing_policy_override_ref": "exception:read",
        }
        override = {
            "project_ref": "proj-notes", "plan_snapshot_ref": "pack:save-v3", "worknode_ref": "read",
            "source_plan_unit_ids": ["notes-read"], "acceptance_item_ref": "read-note", "surface": "notes show",
            "capability_ref": "capability:read", "not_run_ref": "record:unreachable",
            "reason": "no display", "risk": "display behavior unverified", "approved_by_user": True,
            "approver_ref": "operator:1", "approved_at_utc": "2025-12-31T12:45:00Z",
            "evidence_refs": ["receipt:consent"], "redaction_profile_ref": "local",
            "expires_at_utc": "2026-01-03T12:45:00Z", "status": "active",
        }
        self.source["testing_policy_overrides"]["exception:read"] = override
        self.refresh()
        return override

    def disposition(self):
        return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "read", self.builds,
                                         [(self.receipt, self.approval)])

    def test_override_releases_only_the_named_block(self):
        self.make_exception()
        self.assertEqual(self.read["status"], "accepted_by_executor")
        self.assertEqual(self.prove(), [])
        self.assertIsNone(self.disposition())
        self.builds["read"].update(status="completed", completion={
            "status": "completed", "receipt_ref": "complete:read", "worknode_ref": "read",
            "build_ref": "read-v4", "output_ref": "read-output-4", "sequence": 24})
        result = self.disposition()
        self.assertEqual(result, {"disposition": "completed_with_approved_verification_exception",
                                  "not_run": {"read-note": "exception:read"}, "proven": ["save-and-reopen"]})
        self.read["blocker_refs"] = ["other-item"]
        self.assertIsNone(self.disposition())
        self.read["blocker_refs"] = []
        self.receipt["check_execution"]["acceptance_item_ref"] = "read-note"
        self.assertTrue(self.prove())
        self.assertIsNone(self.disposition())

    def test_policy_reopen_and_approval_provenance(self):
        for key, wrong in [
            ("project_ref", "another"), ("plan_snapshot_ref", "old"), ("worknode_ref", "store"),
            ("source_plan_unit_ids", ["notes-store"]), ("acceptance_item_ref", "save-note"),
            ("surface", "another"), ("not_run_ref", "other"), ("capability_ref", "other"), ("reason", ""),
            ("risk", ""), ("approved_by_user", 1), ("approver_ref", ""), ("evidence_refs", []),
            ("redaction_profile_ref", " "), ("approved_at_utc", "2027-01-01T00:00:00Z"),
            ("expires_at_utc", "2026-01-01T00:00:05Z"), ("status", "reopened"),
        ]:
            with self.subTest(key=key):
                self.make_exception()[key] = wrong
                self.assertTrue(self.prove())
        override = self.make_exception()
        del override["expires_at_utc"]
        self.assertTrue(self.prove())
        override["reopen_condition_ref"] = "available:display"
        self.assertEqual(self.prove(), [])
        self.source["testing_policy_overrides"].clear()
        self.assertTrue(self.prove())

    def test_program_and_harness_identity_recomputed(self):
        for field, wrong in (("check_sha256", "d" * 64), ("harness_ref", "alternate"),
                             ("harness_sha256", "e" * 64), ("helper_refs", []),
                             ("helper_refs", [{"ref": "notes-export-1", "sha256": "0" * 64}])):
            with self.subTest(field=field):
                self.setUp()
                run = self.receipt["check_execution"]
                self.approval["execution_inputs"][field] = wrong
                self.assertTrue(self.prove())
                run["execution_inputs"][field] = wrong
                self.assertTrue(self.prove())

    def test_acceptance_cannot_float_across_builds(self):
        for scope, key, value in [
            ("approval", "baseline_ref", "baseline-0"), ("approval", "accepted_sequence", 8),
            ("approval", "accepted_sequence", True), ("approval", "accepted_sequence", 1),
            ("approval", "driver_proof_ref", "old"), ("read", "driver_proof", None),
            ("driver", "sequence", 5), ("driver", "proof_ref", "probe:2"), ("driver", "passed", False),
            ("driver", "command", "another"), ("read", "status", "provisional"),
            ("store", "status", "provisional"), ("store", "started_sequence", 4),
            ("store", "completion", None), ("completed", "sequence", 9), ("completed", "sequence", 21),
            ("completed", "build_ref", "store-v1"), ("completed", "status", "provisional"),
            ("completed", "worknode_ref", "read"), ("completed", "output_ref", "stale"),
            ("completed", "receipt_ref", "changed"), ("execution", "replay_sequence", 15),
            ("execution", "baseline_ref", "foreign"), ("execution", "driver_proof_ref", "other"),
        ]:
            with self.subTest(scope=scope, key=key, value=value):
                self.setUp()
                target = {**self.builds, "approval": self.approval, "driver": self.builds["read"]["driver_proof"],
                          "completed": self.builds["store"]["completion"], "execution": self.receipt["check_execution"]}
                target[scope][key] = value
                self.assertTrue(self.prove())

    def test_driver_built_first_with_independent_completed_proof(self):
        units = self.source["units"]
        units["read"]["unit_stage_card"]["driver"] = {
            "kind": "prerequisite", "command": "notes --local", "driver_request_ref": "store"}
        units["store"]["unit_stage_card"]["driver"] = {"kind": "driver_unit", "command": "notes --local"}
        self.refresh()
        self.builds["store"]["driver_proof"].update(sequence=11, build_ref="store-v3")
        self.assertTrue(self.prove())
        self.approval["accepted_sequence"] = 13
        self.assertEqual(self.prove(), [])
        self.builds["store"]["driver_proof"]["build_ref"] = "store-v2"
        self.assertTrue(self.prove())

    def test_counts_and_failure_evidence(self):
        self.receipt["passed_count"] = 1
        self.assertTrue(self.prove())
        self.receipt["passed_count"] = 2
        self.receipt["failure_refs"] = ["failure:export"]
        self.assertTrue(self.prove())

    def test_preserves_all_run_statuses_at_three_levels(self):
        statuses = ["queued", "running", "passed", "failed", "blocked", "skipped", "inconclusive", "cancelled"]
        runs = [("read", dict(self.receipt, receipt_id=f"r{i}", test_run_id=f"t{i}", status=s))
                for i, s in enumerate(statuses)]
        result = V.PRACTICES.project_statuses(self.source, [*runs, runs[0]])
        for level in (result["units"]["read"], result["features"]["notes"], result["summary"]):
            self.assertEqual([r["status"] for r in level], statuses)
            self.assertEqual(sum(r["status"] == "passed" for r in level), 1)
        with self.assertRaises(ValueError):
            V.PRACTICES.project_statuses(self.source, [*runs, ("store", runs[0][1])])
        with self.assertRaises(ValueError):
            V.PRACTICES.project_statuses(self.source, [*runs, ("read", dict(runs[0][1], status="passed"))])


if __name__ == "__main__":
    unittest.main()
