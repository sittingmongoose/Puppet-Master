#!/usr/bin/env python3
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any, Iterable

DESCRIPTION = (
    "Add owner cards to a WorkNode context packet: for each thing the packet prints that a plan unit owns, print the "
    "binding sentences of that owner unit, including the section prose the unit owns by its heading path, when the "
    "packet does not already print that text."
)

SPECIAL_CHARACTERS = {
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",
    "\u2014": "-",
    "\u00a0": " ",
    "\u202f": " ",
}
READER_LABEL = re.compile("⟦[^⟧]*⟧")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
FENCE = re.compile(r"^\s*(?:```|~~~)")
ANCHOR_ONLY = re.compile(r"^\s*<a\s+id=\"[^\"]+\"\s*>\s*</a>\s*$")
CONTRACT_REF = re.compile(r"^\s*ContractRef:")
TABLE_RULE = re.compile(r"^\|[\s:|-]+\|?$")
LIST_START = re.compile(r"^(?:[-*+]|\d+[.)])\s")
UNIT_ID = re.compile(r"(?<![\w-])([A-Z][A-Z0-9]{1,7}-\d{2,4}[A-Z]?)(?![\w-])")
PLAN_PATH = re.compile(r"Plans/[\w./-]+\.(?:json|jsonl|md|py)")
BACKTICK = re.compile(r"`([^`\n]{2,160})`")
EVENT = re.compile(r"\b([a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*){1,3})\b")
COMMAND = re.compile(r"\b(cmd\.[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+)\b")
FILE_NAME = re.compile(r"[\w.-]+/[\w./-]*\.(?:json|yaml|yml|toml|md|py|rs)|[\w-]{8,}\.(?:json|yaml|yml|toml|md|py|rs)")
SNAKE = re.compile(r"\b([a-z][a-z0-9]*(?:_[a-z0-9]+){1,6})\b")
RULE_TEXT = re.compile(
    r"\b(?:must|shall|never|always|only|default|defaults|required|requires|forbid\w*|cannot|may not|at most|at least|"
    r"precedence|wins|fails? closed|reject\w*|refus\w*|exactly|sole|invariant|owns?|governs?|owned by|cap|limit|"
    r"bounded|closed)\b",
    re.I,
)
DEFINE_TEXT = re.compile(
    r"\b(?:owns?|owned by|governs?|is defined|are defined|defined in|closed form|is registered|registered|"
    r"is keyed|is stored|is the|are the|declares?|binds?|bound to|authoritative|canonical|is written|"
    r"is rejected|is emitted|is created|closed|exactly)\b",
    re.I,
)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?;:])\s+")
OWNER_REF = re.compile(r"(?P<doc>Plans/[\w./-]+\.md)#(?P<unit>[A-Z][A-Z0-9]{1,7}-\d{1,5})")
STOP_TERMS = frozenset(
    {"the", "and", "not", "for", "with", "from", "this", "that", "must", "never", "only", "plan", "plans", "unit",
     "units", "text", "owner", "card", "cards", "closed", "required", "schema", "contract", "contracts", "field",
     "fields", "data", "value", "values", "list", "lists", "true", "false", "null", "string", "object"}
)

_CACHE: dict[str, Any] = {}


def normalize(text: str) -> str:
    for character, replacement in SPECIAL_CHARACTERS.items():
        text = text.replace(character, replacement)
    text = READER_LABEL.sub(" ", text)
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip()


def clean_thing(value: str) -> str:
    return value.strip().strip("`").strip().strip(".,;:()[]<>\"'").strip()


def precise_terms(text: str) -> list[str]:
    found: list[str] = []
    for pattern in (PLAN_PATH, COMMAND, EVENT, UNIT_ID):
        for match in pattern.finditer(text):
            found.append(match.group(0) if match.lastindex is None else match.group(match.lastindex))
    return found


def skeleton_terms(value: Any, depth: int = 0) -> list[str]:
    found: list[str] = []
    if depth > 5:
        return found
    if isinstance(value, str):
        cleaned = clean_thing(value)
        if 3 <= len(cleaned) <= 120 and not cleaned.startswith("__fill__") and " " not in cleaned:
            found.append(cleaned)
        found.extend(precise_terms(value))
    elif isinstance(value, dict):
        for item in value.values():
            found.extend(skeleton_terms(item, depth + 1))
    elif isinstance(value, (list, tuple)):
        for item in value:
            found.extend(skeleton_terms(item, depth + 1))
    return found


def title_tokens(text: str) -> frozenset[str]:
    tokens = {token.lower() for token in re.findall(r"[A-Za-z][A-Za-z0-9_]+", text) if len(token) > 2}
    return frozenset(tokens - STOP_TERMS)


