#!/usr/bin/env python3
"""Build and approve deferred acceptance criteria registry items (Plans/Planning_Wizard.md#PWIZ-112).

Reads a risk sort, a JSON array of rows naming plan units whose acceptance criteria were deferred to
WorkNode creation, and writes one proposed user_approved_incomplete_item per non-risky row into
Plans/deferred_acceptance_criteria_registry.json; with --approve it instead turns every currently
proposed item into approved items under one new approval. Without --write nothing is written and the
planned change is printed instead. After a write the registry is re-checked with
scripts/pm-deferred-criteria-check.py and this script exits with that check's code.

Hashes are reused from scripts/pm-deferred-criteria-check.py: canonical_text_sha256 over the unit's
canonical_text and acceptance_criteria_sha256 over its acceptance_criteria serialized as compact
JSON, both as Plans/.plan_index/plan_units.jsonl records them, UTF-8 encoded; an approval's
plan_unit_ids_sha256 over its plan_unit_ids in order, each followed by a newline.

Refuses (exit 2, writes nothing, lists every problem): a row whose unit is missing from the index or
not status accepted; a duplicate plan_unit_id in the sort; a unit that already has a registry item
in a state other than proposed; a row missing a field. Rows with risky true are skipped and counted.

Exit 0 on success, 2 when refused, 1 for input or read errors.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
DEFAULT_REGISTRY = ROOT / "Plans/deferred_acceptance_criteria_registry.json"
DEFAULT_INDEX = ROOT / "Plans/.plan_index/plan_units.jsonl"
CHECKER = SCRIPTS_DIR / "pm-deferred-criteria-check.py"

_spec = importlib.util.spec_from_file_location("pm_deferred_criteria_check", CHECKER)
if _spec is None or _spec.loader is None:  # pragma: no cover
    print(json.dumps({"status": "error", "error": f"cannot load {CHECKER}"}))
    raise SystemExit(1)
_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_check)
sha256_text = _check.sha256_text
criteria_hash = _check.criteria_hash
unit_ids_hash = _check.unit_ids_hash
load_index = _check.load_index

ROW_FIELDS = ("plan_unit_id", "risky", "property", "quote", "record_ref")
ITEM_KIND = "user_approved_incomplete_item"
SPAN = "acceptance_criteria"
REASON = "criteria deferred to WorkNode creation"
RISK_TEMPLATE = (
    "Criteria written at WorkNode creation are checked by PWIZ-110 and PWIZ-111 but are written "
    "after approval rather than before it; risk sort: not risky ({record_ref})."
)
GAP_CLASS = "defer_to_worknode_system"
DOWNSTREAM_DISPOSITION = "WorkNodeRequest drafted blocked under Plans/Plan_To_Node_Compilation.md#PNC-039"
REOPEN_CONDITION = "WorkNodeRequest creation"
UNIT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*$")
APPROVED_AT_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
APPROVAL_ID_RE = re.compile(r"^dac-approval-([0-9]{3})$")


class _Parser(argparse.ArgumentParser):
    """argparse exits 2 on usage errors; this script reserves 2 for refusals."""

    def error(self, message: str) -> None:
        print(json.dumps({"status": "error", "error": message}))
        raise SystemExit(1)


def fail_input(message: str) -> int:
    print(json.dumps({"status": "error", "error": message}))
    return 1


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_registry(path: Path) -> dict[str, Any] | int:
    try:
        registry = read_json(path)
    except (OSError, json.JSONDecodeError) as exc:
        return fail_input(str(exc))
    if (
        not isinstance(registry, dict)
        or not isinstance(registry.get("approvals"), list)
        or not isinstance(registry.get("items"), list)
    ):
        return fail_input(f"{path} is not a registry object with approvals and items arrays")
    return registry


def write_registry(registry: dict[str, Any], path: Path) -> None:
    path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_checker(registry_path: Path, index_path: Path) -> int:
    proc = subprocess.run(
        [sys.executable, str(CHECKER), "--registry", str(registry_path), "--index", str(index_path)],
        check=False,
    )
    return proc.returncode


def precheck(registry: dict[str, Any], index_path: Path) -> list[dict[str, Any]]:
    """Run the checker's rules on the registry as it would be written, before anything is written."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("pm_deferred_criteria_check", CHECKER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    schema = json.loads(module.DEFAULT_SCHEMA.read_text(encoding="utf-8"))
    return module.check(registry, schema, module.load_index(index_path))


