from __future__ import annotations

from collections import Counter
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
from typing import Any


Record = dict[str, Any]
TERMINAL = {"passed", "failed", "skipped", "cancelled", "inconclusive"}


def digest(value: Any) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def observations(entry: Record) -> list[Record]:
    return [dict(entry, observation_id=entry["check_id"]), *entry["additional_observations"]]


def duplicates(values) -> set[str]:
    return {key for key, count in Counter(values).items() if count > 1}


def request_errors(request: Record) -> list[str]:
    binding = request["test_binding"]
    if "check_entries" not in binding:
        return []
    errors = []
    card = request["unit_stage_card"]
    node = card["worknode_ref"]
    entries = binding["check_entries"]
    for field in ("acceptance_item_ref", "check_id"):
        for key in sorted(duplicates(entry[field] for entry in entries)):
            errors.append(f"{node} duplicate {field} {key}")
    test_ids = binding["generated_test_ids"] + binding["reused_test_ids"]
    if duplicates(test_ids):
        errors.append(f"{node} duplicate test ID in generated or reused tests")
    for entry in entries:
        item = entry["acceptance_item_ref"]
        journey = entry.get("journey")
        if journey and (card["feature_ref"] != journey["feature_ref"] or node in journey["sibling_request_refs"]):
            errors.append(f"{item} wrong feature or self-dependent journey")
        if "not_run_ref" in entry:
            if request["status"] != "blocked" or entry["blocker_ref"] not in request.get("blocker_refs", []):
                errors.append(f"{item} missing unreachable surface block")
            continue
        parts = observations(entry)
        if duplicates(part["observation_id"] for part in parts):
            errors.append(f"{item} duplicate observation ID")
        for observation in parts:
            for field, allowed in (
                ("test_id", test_ids),
                ("completion_command", binding["completion_commands"]),
                ("required_artifact", binding["expected_artifacts"]),
            ):
                if observation[field] not in allowed:
                    errors.append(f"{item} unbound {field} on {observation['observation_id']}")
    return errors


def receipt_errors(receipt: Record) -> list[str]:
    if "status" not in receipt:
        return []
    errors = []
    if receipt["receipt_id"] == receipt["test_run_id"]:
        errors.append("receipt and run identities must differ")
    if receipt.get("visual_artifact_refs", receipt["visual_evidence_refs"]) != receipt["visual_evidence_refs"]:
        errors.append("visual evidence aliases differ")
    if "host" in receipt and "cleanup_receipt_ref" in receipt:
        if receipt["host"]["cleanup_receipt_ref"] != receipt["cleanup_receipt_ref"]:
            errors.append("artifact disposition and host cleanup differ")
    try:
        times = [datetime.fromisoformat(receipt[f].replace("Z", "+00:00"))
                 for f in ("started_at_utc", "ended_at_utc") if receipt[f] is not None]
        if any(stamp.utcoffset() is None or stamp.utcoffset().total_seconds() != 0 for stamp in times):
            errors.append("receipt times must use UTC")
        elif times[-1] < times[0]:
            errors.append("receipt end precedes start")
    except ValueError:
        errors.append("invalid receipt time")
    return errors


