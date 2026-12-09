#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

DESCRIPTION = (
    "Print the fixture-file cards a WorkNode packet is missing: for every fixture or golden file that the "
    "WorkNode's units, its surfaces, its helper-unit index rows or the packet itself name, the exact rows its "
    "acceptance units and carried units point at, with each row's codes, byte lengths, hashes and expected "
    "outputs copied from the source, the row's path and line span, why it was added and its byte size. Rows the "
    "packet already prints are left out, rows past the byte budget and rows of a large or binary fixture are "
    "counted rather than printed, and a large or binary fixture gets one summary line with its size and sha256."
)

FIXTURE_SUFFIXES = (".json", ".jsonl", ".csv")
PATH_TOKEN = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./\-]*\.(?:json|jsonl|csv)")
UNIT_SUFFIX = re.compile(r"-A\d+$")
ROW_FIELDS = (
    "id",
    "case_id",
    "name",
    "key",
    "length",
    "byte_length",
    "segment_length",
    "container_length",
    "expected_class",
    "class",
    "expected_code",
    "code",
    "expected_error",
    "expected_watermark",
    "expected_issued_groups",
    "expected_truncate_to",
    "expected_receipt_count",
    "commit_frame_sha256",
    "segment_sha256",
    "decompressed_sha256",
    "group_digest",
    "sha256",
)
ROW_ID_FIELDS = ("id", "case_id", "name", "key", "case")
PIN_FIELDS = ("schema_id", "fixture_only", "segment_generation")
PIN_HASH_SUFFIX = "_sha256"
PIN_LIMIT = 8
MAX_NAMED_ENTRIES = 12
MAX_LINE_CHARS = 300
DEFAULT_BUDGET_BYTES = 6000
DEFAULT_FILE_BUDGET_BYTES = 6000
LARGE_FILE_BYTES = 4 * 1024 * 1024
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
FULL_ROW_BYTES = 262144


def normalize(text):
    substituted = "".join(SPECIAL_CHARACTERS.get(character, character) for character in text)
    return " ".join(substituted.split())


def is_fixture_name(name):
    lowered = Path(name).name.lower()
    if not lowered.endswith(FIXTURE_SUFFIXES):
        return False
    return "fixture" in lowered or "golden" in lowered


