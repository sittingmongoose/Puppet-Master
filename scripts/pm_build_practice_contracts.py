from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
import re


EXCEPTION = "completed_with_approved_verification_exception"
VISUAL = "visual_evidence_required"
REQUIREMENTS = {VISUAL, "browser_session_required", "emulator_required"}
TERMINAL = {"passed", "failed", "skipped", "cancelled", "inconclusive"}
MALFORMED = (KeyError, IndexError, AttributeError, TypeError, ValueError, OverflowError, RecursionError)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def issues(operation, *args, **kwargs):
    try:
        operation(*args, **kwargs)
    except MALFORMED as error:
        return [f"{operation.__name__}: {error}"]
    return []


def digest(value):
    body = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(body.encode()).hexdigest()


def filled(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


def duplicates(values):
    return {key for key, count in Counter(values).items() if count > 1}


def references(values):
    return isinstance(values, list) and bool(values) and all(map(filled, values)) and not duplicates(values)


def utc(value):
    require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z", value),
            "invalid UTC timestamp")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def instant(value):
    date = utc(value)
    seconds = date.toordinal() * 86400 + date.hour * 3600 + date.minute * 60 + date.second
    return seconds + Fraction("0." + value[:-1].partition(".")[2])


def sequence(value):
    return type(value) is int and value >= 0


def ordered(*events):
    return all(map(sequence, events)) and all(a < b for a, b in zip(events, events[1:]))


def matches(record, expected):
    return all(key in record and record[key] == value and type(record[key]) is type(value)
               for key, value in expected.items())


def before_start(request):
    order = request["ordering"]
    parents = set(order["required_before_start"])
    if order["dependency_type"] in {"hard", "blocks_start"}:
        parents.update(order["depends_on"])
    return parents


def ordered_after(request):
    order = request["ordering"]
    parents = before_start(request).union(order["required_before_completion"])
    if order["dependency_type"] in {"ordering_only", "blocks_completion"}:
        parents.update(order["depends_on"])
    return parents


def predecessors(edges, node):
    reached = set()
    remaining = list(edges.get(node, ()))
    while remaining:
        parent = remaining.pop()
        if parent not in reached:
            reached.add(parent)
            remaining.extend(edges.get(parent, ()))
    return reached


def precedes_start(edges, node, target):
    return any(node == parent or node in predecessors(edges, parent) for parent in before_start(target))


def ordering_errors(nodes, edges, phases):
    errors = []
    for name, request in nodes.items():
        order = request["ordering"]
        if name in predecessors(edges, name):
            errors.append(f"{name} cycle in request ordering")
        for parent in edges[name]:
            if parent not in nodes or phases.index(nodes[parent]["ordering"]["build_phase"]) > phases.index(order["build_phase"]):
                errors.append(f"{name} missing prerequisite or invalid phase order for {parent}")
        for child in set(order["unblocks"] + order["required_after_start"]):
            if child not in nodes or not precedes_start(edges, name, nodes[child]):
                errors.append(f"{name} missing start dependency on {child}")
        for child in order["required_after_completion"]:
            if child not in nodes or name not in predecessors(edges, child):
                errors.append(f"{name} missing completion dependency on {child}")
    return errors


def observations(entry):
    return [dict(entry, observation_id=entry["check_id"]), *entry["additional_observations"]]


def requirements(entry):
    return {flag for obs in [entry, *entry.get("additional_observations", [])] for flag in obs.get("requirements", [])}


def unallocated(binding):
    assigned = set().union(*(requirements(e) for e in binding["check_entries"]))
    return {key for key in REQUIREMENTS if binding[key]} - assigned


def applicable_requirements(binding, entry):
    return unallocated(binding) | requirements(entry)


def split(entry):
    return bool(entry.get("journey", {}).get("sibling_request_refs"))


def card_id(request):
    return request["unit_stage_card"]["worknode_ref"]


def feature(request):
    return request["unit_stage_card"]["feature_ref"]


def check_request(request):
    if "unit_stage_card" not in request:
        return
    node = card_id(request)
    card = request["unit_stage_card"]
    tests = request["test_binding"]
    require(request["model_routing"]["source_plan_unit_ids"] == request["source_plan_unit_ids"], f"{node} routing")
    generated = set(tests["generated_test_ids"])
    reused = set(tests["reused_test_ids"])
    require(generated.isdisjoint(reused) and generated.issuperset(card["rule_fixture_refs"])
            and reused.issuperset(card.get("reused_oracle_refs", [])), f"{node} rule provenance")
    ids, checks = [], []
    for entry in tests["check_entries"]:
        item = entry["acceptance_item_ref"]
        checks.append(entry["check_id"])
        ids.append(item)
        require(all(tests[k] for k in requirements(entry)), f"{item} missing automation requirement")
        if "not_run_ref" in entry:
            if "testing_policy_override_ref" not in entry:
                require(request["status"] == "blocked" and entry["blocker_ref"] in request["blocker_refs"],
                        f"{item} unreachable without blocker")
            continue
        rows = observations(entry)
        require(not duplicates(o["observation_id"] for o in rows) and not duplicates(o["test_id"] for o in rows),
                f"{item} repeated observation or test")
        for row in rows:
            require(row["test_id"] in generated | reused and row["completion_command"] in tests["completion_commands"]
                    and row["required_artifact"] in tests["expected_artifacts"], f"{item} incomplete test inventory")
        if VISUAL in applicable_requirements(tests, entry):
            require("recording_recipe_ref" in card, f"{item} missing recording recipe")
    require(not duplicates(ids) and not duplicates(checks), f"{node} item assigned more than once")


def request_errors(request):
    return issues(check_request, request)


