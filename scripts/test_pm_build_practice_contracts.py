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


if __name__ == "__main__":
    unittest.main()
