from __future__ import annotations

from collections import Counter
from copy import deepcopy
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
import re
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
    return isinstance(value, str) and bool(value) and value == value.strip()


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
        "status": "active", "truthful_result_label": "completed_with_approved_verification_exception",
    }
    if not filled(expected["project_ref"]) or any(record.get(k) != v for k, v in expected.items()):
        return False
    scope = {
        "worknode_ref": request["unit_stage_card"]["worknode_ref"],
        "source_plan_unit_ids": request["source_plan_unit_ids"],
        "acceptance_item_ref": entry["acceptance_item_ref"], "surface": entry["surface"],
        "capability_ref": entry["blocker_ref"], "not_run_ref": entry["not_run_ref"],
    }
    if "scope_entries" in record:
        entries = record["scope_entries"]
        if (not isinstance(entries, list) or any(k in record for k in scope)
                or any(not isinstance(row, dict) or set(row) != set(scope) for row in entries)):
            return False
        seen = set()
        for row in entries:
            ids = row["source_plan_unit_ids"]
            if (not isinstance(ids, list) or not ids or not all(map(filled, ids)) or duplicates(ids)
                    or not all(filled(row[k]) for k in scope if k != "source_plan_unit_ids")):
                return False
            name = row["acceptance_item_ref"]
            if name in seen:
                return False
            seen.add(name)
            item = source["items"].get(name)
            unit = source["units"].get(row["worknode_ref"])
            if (not isinstance(item, dict) or not isinstance(unit, dict) or item.get("worknode_ref") != row["worknode_ref"]
                    or ids != unit.get("source_plan_unit_ids")):
                return False
            binding = item.get("binding")
            if (not isinstance(binding, dict) or binding.get("testing_policy_override_ref") != key
                    or binding.get("surface") != row["surface"] or binding.get("not_run_ref") != row["not_run_ref"]
                    or binding.get("blocker_ref") != row["capability_ref"]):
                return False
        if scope not in entries:
            return False
    elif any(record.get(k) != v for k, v in scope.items()):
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
    if not filled(request["objective"]) or not request["implementation_surfaces"] or not all(map(filled, request["implementation_surfaces"])):
        errors.append(f"{node} missing objective or implementation surface")
    sources = request["source_plan_unit_ids"]
    routed = request["model_routing"]["source_plan_unit_ids"]
    if not sources or not all(map(filled, sources)) or duplicates(sources) or sorted(sources) != sorted(routed):
        errors.append(f"{node} incomplete or mismatched routing sources")
    for field in ("acceptance_item_ref", "check_id"):
        for key in sorted(duplicates(entry[field] for entry in entries)):
            errors.append(f"{node} duplicate {field} {key}")
    if not set(card["rule_fixture_refs"]).issubset(binding["generated_test_ids"]):
        errors.append(f"{node} missing rule test")
    if not set(card.get("reused_oracle_refs", [])).issubset(binding["reused_test_ids"]):
        errors.append(f"{node} missing reused rule oracle")
    test_ids = binding["generated_test_ids"] + binding["reused_test_ids"]
    if duplicates(test_ids):
        errors.append(f"{node} duplicate test ID in generated or reused tests")
    for entry in entries:
        item = entry["acceptance_item_ref"]
        journey = entry.get("journey")
        if journey and (card["feature_ref"] != journey["feature_ref"] or node in journey["sibling_request_refs"]):
            errors.append(f"{item} wrong feature or self-dependent journey")
        if "not_run_ref" in entry:
            for requirement in entry.get("requirements", []):
                if binding.get(requirement) is not True:
                    errors.append(f"{item} unbound {requirement} on unreachable check")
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
            for requirement in observation.get("requirements", []):
                if binding.get(requirement) is not True:
                    errors.append(f"{item} unbound {requirement} on {observation['observation_id']}")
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
    if "host" in receipt:
        host = receipt["host"]
        for kind in ("host_instance", "host_assignment"):
            if kind + "_ref" in host and kind + "_id" in host and host[kind + "_ref"] != host[kind + "_id"]:
                errors.append(f"{kind} aliases differ")
        if "cleanup_receipt_ref" in receipt and host["cleanup_receipt_ref"] != receipt["cleanup_receipt_ref"]:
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