def assignment_errors(requests: list[Record], source: Record, phases: list[str]) -> list[str]:
    errors = []
    roster = source["units"]
    if not roster or not requests:
        return ["missing approved unit roster or requests"]
    nodes = {}
    entries = {}
    global_checks = set()
    for request in requests:
        card = request.get("unit_stage_card")
        if not card:
            errors.append("missing build-practice card on scoped request")
            continue
        node = card["worknode_ref"]
        if node in nodes or node not in roster:
            errors.append(f"{node} duplicate or unknown unit")
            continue
        nodes[node] = request
        frozen = roster[node]
        if card["plan_snapshot_ref"] != source["plan_snapshot_ref"]:
            errors.append(f"{node} wrong plan snapshot")
        for field in ("unit_stage_card", "feature_folder", "source_plan_unit_ids", "source_acceptance_unit_ids", "ordering"):
            if request[field] != frozen[field]:
                errors.append(f"{node} changed {field}")
        if not set(frozen["ordering"]["depends_on"]).issubset(request["dependency_refs"]):
            errors.append(f"{node} missing dependency reference")
        if not set(card["rule_fixture_refs"]).issubset(request["test_binding"]["generated_test_ids"]):
            errors.append(f"{node} missing rule test")
        errors.extend(request_errors(request))
        for entry in request["test_binding"]["check_entries"]:
            item = entry["acceptance_item_ref"]
            if item in entries or entry["check_id"] in global_checks:
                errors.append(f"{item} acceptance item or check bound more than once")
            entries[item] = node, entry
            global_checks.add(entry["check_id"])
    missing = set(roster) - set(nodes)
    for node in sorted(missing):
        errors.append(f"{node} missing request")
    approved = source["items"]
    for item in sorted(set(approved) | set(entries)):
        if item not in entries:
            errors.append(f"{item} missing check")
        elif item not in approved:
            errors.append(f"{item} unknown item")
        else:
            node, entry = entries[item]
            if node != approved[item]["worknode_ref"] or entry != approved[item]["binding"]:
                errors.append(f"{item} differs from accepted assignment or proof")
    if errors:
        return errors
    edges = {}
    by_feature = {}
    journeys = {}
    for node, request in nodes.items():
        card = request["unit_stage_card"]
        feature = card["feature_ref"]
        by_feature.setdefault(feature, set()).add(node)
        order = request["ordering"]
        edges[node] = set(order["depends_on"]) | set(order["required_before_start"]) | set(order["required_before_completion"])
        driver = card["driver"]
        if driver["kind"] == "prerequisite":
            dep = driver["driver_request_ref"]
            if dep not in nodes or nodes[dep]["unit_stage_card"]["driver"]["kind"] != "driver_unit":
                errors.append(f"{node} unknown driver unit")
            elif dep not in set(order["depends_on"]) | set(order["required_before_start"]):
                errors.append(f"{node} driver must precede use")
        for entry in request["test_binding"]["check_entries"]:
            if "journey" in entry:
                journeys.setdefault(feature, []).append((node, entry))
    try:
        tuple(TopologicalSorter(edges).static_order())
    except CycleError:
        errors.append("cycle in request ordering")
    for feature, group in by_feature.items():
        if feature not in source["features"]:
            errors.append(f"{feature} unknown feature")
            continue
        assigned = journeys.get(feature, [])
        expected = source["features"][feature]["journey_item_ref"]
        if expected is None:
            if assigned or len(group) > 1:
                errors.append(f"{feature} missing or unexpected journey")
            continue
        if len(assigned) != 1 or assigned[0][1]["acceptance_item_ref"] != expected:
            errors.append(f"{expected} expected one journey owner")
            continue
        node, entry = assigned[0]
        siblings = group - {node}
        if set(entry["journey"]["sibling_request_refs"]) != siblings or not siblings.issubset(edges[node]):
            errors.append(f"{expected} journey must follow every sibling")
        for sibling in siblings:
            before = nodes[sibling]["ordering"]["build_phase"]
            after = nodes[node]["ordering"]["build_phase"]
            if phases.index(before) > phases.index(after):
                errors.append(f"{expected} phase order conflict with {sibling}")
    return errors


def project_status(receipt: Record) -> Record:
    status = receipt["status"]
    return {"receipt_id": receipt["receipt_id"], "test_run_id": receipt["test_run_id"],
            "status": status, "terminal": status in TERMINAL,
            "receipt_sha256": digest(receipt)}