def refuse_on_findings(mode: str, findings: list[dict[str, Any]]) -> int:
    print(json.dumps({"status": "refused", "mode": mode, "write": False, "refused": len(findings),
                      "problems": [{"code": "checker_finding", **f} for f in findings]}, indent=2))
    return 2


def row_problems(row: Any, position: int) -> list[dict[str, Any]]:
    where = {"row": position}
    if not isinstance(row, dict):
        return [{"code": "row_not_object", **where}]
    problems: list[dict[str, Any]] = []
    for field in ROW_FIELDS:
        if field not in row:
            problems.append({"code": "row_missing_field", "field": field, **where})
    plan_unit_id = row.get("plan_unit_id")
    if "plan_unit_id" in row and not isinstance(plan_unit_id, str):
        problems.append({"code": "row_invalid_field", "field": "plan_unit_id", **where})
    if isinstance(plan_unit_id, str):
        if not plan_unit_id:
            problems.append({"code": "row_empty_field", "field": "plan_unit_id", **where})
        elif not UNIT_ID_RE.match(plan_unit_id):
            problems.append({"code": "invalid_plan_unit_id", "plan_unit_id": plan_unit_id, **where})
    if "risky" in row and not isinstance(row["risky"], bool):
        problems.append({"code": "row_invalid_field", "field": "risky", **where})
    if "property" in row and row["property"] is not None and not isinstance(row["property"], str):
        problems.append({"code": "row_invalid_field", "field": "property", **where})
    if row.get("risky") is False and row.get("property") is not None:
        problems.append({"code": "row_property_on_not_risky", **where})
    if row.get("risky") is True and not row.get("property"):
        problems.append({"code": "row_risky_without_property", **where})
    if "quote" in row and not isinstance(row["quote"], str):
        problems.append({"code": "row_invalid_field", "field": "quote", **where})
    record_ref = row.get("record_ref")
    if "record_ref" in row and not isinstance(record_ref, str):
        problems.append({"code": "row_invalid_field", "field": "record_ref", **where})
    if isinstance(record_ref, str) and not record_ref:
        problems.append({"code": "row_empty_field", "field": "record_ref", **where})
    return problems


def build_item(unit: dict[str, Any], record_ref: str, evidence_refs: list[str], finding_ref: str) -> dict[str, Any]:
    plan_unit_id = unit["plan_unit_id"]
    return {
        "item_id": f"dac-{plan_unit_id}",
        "item_kind": ITEM_KIND,
        "artifact": unit["owner_doc"],
        "plan_unit_id": plan_unit_id,
        "span": SPAN,
        # Mirror pm-deferred-criteria-check.py's current-hash expressions exactly.
        "canonical_text_sha256": sha256_text(str(unit.get("canonical_text") or "")),
        "acceptance_criteria_sha256": criteria_hash(unit.get("acceptance_criteria") or []),
        "reason": REASON,
        "risk": RISK_TEMPLATE.format(record_ref=record_ref),
        "risk_sort": {"risky": False, "record_ref": record_ref},
        "gap_class": GAP_CLASS,
        "downstream_disposition": DOWNSTREAM_DISPOSITION,
        "reopen_condition": REOPEN_CONDITION,
        "evidence_refs": evidence_refs,
        "approval_id": None,
        "state": "proposed",
        "completeness_finding_ref": finding_ref,
        "lapse": None,
        "closure": None,
        "criteria_added": None,
    }


