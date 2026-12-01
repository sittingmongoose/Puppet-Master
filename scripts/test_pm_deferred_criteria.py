"""Tests for the deferred acceptance criteria registry check and builder (Plans/Planning_Wizard.md#PWIZ-112).

Every test builds a small registry and a small plan index in a temporary directory and runs the scripts' own
main() against them, so the registry schema stays the repository's. Covered: an empty registry; a proposed item
with current hashes; an approved item whose unit changed; an approval whose list hash is wrong; a lapsed item whose
hashes match again, with and without PWIZ-111's risky finding; criteria_added with the successor criteria and with
other ones; a closed item whose criteria did not change; closure evidence under --evidence-root; and the builder's
refusals of a unit without a completeness finding, of criteria that read as real, and of a decision card that does
not show the list hash.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def load_script(name: str, filename: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = load_script("pm_deferred_criteria_check_under_test", "pm-deferred-criteria-check.py")
builder = load_script("pm_deferred_criteria_build_under_test", "pm-deferred-criteria-build.py")

UNIT = "PWIZ-900"
OTHER_UNIT = "PWIZ-901"
ARTIFACT = "Plans/Planning_Wizard.md"
APPROVAL_ID = "dac-approval-001"
BASE_COMMIT = "a" * 40
TEXT = "A requirement whose only acceptance criteria are placeholders."
PLACEHOLDER_CRITERIA = ["Lineage, exact tokens and owner boundaries stay traceable."]
SUCCESSOR_CRITERIA = ["Refuses an empty payload with EMPTY_PAYLOAD."]
REAL_CRITERIA = ["Returns 429 after twenty requests in one minute and sets Retry-After."]
SCHEMA_ID = "pm.deferred_acceptance_criteria_registry.v1"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def criteria_sha256(criteria: list[str]) -> str:
    return sha256_text(json.dumps(criteria, ensure_ascii=False, separators=(",", ":")))


def list_sha256(entries: list[dict[str, Any]]) -> str:
    return sha256_text(
        "".join(
            f"{entry['plan_unit_id']} {entry['canonical_text_sha256']} {entry['acceptance_criteria_sha256']}\n"
            for entry in entries
        )
    )


def unit_row(criteria: list[str] | None = None, *, plan_unit_id: str = UNIT, canonical_text: str = TEXT,
             status: str = "accepted") -> dict[str, Any]:
    return {
        "plan_unit_id": plan_unit_id,
        "owner_doc": ARTIFACT,
        "status": status,
        "canonical_text": canonical_text,
        "acceptance_criteria": PLACEHOLDER_CRITERIA if criteria is None else criteria,
    }


def approval(approved: list[tuple[str, str, list[str]]] | None = None, *,
             approval_id: str = APPROVAL_ID) -> dict[str, Any]:
    approved = [(UNIT, TEXT, PLACEHOLDER_CRITERIA)] if approved is None else approved
    entries = [
        {
            "plan_unit_id": plan_unit_id,
            "canonical_text_sha256": sha256_text(canonical_text),
            "acceptance_criteria_sha256": criteria_sha256(criteria),
        }
        for plan_unit_id, canonical_text, criteria in sorted(approved, key=lambda unit: unit[0])
    ]
    unit_ids = [entry["plan_unit_id"] for entry in entries]
    return {
        "approval_id": approval_id,
        "approver": "Jared",
        "approval_ref": "card TS-K4-LIST-2",
        "approval_words": "A on all three",
        "approved_at_utc": "2026-11-30T04:24:00Z",
        "plan_unit_ids": unit_ids,
        "plan_unit_ids_sha256": sha256_text("".join(f"{unit_id}\n" for unit_id in unit_ids)),
        "unit_hashes": entries,
        "base_commit": BASE_COMMIT,
        "list_sha256": list_sha256(entries),
    }


def closure(**refs: Any) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "criteria_version_ref": "pack-v2",
        "completeness_check_ref": "completeness.json",
        "referee_check_ref": None,
        "test_binding_receipt_ref": "binding.json",
    }
    fields.update(refs)
    return fields


def item(state: str = "proposed", *, criteria_added_criteria: list[str] | None = None,
         **overrides: Any) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "item_id": f"dac-{UNIT}",
        "item_kind": "user_approved_incomplete_item",
        "artifact": ARTIFACT,
        "plan_unit_id": UNIT,
        "span": "acceptance_criteria",
        "canonical_text_sha256": sha256_text(TEXT),
        "acceptance_criteria_sha256": criteria_sha256(PLACEHOLDER_CRITERIA),
        "reason": "criteria deferred to WorkNode creation",
        "risk": (
            "Criteria written at WorkNode creation are checked by PWIZ-110 and PWIZ-111 but are written "
            "after approval rather than before it."
        ),
        "risk_sort": {"risky": False, "record_ref": "risk-sort.json#PWIZ-900"},
        "gap_class": "defer_to_worknode_system",
        "downstream_disposition": "WorkNodeRequest drafted blocked under Plans/Plan_To_Node_Compilation.md#PNC-039",
        "reopen_condition": "WorkNodeRequest creation",
        "evidence_refs": ["list sha256 20242e81"],
        "approval_id": None,
        "state": state,
        "completeness_finding_ref": "COUNT.md#PWIZ-900",
        "closure": None,
        "lapse": None,
        "criteria_added": None,
    }
    fields.update(overrides)
    if criteria_added_criteria is not None:
        fields["criteria_added"] = {
            "successor_version_ref": "pack-v2",
            "acceptance_criteria_sha256": criteria_sha256(criteria_added_criteria),
        }
    return fields


def sort_row(*, risky: bool = False, plan_unit_id: str = UNIT) -> dict[str, Any]:
    return {
        "plan_unit_id": plan_unit_id,
        "risky": risky,
        "property": "a single writer drains the queue" if risky else None,
        "quote": "the queue drain has one writer",
        "record_ref": "risk-sort.json#PWIZ-900",
    }


def registry(items: list[dict[str, Any]] | None = None,
             approvals: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_ID,
        "owner_unit": "Plans/Planning_Wizard.md#PWIZ-112",
        "approvals": [] if approvals is None else approvals,
        "items": [] if items is None else items,
    }


def closed_registry(*, closure_refs: dict[str, Any] | None = None,
                    unit_criteria: list[str] | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    return (
        registry(
            [
                item(
                    "closed",
                    approval_id=APPROVAL_ID,
                    closure=closure() if closure_refs is None else closure(**closure_refs),
                    criteria_added_criteria=SUCCESSOR_CRITERIA,
                )
            ],
            [approval()],
        ),
        [unit_row(SUCCESSOR_CRITERIA if unit_criteria is None else unit_criteria)],
    )


class RegistryCase(unittest.TestCase):
    """A temporary directory holding one registry, one plan index and whatever evidence a test writes."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.dir = Path(temporary.name)

    def write_rows(self, name: str, rows: list[dict[str, Any]]) -> Path:
        path = self.dir / name
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return path

    def write_json(self, name: str, value: Any) -> Path:
        path = self.dir / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def run_check(self, value: dict[str, Any], *extra: str,
                  units: list[dict[str, Any]] | None = None) -> tuple[int, dict[str, Any]]:
        registry_path = self.write_json("registry.json", value)
        index_path = self.write_rows("plan_units.jsonl", [unit_row()] if units is None else units)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = checker.main(
                ["--registry", str(registry_path), "--index", str(index_path), *extra]
            )
        return code, json.loads(out.getvalue())

    def findings(self, value: dict[str, Any], *extra: str,
                 units: list[dict[str, Any]] | None = None) -> tuple[int, list[str]]:
        code, summary = self.run_check(value, *extra, units=units)
        return code, [finding["code"] for finding in summary["findings"]]