def proof_errors(receipt: Record, request: Record, entry: Record, accepted: Record, builds: Record) -> list[str]:
    item = entry["acceptance_item_ref"]
    execution = receipt.get("check_execution")
    if "not_run_ref" in entry or not execution or receipt.get("status") != "passed":
        return [f"{item} missing executed passing check"]
    errors = receipt_errors(receipt)
    card = request["unit_stage_card"]
    node = card["worknode_ref"]
    if request["status"] != "accepted_by_executor":
        errors.append(f"{item} request not accepted for execution")
    if entry not in request["test_binding"]["check_entries"]:
        errors.append(f"{item} request does not own this entry")
    sessions = (accepted["writer_session_ref"], accepted["reviewer_session_ref"])
    if not all(isinstance(s, str) and s.strip() for s in sessions) or sessions[0] == sessions[1] or accepted["accepted"] is not True:
        errors.append(f"{item} missing independent acceptance")
    if accepted["binding_sha256"] != digest(entry):
        errors.append(f"{item} accepted entry changed")
    if accepted["plan_snapshot_ref"] != card["plan_snapshot_ref"] or accepted["worknode_ref"] != node or accepted["item_ref"] != item:
        errors.append(f"{item} wrong acceptance identity")
    handoff = receipt["handoff"]
    if handoff["row_id"] != "H-012" or "test_run_receipt" not in handoff["schema_payload"] or handoff["receipt"] != receipt["receipt_id"]:
        errors.append(f"{item} wrong receipt handoff")
    for field in ("test_strategy_ref", "automation_surface", "test_level", "test_case_refs", "generated_test_ids", "reused_test_ids"):
        if accepted[field] != receipt[field]:
            errors.append(f"{item} execution differs from accepted {field}")
    for field in ("generated_test_ids", "reused_test_ids"):
        if not set(receipt[field]).issubset(request["test_binding"][field]):
            errors.append(f"{item} {field} provenance differs")
    siblings = entry.get("journey", {}).get("sibling_request_refs", [])
    for n in [node, *siblings]:
        build = builds.get(n)
        if not build or not build.get("build_ref") or not build.get("output_ref") or not build.get("builder_sessions"):
            return [f"{item} incomplete independent build record for {n}"]
    if receipt["target_ref"] != builds[node]["target_ref"]:
        errors.append(f"{item} wrong build target")
    expected = {
        "check_id": entry["check_id"], "acceptance_item_ref": item, "worknode_ref": node,
        "accepted_check_ref": accepted["accepted_check_ref"], "accepted_check_sha256": accepted["accepted_check_sha256"],
        "build_ref": builds[node]["build_ref"],
    }
    for field, value in expected.items():
        if execution[field] != value:
            errors.append(f"{item} wrong {field}")
    if receipt["verification_command"] != entry["completion_command"]:
        errors.append(f"{item} wrong verification command")
    if receipt["passed_count"] < 1 or any(receipt[field] for field in ("skipped_count", "failed_count", "error_count")):
        errors.append(f"{item} counts do not prove a pass")
    if receipt["automation_surface"] == "none" or receipt["test_level"] in ("unit", "manual_blocked"):
        errors.append(f"{item} missing real surface")
    actual = execution["observations"]
    if duplicates(row["observation_id"] for row in actual):
        errors.append(f"{item} duplicate observations")
    observed = {row["observation_id"]: row for row in actual}
    required = observations(entry)
    if set(observed) != {part["observation_id"] for part in required}:
        errors.append(f"{item} observation roster differs")
    for part in required:
        label = part["observation_id"]
        row = observed.get(label)
        if row is None:
            continue
        for field in ("test_id", "surface", "completion_command", "required_artifact"):
            if row[field] != part[field]:
                errors.append(f"{item} changed {label} {field}")
        if part["test_id"] not in receipt["generated_test_ids"] + receipt["reused_test_ids"]:
            errors.append(f"{item} unknown test {label}")
        artifact = part["required_artifact"]
        if artifact not in receipt["expected_artifacts"] or artifact not in row["evidence_refs"]:
            errors.append(f"{item} missing artifact {artifact}")
        if not set(row["evidence_refs"]).issubset(receipt["evidence_refs"]):
            errors.append(f"{item} missing retained evidence {label}")
    joined = execution["joined_outputs"]
    if duplicates(row["worknode_ref"] for row in joined):
        errors.append(f"{item} duplicate joined outputs")
    if {row["worknode_ref"]:row["output_ref"] for row in joined} != {n:builds[n]["output_ref"] for n in siblings}:
        errors.append(f"{item} joined outputs differ from completed builds")
    if siblings:
        for n in [node, *siblings]:
            if execution["session_ref"] in builds[n]["builder_sessions"]:
                errors.append(f"{item} journey verifier built {n}")
    return errors