def check_consent(source, reference):
    policy = source["testing_policy_overrides"][reference]
    require(matches(policy, dict(project_ref=source["project_ref"], plan_snapshot_ref=source["plan_snapshot_ref"],
                                 status="active", approved_by_user=True, truthful_result_label=EXCEPTION)),
            "invalid exception approval")
    require(all(filled(policy[key]) for key in ("approver_ref", "reason", "risk", "redaction_profile_ref"))
            and references(policy["evidence_refs"]), "missing approval evidence")
    now = instant(source["current_at_utc"])
    require(instant(policy["approved_at_utc"]) <= now, "approval not yet effective")
    if "expires_at_utc" in policy:
        require(now < instant(policy["expires_at_utc"]), "expired approval")
    else:
        require(filled(policy["reopen_condition_ref"]), "no reopen condition")
    scope = policy.get("scope_entries", [policy])
    require(isinstance(scope, list) and scope, "empty exception scope")
    items = set()
    for row in scope:
        item = row["acceptance_item_ref"]
        assigned = source["items"][item]
        node = assigned["worknode_ref"]
        binding = assigned["binding"]
        expected = dict(worknode_ref=node, acceptance_item_ref=item,
                        source_plan_unit_ids=source["units"][node]["source_plan_unit_ids"],
                        capability_ref=binding["blocker_ref"], surface=binding["surface"], not_run_ref=binding["not_run_ref"])
        if "scope_entries" in policy:
            require(row.keys() == expected.keys() and policy.keys().isdisjoint(expected), "ambiguous approval scope")
        require(item not in items and matches(row, expected) and references(row["source_plan_unit_ids"])
                and binding["testing_policy_override_ref"] == reference, f"{item} approval scope mismatch")
        items.add(item)
    return items


def resolves_exception(source, request, entry):
    try:
        item = entry["acceptance_item_ref"]
        return (source["items"][item]["worknode_ref"] == card_id(request)
                and entry == source["items"][item]["binding"]
                and item in check_consent(source, entry["testing_policy_override_ref"]))
    except MALFORMED:
        return False


def expected_binding(source, node):
    binding = deepcopy(source["binding_profiles"][node])
    card = source["units"][node]["unit_stage_card"]
    entries = [a["binding"] for a in source["items"].values() if a["worknode_ref"] == node]
    binding["check_entries"] = deepcopy(entries)
    def include(key, ref):
        if ref not in binding[key]:
            binding[key].append(ref)

    for ref in card["rule_fixture_refs"]:
        include("generated_test_ids", ref)
    for ref in card.get("reused_oracle_refs", []):
        include("reused_test_ids", ref)
    for entry in entries:
        if "not_run_ref" not in entry:
            for obs in observations(entry):
                if obs["test_id"] not in binding["reused_test_ids"]:
                    include("generated_test_ids", obs["test_id"])
                include("completion_commands", obs["completion_command"])
                include("expected_artifacts", obs["required_artifact"])
    return binding


def dependencies(unit):
    order = unit["ordering"]
    return unit.get("dependency_refs", list(dict.fromkeys(order["depends_on"] + order["required_before_start"]
                                                         + order["required_before_completion"])))


def blockers(source, request):
    node = card_id(request)
    blocked = {row["deferral_ref"] for row in source["criteria"][node].values() if "deferral_ref" in row}
    for entry in request["test_binding"]["check_entries"]:
        if "not_run_ref" in entry and not resolves_exception(source, request, entry):
            blocked.add(entry["blocker_ref"])
    return blocked


def samples(fixture):
    source = fixture["source"]
    result = {}
    for node, unit in source["units"].items():
        row = deepcopy({**fixture["request_template"], **unit, "dependency_refs": dependencies(unit)})
        row["model_routing"]["source_plan_unit_ids"] = list(unit["source_plan_unit_ids"])
        row["test_binding"] = expected_binding(source, node)
        pending = blockers(source, row)
        if pending:
            row.update(blocker_refs=sorted(pending), status="blocked")
        result[node] = row
    return result


def check_roster(source, request):
    node = card_id(request)
    unit = source["units"][node]
    card = request["unit_stage_card"]
    required = {"feature_folder", "unit_stage_card", "source_plan_unit_ids", "source_acceptance_unit_ids",
                "objective", "implementation_surfaces", "ordering", "acceptance_criteria", "validator_candidates",
                "read_set", "write_set_candidates", "work_type", "gui_related", "frontend_related", "authority",
                "capability_requirements"}
    require(required <= unit.keys() and matches(request, unit) and request["dependency_refs"] == dependencies(unit)
            and card["plan_snapshot_ref"] == source["plan_snapshot_ref"], f"{node} frozen assignment changed")
    binding = expected_binding(source, node)
    require(digest(binding) == digest(request["test_binding"]), f"{node} approved test inventory changed")
    rules = set(card["rule_fixture_refs"] + card.get("reused_oracle_refs", []))
    if rules:
        profile = source["binding_profiles"][node]
        require(references(profile["completion_commands"]) and references(profile["expected_artifacts"]),
                f"{node} missing approved rule command or artifact")
    mapped = source["criteria"][node]
    require(set(mapped) == set(unit["source_acceptance_unit_ids"]), f"{node} criterion roster")
    covered = []
    for criterion, row in mapped.items():
        require(row and row.keys() <= {"item_refs", "rule_refs", "deferral_ref"}, f"{criterion} unknown lineage")
        if "deferral_ref" in row:
            require(re.fullmatch("dac-[A-Za-z0-9][A-Za-z0-9-]*", row["deferral_ref"]), f"{criterion} invalid deferral")
        for key in row.keys() & {"item_refs", "rule_refs"}:
            require(references(row[key]), f"{criterion} empty lineage")
        require(rules.issuperset(row.get("rule_refs", [])), f"{criterion} unknown rule")
        covered.extend(row.get("item_refs", []))
    items = {key for key, a in source["items"].items() if a["worknode_ref"] == node}
    require(set(covered) == items, f"{node} unresolved live item")
    for item in items:
        assignment = source["items"][item]
        entry = assignment["binding"]
        require(entry["acceptance_item_ref"] == item, f"{item} mismatched item")
        if "not_run_ref" in entry:
            if "testing_policy_override_ref" in entry:
                require(resolves_exception(source, request, entry), f"{item} invalid override")
        else:
            cases = assignment["test_cases"]
            require(set(cases) == {o["test_id"] for o in observations(entry)} and references(list(cases.values())),
                    f"{item} unresolved test cases")
    pending = blockers(source, request)
    require(pending == set(request.get("blocker_refs", [])) and (request["status"] == "blocked") == bool(pending),
            f"{node} blocker mismatch")


def roster_errors(source, request):
    return issues(check_roster, source, request)


