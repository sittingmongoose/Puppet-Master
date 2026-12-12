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


def filled(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def utc(value: Any) -> datetime:
    if not filled(value):
        raise ValueError("missing timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None or result.utcoffset().total_seconds() != 0:
        raise ValueError("expected UTC timestamp")
    return result


def resolves_exception(source: Record, request: Record, entry: Record) -> bool:
    overrides = source.get("testing_policy_overrides")
    key = entry.get("testing_policy_override_ref")
    if not filled(key) or not isinstance(overrides, dict):
        return False
    record = overrides.get(key)
    if not isinstance(record, dict) or record.get("approved_by_user") is not True:
        return False
    expected = {
        "project_ref": source.get("project_ref"), "plan_snapshot_ref": source["plan_snapshot_ref"],
        "worknode_ref": request["unit_stage_card"]["worknode_ref"],
        "source_plan_unit_ids": request["source_plan_unit_ids"],
        "acceptance_item_ref": entry["acceptance_item_ref"], "surface": entry["surface"],
        "capability_ref": entry["blocker_ref"], "not_run_ref": entry["not_run_ref"], "status": "active",
    }
    if not filled(expected["project_ref"]) or any(record.get(k) != v for k, v in expected.items()):
        return False
    if not all(filled(record.get(k)) for k in ("approver_ref", "reason", "risk", "redaction_profile_ref")):
        return False
    evidence = record.get("evidence_refs")
    if not isinstance(evidence, list) or not evidence or not all(map(filled, evidence)):
        return False
    try:
        now = utc(source.get("current_at_utc"))
        if utc(record.get("approved_at_utc")) > now:
            return False
        if "expires_at_utc" in record:
            return now < utc(record["expires_at_utc"])
        return filled(record.get("reopen_condition_ref"))
    except ValueError:
        return False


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
            if "testing_policy_override_ref" in entry:
                if entry["blocker_ref"] in request.get("blocker_refs", []) and request["status"] != "blocked":
                    errors.append(f"{item} unresolved capability blocker")
            elif request["status"] != "blocked" or entry["blocker_ref"] not in request.get("blocker_refs", []):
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
    if not isinstance(source, dict) or not filled(source.get("plan_snapshot_ref")):
        return ["missing approved source snapshot"]
    for group in ("units", "items", "features"):
        records = source.get(group)
        if not isinstance(records, dict) or any(not filled(k) or not isinstance(v, dict) for k, v in records.items()):
            return [f"invalid approved {group} roster"]
    for key, feature in source["features"].items():
        if "journey_item_ref" not in feature or not (feature["journey_item_ref"] is None or filled(feature["journey_item_ref"])):
            return [f"{key} missing journey decision"]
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
            if request[field] != frozen.get(field):
                errors.append(f"{node} changed {field}")
        if not set(request["ordering"]["depends_on"]).issubset(request["dependency_refs"]):
            errors.append(f"{node} missing dependency reference")
        if not set(card["rule_fixture_refs"]).issubset(request["test_binding"]["generated_test_ids"]):
            errors.append(f"{node} missing rule test")
        if not set(card.get("reused_oracle_refs", [])).issubset(request["test_binding"]["reused_test_ids"]):
            errors.append(f"{node} missing reused rule oracle")
        if request.get("blocker_refs") and request["status"] == "accepted_by_executor":
            errors.append(f"{node} accepted with an outstanding blocker")
        errors.extend(request_errors(request))
        for entry in request["test_binding"]["check_entries"]:
            item = entry["acceptance_item_ref"]
            if "testing_policy_override_ref" in entry and not resolves_exception(source, request, entry):
                errors.append(f"{item} invalid or expired testing policy override")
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
            if node != approved[item].get("worknode_ref") or entry != approved[item].get("binding"):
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
            elif driver["command"] != nodes[dep]["unit_stage_card"]["driver"]["command"]:
                errors.append(f"{node} driver command differs")
            elif dep not in set(order["depends_on"]) | set(order["required_before_start"]):
                errors.append(f"{node} driver must precede use")
        for entry in request["test_binding"]["check_entries"]:
            if "journey" in entry:
                journeys.setdefault(feature, []).append((node, entry))
    try:
        tuple(TopologicalSorter(edges).static_order())
    except CycleError:
        errors.append("cycle in request ordering")
    for feature in sorted(set(source["features"]) - by_feature.keys()):
        errors.append(f"{feature} missing requests for approved feature")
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


def project_statuses(source: Record, current: list[tuple[str, Record]]) -> Record:
    units = {unit: [] for unit in source["units"]}
    features = {feature: [] for feature in source["features"]}
    summary = []
    seen = {}
    receipt_ids = set()
    for unit, receipt in current:
        feature = source["units"][unit]["unit_stage_card"]["feature_ref"]
        if receipt["status"] not in TERMINAL | {"queued", "running", "blocked"}:
            raise ValueError("unknown run status")
        if receipt.get("check_execution", {}).get("worknode_ref", unit) != unit:
            raise ValueError("run belongs to another unit")
        row = dict(project_status(receipt), worknode_ref=unit, feature_ref=feature)
        run = row["test_run_id"]
        if seen.get(run) == row:
            continue
        if run in seen or row["receipt_id"] in receipt_ids:
            raise ValueError("ambiguous current run or receipt identity")
        seen[run] = row
        receipt_ids.add(row["receipt_id"])
        units[unit].append(row)
        features[feature].append(row)
        summary.append(row)
    return {"units": units, "features": features, "summary": summary}


def sequence(value: Any) -> bool:
    return type(value) is int and value >= 0


def final_build(build: Any) -> bool:
    if not isinstance(build, dict) or build.get("status") not in ("completed", "final"):
        return False
    builders = build.get("builder_sessions")
    if not isinstance(builders, list) or not builders or not all(map(filled, builders)):
        return False
    return (all(filled(build.get(k)) for k in ("build_ref", "output_ref", "target_ref", "baseline_ref"))
            and sequence(build.get("started_sequence")) and sequence(build.get("final_sequence"))
            and build["started_sequence"] < build["final_sequence"])


def completed_build(build: Any, node: str) -> bool:
    if not final_build(build) or build["status"] != "completed":
        return False
    record = build.get("completion")
    return (isinstance(record, dict) and filled(record.get("receipt_ref")) and record.get("status") == "completed"
            and record.get("worknode_ref") == node and record.get("build_ref") == build["build_ref"]
            and record.get("output_ref") == build["output_ref"] and sequence(record.get("sequence"))
            and build["final_sequence"] < record["sequence"])


def driver_ready(driver: Record, node: str, accepted: Record, builds: Record) -> bool:
    kind = driver["kind"]
    if kind in ("driver_unit", "not_applicable"):
        return "driver_proof_ref" in accepted and accepted["driver_proof_ref"] is None
    if kind not in ("prerequisite", "proven"):
        return False
    owner = driver.get("driver_request_ref", node)
    build = builds.get(owner)
    if not isinstance(build, dict):
        return False
    record = build.get("driver_proof")
    if not isinstance(record, dict) or record.get("passed") is not True or record.get("command") != driver["command"]:
        return False
    if not filled(record.get("proof_ref")) or record["proof_ref"] != accepted.get("driver_proof_ref"):
        return False
    if not sequence(record.get("sequence")) or record["sequence"] >= accepted["accepted_sequence"]:
        return False
    if kind == "proven":
        return record["proof_ref"] == driver["proof_ref"]
    return (completed_build(build, owner) and record.get("build_ref") == build["build_ref"]
            and build["final_sequence"] < record["sequence"] <= build["completion"]["sequence"]
            < accepted["accepted_sequence"])


def build_errors(card: Record, siblings: list[str], execution: Record, accepted: Record, builds: Record) -> list[str]:
    node = card["worknode_ref"]
    item = execution["acceptance_item_ref"]
    driver = card["driver"]
    if not sequence(accepted.get("accepted_sequence")) or not sequence(execution.get("replay_sequence")):
        return [f"{item} missing ordered acceptance or replay"]
    start = accepted["accepted_sequence"]
    end = execution["replay_sequence"]
    expected = {}
    receipts = set()
    for n in [node, *siblings]:
        build = builds.get(n)
        if not final_build(build):
            return [f"{item} incomplete independent build record for {n}"]
        if build["final_sequence"] >= end:
            return [f"{item} replay precedes final build for {n}"]
        if n != driver.get("driver_request_ref") and start >= build["started_sequence"]:
            return [f"{item} late acceptance for {n}"]
        if n == node:
            if accepted.get("baseline_ref") != build["baseline_ref"]:
                return [f"{item} baseline changed"]
            if build["status"] == "completed" and (not completed_build(build, n) or end >= build["completion"]["sequence"]):
                return [f"{item} owner completion not bound to this run"]
            continue
        if not completed_build(build, n) or build["completion"]["sequence"] >= end:
            return [f"{item} sibling not complete before replay for {n}"]
        receipt = build["completion"]["receipt_ref"]
        if receipt in receipts:
            return [f"{item} reused completion receipt for {n}"]
        receipts.add(receipt)
        expected[n] = {"output_ref": build["output_ref"], "build_ref": build["build_ref"],
                       "worknode_ref": n, "completion_receipt_ref": receipt}
    joined = execution["joined_outputs"]
    if len(joined) != len(expected) or {row["worknode_ref"]: row for row in joined} != expected:
        return [f"{item} joined outputs differ from completed builds"]
    if not driver_ready(driver, node, accepted, builds):
        return [f"{item} missing prior driver proof"]
    return []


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
    if not isinstance(accepted, dict) or not isinstance(builds, dict):
        return [f"{item} incomplete acceptance or build record"]
    if not all(filled(accepted.get(k)) for k in ("writer_session_ref", "reviewer_session_ref", "accepted_check_ref")):
        return [f"{item} missing acceptance authority"]
    sessions = (accepted["writer_session_ref"], accepted["reviewer_session_ref"])
    if sessions[0] == sessions[1] or accepted.get("accepted") is not True:
        errors.append(f"{item} missing independent acceptance")
    if accepted.get("binding_sha256") != digest(entry):
        errors.append(f"{item} accepted entry changed")
    inputs = execution["execution_inputs"]
    if inputs != accepted.get("execution_inputs") or duplicates(h["ref"] for h in inputs["helper_refs"]):
        errors.append(f"{item} changed program, harness or helpers")
    proof_hash = digest({"binding": entry, "execution_inputs": inputs})
    if accepted.get("accepted_check_sha256") != proof_hash:
        errors.append(f"{item} stale accepted proof digest")
    if accepted.get("plan_snapshot_ref") != card["plan_snapshot_ref"] or accepted.get("worknode_ref") != node or accepted.get("item_ref") != item:
        errors.append(f"{item} wrong acceptance identity")
    handoff = receipt["handoff"]
    if handoff["row_id"] != "H-012" or "test_run_receipt" not in handoff["schema_payload"] or handoff["receipt"] != receipt["receipt_id"]:
        errors.append(f"{item} wrong receipt handoff")
    for field in ("test_strategy_ref", "automation_surface", "test_level", "test_case_refs", "generated_test_ids", "reused_test_ids"):
        if accepted.get(field) != receipt[field]:
            errors.append(f"{item} execution differs from accepted {field}")
    for field in ("generated_test_ids", "reused_test_ids"):
        if not set(receipt[field]).issubset(request["test_binding"][field]):
            errors.append(f"{item} {field} provenance differs")
    siblings = entry.get("journey", {}).get("sibling_request_refs", [])
    order_errors = build_errors(card, siblings, execution, accepted, builds)
    if order_errors:
        return errors + order_errors
    if receipt["target_ref"] != builds[node]["target_ref"]:
        errors.append(f"{item} wrong build target")
    expected = {
        "check_id": entry["check_id"], "acceptance_item_ref": item, "worknode_ref": node,
        "accepted_check_ref": accepted["accepted_check_ref"], "accepted_check_sha256": proof_hash,
        "baseline_ref": accepted["baseline_ref"], "driver_proof_ref": accepted["driver_proof_ref"],
        "build_ref": builds[node]["build_ref"],
    }
    for field, value in expected.items():
        if execution[field] != value:
            errors.append(f"{item} wrong {field}")
    if receipt["verification_command"] != entry["completion_command"]:
        errors.append(f"{item} wrong verification command")
    distinct = {row["test_id"] for row in observations(entry)}
    if receipt["passed_count"] < len(distinct) or any(receipt[k] for k in ("failure_refs", "skipped_count", "failed_count", "error_count")):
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
    if siblings:
        for n in [node, *siblings]:
            if execution["session_ref"] in builds[n]["builder_sessions"]:
                errors.append(f"{item} journey verifier built {n}")
    return errors