def cmd_build(args: argparse.Namespace) -> int:
    registry = load_registry(args.registry)
    if isinstance(registry, int):
        return registry
    try:
        rows = read_json(args.sort)
        units = load_index(args.index)
        finding_units = load_index(args.finding_index)
        findings = set(read_json(args.findings))
        reviewed_placeholder = read_json(args.reviewed_placeholder) if args.reviewed_placeholder else {}
    except (OSError, json.JSONDecodeError) as exc:
        return fail_input(str(exc))
    if not isinstance(rows, list):
        return fail_input(f"{args.sort} is not a JSON array of rows")

    problems: list[dict[str, Any]] = []
    for position, row in enumerate(rows):
        problems.extend(row_problems(row, position))
    counts: dict[str, int] = {}
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get("plan_unit_id"), str) and row["plan_unit_id"]:
            counts[row["plan_unit_id"]] = counts.get(row["plan_unit_id"], 0) + 1
    for plan_unit_id, count in counts.items():
        if count > 1:
            problems.append({"code": "duplicate_plan_unit_id", "plan_unit_id": plan_unit_id})

    existing_by_unit: dict[str, dict[str, Any]] = {}
    for item in registry["items"]:
        if isinstance(item, dict) and isinstance(item.get("plan_unit_id"), str):
            existing_by_unit.setdefault(item["plan_unit_id"], item)

    items: list[dict[str, Any]] = []
    dropped_risky: set[str] = set()
    skipped_risky = 0
    for row in rows:
        if not isinstance(row, dict) or any(field not in row for field in ROW_FIELDS):
            continue
        plan_unit_id = row["plan_unit_id"]
        record_ref = row["record_ref"]
        if not isinstance(plan_unit_id, str) or not plan_unit_id or not isinstance(record_ref, str) or not record_ref:
            continue
        if row["risky"] is True and plan_unit_id not in units:
            problems.append({"code": "unit_missing", "plan_unit_id": plan_unit_id})
            continue
        if row["risky"] is True:
            skipped_risky += 1
            existing = existing_by_unit.get(plan_unit_id)
            if existing is not None and existing.get("state") != "proposed":
                problems.append(
                    {"code": "risky_unit_has_item", "plan_unit_id": plan_unit_id, "state": existing.get("state")}
                )
            elif existing is not None:
                dropped_risky.add(plan_unit_id)
            continue
        if row["risky"] is not False:
            continue
        unit = units.get(plan_unit_id)
        if unit is None:
            problems.append({"code": "unit_missing", "plan_unit_id": plan_unit_id})
            continue
        if unit.get("status") != "accepted":
            problems.append({"code": "unit_not_accepted", "plan_unit_id": plan_unit_id, "status": unit.get("status")})
            continue
        if not isinstance(unit.get("owner_doc"), str) or not unit["owner_doc"]:
            problems.append({"code": "unit_missing_owner_doc", "plan_unit_id": plan_unit_id})
            continue
        if plan_unit_id not in findings:
            problems.append({"code": "no_open_completeness_finding", "plan_unit_id": plan_unit_id})
            continue
        unreviewed = [c for c in (unit.get("acceptance_criteria") or []) if not PLACEHOLDER_RE.search(str(c))]
        if unreviewed and plan_unit_id not in reviewed_placeholder:
            problems.append({"code": "criteria_not_placeholder", "plan_unit_id": plan_unit_id, "criteria": unreviewed})
            continue
        found = finding_units.get(plan_unit_id)
        if found is None or criteria_hash(found.get("acceptance_criteria") or []) != criteria_hash(
            unit.get("acceptance_criteria") or []
        ):
            # PWIZ-112: an item is generated only while the unit's criteria are still the placeholder-only
            # criteria its completeness finding recorded (the finding index is the scan's base index).
            problems.append({"code": "criteria_changed_since_finding", "plan_unit_id": plan_unit_id})
            continue
        existing = existing_by_unit.get(plan_unit_id)
        if existing is not None and existing.get("state") == "lapsed" and args.repropose_lapsed:
            pass
        elif existing is not None and existing.get("state") != "proposed":
            problems.append(
                {"code": "unit_item_not_proposed", "plan_unit_id": plan_unit_id, "state": existing.get("state")}
            )
            continue
        evidence_refs = list(dict.fromkeys(list(args.evidence) + [record_ref]))
        finding_ref = f"{args.finding_source}#{plan_unit_id}"
        evidence_refs = list(dict.fromkeys(evidence_refs + [finding_ref]))
        items.append(build_item(unit, record_ref, evidence_refs, finding_ref))

    if problems:
        summary = {
            "status": "refused",
            "mode": "build",
            "write": False,
            "proposed": 0,
            "skipped_risky": skipped_risky,
            "refused": len(problems),
            "problems": problems,
        }
        print(json.dumps(summary, indent=2))
        return 2

    summary = {
        "status": "ok",
        "mode": "build",
        "write": args.write,
        "proposed": len(items),
        "skipped_risky": skipped_risky,
        "refused": 0,
        "replaced": sorted(item["plan_unit_id"] for item in items if item["plan_unit_id"] in existing_by_unit),
        "dropped_risky_proposals": sorted(dropped_risky),
    }
    new_by_unit = {item["plan_unit_id"]: item for item in items}
    kept = [
        item
        for item in registry["items"]
        if not (isinstance(item, dict) and (item.get("plan_unit_id") in new_by_unit or item.get("plan_unit_id") in dropped_risky))
    ]
    registry["items"] = sorted(kept + items, key=lambda item: item.get("plan_unit_id", ""))
    findings = precheck(registry, args.index)
    if findings:
        return refuse_on_findings("build", findings)
    if not args.write:
        summary["changes"] = {"items": items}
        print(json.dumps(summary, indent=2))
        return 0
    write_registry(registry, args.registry)
    print(json.dumps(summary, indent=2))
    return run_checker(args.registry, args.index)