def token_overlap(left: frozenset[str], right: frozenset[str]) -> float:
    if not left or not right:
        return 0.0
    shared = left & right
    return len(shared) / min(len(left), len(right))


class Block:
    __slots__ = ("kind", "start", "end", "lines")

    def __init__(self, kind: str, start: int, end: int, lines: list[str]) -> None:
        self.kind = kind
        self.start = start
        self.end = end
        self.lines = lines

    @property
    def text(self) -> str:
        return "\n".join(self.lines).strip("\n")

    @property
    def size(self) -> int:
        return len(self.text.encode("utf-8"))


class Doc:
    def __init__(self, path: str, lines: list[str]) -> None:
        self.path = path
        self.lines = lines
        self.headings: list[tuple[int, int, str]] = []
        for number, line in enumerate(lines, 1):
            match = HEADING.match(line)
            if match:
                self.headings.append((number, len(match.group(1)), match.group(2).strip()))
        self.owner_at: list[str | None] = [None] * (len(lines) + 3)
        self.spans: dict[str, tuple[int, int]] = {}
        self.full_text = "\n".join(lines)
        self.line_starts = [0]
        for line in lines:
            self.line_starts.append(self.line_starts[-1] + len(line) + 1)

    def lines_containing(self, needle: str) -> list[int]:
        found: list[int] = []
        position = self.full_text.find(needle)
        while position >= 0:
            found.append(bisect.bisect_right(self.line_starts, position))
            position = self.full_text.find(needle, position + len(needle))
            if len(found) >= 6:
                break
        return found

    def heading_top(self, number: int) -> int:
        top = number
        cursor = number - 1
        while cursor >= 1 and (not self.lines[cursor - 1].strip() or ANCHOR_ONLY.match(self.lines[cursor - 1])):
            if self.lines[cursor - 1].strip():
                top = cursor
            cursor -= 1
        return top

    def section_end(self, heading_line: int, level: int) -> int:
        for number, depth, _title in self.headings:
            if number > heading_line and depth <= level:
                return self.heading_top(number) - 1
        return len(self.lines)

    def enclosing_heading(self, number: int) -> tuple[int, int, str] | None:
        found = None
        for line, depth, title in self.headings:
            if line > number:
                break
            found = (line, depth, title)
        return found

    def heading_path(self, number: int) -> list[str]:
        path: list[tuple[int, str]] = []
        for line, depth, title in self.headings:
            if line > number:
                break
            path = [entry for entry in path if entry[0] < depth] + [(depth, title)]
        return [title for _depth, title in path]

    def text(self, start: int, end: int) -> str:
        start = max(1, start)
        end = min(len(self.lines), end)
        if end < start:
            return ""
        return "\n".join(self.lines[start - 1:end])


class Unit:
    __slots__ = (
        "unit_id",
        "path",
        "heading_line",
        "line",
        "level",
        "unit_type",
        "owner_doc",
        "heading",
        "canonical_text",
        "tokens",
        "depends_on",
        "heading_tokens",
        "acceptance",
        "negatives",
    )

    def __init__(self, record: dict[str, Any]) -> None:
        location = record.get("source_location") or {}
        self.unit_id = record["plan_unit_id"]
        self.path = location.get("path")
        self.heading_line = location.get("heading_line")
        self.line = location.get("line")
        self.level = location.get("heading_level") or 3
        self.unit_type = record.get("unit_type")
        self.owner_doc = record.get("owner_doc")
        self.heading = location.get("heading") or ""
        self.canonical_text = record.get("canonical_text") or ""
        self.tokens = [token for token in (record.get("preserved_exact_tokens") or []) if isinstance(token, str)]
        self.depends_on = [dep for dep in (record.get("depends_on") or []) if isinstance(dep, str)]
        self.heading_tokens = title_tokens(self.heading)
        self.acceptance = [item for item in (record.get("acceptance_criteria") or []) if isinstance(item, str)]
        self.negatives = [item for item in (record.get("negative_constraints") or []) if isinstance(item, str)]


class Region:
    __slots__ = ("kind", "path", "start", "end", "unit_id", "heading", "mapping")

    def __init__(self, kind: str, path: str, start: int, end: int, unit_id: str, heading: str,
                 mapping: dict[int, str] | None = None) -> None:
        self.kind = kind
        self.path = path
        self.start = start
        self.end = end
        self.unit_id = unit_id
        self.heading = heading
        self.mapping = mapping or {}

    def key(self) -> tuple[str, int, int]:
        return (self.path, self.start, self.end)