class EmptyRegistryTests(RegistryCase):
    def test_empty_registry_passes(self) -> None:
        code, summary = self.run_check(registry(), units=[])
        self.assertEqual(code, 0)
        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["findings"], [])


class ProposedItemTests(RegistryCase):
    def test_proposed_item_with_current_hashes_passes(self) -> None:
        code, findings = self.findings(registry([item()]))
        self.assertEqual((code, findings), (0, []))

    def test_proposed_item_whose_unit_changed_fails(self) -> None:
        code, findings = self.findings(registry([item()]), units=[unit_row(canonical_text="Changed text")])
        self.assertEqual((code, findings), (2, ["proposal_stale"]))


class ApprovedItemTests(RegistryCase):
    def test_approved_item_with_current_hashes_passes(self) -> None:
        value = registry([item("approved", approval_id=APPROVAL_ID)], [approval()])
        code, findings = self.findings(value)
        self.assertEqual((code, findings), (0, []))

    def test_approved_item_whose_unit_changed_fails(self) -> None:
        value = registry([item("approved", approval_id=APPROVAL_ID)], [approval()])
        code, findings = self.findings(value, units=[unit_row(canonical_text="Changed text")])
        self.assertEqual((code, findings), (2, ["approved_unit_changed"]))


class ApprovalHashTests(RegistryCase):
    def test_approval_with_wrong_list_hash_fails(self) -> None:
        wrong = approval()
        wrong["list_sha256"] = sha256_text("not the list")
        code, findings = self.findings(registry([item()], [wrong]))
        self.assertEqual((code, findings), (2, ["approval_list_hash_mismatch"]))

    def test_approval_with_wrong_unit_ids_hash_fails(self) -> None:
        wrong = approval()
        wrong["plan_unit_ids_sha256"] = sha256_text("not the ids")
        code, findings = self.findings(registry([item()], [wrong]))
        self.assertEqual((code, findings), (2, ["approval_unit_ids_hash_mismatch"]))