LIST_SCHEMA_ID = "pm.deferred_acceptance_criteria_list.v1"
# Wording of the plan migration's placeholder criteria families (governance, lineage, ownership and no-WorkNode
# statements). A criterion matching none of these is treated as a possible real criterion: its unit is refused unless
# a person reviewed it as placeholder-only and listed it in --reviewed-placeholder.
PLACEHOLDER_RE = re.compile(
    r"(traceab|preserv|lossless|exact[- ](token|text)|source[ _-]?lineage|source spans?|NodeSeed|WorkNode|owner doc|"
    r"owner boundar|remains? (the )?owner|retain\w* .*ownership|ContractRef|PlanUnit|mirror coverage|Phase 2B|"
    r"coverage map|split_recommended|migration|bridge|compatibility|canonical|retired|audit|plan (examples?|evidence)|"
    r"source (body|atom|evidence|fields)|not (treated|promoted|executable|required|created|compressed|split)|"
    r"does not (become|create|own|re-own|redefine|mandate)|do not (create|own|re-own|redefine)|"
    r"must not (create|redefine)|remain\w* (explicit|aligned|visible|available|traceable|a high-level|extraction|live|"
    r"scoped|represented|illustrative|evidence|examples|residual|future|a consumer|consumer|normative|addressable)|"
    r"consumer (projection|surface)|explicitly scoped|reference lineage|owner adoption|without creating|"
    r"represented without|executable|re-own|defers? full contracts|reinforces existing|redefine MVP scope|"
    r"MVP remains defined)",
    re.I,
)
BASE_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def list_hash(entries: list[dict[str, Any]]) -> str:
    """SHA-256 of an approval list: one line per unit, '<id> <canonical_text_sha256> <acceptance_criteria_sha256>'."""
    return sha256_text(
        "".join(
            f"{e['plan_unit_id']} {e['canonical_text_sha256']} {e['acceptance_criteria_sha256']}\n" for e in entries
        )
    )


def refused(mode: str, problems: list[dict[str, Any]]) -> int:
    print(json.dumps({"status": "refused", "mode": mode, "write": False, "refused": len(problems), "problems": problems}, indent=2))
    return 2


