from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
import json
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
        self.driver_events = {}
        self.refresh()

    def refresh(self):
        self.requests = V.sample_build_requests(self.fixture)
        self.read = self.requests["read"]
        self.store = self.requests.get("store")
        self.entries = self.read["test_binding"]["check_entries"]

    def prove(self):
        return V.validate_bound_run(SCHEMA, list(self.requests.values()), self.source, self.receipt,
                                    self.approval, self.builds, driver_events=self.driver_events)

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
        for alias, canonical in (("host_instance_ref", "host_instance_id"), ("host_assignment_id", "host_assignment_ref")):
            host = self.receipt["host"]
            host[alias] = host[canonical]
            self.assertEqual(self.receipt_issues(), [])
            host[alias] = "different"
            self.assertTrue(self.receipt_issues())
            del host[alias]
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
        units["store"]["unit_stage_card"]["driver"] = {"kind":"driver_unit","command":"notes --local","proof_item_refs":["save-note"]}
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
            "truthful_result_label": "completed_with_approved_verification_exception",
        }
        self.source["testing_policy_overrides"]["exception:read"] = override
        self.refresh()
        return override

    def blocked_run(self):
        blocked=deepcopy(self.receipt)
        del blocked["check_execution"]
        blocked.update(status="blocked",result="blocked",receipt_id="blocked:read",test_run_id="no-driver",
                       ended_at_utc=None,blocked_reason_code="missing_driver",allowed_action_ids=["retry","cancel"],
                       passed_count=0,verification_command="notes show",evidence_refs=["record:unreachable"],
                       generated_test_ids=[],reused_test_ids=[],test_case_refs=[],expected_artifacts=[])
        blocked["handoff"].update(receipt="blocked:read",evidence_refs=["record:unreachable"])
        blocked["not_run_binding"]={"worknode_ref":"read","acceptance_item_ref":"read-note","check_id":"check:read-note",
                                   "not_run_ref":"record:unreachable","blocker_ref":"capability:read"}
        self.record_run(blocked)
        return blocked

    def disposition(self):
        return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "read", self.builds,
                                         [(self.blocked_run(), None), (self.receipt, self.approval)])

    def test_exception_cannot_hide_the_blocked_status(self):
        self.make_exception()
        self.complete_read(24)
        blocked = self.blocked_run()
        runs = [(self.receipt, self.approval)]
        for invalid in (runs, runs + [(blocked, None)] * 2):
            self.assertIsNone(V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source,
                                                        "read", self.builds, invalid))
        self.assertEqual(self.disposition()["disposition"], "completed_with_approved_verification_exception")

    def test_override_releases_only_the_named_block(self):
        self.make_exception()
        self.assertEqual(self.read["status"], "accepted_by_executor")
        self.assertEqual(self.prove(), [])
        self.assertIsNone(self.disposition())
        self.builds["read"].update(status="completed", completion={
            "status": "completed", "receipt_ref": "complete:read", "worknode_ref": "read",
            "build_ref": "read-v4", "output_ref": "read-output-4", "sequence": 24})
        result = self.disposition()
        self.assertEqual({k: result[k] for k in ("disposition","not_run","proven")}, {
                                  "disposition": "completed_with_approved_verification_exception",
                                  "not_run": {"read-note": "exception:read"}, "proven": ["save-and-reopen"]})
        outcome = result["disposition"]
        self.assertEqual(result["completion"], {"units":{"read":outcome},"features":{"notes":outcome},"summary":outcome})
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
            ("truthful_result_label", "test_passed"), ("truthful_result_label", "blocked"),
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

    def record_first_store_proof(self):
        owner = self.builds["store"]
        binding = self.source["items"]["save-note"]["binding"]
        approval = deepcopy(self.approval)
        approved = V.PRACTICES.digest({"binding": binding, "execution_inputs": approval["execution_inputs"]})
        common = dict(accepted_check_ref="approval:save", accepted_check_sha256=approved, worknode_ref="store",
                      prior_receipt_refs=[], no_prior_build_ref="absence:store", driver_proof_ref=None)
        tests = dict(test_case_refs=["case:put"], generated_test_ids=["test:put"])
        approval.update(common, **tests, item_ref="save-note", accepted_sequence=4,
                        binding_sha256=V.PRACTICES.digest(binding))
        receipt = deepcopy(self.receipt)
        receipt.update(tests, receipt_id="receipt:save", test_run_id="run:save", target_ref="store-v3",
                       passed_count=1, verification_command="check notes-put", evidence_refs=["log:put"],
                       expected_artifacts=["log:put"], log_artifact_refs=["log:put"],
                       started_at_utc="2025-12-31T23:59:50Z", ended_at_utc="2025-12-31T23:59:52Z")
        receipt["handoff"].update(receipt="receipt:save", evidence_refs=["log:put"], plan_unit_refs=["notes-store"])
        run = receipt["check_execution"]
        del run["review_round_ref"]
        observed = dict(observation_id="check:save-note", surface="notes put", test_id="test:put",
                        completion_command="check notes-put", required_artifact="log:put", evidence_refs=["log:put"])
        run.update(common, check_id="check:save-note", acceptance_item_ref="save-note", build_ref="store-v3",
                   joined_outputs=[], observations=[observed], replay_sequence=11)
        owner["no_prior_build"] = dict(ref="absence:store", baseline_ref="baseline-1", sequence=5)
        owner["executed_receipt_hashes"] = {"run:save": V.PRACTICES.digest(receipt)}
        owner["driver_runs"] = {"receipt:save": dict(receipt=receipt, acceptance=approval)}
        proof = owner["driver_proof"]
        proof.update(first_build=True, sequence=11, build_ref="store-v3", item_refs=["save-note"],
                     receipt_refs={"save-note": "receipt:save"})
        self.driver_events["store"] = {proof["proof_ref"]: deepcopy(proof)}
        return receipt, approval

    def first_store_dependency(self):
        units = self.source["units"]
        units["read"]["unit_stage_card"]["driver"] = {
            "kind": "prerequisite", "command": "notes --local", "driver_request_ref": "store"}
        units["store"]["unit_stage_card"]["driver"] = {
            "kind": "driver_unit", "command": "notes --local", "proof_item_refs": ["save-note"]}
        self.refresh()
        return self.record_first_store_proof()

    def test_dependency_consumes_the_real_driver_run_and_independent_event(self):
        run, approval = self.first_store_dependency()
        self.approval["accepted_sequence"] = 13
        self.builds["read"]["prior_runs"]["receipt:base-journey"]["sequence"] = 14
        self.assertEqual(self.prove(), [])
        build = self.builds["store"]
        events = self.driver_events.pop("store")
        self.assertTrue(self.prove())
        self.driver_events["store"] = events
        proof = events["probe:3"]
        for target, field, value in (
            (proof, "passed", False), (proof, "sequence", 9), (build, "driver_runs", {}),
            (build, "executed_receipt_hashes", {}), (approval, "accepted", False),
            (run, "status", "failed"), (run["check_execution"], "acceptance_item_ref", "read-note"),
        ):
            old = target[field]
            target[field] = value
            self.assertTrue(self.prove(), field)
            target[field] = old
        run["check_execution"]["observations"][0]["test_id"] = "test:other"
        build["executed_receipt_hashes"]["run:save"] = V.PRACTICES.digest(run)
        self.assertTrue(self.prove())

    def test_driver_built_first_with_independent_completed_proof(self):
        self.first_store_dependency()
        self.assertTrue(self.prove())
        self.approval["accepted_sequence"] = 13
        self.assertTrue(self.prove())
        self.builds["read"]["prior_runs"]["receipt:base-journey"]["sequence"]=14
        self.assertEqual(self.prove(), [])
        proof = self.builds["store"]["driver_proof"]
        del proof["receipt_refs"]["save-note"]
        self.assertTrue(self.prove())
        proof["receipt_refs"]["save-note"] = "receipt:save"
        proof["build_ref"] = "store-v2"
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

    def complete_read(self, sequence=18):
        self.builds["read"].update(status="completed", completion={
            "status":"completed","receipt_ref":"complete:read","worknode_ref":"read","build_ref":"read-v4",
            "output_ref":"read-output-4","sequence":sequence})

    def test_rejected_sibling_and_impossible_start_cannot_supply_the_join(self):
        self.store["status"]="rejected"
        self.assertTrue(self.prove())
        self.refresh()
        self.source["units"]["read"]["ordering"]["required_before_start"]=["store"]
        self.refresh()
        self.builds["store"]["completion"]["sequence"]=18
        self.assertTrue(self.prove())

    def test_split_replay_verifies_the_feature_independently_of_unit_completion(self):
        self.complete_read()
        self.assertEqual(self.prove(),[])
        self.builds["read"]["completion"]["sequence"]=21
        self.assertEqual(self.prove(),[])
        self.builds["read"]["completion"]["sequence"]=16
        self.assertTrue(self.prove())

    def test_fresh_review_after_same_revision_restart(self):
        run=self.receipt["check_execution"]
        self.assertEqual(self.prove(),[])
        run["review_round_ref"]="earlier"
        self.assertTrue(self.prove())
        run["review_round_ref"]="round:2"
        self.builds["read"]["feature_review"].update(round_ref="round:2",started_sequence=23,
                                                     verifier_session_ref="next",reviewers_started_sequence=28)
        self.assertTrue(self.prove())
        run["replay_sequence"]=27
        self.assertTrue(self.prove())
        run["session_ref"]="next"
        self.record_run(self.receipt)
        self.assertEqual(self.prove(),[])
        run["replay_sequence"]=28
        self.assertTrue(self.prove())

    def test_driver_not_a_blanket_exemption(self):
        self.source["units"]["read"]["unit_stage_card"]["driver"]={"kind":"driver_unit","command":"new"}
        self.builds["read"].pop("driver_proof")
        self.receipt["check_execution"]["driver_proof_ref"]=None
        self.approval["driver_proof_ref"]=None
        self.refresh()
        self.assertTrue(self.prove())
        driver=self.source["units"]["read"]["unit_stage_card"]["driver"]
        for refs in (["save-and-reopen"],["unknown"],["read-note"]):
            driver["proof_item_refs"]=refs
            self.refresh()
            self.assertTrue(self.prove(),refs)

    def test_independent_source_and_enclosing_binding(self):
        del self.source["items"]["read-note"]
        self.refresh()
        self.assertTrue(self.prove())
        for name in ("required_harnesses","completion_commands","expected_artifacts","required_capability_refs"):
            self.setUp()
            binding=self.read["test_binding"]
            if name=="required_harnesses":
                binding[name]=[]
            else:
                binding[name].append("extra")
            self.assertTrue(self.prove(),name)

    def test_missing_and_unresolved_case_references(self):
        for cases in ([],["unknown"],["case:journey"],["case:journey","case:journey"]):
            self.approval["test_case_refs"]=self.receipt["test_case_refs"]=cases
            self.assertTrue(self.prove(),cases)

    def test_stale_approval_cannot_be_reissued_by_a_builder(self):
        for reviewer in ("writer-A","writer-B","author"," "):
            self.approval["reviewer_session_ref"]=reviewer
            self.assertTrue(self.prove(),reviewer)

    def test_legacy_receipt_display_is_separate_from_pass_credit(self):
        for field in ("check_execution","test_run_id","adapter_id","test_kind","target_ref","started_at_utc",
                      "ended_at_utc","status","passed_count","failed_count","error_count","skipped_count",
                      "log_artifact_refs","failure_refs","schema_version","containerized_host"):
            del self.receipt[field]
        self.assertEqual(self.receipt_issues(),[])
        result=V.PRACTICES.project_statuses(self.source,[("read",self.receipt)])
        for row in (result["units"]["read"][0],result["features"]["notes"][0],result["summary"][0]):
            self.assertIsNone(row["status"])
            self.assertEqual(row["historical_result"],"pass")
            self.assertFalse(row["terminal"])
        self.assertTrue(self.prove())

    def test_blocked_receipt_keeps_its_run_status_with_an_exception(self):
        self.make_exception()
        self.complete_read(sequence=24)
        blocked = self.blocked_run()

        def decision():
            return V.project_bound_exception(SCHEMA,list(self.requests.values()),self.source,"read",self.builds,
                                             [(self.receipt,self.approval),(blocked,None)])
        result=decision()
        self.assertIsNotNone(result)
        views=result["views"]
        for projection in (views["units"]["read"],views["features"]["notes"],views["summary"]):
            self.assertEqual(sum(row["status"]=="passed" for row in projection),1)
            row,=[r for r in projection if r["status"]=="blocked"]
            self.assertEqual(row["item_ref"],"read-note")
            self.assertEqual(row["completion_disposition"],"completed_with_approved_verification_exception")
            self.assertFalse(row["terminal"])
        for key in list(blocked["not_run_binding"]):
            was=blocked["not_run_binding"][key]
            blocked["not_run_binding"][key]="unrelated"
            self.assertIsNone(decision())
            blocked["not_run_binding"][key]=was
        blocked["passed_count"]=1
        self.assertIsNone(decision())

    def record_run(self, receipt):
        records = self.builds["read"].setdefault("executed_receipt_hashes", {})
        records[receipt["test_run_id"]] = V.PRACTICES.digest(receipt)

    def test_retained_executor_records_are_independent_of_published_runs(self):
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        self.assertEqual(self.prove(), [])
        for receipt in (prior, self.receipt):
            for field, value in (("log_artifact_refs", ["log:other"]), ("test_run_id", "other"),
                                 ("evidence_refs", [*receipt["evidence_refs"], "sha256:" + "f" * 64])):
                was = receipt[field]
                receipt[field] = value
                self.assertTrue(self.prove(), field)
                receipt[field] = was
        prior.update(started_at_utc=self.receipt["started_at_utc"], ended_at_utc=self.receipt["ended_at_utc"])
        self.record_run(prior)
        self.assertTrue(self.prove())

    def test_a_missing_final_or_baseline_digest_is_not_an_accepted_run(self):
        records = self.builds["read"].get("executed_receipt_hashes", {})
        for key in list(records):
            value = records.pop(key)
            self.assertTrue(self.prove(), key)
            records[key] = value
        self.builds["read"]["executed_receipt_hashes"] = []
        self.assertTrue(self.prove())

    def test_lower_counts_and_disagreement_with_retained_evidence_are_rejected(self):
        base = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        base["handoff"]["evidence_refs"] = ["log:different"]
        self.record_run(base)
        self.assertTrue(self.prove())

    def rebind(self):
        entry = self.source["items"][self.approval["item_ref"]]["binding"]
        inputs = self.approval["execution_inputs"]
        identity = V.PRACTICES.digest({"binding": entry, "execution_inputs": inputs})
        self.approval.update(binding_sha256=V.PRACTICES.digest(entry), accepted_check_sha256=identity)
        self.receipt["check_execution"].update(accepted_check_sha256=identity, execution_inputs=deepcopy(inputs),
                                                accepted_check_ref=self.approval["accepted_check_ref"],
                                                prior_receipt_refs=self.approval["prior_receipt_refs"][:])
        self.record_run(self.receipt)
        for ref in self.approval["prior_receipt_refs"]:
            self.record_run(self.builds["read"]["prior_runs"][ref]["receipt"])
            self.builds["read"]["prior_runs"][ref].update(accepted_check_ref=self.approval["accepted_check_ref"],
                                                          accepted_check_sha256=identity)
        self.refresh()

    def next_prior(self, name, sequence):
        runs = self.builds["read"]["prior_runs"]
        record = runs[name] = deepcopy(runs["receipt:base-journey"])
        record["sequence"] = sequence
        record["receipt"].update(receipt_id=name, test_run_id="run:" + name,
                                 started_at_utc="2025-12-31T23:59:59Z", ended_at_utc="2026-01-01T00:00:00Z")
        record["receipt"]["handoff"]["receipt"] = name
        return record

    def test_exact_prior_failure_before_change(self):
        for field, value in (("sequence", 8), ("sequence", 5), ("failure_reason", "something else"),
                             ("accepted_check_sha256", "0" * 64), ("kind", "broken_copy"),
                             ("acceptance_item_ref", "save-note"), ("check_id", "unrelated"),
                             ("accepted_check_ref", "earlier"), ("worknode_ref", None),
                             ("receipt.test_case_refs", []), ("receipt.failed_count", 0),
                             ("receipt.target_ref", "wrong baseline"), ("receipt.evidence_refs", []),
                             ("receipt.failure_refs", []), ("receipt.receipt_id", "elsewhere"),
                             ("receipt.test_run_id", self.receipt["test_run_id"])):
            with self.subTest(field=field, value=value):
                self.setUp()
                record = self.builds["read"]["prior_runs"]["receipt:base-journey"]
                for part in field.split(".")[:-1]:
                    record = record[part]
                record[field.split(".")[-1]] = value
                self.assertTrue(self.prove())
        self.setUp()
        del self.approval["worknode_ref"]
        self.assertTrue(self.prove())

    def test_unchanged_and_deliberately_broken_before_build(self):
        entry = self.source["items"]["save-and-reopen"]["binding"]
        entry.update(loop_kind="stays", broken_copy="Swap two saved notes.")
        del entry["fails_on_base_because"]
        record = self.builds["read"]["prior_runs"]["receipt:base-journey"]
        negative = self.next_prior("receipt:broken", 7)
        negative.update(kind="broken_copy", broken_target_ref="broken:copy", failure_reason=entry["broken_copy"])
        negative["receipt"]["target_ref"] = "broken:copy"
        del record["failure_reason"]
        record["receipt"].update(status="passed", result="pass", failed_count=0, passed_count=2, failure_refs=[],
                                 evidence_refs=["log:journey", "log:export"])
        record["receipt"]["handoff"]["evidence_refs"] = ["log:journey", "log:export"]
        self.rebind()
        self.assertTrue(self.prove())
        self.approval["prior_receipt_refs"].append("receipt:broken")
        self.rebind()
        self.assertEqual(self.prove(), [])
        for field, value in (("sequence", 8), ("sequence", 6), ("kind", "unchanged"),
                             ("broken_target_ref", "baseline-1"), ("failure_reason", "timeout")):
            original = negative[field]
            negative[field] = value
            self.assertTrue(self.prove(), field)
            negative[field] = original
        for field in ("expected_artifacts", "evidence_refs"):
            prior = record["receipt"]
            prior[field] = ["log:journey"]
            if field == "evidence_refs":
                prior["handoff"][field] = prior[field]
            self.record_run(prior)
            self.assertTrue(self.prove(), field)
            prior[field] = ["log:journey", "log:export"]
            prior["handoff"]["evidence_refs"] = prior["evidence_refs"]
        self.record_run(record["receipt"])
        record["receipt"]["passed_count"] = 1
        self.assertTrue(self.prove())

    def test_reaccept_changed_helper_during_build(self):
        old = deepcopy(self.approval)
        self.approval.update(prior_acceptance=old, replaces_ref=old["accepted_check_ref"],
                             accepted_check_ref="approval:revision", accepted_sequence=16,
                             reviewer_session_ref="reviewer-new", prior_receipt_refs=["receipt:revision"])
        self.approval["execution_inputs"]["helper_refs"][0]["sha256"] = "a" * 64
        self.builds["read"]["final_sequence"] = 18
        evidence = self.next_prior("receipt:revision", 17)
        self.rebind()
        self.assertEqual(self.prove(), [])
        for target, key, value in ((old, "accepted_sequence", 15), (old, "reviewer_session_ref", "writer-A"),
                                   (old, "prior_receipt_refs", []), (old, "accepted_check_sha256", "a" * 64),
                                   (self.approval, "reviewer_session_ref", "writer-B"),
                                   (self.approval, "accepted_sequence", 20),
                                   (self.approval, "replaces_ref", "unrelated"),
                                   (self.approval, "prior_acceptance", None), (evidence, "sequence", 16)):
            was = target[key]
            target[key] = value
            self.assertTrue(self.prove(), key)
            target[key] = was
        evidence["receipt"].update(started_at_utc="2025-12-31T22:00:00Z", ended_at_utc="2025-12-31T22:01:00Z")
        self.record_run(evidence["receipt"])
        self.assertTrue(self.prove())
        evidence["receipt"].update(started_at_utc="2025-12-31T23:59:59Z", ended_at_utc="2026-01-01T00:00:00Z")
        self.record_run(evidence["receipt"])
        self.assertEqual(self.prove(), [])
        del self.approval["prior_acceptance"]
        self.assertTrue(self.prove())

    def test_one_override_may_cover_several_exact_items(self):
        override = self.make_exception()
        keys = ("worknode_ref", "source_plan_unit_ids", "acceptance_item_ref", "surface", "capability_ref",
                "not_run_ref")
        read = {k: override.pop(k) for k in keys}
        store = dict(read, worknode_ref="store", source_plan_unit_ids=self.source["units"]["store"]["source_plan_unit_ids"],
                     acceptance_item_ref="save-note", surface="notes put", capability_ref="capability:save",
                     not_run_ref="record:store")
        self.source["items"]["save-note"]["binding"] = dict(
            self.source["items"]["read-note"]["binding"], check_id="check:save-note", surface=store["surface"],
            approved_item_ref="pack:save-v3/save-note", acceptance_item_ref="save-note",
            blocker_ref=store["capability_ref"], not_run_ref=store["not_run_ref"])
        override["scope_entries"] = [read, store]
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.assertEqual(self.prove(), [])
        override["scope_entries"] = [read]
        self.assertTrue(self.check_batch())
        override["scope_entries"] = [read, read, store]
        self.assertTrue(self.check_batch())

    def test_ordinary_journey_needs_no_sibling_join_and_precedes_unit_completion(self):
        self.only_read()
        self.assertEqual(self.prove(), [])
        self.complete_read(21)
        self.assertEqual(self.prove(), [])
        self.complete_read(19)
        self.assertTrue(self.prove())

    def only_read(self):
        for group in ("units", "criteria", "binding_profiles"):
            del self.source[group]["store"]
        del self.source["items"]["save-note"]
        self.source["units"]["read"]["ordering"].update(depends_on=[], required_before_completion=[])
        self.source["items"]["save-and-reopen"]["binding"]["journey"]["sibling_request_refs"] = []
        self.receipt["check_execution"]["joined_outputs"] = []
        del self.receipt["check_execution"]["review_round_ref"]
        self.rebind()

    def first_driver(self):
        self.only_read()
        ref = "save-and-reopen"
        self.source["features"]["notes"]["journey_item_ref"] = None
        del self.source["items"][ref]["binding"]["journey"]
        driver = {"kind": "driver_unit", "command": "notes --local", "proof_item_refs": [ref, "read-note"]}
        self.source["units"]["read"]["unit_stage_card"]["driver"] = driver
        build = self.builds["read"]
        proof = build["driver_proof"]
        proof.update(sequence=20, build_ref="read-v4", first_build=True, item_refs=["read-note", ref],
                     receipt_refs={ref: self.receipt["receipt_id"], "read-note": "receipt:show"})
        build["no_prior_build"] = {"ref": "absence:1", "baseline_ref": "baseline-1", "sequence": 6}
        del build["prior_runs"]
        for obj in (self.receipt["check_execution"], self.approval):
            obj.update(no_prior_build_ref="absence:1", driver_proof_ref=None, prior_receipt_refs=[])
        self.rebind()
        other = "read-note"
        binding = self.source["items"][other]["binding"]
        approval = deepcopy(self.approval)
        identity = V.PRACTICES.digest({"binding": binding, "execution_inputs": approval["execution_inputs"]})
        common = dict(accepted_check_ref="approval:show", accepted_check_sha256=identity)
        tests = dict(test_case_refs=["case:show"], generated_test_ids=["test:show"])
        approval.update(common, **tests, item_ref=other, binding_sha256=V.PRACTICES.digest(binding))
        peer = deepcopy(self.receipt)
        peer.update(tests, receipt_id="receipt:show", test_run_id="run:show", passed_count=1,
                    verification_command="check notes-show", evidence_refs=["log:show"],
                    expected_artifacts=["log:show"], log_artifact_refs=["log:show"])
        peer["handoff"].update(receipt="receipt:show", evidence_refs=["log:show"])
        observed = dict(observation_id="check:read-note", test_id="test:show", surface="notes show",
                        completion_command="check notes-show", required_artifact="log:show", evidence_refs=["log:show"])
        peer["check_execution"].update(common, check_id="check:read-note", acceptance_item_ref=other,
                                       observations=[observed])
        self.record_run(peer)
        build["driver_runs"] = {"receipt:show": dict(receipt=peer, acceptance=approval)}
        self.driver_events = {"read": {proof["proof_ref"]: deepcopy(proof)}}
        return build, proof

    def test_recorded_first_build_only_replaces_prior_run_for_driver_proof(self):
        build, proof = self.first_driver()
        ref = "save-and-reopen"
        self.assertEqual(self.prove(), [])
        self.complete_read(21)
        for field, value in (("build_ref", "stale"), ("first_build", False), ("passed", False), ("sequence", 19),
                             ("sequence", 22), ("item_refs", ["read-note"]), ("receipt_refs", {ref: "older"}),
                             ("receipt_refs", {ref: self.receipt["receipt_id"]}),
                             ("receipt_refs", {ref: self.receipt["receipt_id"], "read-note": " "}),
                             ("receipt_refs", dict.fromkeys(proof["item_refs"], self.receipt["receipt_id"]))):
            original = proof[field]
            proof[field] = value
            self.driver_events["read"][proof["proof_ref"]] = deepcopy(proof)
            self.assertTrue(self.prove(), field)
            proof[field] = original
            self.driver_events["read"][proof["proof_ref"]] = deepcopy(proof)
        build["no_prior_build"]["sequence"] = 15
        self.assertTrue(self.prove())

    def test_first_driver_proof_can_follow_an_earlier_item_and_revised_helper(self):
        build, proof = self.first_driver()
        proof["sequence"] = 22
        self.assertTrue(self.prove())
        self.driver_events["read"][proof["proof_ref"]]["sequence"] = 22
        self.assertEqual(self.prove(), [])
        self.complete_read(23)
        self.assertEqual(self.prove(), [])
        old = deepcopy(self.approval)
        self.approval.update(prior_acceptance=old, replaces_ref=old["accepted_check_ref"],
                             accepted_check_ref="approval:revision", accepted_sequence=16,
                             reviewer_session_ref="reviewer-new")
        self.approval["execution_inputs"]["helper_refs"][0]["sha256"] = "c" * 64
        build["final_sequence"] = 19
        self.rebind()
        self.assertEqual(self.prove(), [])
        old["no_prior_build_ref"] = "absence:unrelated"
        self.assertTrue(self.prove())

    def test_first_driver_proof_uses_the_coordinator_event_not_a_build_clock(self):
        build, proof = self.first_driver()
        events = self.driver_events
        key = proof["proof_ref"]
        for wrong in (None, {}, {"other": events["read"]}, {"read": {"stale": deepcopy(proof)}},
                      {"read": {key: dict(proof, sequence=20.0)}}, {"read": {key: dict(proof, passed=1)}}):
            self.driver_events = wrong
            self.assertTrue(self.prove(), wrong)
        self.driver_events = events
        proof["sequence"] = 999
        build["evidence_through_sequence"] = 1000
        self.assertTrue(self.prove())
        proof["sequence"] = 20
        self.assertEqual(self.prove(), [])
        proof["receipt_refs"]["read-note"] = "unobserved"
        self.assertTrue(self.prove())
        self.complete_read(23)
        self.assertTrue(self.prove())

    def with_save_exception(self, include_read=False):
        original = self.source["items"]["read-note"]["binding"]
        consent = self.make_exception()
        read = self.blocked_run()
        if not include_read:
            self.source["items"]["read-note"]["binding"] = original
            del self.source["testing_policy_overrides"]["exception:read"]
        name = "save-note"
        old = self.source["items"][name]["binding"]
        binding = {k: old[k] for k in ("check_id", "surface", "acceptance_item_ref", "approved_item_ref")}
        binding.update(testing_policy_override_ref="exception:save", not_run_ref="record:save",
                       blocker_ref="capability:save")
        self.source["items"][name]["binding"] = binding
        self.source["testing_policy_overrides"]["exception:save"] = dict(
            consent, worknode_ref="store", source_plan_unit_ids=["notes-store"], acceptance_item_ref=name,
            surface=binding["surface"], capability_ref=binding["blocker_ref"], not_run_ref=binding["not_run_ref"])
        self.complete_read(24)
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        save = deepcopy(read)
        save.update(receipt_id="blocked:save", test_run_id="no-save", target_ref=self.builds["store"]["target_ref"],
                    verification_command=binding["surface"], evidence_refs=["record:save"])
        save["handoff"].update(plan_unit_refs=["notes-store"], receipt="blocked:save", evidence_refs=["record:save"])
        save["not_run_binding"].update(worknode_ref="store", acceptance_item_ref=name, check_id=binding["check_id"],
                                       not_run_ref="record:save", blocker_ref=binding["blocker_ref"])
        self.builds["store"]["executed_receipt_hashes"] = {"no-save": V.PRACTICES.digest(save)}
        self.assertEqual(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", save), [])
        return save, read

    def aggregate(self, unit, blocked, replay=True):
        runs = [(row, None) for row in blocked]
        if replay:
            runs.append((self.receipt, self.approval))
        return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, unit, self.builds, runs,
                                         driver_events=self.driver_events)

    def test_exception_on_sibling_joins_independent_feature_replay(self):
        save, _ = self.with_save_exception()
        self.assertEqual(self.prove(), [])
        partial = self.aggregate("store", [save], replay=False)
        self.assertIsNone(partial["completion"]["features"]["notes"])
        self.assertIsNone(partial["completion"]["summary"])
        result = self.aggregate("store", [save])
        self.assertIsNotNone(result)
        outcome = result["disposition"]
        self.assertEqual(result["completion"], {"units": {"store": outcome}, "features": {"notes": outcome},
                                                "summary": outcome})
        self.assertEqual(result["proven"], ["save-and-reopen"])
        self.assertEqual(result["not_run"], {"save-note": "exception:save"})
        self.assertEqual([row["status"] for row in result["views"]["units"]["store"]], ["blocked"])
        self.assertEqual([row["status"] for row in result["views"]["units"]["read"]], ["passed"])
        self.assertEqual(result["views"]["features"]["notes"], result["views"]["summary"])
        self.assertFalse(result["views"]["units"]["store"][0]["terminal"])
        self.assertNotIn("completion_disposition", result["views"]["units"]["read"][0])

    def test_missing_sibling_exception_withholds_feature_and_summary(self):
        save, read = self.with_save_exception(include_read=True)
        self.assertIsNone(self.aggregate("read", [read]))
        result = self.aggregate("store", [save])
        self.assertEqual(result["completion"]["units"], {"store": result["disposition"]})
        self.assertIsNone(result["completion"]["features"]["notes"])
        self.assertIsNone(result["completion"]["summary"])
        for unit in ("store", "read"):
            joined = self.aggregate(unit, [save, read])
            self.assertIsNotNone(joined)
            self.assertEqual(set(joined["completion"]["units"]), {"read", "store"})
            self.assertEqual(joined["completion"]["summary"], result["disposition"])
            self.assertEqual(len(joined["views"]["summary"]), 3)

    def test_sibling_receipts_require_assigned_owner_and_current_review(self):
        save, read = self.with_save_exception(include_read=True)
        self.assertIsNotNone(self.aggregate("store", [save, read]))
        self.assertIsNone(self.aggregate("store", [save, read, save]))
        self.assertIsNone(self.aggregate("store", [read]))
        for target, key, bad in ((save["not_run_binding"], "worknode_ref", "read"),
                                 (save["handoff"], "plan_unit_refs", ["notes-read"]),
                                 (save, "target_ref", self.builds["read"]["target_ref"]),
                                 (save, "passed_count", 1)):
            old = target[key]
            target[key] = bad
            self.builds["store"]["executed_receipt_hashes"]["no-save"] = V.PRACTICES.digest(save)
            self.assertIsNone(self.aggregate("read", [read, save]))
            target[key] = old
        self.builds["store"]["executed_receipt_hashes"]["no-save"] = V.PRACTICES.digest(save)
        self.assertIsNotNone(self.aggregate("read", [read, save]))
        self.receipt["check_execution"]["review_round_ref"] = "round:stale"
        self.record_run(self.receipt)
        self.assertTrue(self.prove())
        partial = self.aggregate("store", [save, read])
        self.assertEqual(set(partial["completion"]["units"]), {"read", "store"})
        self.assertEqual(partial["proven"], [])
        self.assertIsNone(partial["completion"]["features"]["notes"])
        self.assertIsNone(partial["completion"]["summary"])
        self.assertEqual(partial["rejected_replays"][0]["item_ref"], "save-and-reopen")

    def separate_features(self):
        self.source["features"]["storage"] = {"journey_item_ref": None}
        self.source["units"]["store"]["unit_stage_card"].update(feature_ref="storage")
        self.source["units"]["store"]["feature_folder"]["path"] = "features/storage"
        self.source["items"]["save-and-reopen"]["binding"]["journey"]["sibling_request_refs"] = []
        self.receipt["check_execution"]["joined_outputs"] = []
        del self.receipt["check_execution"]["review_round_ref"]
        self.rebind()

    def test_independent_feature_keeps_its_own_exception_and_replay_requirements(self):
        save, read = self.with_save_exception(include_read=True)
        self.separate_features()
        self.assertEqual(self.prove(), [])
        self.assertIsNone(self.aggregate("read", [read]))
        self.source["units"]["read"]["ordering"].update(depends_on=[], required_before_completion=[])
        self.source["units"]["store"]["ordering"]["unblocks"] = []
        self.refresh()
        self.assertEqual(self.prove(), [])
        storage = self.aggregate("store", [save], replay=False)
        outcome = storage["disposition"]
        self.assertEqual(storage["completion"]["features"], {"notes": None, "storage": outcome})
        self.assertIsNone(storage["completion"]["summary"])
        notes = self.aggregate("read", [read])
        self.assertEqual(notes["completion"]["features"], {"notes": outcome, "storage": None})
        self.assertIsNone(notes["completion"]["summary"])
        combined = self.aggregate("read", [save, read])
        self.assertEqual(combined["completion"]["summary"], outcome)
        self.assertEqual([r["item_ref"] for r in combined["views"]["features"]["storage"]], ["save-note"])
        self.assertEqual(len(combined["views"]["features"]["notes"]), 2)
        self.assertIsNone(self.aggregate("read", [save, read], replay=False))

    def test_sibling_exceptions_check_each_record_and_avoid_counting_twice(self):
        save, read = self.with_save_exception(include_read=True)
        self.assertIsNotNone(self.aggregate("store", [read, save]))
        records = self.builds["store"]["executed_receipt_hashes"]
        records["no-save"] = V.PRACTICES.digest(read)
        self.assertIsNone(self.aggregate("read", [read, save]))
        save.update(test_run_id=read["test_run_id"])
        records[save["test_run_id"]] = V.PRACTICES.digest(save)
        self.assertIsNone(self.aggregate("read", [read, save]))
        save.update(test_run_id="no-save")
        records.clear()
        records["no-save"] = V.PRACTICES.digest(save)
        self.source["testing_policy_overrides"]["exception:save"]["approved_by_user"] = False
        self.assertIsNone(self.aggregate("read", [read, save]))

    def test_unit_exception_cannot_finish_a_feature_without_its_replay(self):
        self.make_exception()
        self.complete_read(18)
        projection = V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source,
                                               "read", self.builds, [(self.blocked_run(), None)])
        self.assertEqual(projection["disposition"], "completed_with_approved_verification_exception")
        self.assertIsNone(projection["completion"]["features"]["notes"])
        self.assertIsNone(projection["completion"]["summary"])
        self.assertEqual(self.disposition()["completion"]["summary"], projection["disposition"])

    def three_units(self):
        units = self.source["units"]
        middle = deepcopy(units["store"])
        units["middle"] = middle
        middle.update(source_plan_unit_ids=["notes-middle"], source_acceptance_unit_ids=["middle-note"])
        middle["unit_stage_card"].update(worknode_ref="middle", feature_map_entry_ref="map:middle",
                                          rule_fixture_refs=[])
        middle["ordering"].update(depends_on=["store"])
        units["read"]["ordering"].update(depends_on=["middle"], required_before_completion=[])
        units["store"]["ordering"].update(unblocks=["middle"])
        self.source["criteria"]["middle"] = {"middle-note": {"item_refs": ["middle-note"]}}
        self.source["binding_profiles"]["middle"] = deepcopy(self.source["binding_profiles"]["store"])
        extra = deepcopy(self.source["items"]["save-note"])
        extra.update(worknode_ref="middle", test_cases={"test:middle": "case:middle"})
        extra["binding"].update(check_id="check:middle", acceptance_item_ref="middle-note",
                                 approved_item_ref="pack:save-v3/middle-note", test_id="test:middle")
        self.source["items"]["middle-note"] = extra
        binding = self.source["items"]["save-and-reopen"]["binding"]
        binding["journey"]["sibling_request_refs"].append("middle")
        self.builds["store"]["completion"]["sequence"] = 11
        build = self.builds["middle"] = deepcopy(self.builds["store"])
        build.update(started_sequence=12, final_sequence=13, build_ref="middle-v1", target_ref="middle-v1",
                     output_ref="middle-output", builder_sessions=["writer-C"])
        completion = build["completion"]
        completion.update(worknode_ref="middle", receipt_ref="complete:middle", build_ref=build["build_ref"],
                          output_ref=build["output_ref"], sequence=14)
        self.receipt["check_execution"]["joined_outputs"].append({
            "worknode_ref": "middle", "completion_receipt_ref": completion["receipt_ref"],
            "build_ref": build["build_ref"], "output_ref": build["output_ref"]})
        self.rebind()
        return middle, build

    def test_transitive_sibling_order_has_no_redundant_edge(self):
        middle, build = self.three_units()
        self.assertEqual(self.prove(), [])
        build["started_sequence"] = 11
        self.assertTrue(self.prove())
        build["started_sequence"] = 12
        middle["ordering"]["depends_on"] = []
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_partial_or_invalid_completion_is_never_an_ordering_event(self):
        build = self.builds["read"]
        build.update(completion=None)
        self.assertEqual(self.prove(), [])
        build["status"] = "completed"
        self.assertTrue(self.prove())

    def test_criterion_lineage_can_name_a_rule_or_an_open_deferral(self):
        self.source["units"]["store"]["source_acceptance_unit_ids"].append("check-scope")
        mapping = {"rule_refs": ["rule:scope"]}
        self.source["criteria"]["store"]["check-scope"] = mapping
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        mapping["rule_refs"] = ["unknown"]
        self.assertTrue(self.check_batch())
        self.source["criteria"]["store"]["check-scope"] = {"deferral_ref": "wait:criterion"}
        self.assertTrue(self.check_batch())
        self.store.update(status="blocked", blocker_refs=["wait:criterion"])
        self.assertTrue(self.check_batch())
        self.source["criteria"]["store"]["check-scope"]["deferral_ref"] = "dac-criterion"
        self.store["blocker_refs"] = ["dac-criterion"]
        self.assertEqual(self.check_batch(), [])
        self.assertTrue(self.prove())

    def test_every_dependency_obeys_phase_order(self):
        middle, _ = self.three_units()
        for phase in ("gui_shell", "promotion"):
            middle["ordering"]["build_phase"] = phase
            self.refresh()
            self.assertTrue(self.check_batch(), phase)

    def test_forward_ordering_cannot_hide_unknown_cycle_or_reverse_phase(self):
        for field in ("unblocks", "required_after_start", "required_after_completion"):
            for ref in ("store", "read", "absent"):
                with self.subTest(field=field, ref=ref):
                    self.source["units"]["read"]["ordering"][field] = [ref]
                    self.refresh()
                    self.assertTrue(self.check_batch())
                    self.source["units"]["read"]["ordering"][field] = []

    def test_driver_dependency_can_be_transitive_but_must_precede_start(self):
        self.three_units()
        units = self.source["units"]
        units["store"]["unit_stage_card"]["driver"] = {
            "kind": "driver_unit", "command": "notes --local", "proof_item_refs": ["save-note"]}
        units["read"]["unit_stage_card"]["driver"] = {
            "kind": "prerequisite", "command": "notes --local", "driver_request_ref": "store"}
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        units["read"]["ordering"].update(depends_on=[], required_before_completion=["middle"])
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_drivers_reject_impossible_acceptance_before_execution(self):
        unit = self.source["units"]["read"]
        for driver in ({"kind": "unreachable", "decision_ref": "unavailable"},
                       {"kind": "driver_unit", "command": "new", "proof_item_refs": ["read-note"]},
                       {"kind": "driver_unit", "command": "new", "proof_item_refs": ["read-note", "save-and-reopen"]}):
            unit["unit_stage_card"]["driver"] = driver
            self.refresh()
            self.assertTrue(self.check_batch(), driver)

    def test_intake_with_open_blocker_is_not_pending(self):
        self.read.update(status="intake_pending", blocker_refs=["capability:unavailable"])
        self.assertTrue(self.check_batch())
        self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read))

    def test_override_scope_checks_every_item(self):
        override = self.make_exception()
        fields = ("worknode_ref", "source_plan_unit_ids", "acceptance_item_ref", "surface", "capability_ref",
                  "not_run_ref")
        row = {k: override.pop(k) for k in fields}
        override["scope_entries"] = [row]
        self.assertEqual(self.check_batch(), [])
        for wrong in ({"surface": " "}, {"source_plan_unit_ids": []}, {"worknode_ref": "other"},
                      {"source_plan_unit_ids": ["notes-read", "notes-read"]}, {}):
            extra = dict(row, acceptance_item_ref="unknown")
            extra.update(wrong)
            override["scope_entries"] = [row, extra]
            self.assertTrue(self.check_batch(), wrong)
        override["scope_entries"] = [row, extra, extra]
        self.assertTrue(self.check_batch())

    def test_fixture_reuses_oracles_and_collapses_shared_commands_and_artifacts(self):
        profile = self.source["binding_profiles"]["read"]
        profile["reused_test_ids"].append("test:show")
        entries = self.source["items"]
        for field in ("completion_command", "required_artifact"):
            entries["read-note"]["binding"][field] = entries["save-and-reopen"]["binding"][field]
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.assertIn("test:show", self.read["test_binding"]["reused_test_ids"])
        self.assertNotIn("test:show", self.read["test_binding"]["generated_test_ids"])

    def test_standalone_request_schema_preserves_exclusive_loops_and_clean_ids(self):
        for loop, field in (("changes", "broken_copy"), ("stays", "fails_on_base_because")):
            entry = next(row for row in self.entries if row["loop_kind"] == loop)
            entry[field] = "extra"
            self.assertTrue(V.VERIFY.validate_schema(entry, SCHEMA["$defs"]["check_entry"], SCHEMA))
            del entry[field]
        for key in ("generated_test_ids", "reused_test_ids"):
            test_ids = self.read["test_binding"][key]
            for bad in (" ", test_ids[0]):
                test_ids.append(bad)
                self.assertTrue(V.VERIFY.validate_schema(self.read, SCHEMA["$defs"]["worknode_request"], SCHEMA))
                test_ids.pop()
        for path in (" features/notes", "features/notes ", "features/notes\n"):
            self.assertTrue(V.VERIFY.validate_schema(path, SCHEMA["$defs"]["project_relative_path"], SCHEMA))

    def approved_non_execution(self):
        self.make_exception()
        name = "save-and-reopen"
        reference = "exception:journey"
        item = self.source["items"][name]
        old = item["binding"]
        item["binding"] = {key: old[key] for key in ("check_id", "acceptance_item_ref", "approved_item_ref",
                                                       "surface", "journey")}
        item["binding"].update(testing_policy_override_ref=reference, blocker_ref="capability:journey",
                               not_run_ref="record:no-journey")
        overrides = self.source["testing_policy_overrides"]
        overrides[reference] = dict(overrides["exception:read"], acceptance_item_ref=name, surface=old["surface"],
                                    capability_ref="capability:journey", not_run_ref="record:no-journey")
        self.refresh()
        self.complete_read(24)
        first = self.blocked_run()
        second = deepcopy(first)
        second.update(receipt_id="blocked:journey", test_run_id="not-run:journey", evidence_refs=["record:no-journey"])
        second["handoff"].update(receipt="blocked:journey", evidence_refs=second["evidence_refs"])
        second["not_run_binding"].update(acceptance_item_ref=name, check_id=old["check_id"],
                                          blocker_ref="capability:journey", not_run_ref="record:no-journey")
        return [first, second]

    def project_unexecuted(self, records):
        for row in records:
            self.record_run(row)
        return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "read",
                                         self.builds, [(row, None) for row in records])

    def test_waivers_do_not_supersede_execution_order_or_sibling_approval(self):
        records = self.approved_non_execution()
        result = self.project_unexecuted(records)
        self.assertEqual(result["proven"], [])
        self.assertEqual(result["completion"]["summary"], "completed_with_approved_verification_exception")
        self.store["status"] = "rejected"
        self.assertIsNone(self.project_unexecuted(records))
        self.store["status"] = "accepted_by_executor"
        self.builds["store"]["completion"]["sequence"] = 16
        self.assertIsNone(self.project_unexecuted(records))
        del self.builds["store"]
        self.assertIsNone(self.project_unexecuted(records))

    def test_blocked_receipts_must_be_zero_count_handoffs(self):
        records = self.approved_non_execution()
        for field in ("error_count", "skipped_count", "failed_count", "passed_count", "failure_refs"):
            invalid = deepcopy(records)
            invalid[1][field] = ["failure:1"] if field == "failure_refs" else 1
            self.assertTrue(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", invalid[1]), field)
            self.assertIsNone(self.project_unexecuted(invalid), field)
        for field, wrong in (("row_id", "H-001"), ("schema_payload", ["worknode_request"]),
                             ("plan_unit_refs", ["other-unit"])):
            invalid = deepcopy(records)
            invalid[0]["handoff"][field] = wrong
            self.assertIsNone(self.project_unexecuted(invalid), field)

    def test_replay_requires_current_outputs_before_round_start(self):
        review = self.builds["read"]["feature_review"]
        for start in (10, 16):
            review["started_sequence"] = start
            self.assertTrue(self.prove())
        self.source["units"]["read"]["ordering"]["depends_on"] = []
        self.source["units"]["store"]["ordering"]["unblocks"] = []
        self.refresh()
        review["started_sequence"] = 17
        self.assertEqual(self.prove(), [])
        self.builds["store"]["completion"]["sequence"] = 17
        self.assertTrue(self.prove())

    def ordinary_parallel_run(self):
        self.source["units"]["read"]["ordering"]["depends_on"] = []
        self.source["units"]["store"]["ordering"]["unblocks"] = []
        self.source["features"]["notes"]["journey_item_ref"] = "read-note"
        entries = self.source["items"]
        entries["read-note"]["binding"]["journey"] = entries["save-and-reopen"]["binding"].pop("journey")
        run = self.receipt["check_execution"]
        run["joined_outputs"] = []
        del run["review_round_ref"]
        self.builds["store"]["completion"]["sequence"] = 23
        self.rebind()

    def test_parallel_owner_proves_ordinary_item_before_sibling(self):
        self.ordinary_parallel_run()
        self.assertEqual(self.prove(), [])
        self.complete_read(22)
        self.assertTrue(self.prove())
        self.complete_read(24)
        self.assertEqual(self.prove(), [])
        self.builds["read"]["status"] = "final"
        del self.builds["read"]["completion"]
        del self.builds["store"]
        self.assertEqual(self.prove(), [])

    def test_proof_identities_must_be_trimmed_before_comparison(self):
        for where, field, value in (("approval", "reviewer_session_ref", "writer-A "),
                                     ("approval", "reviewer_session_ref", " author"),
                                     ("execution", "session_ref", "writer-B "),
                                     ("receipt", "receipt_id", "run:5 ")):
            self.setUp()
            target = {"approval": self.approval, "execution": self.receipt["check_execution"], "receipt": self.receipt}
            target[where][field] = value
            self.receipt["handoff"]["receipt"] = self.receipt["receipt_id"]
            self.builds["read"]["feature_review"]["verifier_session_ref"] = self.receipt["check_execution"]["session_ref"]
            self.record_run(self.receipt)
            self.assertTrue(self.prove(), where)

    def test_bound_automation_and_retained_policy(self):
        self.ordinary_parallel_run()
        profile = self.source["binding_profiles"]["read"]
        unit = self.source["units"]["read"]
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        for requirement in ("visual_evidence_required", "browser_session_required", "emulator_required"):
            profile[requirement] = True
            self.refresh()
            self.assertTrue(self.prove(), requirement)
            profile[requirement] = False
        profile.update(visual_evidence_required=True, browser_session_required=True, emulator_required=True)
        unit["unit_stage_card"]["recording_recipe_ref"] = "recording:notes"
        for obj in (self.receipt, self.approval, prior):
            obj["automation_surface"] = "mixed"
        for obj in (self.receipt, prior):
            obj["visual_evidence_refs"] = ["image:notes"]
        self.rebind()
        self.assertTrue(self.prove())
        self.receipt["handoff"]["evidence_refs"].append("image:notes")
        self.rebind()
        self.assertTrue(self.prove())
        prior["handoff"]["evidence_refs"].append("image:notes")
        self.rebind()
        self.assertTrue(self.prove())
        self.film_runs()
        self.assertEqual(self.prove(), [])
        self.receipt["check_execution"]["session_ref"] = "writer-B"
        self.record_run(self.receipt)
        self.assertTrue(self.prove())
        self.receipt["check_execution"]["session_ref"] = "verifier"
        self.record_run(self.receipt)
        for receipt in (self.receipt, prior):
            for field, wrong in (("flake_policy", "not_applicable"), ("test_gap_policy", "allow_with_disposition"),
                                 ("plan_unit_refs", ["wrong-unit"])):
                target = receipt["handoff"] if field == "plan_unit_refs" else receipt
                saved = target[field]
                target[field] = wrong
                self.record_run(receipt)
                self.assertTrue(self.prove(), field)
                target[field] = saved
                self.record_run(receipt)

    def test_receipt_cannot_borrow_an_unrelated_test_from_the_request(self):
        for kind, other in (("generated_test_ids", "test:show"), ("reused_test_ids", "oracle:read")):
            self.setUp()
            prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
            for obj in (self.approval, self.receipt, prior):
                obj[kind].append(other)
            self.rebind()
            self.assertTrue(self.prove(), other)

    def test_standalone_receipt_hygiene(self):
        def invalid(record):
            return V.VERIFY.validate_schema(record, SCHEMA["$defs"]["test_run_receipt"], SCHEMA)

        blocked = self.blocked_run()
        blocked["allowed_action_ids"] = []
        self.assertTrue(invalid(blocked))
        for kind in ("generated_test_ids", "reused_test_ids"):
            record = deepcopy(self.receipt)
            record[kind] = ["same", "same"]
            self.assertTrue(invalid(record), kind)
        run = self.receipt["check_execution"]
        run["no_prior_build_ref"] = "absence:1"
        self.assertTrue(invalid(self.receipt))
        del run["no_prior_build_ref"]
        legacy = deepcopy(self.receipt)
        for field in ("check_execution", "test_run_id", "adapter_id", "test_kind", "target_ref", "started_at_utc",
                      "ended_at_utc", "status", "passed_count", "failed_count", "error_count", "skipped_count",
                      "log_artifact_refs", "failure_refs", "schema_version", "containerized_host"):
            del legacy[field]
        self.assertEqual(invalid(legacy), [])
        legacy["receipt_id"] = ""
        self.assertTrue(invalid(legacy))

    def test_integer_is_not_automation_consent(self):
        for obj in (self.read["test_binding"], self.source["binding_profiles"]["read"], self.receipt):
            obj["manual_only_acceptance_not_allowed"] = 1
            if obj is self.receipt:
                self.record_run(self.receipt)
            self.assertTrue(self.prove())
            obj["manual_only_acceptance_not_allowed"] = True

    def test_forward_relations_are_backed_by_executable_order(self):
        store = self.source["units"]["store"]["ordering"]
        read = self.source["units"]["read"]["ordering"]
        read["depends_on"] = []
        for key in ("unblocks", "required_after_start"):
            store.update(unblocks=[], required_after_start=[])
            store[key] = ["read"]
            self.refresh()
            self.assertTrue(self.check_batch(), key)
            self.assertTrue(self.prove(), key)
            read["required_before_start"] = ["store"]
            self.refresh()
            self.assertEqual(self.prove(), [])
            self.builds["store"]["completion"]["sequence"] = 16
            self.assertTrue(self.prove(), key)
            self.builds["store"]["completion"]["sequence"] = 12
            read["required_before_start"] = []
        store.update(unblocks=[], required_after_start=[], required_after_completion=["read"])
        self.refresh()
        self.assertEqual(self.prove(), [])
        read["required_before_completion"] = []
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_forward_mirror_can_use_a_real_transitive_path(self):
        self.three_units()
        self.source["units"]["store"]["ordering"]["unblocks"].append("read")
        self.refresh()
        self.assertEqual(self.prove(), [])
        self.builds["store"]["completion"]["sequence"] = 12
        self.assertTrue(self.prove())

    def test_scoped_requests_need_their_objective_surface_and_routing_sources(self):
        for field, invalid in (("objective", " "), ("implementation_surfaces", []),
                               ("implementation_surfaces", [" "])):
            self.setUp()
            self.read[field] = invalid
            self.assertTrue(self.check_batch(), field)
        self.setUp()
        self.read["model_routing"]["source_plan_unit_ids"] = ["notes-store"]
        self.assertTrue(self.check_batch())

    def test_mixed_deferral_keeps_live_criteria_and_validators(self):
        unit = self.source["units"]["read"]
        unit["source_acceptance_unit_ids"].append("future")
        self.source["criteria"]["read"]["future"] = {"deferral_ref": "dac-future"}
        self.refresh()
        self.read.update(status="blocked", blocker_refs=["dac-future"])
        self.assertEqual(self.check_batch(), [])
        for key in ("acceptance_criteria", "validator_candidates"):
            for altered in ([], ["unrelated"]):
                self.read[key] = altered
                self.assertTrue(self.check_batch(), key)
                self.read[key] = list(unit[key])
        self.read["blocker_refs"].append("dac-copy")
        self.assertTrue(self.check_batch())

    def test_unregistered_deferrals_and_empty_secondary_references_are_refused(self):
        for ref in ("dac-unregistered", "dac-", "dac-x\n", "DAC-x", " ", " cap"):
            self.setUp()
            self.read.update(status="blocked", blocker_refs=[ref])
            self.assertTrue(self.check_batch(), ref)
        for key in ("required_capability_refs", "required_harnesses"):
            self.setUp()
            self.source["binding_profiles"]["read"][key] = [" "]
            self.refresh()
            self.assertTrue(self.check_batch(), key)
        self.setUp()
        self.source["units"]["read"]["source_acceptance_unit_ids"][0] = "  "
        mapping = self.source["criteria"]["read"]
        mapping["  "] = mapping.pop("read-note")
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_rule_fixture_is_the_only_proof_for_a_rule_only_unit(self):
        del self.source["items"]["save-note"]
        self.source["criteria"]["store"]["save-note"] = {"rule_refs": ["rule:scope"]}
        self.source["binding_profiles"]["store"].update(completion_commands=["check scope"],
                                                           expected_artifacts=["log:scope"])
        self.refresh()
        self.assertEqual(self.store["test_binding"]["check_entries"], [])
        self.assertEqual(self.check_batch(), [])
        for field in ("completion_commands", "expected_artifacts", "generated_test_ids"):
            self.refresh()
            self.store["test_binding"][field] = []
            self.assertTrue(self.check_batch(), field)
        self.source["units"]["store"]["unit_stage_card"]["rule_fixture_refs"] = []
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_mixed_surface_unit_enforces_only_the_approved_observations(self):
        unit = self.source["units"]["read"]
        unit["unit_stage_card"]["recording_recipe_ref"] = "recording:sample"
        profile = self.source["binding_profiles"]["read"]
        profile.update(browser_session_required=True, visual_evidence_required=True)
        profile["required_harnesses"].append("browser")
        sample = self.source["items"]["read-note"]["binding"]
        flags = ["browser_session_required", "visual_evidence_required"]
        sample.update(surface="browser", action="Open the sample through the notes screen.", requirements=flags)
        self.refresh()
        self.assertEqual(self.prove(), [])
        self.read["test_binding"]["browser_session_required"] = False
        self.assertTrue(self.check_batch())
        self.refresh()
        self.assertTrue(V.PRACTICES.receipt_binding_errors(self.receipt, self.read, entry=sample))
        browser = dict(self.receipt, automation_surface="browser", visual_evidence_refs=["image:sample"])
        self.assertEqual(V.PRACTICES.receipt_binding_errors(browser, self.read, entry=sample), [])
        extra = self.source["items"]["save-and-reopen"]["binding"]["additional_observations"][0]
        extra["requirements"] = ["visual_evidence_required"]
        self.rebind()
        self.assertTrue(self.prove())
        profile["visual_evidence_required"] = False
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_mandatory_receipt_references_are_trimmed(self):
        for field in ("expected_artifacts", "test_case_refs", "evidence_refs", "visual_evidence_refs"):
            self.setUp()
            self.receipt[field].append("  ")
            self.assertTrue(self.receipt_issues(), field)
        self.setUp()
        self.receipt["test_strategy_ref"] = " "
        self.assertTrue(self.receipt_issues())

    def test_approved_split_journey_does_not_delay_its_unit(self):
        read, journey = self.approved_non_execution()
        result = self.project_unexecuted([read])
        self.assertEqual(result["completion"]["units"], {"read": result["disposition"]})
        self.assertIsNone(result["completion"]["features"]["notes"])
        self.assertIsNone(result["completion"]["summary"])
        self.assertEqual(result["views"]["units"]["read"][0]["completion_scope"], "unit")
        full = self.project_unexecuted([read, journey])
        self.assertEqual(full["completion"]["summary"], result["disposition"])

    def test_exception_only_on_split_journey_leaves_ordinary_owner_unchanged(self):
        original = deepcopy(self.source["items"]["read-note"])
        _, journey = self.approved_non_execution()
        self.source["items"]["read-note"] = original
        del self.source["testing_policy_overrides"]["exception:read"]
        self.refresh()
        self.assertIsNone(self.project_unexecuted([]))
        result = self.project_unexecuted([journey])
        self.assertEqual(result["completion"]["units"], {})
        self.assertEqual(result["completion"]["features"]["notes"], result["disposition"])
        self.assertEqual(result["completion"]["summary"], result["disposition"])
        row, = result["views"]["summary"]
        self.assertEqual((row["status"], row["terminal"], row["completion_scope"]), ("blocked", False, "feature"))

    def test_unaffected_merged_journey_counts_through_ordinary_completion(self):
        save, _ = self.with_save_exception()
        self.separate_features()
        result = self.aggregate("store", [save], replay=False)
        self.assertEqual(result["completion"]["features"], {"storage": result["disposition"]})
        self.assertEqual(result["completion"]["summary"], result["disposition"])
        del self.builds["read"]["completion"]
        self.assertIsNone(self.aggregate("store", [save], replay=False)["completion"]["summary"])

    def test_indirect_dependent_waits_for_prerequisite_evidence(self):
        self.three_units()
        save, read = self.with_save_exception(include_read=True)
        self.assertIsNone(self.aggregate("read", [read]))
        self.assertIsNotNone(self.aggregate("read", [save, read]))
        extra = deepcopy(self.source["items"]["middle-note"])
        extra.update(worknode_ref="store", test_cases={"test:extra": "case:extra"})
        extra["binding"].update(check_id="check:extra", acceptance_item_ref="extra",
                                approved_item_ref="pack:save-v3/extra", test_id="test:extra")
        self.source["items"]["extra"] = extra
        self.source["criteria"]["store"]["save-note"]["item_refs"].append("extra")
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.assertIsNone(self.aggregate("read", [save, read]))

    def test_completion_edge_cannot_authorize_start_or_driver(self):
        units = self.source["units"]
        order = units["read"]["ordering"]
        order.update(dependency_type="blocks_completion", required_before_completion=[])
        earlier = units["store"]["ordering"]
        for claim in ("unblocks", "required_after_start"):
            earlier.update(unblocks=[], required_after_start=[])
            earlier[claim] = ["read"]
            self.refresh()
            self.assertTrue(self.check_batch(), claim)
        earlier.update(required_after_start=[], required_after_completion=["read"])
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.assertEqual(V.PRACTICES.before_start(self.read), set())
        self.assertEqual(V.PRACTICES.ordered_after(self.read), {"store"})
        self.first_store_dependency()
        self.assertTrue(self.check_batch())
        order["required_before_start"] = ["store"]
        self.refresh()
        self.assertEqual(self.check_batch(), [])

    def test_request_scope_and_dependencies_match_the_frozen_assignment(self):
        self.assertEqual(self.prove(), [])
        for field, changed in (("objective", "Ship a different command."),
                               ("implementation_surfaces", ["another CLI"]),
                               ("dependency_refs", ["read"]), ("dependency_refs", ["absent-node"])):
            old = self.store[field]
            self.source["units"]["store"][field] = deepcopy(old)
            self.store[field] = changed
            self.assertTrue(self.check_batch(), field)
            self.assertTrue(self.prove(), field)
            self.store[field] = old
        self.source["units"]["read"]["dependency_refs"] = ["store", "external:approved"]
        self.refresh()
        self.assertEqual(self.read["dependency_refs"], ["store", "external:approved"])
        self.assertEqual(self.prove(), [])
        self.read["dependency_refs"].pop()
        self.assertTrue(self.check_batch())

    def test_driver_receipts_must_finish_before_any_dependent_attempt(self):
        run, _ = self.first_store_dependency()
        self.approval["accepted_sequence"] = 13
        self.builds["read"]["prior_runs"]["receipt:base-journey"]["sequence"] = 14
        owner = self.builds["store"]
        for start, end, valid in (("2025-12-31T23:59:50Z", "2025-12-31T23:59:55Z", True),
                                  ("2025-12-31T23:59:54Z", "2025-12-31T23:59:56Z", False),
                                  ("2026-01-01T00:00:06Z", "2026-01-01T00:00:08Z", False)):
            run.update(started_at_utc=start, ended_at_utc=end)
            owner["executed_receipt_hashes"]["run:save"] = V.PRACTICES.digest(run)
            with self.subTest(end=end):
                self.assertEqual(self.prove() == [], valid)

    def test_first_build_proof_requires_the_other_item_and_approval(self):
        build, _ = self.first_driver()
        self.assertEqual(self.prove(), [])
        row = build["driver_runs"]["receipt:show"]
        peer = row["receipt"]
        peer["check_execution"]["replay_sequence"] = 21
        self.record_run(peer)
        self.assertTrue(self.prove())
        peer["check_execution"]["replay_sequence"] = 20
        self.record_run(peer)
        approval = row["acceptance"]
        reviewer = approval["reviewer_session_ref"]
        approval["reviewer_session_ref"] = approval["writer_session_ref"]
        self.assertTrue(self.prove())
        approval["reviewer_session_ref"] = reviewer
        del build["executed_receipt_hashes"][peer["test_run_id"]]
        self.assertTrue(self.prove())
        self.record_run(peer)
        self.assertEqual(self.prove(), [])
        del build["driver_runs"]["receipt:show"]
        self.assertTrue(self.prove())

    def test_missing_stale_replay_digest_does_not_erase_retained_units(self):
        save, read = self.with_save_exception(include_read=True)
        self.builds["read"]["feature_review"]["round_ref"] = "round:2"
        del self.builds["read"]["executed_receipt_hashes"][self.receipt["test_run_id"]]
        partial = self.aggregate("store", [save, read])
        self.assertIsNotNone(partial)
        self.assertEqual(set(partial["completion"]["units"]), {"store", "read"})
        self.assertEqual(partial["proven"], [])
        self.assertIsNone(partial["completion"]["features"]["notes"])
        self.assertIsNone(partial["completion"]["summary"])
        self.assertEqual(partial["rejected_replays"][0]["item_ref"], "save-and-reopen")

    def test_screen_sibling_does_not_restrict_independent_cli_item(self):
        for blocked in (False, True):
            with self.subTest(blocked=blocked):
                self.setUp()
                self.ordinary_parallel_run()
                if blocked:
                    journey = self.source["items"]["read-note"]["binding"]["journey"]
                    self.make_exception()
                    self.source["items"]["read-note"]["binding"]["journey"] = journey
                self.source["units"]["read"]["unit_stage_card"]["recording_recipe_ref"] = "screen:journey"
                profile = self.source["binding_profiles"]["read"]
                profile.update(browser_session_required=True, visual_evidence_required=True)
                profile["required_harnesses"].append("browser")
                row = self.source["items"]["read-note"]["binding"]
                row["requirements"] = ["browser_session_required", "visual_evidence_required"]
                self.receipt["check_execution"]["session_ref"] = "writer-B"
                self.rebind()
                self.assertEqual(self.check_batch(), [])
                self.assertEqual(self.prove(), [])
                profile["visual_evidence_required"] = False
                self.refresh()
                self.assertTrue(self.check_batch())

    def test_current_handoff_references_are_distinct_and_trimmed(self):
        refs = self.receipt["handoff"]["evidence_refs"]
        for extra in (" ", "log:other ", refs[0]):
            with self.subTest(extra=extra):
                refs.append(extra)
                self.record_run(self.receipt)
                self.assertTrue(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", self.receipt))
                self.assertTrue(self.prove())
                refs.pop()

    def test_rule_only_and_reused_only_requests_keep_commands_and_artifacts(self):
        for reused in (False, True):
            with self.subTest(reused=reused):
                self.setUp()
                del self.source["items"]["save-note"]
                self.source["criteria"]["store"]["save-note"] = {"rule_refs": ["rule:scope"]}
                if reused:
                    card = self.source["units"]["store"]["unit_stage_card"]
                    card.update(rule_fixture_refs=[], reused_oracle_refs=["rule:scope"])
                profile = self.source["binding_profiles"]["store"]
                profile.update(completion_commands=["check scope"], expected_artifacts=["log:scope"])
                self.refresh()
                self.assertEqual(self.check_batch(), [])
                field = "reused_test_ids" if reused else "generated_test_ids"
                self.store["test_binding"][field] = ["test:unrelated"]
                self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.store))
                for key in ("completion_commands", "expected_artifacts"):
                    approved = profile[key]
                    profile[key] = []
                    self.refresh()
                    self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.store))
                    self.assertTrue(self.check_batch())
                    profile[key] = approved

    def test_mixed_deferral_cannot_clear_live_criteria_even_in_source(self):
        unit = self.source["units"]["read"]
        unit["source_acceptance_unit_ids"].append("future")
        self.source["criteria"]["read"]["future"] = {"deferral_ref": "dac-future"}
        for field in ("acceptance_criteria", "validator_candidates"):
            original = unit[field]
            for value in ([], [" "], ["padded "]):
                unit[field] = value
                self.refresh()
                self.read.update(status="blocked", blocker_refs=["dac-future"])
                self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read), field)
                self.assertTrue(self.check_batch(), field)
            unit[field] = original

    def test_nested_references_and_execution_digests_match_the_entire_string(self):
        self.store["dependency_refs"] = [" "]
        self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.store))
        execution = self.receipt["check_execution"]
        inputs = execution["execution_inputs"]
        for parent, key in ((inputs, "check_sha256"), (inputs, "harness_sha256"),
                            (inputs["helper_refs"][0], "sha256"), (execution, "accepted_check_sha256")):
            parent[key] += "\n"
            self.assertTrue(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", self.receipt), key)
            parent[key] = parent[key][:-1]
        self.receipt["handoff"]["plan_unit_refs"].append(" ")
        self.assertTrue(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", self.receipt))

    def test_incomplete_build_cannot_contribute_a_recorded_replay(self):
        save, _ = self.with_save_exception()
        self.builds["read"] = None
        self.assertFalse(V.PRACTICES.recorded_receipt(None, self.receipt))
        partial = self.aggregate("store", [save])
        self.assertIsNotNone(partial)
        self.assertEqual(set(partial["completion"]["units"]), {"store"})
        self.assertFalse(partial["completion"]["summary"])
        self.assertEqual(partial["proven"], [])
        self.assertEqual(len(partial["rejected_replays"]), 1)

    def test_failed_split_replay_preserves_run_identity_and_result_without_credit(self):
        save, _ = self.with_save_exception()
        self.receipt.update(status="failed", result="fail", passed_count=1, failed_count=1,
                            failure_refs=["failure:read"])
        self.record_run(self.receipt)
        partial = self.aggregate("store", [save])
        self.assertIsNotNone(partial)
        self.assertEqual(partial["proven"], [])
        self.assertIsNone(partial["completion"]["summary"])
        self.assertEqual(len(partial["rejected_replays"]), 1)
        row = partial["rejected_replays"][0]
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["test_run_id"], self.receipt["test_run_id"])
        self.assertEqual(row["receipt_id"], self.receipt["receipt_id"])


    def screen(self, family=0, observation=None):
        self.ordinary_parallel_run()
        return self.prepare_screen(family, observation)

    def prepare_screen(self, family=0, observation=None):
        profile = self.source["binding_profiles"]["read"]
        profile.update(browser_session_required=True, visual_evidence_required=True)
        profile["required_harnesses"].append("browser")
        self.source["units"]["read"]["unit_stage_card"]["recording_recipe_ref"] = "screen:notes"
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        for obj in (self.receipt, self.approval, prior):
            obj["automation_surface"] = "browser"
        if observation is not None:
            entry = self.source["items"][self.approval["item_ref"]]["binding"]
            [entry, *entry["additional_observations"]][observation]["requirements"] = ["visual_evidence_required"]
        self.rebind()
        return self.film_runs(family)

    def film_runs(self, family=0):
        build = self.builds["read"]
        approval = self.approval
        entry = self.source["items"][approval["item_ref"]]["binding"]
        rows = V.PRACTICES.observations(entry)
        visual = [o for o in rows if "visual_evidence_required" in o.get("requirements", [])]
        steps = []
        for obs in visual or rows:
            result = obs["expected_result"]
            steps.append(dict(observation_id=obs["observation_id"], view_refs=["notes", "reopened"],
                              action=entry["action"], result=result["result"] if isinstance(result, dict) else result,
                              second_look=entry["expected_result"]["second_look"]))
        recipe = dict(recipe_ref=self.read["unit_stage_card"]["recording_recipe_ref"], check_id=entry["check_id"],
                      accepted_sequence=approval["accepted_sequence"], accepted_check_ref=approval["accepted_check_ref"],
                      accepted_check_sha256=approval["accepted_check_sha256"], cadence_fps=60, steps=steps)
        approval["recording_recipe"] = recipe
        build["recipe_approvals"] = {approval["accepted_check_ref"]: V.PRACTICES.digest(recipe)}
        build.update(recordings={}, capture_bytes={}, capture_issues={})
        runs = [build["prior_runs"][k]["receipt"] for k in approval["prior_receipt_refs"]] + [self.receipt]
        for run in runs:
            if run["status"] == "failed":
                run["failed_count"] = len(steps)
            self.capture_run(run, recipe, family)
        return [build["recordings"][run["capture_ref"]] for run in runs]

    def capture_run(self, run, recipe, family):
        build = self.builds["read"]
        run_id = run["test_run_id"]
        bundle = json.loads(json.dumps(self.fixture["capture_template"]).replace("capture-template", run_id))
        session, raw, film = (bundle[k] for k in ("session", "raw", "artifact"))
        end = V.PRACTICES.utc(run["ended_at_utc"])

        def timestamp(seconds):
            return (end - timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")

        session.update(created_at_utc=timestamp(4), updated_at_utc=timestamp(0))
        raw["created_at_utc"] = film["created_at_utc"] = timestamp(0)
        for row in (session, film):
            row["lineage"]["project_id"] = None if family else self.source["project_ref"]
        for row in (session, film, raw, *bundle["segments"], *bundle["health"]):
            row["schema_id"] = V.CAPTURE_SCHEMAS[family]["$defs"][row["record_kind"]]["properties"]["schema_id"]["const"]
        aggregate = sha256()
        previous = None
        for index, (part, health) in enumerate(zip(bundle["segments"], bundle["health"])):
            data = f"synthetic segment {run_id}/{index}".encode()
            part.update(wall_start_utc=timestamp(4 - 2 * index), wall_end_utc=timestamp(2 - 2 * index),
                        created_at_utc=timestamp(2 - 2 * index), previous_segment_hash=previous,
                        byte_size=len(data), content_hash=sha256(data).hexdigest())
            previous = part["content_hash"]
            aggregate.update(data)
            health["created_at_utc"] = part["wall_end_utc"]
            build["capture_bytes"][part["segment_id"]] = data.hex()
        film["content_hash"] = raw["content_hash"] = aggregate.hexdigest()
        film["size_bytes"] = sum(part["byte_size"] for part in bundle["segments"])
        steps = []
        for index, step in enumerate(recipe["steps"]):
            first = 70 + index * 60
            steps.append(dict(observation_id=step["observation_id"], view_refs=step["view_refs"][:], action_frame=first,
                              result_frame=first+10, second_look_frame=first+20, action_performed=True,
                              result_met=run["status"] == "passed", second_look_met=True))
        assertion = "assertions:" + run_id
        assertions = json.dumps(dict(steps=steps, recipe_sha256=V.PRACTICES.digest(recipe),
                                     capture_session_id=session["capture_session_id"])).encode()
        build["capture_bytes"][assertion] = assertions.hex()
        sheets = []
        for index in range(2):
            ref = f"sheet:{run_id}:{index}"
            data = f"synthetic frames {run_id}/{index}".encode()
            build["capture_bytes"][ref] = data.hex()
            sheets.append(dict(first_frame=120*index, frame_count=120, ref=ref, sha256=sha256(data).hexdigest()))
        bundle["proof"] = dict(recipe_ref=recipe["recipe_ref"], recipe_sha256=V.PRACTICES.digest(recipe),
                               receipt_id=run["receipt_id"], test_run_id=run_id, target_ref=run["target_ref"],
                               session_ref=run.get("check_execution", {}).get("session_ref", "capture:" + run_id),
                               throwaway_profile=True, profile_ref="disposable:" + run_id, build_confirmed=True,
                               target_id=film["target"]["target_id"], raw_capture_id=raw["raw_capture_id"],
                               capture_session_id=session["capture_session_id"], assertion_ref=assertion,
                               assertion_sha256=sha256(assertions).hexdigest(), steps=steps, sheets=sheets)
        run["capture_ref"] = "capture:" + run_id
        run["visual_evidence_refs"] = [film["capture_artifact_id"], assertion, *[s["ref"] for s in sheets]]
        run["handoff"]["evidence_refs"] = run["evidence_refs"] + run["visual_evidence_refs"]
        build["recordings"][run["capture_ref"]] = bundle
        build["capture_issues"][run["capture_ref"]] = V.PRACTICES.digest(bundle)
        self.record_run(run)

    def test_both_recording_families_and_each_screen_observation(self):
        for family in (0, 1):
            for observation in (None, 0, 1):
                with self.subTest(family=family, observation=observation):
                    self.setUp()
                    self.screen(family, observation)
                    self.assertEqual(self.prove(), [])


    def test_capture_integrity_at_each_attempt_and_in_both_families(self):
        faults = [
            ("proof.recipe_ref", "different"),
            ("proof.recipe_sha256", "a"*64),
            ("proof.session_ref", "writer-B"),
            ("proof.target_ref", "wrong-build"),
            ("proof.test_run_id", "other-run"),
            ("proof.receipt_id", "other-receipt"),
            ("proof.build_confirmed", False),
            ("proof.throwaway_profile", False),
            ("proof.capture_session_id", "earlier"),
            ("proof.steps.1.view_refs", ["notes"]),
            ("proof.steps.1.action_performed", False),
            ("proof.steps.0.second_look_frame", 240),
            ("proof.steps.1.action_frame", 60),
            ("proof.sheets.1.first_frame", 119),
            ("proof.sheets.0.frame_count", 119),
            ("proof.sheets.1.sha256", "a"*64),
            ("proof.assertion_sha256", "b"*64),
            ("session.cadence_fps.requested", 30),
            ("session.cadence_fps.effective", 30),
            ("session.lineage.run_id", "another-run"),
            ("artifact.media_kind", "trace"),
            ("artifact.finalization_state", "partial_with_gaps"),
            ("raw.continuity_state", "gapped"),
            ("segments.1.previous_segment_hash", "0"*64),
            ("segments.0.monotonic_end_ns", 2999999999),
            ("segments.1.clock_calibration.valid_to_monotonic_ns", 4900000000),
            ("segments.0.frame_health.delivered_frames", 119),
            ("segments.1.wall_start_utc", "2025-12-31T23:59:59Z"),
            ("health.0.retained_evidence_degraded", True),
            ("health.1.effective_cadence_fps", 30),
            ("health.1.interval_end_monotonic_ns", 5000000001),
        ]
        for family in (0, 1):
            self.setUp()
            records = self.screen(family)
            build = self.builds["read"]
            self.assertEqual(self.prove(), [])
            for record in records:
                key = "capture:" + record["proof"]["test_run_id"]
                for path, wrong in faults:
                    with self.subTest(family=family, capture=key, fault=path):
                        target = record
                        *parents, field = path.split(".")
                        for part in parents:
                            target = target[int(part)] if isinstance(target, list) else target[part]
                        old = target[field]
                        self.assertNotEqual(old, wrong)
                        target[field] = wrong
                        build["capture_issues"][key] = V.PRACTICES.digest(record)
                        self.assertTrue(self.prove())
                        target[field] = old
                build["capture_issues"][key] = V.PRACTICES.digest(record)
                self.assertEqual(self.prove(), [])

    def test_issuance_and_retention_are_independent(self):
        before, final = self.screen()
        build = self.builds["read"]
        self.assertEqual(self.prove(), [])
        for key in ("capture_issues", "capture_bytes", "recipe_approvals", "recordings"):
            store = build[key]
            for ref in list(store):
                saved = store.pop(ref)
                self.assertTrue(self.prove(), ref)
                store[ref] = saved
        for record in (before, final):
            proof = record["proof"]
            proof["profile_ref"] = "replacement"
            self.assertTrue(self.prove())
            proof["profile_ref"] = "disposable:" + proof["test_run_id"]
            self.assertEqual(self.prove(), [])
        recipe = self.approval["recording_recipe"]
        recipe["steps"][0]["view_refs"].append("unaccepted")
        self.assertTrue(self.prove())

    def test_film_assertions_are_evaluated_even_when_retained(self):
        for i, key, value in ((1, "result_met", False), (1, "second_look_met", False), (0, "result_met", True)):
            self.setUp()
            records = self.screen(observation=0 if i else None)
            self.assertEqual(self.prove(), [])
            build = self.builds["read"]
            proof = records[i]["proof"]
            for step in proof["steps"]:
                step[key] = value
            data = json.dumps(dict(steps=proof["steps"], capture_session_id=proof["capture_session_id"],
                                   recipe_sha256=proof["recipe_sha256"])).encode()
            proof["assertion_sha256"] = sha256(data).hexdigest()
            build["capture_bytes"][proof["assertion_ref"]] = data.hex()
            build["capture_issues"]["capture:" + proof["test_run_id"]] = V.PRACTICES.digest(records[i])
            self.assertIn("assertion outcome", str(self.prove()))

    def test_stays_films_unchanged_broken_and_final(self):
        self.ordinary_parallel_run()
        entry = self.source["items"]["save-and-reopen"]["binding"]
        entry.update(loop_kind="stays", broken_copy="Drop the note on restart.")
        del entry["fails_on_base_because"]
        build = self.builds["read"]
        base = build["prior_runs"]["receipt:base-journey"]
        broken = self.next_prior("receipt:negative", 7)
        broken.update(kind="broken_copy", broken_target_ref="counterexample", failure_reason=entry["broken_copy"])
        broken["receipt"].update(target_ref="counterexample", started_at_utc="2025-12-31T23:59:58Z",
                                 ended_at_utc="2026-01-01T00:00:01Z")
        self.approval["prior_receipt_refs"].append("receipt:negative")
        del base["failure_reason"]
        base["receipt"].update(status="passed", result="pass", passed_count=2, failed_count=0, failure_refs=[],
                                evidence_refs=self.receipt["evidence_refs"][:])
        self.source["units"]["read"]["unit_stage_card"]["recording_recipe_ref"] = "recipe:reopen"
        self.source["binding_profiles"]["read"].update(visual_evidence_required=True)
        for obj in (self.receipt, self.approval, base["receipt"], broken["receipt"]):
            obj["automation_surface"] = "browser"
        self.rebind()
        self.film_runs()
        self.assertEqual(self.prove(), [])
        for row in (base["receipt"], broken["receipt"], self.receipt):
            ref = row.pop("capture_ref")
            self.record_run(row)
            self.assertTrue(self.prove())
            row["capture_ref"] = ref
            self.record_run(row)
            self.assertEqual(self.prove(), [])

    def test_actual_start_requires_the_structural_report_then_activation(self):
        expected = deepcopy(self.builds)
        for row in self.requests.values():
            row["status"] = "intake_pending"
        self.builds.clear()
        self.assertEqual(self.check_batch(), [])
        self.assertTrue(self.prove())
        self.refresh()
        self.builds.update(expected)
        pristine = deepcopy(expected)
        self.assertEqual(self.prove(), [])
        for key, value in (("status", "mixed"), ("plan_snapshot_ref", "expired"), ("event", "pending"),
                           ("event_sequence", 8), ("event_sequence", 1), ("activation_sequence", 0),
                           ("sequence", 1), ("intake_id", "other-report")):
            with self.subTest(key=key, value=value):
                for build in self.builds.values():
                    event = build["activation"]
                    target = event["report"] if key in ("status", "sequence") else event
                    target[key] = value
                self.assertTrue(self.prove())
                self.builds = deepcopy(pristine)
                self.assertEqual(self.prove(), [])

    def test_compile_cards_keep_execution_evidence_out_of_intake(self):
        contract = V.load_json(V.CONTRACT_PATH)
        self.assertEqual(V.practice_stage_errors(SCHEMA, contract), [])
        for stage, field, value in (
            ("executor_handoff_certification", "inputs", ["completed_siblings"]),
            ("executor_handoff_certification", "outputs", ["BuildStarted"]),
            ("executor_handoff_certification", "entry_gates", ["review passed"]),
            ("executor_handoff_certification", "exit_gates", ["driver proved"]),
            ("executor_handoff_certification", "evidence", ["journey_receipt"]),
            ("activation_transaction", "inputs", ["project_context_snapshot"]),
            ("activation_transaction", "outputs", ["activation_transition_receipts"]),
            ("activation_transaction", "entry_gates", ["provisioning current"]),
            ("activation_transaction", "evidence", ["executor_intake_report"]),
        ):
            changed = deepcopy(contract)
            row = next(r for r in changed["plan_compile_runtime"]["stage_cards"] if r["stage_id"] == stage)
            row[field] = value
            self.assertTrue(V.practice_stage_errors(SCHEMA, changed), (stage, field))
        cards = contract["plan_compile_runtime"]["stage_cards"]
        i = next(i for i, row in enumerate(cards) if row["stage_id"] == "activation_transaction")
        cards[i-1], cards[i] = cards[i], cards[i-1]
        self.assertTrue(V.practice_stage_errors(SCHEMA, contract))

    def test_utc_complete_string_and_submicrosecond_order(self):
        for key in ("started_at_utc", "ended_at_utc"):
            self.setUp()
            self.receipt[key] += "\n"
            self.assertEqual(V.VERIFY.validate_schema(self.receipt, SCHEMA["$defs"]["test_run_receipt"], SCHEMA), [])
            self.assertTrue(self.receipt_issues())
            self.record_run(self.receipt)
            self.assertTrue(self.prove())
        self.setUp()
        self.receipt.update(started_at_utc="2026-01-01T00:00:02.000000002Z", ended_at_utc="2026-01-01T00:00:02.000000001Z")
        self.assertTrue(self.receipt_issues())
        self.receipt["ended_at_utc"] = "2026-01-01T00:00:02.000000003Z"
        self.record_run(self.receipt)
        self.assertEqual(self.prove(), [])
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        for key in ("started_at_utc", "ended_at_utc"):
            old = prior[key]
            prior[key] += "\n"
            self.record_run(prior)
            self.assertTrue(self.prove())
            prior[key] = old
            self.record_run(prior)
            self.assertEqual(self.prove(), [])


    def test_one_change_on_second_valid_consent_scope(self):
        override = self.make_exception()
        first = {key: override.pop(key) for key in ("worknode_ref", "acceptance_item_ref", "surface", "not_run_ref",
                                                   "source_plan_unit_ids", "capability_ref")}
        second = dict(first, worknode_ref="store", acceptance_item_ref="save-note", surface="notes put",
                      not_run_ref="record:store", source_plan_unit_ids=["notes-store"], capability_ref="capability:save")
        self.source["items"]["save-note"]["binding"] = dict(self.source["items"]["read-note"]["binding"],
            check_id="check:save-note", approved_item_ref="pack:save-v3/save-note", acceptance_item_ref="save-note",
            surface=second["surface"], blocker_ref=second["capability_ref"], not_run_ref=second["not_run_ref"])
        override["scope_entries"] = [first, second]
        self.refresh()
        self.assertEqual(self.prove(), [])
        for key in second:
            for wrong in (first[key], ["notes-store", "notes-store"] if key == "source_plan_unit_ids" else second[key] + " "):
                with self.subTest(field=key, wrong=wrong):
                    override["scope_entries"] = [first, dict(second, **{key: wrong})]
                    self.refresh()
                    self.assertTrue(self.check_batch())
                    override["scope_entries"] = [first, second]
                    self.refresh()
                    self.assertEqual(self.prove(), [])
        override["scope_entries"].append(deepcopy(second))
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_driver_acceptance_ids_include_all_ancestors(self):
        build, _ = self.first_driver()
        build["final_sequence"] = 19
        peer = build["driver_runs"]["receipt:show"]
        for revision, receipt in ((self.approval, self.receipt), (peer["acceptance"], peer["receipt"])):
            old = deepcopy(revision)
            program = revision["execution_inputs"]
            program["helper_refs"][0]["sha256"] = "b" * 64
            binding = self.source["items"][revision["item_ref"]]["binding"]
            identity = V.PRACTICES.digest(dict(binding=binding, execution_inputs=program))
            revision.update(prior_acceptance=old, accepted_check_ref=old["accepted_check_ref"] + ":2",
                            replaces_ref=old["accepted_check_ref"], accepted_sequence=16, accepted_check_sha256=identity)
            receipt["check_execution"].update(accepted_check_ref=revision["accepted_check_ref"],
                                             accepted_check_sha256=identity, execution_inputs=deepcopy(program))
            self.record_run(receipt)
        self.assertEqual(self.prove(), [])
        revised = peer["acceptance"]
        for wrong in (self.approval["accepted_check_ref"], self.approval["replaces_ref"]):
            original = revised["replaces_ref"]
            revised["prior_acceptance"]["accepted_check_ref"] = revised["replaces_ref"] = wrong
            self.assertIn("approval identity collision", str(self.prove()))
            revised["prior_acceptance"]["accepted_check_ref"] = revised["replaces_ref"] = original
            self.assertEqual(self.prove(), [])

    def test_unreachable_is_never_a_driver_or_a_way_to_hide_a_journey(self):
        self.approved_non_execution()
        self.assertEqual(self.check_batch(), [])
        card = self.source["units"]["read"]["unit_stage_card"]
        card["driver"] = dict(kind="driver_unit", command="notes --local", proof_item_refs=["read-note"])
        self.refresh()
        self.assertTrue(self.check_batch())
        self.setUp()
        self.ordinary_parallel_run()
        journey = self.source["items"]["read-note"]["binding"]["journey"]
        self.make_exception()
        self.source["items"]["read-note"]["binding"]["journey"] = journey
        self.refresh()
        self.assertEqual(self.check_batch(), [])
        self.source["units"]["read"]["unit_stage_card"]["driver"] = dict(
            kind="driver_unit", command="notes --local", proof_item_refs=["save-and-reopen"])
        self.refresh()
        self.assertTrue(self.check_batch())

    def test_all_scoped_order_and_path_lists_reject_duplicates_and_padding(self):
        fields = ("depends_on", "unblocks", "required_before_start", "required_after_start",
                  "required_before_completion", "required_after_completion", "read_set", "write_set_candidates")
        for field in fields:
            owner = self.read if field in self.read else self.read["ordering"]
            old = owner[field]
            owner[field] = ["one", "two"]
            self.assertEqual(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read), [])
            for values in (["one", "one"], [" one"], ["one "], ["one\n"]):
                owner[field] = values
                self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read), (field, values))
            owner[field] = old

    def test_unrelated_blocker_leaves_live_proof_required(self):
        self.read.update(status="blocked", blocker_refs=["capability:read"])
        self.assertEqual(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read), [])
        self.read["unit_stage_card"].update(rule_fixture_refs=[], reused_oracle_refs=[])
        self.read["test_binding"].update(check_entries=[], generated_test_ids=[], reused_test_ids=[])
        self.assertTrue(V.validate_handoff_fixture(SCHEMA, "worknode_request", self.read))

    def test_transitive_order_final_edge_controls_start(self):
        for first in ("hard", "blocks_start", "ordering_only", "blocks_completion", "soft", "parallel_ok"):
            for last in ("hard", "blocks_start", "ordering_only", "blocks_completion", "soft", "parallel_ok"):
                self.setUp()
                middle, _ = self.three_units()
                middle["ordering"]["dependency_type"] = first
                self.source["units"]["read"]["ordering"]["dependency_type"] = last
                self.source["units"]["store"]["ordering"]["unblocks"] = ["read"]
                self.refresh()
                expected = first not in ("soft", "parallel_ok") and last in ("hard", "blocks_start")
                self.assertEqual(not self.check_batch(), expected, (first, last))
                self.source["units"]["store"]["ordering"]["unblocks"] = []
                self.source["units"]["store"]["unit_stage_card"]["driver"] = dict(
                    kind="driver_unit", command="notes --local", proof_item_refs=["save-note"])
                self.source["units"]["read"]["unit_stage_card"]["driver"] = dict(
                    kind="prerequisite", command="notes --local", driver_request_ref="store")
                self.refresh()
                self.assertEqual(not self.check_batch(), expected, (first, last))

    def test_retained_attempts_do_not_share_credit(self):
        save, read = self.with_save_exception(include_read=True)
        failed = deepcopy(self.receipt)
        failed.update(receipt_id="receipt:failed", test_run_id="run:failed", passed_count=1, failed_count=1,
                      failure_refs=["assertion:failed"], status="failed", result="fail")
        failed["handoff"]["receipt"] = failed["receipt_id"]
        failed["check_execution"]["replay_sequence"] = 20
        self.receipt["check_execution"]["replay_sequence"] = 21
        self.record_run(failed)
        self.record_run(self.receipt)
        for attempts in ((failed, self.receipt), (self.receipt, failed)):
            result = V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "store",
                self.builds, [(save, None), (read, None), *[(r, self.approval) for r in attempts]])
            self.assertEqual(set(result["completion"]["units"]), {"read", "store"})
            self.assertEqual(result["completion"]["summary"], result["disposition"])
            self.assertEqual(result["proven"], ["save-and-reopen"])
            self.assertEqual([row["test_run_id"] for row in result["rejected_replays"]], ["run:failed"])
            views = result["views"]
            for rows in (views["units"]["read"], views["features"]["notes"], views["summary"]):
                pairs = {r["test_run_id"]: (r["status"], r["proof_credit"]) for r in rows}
                self.assertEqual(len(pairs), len(rows))
                self.assertEqual(pairs["run:failed"], ("failed", False))
                self.assertEqual(pairs["run:5"], ("passed", True))
                self.assertEqual(sum(r["proof_credit"] for r in rows), 1)

    def test_attributable_replay_shape_fault_keeps_unit_evidence(self):
        save, read = self.with_save_exception(include_read=True)
        for field in ("accepted_check_sha256", "observations", "session_ref", "build_ref"):
            run = self.receipt["check_execution"]
            original = run.pop(field)
            self.record_run(self.receipt)
            self.assertTrue(self.receipt_issues())
            result = self.aggregate("store", [save, read])
            self.assertEqual(set(result["completion"]["units"]), {"read", "store"})
            self.assertIsNone(result["completion"]["features"]["notes"])
            self.assertIsNone(result["completion"]["summary"])
            self.assertEqual(result["proven"], [])
            self.assertEqual(len(result["rejected_replays"]), 1)
            self.assertEqual([r["status"] for r in result["views"]["summary"]], ["blocked", "blocked"])
            run[field] = original
            self.record_run(self.receipt)
            self.assertEqual(self.aggregate("store", [save, read])["proven"], ["save-and-reopen"])

    def test_unknown_misassigned_or_colliding_replays_are_refused(self):
        save, read = self.with_save_exception(include_read=True)
        for field, value in (("acceptance_item_ref", "read-note"), ("acceptance_item_ref", "save-note"),
                             ("acceptance_item_ref", "missing"), ("worknode_ref", "store"), ("worknode_ref", "missing"),
                             ("check_id", "check:read-note"), ("test_run_id", save["test_run_id"]),
                             ("receipt_id", read["receipt_id"]), ("test_run_id", read["receipt_id"])):
            with self.subTest(field=field, value=value):
                changed = deepcopy(self.receipt)
                target = changed if field in changed else changed["check_execution"]
                target[field] = value
                changed["handoff"]["receipt"] = changed["receipt_id"]
                original = deepcopy(self.builds["read"]["executed_receipt_hashes"])
                self.record_run(changed)
                runs = [(save, None), (read, None), (changed, self.approval)]
                self.assertIsNone(V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source,
                                                            "store", self.builds, runs))
                self.builds["read"]["executed_receipt_hashes"] = original
                self.assertEqual(self.aggregate("store", [save, read])["proven"], ["save-and-reopen"])


    def test_retention_and_status_are_separate_from_credit(self):
        for status in ("queued", "running", "passed", "failed", "skipped", "blocked", "cancelled", "inconclusive"):
            self.setUp()
            save, read = self.with_save_exception(include_read=True)
            row = self.receipt
            row.pop("result")
            row["status"] = status
            if status != "passed":
                row["passed_count"] = 0
            if status in ("queued", "running", "blocked"):
                row["ended_at_utc"] = None
            if status == "failed":
                row.update(failed_count=1, failure_refs=["failed:reopen"])
            if status == "skipped":
                row["skipped_count"] = 1
            if status == "blocked":
                row.update(blocked_reason_code="missing_driver", allowed_action_ids=["retry", "cancel"])
            if status == "cancelled":
                row.update(cleanup_receipt_ref="cancelled:retained")
            self.assertEqual(self.receipt_issues(), [])
            self.record_run(row)
            for retained in (True, False):
                if not retained:
                    del self.builds["read"]["executed_receipt_hashes"][row["test_run_id"]]
                with self.subTest(status=status, retained=retained):
                    result = self.aggregate("store", [save, read])
                    expected = retained and status == "passed"
                    self.assertEqual(result["proven"], ["save-and-reopen"] if expected else [])
                    self.assertEqual(len(result["rejected_replays"]), 0 if expected else 1)
                    self.assertEqual(set(result["completion"]["units"]), {"store", "read"})
                    self.assertEqual(result["completion"]["summary"] is not None, expected)
                    self.assertEqual(result["completion"]["features"]["notes"] is not None, expected)
                    views = result["views"]
                    for rows in (views["summary"], views["units"]["read"], views["features"]["notes"]):
                        seen = [(r["status"], r["terminal"], r["proof_credit"]) for r in rows
                                if r["test_run_id"] == row["test_run_id"]]
                        self.assertEqual(seen, [(status, row["ended_at_utc"] is not None, expected)] if retained else [])

    def test_distinct_retained_passes_do_not_count_twice(self):
        save, read = self.with_save_exception(include_read=True)
        later = deepcopy(self.receipt)
        later.update(test_run_id="run:later", receipt_id="receipt:later")
        later["handoff"]["receipt"] = later["receipt_id"]
        later["check_execution"]["replay_sequence"] = 21
        self.record_run(later)
        runs = [(read, None), (save, None), (later, self.approval), (self.receipt, self.approval)]
        def project():
            return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "store", self.builds, runs)
        result = project()
        passed = [r for r in result["views"]["summary"] if r["status"] == "passed"]
        self.assertEqual(len(passed), 2)
        self.assertEqual([r["test_run_id"] for r in passed if r["proof_credit"]], ["run:later"])
        self.assertEqual(result["proven"], ["save-and-reopen"])
        later["check_execution"]["replay_sequence"] = self.receipt["check_execution"]["replay_sequence"]
        self.record_run(later)
        self.assertIsNone(project())

    def test_authority_and_order_records_bind_the_same_graph(self):
        self.assertEqual(self.prove(), [])
        for location in ("report", "activation"):
            for key in ("intake_id", "workgraph_ref", "plan_snapshot_ref"):
                build = self.builds["read"]
                target = build["activation"]
                if location == "report":
                    target = target[location]
                before = target[key]
                target[key] = "unrelated"
                self.assertTrue(self.prove())
                target[key] = before
                self.assertEqual(self.prove(), [])
        self.assertEqual(V.validate_recorded_run(SCHEMA, self.requests, self.source, self.receipt, self.approval,
                                                 self.builds), [])
        self.read["objective"] = "unrelated"
        self.assertTrue(V.validate_recorded_run(SCHEMA, self.requests, self.source, self.receipt, self.approval,
                                               self.builds))

    def test_browser_capture_must_be_for_a_browser_and_retained_without_gaps(self):
        self.screen()
        self.assertEqual(self.prove(), [])
        build = self.builds["read"]
        prior = build["prior_runs"]["receipt:base-journey"]["receipt"]
        for obj in (self.receipt, self.approval, prior):
            obj["automation_surface"] = "desktop_gui"
        self.source["binding_profiles"]["read"]["browser_session_required"] = False
        self.rebind()
        self.assertIn("different automation surface", str(self.prove()))

    def test_each_scoped_consent_row_is_closed_and_unambiguous(self):
        self.with_save_exception(include_read=True)
        policy = self.source["testing_policy_overrides"]
        fields = ("worknode_ref", "source_plan_unit_ids", "acceptance_item_ref", "surface",
                  "capability_ref", "not_run_ref")
        agents = [self.source["items"][item]["binding"] for item in ("read-note", "save-note")]
        first, second = [policy[item["testing_policy_override_ref"]] for item in agents]
        rows = [{name: entry[name] for name in fields} for entry in (first, second)]
        for name in fields:
            del first[name]
        del policy[agents[1]["testing_policy_override_ref"]]
        agents[1]["testing_policy_override_ref"] = agents[0]["testing_policy_override_ref"]
        first["scope_entries"] = rows
        self.refresh()
        for order in (rows, list(reversed(rows))):
            first["scope_entries"] = order
            self.assertEqual(self.check_batch(), [])
            order[1]["unassigned_surface"] = "unapproved"
            self.assertTrue(self.check_batch())
            for entry in agents:
                unit = self.source["items"][entry["acceptance_item_ref"]]["worknode_ref"]
                self.assertFalse(V.PRACTICES.resolves_exception(self.source, self.requests[unit], entry))
            del order[1]["unassigned_surface"]
            self.assertEqual(self.check_batch(), [])

    def test_current_replay_requires_assignable_identities_even_when_unretained(self):
        for key in ("test_run_id", "receipt_id"):
            for invalid in (None, "", " ", " padded", False, [], {}):
                with self.subTest(key=key, invalid=invalid):
                    self.setUp()
                    save, read = self.with_save_exception(include_read=True)
                    self.assertEqual(self.aggregate("store", [save, read])["proven"], ["save-and-reopen"])
                    self.receipt[key] = invalid
                    self.assertIsNone(self.aggregate("store", [save, read]))

    def test_retained_status_is_a_snapshot_with_its_own_unit_and_feature(self):
        original = deepcopy(self.receipt)
        views = V.PRACTICES.project_statuses(self.source, [("read", self.receipt)])
        self.receipt["handoff"]["receipt"] = "edited-after-projection"
        for rows in (views["units"]["read"], views["features"]["notes"], views["summary"]):
            row, = rows
            self.assertEqual(row["worknode_ref"], "read")
            self.assertEqual(row["feature_ref"], "notes")
            self.assertEqual(row["receipt"], original)
            self.assertEqual(row["receipt_sha256"], V.PRACTICES.digest(original))
        self.assertEqual(views["units"]["store"], [])
        with self.assertRaises(ValueError):
            V.PRACTICES.project_statuses(self.source, [("store", original)])
        with self.assertRaises(ValueError):
            V.PRACTICES.project_statuses(self.source, [("read", dict(original, status="unknown"))])

    def test_intake_cannot_require_completed_work_and_execution_cannot_lose_a_gate(self):
        contract = V.load_json(V.CONTRACT_PATH)
        cards = contract["plan_compile_runtime"]["stage_cards"]
        intake = next(r for r in cards if r["stage_id"] == "executor_handoff_certification")
        self.assertEqual(V.practice_stage_errors(SCHEMA, contract), [])
        intake["algorithm"].append("Require completed builds before admission.")
        self.assertTrue(V.practice_stage_errors(SCHEMA, contract))
        intake["algorithm"].pop()
        rules = contract["testing_runtime"]["selection_rules"]
        gates = [line for line in rules if line.startswith("PNC-040 ")]
        self.assertEqual(len(gates), 3)
        for gate in gates:
            index = rules.index(gate)
            del rules[index]
            self.assertTrue(V.practice_stage_errors(SCHEMA, contract))
            rules.insert(index, gate)
            rules.append(gate)
            self.assertTrue(V.practice_stage_errors(SCHEMA, contract))
            rules.pop()
            label, duties = gate.split(". ", 1)
            parts = duties.split(", ")
            for i in range(len(parts)):
                rules[index] = label + ". " + ", ".join(parts[:i] + parts[i+1:])
                self.assertTrue(V.practice_stage_errors(SCHEMA, contract), (label, parts[i]))
            rules[index] = gate
        self.assertEqual(V.practice_stage_errors(SCHEMA, contract), [])

    def test_handoff_schema_descriptions_are_strings(self):
        pending = [SCHEMA]
        while pending:
            row = pending.pop()
            if isinstance(row, list):
                pending.extend(row)
            if isinstance(row, dict):
                if "description" in row:
                    self.assertIsInstance(row["description"], str)
                for name, value in row.items():
                    if name in ("properties", "$defs", "patternProperties", "dependentSchemas"):
                        pending.extend(value.values())
                    elif name not in ("enum", "examples", "const", "default"):
                        pending.append(value)

    def project_attempts(self, blocked, *attempts):
        runs = [(r, None) for r in blocked] + [(r, self.approval) for r in attempts]
        return V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source, "read",
                                         self.builds, runs, driver_events=self.driver_events)

    def retry(self, name, sequence):
        attempt = deepcopy(self.receipt)
        attempt.update(test_run_id="run:" + name, receipt_id="receipt:" + name)
        attempt["handoff"]["receipt"] = attempt["receipt_id"]
        attempt["check_execution"]["replay_sequence"] = sequence
        self.record_run(attempt)
        return attempt

    def test_retained_failure_precedes_success_for_single_and_split_journeys(self):
        for merged in (True, False):
            self.setUp()
            blocked = self.with_save_exception(include_read=True)
            if merged:
                self.separate_features()
            failure = self.retry("retained", 19)
            failure.update(status="failed", result="fail", failed_count=1, passed_count=1,
                           failure_refs=["failure:reopen"])
            self.record_run(failure)
            self.assertEqual(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", failure), [])
            self.assertEqual(self.prove(), [])
            for x, y in ((failure, self.receipt), (self.receipt, failure)):
                with self.subTest(merged=merged, first=x["test_run_id"]):
                    report = self.project_attempts(blocked, x, y)
                    self.assertIsNotNone(report)
                    self.assertEqual(report["proven"], ["save-and-reopen"])
                    self.assertEqual(report["completion"]["summary"], report["disposition"])
                    views = report["views"]
                    for rows in (views["units"]["read"], views["features"]["notes"], views["summary"]):
                        self.assertEqual({r["test_run_id"]: (r["status"], r["proof_credit"])
                                          for r in rows if r["item_ref"] == "save-and-reopen"},
                                         {"run:retained": ("failed", False), "run:5": ("passed", True)})

    def test_later_failed_attempt_withholds_credit_and_equal_sequences_are_ambiguous(self):
        blocked = self.with_save_exception(include_read=True)
        failure = self.retry("latest", 21)
        failure.update(status="failed", result="fail", failed_count=1, passed_count=1,
                       started_at_utc="2026-01-01T00:00:07Z", ended_at_utc="2026-01-01T00:00:08Z",
                       failure_refs=["failure:reopen"])
        for seq in (21, 20):
            failure["check_execution"]["replay_sequence"] = seq
            self.record_run(failure)
            self.assertEqual(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", failure), [])
            for x, y in ((failure, self.receipt), (self.receipt, failure)):
                with self.subTest(event=seq, first=x["test_run_id"]):
                    report = self.project_attempts(blocked, x, y)
                    if seq == 20:
                        self.assertIsNone(report)
                        continue
                    self.assertEqual(report["proven"], [])
                    self.assertEqual(set(report["completion"]["units"]), {"read", "store"})
                    self.assertIsNone(report["completion"]["features"]["notes"])
                    self.assertIsNone(report["completion"]["summary"])
                    self.assertFalse(any(r["proof_credit"] for r in report["views"]["summary"]))
        self.assertEqual(self.project_attempts(blocked, self.receipt)["proven"], ["save-and-reopen"])

    def test_missing_replay_evidence_cannot_promote_a_historical_pass(self):
        blocked = self.with_save_exception(include_read=True)
        for missing in ("session_ref", "replay_sequence", "retention"):
            for seq in (19, 21):
                run = self.retry("incomplete", seq)
                if missing == "retention":
                    del self.builds["read"]["executed_receipt_hashes"][run["test_run_id"]]
                else:
                    del run["check_execution"][missing]
                    self.record_run(run)
                for x, y in ((run, self.receipt), (self.receipt, run)):
                    with self.subTest(missing=missing, seq=seq, first=x["test_run_id"]):
                        report = self.project_attempts(blocked, x, y)
                        self.assertEqual(set(report["completion"]["units"]), {"read", "store"})
                        self.assertEqual(len(report["rejected_replays"]), 1)
                        self.assertNotIn(run["test_run_id"], {row["test_run_id"] for row in report["views"]["summary"]})
                        current = seq < 20 and missing != "replay_sequence"
                        self.assertEqual(report["proven"], ["save-and-reopen"] if current else [])
                        self.assertEqual(report["completion"]["summary"] is not None, current)

    def test_exception_receipt_cannot_borrow_prior_run_identifiers(self):
        blocked = self.with_save_exception(include_read=True)
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        self.assertEqual(self.project_attempts(blocked, self.receipt)["proven"], ["save-and-reopen"])
        for name in ("receipt_id", "test_run_id"):
            copy = deepcopy(blocked[0])
            copy[name] = prior[name]
            copy["handoff"]["receipt"] = copy["receipt_id"]
            self.builds["store"]["executed_receipt_hashes"][copy["test_run_id"]] = V.PRACTICES.digest(copy)
            self.assertEqual(V.validate_handoff_fixture(SCHEMA, "test_run_receipt", copy), [])
            with self.subTest(name=name):
                self.assertIsNone(self.project_attempts([copy, blocked[1]], self.receipt))

    def test_distinct_screen_attempts_can_share_only_the_same_immutable_baseline(self):
        blocked = self.with_save_exception(include_read=True)
        self.separate_features()
        self.prepare_screen()
        later = self.retry("second", 21)
        self.capture_run(later, self.approval["recording_recipe"], 0)
        records = self.builds["read"]["recordings"]
        latest = records[later["capture_ref"]]
        spec = latest["proof"]
        fresh = spec["profile_ref"]
        for collision in (False, True):
            spec["profile_ref"] = records[self.receipt["capture_ref"]]["proof"]["profile_ref"] if collision else fresh
            self.builds["read"]["capture_issues"][later["capture_ref"]] = V.PRACTICES.digest(latest)
            self.assertEqual(V.validate_bound_run(SCHEMA, list(self.requests.values()), self.source, later,
                                                   self.approval, self.builds), [])
            for x, y in ((self.receipt, later), (later, self.receipt)):
                with self.subTest(collision=collision, first=x["test_run_id"]):
                    result = self.project_attempts(blocked, x, y)
                    if collision:
                        self.assertIsNone(result)
                    else:
                        self.assertEqual([r["test_run_id"] for r in result["views"]["summary"]
                                          if r["proof_credit"]], ["run:second"])

    def test_mixed_surface_still_requires_the_selected_capture_family(self):
        for requirement, allowed in (("browser_session_required", "browser_page"),
                                     ("emulator_required", "android_emulator")):
            for target in ("browser_page", "android_emulator", "desktop_window", "frame_sequence"):
                with self.subTest(requirement=requirement, target=target):
                    self.setUp()
                    self.screen()
                    self.source["binding_profiles"]["read"]["browser_session_required"] = False
                    self.source["binding_profiles"]["read"][requirement] = True
                    old = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
                    for obj in (self.receipt, self.approval, old):
                        obj["automation_surface"] = "mixed"
                    sample = self.fixture["capture_template"]
                    for container, field in ((sample["session"], "requested_target"),
                                             (sample["session"], "effective_target"),
                                             (sample["artifact"], "target"), (sample["raw"], "target"),
                                             *((part, "target") for part in sample["segments"])):
                        container[field].update(target_family=target, device_id="android-7", window_id="desk",
                                                stream_id="feed")
                    self.rebind()
                    self.film_runs()
                    if allowed == target:
                        self.assertEqual(self.prove(), [])
                    else:
                        self.assertIn("automation surface", str(self.prove()))

    def test_recorded_baseline_failure_count_covers_failed_steps(self):
        self.screen()
        prior = self.builds["read"]["prior_runs"]["receipt:base-journey"]["receipt"]
        prior.update(passed_count=0, failed_count=2)
        self.record_run(prior)
        self.assertEqual(self.prove(), [])
        for passes in (0, 1):
            prior.update(passed_count=passes, failed_count=1)
            self.record_run(prior)
            with self.subTest(passes=passes):
                self.assertIn("assertion outcome", str(self.prove()))

    def test_recording_views_keep_the_recording_owner_exclusion(self):
        _, final = self.screen()
        self.assertEqual(self.prove(), [])
        context = V.evidence_context(SCHEMA, self.requests, self.source, self.builds, self.driver_events)
        for kind, original in (("recording_recipe", self.approval["recording_recipe"]),
                               ("capture_proof", final["proof"])):
            context.shape(original, kind)
            for view in ("protected_auth_login", "AuthBrowserSession:2", "auth_browser_session",
                         "auth-browser-session", "protected-auth"):
                with self.subTest(kind=kind, view=view):
                    record = deepcopy(original)
                    record["steps"][0]["view_refs"].append(view)
                    with self.assertRaises(ValueError):
                        context.shape(record, kind)

if __name__ == "__main__":
    unittest.main()