class LapsedItemTests(RegistryCase):
    def lapsed(self, reason: str) -> dict[str, Any]:
        return registry(
            [item("lapsed", approval_id=APPROVAL_ID, lapse={"reason": reason, "ref": "Plans/Decision_Log.md#DL-512"})],
            [approval()],
        )

    def test_lapsed_item_with_matching_hashes_fails(self) -> None:
        code, findings = self.findings(self.lapsed("unit_changed"))
        self.assertEqual((code, findings), (2, ["lapsed_item_matches_unit"]))

    def test_lapsed_found_risky_item_with_matching_hashes_passes(self) -> None:
        code, findings = self.findings(self.lapsed("found_risky"))
        self.assertEqual((code, findings), (0, []))

    def test_lapsed_item_whose_unit_changed_passes(self) -> None:
        code, findings = self.findings(self.lapsed("unit_changed"), units=[unit_row(canonical_text="Changed text")])
        self.assertEqual((code, findings), (0, []))


class CriteriaAddedItemTests(RegistryCase):
    def added(self, criteria: list[str]) -> dict[str, Any]:
        return registry(
            [item("criteria_added", approval_id=APPROVAL_ID, criteria_added_criteria=SUCCESSOR_CRITERIA)],
            [approval()],
        )

    def test_criteria_added_with_the_successor_criteria_passes(self) -> None:
        code, findings = self.findings(self.added(SUCCESSOR_CRITERIA), units=[unit_row(SUCCESSOR_CRITERIA)])
        self.assertEqual((code, findings), (0, []))

    def test_criteria_added_with_other_criteria_fails(self) -> None:
        code, findings = self.findings(self.added(SUCCESSOR_CRITERIA), units=[unit_row(REAL_CRITERIA)])
        self.assertEqual((code, findings), (2, ["criteria_added_unit_changed"]))


class ClosedItemTests(RegistryCase):
    def test_closed_item_with_changed_criteria_passes(self) -> None:
        value, units = closed_registry()
        code, findings = self.findings(value, units=units)
        self.assertEqual((code, findings), (0, []))

    def test_closed_item_with_unchanged_criteria_fails(self) -> None:
        value, units = closed_registry(unit_criteria=PLACEHOLDER_CRITERIA)
        code, findings = self.findings(value, units=units)
        self.assertEqual((code, findings), (2, ["closed_item_criteria_unchanged"]))