def cmd_export_list(args: argparse.Namespace) -> int:
    """Write the immutable list an approver is shown: every proposed item's unit id and hashes, at a named base."""
    registry = load_registry(args.registry)
    if isinstance(registry, int):
        return registry
    if not BASE_COMMIT_RE.match(args.base_commit or ""):
        return fail_input("--base-commit must be a full 40-character commit id")
    proposed = sorted(
        (i for i in registry["items"] if isinstance(i, dict) and i.get("state") == "proposed"),
        key=lambda i: i["plan_unit_id"],
    )
    if not proposed:
        return refused("export_list", [{"code": "no_proposed_items"}])
    entries = [
        {k: i[k] for k in ("plan_unit_id", "canonical_text_sha256", "acceptance_criteria_sha256")} for i in proposed
    ]
    doc = {"schema_id": LIST_SCHEMA_ID, "base_commit": args.base_commit, "units": entries, "list_sha256": list_hash(entries)}
    args.export_list.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": "export_list", "units": len(entries), "list_sha256": doc["list_sha256"],
                      "path": str(args.export_list)}, indent=2))
    return 0


def cmd_approve(args: argparse.Namespace) -> int:
    registry = load_registry(args.registry)
    if isinstance(registry, int):
        return registry
    try:
        listed = read_json(args.approved_list)
    except (OSError, json.JSONDecodeError) as exc:
        return fail_input(str(exc))
    problems: list[dict[str, Any]] = []
    if not isinstance(listed, dict) or listed.get("schema_id") != LIST_SCHEMA_ID or not isinstance(listed.get("units"), list):
        return refused("approve", [{"code": "approved_list_malformed"}])
    entries = listed["units"]
    if not BASE_COMMIT_RE.match(str(listed.get("base_commit") or "")):
        problems.append({"code": "approved_list_base_commit_invalid"})
    actual = list_hash(entries)
    try:
        card_text = args.decision_card.read_text(encoding="utf-8")
    except OSError as exc:
        return fail_input(str(exc))
    if actual not in card_text:
        problems.append({"code": "decision_card_does_not_show_list", "decision_card": str(args.decision_card)})
    if actual != args.expected_list_sha256 or actual != listed.get("list_sha256"):
        problems.append({"code": "approved_list_not_the_one_shown", "expected": args.expected_list_sha256, "actual": actual})
    ids = [e.get("plan_unit_id") for e in entries]
    if ids != sorted(ids) or len(set(ids)) != len(ids):
        problems.append({"code": "approved_list_ids_not_sorted_unique"})
    by_unit = {i.get("plan_unit_id"): i for i in registry["items"] if isinstance(i, dict)}
    # A listed unit with no proposed item (for example one a later risk sort moved to risky) drops out of the
    # approval: the approval still records the whole list it was shown, and approves only what is still proposed.
    dropped = [e.get("plan_unit_id") for e in entries if by_unit.get(e.get("plan_unit_id"), {}).get("state") != "proposed"]
    if problems:
        return refused("approve", problems)
    numbers = [int(m.group(1)) for a in registry["approvals"] if isinstance(a, dict)
               for m in [APPROVAL_ID_RE.match(str(a.get("approval_id") or ""))] if m]
    next_number = max(numbers, default=0) + 1
    if next_number > 999:
        return refused("approve", [{"code": "approval_id_exhausted"}])
    approval_id = f"dac-approval-{next_number:03d}"
    approval = {
        "approval_id": approval_id,
        "approver": args.approver,
        "approval_ref": args.approval_ref,
        "approval_words": args.approval_words,
        "approved_at_utc": args.approved_at,
        "base_commit": listed["base_commit"],
        "plan_unit_ids": ids,
        "plan_unit_ids_sha256": unit_ids_hash(ids),
        "unit_hashes": entries,
        "list_sha256": actual,
    }
    approved, changed = [], []
    for e in entries:
        if e["plan_unit_id"] in dropped:
            continue
        item = by_unit[e["plan_unit_id"]]
        if (item["canonical_text_sha256"], item["acceptance_criteria_sha256"]) == (
            e["canonical_text_sha256"], e["acceptance_criteria_sha256"]):
            item["state"] = "approved"
            item["approval_id"] = approval_id
            approved.append(e["plan_unit_id"])
        else:
            changed.append(e["plan_unit_id"])
    registry["approvals"].append(approval)
    summary = {"status": "ok", "mode": "approve", "write": args.write, "approval_id": approval_id,
               "approved": len(approved), "refused": 0,
               "not_approved_unit_changed_since_shown": changed,
               "dropped_not_proposed": dropped}
    findings = precheck(registry, args.index)
    if findings:
        return refuse_on_findings("approve", findings)
    if not args.write:
        print(json.dumps(summary, indent=2))
        return 0
    write_registry(registry, args.registry)
    print(json.dumps(summary, indent=2))
    return run_checker(args.registry, args.index)


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description=__doc__.splitlines()[0])
    parser.add_argument("--sort", type=Path, help="JSON array of risk-sort rows")
    parser.add_argument("--evidence", action="append", default=[], help="evidence ref; repeatable")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--write", action="store_true", help="write the registry; default prints the change only")
    parser.add_argument("--approve", action="store_true", help="approve every currently proposed item instead of building")
    parser.add_argument("--approver")
    parser.add_argument("--approval-ref")
    parser.add_argument("--approval-words")
    parser.add_argument("--approved-at", metavar="YYYY-MM-DDTHH:MM:SSZ")
    parser.add_argument("--approved-list", type=Path, help="with --approve: the immutable list file the approver was shown (--export-list)")
    parser.add_argument("--expected-list-sha256", help="with --approve: the list SHA-256 the approver's decision shows")
    parser.add_argument("--export-list", type=Path, help="write the list of proposed units and hashes an approver is shown")
    parser.add_argument("--base-commit", help="with --export-list: the full commit the hashes were taken at")
    parser.add_argument("--finding-index", type=Path, help="with --sort: plan_units.jsonl at the completeness scan's base")
    parser.add_argument("--findings", type=Path, help="with --sort: JSON list of unit ids with an open kind-4 completeness finding")
    parser.add_argument("--reviewed-placeholder", type=Path, help="with --sort: JSON object {unit id: reason} of units a person reviewed as placeholder-only")
    parser.add_argument("--decision-card", type=Path, help="with --approve: the decision card file, which must show the list SHA-256")
    parser.add_argument("--finding-source", help="with --sort: the completeness scan's finding source, e.g. a COUNT.md path and SHA-256")
    parser.add_argument("--repropose-lapsed", action="store_true", help="let a sort row re-propose a lapsed item with its unit's current hashes")
    args = parser.parse_args(argv)
    if args.approve:
        if args.sort is not None:
            return fail_input("--sort cannot be combined with --approve")
        missing = [
            flag
            for flag, value in (
                ("--approver", args.approver),
                ("--approval-ref", args.approval_ref),
                ("--approval-words", args.approval_words),
                ("--approved-at", args.approved_at),
                ("--approved-list", args.approved_list),
                ("--expected-list-sha256", args.expected_list_sha256),
                ("--decision-card", args.decision_card),
            )
            if not value
        ]
        if missing:
            return fail_input("missing required with --approve: " + " ".join(missing))
        if not APPROVED_AT_RE.match(args.approved_at):
            return fail_input("--approved-at must be YYYY-MM-DDTHH:MM:SSZ")
        return cmd_approve(args)
    if args.export_list is not None:
        return cmd_export_list(args)
    if args.sort is None:
        return fail_input("--sort is required unless --approve is given")
    if not args.evidence:
        return fail_input("at least one --evidence is required")
    if args.finding_index is None or not args.finding_source or args.findings is None:
        return fail_input("--finding-index, --findings and --finding-source are required with --sort")
    if any(not evidence for evidence in args.evidence):
        return fail_input("--evidence refs must be non-empty")
    return cmd_build(args)


if __name__ == "__main__":
    sys.exit(main())