def check_assignment(requests, source, phases):
    nodes = {card_id(r): r for r in requests}
    require(nodes and len(nodes) == len(requests) and nodes.keys() == source["units"].keys()
            == source["criteria"].keys() == source["binding_profiles"].keys(), "missing or duplicate request")
    require(all(filled(source[k]) for k in ("project_ref", "plan_snapshot_ref", "workgraph_ref")), "missing plan identity")
    edges = {name: ordered_after(row) for name, row in nodes.items()}
    errors = ordering_errors(nodes, edges, phases)
    groups = defaultdict(set)
    for node, row in nodes.items():
        check_roster(source, row)
        groups[feature(row)].add(node)
        card = row["unit_stage_card"]
        driver = card["driver"]
        entries = row["test_binding"]["check_entries"]
        runnable = {e["acceptance_item_ref"] for e in entries if "not_run_ref" not in e}
        kind = driver["kind"]
        if kind == "driver_unit":
            require(set(driver["proof_item_refs"]) == runnable and not any("journey" in e for e in entries),
                    f"{node} impossible driver proof or journey")
        elif kind == "prerequisite":
            owner = driver["driver_request_ref"]
            provider = nodes[owner]["unit_stage_card"]["driver"]
            if not precedes_start(edges, owner, row) or not matches(provider, dict(kind="driver_unit", command=driver["command"])):
                errors.append(f"{node} driver must precede use")
        elif kind == "unreachable":
            require(not runnable, f"{node} unreachable driver")
    require(not errors, ", ".join(errors))
    require(groups.keys() == source["features"].keys(), "feature roster mismatch")
    approved, checks = [], []
    for item, assignment in source["items"].items():
        owner = assignment["worknode_ref"]
        group = feature(nodes[owner])
        entry = assignment["binding"]
        checks.append(entry["check_id"])
        approved.append(entry["approved_item_ref"])
        if "journey" in entry:
            require(item == source["features"][group]["journey_item_ref"], f"{item} unexpected journey")
    require(not duplicates(approved) and not duplicates(checks), "approved item assigned more than once")
    for group, members in groups.items():
        journey = source["features"][group]["journey_item_ref"]
        if len(members) == 1 and journey is None:
            continue
        assignment = source["items"][journey]
        owner = assignment["worknode_ref"]
        route = assignment["binding"]["journey"]
        require(owner in members and route["feature_ref"] == group and
                set(route["sibling_request_refs"]) == members - {owner} and
                members - {owner} <= predecessors(edges, owner), f"{journey} must follow every sibling")


def assignment_errors(requests, source, phases):
    return issues(check_assignment, requests, source, phases)


def run_identities(receipt):
    keys = (receipt.get("receipt_id"), receipt.get("test_run_id"))
    require(all(map(filled, keys)) and keys[0] != keys[1], "missing or conflicting receipt and run identifiers")
    return keys


def check_receipt(receipt):
    if "status" not in receipt:
        return
    run_identities(receipt)
    start = instant(receipt["started_at_utc"])
    if receipt["ended_at_utc"] is not None:
        require(start <= instant(receipt["ended_at_utc"]), "receipt runs backwards")
    if "visual_artifact_refs" in receipt:
        require(receipt["visual_artifact_refs"] == receipt["visual_evidence_refs"], "visual aliases disagree")
    if "host" in receipt:
        host = receipt["host"]
        for alias, key in (("host_assignment_id", "host_assignment_ref"), ("host_instance_ref", "host_instance_id")):
            if alias in host and key in host:
                require(host[alias] == host[key], "host aliases disagree")
        if "cleanup_receipt_ref" in receipt:
            require(host["cleanup_receipt_ref"] == receipt["cleanup_receipt_ref"], "conflicting cleanup receipts")
    require(not set(receipt["generated_test_ids"]).intersection(receipt["reused_test_ids"]), "test provenance collision")


def receipt_errors(receipt):
    return issues(check_receipt, receipt)


def recorded_receipt(build, receipt):
    try:
        return build["executed_receipt_hashes"][receipt["test_run_id"]] == digest(receipt)
    except MALFORMED:
        return False


def receipt_binding_errors(receipt, request, *, entry=None, blocked=False):
    binding = request["test_binding"]
    required = applicable_requirements(binding, entry) if entry else {k for k in REQUIREMENTS if binding[k]}
    errors = []
    surface = receipt["automation_surface"]
    if not blocked:
        if "browser_session_required" in required and surface not in {"browser", "mixed"}:
            errors.append("browser session required")
        if "emulator_required" in required and surface not in {"mobile_device", "mixed"}:
            errors.append("emulator required")
        if VISUAL in required and (not receipt["visual_evidence_refs"] or surface not in
                                   {"mixed", "browser", "desktop_gui", "mobile_device"}):
            errors.append("visual evidence required")
        if surface == "none" or receipt["test_level"] in {"unit", "manual_blocked"}:
            errors.append("real surface required")
    for key in ("flake_policy", "test_gap_policy", "manual_only_acceptance_not_allowed"):
        if receipt[key] != binding[key]:
            errors.append(f"{key} changed")
    return errors


def project_status(receipt):
    status = receipt.get("status")
    if "status" in receipt:
        require(status in TERMINAL | {"queued", "running", "blocked"}, "unknown run status")
        record, run = run_identities(receipt)
    else:
        record, run = receipt.get("receipt_id"), None
    view = dict(receipt_id=record, test_run_id=run, status=status,
                terminal=status in TERMINAL, receipt_sha256=digest(receipt), receipt=deepcopy(receipt))
    if "status" not in receipt:
        view["historical_result"] = receipt["result"]
    return view


def project_statuses(source, current):
    views = dict(units={node: [] for node in source["units"]},
                 features={name: [] for name in source["features"]}, summary=[])
    seen = {}
    for node, receipt in current:
        row = project_status(receipt)
        group = source["units"][node]["unit_stage_card"]["feature_ref"]
        row.update(worknode_ref=node, feature_ref=group)
        claim = receipt.get("check_execution")
        if "not_run_binding" in receipt:
            require(claim is None and row["status"] == "blocked", "ambiguous not-run status")
            claim = receipt["not_run_binding"]
        if claim is not None:
            require(claim["worknode_ref"] == node, "run belongs to another unit")
            row["item_ref"] = claim["acceptance_item_ref"]
        identities = [row["receipt_id"] or ("historical", row["receipt_sha256"])]
        if row["test_run_id"] is not None:
            identities.append(row["test_run_id"])
        token = (node, row["receipt_sha256"])
        if any(key in seen for key in identities):
            require(all(seen.get(key) == token for key in identities), "conflicting run identity")
            continue
        seen.update(dict.fromkeys(identities, token))
        views["units"][node].append(row)
        views["features"][group].append(row)
        views["summary"].append(row)
    return views