def roster_errors(source: Record, request: Record) -> list[str]:
    card = request["unit_stage_card"]
    node = card["worknode_ref"]
    profile = source["binding_profiles"].get(node)
    coverage = source["criteria"].get(node)
    if not isinstance(profile, dict) or not isinstance(coverage, dict):
        return [f"{node} missing approved test profile or criterion mapping"]
    ids = request["source_acceptance_unit_ids"]
    if set(ids) != set(coverage) or not all(map(filled, ids)) or duplicates(ids):
        return [f"{node} criteria differ from the accepted source"]
    assigned = {k: v for k, v in source["items"].items() if v.get("worknode_ref") == node}
    covered = set()
    deferred = set()
    rules = set(card["rule_fixture_refs"]) | set(card.get("reused_oracle_refs", []))
    for criterion, mapping in coverage.items():
        if not isinstance(mapping, dict) or not mapping or not set(mapping) <= {"item_refs", "rule_refs", "deferral_ref"}:
            return [f"{node} missing disposition for {criterion}"]
        items, tests = mapping.get("item_refs", []), mapping.get("rule_refs", [])
        if any(not isinstance(ids, list) or not all(map(filled, ids)) or duplicates(ids) for ids in (items, tests)):
            return [f"{node} invalid references for {criterion}"]
        blocked = mapping.get("deferral_ref")
        if "deferral_ref" in mapping and (
                not filled(blocked) or not re.fullmatch(r"dac-[A-Za-z0-9][A-Za-z0-9-]*", blocked)
                or request["status"] != "blocked" or blocked not in request.get("blocker_refs", [])):
            return [f"{node} unresolved deferral for {criterion}"]
        if not (items or tests or blocked) or not set(tests) <= rules:
            return [f"{node} incomplete criterion binding for {criterion}"]
        if blocked:
            deferred.add(blocked)
        covered.update(items)
    supplied = {ref for ref in request.get("blocker_refs", []) if ref.lower().startswith("dac-")}
    if supplied != deferred:
        return [f"{node} deferral blockers differ from accepted lineage"]
    if set(assigned) != covered:
        return [f"{node} live acceptance items differ from frozen lineage"]
    expected = deepcopy(profile)
    lists = ("generated_test_ids", "reused_test_ids", "completion_commands", "expected_artifacts")
    required = (*lists, "required_harnesses", "required_capability_refs")
    if any(not isinstance(expected.get(k), list) or not all(map(filled, expected[k])) for k in required):
        return [f"{node} incomplete approved test profile"]
    expected["generated_test_ids"].extend(card["rule_fixture_refs"])
    expected["reused_test_ids"].extend(card.get("reused_oracle_refs", []))
    for item, assignment in assigned.items():
        entry = assignment.get("binding")
        if not isinstance(entry, dict) or entry.get("acceptance_item_ref") != item:
            return [f"{item} incomplete approved binding"]
        if "not_run_ref" in entry:
            continue
        tests = assignment.get("test_cases")
        parts = observations(entry)
        if (not isinstance(tests, dict) or set(tests) != {part["test_id"] for part in parts}
                or not all(map(filled, tests.values()))):
            return [f"{item} unresolved test cases"]
        for part in parts:
            if part["test_id"] not in expected["reused_test_ids"]:
                expected["generated_test_ids"].append(part["test_id"])
            expected["completion_commands"].append(part["completion_command"])
            expected["expected_artifacts"].append(part["required_artifact"])
    actual = {k: v for k, v in request["test_binding"].items() if k != "check_entries"}
    for k in lists:
        expected[k] = list(dict.fromkeys(expected[k]))
        if k in actual:
            actual[k] = sorted(actual[k])
            expected[k].sort()
    if actual != expected or expected.get("manual_only_acceptance_not_allowed") is not True:
        return [f"{node} enclosing test binding changed"]
    return []


def predecessors(edges: dict[str, set[str]], node: str) -> set[str]:
    pending = [node]
    visited = set()
    while pending:
        current = pending.pop()
        if current not in visited:
            visited.add(current)
            pending.extend(edges.get(current, set()))
    return visited - {node}


def before_start(request: Record) -> set[str]:
    order = request["ordering"]
    implicit = order["depends_on"] if order["dependency_type"] in ("hard", "blocks_start") else ()
    return set(implicit) | set(order["required_before_start"])


def ordered_after(request: Record) -> set[str]:
    order = request["ordering"]
    return set(order["depends_on"]) | set(order["required_before_start"]) | set(order["required_before_completion"])


def precedes_start(edges: dict[str, set[str]], node: str, target: Record) -> bool:
    return any(node == hop or node in predecessors(edges, hop) for hop in before_start(target))


