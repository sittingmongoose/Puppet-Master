#!/usr/bin/env python3
from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import posixpath
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, ValidationError

Record = dict[str, Any]
Block = re.Match[str]

HANDOFF_SCHEMA = Path(__file__).resolve().parents[1] / "Plans/plans_to_code_handoff.schema.json"

MEANINGS = ("empty", "missing", "repeated")

LONGEST_PACKET = 60_000

SETUP_RULE = "PWIZ-134"
DRIVER_RULE = "PWIZ-117"

STARTS_AFTER = ("hard", "blocks_start")
ENDS_AFTER = ("ordering_only", "blocks_completion")

QUOTED = ("passages", "decisions")
DUTIES = ("passages", "terms", "decisions", "not_built_here")
PRINTED = (*DUTIES, "context_records")
WORDS_OF_AN_ENTRY = {
    "not_built_here": ("because",),
    "unit_splits": ("because",),
    "input_meanings": ("way_in", "input", *MEANINGS),
    "must_call": ("name", "file", "handles"),
    "agreements": ("value",),
    "new_files": ("folder",),
    "own_tests": ("path",),
    "done_when": ("expected_result",),
}
REASONS_OF_AN_ACCOUNT = ("context_because", "binds_nothing_because")
WORDS_OF_THE_FORM = ("kind", "mode")

NAMED_BY = ("plan_unit_id", "sentence_id", "decision_ref", "what_ref", "passage_id", "name")
ASK_FOR_CONTENT = ("minLength", "minItems", "pattern")

NOT_IN_FORCE = "\0"

BLANK_LINES = re.compile(r"\n(?:[ \t]*\n)+")
LIST_MARK = r"(?:[-*+–—·][ \t]|[•☐☑☒✓✔]|\(?\d+[.)]|\(?[A-Za-z]\)|\|)"
SET_OFF = rf"(?:{LIST_MARK}|>|```)"
BLOCK_OF_CODE = r"```[^`\n]*\n.*?```"
BLOCK = re.compile(
    rf"(?P<apart>(?:[ \t]*\n)*)(?P<words>(?P<indented>[ \t]*)(?P<set_off>(?P<entry>{LIST_MARK})|{BLOCK_OF_CODE}|{SET_OFF})?"
    rf"[^\n]*(?:\n(?![ \t]*(?:{SET_OFF}|\n))[^\n]*)*)(?:\n|\Z)",
    re.DOTALL,
)
BEHIND_A_COLON = " \t*_\"'”)"
QUOTED_NAME = re.compile(r"`([^`\n]+)`|\"([^\"\n]+)\"|“([^”\n]+)”|(?<!\w)'((?:[^'\n]|\b'\b)+)'(?!\w)|‘((?:[^‘’\n]|\b’\b)+)’(?!\w)")
WORD_OR_SIGN = re.compile(r"[^\W_]+|[^\w\s]|_")
HOLDS_WORDS_TOGETHER = "-*_`"
BETWEEN_TWO_WORDS = rf" (?:[{HOLDS_WORDS_TOGETHER}] )*"
MARKS = r"(?:[^\w\n]|_)"
TITLE_OF_AN_AMENDMENT = re.compile(rf"^(?:{MARKS}|\d+[.)])*(?:(?!\d+[.)])[^\W_]\S*[^\S\n]{MARKS}*)?amendments?(?![^\W_]).*", re.MULTILINE | re.IGNORECASE)
BETWEEN_PATHS = re.compile(r"[\s()\[\]{}<>,;:#']+")
UNDERLINED = re.compile(r"(?<!\w)_+|_+(?!\w)")
ARROW_LINE_OR_POINT = re.compile(r"[\u2190-\u21ff\u2500-\u259f\u25aa-\u25e6\u2798-\u27be\u2b00-\u2b11]")
EMPTY_TYPED_BOX = re.compile(r"\[\s?\]")
PLAIN_SIGNS = (("’", "'"), ("‘", "'"), ("\u2010", "-"), ("\u2011", "-"))
SENTENCE_BREAK = re.compile(rf"(?<=[.!?])[\"'”)]*[ \t\n]+(?=[^a-z\s])|\n(?=[ \t]*(?:{LIST_MARK}|#))")
FIRST_WORD = re.compile(rf"\A\s*{LIST_MARK}?[^\w/#.]*[^\W\d_]+(?:[-'][^\W\d_]+)*(?!\S*\w)")

SETTLED_BY_THE_PLAN = ("defines", "binds_nothing_because", "taken_back_by")
ACCOUNTS = ("built_here", "built_by_request_ids", *SETTLED_BY_THE_PLAN, "context_because")
ACCOUNTS_OF_THE_USER = ("requirement_refs", *SETTLED_BY_THE_PLAN)

STATED_ONCE = (
    ("passages", ("passage_id",)),
    ("passages", ("place",)),
    ("terms", ("term", "place")),
    ("decisions", ("decision_ref",)),
    ("input_meanings", ("way_in", "input")),
    ("must_call", ("name", "file")),
    ("agreements", ("agreement_id",)),
    ("new_files", ("folder",)),
    ("own_tests", ("path",)),
    ("check_looks_for", ("acceptance_item_ref",)),
    ("done_when", ("condition_id",)),
    ("not_built_here", ("what_ref",)),
    ("context_records", ("decision_id",)),
    ("unit_splits", ("plan_unit_id",)),
)

ONLY_AS_PLANNED = ("paths", "decision_ref", "wall_refs", "document_refs", "silencing_switch_refs", "heavier_testing_refs", "recording_recipe_ref")
ONLY_AS_BOUND = {"rule_fixture_refs": "generated_test_ids", "reused_oracle_refs": "reused_test_ids"}


@functools.cache
def form_of(name: str) -> Draft202012Validator:
    schema = json.loads(HANDOFF_SCHEMA.read_text(encoding="utf-8"))
    return Draft202012Validator({"$ref": f"#/$defs/{name}", "$defs": schema["$defs"]})


def where_in(record: Record, path: list[Any]) -> str:
    names, value = [], record
    for key in path:
        value = value[key]
        own = [value[name] for name in NAMED_BY if name in value] if isinstance(key, int) and isinstance(value, dict) else []
        names.append(str(own[0] if own else key))
    return "/".join(names)


def left_empty(error: ValidationError) -> bool:
    return error.validator in ASK_FOR_CONTENT and not error.instance


def form_findings(owner: str, record: Record, errors: list[ValidationError]) -> list[str]:
    findings = []
    for error in errors:
        where = where_in(record, list(error.absolute_path))
        if error.validator == "required":
            missing = [key for key in error.validator_value if key not in error.instance]
            findings += [f"{owner}_does_not_say: {f'{key} of {where}' if where else key}" for key in missing]
        elif left_empty(error):
            findings.append(f"{owner}_leaves_empty: {where}")
        else:
            findings.append(": ".join(part for part in (f"{owner}_differs_from_its_form", where, error.message[:100]) if part))
    return list(dict.fromkeys(findings))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def text_at(place: Record, sources: dict[str, str]) -> str:
    return sources.get(place["source_ref"], "")[place["start_offset"] : place["end_offset"]]


def depth_of(block: Block) -> tuple[int, bool]:
    return len(block["indented"].expandtabs()), block["set_off"] is not None


@functools.lru_cache(maxsize=64)
def paragraphs_of(text: str) -> list[list[Block]]:
    paragraphs: list[list[Block]] = []
    outer = None
    for block in BLOCK.finditer(text.rstrip()):
        if outer is not None and depth_of(block) <= depth_of(outer):
            outer = None
        if outer is None and (block["apart"] or not paragraphs):
            paragraphs.append([])
        paragraphs[-1].append(block)
        if outer is None and (block["entry"] or block["words"].rstrip(BEHIND_A_COLON).endswith(":")):
            outer = block
    return paragraphs


def whole_paragraphs(place: Record, sources: dict[str, str]) -> Record:
    text = sources.get(place["source_ref"], "")
    starts = [first.start("words") for first, *_ in paragraphs_of(text) if first.start("words") <= place["start_offset"]]
    ends = [last.end("words") for *_, last in paragraphs_of(text) if last.end("words") >= place["end_offset"]]
    return {**place, "start_offset": max(starts, default=0), "end_offset": min(ends, default=len(text.rstrip()))}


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
    definition = whole_paragraphs(place, sources)
    blocks = [block for paragraph in paragraphs_of(sources[place["source_ref"]]) for block in paragraph]
    for index, entry in enumerate(blocks):
        if entry["entry"]:
            *_, last = entry, *itertools.takewhile(lambda block, entry=entry: depth_of(block) > depth_of(entry), blocks[index + 1 :])
            whole = {**place, "start_offset": entry.start("words"), "end_offset": last.end("words")}
            definition = whole if covers(whole, place) else definition
    return definition


def questions_in(pack: Record) -> list[Record]:
    return [question for questions in pack["questions"].values() for question in questions]