def final_build(build):
    return (isinstance(build, dict) and build.get("status") in ("final", "completed")
            and ordered(build.get("started_sequence"), build.get("final_sequence"))
            and all(filled(build.get(k)) for k in ("target_ref", "build_ref", "output_ref", "baseline_ref"))
            and references(build.get("builder_sessions")))


def completed_build(build, node):
    if not final_build(build) or build["status"] != "completed":
        return False
    event = build.get("completion")
    return (isinstance(event, dict) and filled(event.get("receipt_ref"))
            and matches(event, dict(worknode_ref=node, build_ref=build["build_ref"], output_ref=build["output_ref"],
                                    status="completed"))
            and ordered(build["final_sequence"], event.get("sequence")))


def approval_chain(accepted):
    history = []
    seen = set()
    while True:
        ref = accepted["accepted_check_ref"]
        require(filled(ref) and ref not in seen, "duplicate approval in revision history")
        seen.add(ref)
        history.append(accepted)
        if "prior_acceptance" not in accepted:
            require("replaces_ref" not in accepted, "missing replaced approval")
            return list(reversed(history))
        parent = accepted["prior_acceptance"]
        require(parent["accepted_check_ref"] == accepted["replaces_ref"], "approval history is disconnected")
        accepted = parent


def frame_coverage(frame_count, sheets):
    if not sequence(frame_count) or frame_count == 0:
        return False
    cursor = 0
    for first, size in sorted(sheets):
        if not sequence(first) or not sequence(size) or first != cursor or size == 0:
            return False
        cursor += size
    return cursor == frame_count