def ordering_errors(nodes: dict[str, Record], edges: dict[str, set[str]], phases: list[str]) -> list[str]:
    errors = []
    for node, request in nodes.items():
        order = request["ordering"]
        for field in ("unblocks", "required_after_start", "required_after_completion"):
            for target in order[field]:
                if target not in nodes or target == node:
                    errors.append(f"{node} invalid {field} reference {target}")
                elif field == "required_after_completion":
                    if node not in predecessors(edges, target):
                        errors.append(f"{node} missing completion dependency on {target}")
                elif not precedes_start(edges, node, nodes[target]):
                    errors.append(f"{node} missing start dependency on {target}")
    rank = {phase: index for index, phase in enumerate(phases)}
    for node, parents in edges.items():
        for parent in parents:
            if parent not in nodes:
                errors.append(f"{node} unresolved ordering reference {parent}")
            elif rank[nodes[parent]["ordering"]["build_phase"]] > rank[nodes[node]["ordering"]["build_phase"]]:
                errors.append(f"{node} phase order conflict with {parent}")
    try:
        tuple(TopologicalSorter(edges).static_order())
    except CycleError:
        errors.append("cycle in request ordering")
    return errors


def assignment_errors(requests: list[Record], source: Record, phases: list[str]) -> list[str]:
    errors = []
    if not isinstance(source, dict) or not filled(source.get("plan_snapshot_ref")):
        return ["missing approved source snapshot"]
    for group in ("units", "items", "features", "binding_profiles", "criteria"):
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
        for field in ("unit_stage_card", "feature_folder", "source_plan_unit_ids", "source_acceptance_unit_ids",
                      "acceptance_criteria", "validator_candidates", "ordering", "objective", "implementation_surfaces",
                      "work_type", "read_set", "write_set_candidates", "gui_related", "frontend_related", "authority",
                      "capability_requirements"):
            if request[field] != frozen.get(field) or type(request[field]) is not type(frozen.get(field)):
                errors.append(f"{node} changed {field}")
        declared = request["ordering"]["depends_on"]
        dependencies = frozen.get("dependency_refs", declared)
        if (not isinstance(dependencies, list) or not all(map(filled, dependencies)) or duplicates(dependencies)
                or set(request["dependency_refs"]) != set(dependencies) or not set(declared) <= set(dependencies)
                or not set(dependencies).intersection(roster) <= ordered_after(request)):
            errors.append(f"{node} changed or conflicting dependency_refs")
        if request.get("blocker_refs") and request["status"] in ("intake_pending", "accepted_by_executor"):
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
    for node, request in nodes.items():
        errors.extend(roster_errors(source, request))
    edges = {node: ordered_after(request) for node, request in nodes.items()}
    errors.extend(ordering_errors(nodes, edges, phases))
    by_feature = {}
    journeys = {}
    for node, request in nodes.items():
        card = request["unit_stage_card"]
        feature = card["feature_ref"]
        by_feature.setdefault(feature, set()).add(node)
        driver = card["driver"]
        runnable = [entry for entry in request["test_binding"]["check_entries"] if "not_run_ref" not in entry]
        if driver["kind"] == "driver_unit":
            eligible = {entry["acceptance_item_ref"] for entry in runnable}
            if set(driver["proof_item_refs"]) != eligible or any("journey" in entry for entry in runnable):
                errors.append(f"{node} driver unit must contain only its own runnable proof items")
        if driver["kind"] == "unreachable" and runnable:
            errors.append(f"{node} unreachable driver has runnable checks")
        if driver["kind"] == "prerequisite":
            dep = driver["driver_request_ref"]
            if dep not in nodes or nodes[dep]["unit_stage_card"]["driver"]["kind"] != "driver_unit":
                errors.append(f"{node} unknown driver unit")
            elif driver["command"] != nodes[dep]["unit_stage_card"]["driver"]["command"]:
                errors.append(f"{node} driver command differs")
            elif not precedes_start(edges, dep, request):
                errors.append(f"{node} driver must precede use")
        for entry in request["test_binding"]["check_entries"]:
            if "journey" in entry:
                journeys.setdefault(feature, []).append((node, entry))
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
        if set(entry["journey"]["sibling_request_refs"]) != siblings or not siblings.issubset(predecessors(edges, node)):
            errors.append(f"{expected} journey must follow every sibling")
    return errors