def whose_words(place: Record, pack: Record) -> str:
    undecided = [*questions_in(pack), *(record["place"] for record in pack["context_records"])]
    if any(overlaps(text, place) for text in undecided):
        return "nobody"
    return "user" if place["source_ref"] in pack["user_sources"] else "plan"


def numbered_sentences(prefix: str, place: Record, sources: dict[str, str]) -> list[Record]:
    parts = [part for paragraph in parts_of(place, sources, BLANK_LINES) for part in parts_of(paragraph, sources, SENTENCE_BREAK)]
    return [{"sentence_id": f"{prefix}.{number}", "place": part} for number, part in enumerate(parts, start=1)]


def as_a_word(name: str) -> str:
    before = r"(?<![\w$])" if re.match(r"[\w$]", name) else ""
    after = r"(?![\w$])" if re.search(r"[\w$]\Z", name) else ""
    return before + re.escape(name) + after


def stands_in(text: str, name: str) -> bool:
    return re.search(as_a_word(name), text) is not None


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


def sentences_near(places: list[Record], pack: Record) -> list[Record]:
    sources = {place["source_ref"] for place in places}
    return [entry for entry in pack["sentences"] if entry["place"]["source_ref"] in sources]


def by_writer(entry: Record) -> bool:
    return entry["filled"]["by"] == "writer"


def plain_form(text: str) -> str:
    for sign, plain in PLAIN_SIGNS:
        text = text.replace(sign, plain)
    return text


def on_one_plain_line(text: str) -> str:
    return " ".join(plain_form(text).split())


def each(value: Any) -> list[Any]:
    return value if isinstance(value, list) else [] if value is None else [value]