class Proof:
    def __init__(self, nodes, source, builds, driver_events, validate, shape, families):
        self.nodes = nodes
        self.source = source
        self.builds = builds
        self.events = driver_events
        self.validate = validate
        self.shape = shape
        self.families = families
        self.edges = {name: ordered_after(node) for name, node in nodes.items()}
        self.identities = {}
        self.approvals = {}
        self.capture_sessions = set()
        self.activation = None

    def reserve(self, owner, *keys):
        require(not duplicates(keys) and self.identities.keys().isdisjoint(keys), "evidence identity collision")
        self.identities.update(dict.fromkeys(keys, owner))

    def incorporate(self, attempt):
        for claims, incoming in ((self.identities, attempt.identities), (self.approvals, attempt.approvals)):
            for key, owner in incoming.items():
                require(claims.setdefault(key, owner) == owner, "conflicting evidence ownership")

    def build(self, node, complete=False):
        record = self.builds.get(node)
        require(self.nodes[node]["status"] == "accepted_by_executor" and final_build(record),
                f"{node} incomplete independent build")
        if complete or record["status"] == "completed" or record.get("completion") is not None:
            require(completed_build(record, node), f"{node} invalid completion")
        activation = record["activation"]
        self.shape(activation, "practice_activation")
        report = activation["report"]
        require(matches(activation, {key: self.source[key] for key in ("plan_snapshot_ref", "workgraph_ref")})
                and matches(report, {key: activation[key] for key in ("intake_id", "plan_snapshot_ref", "workgraph_ref")})
                and ordered(report["sequence"], activation["activation_sequence"],
                            activation["event_sequence"], record["started_sequence"]), f"{node} invalid BuildStarted")
        if self.activation is None:
            self.activation = activation
        require(self.activation == activation, "different activated graph")
        return record

    def elapsed(self, node, complete=False):
        record = self.build(node, complete)
        visited = set()
        pending = [node]
        while pending:
            name = pending.pop()
            if name in visited:
                continue
            visited.add(name)
            current = self.builds[name]
            start = before_start(self.nodes[name])
            for parent in self.edges[name] if current["status"] == "completed" else start:
                prerequisite = self.build(parent, True)
                limit = current["started_sequence"] if parent in start else current["completion"]["sequence"]
                require(ordered(prerequisite["completion"]["sequence"], limit), f"{name} premature after {parent}")
                pending.append(parent)
        return record

    def handoff(self, receipt, node, entry, blocked=False):
        require(not self.validate(receipt), "invalid TestRunReceipt")
        self.reserve((node, entry["acceptance_item_ref"], digest(receipt)), *run_identities(receipt))
        require(recorded_receipt(self.builds[node], receipt), "missing retained receipt")
        request = self.nodes[node]
        row = receipt["handoff"]
        require(matches(row, dict(row_id="H-012", receipt=receipt["receipt_id"], plan_unit_refs=request["source_plan_unit_ids"]))
                and "test_run_receipt" in row["schema_payload"] and receipt["evidence_refs"]
                and set(row["evidence_refs"]).issuperset(receipt["evidence_refs"] + receipt["visual_evidence_refs"]),
                "H-012 evidence or lineage mismatch")
        errors = receipt_binding_errors(receipt, request, entry=entry, blocked=blocked)
        require(not errors, ", ".join(errors))

    def accepted(self, assignment, revision, builders, driver_ref):
        node = assignment["worknode_ref"]
        binding = assignment["binding"]
        item = binding["acceptance_item_ref"]
        program = revision["execution_inputs"]
        self.shape(program, "execution_inputs")
        self.shape(revision["test_strategy_ref"], "binding_text")
        self.shape(revision["automation_surface"], "automation_surface")
        self.shape(revision["test_level"], "test_level")
        require(not duplicates(h["ref"] for h in program["helper_refs"]), "duplicate helper")
        reviewer = revision["reviewer_session_ref"]
        writer = revision["writer_session_ref"]
        require(filled(writer) and filled(reviewer) and reviewer != writer and reviewer not in builders,
                "check lacks independent acceptance")
        test_ids = [obs["test_id"] for obs in observations(binding)]
        reused = self.nodes[node]["test_binding"]["reused_test_ids"]
        expected = dict(worknode_ref=node, item_ref=item, plan_snapshot_ref=self.source["plan_snapshot_ref"],
                        baseline_ref=self.builds[node]["baseline_ref"], driver_proof_ref=driver_ref, accepted=True,
                        binding_sha256=digest(binding), accepted_check_sha256=digest(dict(binding=binding, execution_inputs=program)),
                        generated_test_ids=[t for t in test_ids if t not in reused], reused_test_ids=[t for t in test_ids if t in reused],
                        test_case_refs=[assignment["test_cases"][t] for t in test_ids])
        require(matches(revision, expected), f"{item} acceptance does not match approved inputs")
        ref = revision["accepted_check_ref"]
        require(self.approvals.setdefault(ref, (item, digest(revision))) == (item, digest(revision)),
                "approval identity collision")

    def attempt(self, receipt, revision, entry, target, failure, builders):
        node = revision["worknode_ref"]
        self.handoff(receipt, node, entry)
        require(matches(receipt, {key: revision[key] for key in ("test_strategy_ref", "test_level", "automation_surface",
                                                                "test_case_refs", "generated_test_ids", "reused_test_ids")}),
                "attempt differs from acceptance")
        rows = observations(entry)
        artifacts = list(dict.fromkeys(obs["required_artifact"] for obs in rows))
        require(matches(receipt, dict(target_ref=target, verification_command=entry["completion_command"],
                                      expected_artifacts=artifacts, error_count=0, skipped_count=0)),
                "attempt target, command, artifacts or counts")
        if failure:
            require(receipt["status"] == "failed" and receipt["failed_count"] > 0 and receipt["failure_refs"]
                    and receipt["passed_count"] + receipt["failed_count"] <= len(rows), "missing intended failure")
        else:
            require(matches(receipt, dict(status="passed", passed_count=len(rows), failed_count=0, failure_refs=[]))
                    and set(artifacts) <= set(receipt["evidence_refs"]), "missing passing proof")
        binding = self.nodes[node]["test_binding"]
        required = applicable_requirements(binding, entry)
        if VISUAL in required:
            self.capture(receipt, entry, revision, builders, required)
        return instant(receipt["started_at_utc"]), instant(receipt["ended_at_utc"])

    def history(self, receipt, approval, assignment, builders, first_start, driver_ref, driver_end, absence):
        entry = assignment["binding"]
        node = assignment["worknode_ref"]
        build = self.builds[node]
        run = receipt["check_execution"]
        previous = None
        through = driver_end
        for index, revision in enumerate(approval_chain(approval)):
            self.accepted(assignment, revision, builders, driver_ref)
            accepted = revision["accepted_sequence"]
            deadline = build["final_sequence"] if index else first_start
            require(ordered(accepted, deadline) and (previous is None or ordered(previous, accepted)),
                    "acceptance outside allowed window")
            previous = accepted
            refs = revision["prior_receipt_refs"]
            if absence is not None:
                require(refs == [] and revision["no_prior_build_ref"] == absence, "unproven first build")
                continue
            require("no_prior_build_ref" not in revision and references(refs), "baseline proof missing")
            kinds = ["unchanged"] if entry["loop_kind"] == "changes" else ["unchanged", "broken_copy"]
            require(len(refs) == len(kinds), "missing baseline or counterexample")
            for ref, kind in zip(refs, kinds):
                prior = build["prior_runs"][ref]
                attempt = prior["receipt"]
                require(matches(prior, dict(worknode_ref=node, acceptance_item_ref=entry["acceptance_item_ref"],
                                            check_id=entry["check_id"], kind=kind, driver_proof_ref=driver_ref,
                                            baseline_ref=revision["baseline_ref"], accepted_check_ref=revision["accepted_check_ref"],
                                            accepted_check_sha256=revision["accepted_check_sha256"]))
                        and ordered(previous, prior["sequence"], deadline) and attempt["receipt_id"] == ref
                        and "check_execution" not in attempt and "not_run_binding" not in attempt,
                        "prior run did not prove this revision before use")
                target = build["baseline_ref"]
                if kind == "broken_copy":
                    target = prior["broken_target_ref"]
                    require(target not in (build["baseline_ref"], build["target_ref"]), "broken copy not distinct")
                reason = entry.get("fails_on_base_because") if kind == "unchanged" else entry["broken_copy"]
                require(prior.get("failure_reason") == reason, "wrong reason for baseline result")
                start, end = self.attempt(attempt, revision, entry, target, bool(reason), builders)
                require(through is None or through <= start, "prior proof overlaps driver or previous attempt")
                previous, through = prior["sequence"], end
        require(matches(run, {key: approval[key] for key in ("accepted_check_ref", "accepted_check_sha256",
                                                            "execution_inputs", "prior_receipt_refs", "baseline_ref",
                                                            "driver_proof_ref")})
                and run.get("no_prior_build_ref") == absence, "execution differs from accepted revision")
        start, end = self.attempt(receipt, approval, entry, build["target_ref"], False, builders)
        require(through is None or through <= start, "final attempt overlaps prior proof")
        return end

    def driver(self, node, receipt, approval):
        driver = self.nodes[node]["unit_stage_card"]["driver"]
        kind = driver["kind"]
        if kind == "not_applicable":
            return None, None, None
        owner = driver.get("driver_request_ref", node)
        build = self.build(owner, owner != node)
        proof = build["driver_proof"]
        ref = proof["proof_ref"]
        require(filled(ref) and proof["passed"] is True and proof["command"] == driver["command"],
                "driver target not proven")
        if kind == "proven":
            require(driver["proof_ref"] == ref, "wrong approved driver")
        else:
            provider = self.nodes[owner]["unit_stage_card"]["driver"]
            items = set(provider["proof_item_refs"])
            refs = proof["receipt_refs"]
            require(digest(self.events[owner][ref]) == digest(proof)
                    and proof["build_ref"] == build["build_ref"] and set(proof["item_refs"]) == items
                    and references(proof["item_refs"]) and refs.keys() == items and references(list(refs.values()))
                    and ordered(build["final_sequence"], proof["sequence"]), "driver coordinator or roster mismatch")
            if build["status"] == "completed":
                require(ordered(proof["sequence"], build["completion"]["sequence"]), "driver proof too late")
            absence = None
            require(type(proof.get("first_build", False)) is bool, "invalid first build flag")
            if proof.get("first_build") is True:
                record = build["no_prior_build"]
                absence = record["ref"]
                require(filled(absence) and record["baseline_ref"] == build["baseline_ref"]
                        and ordered(record["sequence"], build["started_sequence"]), "prior build absence not established")
            ends = []
            for item, key in refs.items():
                if node == owner and item == approval["item_ref"]:
                    peer, decision = receipt, approval
                else:
                    row = build["driver_runs"][key]
                    peer, decision = row["receipt"], row["acceptance"]
                execution = peer["check_execution"]
                require(peer["receipt_id"] == key and execution["acceptance_item_ref"] == item
                        and execution["worknode_ref"] == owner and execution["replay_sequence"] <= proof["sequence"],
                        "driver run identity or time mismatch")
                ends.append(self.run(peer, decision, driver_item=True, absence=absence))
            if owner == node:
                return None, max(ends), absence
        accepted = approval_chain(approval)[0]["accepted_sequence"]
        require(ordered(proof["sequence"], accepted), "driver must be proved before acceptance")
        return ref, max(ends) if kind != "proven" else None, None

    def run(self, receipt, approval, driver_item=False, absence=None):
        run = receipt["check_execution"]
        node = run["worknode_ref"]
        item = run["acceptance_item_ref"]
        assignment = self.source["items"][item]
        entry = assignment["binding"]
        require(matches(assignment, dict(worknode_ref=node)) and approval["item_ref"] == item
                and "not_run_ref" not in entry and run["check_id"] == entry["check_id"], "wrong assigned check")
        build = self.elapsed(node)
        when = run["replay_sequence"]
        require(build["build_ref"] == run["build_ref"] and ordered(build["final_sequence"], when),
                "execution precedes final build")
        siblings = entry.get("journey", {}).get("sibling_request_refs", [])
        builders = set(build["builder_sessions"])
        first_start = build["started_sequence"]
        if siblings:
            review = build["feature_review"]
            require(matches(review, dict(feature_ref=feature(self.nodes[node]), build_ref=build["build_ref"],
                                         round_ref=run["review_round_ref"], verifier_session_ref=run["session_ref"]))
                    and ordered(build["final_sequence"], review["started_sequence"], when, review["reviewers_started_sequence"]),
                    "wrong review round, verifier or replay window")
            outputs = []
            driver_owner = self.nodes[node]["unit_stage_card"]["driver"].get("driver_request_ref")
            for sibling in siblings:
                other = self.elapsed(sibling, True)
                event = other["completion"]
                require(ordered(event["sequence"], review["started_sequence"]), "sibling joined too late")
                builders.update(other["builder_sessions"])
                if sibling != driver_owner:
                    first_start = min(first_start, other["started_sequence"])
                outputs.append(dict(worknode_ref=sibling, completion_receipt_ref=event["receipt_ref"],
                                    build_ref=other["build_ref"], output_ref=other["output_ref"]))
            require(len(outputs) == len(run["joined_outputs"]) and all(o in outputs for o in run["joined_outputs"])
                    and run["session_ref"] not in builders, "missing sibling or builder replay")
        else:
            require("review_round_ref" not in run and not run["joined_outputs"], "ordinary check has replay metadata")
            if build["status"] == "completed":
                require(ordered(when, build["completion"]["sequence"]), "ordinary proof after completion")
        driver_ref = driver_end = None
        if not driver_item:
            driver_ref, driver_end, absence = self.driver(node, receipt, approval)
            if self.nodes[node]["unit_stage_card"]["driver"]["kind"] == "driver_unit":
                return driver_end
        expected = observations(entry)
        require(len(expected) == len(run["observations"]), "partial observation")
        for row, observed in zip(expected, run["observations"]):
            require(matches(observed, {k: row[k] for k in ("observation_id", "surface", "test_id", "completion_command",
                                                         "required_artifact")})
                    and row["required_artifact"] in observed["evidence_refs"]
                    and set(observed["evidence_refs"]) <= set(receipt["evidence_refs"]), "wrong observation evidence")
        return self.history(receipt, approval, assignment, builders, first_start, driver_ref, driver_end, absence)


    def capture(self, receipt, entry, revision, builders, required):
        node = revision["worknode_ref"]
        request = self.nodes[node]
        build = self.builds[node]
        ref = receipt["capture_ref"]
        record = build["recordings"][ref]
        require(build["capture_issues"][ref] == digest(record), "capture differs from independent issuance")
        proof = record["proof"]
        self.shape(proof, "capture_proof")
        recipe = revision["recording_recipe"]
        self.shape(recipe, "recording_recipe")
        recipe_ref = request["unit_stage_card"]["recording_recipe_ref"]
        require(matches(recipe, dict(recipe_ref=recipe_ref, check_id=entry["check_id"],
                                     accepted_check_ref=revision["accepted_check_ref"],
                                     accepted_check_sha256=revision["accepted_check_sha256"],
                                     accepted_sequence=revision["accepted_sequence"]))
                and build["recipe_approvals"][revision["accepted_check_ref"]] == digest(recipe),
                "recipe not independently accepted for this revision")
        require(matches(proof, dict(recipe_ref=recipe_ref, recipe_sha256=digest(recipe), receipt_id=receipt["receipt_id"],
                                    target_ref=receipt["target_ref"], test_run_id=receipt["test_run_id"]))
                and proof["session_ref"] not in builders and proof["session_ref"] not in self.capture_sessions,
                "capture writer, run or target mismatch")
        self.capture_sessions.add(proof["session_ref"])
        if "check_execution" in receipt:
            require(receipt["check_execution"]["session_ref"] == proof["session_ref"], "wrong capture session")
        frames, start = self.film(receipt, record, build["capture_bytes"], required)
        rows = [o for o in observations(entry) if VISUAL in o.get("requirements", []) or VISUAL in unallocated(request["test_binding"])]
        require(len(rows) == len(recipe["steps"]) == len(proof["steps"]), "incomplete recording steps")
        last = -1
        results = []
        for row, step, observed in zip(rows, recipe["steps"], proof["steps"]):
            expected = row["expected_result"]
            result = expected["result"] if isinstance(expected, dict) else expected
            require(matches(step, dict(observation_id=row["observation_id"], action=entry["action"], result=result,
                                       second_look=entry["expected_result"]["second_look"]))
                    and matches(observed, dict(observation_id=step["observation_id"], view_refs=step["view_refs"])),
                    "recording does not cover accepted actions, views and expectations")
            action, result, look = (observed[k] for k in ("action_frame", "result_frame", "second_look_frame"))
            require(last < action <= result <= look < frames
                    and instant(receipt["started_at_utc"]) <= start + Fraction(action, 60)
                    and start + Fraction(look, 60) <= instant(receipt["ended_at_utc"]), "action or assertion outside run")
            last = look
            results.append(observed["result_met"] and observed["second_look_met"])
        failures = results.count(False)
        require(failures <= receipt["failed_count"] and results.count(True) <= receipt["passed_count"]
                and (len(rows) < len(observations(entry)) or (failures == 0) == (receipt["status"] == "passed")),
                "assertion outcome disagrees with check")
        sheets = proof["sheets"]
        require(frame_coverage(frames, [(s["first_frame"], s["frame_count"]) for s in sheets]), "frame coverage")
        film = record["artifact"]["capture_artifact_id"]
        refs = [film, proof["assertion_ref"], *[s["ref"] for s in sheets]]
        require(not duplicates(refs) and set(refs) <= set(receipt["visual_evidence_refs"]), "missing capture artifacts")
        self.reserve(self.identities[receipt["receipt_id"]], ref, proof["profile_ref"],
                     proof["capture_session_id"], proof["raw_capture_id"], *refs)
        for sheet in sheets:
            retained(build["capture_bytes"], sheet["ref"], sheet["sha256"])
        assertions = retained(build["capture_bytes"], proof["assertion_ref"], proof["assertion_sha256"])
        require(digest(json.loads(assertions)) == digest(dict(capture_session_id=proof["capture_session_id"],
                                                            recipe_sha256=proof["recipe_sha256"], steps=proof["steps"])),
                "retained assertions differ from capture")

    def film(self, receipt, record, bodies, required):
        session, raw, film, proof = (record[key] for key in ("session", "raw", "artifact", "proof"))
        segments, health = record["segments"], record["health"]
        family = next((f for f in self.families if f["$defs"]["test_capture_session"]["properties"]["schema_id"]["const"]
                       == session["schema_id"]), None)
        require(family is not None, "unknown recording family")
        for row, kind in ((session, "test_capture_session"), (raw, "raw_test_capture"), (film, "capture_artifact")):
            self.shape(row, kind, family)
        identity = session["capture_session_id"]
        target = session["effective_target"]
        lineage = session["lineage"]
        masking = session["masking"]
        project = self.source["project_ref"] if family["$defs"]["lineage"]["properties"]["project_id"].get("$ref") else None
        surfaces = {"browser": {"browser_page", "browser_workspace"},
                    "desktop_gui": {"desktop_window", "desktop_region"},
                    "mobile_device": {"android_emulator", "android_device", "apple_simulator", "apple_device"}}
        surface = receipt["automation_surface"]
        choices = {surface}
        if surface == "mixed":
            choices = {name for name, flag in (("browser", "browser_session_required"), ("mobile_device", "emulator_required"))
                       if flag in required} or set(surfaces)
        require(any(target["target_family"] in surfaces[name] for name in choices),
                "film is from a different automation surface")
        require(matches(lineage, dict(project_id=project, run_id=receipt["test_run_id"]))
                and matches(session, dict(state="complete", requested_target=target, capture_session_id=proof["capture_session_id"]))
                and session["mode"] not in ("trace_only", "off") and target["target_id"] == proof["target_id"]
                and matches(session["cadence_fps"], dict(requested=60, effective=60))
                and masking["privacy_review_state"] in ("not_required", "approved")
                and masking["requested_stage"] == masking["effective_stage"] != "display_only",
                "recording session, target, cadence or masking")
        cadence = dict(requested_cadence_fps=60, effective_cadence_fps=60)
        require(matches(film, dict(**cadence, capture_session_id=identity, target=target, lineage=lineage,
                                   requested_engine=session["engine"]["requested"], effective_engine=session["engine"]["effective"],
                                   requested_visibility=session["visibility"]["requested"],
                                   effective_visibility=session["visibility"]["effective"],
                                   dimensions=session["dimensions"], masking=masking, codec=session["codec"]["effective"],
                                   finalization_state="complete", pm_browser_authority_conferred=False))
                and film["recovery_state"] in ("not_needed", "recovered")
                and film["media_kind"] in {"video", "audio_video", "hybrid_video_trace"} and film["codec"] != "none",
                "missing complete recording")
        require(matches(raw, dict(raw_capture_id=proof["raw_capture_id"], capture_session_id=identity, target=target,
                                  capture_artifact_ref=film["capture_artifact_id"], content_hash=film["content_hash"],
                                  segment_refs=film["segment_refs"], continuity_state="continuous", gap_refs=[],
                                  immutable=True, derived_identity=False, reenactment=False)), "raw identity or gap")
        require(segments and len(segments) == len(health) == len(film["segment_refs"]) == len(film["health_receipt_refs"]),
                "missing segments or health evidence")
        first = instant(segments[0]["wall_start_utc"])
        origin = segments[0]["monotonic_start_ns"]
        stream = segments[0]["stream_id"]
        cursor, frames, previous = origin, 0, None
        clocks = {}
        media = sha256()
        size = 0
        for index, (part, report) in enumerate(zip(segments, health)):
            self.shape(part, "capture_segment_manifest", family)
            self.shape(report, "capture_health_receipt", family)
            self.reserve(self.identities[receipt["receipt_id"]], part["segment_id"], report["health_receipt_id"])
            end = part["monotonic_end_ns"]
            wall_end = instant(part["wall_end_utc"])
            calibration = part["clock_calibration"]
            require(matches(part, dict(capture_session_id=identity, stream_id=stream, target=target,
                                       segment_id=film["segment_refs"][index], sequence=segments[0]["sequence"] + index,
                                       previous_segment_hash=previous, finalization_state="finalized", immutable=True,
                                       starts_with_keyframe=True, codec=film["codec"], dimensions=film["dimensions"],
                                       container=session["codec"]["container"], masking=masking, audio=session["audio"],
                                       monotonic_start_ns=cursor))
                    and part["recovery_disposition"] in ("finalized", "recovered_finalized")
                    and matches(part["cadence_fps"], dict(requested=60, effective=60)), "discontinuous segment")
            require(cursor < end and calibration["valid_from_monotonic_ns"] <= cursor < end <= calibration["valid_to_monotonic_ns"]
                    and clocks.setdefault(calibration["calibration_id"], calibration) == calibration
                    and instant(part["wall_start_utc"]) == first + Fraction(cursor - origin, 10**9)
                    and wall_end == first + Fraction(end - origin, 10**9)
                    and wall_end <= instant(part["created_at_utc"]), "invalid segment clocks")
            counts = part["frame_health"]
            frames += counts["delivered_frames"]
            require(counts["health_state"] == "healthy" and counts["delivered_frames"] > 0
                    and not any(value for key, value in counts.items() if key not in ("health_state", "delivered_frames"))
                    and end - origin == round(Fraction(frames * 10**9, 60)), "frames missing or cadence changed")
            require(matches(report, dict(**cadence, health_receipt_id=film["health_receipt_refs"][index],
                                         capture_session_id=identity, stream_id=stream,
                                         runtime_resource_governor_permit_ref=session["runtime_resource_governor_permit_ref"],
                                         frame_health=counts, interval_start_monotonic_ns=cursor, interval_end_monotonic_ns=end,
                                         current_state="healthy", previous_state="healthy", effective_quality_changed=False,
                                         retained_evidence_degraded=False))
                    and instant(report["created_at_utc"]) >= wall_end, "health receipt mismatch")
            previous = part["content_hash"]
            body = retained(bodies, part["segment_id"], previous)
            require(len(body) == part["byte_size"], "segment size mismatch")
            media.update(body)
            size += len(body)
            cursor = end
        require(set(film["clock_calibration_refs"]) == clocks.keys() and references(film["clock_calibration_refs"])
                and instant(session["created_at_utc"]) <= first <= instant(receipt["started_at_utc"])
                and instant(receipt["ended_at_utc"]) <= wall_end <= instant(session["updated_at_utc"])
                and wall_end <= instant(film["created_at_utc"]) and wall_end <= instant(raw["created_at_utc"]),
                "capture excludes run or calibration")
        require(media.hexdigest() == film["content_hash"] and size == film["size_bytes"], "unretained film")
        return frames, first


    def blocked(self, receipt, node, entry):
        build = self.elapsed(node, True)
        self.handoff(receipt, node, entry, blocked=True)
        require(resolves_exception(self.source, self.nodes[node], entry) and receipt["target_ref"] == build["target_ref"]
                and receipt["not_run_binding"] == dict(worknode_ref=node, **{k: entry[k] for k in
                    ("acceptance_item_ref", "check_id", "blocker_ref", "not_run_ref")})
                and entry["not_run_ref"] in receipt["evidence_refs"], "not-run evidence not authorized")