def sha256_of(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def plan_unit_ids(skeleton):
    request = skeleton.get("request") or {}
    ids = []
    for value in request.get("source_plan_unit_ids") or []:
        if isinstance(value, str):
            ids.append(value)
    for part in skeleton.get("unit_parts") or []:
        if isinstance(part, dict) and isinstance(part.get("plan_unit_id"), str):
            ids.append(part["plan_unit_id"])
    for value in request.get("source_acceptance_unit_ids") or []:
        if isinstance(value, str):
            ids.append(UNIT_SUFFIX.sub("", value))
    ordered = []
    for value in ids:
        if value and value not in ordered:
            ordered.append(value)
    return ordered


def unit_surface_paths(plans_root, unit_ids):
    root = Path(plans_root)
    candidates = (root / "Plans" / ".plan_index" / "plan_units.jsonl", root / ".plan_index" / "plan_units.jsonl")
    index = next((path for path in candidates if path.is_file()), None)
    references = {}
    wanted = [unit for unit in unit_ids if unit]
    if index is None or not wanted:
        return references
    pattern = re.compile(rb'"plan_unit_id": "(' + b"|".join(re.escape(unit.encode()) for unit in wanted) + rb')"')
    remaining = set(wanted)
    with index.open("rb") as handle:
        for raw in handle:
            if b"plan_unit_id" not in raw:
                continue
            match = pattern.search(raw)
            if not match:
                continue
            unit = match.group(1).decode()
            if unit not in remaining:
                continue
            try:
                row = json.loads(raw)
            except ValueError:
                continue
            paths = []
            for field in ("validation_surfaces", "implementation_surfaces", "read_set"):
                values = row.get(field)
                if not isinstance(values, list):
                    continue
                for value in values:
                    if not isinstance(value, str):
                        continue
                    for token in PATH_TOKEN.findall(value):
                        if token not in paths:
                            paths.append(token)
            references[unit] = paths
            remaining.discard(unit)
            if not remaining:
                break
    return references


def named_paths(plans_root, skeleton, packet_text, unit_index):
    root = Path(plans_root)
    request = skeleton.get("request") or {}
    found = {}

    def add(relative, label):
        cleaned = relative.replace("\\", "/").strip()
        if not is_fixture_name(cleaned):
            return
        path = root / cleaned
        if not path.is_file():
            return
        labels = found.setdefault(cleaned, [])
        if label not in labels:
            labels.append(label)

    for field in ("read_set", "implementation_surfaces"):
        for item in request.get(field) or []:
            if isinstance(item, str):
                add(item, "request." + field)
    for token in PATH_TOKEN.findall(packet_text):
        add(token, "the packet")
    for unit, paths in sorted((unit_index or {}).items()):
        for relative in paths:
            add(relative, "unit " + unit + " surfaces")
    return found


def value_line(lines, key, value, start, end):
    needle = json.dumps(value, ensure_ascii=False)
    prefix = '"' + key + '":'
    for index in range(start, end):
        stripped = lines[index].strip()
        if not stripped.startswith(prefix):
            continue
        if needle not in stripped[len(prefix):]:
            continue
        if len(stripped) > MAX_LINE_CHARS:
            return index, stripped[:MAX_LINE_CHARS] + " \u2026"
        return index, stripped
    return None, None


def collect_rows(value, path):
    rows = []
    if isinstance(value, list):
        for index, item in enumerate(value):
            child = path + "[" + str(index) + "]"
            if isinstance(item, dict):
                rows.append((child, item, None))
            else:
                rows.extend(collect_rows(item, child))
    elif isinstance(value, dict):
        for key, item in value.items():
            child = path + "." + key
            if isinstance(item, dict):
                rows.append((child, item, key))
            elif isinstance(item, list) and any(isinstance(entry, dict) for entry in item):
                rows.extend(collect_rows(item, child))
    return rows


def row_identity(row, key):
    for field in ROW_ID_FIELDS:
        value = row.get(field)
        if isinstance(value, str) and value:
            return value
    return key


def identity_line(line):
    stripped = line.strip().rstrip(",")
    head, _, tail = stripped.partition(":")
    field = head.strip().strip('"')
    value = tail.strip()
    if not value.startswith('"'):
        return None, None
    try:
        return field, json.loads(value)
    except ValueError:
        return None, None


def row_lines(lines, data):
    identity_lines = []
    for index, line in enumerate(lines):
        field, value = identity_line(line)
        if field in ROW_ID_FIELDS and isinstance(value, str):
            identity_lines.append((index, field, value))
    located = []
    cursor = 0
    for array, row, key in collect_rows(data, "$"):
        identifier = row_identity(row, key)
        if not isinstance(identifier, str) or not identifier:
            continue
        start = None
        for position in range(cursor, len(identity_lines)):
            index, field, value = identity_lines[position]
            if value == identifier:
                start = index
                cursor = position
                break
        if start is None:
            continue
        end = len(lines) - 1
        if cursor + 1 < len(identity_lines):
            end = identity_lines[cursor + 1][0] - 1
        located.append((identifier, array, row, start, end))
    return located


def row_fields(lines, row, start, end):
    printed = []
    for key in ROW_FIELDS:
        if key not in row:
            continue
        value = row[key]
        if isinstance(value, (dict, list)):
            continue
        index, text = value_line(lines, key, value, start, end + 1)
        if index is None:
            continue
        printed.append((index, key, text))
    printed.sort(key=lambda item: item[0])
    return printed


def summary_card(relative, size, digest, rows_total, rows_printed, arrays, labels, large=False):
    if rows_total is not None:
        counted = (
            str(rows_total) + " rows in " + str(arrays) + " fixture row groups, " + str(rows_printed) + " printed, "
            + str(rows_total - rows_printed) + " left unprinted"
        )
    elif large:
        counted = "rows not counted at this size, " + str(rows_printed) + " named entries printed"
    else:
        counted = "rows not counted, " + str(rows_printed) + " printed"
    text = (
        relative
        + ": "
        + str(size)
        + " bytes, sha256 "
        + digest
        + ", "
        + counted
        + "; named by "
        + ", ".join(labels)
        + "."
    )
    return {
        "kind": "summary",
        "path": relative,
        "line_start": 1,
        "line_end": 1,
        "reason": "fixture file named by " + ", ".join(labels),
        "text": text,
        "bytes": len(text.encode("utf-8")) + 3,
    }


def summary_only_cards(root, relative, labels, size):
    path = root / relative
    digest = sha256_of(path)
    rows_total = None
    arrays = 0
    if size < LARGE_FILE_BYTES:
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            text = ""
        if text:
            try:
                data = json.loads(text)
            except ValueError:
                data = None
            if data is not None:
                rows = collect_rows(data, "$")
                rows_total = len(rows)
                arrays = len({row_path.split("[")[0] for row_path, _, _ in rows})
    card = summary_card(relative, size, digest, rows_total, 0, arrays, labels)
    card["reason"] = (
        "fixture file named by " + ", ".join(labels) + "; large or binary, so only its size and sha256 are printed"
    )
    return [card]


def named_entries(root, relative, labels, size, packet_text, budget_bytes):
    path = root / relative
    normalized_packet = normalize(packet_text)
    entries = []
    spent = 0
    try:
        handle = path.open(encoding="utf-8", errors="replace")
    except OSError:
        handle = None
    if handle is not None:
        with handle:
            for index, line in enumerate(handle, 1):
                if len(entries) >= MAX_NAMED_ENTRIES or spent >= budget_bytes - 500:
                    break
                stripped = line.strip()
                if not stripped or stripped[0] in "{[]}":
                    continue
                field, value = identity_line(stripped)
                if field is None or not isinstance(value, str) or len(value) < 6:
                    continue
                needle = normalize(value)
                if not needle or needle not in normalized_packet:
                    continue
                if len(stripped) > MAX_LINE_CHARS:
                    stripped = stripped[:MAX_LINE_CHARS] + " \u2026"
                text = "L" + str(index) + ": " + stripped
                card = {
                    "kind": "entry",
                    "path": relative,
                    "line_start": index,
                    "line_end": index,
                    "reason": "row `" + value + "` of a large fixture file named by " + ", ".join(labels),
                    "text": text,
                    "bytes": len(text.encode("utf-8")) + 3,
                }
                entries.append(card)
                spent += card["bytes"]
    summary = summary_card(relative, size, sha256_of(path), None, len(entries), 0, labels, large=True)
    return [summary] + entries


def file_cards(root, relative, labels, budget_bytes, packet_text, file_budget):
    path = root / relative
    size = path.stat().st_size
    if size >= LARGE_FILE_BYTES:
        return named_entries(root, relative, labels, size, packet_text, file_budget)
    try:
        raw = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return summary_only_cards(root, relative, labels, size)
    try:
        data = json.loads(raw)
    except ValueError:
        return summary_only_cards(root, relative, labels, size)
    lines = raw.splitlines()
    normalized_packet = normalize(packet_text)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    located = row_lines(lines, data)
    arrays = len({row_path.split("[")[0] for row_path, _, _ in collect_rows(data, "$")})
    cards = []
    pins = 0
    top_level = data.items() if isinstance(data, dict) else ()
    for key, value in top_level:
        if pins >= PIN_LIMIT:
            break
        if key not in PIN_FIELDS and not (key.endswith(PIN_HASH_SUFFIX) and not key.endswith("_hex")):
            continue
        if isinstance(value, (dict, list)) or value is None:
            continue
        index, text = value_line(lines, key, value, 0, len(lines))
        if index is None:
            continue
        reason = "top-level pin `" + key + "` of a fixture file named by " + ", ".join(labels)
        card = {
            "kind": "pin",
            "path": relative,
            "line_start": index + 1,
            "line_end": index + 1,
            "reason": reason,
            "text": "L" + str(index + 1) + " `" + key + "`: " + text,
            "bytes": 0,
        }
        card["bytes"] = len(card["text"].encode("utf-8")) + 3
        if normalize(card["text"]) not in normalized_packet and normalize(text) not in normalized_packet:
            cards.append(card)
        pins += 1
    complete = size <= FULL_ROW_BYTES
    candidates = []
    for identifier, array, row, start, end in located:
        printed = row_fields(lines, row, start, end)
        if not printed:
            continue
        if all(key in ROW_ID_FIELDS for _, key, _ in printed):
            continue
        body = " ".join(text for _, _, text in printed)
        span_start = printed[0][0] + 1
        span_end = printed[-1][0] + 1
        text = "L" + str(span_start) + "-" + str(span_end) + " `" + identifier + "` (" + array + "): " + body
        reason = "row `" + identifier + "` of a fixture file named by " + ", ".join(labels)
        named = any(
            normalize(token) and normalize(token) in normalized_packet
            for token in (identifier, row.get("expected_code"), row.get("code"))
            if isinstance(token, str) and len(token) >= 6
        )
        card = {
            "kind": "row",
            "path": relative,
            "line_start": span_start,
            "line_end": span_end,
            "reason": reason,
            "text": text,
            "bytes": len(text.encode("utf-8")) + 3,
            "named": named,
        }
        if normalize(body) in normalized_packet:
            continue
        if not complete and not named:
            continue
        candidates.append(card)
    order = sorted(candidates, key=lambda card: (not card["named"], card["line_start"]))
    allowance = min(budget_bytes, file_budget)
    base = sum(card["bytes"] for card in cards)
    selected = []
    reserve = 320
    for _attempt in range(4):
        selected = []
        spent = base + reserve
        for card in order:
            if spent + card["bytes"] > allowance:
                continue
            selected.append(card)
            spent += card["bytes"]
        summary = summary_card(relative, size, digest, len(located), len(selected), arrays, labels)
        reserve = summary["bytes"]
        if base + reserve + sum(card["bytes"] for card in selected) <= allowance:
            break
    else:
        while selected and base + reserve + sum(card["bytes"] for card in selected) > allowance:
            selected.pop()
    if not cards and not selected:
        return []
    selected.sort(key=lambda card: card["line_start"])
    for card in selected:
        card.pop("named", None)
    summary = summary_card(relative, size, digest, len(located), len(selected), arrays, labels)
    return [summary] + cards + selected


def fixture_cards(plans_root, skeleton, packet, budget_bytes=DEFAULT_BUDGET_BYTES, unit_index=None):
    root = Path(plans_root)
    skeleton_path = Path(skeleton)
    packet_path = Path(packet)
    skeleton_document = json.loads(skeleton_path.read_text(encoding="utf-8"))
    packet_text = packet_path.read_text(encoding="utf-8") if packet_path.is_file() else ""
    if unit_index is None:
        unit_index = unit_surface_paths(root, plan_unit_ids(skeleton_document))
    named = named_paths(root, skeleton_document, packet_text, unit_index)
    cards = []
    remaining = budget_bytes
    ordered = sorted(named, key=lambda relative: ((root / relative).stat().st_size, relative))
    for relative in ordered:
        if remaining <= 0:
            break
        produced = file_cards(
            root,
            relative,
            named[relative],
            remaining,
            packet_text,
            min(DEFAULT_FILE_BUDGET_BYTES, remaining),
        )
        if not produced:
            continue
        cards.extend(produced)
        remaining -= sum(card["bytes"] for card in produced)
    return cards


def render_cards(cards):
    lines = []
    current = None
    for card in cards:
        if card["path"] != current:
            if current is not None:
                lines.append("")
            lines.append("### Fixture rows: " + card["path"])
            current = card["path"]
        if card["kind"] == "summary":
            lines.append(card["text"])
        else:
            lines.append("- " + card["text"])
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=DESCRIPTION, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True, help="plans root the WorkNode's read set resolves against")
    parser.add_argument("--skeleton", type=Path, required=True, help="the WorkNode's skeleton json")
    parser.add_argument("--packet", type=Path, required=True, help="the WorkNode's compiled packet")
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET_BYTES, help="byte budget for the cards")
    parser.add_argument("--json", action="store_true", help="print the cards as json instead of packet text")
    arguments = parser.parse_args(argv)
    cards = fixture_cards(arguments.root, arguments.skeleton, arguments.packet, budget_bytes=arguments.budget)
    if arguments.json:
        print(json.dumps(cards, indent=1, ensure_ascii=False))
    else:
        text = render_cards(cards)
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
