#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
from typing import Any

Record = dict[str, Any]

MEANINGS = ("empty", "missing", "repeated")

LONGEST_PACKET = 60_000

STATED_ONCE = {
    "terms": ("term",),
    "decisions": ("decision_ref",),
    "input_meanings": ("way_in", "input"),
    "must_call": ("name", "file"),
    "agreements": ("agreement_id",),
    "own_tests": ("path",),
    "check_looks_for": ("acceptance_item_ref",),
    "done_when": ("condition_id",),
    "not_built_here": ("what_ref",),
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def text_at(place: Record, sources: dict[str, str]) -> str:
    return sources.get(place["source_ref"], "")[place["start_offset"] : place["end_offset"]]


def stands_in(text: str, name: str) -> bool:
    before = r"(?<![\w$])" if re.match(r"[\w$]", name) else ""
    after = r"(?![\w$])" if re.search(r"[\w$]\Z", name) else ""
    return re.search(before + re.escape(name) + after, text) is not None


def covers(outer: Record, inner: Record) -> bool:
    return (
        outer["source_ref"] == inner["source_ref"]
        and outer["start_offset"] <= inner["start_offset"]
        and inner["end_offset"] <= outer["end_offset"]
    )


def by_writer(entry: Record) -> bool:
    return entry["filled"]["by"] == "writer"


def requirements_of(request: Record, pack: Record) -> set[str]:
    return {ref for unit in units_of(request, pack) for ref in unit["requirement_refs"]}


def units_of(request: Record, pack: Record) -> list[Record]:
    return [unit for unit in pack["plan_units"] if unit["plan_unit_id"] in request["source_plan_unit_ids"]]


def touched(request: Record) -> set[str]:
    return {*request["write_set_candidates"], *request["implementation_surfaces"]}


def waits_for(request_id: str, requests: dict[str, Record]) -> set[str]:
    found: set[str] = set()
    open_ids = [request_id]
    while open_ids:
        for ref in requests[open_ids.pop()]["ordering"]["depends_on"]:
            if ref in requests and ref not in found:
                found.add(ref)
                open_ids.append(ref)
    return found


def shares(one: Record, other: Record) -> bool:
    return bool(
        touched(one) & touched(other)
        or set(one["write_set_candidates"]) & set(other["read_set"])
        or set(other["write_set_candidates"]) & set(one["read_set"])
    )


def packet_text(request: Record, pack: Record) -> str:
    carried = request["carried"]
    places = [entry["place"] for name in ("passages", "terms", "decisions") for entry in carried[name]]
    said = [
        *(text_at(place, pack["sources"]) for place in places),
        *(pack["acceptance_items"].get(ref, "") for ref in request["source_acceptance_unit_ids"]),
        *(entry[name] for entry in carried["input_meanings"] for name in ("way_in", "input", *MEANINGS)),
        *(entry[name] for entry in carried["must_call"] for name in ("name", "file", "handles")),
        *(entry["value"] for entry in carried["agreements"]),
        *(entry[name] for entry in carried["done_when"] for name in ("command", "expected_result")),
        *request["write_set_candidates"],
        *request["read_set"],
    ]
    return "\n".join(said)


def repeated_entries(request: Record) -> list[str]:
    findings = []
    for field, keys in STATED_ONCE.items():
        named = [" / ".join(entry[key] for key in keys) for entry in request["carried"][field]]
        findings += [f"stated_twice: {field} {name}" for name in sorted(set(named)) if named.count(name) > 1]
    return findings


def changed_texts(request: Record, pack: Record) -> list[str]:
    return [
        f"changed_text: {entry['place']['source_ref']}"
        for name in ("passages", "terms", "decisions")
        for entry in request["carried"][name]
        if sha256_text(text_at(entry["place"], pack["sources"])) != entry["place"]["text_sha256"]
    ]


def missing_passages(request: Record, pack: Record) -> list[str]:
    passages = [entry["place"] for entry in request["carried"]["passages"]]
    wanted = [(unit["plan_unit_id"], unit["section"]) for unit in units_of(request, pack)]
    wanted += [
        (sentence["sentence_id"], sentence["place"])
        for sentence in pack["sentences"]
        if set(sentence.get("requirement_refs", [])) & requirements_of(request, pack)
    ]
    findings = [f"text_not_carried: {name}" for name, place in wanted if not any(covers(passage, place) for passage in passages)]
    binding = {*request["source_plan_unit_ids"], *requirements_of(request, pack)}
    carried = {entry["decision_ref"] for entry in request["carried"]["decisions"]}
    return findings + [
        f"decision_not_carried: {decision['decision_ref']}"
        for decision in pack["decisions"]
        if binding & set(decision["names"]) and decision["decision_ref"] not in carried
    ]


def items_for(sentence: Record, request: Record, pack: Record) -> set[str]:
    wanted = set(sentence.get("requirement_refs", []))
    items = {ref for unit in units_of(request, pack) if wanted & set(unit["requirement_refs"]) for ref in unit["acceptance_item_refs"]}
    return items & set(request["source_acceptance_unit_ids"])


def sentence_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    for passage in request["carried"]["passages"]:
        if passage["kind"] != "user_words":
            continue
        accounts = {account["sentence_id"]: account for account in passage["sentences"]}
        for sentence in pack["sentences"]:
            if not covers(passage["place"], sentence["place"]):
                continue
            name = sentence["sentence_id"]
            account = accounts.get(name)
            if account is None:
                findings.append(f"sentence_without_account: {name}")
            elif any(account[kind] != sentence.get(kind) for kind in ("defines", "binds_nothing_because") if kind in account):
                findings.append(f"account_differs_from_plan: {name}")
            elif not set(account.get("built_here", [])) <= items_for(sentence, request, pack):
                findings.append(f"account_names_nothing: {name}")
            elif not set(account.get("built_by_request_ids", [])) <= set(requests):
                findings.append(f"account_names_nothing: {name}")
    return findings


def file_findings(request: Record, pack: Record) -> list[str]:
    return [
        f"folder_instead_of_file: {path}"
        for path in request["write_set_candidates"]
        if any(known.startswith(f"{path}/") for known in pack["project_files"])
    ]


def own_test_findings(request: Record) -> list[str]:
    own = [entry["path"] for entry in request["carried"]["own_tests"]]
    if request["write_set_candidates"] and not own:
        return ["hole_no_file_for_own_tests"]
    return [f"own_test_outside_files: {path}" for path in own if path not in request["write_set_candidates"]]


def item_findings(request: Record, pack: Record) -> list[str]:
    named = {*request["source_acceptance_unit_ids"], *(entry["what_ref"] for entry in request["carried"]["not_built_here"])}
    return [f"item_not_named: {ref}" for unit in units_of(request, pack) for ref in unit["acceptance_item_refs"] if ref not in named]


def term_findings(request: Record, pack: Record) -> list[str]:
    carried = request["carried"]
    promises = "\n".join(
        [
            *(pack["acceptance_items"].get(ref, "") for ref in request["source_acceptance_unit_ids"]),
            *(entry["expected_result"] for entry in carried["done_when"]),
            *(text for entry in carried["check_looks_for"] for text in entry["looks_for"]),
        ]
    ).casefold()
    defined = {entry["term"] for entry in carried["terms"]}
    return [
        f"term_without_definition: {sentence['defines']}"
        for sentence in pack["sentences"]
        if "defines" in sentence and sentence["defines"].casefold() in promises and sentence["defines"] not in defined
    ]


def must_call_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    earlier = waits_for(request["request_id"], requests)
    listed = {(entry["name"], entry["file"]) for entry in request["carried"]["must_call"]}
    wanted = {
        (entry["name"], entry["file"]) for entry in pack["must_call"] if entry["plan_unit_id"] in request["source_plan_unit_ids"]
    }
    findings = [f"must_call_not_carried: {name}" for name, _ in sorted(wanted - listed)]
    for entry in request["carried"]["must_call"]:
        maker = entry["made_by_request_id"]
        known = stands_in(pack["project_files"].get(entry["file"], ""), entry["name"]) if maker is None else maker in earlier
        if not known:
            findings.append(f"must_call_not_found: {entry['name']}")
        if not entry["handles"].strip():
            findings.append(f"hole_must_call_without_handling: {entry['name']}")
    return findings


def input_findings(request: Record, pack: Record) -> list[str]:
    findings = []
    rows: dict[tuple[str, str], Record] = {}
    for row in request["carried"]["input_meanings"]:
        rows.setdefault((row["way_in"], row["input"]), row)
    for wanted in pack["inputs"]:
        if wanted["plan_unit_id"] not in request["source_plan_unit_ids"]:
            continue
        name = f"{wanted['way_in']} / {wanted['input']}"
        row = rows.get((wanted["way_in"], wanted["input"]))
        stated = {meaning: wanted[meaning] for meaning in MEANINGS if wanted.get(meaning)}
        if row is None or any(not row[meaning].strip() for meaning in MEANINGS):
            findings.append(f"hole_input_without_meaning: {name}")
        elif any(row[meaning] != text for meaning, text in stated.items()):
            findings.append(f"meaning_differs_from_plan: {name}")
        elif by_writer(row) and len(stated) == len(MEANINGS):
            findings.append(f"answer_without_hole: {name}")
    return findings


def agreement_findings(request: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    own_id = request["request_id"]
    carried = request["carried"]
    shown = {entry["shows_agreement_id"] for entry in carried["done_when"]}
    looked_for = {text for entry in carried["check_looks_for"] for text in entry["looks_for"]}
    for agreement in carried["agreements"]:
        name = agreement["agreement_id"]
        partners = sorted({agreement["owner_request_id"], *agreement["used_by_request_ids"]} - {own_id})
        findings += [
            f"agreement_differs: {name} with {partner}"
            for partner in partners
            if partner not in requests or agreement not in requests[partner]["carried"]["agreements"]
        ]
        if by_writer(agreement) and not any(shares(request, requests[partner]) for partner in partners if partner in requests):
            findings.append(f"answer_without_hole: {name}")
        if agreement["owner_request_id"] == own_id and name not in shown and agreement["value"] not in looked_for:
            findings.append(f"hole_made_for_others_unshown: {name}")
        if name in shown and agreement["value"] in looked_for:
            findings.append(f"answer_without_hole: {name}")
    for other_id, other in requests.items():
        agreed = any(other_id in {entry["owner_request_id"], *entry["used_by_request_ids"]} for entry in carried["agreements"])
        if other_id != own_id and shares(request, other) and not agreed:
            findings.append(f"hole_sharing_without_agreement: {other_id}")
    return findings


def check_findings(request: Record, pack: Record) -> list[str]:
    packet = packet_text(request, pack)
    findings = [
        f"hole_looked_for_not_in_packet: {text}"
        for entry in request["carried"]["check_looks_for"]
        for text in entry["looks_for"]
        if not stands_in(packet, text)
    ]
    return findings + ([f"packet_too_long: more than {LONGEST_PACKET} characters"] if len(packet) > LONGEST_PACKET else [])


def plan_findings(pack: Record) -> list[str]:
    listed = [ref for unit in pack["plan_units"] for ref in unit["acceptance_item_refs"]]
    return [
        f"plan_unit_without_{field}: {unit['plan_unit_id']}"
        for unit in pack["plan_units"]
        for field in ("requirement_refs", "acceptance_item_refs")
        if not unit[field]
    ] + [f"item_in_{listed.count(ref)}_plan_units: {ref}" for ref in pack["acceptance_items"] if listed.count(ref) != 1]


def graph_findings(pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = plan_findings(pack)
    holders = [ref for request in requests.values() for ref in request["source_acceptance_unit_ids"]]
    findings += [f"item_held_{holders.count(ref)}_times: {ref}" for ref in pack["acceptance_items"] if holders.count(ref) != 1]
    built = {
        account["sentence_id"]
        for request in requests.values()
        for passage in request["carried"]["passages"]
        for account in passage.get("sentences", [])
        if "built_here" in account
    }
    findings += [
        f"sentence_built_nowhere: {sentence['sentence_id']}"
        for sentence in pack["sentences"]
        if sentence.get("requirement_refs") and sentence["sentence_id"] not in built
    ]
    ids = sorted(requests)
    for index, one in enumerate(ids):
        for other in ids[index + 1 :]:
            ordered = one in waits_for(other, requests) or other in waits_for(one, requests)
            both = set(requests[one]["write_set_candidates"]) & set(requests[other]["write_set_candidates"])
            findings += [] if ordered else [f"file_changed_side_by_side: {path}" for path in sorted(both)]
    return findings


def carry_findings(pack: Record, request_list: list[Record]) -> dict[str, list[str]]:
    requests = {request["request_id"]: request for request in request_list}
    findings = {
        request_id: [
            *repeated_entries(request),
            *changed_texts(request, pack),
            *missing_passages(request, pack),
            *sentence_findings(request, pack, requests),
            *item_findings(request, pack),
            *file_findings(request, pack),
            *own_test_findings(request),
            *term_findings(request, pack),
            *must_call_findings(request, pack, requests),
            *input_findings(request, pack),
            *agreement_findings(request, requests),
            *check_findings(request, pack),
        ]
        for request_id, request in requests.items()
    }
    findings["workgraph"] = graph_findings(pack, requests)
    return {name: found for name, found in findings.items() if found}
