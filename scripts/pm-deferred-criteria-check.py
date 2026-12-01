#!/usr/bin/env python3
"""Deterministic check of the deferred acceptance criteria registry (Plans/Planning_Wizard.md#PWIZ-112).

The registry lists requirements whose acceptance criteria the user deferred to WorkNode creation, one
user_approved_incomplete_item each, and the approvals that name them. This check needs no model:

1. The registry validates against Plans/deferred_acceptance_criteria_registry.schema.json.
2. Item ids and plan_unit_ids are unique, and each item_id is dac- followed by its plan_unit_id.
3. Each approval's plan_unit_ids are sorted, plan_unit_ids_sha256 is their SHA-256 (one id and a newline each), and
   list_sha256 is the SHA-256 of its unit_hashes, one '<id> <canonical hash> <criteria hash>' line each.
4. Every unit an approval names exists in the index (a proposed or approved item's unit must also be accepted), and an item that is not proposed names an approval that lists its
   unit and carries exactly the hashes that approval recorded for it.
5. Each item's unit exists in Plans/.plan_index/plan_units.jsonl with the item's artifact as its owner_doc, and
   with status accepted while the item is proposed or approved (a closed or lapsed item may outlive its unit's
   retirement).
6. A proposed or approved item records the hashes of its unit's current canonical_text and acceptance_criteria; an
   approved item whose unit changed must be marked lapsed or closed, and a lapsed item whose hashes match again must
   be re-approved by a new approval rather than left lapsed, unless PWIZ-111 found its unit risky; a closed item's unit must no longer have the recorded
   acceptance_criteria.
7. With --evidence-root, each closure ref a closed item names is a JSON file under that root whose status is pass and
   whose plan_unit_id is the item's; without the option closure refs are not read.

Exit 0 when the registry passes, 2 when it has findings, 1 for input or read errors.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "Plans/deferred_acceptance_criteria_registry.json"
DEFAULT_SCHEMA = ROOT / "Plans/deferred_acceptance_criteria_registry.schema.json"
DEFAULT_INDEX = ROOT / "Plans/.plan_index/plan_units.jsonl"

# The closure refs that name evidence files, and so are read under --evidence-root; a null ref names nothing.
CLOSURE_EVIDENCE_FIELDS = ("completeness_check_ref", "referee_check_ref", "test_binding_receipt_ref")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def criteria_hash(criteria: Any) -> str:
    return sha256_text(json.dumps(criteria, ensure_ascii=False, separators=(",", ":")))


def unit_ids_hash(unit_ids: list[str]) -> str:
    return sha256_text("".join(f"{unit_id}\n" for unit_id in unit_ids))


def load_index(path: Path) -> dict[str, dict[str, Any]]:
    units: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            unit_id = record.get("plan_unit_id")
            if isinstance(unit_id, str):
                units[unit_id] = record
    return units


def closure_evidence_findings(item: dict[str, Any], evidence_root: Path) -> list[dict[str, Any]]:
    """Read each closure ref a closed item names as a JSON file under the evidence root; a ref names nothing else."""
    root = evidence_root.resolve()
    findings: list[dict[str, Any]] = []
    for field in CLOSURE_EVIDENCE_FIELDS:
        ref = item["closure"][field]
        if ref is None:
            continue
        named = Path(ref)
        path = (named if named.is_absolute() else root / named).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            findings.append({"code": "closure_evidence_missing", "item_id": item["item_id"], "ref": ref})
            continue
        try:
            evidence = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            evidence = None
        if (
            not isinstance(evidence, dict)
            or evidence.get("status") != "pass"
            or evidence.get("plan_unit_id") != item["plan_unit_id"]
        ):
            findings.append({"code": "closure_evidence_not_passing", "item_id": item["item_id"], "ref": ref})
    return findings


def check(registry: dict[str, Any], schema: dict[str, Any], units: dict[str, dict[str, Any]],
          evidence_root: Path | None = None) -> list[dict[str, Any]]:
    import jsonschema

    findings: list[dict[str, Any]] = []
    validator = jsonschema.Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(registry), key=lambda e: list(e.absolute_path)):
        findings.append({"code": "schema", "path": "/".join(map(str, error.absolute_path)), "detail": error.message})
    if findings:
        return findings

    approvals: dict[str, dict[str, Any]] = {}
    for approval in registry["approvals"]:
        approval_id = approval["approval_id"]
        if approval_id in approvals:
            findings.append({"code": "duplicate_approval_id", "approval_id": approval_id})
        approvals[approval_id] = approval
        unit_ids = approval["plan_unit_ids"]
        if unit_ids != sorted(unit_ids):
            findings.append({"code": "approval_unit_ids_unsorted", "approval_id": approval_id})
        if unit_ids_hash(unit_ids) != approval["plan_unit_ids_sha256"]:
            findings.append({"code": "approval_unit_ids_hash_mismatch", "approval_id": approval_id})
        listed = "".join(
            f"{e['plan_unit_id']} {e['canonical_text_sha256']} {e['acceptance_criteria_sha256']}\n"
            for e in approval["unit_hashes"]
        )
        if sha256_text(listed) != approval["list_sha256"]:
            findings.append({"code": "approval_list_hash_mismatch", "approval_id": approval_id})
        if [entry["plan_unit_id"] for entry in approval["unit_hashes"]] != unit_ids:
            findings.append({"code": "approval_unit_hashes_not_aligned", "approval_id": approval_id})
        for unit_id in unit_ids:
            if unit_id not in units:
                findings.append({"code": "approval_names_non_unit", "approval_id": approval_id, "plan_unit_id": unit_id})

    seen_items: set[str] = set()
    seen_units: set[str] = set()
    for item in registry["items"]:
        item_id = item["item_id"]
        unit_id = item["plan_unit_id"]
        state = item["state"]
        if item_id in seen_items:
            findings.append({"code": "duplicate_item_id", "item_id": item_id})
        seen_items.add(item_id)
        if unit_id in seen_units:
            findings.append({"code": "duplicate_plan_unit_id", "plan_unit_id": unit_id})
        seen_units.add(unit_id)
        if item_id != f"dac-{unit_id}":
            findings.append({"code": "item_id_not_unit_id", "item_id": item_id, "plan_unit_id": unit_id})

        if state != "proposed":
            approval = approvals.get(item["approval_id"])
            if approval is None:
                findings.append({"code": "approval_missing", "item_id": item_id, "approval_id": item["approval_id"]})
            elif unit_id not in approval["plan_unit_ids"]:
                findings.append({"code": "approval_does_not_name_unit", "item_id": item_id, "approval_id": item["approval_id"]})
            else:
                approved = next((e for e in approval["unit_hashes"] if e["plan_unit_id"] == unit_id), None)
                if approved is None or (
                    approved["canonical_text_sha256"] != item["canonical_text_sha256"]
                    or approved["acceptance_criteria_sha256"] != item["acceptance_criteria_sha256"]
                ):
                    findings.append({"code": "item_hashes_not_approved", "item_id": item_id, "approval_id": item["approval_id"]})

        unit = units.get(unit_id)
        if unit is None:
            findings.append({"code": "unit_missing", "item_id": item_id, "plan_unit_id": unit_id})
            continue
        if state in {"proposed", "approved", "criteria_added"} and unit.get("status") != "accepted":
            findings.append({"code": "unit_not_accepted", "item_id": item_id, "status": unit.get("status")})
        if unit.get("owner_doc") != item["artifact"]:
            findings.append({"code": "artifact_not_owner_doc", "item_id": item_id, "owner_doc": unit.get("owner_doc")})
        if state == "closed":
            if criteria_hash(unit.get("acceptance_criteria") or []) == item["acceptance_criteria_sha256"]:
                findings.append({"code": "closed_item_criteria_unchanged", "item_id": item_id, "plan_unit_id": unit_id})
            if evidence_root is not None:
                findings.extend(closure_evidence_findings(item, evidence_root))
            continue
        current = (
            sha256_text(str(unit.get("canonical_text") or "")) == item["canonical_text_sha256"]
            and criteria_hash(unit.get("acceptance_criteria") or []) == item["acceptance_criteria_sha256"]
        )
        if state == "criteria_added" and item["criteria_added"]["acceptance_criteria_sha256"] == item["acceptance_criteria_sha256"]:
            findings.append({"code": "criteria_added_without_new_criteria", "item_id": item_id, "plan_unit_id": unit_id})
        if state == "criteria_added":
            added_current = (
                sha256_text(str(unit.get("canonical_text") or "")) == item["canonical_text_sha256"]
                and criteria_hash(unit.get("acceptance_criteria") or []) == item["criteria_added"]["acceptance_criteria_sha256"]
            )
            if not added_current:
                findings.append({"code": "criteria_added_unit_changed", "item_id": item_id, "plan_unit_id": unit_id})
            continue
        if state in {"proposed", "approved"} and not current:
            code = "approved_unit_changed" if state == "approved" else "proposal_stale"
            findings.append({"code": code, "item_id": item_id, "plan_unit_id": unit_id})
        if state == "lapsed" and current and item["lapse"]["reason"] != "found_risky":
            findings.append({"code": "lapsed_item_matches_unit", "item_id": item_id, "plan_unit_id": unit_id})
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument(
        "--evidence-root",
        type=Path,
        help="read each closed item's closure refs as JSON evidence files under this directory",
    )
    args = parser.parse_args(argv)
    try:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        units = load_index(args.index)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}))
        return 1
    findings = check(registry, schema, units, args.evidence_root)
    states: dict[str, int] = {}
    for item in registry.get("items", []) if isinstance(registry, dict) else []:
        if isinstance(item, dict):
            states[str(item.get("state"))] = states.get(str(item.get("state")), 0) + 1
    summary = {
        "status": "pass" if not findings else "findings",
        "approvals": len(registry.get("approvals", [])) if isinstance(registry, dict) else 0,
        "items_by_state": states,
        "deferring_items": states.get("approved", 0) + states.get("criteria_added", 0),
        "findings": findings,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if not findings else 2


if __name__ == "__main__":
    sys.exit(main())
