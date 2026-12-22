#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

Record = dict[str, Any]

MEANINGS = ("empty", "missing", "repeated")

LONGEST_PACKET = 60_000

SETUP_RULE = "PWIZ-134"
DRIVER_RULE = "PWIZ-117"

PACK_KEYS = (
    "sources",
    "sentences",
    "questions",
    "amendments",
    "journeys",
    "context_records",
    "plan_units",
    "acceptance_items",
    "decisions",
    "inputs",
    "exclusions",
    "has_test_layout",
    "project_files",
)

BLANK_LINES = re.compile(r"\n(?:[ \t]*\n)+")
QUOTED_NAME = re.compile(r"`([^`\n]+)`|\"([^\"\n]+)\"|“([^”\n]+)”")
ENTRY_BREAK = re.compile(r"\n(?=[ \t]*(?:[-*|]|\d+\.))")
SENTENCE_BREAK = re.compile(r"(?<=[.!?])[\"'”)]*[ \t\n]+(?=[^a-z\s])|\n(?=[ \t]*(?:[-*|#]|\d+\.))")

STATED_ONCE = {
    "terms": ("term", "place"),
    "decisions": ("decision_ref",),
    "input_meanings": ("way_in", "input"),
    "must_call": ("name", "file"),
    "agreements": ("agreement_id",),
    "own_tests": ("path",),
    "check_looks_for": ("acceptance_item_ref",),
    "done_when": ("condition_id",),
    "not_built_here": ("what_ref",),
    "context_records": ("decision_id",),
    "unit_splits": ("plan_unit_id",),
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def text_at(place: Record, sources: dict[str, str]) -> str:
    return sources.get(place["source_ref"], "")[place["start_offset"] : place["end_offset"]]


def whole_paragraphs(place: Record, sources: dict[str, str]) -> Record:
    text = sources.get(place["source_ref"], "")
    earlier = [found.end() for found in BLANK_LINES.finditer(text, 0, place["start_offset"])]
    later = BLANK_LINES.search(text, place["end_offset"])
    return {**place, "start_offset": max(earlier, default=0), "end_offset": later.start() if later else len(text.rstrip())}


def parts_of(place: Record, sources: dict[str, str], breaks: re.Pattern[str]) -> list[Record]:
    text = text_at(place, sources)
    found = [(at.start(), at.end()) for at in breaks.finditer(text)]
    starts, ends = [0, *(end for _, end in found)], [*(start for start, _ in found), len(text)]
    return [
        {**place, "start_offset": place["start_offset"] + start, "end_offset": place["start_offset"] + end, "text_sha256": sha256_text(text[start:end])}
        for start, end in zip(starts, ends)
        if text[start:end].strip()
    ]


def whole_definition(place: Record, sources: dict[str, str]) -> Record:
    entries = [entry for entry in parts_of(whole_paragraphs(place, sources), sources, ENTRY_BREAK) if overlaps(entry, place)]
    return {**place, "start_offset": entries[0]["start_offset"], "end_offset": entries[-1]["end_offset"]}


def numbered_sentences(prefix: str, place: Record, sources: dict[str, str]) -> list[Record]:
    parts = [part for paragraph in parts_of(place, sources, BLANK_LINES) for part in parts_of(paragraph, sources, SENTENCE_BREAK)]
    return [{"sentence_id": f"{prefix}.{number}", "place": part} for number, part in enumerate(parts, start=1)]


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


def overlaps(one: Record, other: Record) -> bool:
    return (
        one["source_ref"] == other["source_ref"]
        and one["start_offset"] < other["end_offset"]
        and other["start_offset"] < one["end_offset"]
    )


def by_writer(entry: Record) -> bool:
    return entry["filled"]["by"] == "writer"


def requirements_of(request: Record, pack: Record) -> set[str]:
    return {ref for unit in units_of(request, pack) for ref in unit["requirement_refs"]}


def units_of(request: Record, pack: Record) -> list[Record]:
    return [unit for unit in pack["plan_units"] if unit["plan_unit_id"] in request["source_plan_unit_ids"]]


def binding_units(request: Record, pack: Record) -> list[Record]:
    built = requirements_of(request, pack)
    return [unit for unit in pack["plan_units"] if not unit["acceptance_item_refs"] and built & set(unit["requirement_refs"])]


def quoted_places(request: Record) -> list[Record]:
    return [entry["place"] for name in ("passages", "decisions") for entry in request["carried"][name]]


def amended_by(text: Record, pack: Record) -> set[str]:
    named = text_at(text, pack["sources"]).partition("\n")[0].partition("Amendment to ")[2]
    listed = {ref for ref, places in pack["amendments"].items() if any(overlaps(place, text) for place in places)}
    units = {unit["plan_unit_id"] for unit in pack["plan_units"]}
    return units & listed | ({ref for ref in units if stands_in(named, ref)} if named else set())


def drawn_units(request: Record, pack: Record) -> list[Record]:
    quoted = quoted_places(request)
    drawn = {*request["source_plan_unit_ids"], *(ref for place in quoted for ref in amended_by(place, pack))}
    drawn |= {unit["plan_unit_id"] for unit in pack["plan_units"] if any(overlaps(unit["section"], place) for place in quoted)}
    units = {unit["plan_unit_id"]: unit for unit in pack["plan_units"]}
    open_ids = [ref for ref in drawn if ref in units]
    while open_ids:
        amended = amended_by(units[open_ids.pop()]["section"], pack) - drawn
        drawn |= amended
        open_ids.extend(amended)
    return [unit for unit in pack["plan_units"] if unit["plan_unit_id"] in drawn]


def named_by(request: Record, pack: Record) -> set[str]:
    return {*request["source_plan_unit_ids"], *requirements_of(request, pack)}


def binds(entry: Record, request: Record, pack: Record) -> bool:
    return not entry["names"] or bool(named_by(request, pack) & set(entry["names"]))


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
    elsewhere = [entry["what_ref"] for entry in carried["not_built_here"]]
    places = [entry["place"] for name in ("passages", "terms", "decisions") for entry in carried[name]]
    places += [sentence["place"] for sentence in pack["sentences"] if sentence["sentence_id"] in elsewhere]
    said = [
        *(text_at(place, pack["sources"]) for place in places),
        *(pack["acceptance_items"].get(ref, "") for ref in [*request["source_acceptance_unit_ids"], *elsewhere]),
        *(entry["because"] for entry in carried["not_built_here"]),
        *(entry[name] for entry in carried["input_meanings"] for name in ("way_in", "input", *MEANINGS)),
        *(entry[name] for entry in carried["must_call"] for name in ("name", "file", "handles")),
        *(entry["value"] for entry in carried["agreements"]),
        *(entry[name] for entry in carried["done_when"] for name in ("command", "expected_result")),
        *request["write_set_candidates"],
        *request["read_set"],
    ]
    return "\n".join(said)


def label(value: str | Record) -> str:
    return value if isinstance(value, str) else f"{value['source_ref']}:{value['start_offset']}"


def repeated_entries(request: Record) -> list[str]:
    on_the_card = request["unit_stage_card"]["worknode_ref"]
    findings = [f"stated_twice: request_id and {on_the_card}"] if on_the_card != request["request_id"] else []
    for field, keys in STATED_ONCE.items():
        named = [" / ".join(label(entry[key]) for key in keys) for entry in request["carried"][field]]
        findings += [f"stated_twice: {field} {name}" for name in sorted(set(named)) if named.count(name) > 1]
    return findings


def changed_texts(request: Record, pack: Record) -> list[str]:
    return [
        f"changed_text: {entry['place']['source_ref']}"
        for name in ("passages", "terms", "decisions", "context_records")
        for entry in request["carried"][name]
        if sha256_text(text_at(entry["place"], pack["sources"])) != entry["place"]["text_sha256"]
    ]


def with_amendments(wanted: list[tuple[str, Record]], pack: Record) -> list[tuple[str, Record]]:
    return wanted + [(f"amendment of {name}", place) for name, _ in wanted for place in pack["amendments"].get(name, [])]


def left_out(finding: str, name: str, place: Record, printed: list[Record], pack: Record) -> list[str]:
    paragraphs = parts_of(place, pack["sources"], BLANK_LINES)
    missing = [part for part in paragraphs if not any(covers(text, part) for text in printed)]
    if len(missing) == len(paragraphs):
        return [f"{finding}: {name}"]
    return [f"paragraph_left_out: {name}: {text_at(part, pack['sources'])[:60]}" for part in missing]


def missing_passages(request: Record, pack: Record) -> list[str]:
    passages = [entry["place"] for entry in request["carried"]["passages"]]
    decisions = request["carried"]["decisions"]
    printed = quoted_places(request)
    built = requirements_of(request, pack)
    contracts = binding_units(request, pack)
    drawn = [(unit["plan_unit_id"], unit["section"]) for unit in drawn_units(request, pack) if unit not in contracts]
    wanted = [
        (sentence["sentence_id"], sentence["place"])
        for sentence in pack["sentences"]
        if built & set(sentence.get("requirement_refs", []))
    ]
    answers = {passage["source_ref"] for passage in passages} & set(pack["questions"])
    wanted += [(f"question of {answer}", pack["questions"][answer]) for answer in sorted(answers)]
    findings = [found for name, place in with_amendments(drawn, pack) for found in left_out("text_not_carried", name, place, printed, pack)]
    findings += [found for name, place in with_amendments(wanted, pack) for found in left_out("text_not_carried", name, place, passages, pack)]
    findings += [
        f"passage_cut_short: {entry['passage_id']}"
        for entry in request["carried"]["passages"]
        if entry["kind"] == "user_words" and not covers(entry["place"], whole_paragraphs(entry["place"], pack["sources"]))
    ]
    binding = [(entry["decision_ref"], entry["place"]) for entry in pack["decisions"] if binds(entry, request, pack)]
    binding = with_amendments([*binding, *((unit["plan_unit_id"], unit["section"]) for unit in contracts)], pack)
    findings += [found for name, place in binding for found in left_out("decision_not_carried", name, place, printed, pack)]
    return findings + [
        f"decision_of_another_request: {entry['decision_ref']}"
        for entry in decisions
        if not any(overlaps(entry["place"], place) for _, place in binding)
    ]


def items_for(sentence: Record, request: Record, pack: Record) -> set[str]:
    wanted = set(sentence.get("requirement_refs", []))
    items = {ref for unit in units_of(request, pack) if wanted & set(unit["requirement_refs"]) for ref in unit["acceptance_item_refs"]}
    return items & set(request["source_acceptance_unit_ids"])


def conditions_for_sentences(request: Record) -> dict[str, str]:
    return {name: entry["condition_id"] for entry in request["carried"]["done_when"] for name in entry.get("shows_sentence_ids", [])}


def account_finding(sentence: Record, account: Record, of_the_plan: bool, request: Record, pack: Record, requests: dict[str, Record]) -> str | None:
    shown_by = sentence.get("acceptance_item_refs")
    if any(account[kind] != sentence.get(kind) for kind in ("defines", "binds_nothing_because") if kind in account):
        return "account_differs_from_plan"
    if "context_because" in account and (shown_by or not of_the_plan):
        return "account_differs_from_plan"
    if of_the_plan:
        allowed = set(shown_by or request["source_acceptance_unit_ids"]) & set(request["source_acceptance_unit_ids"])
    else:
        allowed = items_for(sentence, request, pack)
    known = set(account.get("built_here", [])) <= allowed
    known = known and set(account.get("built_by_request_ids", [])) <= builders_of(sentence["sentence_id"], requests)
    return None if known else "account_names_nothing"


def sentence_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    accounts: dict[str, Record] = {}
    entries = [*request["carried"]["passages"], *request["carried"]["decisions"]]
    for account in (account for entry in entries for account in entry.get("sentences", [])):
        if accounts.setdefault(account["sentence_id"], account) != account:
            findings.append(f"stated_twice: account of {account['sentence_id']}")
    conditions = conditions_for_sentences(request)
    user_words = [entry["place"] for entry in entries if entry.get("kind") == "user_words"]
    plan_texts = [entry["place"] for entry in entries if entry.get("kind") != "user_words"]
    open_to_the_writer = set()
    for sentence in pack["sentences"]:
        name = sentence["sentence_id"]
        of_the_plan = any(covers(place, sentence["place"]) for place in plan_texts)
        if not of_the_plan and not any(covers(place, sentence["place"]) for place in user_words):
            continue
        account = accounts.get(name)
        if of_the_plan and account is None and not sentence.get("acceptance_item_refs"):
            open_to_the_writer.add(name)
        if account is not None:
            found = account_finding(sentence, account, of_the_plan, request, pack, requests)
            findings += [f"{found}: {name}"] if found else []
        elif name not in open_to_the_writer:
            findings.append(f"sentence_without_account: {name}")
        elif name not in conditions:
            findings.append(f"hole_sentence_without_check: {name}")
    return findings + [f"answer_without_hole: {condition} for {name}" for name, condition in conditions.items() if name not in open_to_the_writer]


def builders_of(sentence_id: str, requests: dict[str, Record]) -> set[str]:
    return {
        request_id
        for request_id, request in requests.items()
        if sentence_id in conditions_for_sentences(request)
        or any(
            account["sentence_id"] == sentence_id and "built_here" in account
            for name in ("passages", "decisions")
            for entry in request["carried"][name]
            for account in entry.get("sentences", [])
        )
    }


def build_rule_findings(request: Record, pack: Record) -> list[str]:
    carried = {**request["unit_stage_card"], "feature_folder": request["feature_folder"]}
    return [
        f"build_rule_not_carried: {field} of {unit['plan_unit_id']}"
        for unit in units_of(request, pack)
        for field, planned in unit.get("build_rules", {}).items()
        if (not set(planned) <= set(carried[field]) if isinstance(planned, list) else planned != carried[field])
    ]


def file_findings(request: Record, pack: Record) -> list[str]:
    return [
        f"folder_instead_of_file: {path}"
        for path in request["write_set_candidates"]
        if any(known.startswith(f"{path}/") for known in pack["project_files"])
    ]


def own_test_findings(request: Record, pack: Record) -> list[str]:
    own = request["carried"]["own_tests"]
    if request["write_set_candidates"] and not own:
        return ["hole_no_file_for_own_tests"]
    findings = [f"own_test_outside_files: {entry['path']}" for entry in own if entry["path"] not in request["write_set_candidates"]]
    return findings + [f"answer_without_hole: {entry['path']}" for entry in own if by_writer(entry) and pack["has_test_layout"]]


def read_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    wanted = {entry["file"] for entry in request["carried"]["must_call"]} | (set(request["write_set_candidates"]) & set(pack["project_files"]))
    made = {path for earlier in waits_for(request["request_id"], requests) for path in requests[earlier]["write_set_candidates"]}
    findings = [f"file_to_read_left_out: {path}" for path in sorted(wanted - set(request["read_set"]))]
    return findings + [f"file_to_read_not_found: {path}" for path in request["read_set"] if path not in pack["project_files"] and path not in made]


def item_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    held = request["source_acceptance_unit_ids"]
    said = request["acceptance_criteria"]
    texts = {ref: pack["acceptance_items"][ref] for ref in held if ref in pack["acceptance_items"]}
    elsewhere = {entry["what_ref"]: entry["built_by_request_id"] for entry in request["carried"]["not_built_here"]}
    planned = [ref for unit in units_of(request, pack) for ref in unit["acceptance_item_refs"]]
    planned += [ref for ref, crossed in pack["journeys"].items() if ref not in planned and set(crossed) & set(request["source_plan_unit_ids"])]
    findings = [f"item_not_named: {ref}" for ref in planned if ref not in held and ref not in elsewhere]
    findings += [f"item_without_its_plan_unit: {ref}" for ref in held if ref not in planned]
    findings += [f"item_retold: {ref}" for ref, text in texts.items() if text not in said]
    findings += [f"criterion_of_no_item: {text[:60]}" for text in said if text not in texts.values()]
    excluded = [entry["what_ref"] for entry in pack["exclusions"] if binds(entry, request, pack)]
    findings += [f"exclusion_left_out: {ref}" for ref in excluded if ref not in elsewhere]
    return findings + [
        f"item_not_where_said: {ref} in {holder}"
        for ref, holder in elsewhere.items()
        if holder is not None and ref not in requests.get(holder, {}).get("source_acceptance_unit_ids", [])
    ]


def term_findings(request: Record, pack: Record) -> list[str]:
    terms = request["carried"]["terms"]
    printed = [*quoted_places(request), *(entry["place"] for entry in terms)]
    packet = packet_text(request, pack).casefold()
    explained = {entry["term"] for entry in terms}
    defined: dict[str, list[Record]] = {}
    for sentence in pack["sentences"]:
        if "defines" in sentence and (sentence["defines"] in explained or sentence["defines"].casefold() in packet):
            defined.setdefault(sentence["defines"], []).append(whole_definition(sentence["place"], pack["sources"]))
    findings = [
        f"term_defined_by_another_text: {entry['term']}"
        for entry in terms
        if not any(overlaps(entry["place"], part) for part in defined.get(entry["term"], []))
    ]
    for term, definition in defined.items():
        given = [entry["place"] for entry in terms if entry["term"] == term]
        if not any(overlaps(place, part) for place in given for part in definition):
            findings.append(f"term_without_definition: {term}")
        elif not all(any(covers(place, part) for place in printed) for part in definition):
            findings.append(f"term_cut_short: {term}")
    return findings


def must_call_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    earlier = waits_for(request["request_id"], requests)
    listed = {(entry["name"], entry["file"]) for entry in request["carried"]["must_call"]}
    makers = {
        (entry["name"], entry["file"]): entry["made_by_plan_unit_id"]
        for unit in [*units_of(request, pack), *binding_units(request, pack)]
        for entry in unit.get("must_call", [])
    }
    findings = [f"must_call_not_carried: {name}" for name, _ in sorted(set(makers) - listed)]
    findings += [f"answer_without_hole: {name}" for name, _ in sorted(listed - set(makers))]
    for entry in request["carried"]["must_call"]:
        maker = entry["made_by_request_id"]
        planned = makers.get((entry["name"], entry["file"]))
        if maker is None:
            known = stands_in(pack["project_files"].get(entry["file"], ""), entry["name"])
        else:
            known = maker in earlier and planned in requests[maker]["source_plan_unit_ids"]
        if not known:
            findings.append(f"must_call_not_found: {entry['name']}")
        if not entry["handles"].strip():
            findings.append(f"hole_must_call_without_handling: {entry['name']}")
    return findings


def made_for_others_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    packet = packet_text(request, pack)
    asked = [
        (entry, other_id)
        for other_id, other in requests.items()
        for entry in other["carried"]["must_call"]
        if entry["made_by_request_id"] == request["request_id"]
    ]
    return [
        f"function_to_make_not_named: {entry['name']} in {entry['file']} for {other_id}"
        for entry, other_id in asked
        if not stands_in(packet, entry["name"]) or entry["file"] not in request["write_set_candidates"]
    ]


def input_findings(request: Record, pack: Record) -> list[str]:
    findings = []
    rows: dict[tuple[str, str], Record] = {}
    for row in request["carried"]["input_meanings"]:
        rows.setdefault((row["way_in"], row["input"]), row)
    read_by = {*request["source_plan_unit_ids"], *(unit["plan_unit_id"] for unit in binding_units(request, pack))}
    listed = [wanted for wanted in pack["inputs"] if wanted["plan_unit_id"] in read_by]
    unasked = set(rows) - {(wanted["way_in"], wanted["input"]) for wanted in listed}
    findings += [f"answer_without_hole: {way_in} / {name}" for way_in, name in sorted(unasked)]
    for wanted in listed:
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


def shown_by_a_check(agreement: Record, looked_for: set[str]) -> bool:
    if agreement["kind"] == "name":
        return any(stands_in(agreement["value"], text) for text in looked_for)
    return agreement["value"] in looked_for


def names_for_a_check(agreement: Record, request: Record, pack: Record) -> bool:
    carried = request["carried"]
    others = [entry for entry in carried["agreements"] if entry is not agreement]
    packet = packet_text({**request, "carried": {**carried, "agreements": others}}, pack)
    looked_for = {text for entry in carried["check_looks_for"] for text in entry["looks_for"]}
    return any(stands_in(agreement["value"], text) and not stands_in(packet, text) for text in looked_for)


def agreement_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    own_id = request["request_id"]
    carried = request["carried"]
    for_agreements = [entry for entry in carried["done_when"] if "shows_agreement_id" in entry]
    shown = {entry["shows_agreement_id"] for entry in for_agreements}
    looked_for = {text for entry in carried["check_looks_for"] for text in entry["looks_for"]}
    for agreement in carried["agreements"]:
        name = agreement["agreement_id"]
        partners = sorted({agreement["owner_request_id"], *agreement["used_by_request_ids"]} - {own_id})
        findings += [
            f"agreement_differs: {name} with {partner}"
            for partner in partners
            if partner not in requests or agreement not in requests[partner]["carried"]["agreements"]
        ]
        shared = any(shares(request, requests[partner]) for partner in partners if partner in requests)
        if by_writer(agreement) and not shared and not names_for_a_check(agreement, request, pack):
            findings.append(f"answer_without_hole: {name}")
        made_for_others = partners and agreement["owner_request_id"] == own_id
        if made_for_others and name not in shown and not shown_by_a_check(agreement, looked_for):
            findings.append(f"hole_made_for_others_unshown: {name}")
        if name in shown and shown_by_a_check(agreement, looked_for):
            findings.append(f"answer_without_hole: {name}")
    made = {entry["agreement_id"] for entry in carried["agreements"] if entry["owner_request_id"] == own_id and entry["used_by_request_ids"]}
    findings += [f"answer_without_hole: {entry['condition_id']}" for entry in for_agreements if entry["shows_agreement_id"] not in made]
    for other_id, other in requests.items():
        agreed = any(other_id in {entry["owner_request_id"], *entry["used_by_request_ids"]} for entry in carried["agreements"])
        if other_id != own_id and shares(request, other) and not agreed:
            findings.append(f"hole_sharing_without_agreement: {other_id}")
    return findings


def check_findings(request: Record, pack: Record, checks_written: bool) -> list[str]:
    packet = packet_text(request, pack)
    held = request["source_acceptance_unit_ids"] if checks_written else []
    listed = {entry["acceptance_item_ref"] for entry in request["carried"]["check_looks_for"]}
    findings = [f"check_looks_for_missing: {ref}" for ref in held if ref not in listed]
    findings += [
        f"hole_looked_for_not_in_packet: {text}"
        for entry in request["carried"]["check_looks_for"]
        for text in entry["looks_for"]
        if not stands_in(packet, text)
    ]
    context = [text_at(record["place"], pack["sources"]) for record in request["carried"]["context_records"]]
    too_long = len(packet) + sum(map(len, context)) > LONGEST_PACKET
    return findings + ([f"packet_too_long: more than {LONGEST_PACKET} characters"] if too_long else [])


def context_record_findings(request: Record, pack: Record) -> list[str]:
    given = request["carried"]["context_records"]
    duties = [*quoted_places(request), *(entry["place"] for entry in request["carried"]["terms"])]
    wanted = [record for record in pack["context_records"] if set(record["cited_plan_unit_ids"]) & set(request["source_plan_unit_ids"])]
    findings = [f"context_record_left_out: {record['decision_id']}" for record in wanted if record not in given]
    findings += [f"context_record_of_another_request: {record['decision_id']}" for record in given if record not in wanted]
    return findings + [
        f"context_record_carried_as_duty: {record['decision_id']}"
        for record in pack["context_records"]
        if any(overlaps(record["place"], place) for place in duties)
    ]


def split_findings(request: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    given = {entry["plan_unit_id"]: entry for entry in request["carried"]["unit_splits"]}
    for unit_id in request["source_plan_unit_ids"]:
        builders = sorted(request_id for request_id, other in requests.items() if unit_id in other["source_plan_unit_ids"])
        entry = given.pop(unit_id, None)
        if len(builders) == 1:
            findings += [f"answer_without_hole: split of {unit_id}"] if entry else []
        elif entry is None or entry["request_ids"] != builders:
            findings.append(f"hole_split_without_reason: {unit_id} in {', '.join(builders)}")
        else:
            findings += [f"split_differs: {unit_id} with {other}" for other in builders if entry not in requests[other]["carried"]["unit_splits"]]
    return findings + [f"answer_without_hole: split of {unit_id}" for unit_id in given]


def listed_splits(request_list: list[Record]) -> list[Record]:
    listed = {entry["plan_unit_id"]: entry for request in request_list for entry in request["carried"]["unit_splits"]}
    return [listed[name] for name in sorted(listed)]


def unlisted_text(place: Record, pack: Record) -> list[str]:
    listed = sorted(
        (sentence["place"]["start_offset"], sentence["place"]["end_offset"]) for sentence in pack["sentences"] if overlaps(sentence["place"], place)
    )
    text = pack["sources"].get(place["source_ref"], "")
    at = place["start_offset"]
    rest = []
    for start, end in [*listed, (place["end_offset"], place["end_offset"])]:
        rest.append(text[at:start])
        at = max(at, end)
    return [part.strip() for part in rest if re.search(r"\w", part)]


def standing_rule_findings(pack: Record, requests: dict[str, Record]) -> list[str]:
    demanded = {
        rule: {unit["plan_unit_id"] for unit in pack["plan_units"] if rule in unit["requirement_refs"]} for rule in (SETUP_RULE, DRIVER_RULE)
    }
    findings = [
        f"standing_rule_beside_a_wish: {unit['plan_unit_id']}"
        for unit in pack["plan_units"]
        if len(unit["requirement_refs"]) > 1 and {SETUP_RULE, DRIVER_RULE} & set(unit["requirement_refs"])
    ]
    builds = {name: set(request["source_plan_unit_ids"]) for name, request in requests.items()}
    alone = demanded[SETUP_RULE] | demanded[DRIVER_RULE]
    findings += [f"standing_rule_unit_not_alone: {name}" for name, units in builds.items() if units & alone and len(units) > 1]
    setup = {name for name, units in builds.items() if units & demanded[SETUP_RULE]}
    findings += [f"starts_before_the_setup_unit: {name}" for name in requests if name not in setup and not setup <= waits_for(name, requests)]
    for name, request in requests.items():
        driver = request["unit_stage_card"]["driver"]
        if (driver["kind"] == "driver_unit") != bool(builds[name] & demanded[DRIVER_RULE]):
            findings.append(f"driver_unit_and_its_rule_differ: {name}")
        maker = driver.get("driver_request_ref")
        if maker and (maker not in waits_for(name, requests) or not builds[maker] & demanded[DRIVER_RULE]):
            findings.append(f"starts_before_the_driver_unit: {name}")
    return findings


def plan_findings(pack: Record) -> list[str]:
    findings = []
    shown = {ref for unit in pack["plan_units"] if unit["acceptance_item_refs"] for ref in unit["requirement_refs"]}
    for unit in pack["plan_units"]:
        name = unit["plan_unit_id"]
        findings += [] if unit["requirement_refs"] else [f"plan_unit_without_requirement_refs: {name}"]
        findings += [] if unit["acceptance_item_refs"] or shown & set(unit["requirement_refs"]) else [f"plan_unit_shown_by_no_item: {name}"]
        findings += [] if "must_call" in unit else [f"plan_unit_without_must_call: {name}"]
        for place in [unit["section"], *pack["amendments"].get(name, [])]:
            findings += [f"sentence_not_listed: {name}: {rest[:60]}" for rest in unlisted_text(place, pack)]
    listed = [ref for unit in pack["plan_units"] for ref in unit["acceptance_item_refs"]]
    return findings + [f"item_in_{listed.count(ref)}_plan_units: {ref}" for ref in pack["acceptance_items"] if listed.count(ref) != 1]


def names_around_obligations(pack: Record) -> set[str]:
    places = [unit["section"] for unit in pack["plan_units"]]
    places += [sentence["place"] for sentence in pack["sentences"] if sentence.get("requirement_refs")]
    texts = [text_at(whole_paragraphs(place, pack["sources"]), pack["sources"]) for place in places]
    return {name for text in texts for found in QUOTED_NAME.findall(text) for name in found if name}


def meanings_that_differ(requests: dict[str, Record]) -> list[str]:
    said: dict[tuple[str, str], dict[str, tuple[str, ...]]] = {}
    for request_id, request in requests.items():
        for row in request["carried"]["input_meanings"]:
            said.setdefault((row["way_in"], row["input"]), {}).setdefault(request_id, tuple(row[meaning] for meaning in MEANINGS))
    return [
        f"meaning_differs_between_requests: {way_in} / {name}"
        for (way_in, name), by_request in sorted(said.items())
        if len(set(by_request.values())) > 1
    ]


def journeys_held_too_early(pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    for ref, crossed in pack["journeys"].items():
        builders = {request_id for request_id, request in requests.items() if set(crossed) & set(request["source_plan_unit_ids"])}
        holders = [request_id for request_id, request in requests.items() if ref in request["source_acceptance_unit_ids"]]
        findings += [f"journey_not_held_by_the_last: {ref} in {holder}" for holder in holders if not builders <= {holder, *waits_for(holder, requests)}]
    return findings


def graph_findings(pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = [
        *plan_findings(pack),
        *standing_rule_findings(pack, requests),
        *meanings_that_differ(requests),
        *journeys_held_too_early(pack, requests),
    ]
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
    every_packet = "\n".join(packet_text(request, pack) for request in requests.values())
    findings += [f"name_in_no_packet: {name}" for name in sorted(names_around_obligations(pack)) if not stands_in(every_packet, name)]
    ids = sorted(requests)
    for index, one in enumerate(ids):
        for other in ids[index + 1 :]:
            ordered = one in waits_for(other, requests) or other in waits_for(one, requests)
            both = set(requests[one]["write_set_candidates"]) & set(requests[other]["write_set_candidates"])
            findings += [] if ordered else [f"file_changed_side_by_side: {path}" for path in sorted(both)]
    return findings


def request_carry_check(pack: Record, request_list: list[Record], checks_written: bool = True) -> dict[str, list[str]]:
    silent = [key for key in PACK_KEYS if key not in pack]
    if silent:
        return {"workgraph": [f"pack_does_not_say: {key}" for key in silent]}
    requests = {request["request_id"]: request for request in request_list}
    findings = {
        request_id: [
            *repeated_entries(request),
            *changed_texts(request, pack),
            *missing_passages(request, pack),
            *sentence_findings(request, pack, requests),
            *item_findings(request, pack, requests),
            *build_rule_findings(request, pack),
            *file_findings(request, pack),
            *own_test_findings(request, pack),
            *read_findings(request, pack, requests),
            *term_findings(request, pack),
            *must_call_findings(request, pack, requests),
            *made_for_others_findings(request, pack, requests),
            *input_findings(request, pack),
            *agreement_findings(request, pack, requests),
            *context_record_findings(request, pack),
            *split_findings(request, requests),
            *check_findings(request, pack, checks_written),
        ]
        for request_id, request in requests.items()
    }
    findings["workgraph"] = graph_findings(pack, requests)
    return {name: found for name, found in findings.items() if found}


def main() -> int:
    parser = argparse.ArgumentParser(description="Lists what a set of WorkNodeRequests does not carry (PNC-042). Exit code 0: nothing is missing. 3: refused.")
    parser.add_argument("pack", type=Path, help="JSON file with what the approved plan holds")
    parser.add_argument("requests", type=Path, help="JSON file with the list of requests")
    parser.add_argument("--checks-not-written", action="store_true", help="the run at the end of worknode_request_construction")
    given = parser.parse_args()
    pack, requests = (json.loads(path.read_text(encoding="utf-8")) for path in (given.pack, given.requests))
    findings = request_carry_check(pack, requests, checks_written=not given.checks_not_written)
    answer = {
        "check": "request_carry_check",
        "status": "refused" if findings else "pass",
        "findings": findings,
        "unit_splits": listed_splits(requests),
    }
    print(json.dumps(answer, indent=2, ensure_ascii=False))
    return 3 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
