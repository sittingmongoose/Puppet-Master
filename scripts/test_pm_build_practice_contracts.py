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
        self.store = self.requests.get("store")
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
        units["store"]["unit_stage_card"]["driver"] = {"kind": "driver_unit", "command": "notes --local", "proof_item_refs": ["save-note"]}
        self.refresh()
        self.builds["store"]["driver_proof"].update(sequence=11, build_ref="store-v3")
        self.assertTrue(self.prove())
        self.approval["accepted_sequence"] = 13
        self.assertTrue(self.prove())
        self.builds["read"]["prior_runs"]["receipt:base-journey"]["sequence"]=14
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
        record["receipt"].update(status="passed", result="pass", failed_count=0, passed_count=2, failure_refs=[])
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
        record["receipt"]["passed_count"] = 1
        self.assertTrue(self.prove())

    def test_reaccept_changed_helper_during_build(self):
        old = deepcopy(self.approval)
        self.approval.update(prior_acceptance=old, replaces_ref=old["accepted_check_ref"],
                             accepted_check_ref="approval:revision", accepted_sequence=16,
                             reviewer_session_ref="reviewer-new", prior_receipt_refs=["receipt:revision"])
        self.approval["execution_inputs"]["helper_refs"][0]["sha256"] = "a" * 64
        self.builds["read"]["final_sequence"] = 19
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

    def test_recorded_first_build_only_replaces_prior_run_for_driver_proof(self):
        self.only_read()
        ref = "save-and-reopen"
        self.source["features"]["notes"]["journey_item_ref"] = None
        del self.source["items"][ref]["binding"]["journey"]
        driver = {"kind": "driver_unit", "command": "notes --local", "proof_item_refs": [ref]}
        self.source["units"]["read"]["unit_stage_card"]["driver"] = driver
        build = self.builds["read"]
        proof = build["driver_proof"]
        proof.update(sequence=20, build_ref="read-v4", first_build=True, item_refs=[ref],
                     receipt_refs={ref: self.receipt["receipt_id"]})
        build["no_prior_build"] = {"ref": "absence:1", "baseline_ref": "baseline-1", "sequence": 6}
        del build["prior_runs"]
        for obj in (self.receipt["check_execution"], self.approval):
            obj.update(no_prior_build_ref="absence:1", driver_proof_ref=None, prior_receipt_refs=[])
        self.rebind()
        self.assertEqual(self.prove(), [])
        for field, value in (("build_ref", "stale"), ("first_build", False), ("passed", False), ("sequence", 21),
                             ("item_refs", ["read-note"]), ("receipt_refs", {ref: "older"})):
            original = proof[field]
            proof[field] = value
            self.assertTrue(self.prove(), field)
            proof[field] = original
        build["no_prior_build"]["sequence"] = 15
        self.assertTrue(self.prove())

    def test_unit_exception_cannot_finish_a_feature_without_its_replay(self):
        self.make_exception()
        self.complete_read(18)
        projection = V.project_bound_exception(SCHEMA, list(self.requests.values()), self.source,
                                               "read", self.builds, [(self.blocked_run(), None)])
        self.assertEqual(projection["disposition"], "completed_with_approved_verification_exception")
        self.assertIsNone(projection["completion"]["features"]["notes"])
        self.assertIsNone(projection["completion"]["summary"])
        self.assertEqual(self.disposition()["completion"]["summary"], projection["disposition"])

    def test_transitive_sibling_order_has_no_redundant_edge(self):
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
        self.assertEqual(self.check_batch(), [])
        self.assertTrue(self.prove())


if __name__ == "__main__":
    unittest.main()