def project_status(receipt: Record) -> Record:
    if "status" not in receipt:
        return {"receipt_id": receipt.get("receipt_id"), "test_run_id": None, "status": None,
                "terminal": False, "historical_result": receipt.get("result"), "receipt_sha256": digest(receipt)}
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
        if "status" in receipt and receipt["status"] not in TERMINAL | {"queued", "running", "blocked"}:
            raise ValueError("unknown run status")
        if receipt.get("check_execution", {}).get("worknode_ref", unit) != unit:
            raise ValueError("run belongs to another unit")
        row = dict(project_status(receipt), worknode_ref=unit, feature_ref=feature)
        run = row["test_run_id"] or ("historical", row["receipt_id"] or row["receipt_sha256"])
        if "not_run_binding" in receipt:
            skipped = receipt["not_run_binding"]
            if skipped["worknode_ref"] != unit or row["status"] != "blocked":
                raise ValueError("wrong blocked item attribution")
            row["item_ref"] = skipped["acceptance_item_ref"]
        if seen.get(run) == row:
            continue
        if run in seen or row["receipt_id"] is not None and row["receipt_id"] in receipt_ids:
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


def recorded_driver(events: Record | None, owner: str, proof: Record) -> bool:
    records = events.get(owner) if isinstance(events, dict) else None
    event = records.get(proof["proof_ref"]) if isinstance(records, dict) else None
    return isinstance(event, dict) and digest(event) == digest(proof)


def driver_receipts_valid(owner: str, build: Record, validate_driver_run, *, current=None, attempts=()) -> bool:
    proof = build["driver_proof"]
    runs = build.get("driver_runs", {})
    if not isinstance(runs, dict) or not isinstance(proof.get("first_build", False), bool):
        return False
    seen = {attempt["test_run_id"] for attempt in attempts}
    references = {attempt["receipt_id"] for attempt in attempts}
    earliest = min((utc(attempt["started_at_utc"]) for attempt in attempts), default=None)
    approvals = set()
    for item, reference in proof["receipt_refs"].items():
        if reference in references:
            return False
        row = runs.get(reference)
        if current is not None and current["receipt"]["receipt_id"] == reference:
            if reference in runs and row != current:
                return False
            row = current
        elif (not isinstance(row, dict) or not isinstance(row.get("receipt"), dict)
              or validate_driver_run is None or validate_driver_run(row["receipt"], row.get("acceptance"))):
            return False
        run = row["receipt"]
        execution = run["check_execution"]
        if (run["receipt_id"] != reference or execution["worknode_ref"] != owner
                or execution["acceptance_item_ref"] != item or execution["replay_sequence"] > proof["sequence"]
                or ("no_prior_build_ref" in execution) != proof.get("first_build", False)
                or run["test_run_id"] in seen or execution["accepted_check_ref"] in approvals
                or earliest is not None and utc(run["ended_at_utc"]) > earliest):
            return False
        seen.add(run["test_run_id"])
        approvals.add(execution["accepted_check_ref"])
    return True


def driver_ready(driver: Record, node: str, accepted: Record, builds: Record, nodes: dict[str, Record],
                 events: Record | None, validate_driver_run, attempts: list[Record]) -> bool:
    kind = driver["kind"]
    if kind == "not_applicable" or (kind == "driver_unit" and accepted.get("item_ref") in driver["proof_item_refs"]):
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
    if not (completed_build(build, owner) and record.get("build_ref") == build["build_ref"]
            and driver_roster(record, nodes[owner]["unit_stage_card"]["driver"])
            and build["final_sequence"] < record["sequence"] <= build["completion"]["sequence"]
            < accepted["accepted_sequence"] and recorded_driver(events, owner, record)):
        return False
    return driver_receipts_valid(owner, build, validate_driver_run, attempts=attempts)


def elapsed_edges(nodes: dict[str, Record], keys: list[str], builds: Record, end: int, *, ordinary=False) -> list[str]:
    errors = []
    roots = set(keys)
    pending = list(keys)
    seen = set()
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        request = nodes.get(node)
        if not request or request["status"] != "accepted_by_executor" or request.get("blocker_refs"):
            errors.append(f"{node} not accepted by Executor")
            continue
        build = builds.get(node)
        if not final_build(build) or node in roots and build["final_sequence"] >= end:
            errors.append(f"{node} incomplete independent build before replay")
            continue
        completed = build["status"] == "completed"
        if completed and not completed_build(build, node):
            errors.append(f"{node} incomplete completion record")
            continue
        early = before_start(request)
        for owner in ordered_after(request):
            if owner in early:
                limit = build["started_sequence"]
            elif completed:
                limit = build["completion"]["sequence"]
                if node in roots and not ordinary:
                    limit = min(limit, end)
            elif ordinary and node in roots:
                continue
            else:
                limit = end
            other = builds.get(owner)
            if not completed_build(other, owner):
                errors.append(f"{node} lacks a completed prerequisite {owner}")
                continue
            if other["completion"]["sequence"] >= limit:
                errors.append(f"{node} started or finished before prerequisite {owner}")
            pending.append(owner)
    return errors