class ClosureEvidenceTests(RegistryCase):
    def setUp(self) -> None:
        super().setUp()
        self.evidence = self.dir / "evidence"
        self.evidence.mkdir()
        self.value, self.units = closed_registry()

    def write_evidence(self, name: str, *, status: str = "pass", plan_unit_id: str = UNIT) -> None:
        (self.evidence / name).write_text(
            json.dumps({"status": status, "plan_unit_id": plan_unit_id}), encoding="utf-8"
        )

    def test_closure_refs_are_not_read_without_the_option(self) -> None:
        code, findings = self.findings(self.value, units=self.units)
        self.assertEqual((code, findings), (0, []))

    def test_closed_item_with_missing_evidence_fails(self) -> None:
        code, findings = self.findings(self.value, "--evidence-root", str(self.evidence), units=self.units)
        self.assertEqual(code, 2)
        self.assertEqual(findings, ["closure_evidence_missing", "closure_evidence_missing"])

    def test_closed_item_with_failing_evidence_fails(self) -> None:
        self.write_evidence("completeness.json", status="findings")
        self.write_evidence("binding.json")
        code, findings = self.findings(self.value, "--evidence-root", str(self.evidence), units=self.units)
        self.assertEqual((code, findings), (2, ["closure_evidence_not_passing"]))

    def test_closed_item_with_another_units_evidence_fails(self) -> None:
        self.write_evidence("completeness.json", plan_unit_id=OTHER_UNIT)
        self.write_evidence("binding.json")
        code, findings = self.findings(self.value, "--evidence-root", str(self.evidence), units=self.units)
        self.assertEqual((code, findings), (2, ["closure_evidence_not_passing"]))

    def test_closed_item_with_evidence_outside_the_root_fails(self) -> None:
        value, units = closed_registry(closure_refs={"completeness_check_ref": "../outside.json"})
        self.write_json("outside.json", {"status": "pass", "plan_unit_id": UNIT})
        self.write_evidence("binding.json")
        code, findings = self.findings(value, "--evidence-root", str(self.evidence), units=units)
        self.assertEqual((code, findings), (2, ["closure_evidence_missing"]))

    def test_closed_item_with_passing_evidence_passes(self) -> None:
        self.write_evidence("completeness.json")
        self.write_evidence("binding.json")
        code, findings = self.findings(self.value, "--evidence-root", str(self.evidence), units=self.units)
        self.assertEqual((code, findings), (0, []))

    def test_closed_item_with_passing_evidence_by_absolute_path_passes(self) -> None:
        value, units = closed_registry(
            closure_refs={"completeness_check_ref": str(self.evidence / "completeness.json"),
                          "test_binding_receipt_ref": str(self.evidence / "binding.json")}
        )
        self.write_evidence("completeness.json")
        self.write_evidence("binding.json")
        code, findings = self.findings(value, "--evidence-root", str(self.evidence), units=units)
        self.assertEqual((code, findings), (0, []))


