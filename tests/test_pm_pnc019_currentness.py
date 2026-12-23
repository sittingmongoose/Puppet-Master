from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pm_event_authority_closure_fixture as closure_fixture  # noqa: E402
import pm_pnc019_currentness as currentness  # noqa: E402
from pm_readiness_audit import (  # noqa: E402
    AUDIT_REL, SNAPSHOT_ENV, SNAPSHOT_REPO_ENV, SNAPSHOT_WALK_ENV,
)
from pm_shared_runs import SHARED_RUNS_DIR_ENV, landing_shares_runs_of  # noqa: E402
from pm_tree_reads import RAW_CAPTURE_LINK, changed_raw_captures, raw_capture_inputs  # noqa: E402


def load_script(module_name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


try:
    pm_plan_index = load_script("pm_plan_index_currentness_test", "scripts/pm-plan-index.py")
except ModuleNotFoundError as exc:
    if exc.name != "yaml":
        raise
    pm_plan_index = None

pm_readiness = load_script(
    "pm_implementation_readiness_currentness_test",
    "scripts/pm-implementation-readiness.py",
)
pm_harness = load_script(
    "pm_pnc019_certification_harness_currentness_test",
    "scripts/pm-pnc019-certification-harness.py",
)
pm_event_authority = load_script(
    "pm_event_authority_currentness_test",
    "scripts/pm-event-authority-currentness.py",
)


PRIOR_CONSUMER_GAP_PATHS = (
    "Plans/event_family_registry.json",
    "Plans/storage_recovery_contracts.schema.json",
    "Plans/UI_Command_Catalog.md",
    "Plans/Wiring_Matrix.production.json",
    "Plans/UI_Wiring_Rules.md",
)
CURRENTNESS_HELPER_PATH = "scripts/pm_pnc019_currentness.py"


class Pnc019CurrentnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.receipt = json.loads(
            pm_readiness.PNC019_CERTIFICATION_RECEIPT_PATH.read_text(encoding="utf-8")
        )
        cls.current_hashes = {
            path: currentness.sha256_file(ROOT / path)
            for path in currentness.REQUIRED_PNC019_SOURCE_HASH_PATHS
        }
        receipts = tempfile.TemporaryDirectory(dir=ROOT)
        cls.addClassCleanup(receipts.cleanup)
        cls.current_receipt = cls.written_receipt(Path(receipts.name) / "current.json", cls.current_hashes)
        cls.receipts_without = {
            absent: cls.written_receipt(
                Path(receipts.name) / f"without_{index}.json",
                {path: sha for path, sha in cls.current_hashes.items() if path != absent},
            )
            for index, absent in enumerate(PRIOR_CONSUMER_GAP_PATHS)
        }
        if not landing_shares_runs_of(ROOT, os.environ):
            cls.name_this_tree_as_a_landing_does()

    @classmethod
    def name_this_tree_as_a_landing_does(cls) -> None:
        shared_runs = tempfile.TemporaryDirectory()
        cls.addClassCleanup(shared_runs.cleanup)
        edition = ROOT / AUDIT_REL
        named = mock.patch.dict(os.environ, {
            SHARED_RUNS_DIR_ENV: shared_runs.name, SNAPSHOT_REPO_ENV: str(ROOT), SNAPSHOT_ENV: str(edition),
            SNAPSHOT_WALK_ENV: "1"})
        named.start()
        cls.addClassCleanup(named.stop)
        cls.addClassCleanup(cls.require_unchanged_raw_captures, raw_capture_inputs(ROOT))

    @classmethod
    def require_unchanged_raw_captures(cls, before: dict) -> None:
        changed = changed_raw_captures(before, ROOT)
        if changed:
            raise AssertionError(f"raw captures changed while one audit answered for every test: {changed[:20]}")

    @classmethod
    def written_receipt(cls, path: Path, source_hashes: dict[str, str]) -> Path:
        path.write_text(
            json.dumps({**cls.receipt, "source_hashes": source_hashes}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return path

    def readiness_failures(self, receipt_path: Path) -> list[dict[str, object]]:
        with mock.patch.object(
            pm_readiness,
            "PNC019_CERTIFICATION_RECEIPT_PATH",
            receipt_path,
        ):
            return pm_readiness.pnc019_certification_receipt_failures()

    @unittest.skipIf(pm_plan_index is None, "PyYAML is unavailable to this Python interpreter")
    def plan_status(self, receipt_path: Path) -> dict[str, object]:
        with mock.patch.object(
            pm_plan_index,
            "PNC019_CERTIFICATION_RECEIPT_PATH",
            receipt_path,
        ):
            return pm_plan_index.pnc019_certification_status()

    @unittest.skipIf(pm_plan_index is None, "PyYAML is unavailable to this Python interpreter")
    def test_receipt_writer_and_both_consumers_share_one_bound_contract(self) -> None:
        required = currentness.REQUIRED_PNC019_SOURCE_HASH_PATHS
        self.assertEqual(len(required), 19)
        self.assertEqual(len(set(required)), 19)
        self.assertIn(CURRENTNESS_HELPER_PATH, required)
        self.assertIs(pm_plan_index.REQUIRED_PNC019_SOURCE_HASH_PATHS, required)
        self.assertIs(pm_readiness.REQUIRED_PNC019_SOURCE_HASH_PATHS, required)
        self.assertIs(pm_harness.REQUIRED_PNC019_SOURCE_HASH_PATHS, required)

    def reading_from(self, edition: Path, reader):
        clearance_the_reader_uses = reader.pnc019_event_authority_clearance_failures

        def clearance_of_the_edition(root: Path, **options) -> list[dict[str, object]]:
            self.assertEqual(root, ROOT)
            return clearance_the_reader_uses(edition, **options)

        return mock.patch.object(reader, "pnc019_event_authority_clearance_failures", clearance_of_the_edition)

    def judged_with_edition(self, edition: Path) -> tuple[dict[str, object], list[dict[str, object]], dict[str, object]]:
        with self.reading_from(edition, pm_plan_index), self.reading_from(edition, pm_readiness):
            plan_status = self.plan_status(self.current_receipt)
            readiness_failures = self.readiness_failures(self.current_receipt)
        blockers = [
            pm_readiness.fixture_blocker(family, index, status="closed")
            for index, family in enumerate(pm_readiness.REQUIRED_FAMILIES, start=1)
        ]
        report = pm_readiness.build_report_from_inputs(
            blockers=blockers,
            matrix=pm_readiness.read_json(pm_readiness.MATRIX_PATH),
            node_snapshot=pm_readiness.fixture_node_snapshot(hard_disabled=False),
            pnc019_certification_current=not readiness_failures,
            hash_map={"self-test": "a" * 64},
            generated_at_utc="2026-08-10T00:00:00Z",
        )
        return plan_status, readiness_failures, report

    @unittest.skipIf(pm_plan_index is None, "PyYAML is unavailable to this Python interpreter")
    def test_all_current_hashes_still_fail_closed_on_denominator_and_depth(self) -> None:
        unresolved = {"event_denominator_unresolved", "event_family_contract_depth_unresolved"}
        with tempfile.TemporaryDirectory() as folder:
            editions = {name: Path(folder) / name for name in ("open", "missing_part", "complete")}
            closure_fixture.build(editions["open"], currentness, closed=False)
            closure_fixture.build(editions["complete"], currentness, closed=True)
            closure_fixture.copy_tree(editions["complete"], editions["missing_part"])
            remove_a_depth_row, missing_part_error, _group = closure_fixture.TAMPERS["depth_row_missing"]
            remove_a_depth_row(editions["missing_part"], currentness)

            for name, expected in (("open", unresolved), ("missing_part", unresolved | {missing_part_error})):
                with self.subTest(edition=name):
                    plan_status, readiness_failures, report = self.judged_with_edition(editions[name])
                    self.assertFalse(plan_status["complete"])
                    self.assertEqual({failure["error"] for failure in plan_status["failures"]}, expected)
                    self.assertEqual({failure["error"] for failure in readiness_failures}, expected)
                    self.assertFalse(report["buildability_gate_passed"])
                    self.assertFalse(report["approve_and_build_gate"]["enabled"])
                    self.assertEqual(
                        [row["blocker_id"] for row in report["remaining_open_blockers"]],
                        ["IRB-005", "IRB-011"],
                    )

            with self.subTest(edition="complete"):
                plan_status, readiness_failures, report = self.judged_with_edition(editions["complete"])
                self.assertEqual((plan_status["complete"], plan_status["failures"]), (True, []))
                self.assertEqual(readiness_failures, [])
                self.assertTrue(report["buildability_gate_passed"])
                self.assertTrue(report["approve_and_build_gate"]["enabled"])
                self.assertEqual(report["remaining_open_blockers"], [])

    @unittest.skipIf(pm_plan_index is None, "PyYAML is unavailable to this Python interpreter")
    def test_prior_five_path_gap_is_enforced_by_both_consumers(self) -> None:
        for source_path in PRIOR_CONSUMER_GAP_PATHS:
            with self.subTest(source_path=source_path):
                receipt_path = self.receipts_without[source_path]
                plan_failures = self.plan_status(receipt_path)["failures"]
                readiness_failures = self.readiness_failures(receipt_path)
                for failures in (plan_failures, readiness_failures):
                    self.assertTrue(
                        any(
                            failure.get("error") == "pnc019_source_hash_stale"
                            and failure.get("source_path") == source_path
                            for failure in failures
                        )
                    )

    def test_currentness_helper_mutation_invalidates_its_own_binding(self) -> None:
        self.assertEqual(
            currentness.pnc019_source_hash_failures(ROOT, self.current_hashes),
            [],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            candidate_root = Path(temp_dir)
            for source_path in currentness.REQUIRED_PNC019_SOURCE_HASH_PATHS:
                candidate = candidate_root / source_path
                candidate.parent.mkdir(parents=True, exist_ok=True)
                if source_path == CURRENTNESS_HELPER_PATH:
                    candidate.write_bytes((ROOT / source_path).read_bytes() + b"\n# mutation\n")
                else:
                    candidate.symlink_to(ROOT / source_path)

            failures = currentness.pnc019_source_hash_failures(
                candidate_root,
                self.current_hashes,
            )
        self.assertEqual(
            [
                failure["source_path"]
                for failure in failures
                if failure.get("error") == "pnc019_source_hash_stale"
            ],
            [CURRENTNESS_HELPER_PATH],
        )

    def test_event_authority_clearance_requires_both_conditions(self) -> None:
        registry = json.loads(
            (ROOT / currentness.EVENT_FAMILY_REGISTRY_REL_PATH).read_text(encoding="utf-8")
        )
        checkpoint = replace(
            currentness.open_event_authority_checkpoint(),
            denominator_event_types_sha256=currentness._registry_event_types_sha256(registry["families"]),
        )

        denominator_only = replace(
            checkpoint,
            complete_denominator_known=True,
            contract_depth_complete=False,
        )
        denominator_only_errors = {
            failure["error"]
            for failure in currentness.pnc019_event_authority_failures_for_registry(
                registry,
                checkpoint=denominator_only,
            )
        }
        self.assertNotIn("event_denominator_unresolved", denominator_only_errors)
        self.assertIn("event_family_contract_depth_unresolved", denominator_only_errors)

        depth_only = replace(
            checkpoint,
            complete_denominator_known=False,
            contract_depth_complete=True,
        )
        depth_only_errors = {
            failure["error"]
            for failure in currentness.pnc019_event_authority_failures_for_registry(
                registry,
                checkpoint=depth_only,
            )
        }
        self.assertIn("event_denominator_unresolved", depth_only_errors)
        self.assertNotIn("event_family_contract_depth_unresolved", depth_only_errors)

        cleared = replace(
            checkpoint,
            complete_denominator_known=True,
            contract_depth_complete=True,
        )
        self.assertEqual(
            currentness.pnc019_event_authority_failures_for_registry(
                registry,
                checkpoint=cleared,
            ),
            [],
        )
        for proved in (None, "0" * 64):
            with self.subTest(proved_family_set=proved):
                self.assertEqual(
                    {
                        failure["error"]
                        for failure in currentness.pnc019_event_authority_failures_for_registry(
                            registry,
                            checkpoint=replace(cleared, denominator_event_types_sha256=proved),
                        )
                    },
                    {"event_denominator_unresolved", "event_family_contract_depth_unresolved"},
                )

    def test_current_event_authority_audit_rehashes_cleanly_and_is_closed(self) -> None:
        self.assertEqual(currentness.event_authority_audit_failures(ROOT), [])
        self.assertEqual(currentness.pnc019_event_authority_clearance_failures(ROOT), [])
        self.assertEqual(currentness.event_authority_denominator_status(ROOT), "CLOSED")

    def test_event_authority_inventory_excludes_derived_consumers(self) -> None:
        for path in (
            "Plans/.implementation_readiness/buildability_gate_report.json",
            "Plans/.plan_index/node_readiness_report.json",
        ):
            with self.subTest(path=path):
                self.assertIn(path, pm_event_authority.DERIVED_VALIDATION_OUTPUTS)
                self.assertNotIn(path, pm_event_authority.machine_paths())

    def test_current_event_authority_group_artifact_drift_fails(self) -> None:
        receipt = json.loads(
            (ROOT / currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH).read_text(encoding="utf-8")
        )
        inventory = json.loads(
            (ROOT / currentness.EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH).read_text(encoding="utf-8")
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            candidate_root = Path(temp_dir)
            required_paths = set(receipt["artifact_hashes"])
            required_paths.update(
                {
                    currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH,
                    currentness.EVENT_AUTHORITY_STATUS_REL_PATH,
                    currentness.EVENT_AUTHORITY_GROUP_MANIFEST_REL_PATH,
                    currentness.EVENT_FAMILY_REGISTRY_REL_PATH,
                    receipt["validator_path"],
                }
            )
            required_paths.update(row["path"] for row in inventory["sources"])
            drift_path = next(path for path in required_paths if path.endswith("source_groups/group_a.jsonl"))
            for relative_path in required_paths:
                target = candidate_root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                if relative_path == drift_path:
                    target.write_bytes((ROOT / relative_path).read_bytes() + b"\n")
                else:
                    target.symlink_to(ROOT / relative_path)

            failures = currentness.event_authority_audit_failures(candidate_root)
        self.assertTrue(
            any(
                failure.get("error") == "event_authority_currentness_artifact_drift"
                and failure.get("artifact_path") == drift_path
                for failure in failures
            )
        )

    def test_current_event_authority_live_source_drift_fails(self) -> None:
        receipt = json.loads(
            (ROOT / currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH).read_text(encoding="utf-8")
        )
        inventory = json.loads(
            (ROOT / currentness.EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH).read_text(encoding="utf-8")
        )
        drift_path = "Plans/Shared_Integration_Runtime.md"
        required_paths = set(receipt["artifact_hashes"])
        required_paths.update(row["path"] for row in inventory["sources"])
        required_paths.update(
            {
                currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH,
                currentness.EVENT_AUTHORITY_STATUS_REL_PATH,
                currentness.EVENT_AUTHORITY_GROUP_MANIFEST_REL_PATH,
                currentness.EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH,
                currentness.EVENT_FAMILY_REGISTRY_REL_PATH,
                receipt["validator_path"],
            }
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            candidate_root = Path(temp_dir)
            for relative_path in required_paths:
                target = candidate_root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                if relative_path == drift_path:
                    target.write_bytes((ROOT / relative_path).read_bytes() + b"\n")
                else:
                    target.symlink_to(ROOT / relative_path)
            failures = currentness.event_authority_audit_failures(candidate_root)
        self.assertTrue(
            any(
                failure.get("error") == "event_authority_currentness_source_drift"
                and failure.get("source_path") == drift_path
                for failure in failures
            )
        )


class EventAuthorityRepeatedWorkTests(unittest.TestCase):
    def test_the_census_searches_only_lines_that_hold_a_token(self) -> None:
        searches = []

        class CountingCue:
            @staticmethod
            def search(text):
                searches.append(text)
                return cue.search(text)

        cue = currentness.EA_EVENT_CUE_RE
        text = "plain prose\n" * 100 + "we emit goal_run.started here\n" + "see other.token\n\nxgoal_run.started\n"
        with mock.patch.object(currentness, "EA_EVENT_CUE_RE", CountingCue):
            rows = currentness.event_authority_census_rows({"Plans/A.md": text.encode()}, {"goal_run.started"})
        self.assertEqual(
            [(row["exact_token"], [hit["line"] for hit in row["occurrences"]]) for row in rows],
            [("goal_run.started", [101]), ("other.token", [102]), ("xgoal_run.started", [104])],
        )
        self.assertLess(len(searches), 10)

    DRIFT = {"error": "event_authority_currentness_artifact_drift", "artifact_path": "Plans/A.md"}

    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "tree"
        for relative in (
            currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH, currentness.EVENT_AUTHORITY_STATUS_REL_PATH,
            currentness.EVENT_AUTHORITY_GROUP_MANIFEST_REL_PATH, currentness.EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH,
            currentness.EVENT_AUTHORITY_QUARANTINE_LEDGER_REL_PATH,
        ):
            (self.root / relative).parent.mkdir(parents=True, exist_ok=True)
            (self.root / relative).write_text("{}", encoding="utf-8")
        (self.root / "Plans/A.md").write_text("a", encoding="utf-8")
        self.pin("Plans/A.md", "0" * 64)

    def pin(self, name: str, sha256: str) -> None:
        (self.root / currentness.EVENT_AUTHORITY_RECEIPT_REL_PATH).write_text(
            json.dumps({"artifact_hashes": {name: sha256}}), encoding="utf-8")

    def audited_and_hashed(self) -> tuple[list, int]:
        with mock.patch.object(currentness, "sha256_file", wraps=currentness.sha256_file) as hashed:
            return currentness.event_authority_audit_failures(self.root), hashed.call_count

    def in_a_landing_of(self, root: Path):
        edition = self.root / currentness.AUDIT_REL
        return mock.patch.dict(os.environ, {
            "PM_LANDING_CHECK_SHARED_RUNS_DIR": str(self.root.parent), "PM_LANDING_READINESS_REPO": str(root),
            "PM_LANDING_READINESS_SNAPSHOT": str(edition)})

    def test_an_unchanged_tree_is_audited_once_in_a_landing_and_a_changed_one_again(self) -> None:
        with self.in_a_landing_of(self.root):
            first, hashed_first = self.audited_and_hashed()
            first.clear()
            second, hashed_second = self.audited_and_hashed()
            self.assertEqual((hashed_first > 0, hashed_second), (True, 0))
            self.assertIn(self.DRIFT, second)
            self.pin("Plans/A.md", currentness.sha256_file(self.root / "Plans/A.md"))
            self.assertNotIn(self.DRIFT, self.audited_and_hashed()[0])

    def test_processes_of_one_landing_audit_an_unchanged_tree_once(self) -> None:
        def another_process() -> tuple[list, int]:
            currentness._AUDITED_TREES.clear()
            return self.audited_and_hashed()

        with self.in_a_landing_of(self.root):
            first, hashed_first = another_process()
            second, hashed_second = another_process()
            self.assertEqual((hashed_first > 0, hashed_second), (True, 0))
            self.assertEqual(first, second)
            self.pin("Plans/A.md", currentness.sha256_file(self.root / "Plans/A.md"))
            self.assertNotIn(self.DRIFT, another_process()[0])
        self.assertGreater(another_process()[1], 0)

    def test_a_changed_raw_capture_that_no_landing_compares_is_audited_again(self) -> None:
        self.assert_audits_a_changed_raw_capture_again()

    def test_a_changed_raw_capture_of_a_tree_other_than_the_landed_one_is_audited_again(self) -> None:
        with self.in_a_landing_of(self.root.parent / "landed"):
            self.assert_audits_a_changed_raw_capture_again()

    def assert_audits_a_changed_raw_capture_again(self) -> None:
        captures, link = self.root.parent / "captures", self.root / RAW_CAPTURE_LINK
        captures.mkdir()
        (captures / "case.json").write_text("{}", encoding="utf-8")
        link.parent.mkdir(parents=True)
        link.symlink_to(captures, target_is_directory=True)
        name = f"{RAW_CAPTURE_LINK}/case.json"
        drift = {**self.DRIFT, "artifact_path": name}
        self.pin(name, currentness.sha256_file(captures / "case.json"))
        self.assertNotIn(drift, self.audited_and_hashed()[0])
        (captures / "case.json").write_text("[]", encoding="utf-8")
        self.assertIn(drift, self.audited_and_hashed()[0])


class TokenLedgerPinTests(unittest.TestCase):
    LEDGER = "reports/tokens.jsonl"

    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.tokens = [f"cmd.run.{n:03}" for n in range(30)]
        for name in ("Plans/A.md", "Plans/B.md"):
            self.write(name, "".join(f"{token}\n" for token in self.tokens))
        self.pinned = {token: [self.window("Plans/A.md", token)] for token in self.tokens}

    def write(self, name: str, text: str) -> None:
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_text(text, encoding="utf-8")

    def window(self, name: str, token: str) -> dict:
        line = self.tokens.index(token) + 1
        return {"path": name, "sha256": currentness.sha256_file(self.root / name), "excerpt": token,
                "window_start_line": line, "window_end_line": line}

    def edit(self, name: str) -> None:
        self.write(name, (self.root / name).read_text(encoding="utf-8") + "A later edit.\n")

    def ledger_failures(self) -> list[dict]:
        self.write(self.LEDGER, "".join(json.dumps({
            "exact_token": token, "disposition": "NON_EVENT_COMMAND_REFERENCE", "resolution_state": "mechanical",
            "rule_id": "command_namespace", "source_rows": pins}) + "\n" for token, pins in self.pinned.items()))
        seen = "".join(json.dumps({"exact_token": token}) + "\n" for token in self.tokens)
        failures: list[dict] = []
        currentness._closure_token_ledger(self.root, self.LEDGER, seen.encode(), {}, [], set(), failures)
        return failures

    def test_current_pins_are_no_failure(self) -> None:
        self.assertEqual(self.ledger_failures(), [])

    def test_the_row_lists_every_stale_pin_by_document_though_it_prints_twenty(self) -> None:
        self.edit("Plans/A.md")
        self.assertEqual(self.ledger_failures(), [{
            "error": "event_authority_closure_token_ledger_stale", "count": 30,
            "sample": [{"exact_token": token, "detail": "stale pin: Plans/A.md"} for token in self.tokens[:20]],
            "ledger": self.LEDGER, "stale_pins": {"Plans/A.md": self.tokens}, "broken_pins": []}])

    def test_a_token_with_two_stale_pins_is_listed_under_both_documents(self) -> None:
        first = self.tokens[0]
        self.pinned[first].append(self.window("Plans/B.md", first))
        self.edit("Plans/A.md")
        self.edit("Plans/B.md")
        [row] = self.ledger_failures()
        self.assertEqual((row["count"], row["stale_pins"]), (30, {"Plans/A.md": self.tokens, "Plans/B.md": [first]}))

    def test_a_wrong_pin_behind_a_stale_one_is_listed_apart(self) -> None:
        first = self.tokens[0]
        self.pinned[first].append({**self.window("Plans/B.md", first), "excerpt": "another text"})
        self.edit("Plans/A.md")
        [row] = self.ledger_failures()
        self.assertEqual(row["broken_pins"], [
            {"exact_token": first, "detail": "window does not show the token: Plans/B.md"}])
        self.assertEqual(row["stale_pins"], {"Plans/A.md": self.tokens})


class Pnc019HarnessOutputPathTests(unittest.TestCase):
    """EA-HARNESS-OUTPUT-OUTSIDE-REPO: an --output outside the repository is reported, not a crash."""

    def test_repository_path_is_unchanged(self) -> None:
        self.assertEqual(pm_harness.rel(ROOT / "Plans/Planning_Contract.md"), "Plans/Planning_Contract.md")
        self.assertEqual(pm_harness.rel(Path("Plans/Planning_Contract.md")), "Plans/Planning_Contract.md")

    def test_output_outside_the_repository_is_its_absolute_path(self) -> None:
        outside = Path(tempfile.gettempdir()) / "outside-receipt.json"
        self.assertEqual(pm_harness.rel(outside), outside.resolve().as_posix())
        relative_outside = Path("..") / f"{ROOT.name}-outside-receipt.json"
        self.assertEqual(pm_harness.rel(relative_outside), (ROOT.parent / relative_outside.name).resolve().as_posix())


if __name__ == "__main__":
    unittest.main()