def words_in(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [text for key, part in value.items() if key not in WORDS_OF_THE_FORM for text in words_in(part)]
    return [value] if isinstance(value, str) else [text for part in value for text in words_in(part)] if isinstance(value, list) else []


@functools.lru_cache(maxsize=8)
def words_apart(text: str) -> str:
    return " ".join(["", *WORD_OR_SIGN.findall(plain_form(text).casefold()), ""])


def forms_of(word: str, fewer_letters: int, more_letters: int) -> str:
    shorter = [word[:kept] for kept in range(len(word), 1, -1) if word[kept:].isalpha()][:fewer_letters]
    beginnings = [rf"{re.escape(start.casefold())}[^\W\d_]{{0,{more_letters}}}" for start in [word, *shorter] if start == word or len(start) > 2]
    abbreviations = [start.casefold() for start in shorter if start.isupper() and word.removeprefix(start).islower()]
    return f"(?:{'|'.join([*beginnings, *abbreviations])})"


def stands_in_a_form(term: str, text: str, of_each: tuple[int, int], of_the_last: tuple[int, int]) -> bool:
    *others, last = [word for word in WORD_OR_SIGN.findall(plain_form(term)) if word not in HOLDS_WORDS_TOGETHER] or [term]
    forms = [*(forms_of(word, *of_each) for word in others), forms_of(last, *of_the_last)]
    return re.search(f" {BETWEEN_TWO_WORDS.join(forms)} ", words_apart(text)) is not None


def must_be_explained(term: str, text: str) -> bool:
    return stands_in_a_form(term, text, (0, 0), (0, 2))


def may_be_explained(term: str, text: str) -> bool:
    return stands_in_a_form(term, text, (3, 3), (3, 3))


def texts_in_force(pack: Record) -> list[str]:
    texts = dict(pack["sources"])
    void = [record["place"] for record in pack["context_records"]]
    void += [entry["place"] for entry in pack["sentences"] if "taken_back_by" in entry]
    for place in void:
        text, start, end = texts.get(place["source_ref"], ""), place["start_offset"], place["end_offset"]
        texts[place["source_ref"]] = text[:start] + NOT_IN_FORCE * (end - start) + text[end:]
    return list(texts.values())


def stands_in_the_plan(words: str, pack: Record) -> bool:
    called = {entry["name"] for unit in pack["plan_units"] for entry in unit["must_call"]}
    name = on_one_plain_line(words)
    return name in called or any(stands_in(on_one_plain_line(text), name) for text in texts_in_force(pack))


def said_beside_the_sources(pack: Record) -> str:
    beside = [part for name, part in pack.items() if name != "sources"]
    return on_one_plain_line(NOT_IN_FORCE.join([*words_in(beside), *pack["project_files"], *planned_places(pack)]))


def said_by_the_plan(names: list[str], pack: Record) -> set[str]:
    return {name for name in names if stands_in_the_plan(name, pack) or stands_in(said_beside_the_sources(pack), name)}


def only_in_a_card(names: list[str], pack: Record) -> list[str]:
    cards = on_one_plain_line(NOT_IN_FORCE.join(text_at(record["place"], pack["sources"]) for record in pack["context_records"]))
    found = [name for name in names if stands_in(cards, name)]
    known = said_by_the_plan(found, pack)
    return [name for name in found if name not in known]


def requirements_of(request: Record, pack: Record) -> set[str]:
    return {ref for unit in units_of(request, pack) for ref in unit["requirement_refs"]}


def units_of(request: Record, pack: Record) -> list[Record]:
    return [unit for unit in pack["plan_units"] if unit["plan_unit_id"] in request["source_plan_unit_ids"]]


def binding_units(request: Record, pack: Record) -> list[Record]:
    built = requirements_of(request, pack)
    return [unit for unit in pack["plan_units"] if not unit["acceptance_item_refs"] and built & set(unit["requirement_refs"])]


def named_elsewhere(request: Record) -> set[str]:
    return {entry["what_ref"] for entry in request["carried"]["not_built_here"]}


def texts_behind(names: set[str], pack: Record) -> list[Record]:
    listed = [entry for entry in pack["sentences"] if entry["sentence_id"] in names or not names.isdisjoint(entry.get("requirement_refs", []))]
    return [*(entry["place"] for entry in listed), *(place for name, place in units_and_decisions(pack) if name in names)]


def printed_places(request: Record, pack: Record, fields: tuple[str, ...] = PRINTED) -> list[Record]:
    listed = [entry["place"] for field in fields if field != "not_built_here" for entry in request["carried"][field]]
    return listed + (texts_behind(named_elsewhere(request), pack) if "not_built_here" in fields else [])


def accounts_in(request: Record) -> list[Record]:
    return [account for name in ("passages", "decisions") for entry in request["carried"][name] for account in entry.get("sentences", [])]


def feature_folder_of(owner: Record) -> Record:
    folder = owner["feature_folder"]
    return {**folder, "path": f"{folder['path'].rstrip('/')}/"} if folder["kind"] == "feature" else folder


def places_of(owner: Record) -> list[str]:
    folder = feature_folder_of(owner)
    return [folder["path"]] if folder["kind"] == "feature" else folder["paths"]


def owned_places(request: Record, pack: Record) -> list[str]:
    return [place for unit in units_of(request, pack) if "build_rules" in unit for place in places_of(unit["build_rules"])]


def planned_places(pack: Record) -> set[str]:
    return {place for unit in pack["plan_units"] if "build_rules" in unit for place in places_of(unit["build_rules"])}


def called_files(pack: Record) -> set[str]:
    return {entry["file"] for unit in pack["plan_units"] for entry in unit["must_call"]}


def lies_in(path: str, places: list[str]) -> bool:
    return any(path.startswith(place) if place.endswith("/") else path == place for place in places)


def own_test_paths(request: Record) -> set[str]:
    return {entry["path"] for entry in request["carried"]["own_tests"]}


def folders_of(paths: Iterable[str]) -> set[str]:
    return {path[: cut.start()] for path in paths for cut in re.finditer("/", path)}


def named_folders(pack: Record, requests: dict[str, Record]) -> set[str]:
    written = [path for request in requests.values() for path in request["write_set_candidates"]]
    return folders_of([*pack["project_files"], *planned_places(pack), *written])


def amended_by(text: Record, pack: Record) -> set[str]:
    listed = {ref for ref, places in pack["amendments"].items() if any(overlaps(place, text) for place in places)}
    return listed & {unit["plan_unit_id"] for unit in pack["plan_units"]}


def kinds_of(place: Record, pack: Record) -> set[str]:
    later = [text for texts in pack["amendments"].values() for text in texts]
    kinds = {
        "plan_unit_section": any(overlaps(place, unit["section"]) for unit in pack["plan_units"]),
        "amendment": any(overlaps(place, text) for text in later),
        "question": any(overlaps(place, question) for question in questions_in(pack)),
    }
    of_the_user = {"user_words"} if whose_words(place, pack) == "user" else set()
    return {kind for kind, right in kinds.items() if right} or of_the_user


def drawn_units(request: Record, pack: Record, quoted: list[Record]) -> list[Record]:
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


def needed_to_start(request: Record) -> list[str]:
    ordering = request["ordering"]
    return [*ordering["required_before_start"], *(ordering["depends_on"] if ordering["dependency_type"] in STARTS_AFTER else [])]


def needed_to_finish(request: Record) -> list[str]:
    ordering = request["ordering"]
    named = ordering["depends_on"] if ordering["dependency_type"] in ENDS_AFTER else []
    return [*needed_to_start(request), *ordering["required_before_completion"], *named]


def finished_with(first: list[str], requests: dict[str, Record]) -> set[str]:
    found: set[str] = set()
    open_ids = list(first)
    while open_ids:
        ref = open_ids.pop()
        if ref in requests and ref not in found:
            found.add(ref)
            open_ids += needed_to_finish(requests[ref])
    return found


def waits_for(name: str, requests: dict[str, Record]) -> set[str]:
    return finished_with(needed_to_start(requests[name]), requests)


def finishes_after(name: str, requests: dict[str, Record]) -> set[str]:
    return finished_with(needed_to_finish(requests[name]), requests)


def shares(one: Record, other: Record) -> bool:
    return bool(
        touched(one) & touched(other)
        or set(one["write_set_candidates"]) & set(other["read_set"])
        or set(other["write_set_candidates"]) & set(one["read_set"])
    )


def reasons_of_the_writer(request: Record) -> list[str]:
    entries = [entry for field in WORDS_OF_AN_ENTRY for entry in request["carried"][field]]
    return [entry["filled"]["why"] for entry in entries if "filled" in entry and by_writer(entry)]


def words_beside_the_texts(request: Record, pack: Record) -> list[str]:
    carried = request["carried"]
    kept = [entry["keeps_acceptance_item_ref"] for entry in carried["agreements"] if "keeps_acceptance_item_ref" in entry]
    items = [*request["source_acceptance_unit_ids"], *(entry["what_ref"] for entry in carried["not_built_here"]), *kept]
    return [
        *(pack["acceptance_items"].get(ref, "") for ref in items),
        *(account[reason] for account in accounts_in(request) for reason in REASONS_OF_AN_ACCOUNT if reason in account),
        *(entry[name] for field, names in WORDS_OF_AN_ENTRY.items() for entry in carried[field] for name in names),
        *request["write_set_candidates"],
        *request["read_set"],
        *words_in([request["unit_stage_card"], request["feature_folder"]]),
    ]


def text_of_the_duties(request: Record, pack: Record) -> str:
    texts = [text_at(place, pack["sources"]) for place in printed_places(request, pack, DUTIES)]
    return "\n".join([*texts, *words_beside_the_texts(request, pack)])


def packet_text(request: Record, pack: Record) -> str:
    texts = [text_at(place, pack["sources"]) for place in printed_places(request, pack)]
    return "\n".join([*texts, *words_beside_the_texts(request, pack), *reasons_of_the_writer(request)])


def label(value: str | Record) -> str:
    return value if isinstance(value, str) else f"{value['source_ref']}:{value['start_offset']}"


def repeated_entries(request: Record) -> list[str]:
    on_the_card = request["unit_stage_card"]["worknode_ref"]
    findings = [f"stated_twice: request_id and {on_the_card}"] if on_the_card != request["request_id"] else []
    for field, keys in STATED_ONCE:
        named = [" / ".join(label(entry[key]) for key in keys) for entry in request["carried"][field]]
        findings += [f"stated_twice: {field} {name}" for name in sorted(set(named)) if named.count(name) > 1]
    return findings


def version_findings(request: Record, pack: Record) -> list[str]:
    version = request["unit_stage_card"]["plan_snapshot_ref"]
    return [] if version in pack["plan_versions"] else [f"plan_version_unknown: {version}"]


def changed_texts(request: Record, pack: Record) -> list[str]:
    places = [entry["place"] for name in ("passages", "terms", "decisions", "context_records") for entry in request["carried"][name]]
    return [f"changed_text: {place['source_ref']}" for place in places if sha256_text(text_at(place, pack["sources"])) != place["text_sha256"]]


def with_amendments(wanted: list[tuple[str, Record]], pack: Record) -> list[tuple[str, Record]]:
    return wanted + [(f"amendment of {name}", place) for name, _ in wanted for place in pack["amendments"].get(name, [])]


def sentences_in(request: Record, pack: Record) -> list[Record]:
    printed = printed_places(request, pack)
    return [entry for entry in sentences_near(printed, pack) if any(overlaps(place, entry["place"]) for place in printed)]


def units_and_decisions(pack: Record) -> list[tuple[str, Record]]:
    units = [(unit["plan_unit_id"], unit["section"]) for unit in pack["plan_units"]]
    return units + [(entry["decision_ref"], entry["place"]) for entry in pack["decisions"]]


def texts_with_a_name(pack: Record) -> list[tuple[str, Record]]:
    return [*((entry["sentence_id"], entry["place"]) for entry in pack["sentences"]), *units_and_decisions(pack)]


def later_texts(request: Record, pack: Record) -> list[tuple[str, Record]]:
    printed = printed_places(request, pack)
    found = [(f"what replaced {entry['sentence_id']}", entry["taken_back_by"]) for entry in sentences_in(request, pack) if "taken_back_by" in entry]
    for name, first in texts_with_a_name(pack):
        if name in pack["amendments"]:
            texts = [first, *pack["amendments"][name]]
            oldest = next((index for index, text in enumerate(texts) if any(overlaps(text, place) for place in printed)), len(texts))
            found += [(f"amendment of {name}", text) for text in texts[oldest + 1 :]]
    return found


def changes_both_ways(pack: Record) -> list[tuple[Record, Record]]:
    changes = [(earlier, later) for name, earlier in texts_with_a_name(pack) for later in pack["amendments"].get(name, [])]
    changes += [(entry["place"], entry["taken_back_by"]) for entry in pack["sentences"] if "taken_back_by" in entry]
    return [*changes, *((later, earlier) for earlier, later in changes)]


def with_what_belongs_to_them(texts: list[Record], beside: list[Record], pack: Record) -> list[Record]:
    changes, needed = changes_both_ways(pack), list(texts)
    open_places = [*texts, *beside]
    while open_places:
        place = open_places.pop()
        found = [other for one, other in changes if overlaps(one, place)]
        found += pack["questions"].get(place["source_ref"], [])
        found += [unit["section"] for unit in pack["plan_units"] if place in needed and overlaps(unit["section"], place)]
        new = [other for other in found if other not in needed]
        needed += new
        open_places += new
    return needed


def needed_texts(request: Record, pack: Record) -> tuple[list[Record], list[Record]]:
    built, carried, sources = requirements_of(request, pack), request["carried"], pack["sources"]
    own = [unit["section"] for unit in [*units_of(request, pack), *binding_units(request, pack)]]
    own += [entry["place"] for entry in pack["decisions"] if binds(entry, request, pack)]
    own += [whole_paragraphs(entry["place"], sources) for entry in pack["sentences"] if built & set(entry.get("requirement_refs", []))]
    beside = printed_places(request, pack, ("not_built_here", "context_records"))
    words = [*words_beside_the_texts(request, pack), *reasons_of_the_writer(request)]
    terms: list[Record] = []
    while True:
        needed = with_what_belongs_to_them(own, beside, pack)
        said = "\n".join([*words, *(text_at(place, sources) for place in [*needed, *beside])])
        used = [entry for entry in carried["terms"] if entry not in terms and may_be_explained(entry["term"], said)]
        if not used:
            return needed, terms
        terms += used
        beside += [entry["place"] for entry in used]


def whole_or_in_part(finding: str, of_a_part: str, name: str, place: Record, pack: Record, wrong: Callable[[Record], bool]) -> list[str]:
    paragraphs = parts_of(place, pack["sources"], BLANK_LINES)
    found = [part for part in paragraphs if wrong(part)]
    if len(found) == len(paragraphs):
        return [f"{finding}: {name}"]
    return [f"{of_a_part}: {name}: {text_at(part, pack['sources'])[:60]}" for part in found]


def left_out(finding: str, name: str, place: Record, printed: list[Record], pack: Record) -> list[str]:
    return whole_or_in_part(finding, "paragraph_left_out", name, place, pack, lambda part: not any(covers(text, part) for text in printed))


def lies_in_none(places: list[Record]) -> Callable[[Record], bool]:
    return lambda part: not any(overlaps(place, part) for place in places)


def missing_passages(request: Record, pack: Record, needed: list[Record]) -> list[str]:
    passages, quoted, printed = (printed_places(request, pack, fields) for fields in (("passages",), QUOTED, PRINTED))
    built, foreign = requirements_of(request, pack), lies_in_none(needed)
    contracts = binding_units(request, pack)
    rightly_quoted = [part for place in quoted for part in parts_of(place, pack["sources"], BLANK_LINES) if not foreign(part)]
    drawn = [(unit["plan_unit_id"], unit["section"]) for unit in drawn_units(request, pack, rightly_quoted) if unit not in contracts]
    wanted = [
        (sentence["sentence_id"], sentence["place"])
        for sentence in pack["sentences"]
        if built & set(sentence.get("requirement_refs", []))
    ]
    answers = sorted({place["source_ref"] for place in printed} & set(pack["questions"]))
    wanted += [(f"question of {answer}", question) for answer in answers for question in pack["questions"][answer] if not foreign(question)]
    binding = [(entry["decision_ref"], entry["place"]) for entry in pack["decisions"] if binds(entry, request, pack)]
    binding += [(unit["plan_unit_id"], unit["section"]) for unit in contracts]
    asked = {name for name, _ in with_amendments([*drawn, *wanted, *binding], pack)}
    later = [(name, place) for name, place in later_texts(request, pack) if name not in asked and not foreign(place)]
    findings = [found for name, place in with_amendments(drawn, pack) for found in left_out("text_not_carried", name, place, quoted, pack)]
    findings += [found for name, place in with_amendments(wanted, pack) for found in left_out("text_not_carried", name, place, passages, pack)]
    findings += [found for name, place in later for found in left_out("text_not_carried", name, place, printed, pack)]
    kinds = [(entry, kinds_of(entry["place"], pack)) for entry in request["carried"]["passages"]]
    findings += [f"passage_of_another_kind: {entry['passage_id']}" for entry, right in kinds if entry["kind"] not in right]
    findings += [
        found
        for entry, right in kinds
        if right
        for found in whole_or_in_part("passage_of_another_request", "paragraph_of_another_request", entry["passage_id"], entry["place"], pack, foreign)
    ]
    findings += [
        f"passage_cut_short: {entry['passage_id']}"
        for entry in request["carried"]["passages"]
        if whose_words(entry["place"], pack) == "user" and not covers(entry["place"], whole_paragraphs(entry["place"], pack["sources"]))
    ]
    findings += [found for name, place in with_amendments(binding, pack) for found in left_out("decision_not_carried", name, place, quoted, pack)]
    for entry in request["carried"]["decisions"]:
        allowed = needed if any(name == entry["decision_ref"] and overlaps(entry["place"], place) for name, place in binding) else []
        findings += whole_or_in_part("decision_of_another_request", "paragraph_of_another_request", entry["decision_ref"], entry["place"], pack, lies_in_none(allowed))
    return findings


def items_for(sentence: Record, request: Record, pack: Record) -> set[str]:
    wanted = set(sentence.get("requirement_refs", []))
    items = {ref for unit in units_of(request, pack) if wanted & set(unit["requirement_refs"]) for ref in unit["acceptance_item_refs"]}
    return items & set(request["source_acceptance_unit_ids"])


def conditions_for_sentences(request: Record) -> dict[str, str]:
    return {name: entry["condition_id"] for entry in request["carried"]["done_when"] for name in entry.get("shows_sentence_ids", [])}


def account_finding(sentence: Record, account: Record, of_the_plan: bool, request: Record, pack: Record, requests: dict[str, Record]) -> str | None:
    shown_by = sentence.get("acceptance_item_refs")
    if not any(account.get(kind) for kind in ACCOUNTS):
        return "sentence_without_account"
    if any(account[kind] != sentence.get(kind) for kind in SETTLED_BY_THE_PLAN if kind in account):
        return "account_differs_from_plan"
    if "taken_back_by" in sentence and "taken_back_by" not in account:
        return "account_differs_from_plan"
    if "context_because" in account and (shown_by or not of_the_plan):
        return "account_differs_from_plan"
    if of_the_plan:
        allowed = set(shown_by or request["source_acceptance_unit_ids"]) & set(request["source_acceptance_unit_ids"])
    else:
        allowed = items_for(sentence, request, pack)
    builders = account.get("built_by_request_ids", [])
    known = set(account.get("built_here", [])) <= allowed
    known = known and all(name in requests and sentence["sentence_id"] in sentences_built(requests[name]) for name in builders)
    return None if known else "account_names_nothing"


def sentence_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    accounts: dict[str, Record] = {}
    entries = [*request["carried"]["passages"], *request["carried"]["decisions"]]
    for account in accounts_in(request):
        if accounts.setdefault(account["sentence_id"], account) != account:
            findings.append(f"stated_twice: account of {account['sentence_id']}")
    conditions = conditions_for_sentences(request)
    texts = [entry["place"] for entry in entries]
    open_to_the_writer = set()
    without_their_sentence = set(accounts)
    for sentence in sentences_near(texts, pack):
        name = sentence["sentence_id"]
        if not any(covers(place, sentence["place"]) for place in texts):
            continue
        without_their_sentence.discard(name)
        of_the_plan = whose_words(sentence["place"], pack) != "user"
        account = accounts.get(name)
        if of_the_plan and account is None and not sentence.get("acceptance_item_refs") and "taken_back_by" not in sentence:
            open_to_the_writer.add(name)
        if account is not None:
            found = account_finding(sentence, account, of_the_plan, request, pack, requests)
            findings += [f"{found}: {name}"] if found else []
        elif name not in open_to_the_writer:
            findings.append(f"sentence_without_account: {name}")
        elif name not in conditions:
            findings.append(f"hole_sentence_without_check: {name}")
    findings += [f"account_without_its_sentence: {name}" for name in sorted(without_their_sentence)]
    return findings + [f"answer_without_hole: {condition} for {name}" for name, condition in conditions.items() if name not in open_to_the_writer]


def sentences_built(request: Record) -> set[str]:
    return {*conditions_for_sentences(request), *(account["sentence_id"] for account in accounts_in(request) if account.get("built_here"))}


def built_by(request: Record, pack: Record) -> set[str]:
    card, sentences = request["unit_stage_card"], sentences_built(request)
    places = [entry["place"] for entry in pack["sentences"] if entry["sentence_id"] in sentences]
    units = {unit["plan_unit_id"] for unit in pack["plan_units"] if any(overlaps(unit["section"], place) for place in places)}
    listed = [*request["source_acceptance_unit_ids"], *card["document_refs"], *card["heavier_testing_refs"], card["feature_ref"]]
    folders = folders_of(touched(request))
    return {*listed, *named_by(request, pack), *touched(request), *folders, *(f"{folder}/" for folder in folders), *units, *sentences}


def is_carried(planned: Any, given: Any) -> bool:
    if isinstance(planned, dict):
        return all(is_carried(value, given.get(key)) for key, value in planned.items())
    return all(one in each(given) for one in each(planned))


def driver_is_carried(planned: Record, given: Record, requests: dict[str, Record]) -> bool:
    maker = planned.get("driver_plan_unit_id")
    if maker is None:
        return planned == given
    built = requests.get(given.get("driver_request_ref", ""), {}).get("source_plan_unit_ids", [])
    return given["command"] == planned["command"] and maker in built


def refs_of(rules: Record) -> dict[str, list[str]]:
    given = {**rules, **rules["feature_folder"]}
    return {field: each(given.get(field)) for field in ONLY_AS_PLANNED}


def owners_in_the_plan(request: Record, pack: Record) -> list[str]:
    units = [*units_of(request, pack), *binding_units(request, pack)]
    return [name for unit in units for name in (unit["plan_unit_id"], unit["section"]["source_ref"])]


def build_rule_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    given = {**request["unit_stage_card"], "feature_folder": feature_folder_of(request)}
    planned = {unit["plan_unit_id"]: {**rules, "feature_folder": feature_folder_of(rules)} for unit in units_of(request, pack) if (rules := unit.get("build_rules"))}
    findings = [
        f"build_rule_not_carried: {field} of {name}"
        for name, rules in planned.items()
        for field, rule in rules.items()
        if not (any(driver_is_carried(rule, one, requests) for one in each(given[field])) if field == "driver" else is_carried(rule, given.get(field)))
    ]
    planned_refs = [*map(refs_of, planned.values()), {"owner_refs": owners_in_the_plan(request, pack)}]
    for field, refs in {**refs_of(given), "owner_refs": request["authority"]["owner_refs"]}.items():
        known = {ref for named in planned_refs for ref in named.get(field, [])}
        findings += [f"build_rule_the_plan_does_not_give: {ref} in {field}" for ref in refs if ref not in known]
    if isinstance(given["driver"], list):
        findings += [
            f"build_rule_the_plan_does_not_give: {driver.get('command') or driver['decision_ref']} in driver"
            for driver in given["driver"]
            if not any(driver_is_carried(rules["driver"], driver, requests) for rules in planned.values())
        ]
    return findings + [
        f"test_nobody_bound: {ref} in {field}"
        for field, bound in ONLY_AS_BOUND.items()
        for ref in request["unit_stage_card"].get(field, [])
        if ref not in request["test_binding"][bound]
    ]


def names_a_place_of_files(surface: str, pack: Record, folders: set[str]) -> bool:
    name = surface.partition(": ")[2]
    paths = {posixpath.normpath(part) + ("/" if part.endswith("/") else "") for part in [name, *BETWEEN_PATHS.split(name)]}
    return bool(paths & {*pack["project_files"], *planned_places(pack)} or folders_of(paths) & folders)


def file_findings(request: Record, pack: Record, folders: set[str]) -> list[str]:
    places, own_tests = owned_places(request, pack), own_test_paths(request)
    of_a_kind = [surface for surface in request["implementation_surfaces"] if form_of("named_surface").is_valid(surface)]
    worked_on = [surface for surface in request["implementation_surfaces"] if surface not in of_a_kind]
    findings = [f"file_behind_a_kind: {surface}" for surface in of_a_kind if names_a_place_of_files(surface, pack, folders)]
    for path in dict.fromkeys([*request["write_set_candidates"], *worked_on]):
        if path in folders:
            findings.append(f"folder_instead_of_file: {path}")
        elif path not in own_tests and not lies_in(path, places):
            findings.append(f"file_outside_its_place: {path}")
    return findings


def new_file_findings(name: str, request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    places = owned_places(request, pack)
    given = {entry["folder"]: entry for entry in request["carried"]["new_files"]}
    chosen = {path for entry in given.values() for path in entry["paths"]}
    earlier = {path for ref in waits_for(name, requests) for path in requests[ref]["write_set_candidates"]}
    settled = {*pack["project_files"], *places, *called_files(pack), *earlier}
    own_tests = own_test_paths(request)
    written = set(request["write_set_candidates"]) - own_tests
    findings = [f"hole_folder_without_its_new_files: {place}" for place in places if place.endswith("/") and place not in given]
    findings += [f"answer_without_hole: {folder}" for folder in given if folder not in places or not folder.endswith("/")]
    findings += [f"answer_without_hole: {path}" for path in sorted(chosen & settled)]
    findings += [f"stated_twice: {path} in new_files and own_tests" for path in sorted(chosen & own_tests)]
    findings += [f"new_file_outside_files: {path}" for path in sorted(chosen - written - own_tests)]
    findings += [f"answer_not_marked: {path}" for path in sorted(written - settled - chosen) if lies_in(path, places)]
    return findings + [found for folder, entry in given.items() for found in mark_findings(folder, entry, settled=False)]


def mark_findings(name: str, entry: Record, settled: bool) -> list[str]:
    if by_writer(entry) == settled:
        return [f"answer_without_hole: {name}" if settled else f"answer_not_marked: {name}"]
    return []


def product_files(request: Record, pack: Record) -> set[str]:
    others = [unit for unit in pack["plan_units"] if unit["plan_unit_id"] not in request["source_plan_unit_ids"]]
    return planned_places({"plan_units": others}) | called_files(pack) | (set() if pack["has_test_layout"] else set(pack["project_files"]))


def own_test_findings(request: Record, pack: Record) -> list[str]:
    own = request["carried"]["own_tests"]
    if request["write_set_candidates"] and not own:
        return ["hole_no_file_for_own_tests"]
    findings = [f"own_test_outside_files: {entry['path']}" for entry in own if entry["path"] not in request["write_set_candidates"]]
    findings += [f"own_test_in_a_product_file: {entry['path']}" for entry in own if entry["path"] in product_files(request, pack)]
    return findings + [found for entry in own for found in mark_findings(entry["path"], entry, pack["has_test_layout"])]


def read_findings(name: str, request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    called = {entry["file"] for entry in request["carried"]["must_call"] if entry["made_by_request_id"] != request["request_id"]}
    wanted = called | (set(request["write_set_candidates"]) & set(pack["project_files"]))
    made = {path for earlier in waits_for(name, requests) for path in requests[earlier]["write_set_candidates"]}
    findings = [f"file_to_read_left_out: {path}" for path in sorted(wanted - set(request["read_set"]))]
    return findings + [f"file_to_read_not_found: {path}" for path in request["read_set"] if path not in pack["project_files"] and path not in made]


def elsewhere_finding(entry: Record, others: list[str], request: Record, pack: Record, requests: dict[str, Record]) -> str | None:
    ref, holder = entry["what_ref"], entry["built_by_request_id"]
    built = built_by(request, pack)
    if holder is not None or ref in others:
        held_there = ref in requests.get(holder, {}).get("source_acceptance_unit_ids", [])
        return None if held_there and ref not in built else f"item_not_where_said: {ref} in {holder or 'no request'}"
    planned = [exclusion for exclusion in pack["exclusions"] if exclusion["what_ref"] == ref]
    if not planned or ref in built:
        return f"wrongly_not_built_here: {ref}"
    reasons = [exclusion["because"] for exclusion in planned if binds(exclusion, request, pack)]
    if not reasons:
        return f"exclusion_of_another_request: {ref}"
    return None if entry["because"] in reasons else f"exclusion_differs_from_plan: {ref}"


def item_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    held = request["source_acceptance_unit_ids"]
    said = request["acceptance_criteria"]
    texts = {ref: pack["acceptance_items"][ref] for ref in held if ref in pack["acceptance_items"]}
    elsewhere = named_elsewhere(request)
    known = {unit["plan_unit_id"] for unit in pack["plan_units"]}
    planned = [ref for unit in units_of(request, pack) for ref in unit["acceptance_item_refs"]]
    planned += [ref for ref, crossed in pack["journeys"].items() if ref not in planned and set(crossed) & set(request["source_plan_unit_ids"])]
    others = [ref for ref in planned if ref not in held]
    named = dict.fromkeys([*request["source_plan_unit_ids"], *request["model_routing"]["source_plan_unit_ids"]])
    findings = [f"plan_unit_unknown: {ref}" for ref in named if ref not in known]
    findings += [f"item_not_named: {ref}" for ref in others if ref not in elsewhere]
    findings += [f"item_without_its_plan_unit: {ref}" for ref in held if ref not in planned]
    findings += [f"item_retold: {ref}" for ref, text in texts.items() if text not in said]
    findings += [f"criterion_of_no_item: {text[:60]}" for text in said if text not in texts.values()]
    excluded = [entry["what_ref"] for entry in pack["exclusions"] if binds(entry, request, pack)]
    findings += [f"exclusion_left_out: {ref}" for ref in excluded if ref not in elsewhere]
    said_elsewhere = [elsewhere_finding(entry, others, request, pack, requests) for entry in request["carried"]["not_built_here"]]
    return findings + [found for found in said_elsewhere if found]


def term_findings(request: Record, pack: Record, used: list[Record]) -> list[str]:
    terms = request["carried"]["terms"]
    printed = printed_places(request, pack)
    packet = packet_text(request, pack)
    explained = {entry["term"] for entry in terms}
    defined: dict[str, list[Record]] = {}
    for sentence in pack["sentences"]:
        if "defines" in sentence and (sentence["defines"] in explained or must_be_explained(sentence["defines"], packet)):
            defined.setdefault(sentence["defines"], []).append(whole_definition(sentence["place"], pack["sources"]))
    findings = [f"term_of_another_request: {entry['term']}" for entry in terms if entry not in used]
    for entry in terms:
        wrong, of_the_term = "term_defined_by_another_text", defined.get(entry["term"], [])
        findings += whole_or_in_part(wrong, wrong, entry["term"], entry["place"], pack, lies_in_none(of_the_term))
    for term, definition in defined.items():
        given = [entry["place"] for entry in terms if entry["term"] == term]
        if not any(overlaps(place, part) for place in given for part in definition):
            findings.append(f"term_without_definition: {term}")
        elif not all(any(covers(place, part) for place in printed) for part in definition):
            findings.append(f"term_cut_short: {term}")
    return findings


def must_call_findings(name: str, request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    earlier = waits_for(name, requests)
    listed = {(entry["name"], entry["file"]) for entry in request["carried"]["must_call"]}
    makers = {
        (entry["name"], entry["file"]): entry["made_by_plan_unit_id"]
        for unit in [*units_of(request, pack), *binding_units(request, pack)]
        for entry in unit["must_call"]
    }
    findings = [f"must_call_not_carried: {name}" for name, _ in sorted(set(makers) - listed)]
    findings += [f"answer_without_hole: {name}" for name, _ in sorted(listed - set(makers))]
    for entry in request["carried"]["must_call"]:
        maker = entry["made_by_request_id"]
        planned = makers.get((entry["name"], entry["file"]))
        if maker is None:
            known = planned is None and stands_in(pack["project_files"].get(entry["file"]) or "", entry["name"])
        else:
            known = maker in {name, *earlier} and planned in requests[maker]["source_plan_unit_ids"]
        if not known:
            findings.append(f"must_call_not_found: {entry['name']}")
        if not entry["handles"].strip():
            findings.append(f"hole_must_call_without_handling: {entry['name']}")
        findings += mark_findings(entry["name"], entry, settled=False)
    return findings


def made_for_others_findings(request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    packet = text_of_the_duties(request, pack)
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
        else:
            findings += mark_findings(name, row, settled=len(stated) == len(MEANINGS))
    return findings


def shown_by_a_check(agreement: Record, looked_for: set[str]) -> bool:
    if agreement["kind"] == "name":
        return any(stands_in(agreement["value"], text) for text in looked_for)
    return agreement["value"] in looked_for


def names_for_a_check(agreement: Record, request: Record, pack: Record) -> bool:
    carried = request["carried"]
    others = [entry for entry in carried["agreements"] if entry is not agreement]
    packet = text_of_the_duties({**request, "carried": {**carried, "agreements": others}}, pack)
    looked_for = {text for entry in carried["check_looks_for"] for text in entry["looks_for"]}
    return any(stands_in(agreement["value"], text) and not stands_in(packet, text) for text in looked_for)


def changed_later_without_its_item(agreed: list[Record], name: str, other_name: str, requests: dict[str, Record]) -> bool:
    if not set(requests[name]["write_set_candidates"]) & set(requests[other_name]["write_set_candidates"]):
        return False
    earlier = [first for first, later in ((name, other_name), (other_name, name)) if first in waits_for(later, requests)]
    must_hold = {ref for first in earlier for ref in requests[first]["source_acceptance_unit_ids"]}
    return bool(earlier) and not any(entry.get("keeps_acceptance_item_ref") in must_hold for entry in agreed)


def agreement_findings(own_name: str, request: Record, pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = []
    own_id = request["request_id"]
    carried = request["carried"]
    for_agreements = [entry for entry in carried["done_when"] if "shows_agreement_id" in entry]
    shown = {entry["shows_agreement_id"] for entry in for_agreements}
    looked_for = {text for entry in carried["check_looks_for"] for text in entry["looks_for"]}
    for agreement in carried["agreements"]:
        name, shared_by = agreement["agreement_id"], {agreement["owner_request_id"], *agreement["used_by_request_ids"]}
        partners = sorted(shared_by - {own_id})
        findings += [
            f"agreement_differs: {name} with {partner}"
            for partner in partners
            if partner not in requests or agreement not in requests[partner]["carried"]["agreements"]
        ]
        others = [requests[partner] for partner in partners if partner in requests]
        shared = any(shares(request, other) for other in others)
        kept = agreement.get("keeps_acceptance_item_ref")
        if own_id not in shared_by:
            findings.append(f"agreement_of_others: {name}")
        if kept is not None and not any(kept in side["source_acceptance_unit_ids"] for side in [request, *others]):
            findings.append(f"kept_item_not_held: {kept} in {name}")
        if by_writer(agreement) and not shared and not names_for_a_check(agreement, request, pack):
            findings.append(f"answer_without_hole: {name}")
        if not by_writer(agreement) and not stands_in_the_plan(agreement["value"], pack):
            findings.append(f"answer_not_marked: {name}")
        made_for_others = partners and agreement["owner_request_id"] == own_id
        if made_for_others and name not in shown and not shown_by_a_check(agreement, looked_for):
            findings.append(f"hole_made_for_others_unshown: {name}")
        if name in shown and shown_by_a_check(agreement, looked_for):
            findings.append(f"answer_without_hole: {name}")
    findings += [found for entry in carried["done_when"] for found in mark_findings(entry["condition_id"], entry, settled=False)]
    made = {entry["agreement_id"] for entry in carried["agreements"] if entry["owner_request_id"] == own_id and entry["used_by_request_ids"]}
    findings += [f"answer_without_hole: {entry['condition_id']}" for entry in for_agreements if entry["shows_agreement_id"] not in made]
    for other_id, other in requests.items():
        if other is request or not shares(request, other):
            continue
        agreed = [entry for entry in carried["agreements"] if other_id in {entry["owner_request_id"], *entry["used_by_request_ids"]}]
        if not agreed:
            findings.append(f"hole_sharing_without_agreement: {other_id}")
        elif changed_later_without_its_item(agreed, own_name, other_id, requests):
            findings.append(f"hole_changed_later_without_its_item: {other_id}")
    return findings


def looked_for_in(request: Record) -> list[str]:
    return [text for entry in request["carried"]["check_looks_for"] for text in entry["looks_for"]]


def spellings(name: str, said: str, inside_a_sentence: str, marked: set[str]) -> set[str]:
    if " " in name:
        return set(re.findall(as_a_word(name), said, re.IGNORECASE))
    return {way for way in marked if way.casefold() == name.casefold()} | ({name} if stands_in(inside_a_sentence, name) else set())


def names_from_a_card(request: Record, pack: Record) -> list[str]:
    texts = words_in(request)
    in_the_cards = [text_at(record["place"], pack["sources"]) for record in pack["context_records"]]
    behind_the_first_words = [FIRST_WORD.sub("", sentence) for text in texts for sentence in SENTENCE_BREAK.split(plain_form(text))]
    said, inside_a_sentence = (on_one_plain_line(NOT_IN_FORCE.join(parts)) for parts in (texts, behind_the_first_words))
    marked, of_the_cards = ({on_one_plain_line(name) for name in quoted_names(words)} for words in (texts, in_the_cards))
    spelled = {name: spellings(name, said, inside_a_sentence, marked) for name in of_the_cards}
    known = said_by_the_plan([way for ways in spelled.values() for way in ways], pack)
    repeated = {name for name, ways in spelled.items() if not known.issuperset(ways)}
    agreed = [entry["value"] for entry in request["carried"]["agreements"]]
    names = map(on_one_plain_line, [*looked_for_in(request), *agreed, *sorted(repeated | marked)])
    return only_in_a_card([*dict.fromkeys(names)], pack)


def check_findings(request: Record, pack: Record, checks_written: bool) -> list[str]:
    packet = text_of_the_duties(request, pack)
    texts = looked_for_in(request)
    of_a_card = names_from_a_card(request, pack)
    held = request["source_acceptance_unit_ids"] if checks_written else []
    listed = {entry["acceptance_item_ref"] for entry in request["carried"]["check_looks_for"]}
    findings = [f"check_looks_for_missing: {ref}" for ref in held if ref not in listed]
    findings += [f"check_of_an_item_not_held: {ref}" for ref in sorted(listed - set(request["source_acceptance_unit_ids"]))]
    findings += [f"name_only_in_a_card: {text}" for text in of_a_card]
    findings += [f"hole_looked_for_not_in_packet: {text}" for text in texts if on_one_plain_line(text) not in of_a_card and not stands_in(packet, text)]
    too_long = len(packet_text(request, pack)) > LONGEST_PACKET
    return findings + ([f"packet_too_long: more than {LONGEST_PACKET} characters"] if too_long else [])


def context_record_findings(request: Record, pack: Record) -> list[str]:
    given = request["carried"]["context_records"]
    duties = printed_places(request, pack, DUTIES)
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


def says_something(text: str) -> bool:
    can_be_an_answer = (sign.isalnum() or (unicodedata.category(sign) == "So" and not ARROW_LINE_OR_POINT.match(sign)) for sign in text)
    return any(can_be_an_answer) or EMPTY_TYPED_BOX.search(text) is not None


def unlisted_text(place: Record, pack: Record) -> list[str]:
    known = [sentence["place"] for sentence in pack["sentences"]] + (questions_in(pack) if place["source_ref"] in pack["user_sources"] else [])
    listed = sorted((words["start_offset"], words["end_offset"]) for words in known if overlaps(words, place))
    text = pack["sources"].get(place["source_ref"], "")
    at = place["start_offset"]
    rest = []
    for start, end in listed:
        rest.append(text[at:start])
        at = max(at, end)
    rest.append(text[at : place["end_offset"]])
    return [part.strip() for part in rest if says_something(part)]


def units_under(rule: str, pack: Record) -> set[str]:
    return {unit["plan_unit_id"] for unit in pack["plan_units"] if rule in unit["requirement_refs"]}


def standing_rule_findings(pack: Record, requests: dict[str, Record]) -> list[str]:
    setup_units, driver_units = units_under(SETUP_RULE, pack), units_under(DRIVER_RULE, pack)
    findings = [
        f"standing_rule_beside_a_wish: {unit['plan_unit_id']}"
        for unit in pack["plan_units"]
        if len(unit["requirement_refs"]) > 1 and {SETUP_RULE, DRIVER_RULE} & set(unit["requirement_refs"])
    ]
    builds = {name: set(request["source_plan_unit_ids"]) for name, request in requests.items()}
    findings += [f"standing_rule_unit_not_alone: {name}" for name, units in builds.items() if units & (setup_units | driver_units) and len(units) > 1]
    setup = {name for name, units in builds.items() if units & setup_units}
    findings += [f"starts_before_the_setup_unit: {name}" for name in requests if name not in setup and not setup <= waits_for(name, requests)]
    for name, request in requests.items():
        drivers = each(request["unit_stage_card"]["driver"])
        if any(driver["kind"] == "driver_unit" for driver in drivers) != bool(builds[name] & driver_units):
            findings.append(f"driver_unit_and_its_rule_differ: {name}")
        makers = [driver["driver_request_ref"] for driver in drivers if "driver_request_ref" in driver]
        if any(maker not in waits_for(name, requests) or not builds[maker] & driver_units for maker in makers):
            findings.append(f"starts_before_the_driver_unit: {name}")
    return findings


def said_later_by_the_user(later: Record, earlier: Record, pack: Record) -> bool:
    if whose_words(later, pack) != "user":
        return False
    before, after = (pack["user_sources"].index(place["source_ref"]) for place in (earlier, later))
    return (before, earlier["end_offset"]) <= (after, later["start_offset"])


def leads_back(sentence: Record, pack: Record) -> bool:
    replaced = [entry for entry in pack["sentences"] if "taken_back_by" in entry]
    followed: list[Record] = []
    open_places = [sentence["taken_back_by"]]
    while open_places:
        place = open_places.pop()
        if overlaps(place, sentence["place"]):
            return True
        next_ones = [entry for entry in replaced if entry not in followed and overlaps(entry["place"], place)]
        followed += next_ones
        open_places += [entry["taken_back_by"] for entry in next_ones]
    return False


def rightly_replaced(sentence: Record, pack: Record) -> bool:
    if whose_words(sentence["place"], pack) == "user":
        return said_later_by_the_user(sentence["taken_back_by"], sentence["place"], pack)
    return whose_words(sentence["taken_back_by"], pack) != "nobody" and not leads_back(sentence, pack)


def titled_amendments(pack: Record) -> list[tuple[str, Record]]:
    names = {name.casefold(): name for name, _ in units_and_decisions(pack)}
    a_name = re.compile("|".join(rf"(?<![\w-]){re.escape(name)}(?!\w|[-.]\w)" for name in sorted(names, key=len, reverse=True)))
    of_the_plan = {name: text for name, text in pack["sources"].items() if name not in pack["user_sources"]}
    titles = [(source, found) for source, text in of_the_plan.items() for found in TITLE_OF_AN_AMENDMENT.finditer(plain_form(text))]
    return [
        (names[name], {"source_ref": source, "start_offset": found.start(), "end_offset": found.end()})
        for source, found in titles
        for name in a_name.findall(UNDERLINED.sub(" ", found[0]).casefold())
    ]


def words_of_the_user_nobody_listed(pack: Record) -> list[str]:
    whole = [{"source_ref": name, "start_offset": 0, "end_offset": len(pack["sources"].get(name, ""))} for name in pack["user_sources"]]
    return [f"sentence_not_listed: {place['source_ref']}: {rest[:60]}" for place in whole for rest in unlisted_text(place, pack)]


def user_source_findings(pack: Record) -> list[str]:
    named = pack["user_sources"]
    units_and_cards = [*(unit["section"] for unit in pack["plan_units"]), *(record["place"] for record in pack["context_records"])]
    of_the_plan = {place["source_ref"] for place in units_and_cards}
    said = {*pack["questions"], *(entry["place"]["source_ref"] for entry in pack["sentences"] if "requirement_refs" in entry)}
    findings = [f"user_source_unknown: {name}" for name in named if name not in pack["sources"]]
    findings += [f"plan_text_named_as_the_users: {name}" for name in named if name in of_the_plan]
    findings += words_of_the_user_nobody_listed(pack)
    findings += [f"user_source_left_out: {name}" for name in sorted(said - set(named))]
    quoted = {place["source_ref"] for place in places_of_the_pack(pack)}
    return findings + [f"source_nobody_names: {name}" for name in pack["sources"] if name not in quoted and name not in named]


def words_of_the_user_findings(pack: Record) -> list[str]:
    findings = [
        f"sentence_without_account: {entry['sentence_id']}"
        for entry in pack["sentences"]
        if not any(kind in entry for kind in ACCOUNTS_OF_THE_USER) and whose_words(entry["place"], pack) == "user"
    ]
    findings += [
        f"taken_back_by_no_later_words: {entry['sentence_id']}"
        for entry in pack["sentences"]
        if "taken_back_by" in entry and not rightly_replaced(entry, pack)
    ]
    for name, first in texts_with_a_name(pack):
        if name in pack["amendments"] and whose_words(first, pack) == "user":
            texts = [first, *pack["amendments"][name]]
            in_order = all(said_later_by_the_user(later, earlier, pack) for earlier, later in zip(texts, texts[1:]))
            findings += [] if in_order else [f"amended_by_no_later_words: {name}"]
    return findings


def places_of_the_pack(pack: Record) -> list[Record]:
    places = [place for _, place in texts_with_a_name(pack)]
    places += [entry["taken_back_by"] for entry in pack["sentences"] if "taken_back_by" in entry]
    places += [*(record["place"] for record in pack["context_records"]), *questions_in(pack)]
    return places + [text for texts in pack["amendments"].values() for text in texts]


def decisions_behind(rules: Record) -> list[str]:
    changed = [rules["feature_folder"], rules["driver"], *([] if rules["comment_rule"]["mode"] == "default" else [rules["comment_rule"]])]
    return [ref for rule in changed for ref in each(rule.get("decision_ref"))]


def decisions_for_other_units(pack: Record) -> list[str]:
    names = {entry["decision_ref"]: set(entry["names"]) for entry in pack["decisions"]}
    return [
        f"decision_for_other_units: {ref} behind a build rule of {unit['plan_unit_id']}"
        for unit in pack["plan_units"]
        for ref in (decisions_behind(unit["build_rules"]) if "build_rules" in unit else [])
        if names.get(ref) and not names[ref] & {unit["plan_unit_id"], *unit["requirement_refs"]}
    ]


def build_rules_that_differ(pack: Record) -> list[str]:
    first: dict[tuple[str, str, str], Any] = {}
    findings = []
    for unit in (unit for unit in pack["plan_units"] if "build_rules" in unit):
        rules, folder = unit["build_rules"], feature_folder_of(unit["build_rules"])
        in_common = {
            ("project", "", "document_rule_ref"): rules["document_rule_ref"],
            ("project", "", "comment_rule"): rules["comment_rule"],
            ("feature", rules["feature_ref"], "feature_map_entry_ref"): rules["feature_map_entry_ref"],
            **({("feature", rules["feature_ref"], "feature_folder"): folder["path"]} if folder["kind"] == "feature" else {}),
        }
        findings += [f"build_rule_differs_in_one_{of[0]}: {of[2]} of {unit['plan_unit_id']}" for of, rule in in_common.items() if first.setdefault(of, rule) != rule]
    return findings


def names_not_in_the_pack(pack: Record) -> list[str]:
    planned = pack["plan_units"]
    units = {unit["plan_unit_id"] for unit in planned}
    requirements = {ref for unit in planned for ref in unit["requirement_refs"]}
    items = set(pack["acceptance_items"])
    decisions = {entry["decision_ref"] for entry in pack["decisions"]}
    rules = {unit["plan_unit_id"]: unit["build_rules"] for unit in planned if "build_rules" in unit}
    drivers = {name: given["driver"] for name, given in rules.items()}
    named: list[tuple[str, list[str | None], set[str]]] = [
        *((f"decisions/{entry['decision_ref']}", entry["names"], units | requirements) for entry in pack["decisions"]),
        *((f"exclusions/{entry['what_ref']}", entry["names"], units | requirements) for entry in pack["exclusions"]),
        *((f"journeys/{ref}", crossed, units) for ref, crossed in pack["journeys"].items()),
        *((f"inputs/{entry['way_in']} / {entry['input']}", [entry["plan_unit_id"]], units) for entry in pack["inputs"]),
        *((f"context_records/{entry['decision_id']}", entry["cited_plan_unit_ids"], units) for entry in pack["context_records"]),
        *((f"sentences/{entry['sentence_id']}", entry.get("requirement_refs", []), requirements) for entry in pack["sentences"]),
        *((f"sentences/{entry['sentence_id']}", entry.get("acceptance_item_refs", []), items) for entry in pack["sentences"]),
        *((f"plan_units/{unit['plan_unit_id']}", unit["acceptance_item_refs"], items) for unit in planned),
        *((f"plan_units/{unit['plan_unit_id']}", [entry["made_by_plan_unit_id"] for entry in unit["must_call"]], units) for unit in planned),
        *((f"plan_units/{name}", [driver.get("driver_plan_unit_id")], units) for name, driver in drivers.items()),
        *((f"plan_units/{name}", driver.get("proof_item_refs", []), items) for name, driver in drivers.items()),
        *((f"plan_units/{name}", decisions_behind(given), decisions) for name, given in rules.items()),
        *((f"journeys/{ref}", [ref], items) for ref in pack["journeys"]),
    ]
    return [f"name_not_in_the_pack: {name} in {owner}" for owner, names, known in named for name in names if name is not None and name not in known]


def called_files_without_a_text(pack: Record) -> list[str]:
    there_already = {entry["file"] for unit in pack["plan_units"] for entry in unit["must_call"] if entry["made_by_plan_unit_id"] is None}
    return [path for path in sorted(there_already) if path in pack["project_files"] and pack["project_files"][path] is None]


def pack_findings(pack: Record) -> list[str]:
    names = Counter(name for name, _ in texts_with_a_name(pack))
    findings = [f"stated_twice: {name} in the plan" for name, times in names.items() if times > 1]
    changed = [place["source_ref"] for place in places_of_the_pack(pack) if sha256_text(text_at(place, pack["sources"])) != place["text_sha256"]]
    findings += [f"changed_text: {name}" for name in dict.fromkeys(changed)]
    findings += [*names_not_in_the_pack(pack), *decisions_for_other_units(pack), *build_rules_that_differ(pack)]
    findings += [f"amendment_of_an_unknown_text: {name}" for name in sorted(set(pack["amendments"]) - {name for name, _ in texts_with_a_name(pack)})]
    findings += [
        f"amendment_left_out: {name} in {title['source_ref']}"
        for name, title in titled_amendments(pack)
        if not any(overlaps(title, text) for text in pack["amendments"].get(name, []))
    ]
    findings += [f"pack_does_not_say: text of {path}" for path in called_files_without_a_text(pack)]
    return findings + user_source_findings(pack)


def plan_findings(pack: Record) -> list[str]:
    findings = words_of_the_user_findings(pack)
    shown = {ref for unit in pack["plan_units"] if unit["acceptance_item_refs"] for ref in unit["requirement_refs"]}
    wishes = [entry for entry in pack["sentences"] if "requirement_refs" in entry and whose_words(entry["place"], pack) == "user"]
    asked_for = {SETUP_RULE, DRIVER_RULE, *(ref for wish in wishes for ref in wish["requirement_refs"])}
    for unit in pack["plan_units"]:
        name = unit["plan_unit_id"]
        findings += [] if unit["requirement_refs"] else [f"plan_unit_without_requirement_refs: {name}"]
        findings += [f"requirement_of_nobody: {ref} of {name}" for ref in unit["requirement_refs"] if ref not in asked_for]
        findings += [] if unit["acceptance_item_refs"] or shown & set(unit["requirement_refs"]) else [f"plan_unit_shown_by_no_item: {name}"]
        for place in [unit["section"], *pack["amendments"].get(name, [])]:
            findings += [f"sentence_not_listed: {name}: {rest[:60]}" for rest in unlisted_text(place, pack)]
    listed = [ref for unit in pack["plan_units"] for ref in unit["acceptance_item_refs"]]
    return findings + [f"item_in_{listed.count(ref)}_plan_units: {ref}" for ref in pack["acceptance_items"] if listed.count(ref) != 1]


def quoted_names(texts: list[str]) -> set[str]:
    return {found[found.lastindex] for text in texts for found in QUOTED_NAME.finditer(text)}


def names_around_obligations(pack: Record) -> set[str]:
    places = [unit["section"] for unit in pack["plan_units"]]
    places += [sentence["place"] for sentence in pack["sentences"] if sentence.get("requirement_refs")]
    return quoted_names([text_at(whole_paragraphs(place, pack["sources"]), pack["sources"]) for place in places])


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
        findings += [f"journey_not_held_by_the_last: {ref} in {holder}" for holder in holders if not builders <= {holder, *finishes_after(holder, requests)}]
    return findings


def features_without_a_journey(pack: Record, requests: dict[str, Record]) -> list[str]:
    drivers = units_under(DRIVER_RULE, pack)
    features: dict[str, dict[str, set[str]]] = {}
    for name, request in requests.items():
        if not (drivers | units_under(SETUP_RULE, pack)) & set(request["source_plan_unit_ids"]):
            features.setdefault(request["unit_stage_card"]["feature_ref"], {})[name] = set(request["source_plan_unit_ids"])
    findings = [f"journey_crosses_the_driver_unit: {ref}" for ref, crossed in pack["journeys"].items() if drivers & set(crossed)]
    for feature, builders in features.items():
        crossings = [sum(bool(units & set(crossed)) for units in builders.values()) for crossed in pack["journeys"].values()]
        if len(builders) > 1 and max(crossings, default=0) < 2:
            findings.append(f"feature_without_a_journey: {feature} in {', '.join(sorted(builders))}")
    return findings


def planned_files_nobody_makes(pack: Record, requests: dict[str, Record]) -> list[str]:
    there = {*pack["project_files"], *(path for request in requests.values() for path in request["write_set_candidates"])}
    return [f"planned_file_nobody_makes: {path}" for path in sorted(planned_places(pack) - there) if not path.endswith("/")]


def order_findings(requests: dict[str, Record]) -> list[str]:
    waits = {name: dict.fromkeys([*request["dependency_refs"], *request["ordering"]["depends_on"], *needed_to_finish(request)]) for name, request in requests.items()}
    findings = [f"waits_for_no_request: {ref} in {name}" for name, named in waits.items() for ref in named if ref not in requests]
    return findings + [f"waits_for_itself: {name}" for name in requests if name in finishes_after(name, requests)]


def wishes_not_built(pack: Record, requests: dict[str, Record]) -> list[str]:
    built: dict[str, set[str]] = {}
    for request in requests.values():
        for name in sentences_built(request):
            built.setdefault(name, set()).update(requirements_of(request, pack))
    findings = []
    for sentence in pack["sentences"]:
        name = sentence["sentence_id"]
        wanted = set(sentence.get("requirement_refs", []))
        missing = wanted - built.get(name, set())
        if missing == wanted and wanted:
            findings.append(f"sentence_built_nowhere: {name}")
        elif missing:
            findings.append(f"sentence_half_built: {name} for {', '.join(sorted(missing))}")
    return findings


def graph_findings(pack: Record, requests: dict[str, Record]) -> list[str]:
    findings = [
        *order_findings(requests),
        *plan_findings(pack),
        *standing_rule_findings(pack, requests),
        *meanings_that_differ(requests),
        *journeys_held_too_early(pack, requests),
        *features_without_a_journey(pack, requests),
        *planned_files_nobody_makes(pack, requests),
    ]
    holders = [ref for request in requests.values() for ref in request["source_acceptance_unit_ids"]]
    findings += [f"item_held_{holders.count(ref)}_times: {ref}" for ref in pack["acceptance_items"] if holders.count(ref) != 1]
    findings += wishes_not_built(pack, requests)
    every_packet = "\n".join(text_of_the_duties(request, pack) for request in requests.values())
    findings += [f"name_in_no_packet: {name}" for name in sorted(names_around_obligations(pack)) if not stands_in(every_packet, name)]
    ids = sorted(requests)
    for index, one in enumerate(ids):
        for other in ids[index + 1 :]:
            ordered = one in waits_for(other, requests) or other in waits_for(one, requests)
            both = set(requests[one]["write_set_candidates"]) & set(requests[other]["write_set_candidates"])
            findings += [] if ordered else [f"file_changed_side_by_side: {path}" for path in sorted(both)]
    return findings


def under_a_name_each(request_list: list[Record]) -> dict[str, Record]:
    requests: dict[str, Record] = {}
    for request in request_list:
        name = request.get("request_id", "a request without an id")
        while name in requests:
            name += " (again)"
        requests[name] = request
    return requests


def request_carry_check(pack: Record, request_list: list[Record], checks_written: bool = True) -> dict[str, list[str]]:
    pack_errors = list(form_of("approved_plan_index").iter_errors(pack))
    wrong_pack = form_findings("pack", pack, pack_errors) or pack_findings(pack)
    if wrong_pack:
        return {"workgraph": wrong_pack}
    requests = under_a_name_each(request_list)
    errors = {name: list(form_of("worknode_request").iter_errors(request)) for name, request in requests.items()}
    of_the_form = {name: form_findings("request", request, errors[name]) for name, request in requests.items()}
    if not all(left_empty(error) for found in errors.values() for error in found):
        return {name: found for name, found in of_the_form.items() if found}
    folders = named_folders(pack, requests)
    needs = {name: needed_texts(request, pack) for name, request in requests.items()}
    findings = {
        name: [
            *of_the_form[name],
            *repeated_entries(request),
            *version_findings(request, pack),
            *changed_texts(request, pack),
            *missing_passages(request, pack, needs[name][0]),
            *sentence_findings(request, pack, requests),
            *item_findings(request, pack, requests),
            *build_rule_findings(request, pack, requests),
            *file_findings(request, pack, folders),
            *new_file_findings(name, request, pack, requests),
            *own_test_findings(request, pack),
            *read_findings(name, request, pack, requests),
            *term_findings(request, pack, needs[name][1]),
            *must_call_findings(name, request, pack, requests),
            *made_for_others_findings(request, pack, requests),
            *input_findings(request, pack),
            *agreement_findings(name, request, pack, requests),
            *context_record_findings(request, pack),
            *split_findings(request, requests),
            *check_findings(request, pack, checks_written),
        ]
        for name, request in requests.items()
    }
    twice = [f"request_id_twice: {request['request_id']}" for name, request in requests.items() if name != request["request_id"]]
    findings["workgraph"] = twice + graph_findings(pack, requests)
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
