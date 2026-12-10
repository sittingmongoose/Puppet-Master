#!/usr/bin/env python3
"""Sweep every merge-2 selected owner, with explicit retained-history witnesses.

This is a text/evidence check, never a new admission or a native execution claim.
The audit records every selected section, every matched clause, and the scope
of each retention decision. A missing owner or unreviewed decision fails closed.
"""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPORT = "reports/event-authority-20261116/admission-merge-2"
REVISION = None
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("ea_sweep_writer", ROOT / "scripts/pm-ea-admission-writer.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


def load(path):
    return json.loads(text(path))


@lru_cache(maxsize=100)
def text(path):
    if REVISION:
        return subprocess.check_output(["git", "-C", str(ROOT), "show", REVISION + ":" + path]).decode()
    return (ROOT / path).read_text()


@lru_cache(maxsize=2048)
def section(ref):
    path, unit = ref.split("#", 1)
    body = text(path)
    if path == "Plans/Decision_Log.md" and re.fullmatch(r"DL-\d+", unit):
        declared = w.unit_span(body, unit)
        if declared:
            start, end = declared
            return start, end, "\n".join(body.splitlines()[start - 1:end])
        matches = list(re.finditer(r"(?m)^#{1,6} (DL-\d+)\b[^\n]*$", body))
        selected = [(i, m) for i, m in enumerate(matches) if m[1] == unit]
        if len(selected) != 1:
            raise ValueError("decision scope is missing or ambiguous: " + ref)
        i, m = selected[0]
        stop = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        start = body.count("\n", 0, m.start()) + 1
        content = body[m.start():stop].rstrip("\n")
        return start, start + content.count("\n"), content
    span = (w.unit_span(body, unit) if re.fullmatch(r"[A-Z][A-Z0-9]*-\d+", unit)
            else w.heading_span(body, unit) or w.heading_span(body, "#" + unit))
    if not span:
        titles = re.findall(r"(?m)^#+\s+(" + re.escape(unit) + r"(?:[:\s–—].*)?)$", body)
        if len(titles) == 1:
            span = w.heading_span(body, titles[0])
    if not span:
        raise ValueError(f"unresolved selected owner: {ref}")
    start, end = span
    return start, end, "\n".join(body.splitlines()[start - 1:end])


def decision_binding_text(ref):
    """Read the decision's own scalar before matching its edition bindings.

    YAML wrapping can split a quoted schema ID or the following parenthesis.
    Decode only the uniquely declared unit; never join unrelated paragraphs
    or substitute another decision's policy.
    """
    _, _, body = section(ref)
    unit = ref.split('#', 1)[1]
    selected = []
    for block in re.finditer(r'(?ms)^```ya?ml\s*\n(.*?)^```', body):
        data = yaml.safe_load(block[1])
        if isinstance(data, dict) and data.get('plan_unit_id') == unit:
            value = data.get('canonical_text')
            if not isinstance(value, str):
                raise ValueError('decision has no canonical scalar: '+ref)
            selected.append(value)
    if len(selected) == 1:
        return selected[0]
    if selected or re.search(r'(?m)^plan_unit_id:', body):
        raise ValueError('decision canonical scalar is missing or ambiguous: '+ref)
    return body


def decision_binding_matches(body, scope, policy):
    binding = re.search(r'\b'+re.escape(scope)+r' `[^`]+` \((.*?)(?:, producer )', body, re.S)
    return bool(binding and policy_name(policy) in binding[1])


def assignment_decision_problem(subject, scope, decision, admission):
    """A current scope must be stated by the decision actually cited for it."""
    allowed={admission['decision_ref'],admission.get('original_admission_decision_ref',admission['decision_ref'])}
    body=decision_binding_text(decision)
    declared=set(re.findall(r'\b(?:scope policy|Its scope is)\s+`?(application_or_project|project_only|application_only)\b',body,re.I))
    if decision not in allowed or subject not in body or declared != {scope}:
        return dict(decision=decision,stated_scope=scope,decision_scopes=sorted(declared),
                    allowed_decisions=sorted(allowed))
    return None


@lru_cache(maxsize=2048)
def clauses(ref):
    """Decode YAML wrapping, while retaining physical line bounds and exact bytes."""
    first, _, body = section(ref)
    result = []
    blocks = list(re.finditer(r"(?ms)^```ya?ml\s*\n(.*?)^```", body))
    residual = body
    for block in blocks:
        data = yaml.compose(block[1])
        offset = first + body[:block.start(1)].count("\n")
        def visit(node, field):
            if isinstance(node, yaml.MappingNode):
                for key, child in node.value:
                    visit(child, field + "/" + key.value if field else key.value)
            elif isinstance(node, yaml.SequenceNode):
                for child in node.value:
                    visit(child, field)
            elif isinstance(node, yaml.ScalarNode):
                for paragraph in re.split(r"\n\s*\n", node.value):
                    if paragraph.strip():
                        result.append(dict(text=paragraph.strip(), field=field,
                                           line_start=offset + node.start_mark.line,
                                           line_end=offset + node.end_mark.line))
        visit(data, "")
        residual = residual.replace(block[0], "\n" * block[0].count("\n"))
    for i, line in enumerate(residual.splitlines(), first):
        if line.strip() and not line.startswith(("#", "ContractRef:")):
            result.append(dict(text=line.strip(), field="prose", line_start=i, line_end=i))
    return result


SIGNAL = re.compile(r"PENDING_RETENTION|missing_event_registration|\bquarantin\w*|\bfenced\b|"
                    r"(?:membership|registry).{0,75}\b(?:ABSENT|unregistered|not admitted)\b|"
                    r"no (?:retention )?class is selected|registry still selects|"
                    r"retention.{0,120}\b(?:pending|unresolved)\b|custody.{0,80}pending assignment", re.I)
HISTORY = re.compile(r"^(?:Historical (?:preparation|snapshot|registry|membership)|"
                     r"Preparation (?:history|snapshot)).*20\d\d-\d\d-\d\d", re.I)


def sentences(value):
    # Event/schema/version dots are not sentence separators (no following space).
    return re.split(r"(?<=[.!?])\s+(?=[A-Z`])", value)


def active_text(value):
    """Remove only explicitly bounded history, never the following live clause."""
    value = re.sub(r"Historical preparation snapshot \(20\d\d-\d\d-\d\d[^)]*\): «.*?»", "", value, flags=re.S)
    if HISTORY.search(value):
        current = re.search(r"Current (?:selected assignment|registration|retention|scope)", value)
        return value[current.start():] if current else ""
    return value


@lru_cache(maxsize=1)
def owner_index():
    # Routing only: the live section is always resolved and read independently.
    return {row["plan_unit_id"]: row["source_location"]["path"]
            for row in (json.loads(line) for line in text("Plans/.plan_index/plan_units.jsonl").splitlines() if line.strip())}


def graded_owner_refs(preparation, event):
    """Visit all named canonical Markdown evidence owners, including graded roles."""
    refs = set()
    def walk(value):
        if isinstance(value, dict):
            path, unit = value.get("path", "").split("@", 1)[0], value.get("unit")
            if path.startswith("Plans/") and path.endswith(".md") and unit:
                unit = unit.removeprefix("heading:").removeprefix("#")
                # Prepared generic labels have already been bound by the current
                # assessment. Only an actual, resolvable named section is an owner.
                try:
                    section(path + "#" + unit)
                except ValueError:
                    if re.fullmatch(r"[A-Z][A-Z0-9]*-\d+", unit):
                        raise
                else:
                    refs.add(path + "#" + unit)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(preparation.get("cells", {}))
    walk(load(REPORT + "/depth/" + event + ".json")["rows"][0]["cells"])
    source = preparation.get("grade_source", {})
    path = source.get("path") if isinstance(source, dict) else source
    if path:
        grade = load(path)
        matching = [row for row in grade.get("rows", []) if row.get("event_type") == event]
        for row in matching:
            walk(row.get("cells", {}))
    for unit in preparation.get("current_owner_units", []):
        if re.fullmatch(r"[A-Z][A-Z0-9]*-\d+", unit):
            owner = owner_index().get(unit)
            if not owner:
                raise ValueError("graded owner absent from unit routing index: " + unit)
            section(owner + "#" + unit)
            refs.add(owner + "#" + unit)
    return refs


def scope_policies(row):
    versions = row.get("payload_versions") or []
    if versions:
        return {v["scope_kind"]: v.get("retention_policy_ref", row.get("retention_policy_ref", {})) for v in versions}
    return {row["scope_policy"].removesuffix("_only"): row.get("retention_policy_ref", {})}


def policy_name(policy):
    return (policy["policy_id"] + "@" + policy["policy_version"] if policy.get("policy_id")
            else policy.get("setting_key", "ai.usage.usage-retention"))


CREW = {"crew.board_message_posted", "crew.board_message_read", "crew.board_messages_archived"}
GITHUB = {"auth.github.device_code.issued", "auth.github.token.polling", "auth.github.authenticated", "auth.github.failed", "auth.github.disconnected"}
GITHUB_COUNT = "Plans/storage-plan.md#Application-wide count buckets under the operational policy"


def scope_assignment(row, policies):
    parts = []
    for scope, selection in sorted(scope_policies(row).items()):
        name = policy_name(selection)
        policy = policies.get(selection.get("policy_id"), {})
        anchor_field = ("later_of=" + ",".join(policy["later_of"]) if policy.get("later_of")
                        else "anchor_kind=" + str(policy.get("anchor_kind")))
        details = (anchor_field + ", cardinality_scope=" + (str(policy["cardinality_scope"]) if policy.get("cardinality_scope") is not None else "null")
                   if policy else "anchor=" + str(selection.get("anchor")))
        if row.get("event_type") in CREW:
            # SP-351 overrides the base policy count partition for Application.
            details = "anchor_kind=run_completion, count in the " + ("SP-351 Server counterpart bucket" if scope == "application" else "Project partition")
        if row.get("event_type") == "filesafe.policy_degraded":
            details = "anchor_kind=terminal_transition, " + (
                "count in app:filesafe_policy_degraded, one dedicated bucket per Puppet Master Server under DL-2450"
                if scope == "application" else "cardinality_scope=project, count in the Project partition")
        parts.append(scope.capitalize() + " = " + name + " (" + details + ")")
    return ", ".join(parts)


def scope_clause_problem(value, row):
    selections = scope_policies(row)
    if len(selections) < 2:
        return False
    value = active_text(value)
    names = {policy_name(p) for p in selections.values()}
    if not any(name in value for name in names):
        return False
    if not re.search(r"event history|history retention|retention_policy_ref|(?:this|exact) family.{0,80}retention", value, re.I):
        return False
    # Separate source/checkpoint lifetimes are not event-history assignments.
    if re.search(r"(?:original|checkpoint|stored.value|application source)", value, re.I) and not re.search(r"event history|history retention", value, re.I):
        return False
    if len(names) == 1 and re.search(r"both (?:application and project|scopes)|application and project|project and application", value, re.I):
        return False
    if len(names) == 1 and all(re.search(r"\b"+scope+r"\b", value, re.I) for scope in selections):
        # One explicit event-history object can govern both scopes across
        # sentences; a separate effective count is not another policy object.
        named = set(re.findall(r"RP-[A-Z0-9-]+@[1-9][0-9]*\.[0-9]+\.[0-9]+", value))
        if named == names:
            return False
    scope_names = "|".join(re.escape(scope) for scope in selections)
    labels = list(re.finditer(r"\b(" + scope_names + r")(?=\s*(?:=|editions?\b|scopes?\b|versions?\b|event history\b|history\b|retention\b))", value, re.I))
    found = {}
    for i, label in enumerate(labels):
        stop = labels[i+1].start() if i+1 < len(labels) else len(value)
        found.setdefault(label[1].lower(), []).append(value[label.end():stop])
    return any(not any(policy_name(policy) in clause for clause in found.get(scope, []))
               for scope, policy in selections.items())


LIVE_CLAIM = re.compile(r"missing_event_registration|\bnot registered\b|\bunadmitted\b|\bquarantin\w*|"
                        r"\b(?:admission|membership|registration).{0,65}\b(?:absent|fenced|pending)\b|"
                        r"Nothing is admitted|\bpending\b|\bRT must\b|PENDING_RETENTION", re.I)


def additional_live_claims(value):
    for sentence in sentences(active_text(value)):
        if HISTORY.search(sentence.strip()):
            continue
        if not LIVE_CLAIM.search(sentence):
            continue
        if re.match(r"^(?:If|When)\b", sentence.strip(), re.I):
            continue
        if re.search(r"^(?:At preparation before|Preparation outcome \().*20\d\d-\d\d-\d\d", sentence):
            continue
        # These conditions test absent input, native implementation or a runtime
        # state; they do not claim this admitted registry row is absent.
        if re.search(r"Missing-registration refusal applies only if|only if the exact current|"
                     r"this registered family is not refused|does not fence|no longer|"
                     r"only while.{0,80}registration.{0,30}absent|refuses only an absent exact registration|retention pending blocks admission|"
                     r"remain disabled while.{0,90}(?:family|registration).{0,35}(?:is )?absent|"
                     r"(?:if|when).{0,140}(?:unregistered|registration.{0,30}absent)|"
                     r"(?:native|installation|implementation).{0,65}(?:pending|fenced)|"
                     r"\bpending_(?:request|operation|checkpoint)|pending (?:request|operation|CAS)", sentence, re.I):
            continue
        if re.search(r"\b(?:family|membership|admission|registration|current writes)\s+(?:remains?|is|are|stay|stays)\s+"
                     r"(?:unadmitted|quarantined|not registered|absent|fenced|prepared without admission|missing_event_registration)|"
                     r"static admission oracle still returns\s+`?missing_event_registration|"
                     r"Nothing is admitted|RT (?:still )?must (?:decide/confirm|materialize)|"
                     r"retention_policy_ref\s*(?:=|is|:)\s*`?PENDING_RETENTION_DECISION|"
                     r"\b(?:retention|policy|assignment)\s+(?:remains?\s+|is\s+)?(?:PENDING_RETENTION|pending|unresolved)", sentence, re.I):
            yield "active_graded_owner_claim", sentence


def stale_sentences(value, scope):
    retention_context = bool(re.search(r"retention|RP-[A-Z]|PENDING_RETENTION", value, re.I))
    value = re.sub(r"Historical preparation snapshot \(20\d\d-\d\d-\d\d[^)]*\): «.*?»", "", value)
    # An explicit dated historical suffix applies to the remainder of that
    # authored paragraph, not just the first physical/YAML-wrapped sentence.
    suffix = re.search(r"Historical (?:preparation|snapshot|registry|membership).{0,160}?20\d\d-\d\d-\d\d", value, re.I)
    value = value[:suffix.start()] if suffix else value
    for sentence in sentences(value):
        # A dated, explicitly historical suffix is not a current prescription.
        history = re.search(r"Historical (?:preparation|snapshot|registry|membership).{0,160}?20\d\d-\d\d-\d\d", sentence, re.I)
        active = sentence[:history.start()] if history else sentence
        if re.match(r"^(?:If|When)\b", active.strip(), re.I):
            continue
        if re.search(r"where explicitly marked", active, re.I):
            continue
        if re.search(r"(?:only while|remain disabled while).{0,90}(?:registration|family).{0,35}(?:is )?absent", active, re.I):
            continue
        if re.search(r"Missing-registration refusal applies only if|this registered family is not refused|"
                     r"only if the exact current|(?:only|when|if) (?:the )?(?:actual|exact).*registration.*absent", active, re.I):
            continue
        if re.search(r"(?:Preparation outcome|At preparation|At that search revision|At the time of preparation).{0,120}(?:20\d\d|before)", active, re.I):
            continue
        if re.search(r"(?:PENDING_RETENTION\w*`? is resolved|superseded|does not fence|no longer)", active, re.I):
            continue
        if (scope == "project_only" and re.search(r"(?:application|app)[ -](?:history|scope)|application .*PENDING_RETENTION", active, re.I)
                and not re.search(r"Project.{0,60}PENDING_RETENTION", active)):
            continue
        if re.search(r"PENDING_RETENTION|no (?:retention )?class is selected|"
                     r"custody.{0,80}pending assignment|"
                     r"\b(?:retention|policy|lifetime|expiry|deletion)\b[^.!?]{0,100}\b(?:remain|remains|is|are)\s+(?:pending|unresolved|undecided)\b", active, re.I) or (retention_context and re.search(r"neither is selected|no exact family assignment is established|admission remains fenced", active, re.I)):
            # A conditional refusal is still correct when it tests actual unresolved
            # inputs, rather than asserting the selected family's current state.
            if re.search(r"\b(?:if|when|actual absent|a PENDING|until)\b", active, re.I) and not re.search(r"\b(?:remains|is|policy:|policy_ref\s*[=:]?)\s*PENDING_RETENTION", active, re.I):
                continue
            yield "active_pending_retention", sentence
        elif re.search(r"Membership is ABSENT|registry still selects v2|"
                       r"static admission oracle still returns missing_event_registration|"
                       r"(?:family|membership).{0,60}(?:remains absent|is absent|is quarantined)", active, re.I):
            yield "active_registration_fence", sentence


def decision_scope(decision):
    _, _, body = section("Plans/Decision_Log.md#" + decision)
    objects = dict(re.findall(r"(?m)^\s*- ([a-z0-9_]+): (RP-[A-Z0-9-]+(?:@1\.0\.0)?)", body))
    stored_only = bool(re.search(r"separate event retention bindings retain their own rules", body))
    checkpoint_only = bool(re.search(r"saved-value rule,\s+not an event allowance", body, re.I))
    named = re.search(r"\b([a-z][a-z0-9_.]+),\s+([a-z][a-z0-9_.]+) and\s+([a-z][a-z0-9_.]+) are kept\b", body)
    return dict(section_sha256=hashlib.sha256(body.encode()).hexdigest(),
                stored_value_only=stored_only, checkpoint_only=checkpoint_only,
                explicit_event_scope=list(named.groups()) if named else None,
                objects=objects, title=body.splitlines()[0])


def postfix_owner_findings(registry, policies, ready, bodies=None):
    """Inspect every Crew binding copy and the shared GitHub count heading."""
    bodies = bodies or {}
    findings, checked = [], []
    for event in sorted(CREW):
        row = registry[event]
        refs = {registry[name]['payload_owner_doc'] for name in CREW}
        expected = scope_assignment(row, policies)
        count = 0
        for ref in sorted(refs):
            for clause in clauses(ref):
                value = bodies.get((ref, clause['line_start']), clause['text'])
                mentioned = {name for name in CREW if name in value}
                if clause['field'].endswith('preserved_exact_tokens') or (mentioned and event not in mentioned) or (not mentioned and ref != row['payload_owner_doc']):
                    continue
                active = active_text(value)
                if not re.search(r'event history selects', active, re.I):
                    continue
                count += 1
                if expected not in active:
                    findings.append(dict(event_type=event, lane='DO', ref=ref,
                        line_start=clause['line_start'], kind='crew_effective_count_partition', expected=expected))
        checked.append(dict(event_type=event, binding_copies=count))
        if count < 3:
            findings.append(dict(event_type=event, lane='DO', kind='crew_binding_coverage_missing', found=count))
    policy = policies['RP-COORDINATION-180D']
    expected_policy = dict(anchor_kind='run_completion', ttl_seconds=15552000,
        max_cardinality=1000000, cardinality_scope='project', overflow_action='evict_oldest_eligible')
    if any(policy.get(k) != v for k, v in expected_policy.items()):
        findings.append(dict(event_type='crew.board_message_posted', lane='DO', kind='crew_base_policy_changed'))
    _, _, body = section(GITHUB_COUNT)
    body = bodies.get(GITHUB_COUNT, body)
    current = body.split('**Boundary.**')[-1]
    required = ['SP-670', 'RP-OPERATIONAL-SECURITY-APPLICATION-2555D@1.0.0',
        'app:github_sign_in', 'DL-2145 through DL-2149', 'Application scope',
        'Native counting, refusal, expiry and cleanup remain NOT_RUN']
    defects = [x for x in required if x not in body]
    if any(name not in body for name in GITHUB):
        defects.append('five exact sign-in families')
    if re.search(r'they are not registered|families are not registered|once admitted every record|future admission', body, re.I):
        defects.append('present-tense unregistered sign-in claim')
    if 'registered all five GitHub sign-in families' not in current:
        defects.append('current registration boundary')
    for event in sorted(GITHUB):
        checked.append(dict(event_type=event, ref=GITHUB_COUNT, required=required))
        if defects:
            findings.append(dict(event_type=event, lane=ready[event]['lane'], ref=GITHUB_COUNT,
                kind='github_cross_family_registration_boundary', missing=defects))
    return findings, checked


def postfix_owner_mutations(registry, policies, ready):
    mutations = []
    for event in sorted(CREW):
        ref = registry[event]['payload_owner_doc']
        for clause in clauses(ref):
            if event in clause['text'] and 'Current selected assignment' in clause['text']:
                old = clause['text'].replace('count in the SP-351 Server counterpart bucket', 'cardinality_scope=project')
                findings, _ = postfix_owner_findings(registry, policies, ready, {(ref, clause['line_start']):old})
                mutations.append(dict(event_type=event, mutation='Application Project count restored',
                    killed=any(x['event_type']==event and x['kind']=='crew_effective_count_partition' for x in findings)))
                break
    _, _, body = section(GITHUB_COUNT)
    old_lines = [
        'The app:github_sign_in bucket is that decision’s retention assignment for the five families’ future admission; they are not registered and it admits nothing.',
        '**Boundary.** The five sign-in families are not registered, so no sign-in record is counted today. Native counting, refusal, expiry and cleanup remain NOT_RUN.'
    ]
    for old in old_lines:
        mutated = body + '\n' + old if not old.startswith('**Boundary') else body.split('**Boundary.**')[0] + old
        findings, _ = postfix_owner_findings(registry, policies, ready, {GITHUB_COUNT:mutated})
        mutations.append(dict(mutation=old, killed=all(any(x['event_type']==event and x['lane']==ready[event]['lane'] and x['kind']=='github_cross_family_registration_boundary' for x in findings) for event in GITHUB)))
    panels=load('Plans/panel_event_contracts/manifest.json')['families']
    for event in ('panel.redocked','panel.undocked'):
        row=registry[event]
        panel=next(x for x in panels if x['event_type']==event)
        admission=load('reports/event-authority-20260911/admission-records/'+event+'.json')
        original=admission['original_admission_decision_ref']
        refs={row['semantic_owner_doc'],row['payload_owner_doc'],'Plans/storage-plan.md#'+panel['sp'],
              'Plans/Automated_Testing_System.md#'+panel['ats']}
        for ref in sorted(refs):
            selected=[x for x in clauses(ref) if 'Current selected assignment' in x['text'] and event+'@' in x['text']]
            for clause in selected:
                match=re.search(r'as recorded by (Plans/Decision_Log\.md#DL-\d+)',clause['text'])
                positive=bool(match) and assignment_decision_problem(event,row['scope_policy'],match[1],admission) is None
                killed=assignment_decision_problem(event,row['scope_policy'],original,admission) is not None
                mutations.append(dict(event_type=event,ref=ref,line_start=clause['line_start'],
                    mutation='restore original Project-only decision as current two-scope authority',
                    positive=positive,killed=positive and killed))
            if len(selected)!=1:
                mutations.append(dict(event_type=event,ref=ref,mutation='current scope-summary coverage',killed=False))
    return mutations


def main():
    global REVISION
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--explore", action="store_true", help="include every signal for evidence review")
    p.add_argument("--revision", help="read every input at this Git edition, e.g. the received FIX3 head")
    args = p.parse_args()
    REVISION = args.revision
    ready = {r["event_type"]: r for f in ("readiness-list.json", "usage-readiness-list.json")
             for r in load(REPORT + "/" + f)["ready"]}
    assert len(ready) == 299
    registry = {r["event_type"]: r for r in load("Plans/event_family_registry.json")["families"]}
    stored = {r["family_id"]: r for r in load("Plans/storage_value_registry.json")["families"]}
    policies = {p["policy_id"]: p for p in load("Plans/storage_value_registry.json")["retention_policies"]}
    findings, signals, owners, decisions, revisions, claim_audit, scope_checks = [], [], [], [], [], [], []
    scope_cache = {}
    for event, preparation in sorted(ready.items()):
        row = registry[event]
        selections = scope_policies(row)
        if row['scope_policy'] == 'application_or_project' and set(selections) != {'application', 'project'}:
            raise ValueError('multi-scope family lacks an exact edition selection: ' + event)
        if len(selections) > 1:
            record = load('reports/event-authority-20260911/admission-records/' + event + '.json')
            decision_body = decision_binding_text(record['decision_ref'])
            checked = []
            for scope, policy in selections.items():
                token = policy_name(policy)
                valid = decision_binding_matches(decision_body, scope, policy)
                if policy.get('policy_id'):
                    valid = valid and policies[policy['policy_id']]['policy_version'] == policy['policy_version']
                checked.append(dict(scope=scope, policy=policy, decision_binding_matches=valid))
                if not valid:
                    findings.append(dict(event_type=event,lane=preparation['lane'],ref=record['decision_ref'],
                                         kind='scope_policy_not_in_governing_decision',scope=scope,expected=token))
            scope_checks.append(dict(event_type=event,decision=record['decision_ref'],editions=checked))
        delta = preparation.get("retention_delta", {})
        refs = {row["semantic_owner_doc"], row["payload_owner_doc"]}
        if event in GITHUB:
            refs.add(GITHUB_COUNT)
        refs.update(graded_owner_refs(preparation, event))
        refs.update(ref for ref in row["source_refs"] if ref.startswith("Plans/storage-plan.md#"))
        if delta.get("owner"):
            refs.add(delta["owner"])
        checkpoints = delta.get("existing_checkpoints", [])
        for checkpoint in checkpoints:
            refs.add(stored[checkpoint["family_id"]]["owner_doc"])
        for ref in sorted(refs):
            start, end, body = section(ref)
            owners.append(dict(event_type=event, lane=preparation["lane"], ref=ref,
                               line_start=start, line_end=end,
                               section_sha256=hashlib.sha256(body.encode()).hexdigest()))
            for clause in clauses(ref):
                value = clause["text"]
                if clause["field"].endswith("preserved_exact_tokens"):
                    continue  # A declared token is not a present-tense assertion.
                mentioned = {name for name in re.findall(r"\b[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+\b", value)
                             if name in registry}
                if LIVE_CLAIM.search(value):
                    claim_audit.append(dict(event_type=event, ref=ref, field=clause['field'],
                                            line_start=clause['line_start'], line_end=clause['line_end'],
                                            text=value, active_text=active_text(value), named_subjects=sorted(mentioned)))
                if mentioned and event not in mentioned:
                    for subject in sorted(mentioned & ready.keys()):
                        other = dict(event_type=subject, lane=ready[subject]['lane'], ref=ref,
                                     field=clause['field'], line_start=clause['line_start'], line_end=clause['line_end'])
                        for kind, sentence in additional_live_claims(value):
                            findings.append(dict(other, kind=kind, sentence=sentence))
                        for kind, sentence in stale_sentences(value, registry[subject]['scope_policy']):
                            findings.append(dict(other, kind=kind, sentence=sentence))
                        if scope_clause_problem(value, registry[subject]):
                            findings.append(dict(other, kind='dual_scope_retention_clause', sentence=value,
                                                 expected=scope_assignment(registry[subject], policies)))
                    continue
                base = dict(event_type=event, lane=preparation["lane"], ref=ref,
                            field=clause["field"], line_start=clause["line_start"], line_end=clause["line_end"],
                            clause_sha256=hashlib.sha256(value.encode()).hexdigest())
                for kind, sentence in additional_live_claims(value):
                    findings.append(dict(base, kind=kind, sentence=sentence))
                active = active_text(value)
                selections = scope_policies(row)
                if scope_clause_problem(value, row):
                    findings.append(dict(base, kind="dual_scope_retention_clause", sentence=value,
                                         expected=scope_assignment(row, policies)))
                if len(selections) > 1 and re.search(r"event history selects|(?:this|exact) family.{0,80}retention", active, re.I):
                    expected = scope_assignment(row, policies)
                    if "Current selected assignment" in active and expected not in active:
                        findings.append(dict(base, kind="dual_scope_retention_assignment", sentence=value,
                                             expected=expected))
                    record = load("reports/event-authority-20260911/admission-records/" + event + ".json")
                    decision_text = decision_binding_text(record["decision_ref"])
                    for scope, selection in selections.items():
                        token = policy_name(selection)
                        if not decision_binding_matches(decision_text, scope, selection):
                            findings.append(dict(base, kind="scope_policy_not_in_governing_decision", sentence=value,
                                                 scope=scope, expected=token, decision=record["decision_ref"]))
                if SIGNAL.search(value):
                    record = dict(base, historical=bool(HISTORY.search(value)),
                                  matched_sentences=[sentence for sentence in sentences(value) if SIGNAL.search(sentence)])
                    signals.append(record)
                    for kind, sentence in stale_sentences(value, row["scope_policy"]):
                        findings.append(dict(base, kind=kind, sentence=sentence))
                selected = re.search(r"Current selected assignment \(2026-11-19\): ([a-z0-9_.]+)@([^ ]+) is registered for ([a-z_]+).*?as recorded by (Plans/Decision_Log.md#DL-\d+)\. Its event history selects ([^;]+?)(?:;|\. The Application bucket)", value)
                if selected:
                    subject, version, family_scope, decision, policy = selected.groups()
                    selected_row = registry.get(subject, {})
                    rp = selected_row.get("retention_policy_ref", {})
                    expected = scope_assignment(selected_row, policies) if len(scope_policies(selected_row)) > 1 else policy_name(rp)
                    admission = load("reports/event-authority-20260911/admission-records/" + subject + ".json")
                    _, _, decision_body = section(decision)
                    if (version != selected_row.get("family_revision") or family_scope != selected_row.get("scope_policy")
                            or policy != expected or subject not in decision_body):
                        findings.append(dict(base, kind="current_assignment_differs_from_admitted_row", sentence=value))
                    problem=assignment_decision_problem(subject,family_scope,decision,admission)
                    if problem:
                        findings.append(dict(base,kind='current_scope_decision_mismatch',sentence=value,**problem))
                if (event == "usage.event" and ref == "Plans/Contracts_V0.md#CV-614"
                        and "Application source retention and coherent backup use this event's same explicit policy" in value):
                    findings.append(dict(base, kind="usage_source_borrows_event_policy", sentence=value))
                if re.search(r"retention|checkpoint|history|lifetime|expiry", value, re.I):
                    for sentence in sentences(value):
                        cited = re.findall(r"(?:Plans/Decision_Log\.md#|\b)(DL-\d+)", sentence)
                        if cited:
                            decisions.append(dict(base, sentence=sentence, cited=sorted(set(cited))))
                            for decision in sorted(set(cited)):
                                if decision not in scope_cache:
                                    scope_cache[decision] = decision_scope(decision)
                                scope = scope_cache[decision]
                                if (scope["explicit_event_scope"] and event not in scope["explicit_event_scope"]
                                        and re.search(r"retention|event detail|event history|lifetime|expiry", sentence, re.I)
                                        and re.search(r"\bunder\b", sentence, re.I)):
                                    findings.append(dict(base, kind="event_history_decision_scope", sentence=sentence,
                                                         decision=decision, decision_scope=scope))
                                # A stored-value-only decision cannot authorize event
                                # history. Naming its separate source/checkpoint is fine.
                                if ((scope["stored_value_only"] or scope["checkpoint_only"])
                                        and re.search(r"event history.{0,300}\bunder\b", sentence, re.I)
                                        and not re.search(r"does not|separate event|source.{0,40}only", sentence, re.I)):
                                    findings.append(dict(base, kind="event_history_decision_scope", sentence=sentence,
                                                         decision=decision, decision_scope=scope))
                                cp = re.search(r"(?:separate )?([a-z0-9_]+) checkpoint uses (RP-[A-Z0-9-]+@1\.0\.0), under", sentence)
                                if cp and scope["stored_value_only"] and scope["objects"].get(cp[1]) != cp[2]:
                                    findings.append(dict(base, kind="checkpoint_decision_scope", sentence=sentence,
                                                         decision=decision, decision_scope=scope))
    # These are definition changes, not members of the 299 admission count.
    for path in sorted((ROOT / REPORT / "revisions").glob("*.json")):
        doc = load(str(path.relative_to(ROOT)))
        event = doc["rows"][0]["event_type"]
        row = registry[event]
        ref = row["semantic_owner_doc"]
        start, end, body = section(ref)
        errors = [dict(kind=kind, sentence=sentence) for clause in clauses(ref)
                  for kind, sentence in stale_sentences(clause['text'], row['scope_policy'])]
        _, _, payload_body = section(row["payload_owner_doc"])
        resource = row["payload_schema_ref"]
        schema = load(resource["path"])
        for part in resource.get("json_pointer", "#").removeprefix("#").split("/")[1:]:
            schema = schema[part.replace("~1", "/").replace("~0", "~")]
        schema_id = schema.get("properties", {}).get("schema_id", {}).get("const") or schema.get("$id")
        if schema_id != row["payload_schema_id"]:
            errors.append(dict(kind="selected_resource_schema_id_mismatch", sentence=str(schema_id)))
        revisions.append(dict(event_type=event, ref=ref, selected_schema=row["payload_schema_id"],
                              payload_owner=row["payload_owner_doc"], selected_resource=resource,
                              mentions_selected_resource=(row["payload_schema_id"] in body + payload_body
                                  or Path(resource["path"]).name in body + payload_body),
                              decision=doc["decision_ref"], errors=errors))
        findings.extend(dict(event_type=event, lane="S5b", ref=ref, **error) for error in errors)
    assert len(revisions) == 8
    extra, postfix_checks = postfix_owner_findings(registry, policies, ready)
    findings.extend(extra)
    mutations = postfix_owner_mutations(registry, policies, ready) if args.self_test else []
    findings.extend(dict(event_type="shared", lane="shared", kind="postfix_mutation_survived", mutation=x) for x in mutations if not x["killed"])
    result = dict(schema_id="pm.ea.owner_sweep.v1", admitted_families=len(ready),
                  input_revision=REVISION or "working_tree", script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  selected_sections=len(owners), owners=owners, signals=signals, claim_audit=claim_audit,
                  multi_scope_checks=scope_checks, postfix_checks=postfix_checks, mutations=mutations,
                  retention_citations=decisions, decision_scopes=scope_cache, revisions=revisions, findings=findings,
                  by_lane={lane:dict(families=len({x['event_type'] for x in findings if x['lane']==lane}),
                                     findings=sum(x['lane']==lane for x in findings))
                           for lane in sorted({x['lane'] for x in ready.values()} | {'S5b'})})
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(dict(families=len(ready), selected_sections=len(owners), signals=len(signals),
                          retention_citations=len(decisions), findings=len(findings))))
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