class Index:
    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.units: dict[str, Unit] = {}
        self.by_doc: dict[str, list[str]] = collections.defaultdict(list)
        self._docs: dict[str, Doc | None] = {}
        self.families: dict[str, dict[str, Any]] = {}
        self.heading_terms: dict[str, list[str]] = collections.defaultdict(list)
        self._section_cache: dict[tuple[str, int, int], int] = {}
        self._members_cache: dict[tuple[str, int, int], list[str]] = {}
        self._occurrence_cache: dict[tuple[str, int], list[tuple[str, Region]]] = {}
        self._region_cache: dict[tuple[str, int, int], list[Region]] = collections.OrderedDict()
        self._owner_cache: dict[tuple[str, int], tuple[str | None, str]] = {}
        self.canonical_terms: dict[str, list[str]] = collections.defaultdict(list)
        self.norm_docs: dict[str, str] = {}
        self.loaded = False
        self.order: dict[str, int] = {}

    def load(self) -> "Index":
        if self.loaded:
            return self
        with (self.root / "Plans/.plan_index/plan_units.jsonl").open(encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                unit = Unit(json.loads(line))
                self.units[unit.unit_id] = unit
                if unit.path and unit.heading_line:
                    self.by_doc[unit.path].append(unit.unit_id)
        for path, ids in self.by_doc.items():
            ids.sort(key=lambda unit_id: (self.units[unit_id].heading_line, self.units[unit_id].line or 0))
        ordered = sorted(self.units.values(), key=lambda unit: (unit.owner_doc or "", unit.line or 0))
        self.order = {unit.unit_id: position for position, unit in enumerate(ordered)}
        self._load_families()
        self._load_terms()
        self.loaded = True
        return self

    def _load_families(self) -> None:
        path = self.root / "Plans/event_family_registry.json"
        if not path.exists():
            return
        try:
            registry = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            return
        for family in registry.get("families") or []:
            event_type = family.get("event_type")
            if not event_type:
                continue
            owners: list[str] = []
            for field in ("semantic_owner_doc", "payload_owner_doc"):
                match = OWNER_REF.search(family.get(field) or "")
                if match and match.group("unit") in self.units:
                    owners.append(match.group("unit"))
            self.families[event_type] = {
                "owners": list(dict.fromkeys(owners)),
                "schema": (family.get("payload_schema_ref") or {}).get("path"),
            }

    def _load_terms(self) -> None:
        for unit in self.units.values():
            for term in precise_terms(unit.heading) + [clean_thing(t) for t in unit.tokens]:
                if len(term) >= 3 and term.lower() not in STOP_TERMS:
                    self.heading_terms[term].append(unit.unit_id)
            for term in precise_terms(unit.canonical_text):
                if len(term) >= 3 and term.lower() not in STOP_TERMS:
                    self.canonical_terms[term].append(unit.unit_id)

    def doc(self, path: str) -> Doc | None:
        if path in self._docs:
            return self._docs[path]
        source = self.root / path
        doc = None
        if source.exists():
            doc = Doc(path, source.read_text(encoding="utf-8").split("\n"))
        self._docs[path] = doc
        return doc

    def spans(self, path: str) -> dict[str, tuple[int, int]]:
        doc = self.doc(path)
        if doc is None:
            return {}
        if doc.spans:
            return doc.spans
        groups: dict[tuple[int, int], list[tuple[int, str]]] = collections.defaultdict(list)
        levels = {line: depth for line, depth, _title in doc.headings}
        for unit_id in self.by_doc.get(path, []):
            unit = self.units[unit_id]
            level = levels.get(unit.heading_line, unit.level)
            groups[(unit.heading_line, level)].append((unit.heading_line, unit_id))
        spans: dict[str, tuple[int, int]] = {}
        for (heading_line, level), members in groups.items():
            end = doc.section_end(heading_line, level)
            for start, unit_id in sorted(members):
                spans[unit_id] = (start, max(start, end))
        for unit_id, (start, stop) in sorted(spans.items(), key=lambda item: item[1][1] - item[1][0], reverse=True):
            for number in range(start, min(stop + 1, len(doc.owner_at))):
                doc.owner_at[number] = unit_id
        doc.spans = spans
        return spans

    def unit_of_line(self, path: str, number: int) -> str | None:
        doc = self.doc(path)
        if doc is None:
            return None
        self.spans(path)
        if 0 < number < len(doc.owner_at):
            return doc.owner_at[number]
        return None

    def section_owner(self, path: str, number: int) -> tuple[str | None, tuple[int, int, str] | None, str]:
        doc = self.doc(path)
        if doc is None:
            return None, None, ""
        self.spans(path)
        for candidate in (number, number - 1, number + 1):
            if 0 < candidate < len(doc.owner_at) and doc.owner_at[candidate]:
                return doc.owner_at[candidate], doc.enclosing_heading(candidate), "unit"
        heading = doc.enclosing_heading(number)
        if heading is None:
            return None, None, ""
        heading_line, depth, title = heading
        cache_key = (path, heading_line)
        cached = self._owner_cache.get(cache_key)
        if cached is not None:
            return cached[0], heading, cached[1]
        stop = self.section_end(path, heading_line, depth)
        inside = self.members_of_section(path, heading_line, stop)
        if inside:
            self._owner_cache[cache_key] = (inside[0], "prose")
            return inside[0], heading, "prose"
        title_set = title_tokens(title)
        path_headings = doc.heading_path(heading_line)
        parent_set = title_tokens(path_headings[-2]) if len(path_headings) > 1 else frozenset()
        best: tuple[float, int, str] | None = None
        for unit_id in self.by_doc.get(path, []):
            unit = self.units[unit_id]
            if not unit.heading_tokens:
                continue
            score = token_overlap(title_set, unit.heading_tokens)
            if parent_set:
                score = max(score, token_overlap(parent_set, unit.heading_tokens) * 0.9)
            if score < 0.6:
                continue
            distance = abs((unit.heading_line or 0) - heading_line)
            key = (score, -distance, unit_id)
            if best is None or key > best:
                best = key
        if best is not None:
            self._owner_cache[cache_key] = (best[2], "prose")
            return best[2], heading, "prose"
        following = [unit_id for unit_id in self.by_doc.get(path, []) if (self.units[unit_id].heading_line or 0) > stop]
        owner = following[0] if following else (self.by_doc.get(path) or [None])[-1]
        self._owner_cache[cache_key] = (owner, "prose")
        return owner, heading, "prose"

    def heading_level(self, path: str, heading_line: int, fallback: int) -> int:
        doc = self.doc(path)
        if doc is None:
            return fallback
        for line, depth, _title in doc.headings:
            if line == heading_line:
                return depth
            if line > heading_line:
                break
        return fallback

    def parent_heading(self, path: str, heading_line: int, level: int) -> tuple[int, int, str] | None:
        doc = self.doc(path)
        if doc is None:
            return None
        found = None
        for line, depth, title in doc.headings:
            if line >= heading_line:
                break
            if depth < level:
                found = (line, depth, title)
        return found

    def units_in_section(self, path: str, heading_line: int, stop: int) -> list[str]:
        return [unit_id for unit_id in self.by_doc.get(path, [])
                if heading_line < (self.units[unit_id].heading_line or 0) <= stop]

    def section_end(self, path: str, heading_line: int, level: int) -> int:
        key = (path, heading_line, level)
        if key not in self._section_cache:
            doc = self.doc(path)
            self._section_cache[key] = doc.section_end(heading_line, level) if doc else 0
        return self._section_cache[key]

    def members_of_section(self, path: str, heading_line: int, stop: int) -> list[str]:
        key = (path, heading_line, stop)
        if key not in self._members_cache:
            self._members_cache[key] = [unit_id for unit_id in self.by_doc.get(path, [])
                                        if heading_line < (self.units[unit_id].heading_line or 0) <= stop]
        return self._members_cache[key]

    def sharing_units(self, unit_id: str, path: str) -> list[Unit]:
        span = self.spans(path).get(unit_id)
        if not span:
            return []
        found: list[Unit] = []
        for other_id in self.by_doc.get(path, []):
            if other_id == unit_id:
                continue
            if self.spans(path).get(other_id) == span:
                found.append(self.units[other_id])
        return found

    def regions_for(self, unit_id: str, path: str) -> list[Region]:
        unit = self.units[unit_id]
        doc = self.doc(path)
        if doc is None:
            return []
        cached = self._region_cache.get((unit_id, path, 0))
        if cached is not None:
            return cached
        spans = self.spans(path)
        regions: list[Region] = []
        span = spans.get(unit_id)
        if span:
            regions.append(Region("unit", path, span[0], span[1], unit_id, unit.heading))
        heading = unit.heading_line or (span[0] if span else 1)
        level = self.heading_level(path, heading, unit.level)
        parent = self.parent_heading(path, heading, level)
        if parent:
            parent_line, parent_level, _parent_title = parent
            stop = self.section_end(path, parent_line, parent_level)
            members = self.members_of_section(path, parent_line, stop)
            if members and members[0] == unit_id:
                prose_end = heading - 1
                if prose_end - parent_line >= 1:
                    regions.append(Region("intro", path, parent_line + 1, prose_end, unit_id, parent[2]))
        self._region_cache[(unit_id, path, 0)] = regions
        return regions

    def occurrence_regions(self, path: str, number: int) -> list[tuple[str, Region]]:
        cached = self._occurrence_cache.get((path, number))
        if cached is not None:
            return cached
        result = self._occurrence_regions(path, number)
        self._occurrence_cache[(path, number)] = result
        return result

    def _occurrence_regions(self, path: str, number: int) -> list[tuple[str, Region]]:
        doc = self.doc(path)
        if doc is None:
            return []
        self.spans(path)
        found: list[tuple[str, Region]] = []
        owner = doc.owner_at[number] if 0 < number < len(doc.owner_at) else None
        if owner:
            span = self.spans(path).get(owner)
            if span:
                found.append((owner, Region("unit", path, span[0], span[1], owner, self.units[owner].heading)))
                level = self.heading_level(path, span[0], self.units[owner].level)
                parent = self.parent_heading(path, span[0], level)
                if parent:
                    parent_line, parent_level, parent_title = parent
                    stop = doc.section_end(parent_line, parent_level)
                    members = self.units_in_section(path, parent_line, stop)
                    if members and members[0] == owner and span[0] - 1 - parent_line >= 1:
                        found.append((owner, Region("intro", path, parent_line + 1, span[0] - 1, owner,
                                                    parent_title)))
            return found
        heading = doc.enclosing_heading(number)
        if heading is None:
            return []
        heading_line, depth, title = heading
        stop = self.section_end(path, heading_line, depth)
        members = self.members_of_section(path, heading_line, stop)
        if members:
            owner = members[0]
            prose_end = (self.units[owner].heading_line or stop) - 1
            if prose_end - heading_line >= 1:
                found.append((owner, Region("intro", path, heading_line + 1, prose_end, owner, title)))
            return found
        owner, _heading, _kind = self.section_owner(path, number)
        if owner is None:
            return []
        found.append((owner, Region("prose", path, heading_line + 1, stop, owner, title)))
        return found


def defined_window(text: str, position: int, length: int) -> bool:
    start = max(0, text.rfind(".", 0, position) + 1)
    end_limit = text.find(".", position + length)
    end = len(text) if end_limit < 0 else min(len(text), end_limit + 1)
    return bool(DEFINE_TEXT.search(text[start:end]))


def blocks_of(doc: Doc, start: int, end: int) -> list[Block]:
    blocks: list[Block] = []
    number = start
    while number <= end:
        line = doc.lines[number - 1]
        stripped = line.strip()
        if FENCE.match(line):
            number += 1
            while number <= end and not FENCE.match(doc.lines[number - 1]):
                number += 1
            number += 1
            continue
        if not stripped or ANCHOR_ONLY.match(line) or CONTRACT_REF.match(line):
            number += 1
            continue
        if HEADING.match(line):
            blocks.append(Block("heading", number, number, [line.rstrip()]))
            number += 1
            continue
        if stripped.startswith("|"):
            first = number
            while number <= end and doc.lines[number - 1].strip().startswith("|"):
                row = doc.lines[number - 1].rstrip()
                if not TABLE_RULE.match(row.strip()):
                    kind = "table_head" if number in (first, first + 1) else "row"
                    blocks.append(Block(kind, number, number, [row]))
                number += 1
            continue
        if LIST_START.match(stripped):
            first = number
            while number <= end:
                current = doc.lines[number - 1]
                current_stripped = current.strip()
                if not current_stripped:
                    break
                if LIST_START.match(current_stripped):
                    blocks.append(Block("list", number, number, [current.rstrip()]))
                elif blocks and not HEADING.match(current) and not current_stripped.startswith("|"):
                    last = blocks[-1]
                    if last.kind == "list" and blocks_of.__name__:
                        last.lines.append(current.rstrip())
                        last.end = number
                else:
                    break
                number += 1
            continue
        paragraph: list[str] = []
        first = number
        while number <= end:
            current = doc.lines[number - 1]
            current_stripped = current.strip()
            if (not current_stripped or HEADING.match(current) or LIST_START.match(current_stripped)
                    or current_stripped.startswith("|") or ANCHOR_ONLY.match(current)):
                break
            paragraph.append(current.rstrip())
            number += 1
        if paragraph:
            blocks.append(Block("para", first, max(first, number - 1), paragraph))
        else:
            number += 1
    return blocks


def missing_sentences(lines: list[str], packet_norm: str) -> list[str]:
    kept: list[str] = []
    for line in lines:
        for sentence in SENTENCE_SPLIT.split(line.strip()):
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
            probe = normalize(sentence)
            if len(probe) >= 40 and probe in packet_norm:
                continue
            kept.append(sentence)
    return kept


def unit_metadata(unit: Unit, packet_norm: str, cap_bytes: int) -> str:
    groups = [
        ("canonical text", [unit.canonical_text] if unit.canonical_text else []),
        ("acceptance criteria", unit.acceptance),
        ("negative constraints", unit.negatives),
    ]
    parts: list[str] = []
    used = 0
    for label, lines in groups:
        sentences = missing_sentences(lines, packet_norm)
        if not sentences:
            continue
        block = f"{label}: " + " ".join(sentences)
        size = len(block.encode("utf-8"))
        if used + size > cap_bytes:
            continue
        parts.append(block)
        used += size
    return "\n\n".join(parts)


def block_present(block: Block, packet_norm: str) -> bool:
    body = normalize(block.text)
    if len(body) < 60:
        return False
    if body in packet_norm:
        return True
    return body[:150] in packet_norm


def select_body(doc: Doc, region: Region, things: set[str], cap_bytes: int,
                packet_norm: str = "") -> tuple[str, list[int]]:
    blocks = blocks_of(doc, region.start, region.end)
    if packet_norm:
        blocks = [block for block in blocks if not block_present(block, packet_norm)]
    scored: list[tuple[int, int, Block]] = []
    for position, block in enumerate(blocks):
        block_text = block.text
        hits = sum(1 for thing in things if thing in block_text)
        cue = 2 if RULE_TEXT.search(block_text) else 0
        score = hits * 3 + cue
        if block.kind in ("heading", "table_head"):
            score = 0 if hits == 0 else 1
        scored.append((score, position, block))
    chosen: set[int] = set()
    used = 0
    for score, _position, block in sorted(scored, key=lambda row: (-row[0], row[1])):
        if score <= 0 or block.size <= 0:
            continue
        if used + block.size + 1 > cap_bytes:
            continue
        chosen.add(id(block))
        used += block.size + 1
    for _score, _position, block in sorted(scored, key=lambda row: row[1]):
        if id(block) in chosen:
            continue
        if used + block.size + 1 > cap_bytes:
            continue
        chosen.add(id(block))
        used += block.size + 1
    keep = [block for block in blocks if id(block) in chosen]
    parts: list[str] = []
    numbers: list[int] = []
    previous_end = None
    for block in keep:
        separator = "\n" if previous_end is not None and block.start == previous_end + 1 else "\n\n"
        parts.append(separator + block.text)
        numbers.extend(range(block.start, block.end + 1))
        previous_end = block.end
    body = "".join(parts).strip()
    return body, numbers


def packet_things(index: Index, skeleton: dict[str, Any], packet_text: str) -> dict[str, int]:
    collected: dict[str, int] = {}

    def accept(thing: str, tier: int) -> None:
        if len(thing) < 3 or " " in thing:
            return
        if not re.search(r"[_./\-]|\d", thing):
            return
        if thing.endswith((".md", ".json", ".jsonl", ".py", ".yaml", ".yml", ".toml")) and not PLAN_PATH.fullmatch(thing):
            if not FILE_NAME.fullmatch(thing) or len(thing.split("/")[-1]) < 8:
                return
        if EVENT.fullmatch(thing) and thing not in index.families and thing not in index.heading_terms:
            return
        if PLAN_PATH.fullmatch(thing) and not (index.root / thing).exists():
            return
        if UNIT_ID.fullmatch(thing) and thing not in index.units:
            return
        if UNIT_ID.fullmatch(thing) and tier < 2:
            tier = 2
        collected[thing] = min(collected.get(thing, 9), tier)

    for token in skeleton.get("exact_tokens") or []:
        if isinstance(token, str):
            accept(clean_thing(token), 0)
    for term in skeleton_terms(skeleton):
        accept(clean_thing(term), 1)
    for term in precise_terms(packet_text):
        accept(clean_thing(term), 1)
    for match in BACKTICK.finditer(packet_text):
        accept(clean_thing(match.group(1)), 1)
    for match in FILE_NAME.finditer(packet_text):
        accept(clean_thing(match.group(0)), 1)
    return collected


def focus_docs(index: Index, skeleton: dict[str, Any], packet_text: str) -> list[str]:
    paths: list[str] = []
    for match in PLAN_PATH.finditer(packet_text):
        candidate = match.group(0)
        if candidate.endswith(".md") and candidate in index.by_doc:
            paths.append(candidate)
    for key in ("source_plan_unit_ids", "source_acceptance_unit_ids"):
        for unit_id in (skeleton.get("request") or {}).get(key) or []:
            unit = index.units.get(unit_id)
            if unit and unit.owner_doc:
                paths.append(unit.owner_doc)
    for part in skeleton.get("unit_parts") or []:
        unit = index.units.get(part.get("plan_unit_id") or "")
        if unit and unit.owner_doc:
            paths.append(unit.owner_doc)
    return list(dict.fromkeys(paths))


def located_regions(index: Index, thing: str, docs: list[str]) -> list[tuple[int, str, Region, bool]]:
    found: list[tuple[int, str, Region, bool]] = []
    families = index.families.get(thing)
    if families:
        for owner in families["owners"]:
            unit = index.units.get(owner)
            if unit and unit.path:
                for region in index.regions_for(owner, unit.path):
                    found.append((1, owner, region, False))
    for owner in index.heading_terms.get(thing, []):
        unit = index.units.get(owner)
        if unit and unit.path:
            for region in index.regions_for(owner, unit.path):
                found.append((2, owner, region, False))
    for owner in index.canonical_terms.get(thing, []):
        unit = index.units.get(owner)
        if not unit or not unit.path:
            continue
        position = unit.canonical_text.find(thing)
        if position < 0 or not defined_window(unit.canonical_text, position, len(thing)):
            continue
        for region in index.regions_for(owner, unit.path):
            found.append((3, owner, region, False))
    for path in docs:
        doc = index.doc(path)
        if doc is None:
            continue
        used = 0
        for number in doc.lines_containing(thing):
            line = doc.lines[number - 1] if number - 1 < len(doc.lines) else ""
            if not defined_window(line, line.find(thing), len(thing)):
                continue
            for owner, region in index.occurrence_regions(path, number):
                found.append((3, owner, region, True))
                used += 1
            if used >= 3:
                break
    return found


def build_cards(
    root: Path,
    skeleton: dict[str, Any],
    packet_text: str,
    *,
    budget_bytes: int = 45000,
    card_bytes: int = 2400,
    max_cards: int = 30,
    max_per_doc: int = 3,
    index: Index | None = None,
) -> dict[str, Any]:
    started = time.time()
    idx = index if index is not None else get_cached_index(Path(root))
    idx.load()
    packet_norm = normalize(packet_text)
    packet_size = len(packet_text.encode("utf-8"))
    budget = max(0, min(budget_bytes, 240000 - packet_size))
    thing_tiers = packet_things(idx, skeleton, packet_text)
    carried = {match.group(1) for match in re.finditer(r"^### ([A-Z][A-Z0-9]*-\d+) \(", packet_text, re.M)}
    things = {thing for thing in thing_tiers if thing not in carried}
    docs = focus_docs(idx, skeleton, packet_text)
    printed_docs = {match.group(0) for match in PLAN_PATH.finditer(packet_text)}
    carried_docs = {idx.units[unit_id].owner_doc for unit_id in carried if unit_id in idx.units}
    groups: dict[tuple[str, int, int], dict[str, Any]] = {}
    unresolved: list[str] = []
    region_texts: dict[tuple[str, int, int], str] = {}
    for thing in sorted(things):
        located = located_regions(idx, thing, docs)
        if not located:
            unresolved.append(thing)
            continue
        if not located:
            unresolved.append(thing)
            continue
        located = sorted(located, key=lambda row: (0 if row[2].path in carried_docs else
                                                   1 if row[2].path in printed_docs else 2, row[0]))
        keep_owners: list[str] = []
        trimmed: list[tuple[int, str, Region, bool]] = []
        for row in located:
            if row[1] not in keep_owners:
                if len(keep_owners) >= 4:
                    continue
                keep_owners.append(row[1])
            trimmed.append(row)
        located = trimmed
        for rank, owner, region, confirmed in located:
            key = region.key()
            if key not in region_texts:
                source = idx.doc(region.path)
                region_texts[key] = source.text(region.start, region.end) if source else ""
            if confirmed and thing not in region_texts[key]:
                continue
            entry = groups.get(key)
            if entry is None:
                entry = {"region": region, "unit_id": owner, "rank": rank, "tier": thing_tiers[thing],
                         "things": []}
                groups[key] = entry
            entry["rank"] = min(entry["rank"], rank)
            entry["tier"] = min(entry["tier"], thing_tiers[thing])
            if thing not in entry["things"]:
                entry["things"].append(thing)
    candidates: list[tuple[tuple[int, int, int, int, int, int, int, int], dict[str, Any]]] = []
    for entry in groups.values():
        region: Region = entry["region"]
        doc = idx.doc(region.path)
        if doc is None:
            continue
        body = doc.text(region.start, region.end)
        if len(body.strip()) < 80:
            continue
        if region.kind != "unit" and entry["rank"] > 2:
            continue
        kind_rank = {"unit": 0, "intro": 1, "prose": 2}[region.kind]
        known = 1 if entry["unit_id"] in carried else 0
        if region.path in carried_docs:
            printed_doc = 0
        elif region.path in printed_docs:
            printed_doc = 1
        else:
            printed_doc = 2
        confirmed = 0 if any(thing in doc.text(region.start, region.end) for thing in entry["things"]) else 1
        key = (known, entry["tier"], printed_doc, confirmed, entry["rank"], kind_rank,
               -len(entry["things"]), idx.order.get(entry["unit_id"], 0))
        candidates.append((key, entry))
    candidates.sort(key=lambda row: row[0])
    cards: list[dict[str, Any]] = []
    used = 0
    seen: set[tuple[str, int, int]] = set()
    per_doc: dict[str, int] = collections.Counter()
    for _key, entry in candidates:
        if len(cards) >= max_cards:
            break
        region: Region = entry["region"]
        if region.key() in seen:
            continue
        if per_doc[region.path] >= max_per_doc:
            continue
        doc = idx.doc(region.path)
        if doc is None:
            continue
        unit = idx.units[entry["unit_id"]]
        body, numbers = select_body(doc, region, set(entry["things"]), card_bytes, packet_norm)
        metadata = unit_metadata(unit, packet_norm, max(600, int(card_bytes * 0.6)))
        for sibling in idx.sharing_units(entry["unit_id"], region.path):
            if len(metadata.encode("utf-8")) >= card_bytes:
                break
            extra = unit_metadata(sibling, packet_norm, max(400, card_bytes - len(metadata.encode("utf-8"))))
            if extra:
                metadata = (metadata + "\n\n" + f"({sibling.unit_id}) {extra}").strip()
        if metadata:
            body = (body + "\n\n" + metadata).strip() if body else metadata
        if not body or not numbers:
            continue
        block_count = sum(1 for block in blocks_of(doc, region.start, region.end)
                          if block.kind not in ("heading", "table_head"))
        if block_count == 0 and region.kind == "unit":
            continue
        kind_label = {
            "unit": "unit text",
            "intro": "owner prose that the section heading puts under this unit",
            "prose": "owner prose under the section heading, owned by the next unit",
        }[region.kind]
        reason = "owner of " + ", ".join(f"`{thing}`" for thing in entry["things"][:4])
        header = (
            f"### Owner card: {unit.unit_id} — {kind_label}\n"
            f"Source: {region.path} lines {numbers[0]}-{numbers[-1]}; heading: {region.heading or unit.heading}\n"
            f"Reason: {reason}. The 0.14.0 packet does not carry this text; the unit metadata below comes from the "
            f"unit's own YAML in the plan.\n"
        )
        text = header + "\n" + body
        size = len(text.encode("utf-8"))
        if used + size > budget and cards:
            continue
        cards.append(
            {
                "unit_id": unit.unit_id,
                "region": region.kind,
                "text": text,
                "path": region.path,
                "line_start": numbers[0],
                "line_end": numbers[-1],
                "reason": reason,
                "bytes": size,
                "things": entry["things"][:8],
                "rank": entry["rank"],
            }
        )
        seen.add(region.key())
        per_doc[region.path] += 1
        used += size
    return {
        "cards": cards,
        "bytes": used,
        "packet_bytes": packet_size,
        "budget_bytes": budget,
        "seconds": round(time.time() - started, 3),
        "things": len(things),
        "owners": len({card["unit_id"] for card in cards}),
        "unresolved": unresolved[:20],
        "unresolved_count": len(unresolved),
    }


def get_cached_index(root: Path) -> Index:
    key = str(Path(root).resolve())
    cached = _CACHE.get(key)
    if isinstance(cached, Index):
        return cached
    index = Index(Path(root))
    _CACHE[key] = index
    return index


def render_cards(result: dict[str, Any]) -> str:
    if not result["cards"]:
        return ""
    parts = [
        "## Owner cards: the plan units that own what this packet prints",
        "",
        "Each card is the binding text of one owner unit, taken from the plan itself. Read them as rules that bind this "
        "WorkNode even where no carried unit cites them.",
        "",
    ]
    for card in result["cards"]:
        parts.append(card["text"].rstrip())
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("--root", required=True, help="plans checkout to read")
    parser.add_argument("--skeleton", required=True, help="WorkNode skeleton json")
    parser.add_argument("--packet", required=True, help="WorkNode context packet markdown")
    parser.add_argument("--budget", type=int, default=45000, help="bytes of cards to allow")
    parser.add_argument("--card-bytes", type=int, default=2400, help="bytes of one card")
    parser.add_argument("--json", action="store_true", help="print the cards as json records")
    parser.add_argument("--measure", action="store_true", help="print bytes and seconds to stderr")
    args = parser.parse_args(list(argv) if argv is not None else None)
    skeleton = json.loads(Path(args.skeleton).read_text(encoding="utf-8"))
    packet_text = Path(args.packet).read_text(encoding="utf-8")
    result = build_cards(Path(args.root), skeleton, packet_text, budget_bytes=args.budget,
                         card_bytes=args.card_bytes)
    if args.json:
        sys.stdout.write(json.dumps(result, indent=2) + "\n")
    else:
        sys.stdout.write(render_cards(result))
    if args.measure:
        sys.stderr.write(
            f"cards={len(result['cards'])} bytes={result['bytes']} packet_bytes={result['packet_bytes']} "
            f"seconds={result['seconds']} unresolved={result['unresolved_count']}\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