def approval_chain(accepted: Record) -> list[Record]:
    seen = set()
    chain = []
    while True:
        if not isinstance(accepted, dict):
            return []
        key = accepted.get("accepted_check_ref")
        if not filled(key) or key in seen:
            return []
        seen.add(key)
        chain.append(accepted)
        if "prior_acceptance" not in accepted:
            return list(reversed(chain))
        accepted = accepted["prior_acceptance"]


def recorded_receipt(build: Record, receipt: Record) -> bool:
    if not isinstance(build, dict):
        return False
    records = build.get("executed_receipt_hashes")
    return (isinstance(records, dict) and records.get(receipt.get("test_run_id")) == digest(receipt)
            and set(receipt["evidence_refs"] + receipt["visual_evidence_refs"]) <= set(receipt["handoff"]["evidence_refs"]))


def driver_roster(proof: Record, driver: Record) -> bool:
    items = proof.get("item_refs")
    receipts = proof.get("receipt_refs")
    return (isinstance(items, list) and all(map(filled, items)) and not duplicates(items)
            and set(items) == set(driver["proof_item_refs"]) and isinstance(receipts, dict)
            and set(receipts) == set(items) and all(map(filled, receipts.values()))
            and not duplicates(receipts.values()))


def first_driver_proven(events: Record | None, card: Record, build: Record, final: Record) -> bool:
    run = final["check_execution"]
    proof = build.get("driver_proof")
    if not isinstance(proof, dict) or not filled(proof.get("proof_ref")) or not isinstance(events, dict):
        return False
    driver = card["driver"]
    if not recorded_driver(events, card["worknode_ref"], proof):
        return False
    return (proof.get("passed") is True and proof.get("command") == driver["command"]
            and proof.get("build_ref") == build["build_ref"] and proof.get("first_build") is True
            and sequence(proof.get("sequence")) and run["replay_sequence"] <= proof["sequence"]
            and (build["status"] != "completed" or proof["sequence"] <= build["completion"]["sequence"])
            and driver_roster(proof, driver) and proof["receipt_refs"][run["acceptance_item_ref"]] == final["receipt_id"])