class BuilderTests(RegistryCase):
    def setUp(self) -> None:
        super().setUp()
        self.registry_path = self.write_json("registry.json", registry())
        self.index_path = self.write_rows("plan_units.jsonl", [unit_row()])
        self.finding_index_path = self.write_rows("finding_units.jsonl", [unit_row()])
        self.sort_path = self.write_json("sort.json", [sort_row()])
        self.findings_path = self.write_json("findings.json", [UNIT])

    def arguments(self, **overrides: Any) -> list[str]:
        values: dict[str, Any] = {
            "--sort": self.sort_path,
            "--index": self.index_path,
            "--registry": self.registry_path,
            "--finding-index": self.finding_index_path,
            "--findings": self.findings_path,
            "--finding-source": "COUNT.md",
            "--evidence": "evidence/risk-sort.json",
        }
        values.update(overrides)
        arguments: list[str] = []
        for flag, value in values.items():
            if value is not None:
                arguments += [flag, str(value)]
        return arguments

    def run_builder(self, *arguments: str) -> tuple[int, dict[str, Any]]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = builder.main(list(arguments))
        return code, json.loads(out.getvalue())

    def problem_codes(self, summary: dict[str, Any]) -> list[str]:
        return [problem["code"] for problem in summary["problems"]]

    def test_build_proposes_a_placeholder_only_unit(self) -> None:
        code, summary = self.run_builder(*self.arguments())
        self.assertEqual((code, summary["proposed"]), (0, 1))

    def test_build_refuses_a_unit_without_a_completeness_finding(self) -> None:
        self.findings_path = self.write_json("findings.json", [])
        code, summary = self.run_builder(*self.arguments())
        self.assertEqual(code, 2)
        self.assertEqual(self.problem_codes(summary), ["no_open_completeness_finding"])

    def test_build_refuses_criteria_that_read_as_real(self) -> None:
        real = unit_row(REAL_CRITERIA)
        self.index_path = self.write_rows("plan_units.jsonl", [real])
        self.finding_index_path = self.write_rows("finding_units.jsonl", [real])
        code, summary = self.run_builder(*self.arguments())
        self.assertEqual(code, 2)
        self.assertEqual(self.problem_codes(summary), ["criteria_not_placeholder"])

    def test_build_accepts_criteria_a_person_reviewed_as_placeholder(self) -> None:
        real = unit_row(REAL_CRITERIA)
        self.index_path = self.write_rows("plan_units.jsonl", [real])
        self.finding_index_path = self.write_rows("finding_units.jsonl", [real])
        reviewed = self.write_json("reviewed.json", {UNIT: "reviewed 2026-11-30"})
        code, summary = self.run_builder(*self.arguments(**{"--reviewed-placeholder": reviewed}))
        self.assertEqual((code, summary["proposed"]), (0, 1))

    def approve_arguments(self, *, exported: dict[str, Any], approved_list: Path, card: Path) -> list[str]:
        return [
            "--registry", str(self.registry_path),
            "--index", str(self.index_path),
            "--approve",
            "--approver", "Jared",
            "--approval-ref", "card TS-K4-LIST-2",
            "--approval-words", "A on all three",
            "--approved-at", "2026-11-30T04:24:00Z",
            "--approved-list", str(approved_list),
            "--expected-list-sha256", exported["list_sha256"],
            "--decision-card", str(card),
        ]

    def export_list(self) -> tuple[dict[str, Any], Path]:
        self.registry_path = self.write_json("registry.json", registry([item()]))
        approved_list = self.dir / "approved-list.json"
        code, summary = self.run_builder(
            "--registry", str(self.registry_path),
            "--index", str(self.index_path),
            "--export-list", str(approved_list),
            "--base-commit", BASE_COMMIT,
        )
        self.assertEqual(code, 0, summary)
        return json.loads(approved_list.read_text(encoding="utf-8")), approved_list

    def test_approve_refuses_a_decision_card_without_the_list_hash(self) -> None:
        exported, approved_list = self.export_list()
        card = self.dir / "card.md"
        card.write_text("Jared answered A on the deferral list.\n", encoding="utf-8")
        code, summary = self.run_builder(*self.approve_arguments(exported=exported, approved_list=approved_list, card=card))
        self.assertEqual(code, 2)
        self.assertEqual(self.problem_codes(summary), ["decision_card_does_not_show_list"])

    def test_approve_with_a_card_that_shows_the_list_hash_approves(self) -> None:
        exported, approved_list = self.export_list()
        card = self.dir / "card.md"
        card.write_text(f"list sha256 {exported['list_sha256']}\n", encoding="utf-8")
        code, summary = self.run_builder(*self.approve_arguments(exported=exported, approved_list=approved_list, card=card))
        self.assertEqual((code, summary["approved"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