def project_exception(proof, node, runs):
    source, nodes = proof.source, proof.nodes
    assignments = source["items"]
    visible, rejected = [], []
    skipped, attempts = {}, defaultdict(dict)
    unordered = set()
    identities = set()
    affected = defaultdict(set)
    for item, assignment in assignments.items():
        if "not_run_ref" in assignment["binding"]:
            affected[assignment["worknode_ref"]].add(item)
    require(node in affected, "no applicable exception")
    for receipt, decision in runs:
        blocked = "not_run_binding" in receipt
        require(blocked != ("check_execution" in receipt), "ambiguous run attribution")
        claim = receipt["not_run_binding" if blocked else "check_execution"]
        item = claim["acceptance_item_ref"]
        owner = claim["worknode_ref"]
        assignment = assignments[item]
        entry = assignment["binding"]
        require(owner == assignment["worknode_ref"] and blocked == ("not_run_ref" in entry)
                and claim.get("check_id", entry["check_id"]) == entry["check_id"], "unassignable run")
        refs = run_identities(receipt)
        require(identities.isdisjoint(refs), "colliding run or receipt")
        identities.update(refs)
        if blocked:
            require(decision is None and item not in skipped, "duplicate exception record")
            proof.blocked(receipt, owner, entry)
            skipped[item] = entry["testing_policy_override_ref"]
        else:
            replay = split(entry)
            valid = not proof.validate(receipt) and recorded_receipt(proof.builds.get(owner), receipt)
            attempt = Proof(nodes, source, proof.builds, proof.events, proof.validate, proof.shape, proof.families)
            failures = issues(attempt.run, receipt, decision) if valid else ["invalid or unretained replay"]
            if failures:
                require(replay or (valid and receipt["status"] != "passed"), "ordinary proof failed")
                rejected.append(dict(item_ref=item, test_run_id=receipt.get("test_run_id"),
                                     receipt_id=receipt.get("receipt_id"), status=receipt.get("status"), errors=failures))
            event = claim.get("replay_sequence")
            if sequence(event):
                require(event not in attempts[item], "ambiguous proof event")
                attempts[item][event] = None if failures else receipt["test_run_id"]
            else:
                unordered.add(item)
            if not valid:
                continue
            proof.incorporate(attempt)
        visible.append((owner, receipt))

    credit = {}
    for item, events in attempts.items():
        latest = events[max(events)]
        if item not in unordered and latest is not None:
            credit[item] = latest
    require(affected[node].intersection(skipped), "missing named exception")
    units = {}
    for name in {assignments[i]["worknode_ref"] for i in skipped}:
        for key in predecessors(proof.edges, name) | {name}:
            if key not in affected:
                continue
            local = {item for item, a in assignments.items() if a["worknode_ref"] == key and not split(a["binding"])}
            if local.intersection(affected[key]):
                require(local <= skipped.keys() | credit.keys(), "missing ordinary exception or proof")
                units[key] = EXCEPTION
    results = {}
    ready = True
    for group, record in source["features"].items():
        members = {name for name in nodes if feature(nodes[name]) == group}
        owed = set().union(*(affected.get(name, set()) for name in members))
        journey = record["journey_item_ref"]
        complete = all(not issues(proof.elapsed, name, True) for name in members)
        if journey and split(assignments[journey]["binding"]):
            complete &= journey in credit or journey in skipped
        complete &= owed <= skipped.keys() and all(
            all(split(assignments[item]["binding"]) or name in units for item in affected.get(name, ()))
            for name in members)
        if owed:
            results[group] = EXCEPTION if complete else None
        ready &= complete
    views = project_statuses(source, visible)
    for row in views["summary"]:
        item = row["item_ref"]
        row["proof_credit"] = credit.get(item) == row["test_run_id"]
        if item in skipped:
            row.update(completion_disposition=EXCEPTION,
                       completion_scope="feature" if split(assignments[item]["binding"]) else "unit")
    return dict(disposition=EXCEPTION, not_run=skipped, proven=sorted(credit), rejected_replays=rejected,
                views=views, completion=dict(units=units, features=results, summary=EXCEPTION if ready else None))


def retained(bodies, ref, expected):
    body = bytes.fromhex(bodies[ref])
    require(body and sha256(body).hexdigest() == expected, f"missing or changed artifact {ref}")
    return body