def prior_errors(entry: Record, approved: Record, record: Record, build: Record, driver: Record,
                 deadline: int, validate_receipt, used: set[str], used_runs: set[str], final: Record,
                 prior_ends: list[datetime]) -> list[str]:
    item = entry["acceptance_item_ref"]
    refs = record.get("prior_receipt_refs")
    if not isinstance(refs, list) or not all(map(filled, refs)) or duplicates(refs):
        return [f"{item} invalid prior receipt list"]
    absence = record.get("no_prior_build_ref")
    if "no_prior_build_ref" in record:
        missing = build.get("no_prior_build")
        if (not filled(absence) or refs or driver["kind"] != "driver_unit" or item not in driver["proof_item_refs"]
                or not isinstance(missing, dict) or missing.get("ref") != absence
                or missing.get("baseline_ref") != record["baseline_ref"]
                or not sequence(missing.get("sequence")) or missing["sequence"] >= build["started_sequence"]):
            return [f"{item} invalid first-driver exception"]
        return []
    runs = build.get("prior_runs")
    changes = entry["loop_kind"] == "changes"
    pattern = [("unchanged", "failed")] if changes else [("unchanged", "passed"), ("broken_copy", "failed")]
    if len(refs) != len(pattern) or not isinstance(runs, dict):
        return [f"{item} missing prior evidence"]
    previous = record["accepted_sequence"]
    for ref, (kind, status) in zip(refs, pattern, strict=True):
        evidence = runs.get(ref)
        if ref in used or not isinstance(evidence, dict) or evidence.get("kind") != kind:
            return [f"{item} wrong or repeated prior evidence"]
        used.add(ref)
        receipt = evidence.get("receipt")
        if not isinstance(receipt, dict) or validate_receipt(receipt) or receipt.get("status") != status:
            return [f"{item} missing valid {kind} {status} receipt"]
        if any(k in receipt for k in ("check_execution", "not_run_binding")):
            return [f"{item} prior evidence cannot also be a final or blocked proof"]
        if (not sequence(evidence.get("sequence")) or not previous < evidence["sequence"] < deadline
                or receipt["test_run_id"] in used_runs):
            return [f"{item} prior run timing or identity differs"]
        if (utc(receipt["ended_at_utc"]) > utc(final["started_at_utc"])
                or prior_ends and utc(receipt["started_at_utc"]) < prior_ends[-1]):
            return [f"{item} prior run overlaps a later attempt"]
        prior_ends.append(utc(receipt["ended_at_utc"]))
        previous = evidence["sequence"]
        used_runs.add(receipt["test_run_id"])
        expected = {key: record[key] for key in ("worknode_ref", "accepted_check_ref", "accepted_check_sha256",
                                                 "baseline_ref", "driver_proof_ref")}
        expected.update(check_id=entry["check_id"], acceptance_item_ref=item)
        if any(evidence.get(k) != value for k, value in expected.items()):
            return [f"{item} prior evidence does not match the accepted check"]
        target = record["baseline_ref"]
        if kind == "broken_copy":
            target = evidence.get("broken_target_ref")
            if not filled(target) or target in (record["baseline_ref"], build["target_ref"]):
                return [f"{item} no distinct broken copy"]
        if (receipt["target_ref"] != target or receipt["receipt_id"] != ref or receipt["handoff"]["receipt"] != ref
                or receipt["handoff"]["row_id"] != "H-012" or "test_run_receipt" not in receipt["handoff"]["schema_payload"]
                or receipt["verification_command"] != entry["completion_command"] or not receipt["evidence_refs"]
                or receipt["skipped_count"] or receipt["error_count"]):
            return [f"{item} invalid prior target, receipt or evidence"]
        if any(record.get(k) != receipt.get(k) for k in ("test_strategy_ref", "test_level", "test_case_refs",
                                                          "automation_surface", "generated_test_ids", "reused_test_ids")):
            return [f"{item} prior run has different tests or surface"]
        if status == "failed":
            reason = entry["fails_on_base_because"] if changes else entry["broken_copy"]
            if not receipt["failed_count"] or not receipt["failure_refs"] or evidence.get("failure_reason") != reason:
                return [f"{item} wrong failure on {kind}"]
        elif receipt["failed_count"] or receipt["failure_refs"] or receipt["passed_count"] < len(approved["test_cases"]):
            return [f"{item} missing unchanged pass"]
        elif any(part["required_artifact"] not in receipt["expected_artifacts"]
                 or part["required_artifact"] not in receipt["evidence_refs"] for part in observations(entry)):
            return [f"{item} missing evidence of the unchanged pass"]
        if not recorded_receipt(build, receipt):
            return [f"{item} prior receipt differs from execution evidence"]
    return []


def approval_errors(accepted: Record, entry: Record, assignment: Record, build: Record, driver: Record, builders: set[str],
                    start: int, receipt: Record, validate_receipt) -> list[str]:
    item = entry["acceptance_item_ref"]
    chain = approval_chain(accepted)
    if not chain:
        return [f"{item} no independent acceptance chain"]
    current = receipt["check_execution"]
    end = current["replay_sequence"]
    used, used_runs = {receipt["receipt_id"]}, {receipt["test_run_id"]}
    prior_ends = []
    for index, record in enumerate(chain):
        session = record.get("reviewer_session_ref")
        writer = record.get("writer_session_ref")
        if (not filled(session) or not filled(writer) or session == writer or session in builders
                or record.get("accepted") is not True):
            return [f"{item} approval is not independent"]
        if (any(record.get(k) != accepted.get(k) for k in ("worknode_ref", "item_ref", "plan_snapshot_ref", "baseline_ref",
                                                           "binding_sha256", "driver_proof_ref", "test_case_refs", "no_prior_build_ref",
                                                           "test_strategy_ref", "test_level", "automation_surface",
                                                           "generated_test_ids", "reused_test_ids"))
                or "driver_proof_ref" not in record):
            return [f"{item} mismatched check approval history"]
        inputs = record.get("execution_inputs")
        if (not isinstance(inputs, dict) or not isinstance(inputs.get("helper_refs"), list)
                or record.get("accepted_check_sha256") != digest({"binding": entry, "execution_inputs": inputs})):
            return [f"{item} invalid accepted check revision"]
        event = record.get("accepted_sequence")
        if (not sequence(event) or event >= end or (not index and event >= start)
                or (index and event <= chain[index - 1]["accepted_sequence"])):
            return [f"{item} invalid approval order"]
        if index and (record["accepted_check_sha256"] == chain[index - 1]["accepted_check_sha256"]
                      or record.get("replaces_ref") != chain[index - 1]["accepted_check_ref"]):
            return [f"{item} invalid successor"]
        if not index and "replaces_ref" in record:
            return [f"{item} missing original acceptance"]
        limit = end if index or "no_prior_build_ref" in record else start
        if index + 1 < len(chain):
            successor = chain[index + 1].get("accepted_sequence")
            if not sequence(successor):
                return [f"{item} missing successor time"]
            limit = min(limit, successor)
        errors = prior_errors(entry, assignment, record, build, driver, limit, validate_receipt, used, used_runs,
                              receipt, prior_ends)
        if errors:
            return errors
    if current["prior_receipt_refs"] != accepted["prior_receipt_refs"] or current.get("no_prior_build_ref") != accepted.get("no_prior_build_ref"):
        return [f"{item} execution cites different prior evidence"]
    return []


def build_errors(card: Record, siblings: list[str], execution: Record, accepted: Record, builds: Record,
                 nodes: dict[str, Record], receipt: Record, entry: Record, assignment: Record, validate_receipt,
                 driver_events, validate_driver_run) -> list[str]:
    node = card["worknode_ref"]
    item = execution["acceptance_item_ref"]
    driver = card["driver"]
    if not sequence(execution.get("replay_sequence")) or not sequence(accepted.get("accepted_sequence")):
        return [f"{item} missing ordered acceptance or replay"]
    end = execution["replay_sequence"]
    batch = [node, *siblings]
    timing = elapsed_edges(nodes, batch, builds, end, ordinary=not siblings)
    if timing:
        return timing
    chain = approval_chain(accepted)
    if not chain or not sequence(chain[0].get("accepted_sequence")):
        return [f"{item} missing original acceptance"]
    build = builds[node]
    if accepted.get("baseline_ref") != build["baseline_ref"]:
        return [f"{item} baseline changed"]
    expected = {}
    receipts = set()
    if build["status"] == "completed":
        receipts.add(build["completion"]["receipt_ref"])
    for n in siblings:
        other = builds[n]
        if not completed_build(other, n) or other["completion"]["sequence"] >= end:
            return [f"{item} sibling not complete before replay for {n}"]
        reference = other["completion"]["receipt_ref"]
        if reference in receipts:
            return [f"{item} reused completion receipt for {n}"]
        receipts.add(reference)
        expected[n] = {"output_ref": other["output_ref"], "build_ref": other["build_ref"],
                       "worknode_ref": n, "completion_receipt_ref": reference}
    joined = execution["joined_outputs"]
    if len(joined) != len(expected) or {row["worknode_ref"]: row for row in joined} != expected:
        return [f"{item} joined outputs differ from completed builds"]
    if siblings:
        review = build.get("feature_review")
        if (not isinstance(review, dict) or not filled(review.get("round_ref"))
                or review["round_ref"] != execution.get("review_round_ref")
                or review.get("build_ref") != build["build_ref"] or review.get("feature_ref") != card["feature_ref"]
                or review.get("verifier_session_ref") != execution["session_ref"]
                or not sequence(review.get("started_sequence"))
                or not build["final_sequence"] < review["started_sequence"] < end
                or any(builds[n]["completion"]["sequence"] >= review["started_sequence"] for n in siblings)
                or "sibling_build_refs" in review and review["sibling_build_refs"] != {n: builds[n]["build_ref"] for n in siblings}
                or "reviewers_started_sequence" in review and (not sequence(review["reviewers_started_sequence"])
                                                               or end >= review["reviewers_started_sequence"])):
            return [f"{item} replay does not belong to this feature review"]
    elif "review_round_ref" in execution or build["status"] == "completed" and end >= build["completion"]["sequence"]:
        return [f"{item} ordinary check not bound to owner completion"]
    start = min(builds[n]["started_sequence"] for n in batch if n != driver.get("driver_request_ref"))
    builders = {session for n in batch for session in builds[n]["builder_sessions"]}
    errors = approval_errors(accepted, entry, assignment, build, driver, builders, start, receipt, validate_receipt)
    if errors:
        return errors
    attempts = [build["prior_runs"][ref]["receipt"] for record in chain for ref in record["prior_receipt_refs"]]
    if not driver_ready(driver, node, chain[0], builds, nodes, driver_events, validate_driver_run, [*attempts, receipt]):
        return [f"{item} missing or late driver proof"]
    return []


def applicable_requirements(binding: Record, entry: Record) -> set[str]:
    allocated = {flag for row in binding["check_entries"]
                 for part in (row, *row.get("additional_observations", [])) for flag in part.get("requirements", [])}
    here = {flag for part in observations(entry) for flag in part.get("requirements", [])}
    flags = {"browser_session_required", "emulator_required", "visual_evidence_required"}
    return here | {flag for flag in flags - allocated if binding[flag]}


def receipt_binding_errors(receipt: Record, request: Record, *, entry=None, blocked=False) -> list[str]:
    errors = []
    handoff = receipt["handoff"]
    binding = request["test_binding"]
    if (handoff["row_id"] != "H-012" or "test_run_receipt" not in handoff["schema_payload"]
            or handoff["receipt"] != receipt["receipt_id"] or duplicates(handoff["plan_unit_refs"])
            or set(handoff["plan_unit_refs"]) != set(request["source_plan_unit_ids"])):
        errors.append("wrong receipt handoff or plan units")
    for field in ("flake_policy", "test_gap_policy", "manual_only_acceptance_not_allowed"):
        if receipt[field] != binding[field]:
            errors.append(f"receipt differs from requested {field}")
    if blocked:
        if any(receipt[k] for k in ("passed_count", "failed_count", "error_count", "skipped_count", "failure_refs")):
            errors.append("blocked receipt has test results")
        return errors
    if not entry:
        return errors + ["missing approved observation binding"]
    requirements = applicable_requirements(binding, entry)
    surface = receipt["automation_surface"]
    if "browser_session_required" in requirements and surface not in ("browser", "mixed"):
        errors.append("browser session required")
    if "emulator_required" in requirements and surface not in ("mobile_device", "mixed"):
        errors.append("emulator required")
    visuals = receipt["visual_evidence_refs"]
    if "visual_evidence_required" in requirements and (not visuals or not all(map(filled, visuals))):
        errors.append("missing visual evidence")
    return errors


def single_run_errors(receipt: Record, request: Record, entry: Record, accepted: Record, builds: Record,
                 nodes: dict[str, Record], assignment: Record, validate_receipt, *, driver_events: Record | None = None,
                 validate_driver_run=None) -> list[str]:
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
    if not all(filled(accepted.get(k)) for k in ("writer_session_ref", "reviewer_session_ref", "accepted_check_ref",
                                                 "worknode_ref", "item_ref", "baseline_ref", "plan_snapshot_ref", "test_strategy_ref")):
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
    errors.extend(receipt_binding_errors(receipt, request, entry=entry))
    for field in ("test_strategy_ref", "automation_surface", "test_level", "test_case_refs", "generated_test_ids", "reused_test_ids"):
        if accepted.get(field) != receipt[field]:
            errors.append(f"{item} execution differs from accepted {field}")
    distinct = {row["test_id"] for row in observations(entry)}
    for field in ("generated_test_ids", "reused_test_ids"):
        if duplicates(receipt[field]) or set(receipt[field]) != distinct.intersection(request["test_binding"][field]):
            errors.append(f"{item} {field} provenance differs")
    siblings = entry.get("journey", {}).get("sibling_request_refs", [])
    cases = receipt["test_case_refs"]
    if not cases or duplicates(cases) or set(cases) != set(assignment["test_cases"].values()):
        errors.append(f"{item} test cases differ from approved observations")
    if errors:
        return errors
    order_errors = build_errors(card, siblings, execution, accepted, builds, nodes, receipt, entry, assignment,
                                validate_receipt, driver_events, validate_driver_run)
    if order_errors:
        return errors + order_errors
    if "no_prior_build_ref" in accepted and not first_driver_proven(driver_events, card, builds[node], receipt):
        errors.append(f"{item} missing or invalid recorded first-driver proof")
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
    if not recorded_receipt(builds[node], receipt):
        errors.append(f"{item} final receipt differs from execution evidence")
    binding = request["test_binding"]
    capture = "recording_recipe_ref" in card and (
        applicable_requirements(binding, entry)
        or not any(part.get("requirements") for row in binding["check_entries"]
                   for part in (row, *row.get("additional_observations", []))))
    if siblings or capture:
        for n in [node, *siblings]:
            if execution["session_ref"] in builds[n]["builder_sessions"]:
                errors.append(f"{item} verifier built {n}")
    return errors
