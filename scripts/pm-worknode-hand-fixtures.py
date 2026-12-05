#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path
from typing import Any

FIXTURE_VERSION = "2"
NUMBER_OPS = ("token", "slot", "integer", "uint64", "boolean", "parse", "parse_token",
              "current_json", "current_json_slot", "json_number", "exact_integer")
BACKOFF_SCHEMA = "Plans/event_payload_run_node_backoff_started.schema.json"
BACKOFF_FAMILY = "run.node_backoff_started"
PLAN_PAYLOAD_CASES = {
    "positive": None, "unknown_secret_field": "secret", "invalid_failure_class": "failure_class",
    "F7-shape-LF-ts": "ts", "F10-shape-valid-clock-backoff-before-observation": "backoff_until_utc",
}
TIME_EDGES = (
    "0000-01-01T00:00:00Z", "0000-02-29T00:00:00Z", "1900-02-29T00:00:00Z", "2000-02-29T00:00:00Z",
    "2100-02-29T00:00:00Z", "2026-04-31T00:00:00Z", "2026-01-32T00:00:00Z", "2026-06-31T00:00:00Z",
    "2026-09-31T00:00:00Z", "2026-11-31T00:00:00Z", "2026-13-01T00:00:00Z", "2026-00-10T00:00:00Z",
    "2016-12-31T23:59:60Z", "2016-12-31T23:59:60z", "2016-12-31T23:59:60+00:00", "2017-01-01T08:59:60+09:00",
    "2016-12-31T15:59:60-08:00", "2015-06-30T23:59:60Z", "2026-06-30T23:59:60Z", "2016-12-31T23:58:60Z",
    "2026-01-01T00:00:00.000000000000000000000000000001Z", "2026-01-01T00:00:00.Z", "2026-01-01T00:00:00,5Z",
    "2026-01-01 00:00:00Z", "2026-01-01T00:00:00", "2026-01-01T00:00:00Z\n", " 2026-01-01T00:00:00Z",
    "2026-01-01T24:00:00Z", "2026-01-01T23:60:00Z", "2026-01-01T23:59:61Z", "2026-01-01T00:00:00+24:00",
    "2026-01-01T00:00:00+23:60", "2026-01-01T00:00:00-00:00", "2026-01-01T00:00:00+0000",
    "0000-01-01T00:00:60Z", "0000-01-01T00:00:60+00:01", "2026-01-01T00:00:00-24:00",
    "2026-01-01T00:00:00-00:60", "2026-01-01T00:00:00.1aZ", "2026-01-01T00:00:00.1١Z",
    "2026-01-01T00:00:00.12345678aZ",
    "２０２６-01-01T00:00:00Z", "2026-1-01T00:00:00Z", "20260101T000000Z",
    "2026-01-01T00:00:00.123456789Z", "2026-01-01T00:00:00.12345678Z", "2026-01-01T00:00:00.1234567890Z",
    "2026-01-01t00:00:00Z",
    "2026-13-32T00:00:00Z", "2026-02-30T24:00:00Z", "2026-01-01T24:60:00Z", "2026-01-01T23:60:61Z",
    "2026-01-01T23:59:61+24:00", "2026-01-01T00:00:00+24:60", "2016-12-31T23:59:60+00:60",
    "2026-06-30T23:59:60+00:00", "2026-01-01T00:00:00.1+01:00", "2026-02-29T23:59:60Z",
)
LEAP_DAYS = (
    "1972-06-30", "1972-12-31", "1973-12-31", "1974-12-31", "1975-12-31", "1976-12-31", "1977-12-31", "1978-12-31",
    "1979-12-31", "1981-06-30", "1982-06-30", "1983-06-30", "1985-06-30", "1987-12-31", "1989-12-31", "1990-12-31",
    "1992-06-30", "1993-06-30", "1994-06-30", "1995-12-31", "1997-06-30", "1998-12-31", "2005-12-31", "2008-12-31",
    "2012-06-30", "2015-06-30", "2016-12-31",
)
NOT_LEAP_DAYS = ("1980-06-30", "1984-12-31", "2000-12-31", "2017-06-30", "2026-12-31")
MONTH_DAYS_2026 = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
PARSE_PRECEDENCE = (
    "ff7b", "7b2261223a312c2261223a322c", "5b7b2261223a312c2261223a327d2c",
    "7b2261223a312c2261223a322c2262223a4e614e7d", "5b225c7564383030222c204e614e5d",
    "7b2261223a225c7564383030222c2261223a317d", "5b225c7564383030222c", "225c75643833645c756465303022",
    "7b2261223a312c2261223a32", "5b4e614e2c2030315d", "225c75646330305c756438303022",
)
GENERATED_GUIDE = ("For every generated_inputs row the test builds the input from its kind recipe, asserts the byte "
                   "length equals bytes and the 64-bit FNV-1a hash of the built bytes equals fnv1a64 with a few "
                   "lines of std-only code, before and outside any max_seconds timing window, then runs it. sha256 "
                   "stays in the row for the gate and reviewers only.")
EVENT_TIME_GUIDE = {
    "rows": "Each row: call date_time(value, profile) with the row's profile (event_record -> EventRecord, "
            "storage_utc_z -> StorageUtcZ, coordination_utc_z -> CoordinationUtcZ, legacy_normalization_output -> "
            "LegacyNormalizationOutput). expect 'accept' means Ok(v) with v byte-equal to value; any other expect is "
            "the refusal's code() string. Rows under 'excluded' are not run: the typed signature cannot express them. "
            "A test reads every row it is responsible for and asserts how many it read.",
    "generated": GENERATED_GUIDE,
    "generated:nested_array_text": "For depth D and leaf L, build exactly '[' repeated D times, then L, then ']' "
            "repeated D times. Pass that text itself as the timestamp string.",
    "generated:profiles": "Each generated row lists the profiles it runs under; its expect holds under every one of them.",
    "generated:timestamp_fraction": "Build exactly '2026-01-01T00:00:00.', then the ASCII digit pattern 1234567890 "
            "repeated and truncated to exactly fraction_digits digits, then 'Z'. If last_fraction_byte is present, replace "
            "the final fraction digit with that byte. The input is ASCII, so its byte length is its character count.",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan_head(root: Path) -> str:
    return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True,
                          capture_output=True, text=True).stdout.strip()


def sources(root: Path, paths: list[str]) -> dict[str, str]:
    return {path: sha256_file(root / path) for path in paths}


def wide_key(index: int, key_bytes: int | None = None) -> bytes:
    key = f"k{index:08d}"
    if key_bytes is not None:
        if len(key) > key_bytes:
            raise SystemExit(f"wide object key {index} is longer than key_bytes")
        key += "x" * (key_bytes - len(key))
    return key.encode("ascii")


def wide_object_bytes(keys: int, key_bytes: int | None = None) -> bytes:
    out = bytearray(b"{")
    for index in range(keys):
        if index:
            out.extend(b",")
        out.extend(b'"' + wide_key(index, key_bytes) + b'":0')
    out.extend(b"}")
    return bytes(out)


def wide_object_late_duplicate_bytes(keys: int, key_bytes: int, duplicate_index: int) -> bytes:
    if not 0 <= duplicate_index < keys:
        raise SystemExit(f"late duplicate index {duplicate_index} is outside the wide object")
    out = bytearray(wide_object_bytes(keys, key_bytes)[:-1])
    out.extend(b',"' + wide_key(duplicate_index, key_bytes) + b'":0}')
    return bytes(out)


def build_generated_input(row: dict[str, Any], base_cases: dict[str, str] | None = None) -> bytes:
    kind = row["kind"]
    if kind in ("nested_array", "nested_array_text"):
        closers = row["depth"] - row.get("omit_closers", 0)
        data = b"[" * row["depth"] + row["leaf"].encode("utf-8") + b"]" * closers
        if "trailing" in row:
            data += row["trailing"].encode("utf-8")
        return data
    if kind == "nested_object":
        opener = b'{"' + row["key"].encode("utf-8") + b'":'
        return opener * row["depth"] + row["leaf"].encode("utf-8") + b"}" * row["depth"]
    if kind == "wide_object":
        return wide_object_bytes(row["keys"])
    if kind == "wide_object_long_keys":
        return wide_object_bytes(row["keys"], row["key_bytes"])
    if kind == "wide_object_long_keys_late_duplicate":
        return wide_object_late_duplicate_bytes(row["keys"], row["key_bytes"], row["duplicate_key_index"])
    if kind == "timestamp_fraction":
        digits = row["fraction_digits"]
        fraction = (b"1234567890" * (digits // 10 + 1))[:digits]
        if "last_fraction_byte" in row:
            fraction = fraction[:-1] + row["last_fraction_byte"].encode("ascii")
        return b"2026-01-01T00:00:00." + fraction + b"Z"
    if kind == "payload_timestamp_pair":
        if base_cases is None or row["base_case"] not in base_cases:
            raise SystemExit(f"{row['id']}: missing base case {row.get('base_case')}")
        text = base_cases[row["base_case"]]
        digits = row["fraction_digits"]
        position = row["difference_digit"] - 1
        if not 0 <= position < digits:
            raise SystemExit(f"{row['id']}: difference_digit is outside the fraction")
        fraction = ("1234567890" * (digits // 10 + 1))[:digits]
        for field, digit in (("ts", row["ts_digit"]), ("backoff_until_utc", row["until_digit"])):
            value = row["date_time"] + "." + fraction[:position] + digit + fraction[position + 1:] + "Z"
            marker = '"' + field + '": "'
            if text.count(marker) != 1:
                raise SystemExit(f"{row['id']}: base case does not hold {field} once")
            start = text.index(marker) + len(marker)
            end = text.index('"', start)
            text = text[:start] + value + text[end:]
        return text.encode("utf-8")
    if kind in ("payload_nested_unknown", "payload_padded", "payload_wide_unknown"):
        if base_cases is None or row["base_case"] not in base_cases:
            raise SystemExit(f"{row['id']}: missing base case {row.get('base_case')}")
        base = base_cases[row["base_case"]].encode("utf-8")
        if not base.endswith(b"}"):
            raise SystemExit(f"{row['id']}: base case is not one JSON object")
        if kind == "payload_padded":
            padding = row["min_bytes"] - len(base)
            if padding < 0:
                raise SystemExit(f"{row['id']}: base case already exceeds min_bytes")
            data = bytearray(base[:-1] + b" " * padding + b"}")
            if "last_padding_byte" in row:
                if padding == 0:
                    raise SystemExit(f"{row['id']}: no padding byte can be replaced")
                data[-2] = row["last_padding_byte"].encode("ascii")[0]
            return bytes(data)
        unknown = row.get("unknown_field", "nested").encode("utf-8")
        if kind == "payload_nested_unknown":
            value = b"[" * row["depth"] + b"0" + b"]" * (row["depth"] - row.get("omit_closers", 0))
        else:
            value = wide_object_bytes(row["keys"])
        return base[:-1] + b',"' + unknown + b'":' + value + b"}"
    raise SystemExit(f"unknown generated input kind {kind}")


def fnv1a64(data: bytes) -> str:
    value = 0xcbf29ce484222325
    for byte in data:
        value ^= byte
        value = (value * 0x100000001b3) & 0xffffffffffffffff
    return f"{value:016x}"


def finish_generated_inputs(rows: list[dict[str, Any]], base_cases: dict[str, str] | None = None) -> None:
    for row in rows:
        data = build_generated_input(row, base_cases)
        if len(data) < row.get("min_bytes", 0):
            raise SystemExit(f"{row['id']}: built input is {len(data)} bytes, below {row['min_bytes']}")
        row["bytes"] = len(data)
        row["sha256"] = hashlib.sha256(data).hexdigest()
        row["fnv1a64"] = fnv1a64(data)


def prepare_repinned_copy(root: Path, scratch: Path) -> Path:
    for name in ("Plans", "scripts"):
        shutil.copytree(root / name, scratch / name, symlinks=True)
    sys.path.insert(0, str(scratch / "scripts"))
    import pm_event_datetime_inventory as inventory
    inventory_path = scratch / "Plans/event_datetime_inventory.json"
    document = json.loads(inventory_path.read_text(encoding="utf-8"))
    documents, changed = {}, []
    for row in document["nodes"]:
        try:
            source = inventory._source_document(scratch, row, documents)
            resource = inventory.at(source, row["resource_pointer"])
            actual = inventory.digest(resource)
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            continue
        if actual != row["resource_sha256"]:
            row["resource_sha256"] = actual
            changed.append((row["path"], row["pointer"]))
    if changed:
        inventory_path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return scratch


def write(out: Path, name: str, document: dict[str, Any]) -> str:
    ids = [case["id"] for case in document["cases"]]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"{name}: duplicate case ids")
    target = out / name
    target.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return sha256_file(target)


def event_time(root: Path, repinned_root: Path) -> dict[str, Any]:
    from pm_event_datetime import PROFILES, date_time
    from pm_event_numbers import Refusal

    def outcome(value: str, profile: str) -> str:
        try:
            returned = date_time(value, profile=profile)
        except Refusal as error:
            return error.reason
        if returned != value:
            raise SystemExit(f"reference rewrote {value!r}")
        return "accept"

    battery = json.loads((root / "scripts/pm_event_datetime_timestamp_battery.json").read_text(encoding="utf-8"))
    corpus = json.loads((root / "Plans/event_number_recipe_corpus.json").read_text(encoding="utf-8"))
    values: dict[str, str] = {}
    for position, sample in enumerate(battery["samples"]):
        values.setdefault(sample["value"], f"battery-{position:03d}")
    for position, value in enumerate(TIME_EDGES):
        values.setdefault(value, f"edge-{position:02d}")
    for day in LEAP_DAYS:
        values.setdefault(f"{day}T23:59:60Z", f"leap-{day}")
        values.setdefault(f"{day}T23:58:60Z", f"leap-minute-before-{day}")
    for day in NOT_LEAP_DAYS:
        values.setdefault(f"{day}T23:59:60Z", f"not-leap-{day}")
    long_fraction = "2026-01-01T00:00:00." + "1234567890" * 10 + "Z"
    for value, origin in (
            ("2016-12-31T20:29:60-03:30", "review-negative-offset-leap-valid"),
            ("2016-12-31T21:29:60-03:30", "review-negative-offset-leap-invalid"),
            ("2016-12-31T23:29:60-00:30", "review-negative-half-hour-offset-leap-valid"),
            ("2017-01-01T00:29:60-00:30", "review-negative-half-hour-offset-leap-invalid"),
            ("2026-01-01T00:00:00.1234567890+00:00", "review-legacy-ten-digits-with-offset"),
            ("2026-01-01T00:00:00.1234567890aZ", "review-legacy-ten-digits-then-letter"),
            (long_fraction, "review-fraction-100-digits"),
            ("2026-13-01T00:00:00Z\n", "review-month13-trailing-lf")):
        values.setdefault(value, origin)
    for month, last in enumerate(MONTH_DAYS_2026, start=1):
        for day, origin, intended in ((last, "month-last-day", "accept"), (last + 1, "month-day-after-last", "date_time_day")):
            value = f"2026-{month:02d}-{day:02d}T00:00:00Z"
            actual = outcome(value, "event_record")
            if actual != intended:
                raise SystemExit(f"{value}: intended {intended} under event_record, reference gives {actual}")
            values.setdefault(value, f"{origin}-2026-{month:02d}")
    cases = []
    for value, origin in values.items():
        for profile in PROFILES:
            cases.append({"id": f"{origin}-{profile}", "value": value, "profile": profile,
                          "expect": outcome(value, profile)})
    excluded = []
    for case in corpus["cases"]:
        if case["op"] not in ("datetime", "family_datetime", "datetime_direct"):
            continue
        profile = case.get("profile", "event_record")
        if case["op"] == "datetime_direct" or profile not in PROFILES or type(case["value"]) is not str:
            excluded.append({"id": case["id"], "reason": "typed_api: the value or profile cannot be expressed "
                                                          "in the typed signature (string value, closed profile enum)"})
            continue
        expected = case.get("error", "accept")
        actual = outcome(case["value"], profile)
        if actual != expected:
            raise SystemExit(f"corpus {case['id']} expects {expected}, reference gives {actual}")
        cases.append({"id": "corpus-" + case["id"], "value": case["value"], "profile": profile, "expect": expected})
    import pm_event_numbers_corpus as numbers_corpus
    base_event = json.loads((repinned_root / "Plans/seglog_frame_v2_wire_fixtures.json").read_text(encoding="utf-8"))["base_event"]
    offset = "2026-01-01T00:00:00+05:30"
    for field, profile in (("occurred_at_utc", "event_record"), ("observed_at_utc", "storage_utc_z"),
                           ("persisted_at_utc", "storage_utc_z")):
        event = dict(base_event, **{field: offset})
        try:
            numbers_corpus._validate_envelope_datetime(event, "direct")
            actual = "accept"
        except Refusal as error:
            actual = error.reason
        cases.append({"id": "envelope-" + field.replace("_", "-") + "-offset", "value": offset,
                      "profile": profile, "expect": actual, "envelope_field": field,
                      "note": "Outcome generated by running the registered EventRecord envelope validator on the "
                              "mechanically repinned plan copy; the check exercises the same value through the "
                              "field's selected profile."})
    generated_inputs = [
        {"id": "timestamp-deep-text-100000", "kind": "nested_array_text", "depth": 100000,
         "leaf": "0", "profiles": ["event_record", "storage_utc_z"], "expect": "date_time_syntax", "cleanup": "error"},
        {"id": "timestamp-fraction-100000", "kind": "timestamp_fraction", "fraction_digits": 100000,
         "profiles": ["event_record", "storage_utc_z", "coordination_utc_z"], "expect": "accept", "cleanup": "success"},
        {"id": "timestamp-fraction-64mib", "kind": "timestamp_fraction", "fraction_digits": 67108843,
         "min_bytes": 67108864, "profiles": ["event_record", "storage_utc_z", "coordination_utc_z"], "expect": "accept",
         "cleanup": "success"},
        {"id": "timestamp-fraction-64mib-last-digit-a", "kind": "timestamp_fraction", "fraction_digits": 67108843,
         "last_fraction_byte": "a", "min_bytes": 67108864, "profiles": list(PROFILES), "expect": "date_time_syntax",
         "cleanup": "error"},
    ]
    finish_generated_inputs(generated_inputs)
    for row in generated_inputs:
        text = build_generated_input(row).decode("utf-8")
        for profile in row["profiles"]:
            actual = outcome(text, profile)
            if actual != row["expect"]:
                raise SystemExit(f"{row['id']} under {profile}: expects {row['expect']}, reference gives {actual}")
    return {
        "fixture_id": "pm.bootstrap.fixture.event_time", "fixture_version": FIXTURE_VERSION,
        "plan_head": plan_head(root),
        "sources": sources(root, ["scripts/pm_event_datetime.py", "scripts/pm_event_datetime_timestamp_battery.json",
                                  "Plans/event_number_recipe_corpus.json"]),
        "profiles": list(PROFILES),
        "refusal_order": ["date_time_syntax", "date_time_month", "date_time_day", "date_time_hour",
                          "date_time_minute", "date_time_second", "date_time_offset_hour",
                          "date_time_offset_minute", "date_time_leap_second", "date_time_utc_z",
                          "date_time_legacy_fraction"],
        "guide": EVENT_TIME_GUIDE, "case_count": len(cases), "cases": cases, "excluded": excluded,
        "generated_inputs": generated_inputs,
    }


def json_text(value: Any) -> str | None:
    if type(value) is dict:
        if set(value) == {"@int"}:
            return value["@int"]
        if set(value) == {"@float"}:
            text = value["@float"]
            return text if text not in ("inf", "-inf", "nan") else None
        if set(value) == {"@bool"}:
            return "true" if value["@bool"] else "false"
        if any(key.startswith("@") for key in value):
            return None
    return json.dumps(value, ensure_ascii=False)


def neutral(value: Any) -> Any:
    if value is None or type(value) in (str, bool):
        return {"null": True} if value is None else ({"str": value} if type(value) is str else {"bool": value})
    if type(value) is list:
        return {"arr": [neutral(item) for item in value]}
    if type(value) is dict:
        if set(value) == {"@int"}:
            return {"int": value["@int"]}
        if set(value) == {"@bool"}:
            return {"bool": value["@bool"]}
        if set(value) == {"@json_number", "integer"}:
            return {"num": value["@json_number"], "integer": value["integer"]["@bool"]}
        if set(value) == {"@parsed_decimal", "kind"}:
            return {"dec": value["@parsed_decimal"], "kind": value["kind"]}
        if set(value) == {"@object"}:
            return {"obj": [[key, neutral(item)] for key, item in value["@object"].items()]}
    raise ValueError(f"no neutral form for {value!r}")


def current_tree(raw: str, kinds: dict[tuple, str], expected: Any, path: tuple = ()) -> Any:
    from pm_event_numbers import JsonNumber, current_integer, loads_exact

    def walk(value: Any, at: tuple, want: Any) -> Any:
        if type(value) is JsonNumber:
            if value.integer:
                current_integer(value)
                exact = value.token
                if want != {"int": exact}:
                    raise SystemExit(f"current_json integer at {at} differs from the corpus")
                return {"int": exact}
            kind = kinds.get(at, "float")
            if Decimal(value.token) != Decimal(want["dec"]) or want["kind"] != kind:
                raise SystemExit(f"current_json decimal at {at} differs from the corpus")
            return {"dec": value.token, "kind": kind}
        if type(value) is list:
            return {"arr": [walk(item, at + (position,), want["arr"][position]) for position, item in enumerate(value)]}
        if type(value) is dict:
            pairs = dict(want["obj"])
            return {"obj": [[key, walk(item, at + (key,), pairs[key])] for key, item in value.items()]}
        return neutral(value)

    return walk(loads_exact(raw), path, expected)


def neutral_tree(value: Any) -> Any:
    from pm_event_numbers import JsonNumber
    if type(value) is JsonNumber:
        return {"num": value.token, "integer": value.integer}
    if type(value) is list:
        return {"arr": [neutral_tree(item) for item in value]}
    if type(value) is dict:
        return {"obj": [[key, neutral_tree(item)] for key, item in value.items()]}
    return neutral(value)


EXACT_JSON_GUIDE = {
    "token": "current_integer_token(raw, bounds); accept returns the exact integer in 'returns'",
    "slot": "parse_exact of the text {\"nested\":{\"number\":RAW}}, then current_integer(value at nested.number, bounds); "
            "invalid JSON there refuses json_syntax before current_integer runs",
    "integer": "parse_exact(value_json), then current_integer(value, bounds)",
    "uint64": "parse_exact(value_json), then storage_uint64(value); accept returns the u64",
    "boolean": "parse_exact(value_json), then exact_boolean(value)",
    "parse": "parse_exact(bytes from raw_hex); accept returns the tree in neutral form",
    "parse_token": "parse_exact(raw as UTF-8 bytes); the result is a number whose token equals 'output'",
    "current_json": "current_json(raw as UTF-8 bytes, numeric_kinds); numeric_kinds is a list of [path, kind] where a "
                    "path mixes object keys (strings) and array indexes (numbers); a repeated path resolves to its "
                    "last entry. Every integer token anywhere in the text must pass the current integer token rule, "
                    "so -0 anywhere refuses integer_token. Valid non-integer tokens are kept lexically with no "
                    "exponent-magnitude ceiling; accept returns the neutral tree",
    "generated": GENERATED_GUIDE,
    "generated:nested_array": "For depth D and leaf L, build exactly '[' repeated D times, then L, then ']' repeated "
            "D times. If trailing is present append those bytes after the closers; if omit_closers is present omit "
            "that many closing brackets from the end.",
    "generated:nested_object": "For depth D, key K and leaf L, build exactly '{\"K\":' repeated D times, then L, "
            "then '}' repeated D times. When numeric_kind_leaf is present, pass one numeric_kinds declaration whose "
            "path is K repeated exactly D times and whose kind is that value.",
    "generated:leaf_returns": "Each accepted nested row carries leaf_returns: the leaf the reference gives for its "
            "leaf text, with the root path [] declared as numeric_kind_leaf when that is present, in the neutral form "
            "of value_forms. The test builds that leaf explicitly from leaf_returns (JsonNumber::new for num, "
            "ExactInteger::from_decimal for int, the Decimal token and kind for dec) and never from the parser under "
            "test. The walked leaf equals it, and when numeric_kind_leaf is present, current_json of the leaf text "
            "alone with the root path [] declared as that kind equals it too.",
    "generated:wide_object": "Build exactly one object with keys k00000000, k00000001 and so on in ascending index "
            "order through keys - 1, every value 0, no whitespace, commas between members and braces at the ends.",
    "generated:wide_object_long_keys": "Build exactly one object with keys in ascending index order through keys - 1. "
            "Key i is ASCII 'k', then i as eight decimal digits with leading zeros, then ASCII 'x' repeated until "
            "that key is exactly key_bytes bytes; every value is 0, with no whitespace. With 65,536 keys of 1,020 "
            "bytes the object is exactly 67,174,401 bytes.",
    "generated:wide_object_long_keys_late_duplicate": "Build the wide_object_long_keys object, then insert one extra "
            "member immediately before its closing brace whose key is the key at duplicate_key_index and whose value "
            "is 0, so that decoded key repeats at the end.",
    "current_json_slot": "current_json(raw as UTF-8 bytes, no numeric_kinds), then current_integer_value(value at path, "
                         "bounds); a decimal, string, boolean, null, array or object at the path refuses integer_type",
    "json_number": "JsonNumber::new(token, integer); accept returns num and integer, plus exact_int (the exact integer, "
                   "so -0 gives 0) when integer is true",
    "exact_integer": "method from_decimal calls ExactInteger::from_decimal(raw); method to_u64 calls "
                     "ExactInteger::from_decimal(raw) and then to_u64() when the first result is Some. expect accept "
                     "means Some with returns int as a decimal string; expect none means None.",
    "bounds": "minimum and maximum, when present, are exact integers written as decimal strings",
    "rows": "Rows under 'excluded' are not run. Each test reads every row of its ops and asserts how many it read.",
}


def exact_json(root: Path) -> dict[str, Any]:
    corpus = json.loads((root / "Plans/event_number_recipe_corpus.json").read_text(encoding="utf-8"))
    cases, excluded = [], []
    for case in corpus["cases"]:
        op = case["op"]
        if op not in NUMBER_OPS:
            continue
        expect = case.get("error", "accept")
        row: dict[str, Any] = {"id": case["id"], "op": op, "expect": expect}
        if "bounds" in case:
            row["bounds"] = {key: str(value) for key, value in case["bounds"].items()}
        try:
            if op in ("token", "slot", "parse_token"):
                if type(case["raw"]) is not str:
                    raise LookupError("typed_api: the raw input is not text")
                row["raw"] = case["raw"]
            elif op in ("integer", "uint64", "boolean"):
                if case.get("value_class"):
                    raise LookupError("typed_api: a Python string subclass has no JSON form")
                text = json_text(case["value"])
                if text is None:
                    raise LookupError("typed_api: the value has no JSON form")
                row["value_json"] = text
            elif op == "parse":
                if "raw_hex" in case:
                    row["raw_hex"] = case["raw_hex"]
                elif type(case["raw"]) is str:
                    row["raw_hex"] = case["raw"].encode("utf-8", errors="surrogatepass").hex()
                else:
                    raise LookupError("typed_api: the parser takes bytes; a non-text input cannot be passed")
            elif op in ("current_json", "current_json_slot"):
                row["raw"] = case["raw"]
                if "path" in case:
                    row["path"] = case["path"]
                if "numeric_kinds" in case:
                    row["numeric_kinds"] = case["numeric_kinds"]
            elif op == "json_number":
                if type(case["token"]) is not str or type(case["integer"]) is not bool:
                    raise LookupError("typed_api: JsonNumber::new takes a text token and a bool")
                row["token"] = case["token"]
                row["integer"] = case["integer"]
        except LookupError as reason:
            excluded.append({"id": case["id"], "reason": str(reason)})
            continue
        if expect == "accept" and "returns" in case:
            returns = case["returns"]
            if op == "json_number":
                exact = returns["@object"]["exact"]
                row["returns"] = {"num": returns["@object"]["number"]["@json_number"],
                                  "integer": returns["@object"]["number"]["integer"]["@bool"]}
                if "@int" in exact:
                    row["returns"]["exact_int"] = exact["@int"]
            elif op == "current_json":
                kinds = {tuple(path): kind for path, kind in case.get("numeric_kinds", [])}
                row["returns"] = current_tree(case["raw"], kinds, neutral(returns))
            else:
                row["returns"] = neutral(returns)
        if op == "parse_token" and expect == "accept":
            row["output"] = case["output"]
        cases.append(row)
    from pm_event_numbers import (ParsedDecimal, Refusal, JsonNumber, current_integer, loads_current_json, loads_exact,
                                  storage_uint64)
    for position, raw_hex in enumerate(PARSE_PRECEDENCE):
        row = {"id": f"precedence-{position:02d}", "op": "parse", "raw_hex": raw_hex}
        try:
            row["returns"] = neutral_tree(loads_exact(bytes.fromhex(raw_hex)))
            row["expect"] = "accept"
        except Refusal as error:
            row["expect"] = error.reason
        cases.append(row)

    def add_parse(case_id: str, text: str, intended: str, note: str | None = None):
        raw_hex = text.encode("utf-8").hex()
        row = {"id": case_id, "op": "parse", "raw_hex": raw_hex}
        try:
            returned = loads_exact(bytes.fromhex(raw_hex))
            actual = "accept"
            row["returns"] = neutral_tree(returned)
        except Refusal as error:
            actual = error.reason
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = actual
        if note:
            row["note"] = note
        cases.append(row)

    def expected_current_tree(raw: str, kinds: dict[tuple, str]):
        def walk(value, at=()):
            if type(value) is JsonNumber:
                if value.integer:
                    current_integer(value)
                    return {"int": value.token}
                return {"dec": value.token, "kind": kinds.get(at, "float")}
            if type(value) is list:
                return {"arr": [walk(item, at + (position,)) for position, item in enumerate(value)]}
            if type(value) is dict:
                return {"obj": [[key, walk(item, at + (key,))] for key, item in value.items()]}
            return neutral(value)
        return walk(loads_exact(raw))

    def reference_agrees(expected: Any, actual: Any) -> bool:
        pending = [(expected, actual)]
        while pending:
            want, value = pending.pop()
            if "dec" in want:
                if type(value) is not ParsedDecimal or value.numeric_kind != want["kind"]:
                    return False
                if Decimal(want["dec"]) != value:
                    return False
            elif "int" in want:
                if type(value) is not int or str(value) != want["int"]:
                    return False
            elif "arr" in want:
                if type(value) is not list or len(value) != len(want["arr"]):
                    return False
                pending.extend(zip(want["arr"], value))
            elif "obj" in want:
                if type(value) is not dict or [key for key, _ in want["obj"]] != list(value):
                    return False
                pending.extend((item, value[key]) for key, item in want["obj"])
            elif neutral(value) != want:
                return False
        return True

    def kind_map(numeric_kinds):
        return {tuple(path): kind for path, kind in (numeric_kinds or [])}

    def add_current(case_id: str, raw: str, intended: str, numeric_kinds=None, note: str | None = None,
                    reference_judges: bool = True):
        row = {"id": case_id, "op": "current_json", "raw": raw}
        if numeric_kinds:
            row["numeric_kinds"] = numeric_kinds
        if intended == "accept":
            row["returns"] = expected_current_tree(raw, kind_map(numeric_kinds))
            actual = "accept"
            if reference_judges:
                try:
                    materialized = loads_current_json(raw, numeric_kinds=kind_map(numeric_kinds))
                except (Refusal, ValueError) as error:
                    raise SystemExit(f"{case_id}: reference refuses accepted row: {error}")
                if not reference_agrees(row["returns"], materialized):
                    raise SystemExit(f"{case_id}: returns differ from the reference's kinds or values")
        else:
            try:
                loads_current_json(raw, numeric_kinds=kind_map(numeric_kinds))
                actual = "accept"
            except Refusal as error:
                actual = error.reason
            if actual != intended:
                raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = intended
        if note:
            row["note"] = note
        cases.append(row)

    def add_slot(case_id: str, raw: str, path: list, intended: str, bounds: dict[str, str] | None = None):
        numeric_bounds = {key: int(value) for key, value in (bounds or {}).items()}
        row = {"id": case_id, "op": "current_json_slot", "raw": raw, "path": path}
        if bounds:
            row["bounds"] = bounds
        try:
            tree = loads_current_json(raw)
            value = tree
            for step in path:
                value = value[step]
            returned = current_integer(value, **numeric_bounds)
            actual = "accept"
            row["returns"] = {"int": str(returned)}
        except Refusal as error:
            actual = error.reason
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = actual
        cases.append(row)

    def add_token(case_id: str, raw: str, bounds: dict[str, str], intended: str):
        numeric_bounds = {key: int(value) for key, value in bounds.items()}
        row = {"id": case_id, "op": "token", "raw": raw}
        if bounds:
            row["bounds"] = bounds
        try:
            returned = current_integer_token(raw, **numeric_bounds)
            actual = "accept"
            row["returns"] = {"int": str(returned)}
        except Refusal as error:
            actual = error.reason
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = actual
        cases.append(row)

    def add_bounded(case_id: str, op: str, raw: str, bounds: dict[str, str], intended: str):
        numeric_bounds = {key: int(value) for key, value in bounds.items()}
        row = {"id": case_id, "op": op}
        if op == "slot":
            row["raw"] = raw
            text = '{"nested":{"number":' + raw + '}}'
        else:
            row["value_json"] = raw
            text = raw
        row["bounds"] = bounds
        try:
            value = loads_exact(text)
            if op == "slot":
                value = value["nested"]["number"]
            returned = current_integer(value, **numeric_bounds)
            actual = "accept"
            row["returns"] = {"int": str(returned)}
        except Refusal as error:
            actual = error.reason
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = actual
        cases.append(row)

    def exact_decimal(text: str) -> int | None:
        if text == "0":
            return 0
        digits = text[1:] if text.startswith("-") else text
        if not digits or digits[0] not in "123456789" or any(not "0" <= char <= "9" for char in digits):
            return None
        return int(text)

    def add_exact_integer(case_id: str, method: str, raw: str, intended: str):
        value = exact_decimal(raw)
        if method == "to_u64" and value is not None and not 0 <= value <= 18446744073709551615:
            value = None
        actual = "none" if value is None else "accept"
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row = {"id": case_id, "op": "exact_integer", "method": method, "raw": raw, "expect": actual}
        if actual == "accept":
            row["returns"] = {"int": str(value)}
        cases.append(row)

    def add_json_number(case_id: str, token: str, integer: bool, intended: str):
        row = {"id": case_id, "op": "json_number", "token": token, "integer": integer}
        try:
            value = JsonNumber(token, integer)
            actual = "accept"
            row["returns"] = {"num": value.token, "integer": value.integer}
            if value.integer:
                row["returns"]["exact_int"] = str(value.exact())
        except Refusal as error:
            actual = error.reason
        if actual != intended:
            raise SystemExit(f"{case_id}: intended {intended}, reference gives {actual}")
        row["expect"] = actual
        cases.append(row)

    def reference_leaf(row: dict[str, Any]) -> dict[str, Any]:
        leaf = row["leaf"]
        if row["surface"] == "parse_exact":
            return neutral_tree(loads_exact(leaf))
        declared = row.get("numeric_kind_leaf")
        value = loads_current_json(leaf, numeric_kinds={(): declared} if declared else None)
        if type(value) is int:
            return {"int": str(value)}
        if type(value) is not ParsedDecimal or Decimal(leaf) != value:
            raise SystemExit(f"{row['id']}: reference leaf is neither an integer nor the leaf decimal")
        if declared:
            for depth in (1, 3, 50):
                shallow = dict(row, depth=depth)
                tree = loads_current_json(build_generated_input(shallow).decode("utf-8"),
                                          numeric_kinds={(row["key"],) * depth: declared})
                for _ in range(depth):
                    tree = tree[row["key"]]
                if type(tree) is not ParsedDecimal or tree.numeric_kind != value.numeric_kind or tree != value:
                    raise SystemExit(f"{row['id']}: reference deep declaration at depth {depth} differs from the root")
        return {"dec": leaf, "kind": value.numeric_kind}

    from pm_event_numbers import current_integer_token
    ordered = '{"z":0,"a":1}'
    add_parse("parse-order-z-a", ordered, "accept")
    add_parse("parse-duplicate-escaped-a", r'{"a":1,"\u0061":2}', "duplicate_key")
    add_parse("parse-surrogate-not-replacement", r'{"\ud800":1,"\ufffd":2}', "unicode_scalar")
    add_parse("parse-duplicate-decoded-invalid-key", r'{"\ud800":1,"\uD800":2}', "duplicate_key")
    add_parse("parse-duplicate-literal-and-escaped-supplementary-key", '{"\U0001F600":1,"\\uD83D\\uDE00":2}',
              "duplicate_key")
    for escape_name, escape in (
            ("quotation", '"'), ("reverse-solidus", "\\"), ("solidus", "/"), ("backspace", "b"),
            ("form-feed", "f"), ("line-feed", "n"), ("carriage-return", "r"), ("tab", "t")):
        add_parse("parse-escape-" + escape_name, '"\\' + escape + '"', "accept")
    add_parse("parse-invalid-escape-x", '"\\x"', "json_syntax")
    add_parse("parse-json-whitespace-four-bytes", " \t\r\n1\r\n\t ", "accept")
    add_parse("parse-empty-input", "", "json_syntax")
    add_parse("parse-whitespace-only", " \t\r\n", "json_syntax")
    add_parse("parse-uppercase-unicode-j", r'"\u004A"', "accept")
    add_parse("parse-uppercase-unicode-grinning", r'"\uD83D\uDE00"', "accept")
    add_parse("parse-vertical-tab-refused", "\x0b1", "json_syntax")
    add_parse("parse-form-feed-byte-refused", "\x0c1", "json_syntax")
    add_parse("parse-nbsp-refused", "\u00a01", "json_syntax")
    for number_name, number in (("trailing-dot", "1."), ("leading-dot", ".5"), ("bare-exponent", "1e"),
                                ("leading-zero", "-01")):
        add_parse("parse-number-" + number_name, number, "json_syntax")
    nan_ff = {"id": "parse-precedence-nan-then-ff", "op": "parse", "raw_hex": "4e614eff"}
    try:
        loads_exact(bytes.fromhex(nan_ff["raw_hex"]))
        raise SystemExit("parse-precedence-nan-then-ff: reference accepts")
    except Refusal as error:
        if error.reason != "json_utf8":
            raise SystemExit(f"parse-precedence-nan-then-ff: reference gives {error.reason}")
        nan_ff["expect"] = error.reason
    cases.append(nan_ff)
    add_current("current-order-z-a", ordered, "accept")
    add_current("current-nonfinite-before-minus-zero", "[-0,NaN]", "json_nonfinite")
    declarations = [[["x"], "float"], [["x"], "decimal"]]
    add_current("current-kind-float-then-decimal", '{"x":1.0}', "accept", declarations)
    add_current("current-kind-decimal-then-float", '{"x":1.0}', "accept", list(reversed(declarations)))
    add_current("current-dotted-key-against-nested-path", '{"a.b":1.5,"a":{"b":2.5}}', "accept", [[["a.b"], "decimal"]])
    huge_exponent = "1e1000000000000000000"
    add_current("current-lexical-huge-exponent", huge_exponent, "accept", reference_judges=False,
                note="The reference carrier raises decimal.InvalidOperation for this valid token, so the expected "
                     "result comes from the lexical contract: the non-integer token is preserved exactly and its "
                     "undeclared kind is float.")
    add_slot("current-slot-null", '{"n":null}', ["n"], "integer_type")
    add_slot("current-slot-array", '{"n":[]}', ["n"], "integer_type")
    add_slot("current-slot-object", '{"n":{}}', ["n"], "integer_type")
    add_slot("current-slot-below-large-minimum", '{"n":[9007199254740992]}', ["n", 0], "integer_range",
             {"minimum": "9007199254740993"})
    negative_bounds = {"minimum": "-10", "maximum": "-2"}
    add_token("token-negative-minimum-equal", "-10", negative_bounds, "accept")
    add_token("token-negative-maximum-equal", "-2", negative_bounds, "accept")
    add_token("token-negative-below-minimum", "-11", negative_bounds, "integer_range")
    add_token("token-negative-above-maximum", "-1", negative_bounds, "integer_range")
    positive_large = str(10**40)
    negative_large = str(-(10**40))
    add_token("token-positive-1e40-equal-bounds", positive_large,
              {"minimum": positive_large, "maximum": positive_large}, "accept")
    add_token("token-positive-1e40-above-maximum", str(10**40 + 1), {"maximum": positive_large}, "integer_range")
    add_token("token-positive-1e40-below-minimum", str(10**40 - 1), {"minimum": positive_large}, "integer_range")
    add_token("token-negative-1e40-equal-bounds", negative_large,
              {"minimum": negative_large, "maximum": negative_large}, "accept")
    add_token("token-negative-1e40-above-maximum", str(-(10**40) + 1), {"maximum": negative_large}, "integer_range")
    add_token("token-negative-1e40-below-minimum", str(-(10**40) - 1), {"minimum": negative_large}, "integer_range")
    add_token("token-positive-shorter-than-maximum", "9", {"maximum": "10"}, "accept")
    add_token("token-positive-longer-than-maximum", "11", {"maximum": "10"}, "integer_range")
    add_token("token-empty", "", {}, "integer_token")
    for name, raw in (("plus-one", "+1"), ("leading-zero", "01"), ("negative-zero", "-0"), ("empty", ""),
                      ("leading-space", " 1")):
        add_exact_integer("exact-integer-from-decimal-" + name, "from_decimal", raw, "none")
    for name, raw, intended in (("minus-one", "-1", "none"), ("zero", "0", "accept"),
                                ("uint64-max", "18446744073709551615", "accept"),
                                ("beyond-uint64", "18446744073709551616", "none")):
        add_exact_integer("exact-integer-to-u64-" + name, "to_u64", raw, intended)
    for name, raw in (("negative-leading-zero-one", "-01"), ("negative-leading-zero-double", "-00"),
                      ("bare-minus", "-")):
        add_token("token-" + name, raw, {}, "integer_token")
        add_exact_integer("exact-integer-from-decimal-" + name, "from_decimal", raw, "none")
        add_json_number("json-number-integer-" + name, raw, True, "json_number_token")
    add_parse("parse-number-bare-minus", "-", "json_syntax")
    for op in ("slot", "integer"):
        for name, raw, bounds, intended in (
                ("maximum-equal", "9007199254740993", {"maximum": "9007199254740993"}, "accept"),
                ("maximum-one-past", "9007199254740993", {"maximum": "9007199254740992"}, "integer_range"),
                ("minimum-equal", "9007199254740992", {"minimum": "9007199254740992"}, "accept"),
                ("minimum-one-past", "9007199254740992", {"minimum": "9007199254740993"}, "integer_range")):
            add_bounded(f"{op}-large-{name}", op, raw, bounds, intended)
    add_json_number("json-number-integer-trailing-lf", "1\n", True, "json_number_token")
    add_json_number("json-number-float-leading-tab", "\t1.0", False, "json_number_token")
    add_parse("parse-number-trailing-lf", "1\n", "accept")
    add_parse("parse-number-leading-tab", "\t1.0", "accept")
    beyond_i128 = str(2**127)
    add_json_number("json-number-beyond-i128", beyond_i128, True, "accept")
    add_parse("parse-number-beyond-i128", beyond_i128, "accept")
    minus_zero_uint64 = {"id": "uint64-negative-zero", "op": "uint64", "value_json": "-0"}
    try:
        storage_uint64(loads_exact(b"-0"))
        raise SystemExit("uint64-negative-zero: reference accepts")
    except Refusal as error:
        minus_zero_uint64["expect"] = error.reason
    if minus_zero_uint64["expect"] != "integer_token":
        raise SystemExit(f"uint64-negative-zero: reference gives {minus_zero_uint64['expect']}")
    cases.append(minus_zero_uint64)
    generated_inputs = [
        {"id": "parse-deep-array-100000", "surface": "parse_exact", "kind": "nested_array", "depth": 100000,
         "leaf": "0", "expect": "accept", "cleanup": "success"},
        {"id": "parse-deep-object-100000", "surface": "parse_exact", "kind": "nested_object", "depth": 100000,
         "key": "k", "leaf": "0", "expect": "accept", "cleanup": "success"},
        {"id": "parse-deep-array-100000-trailing", "surface": "parse_exact", "kind": "nested_array", "depth": 100000,
         "leaf": "0", "trailing": " x", "expect": "json_syntax", "cleanup": "error"},
        {"id": "parse-deep-array-100000-unclosed", "surface": "parse_exact", "kind": "nested_array", "depth": 100000,
         "leaf": "0", "omit_closers": 1, "expect": "json_syntax", "cleanup": "error"},
        {"id": "parse-large-wide-object-64mib", "surface": "parse_exact", "kind": "wide_object_long_keys",
         "keys": 65536, "key_bytes": 1020, "min_bytes": 67108864, "expect": "accept", "max_seconds": 10,
         "cleanup": "success"},
        {"id": "parse-wide-object-100000", "surface": "parse_exact", "kind": "wide_object", "keys": 100000,
         "expect": "accept", "max_seconds": 10, "cleanup": "success"},
        {"id": "current-deep-array-100000", "surface": "current_json", "kind": "nested_array", "depth": 100000,
         "leaf": "0", "expect": "accept", "cleanup": "success"},
        {"id": "current-deep-object-100000", "surface": "current_json", "kind": "nested_object", "depth": 100000,
         "key": "k", "leaf": "1.5", "numeric_kind_leaf": "decimal", "expect": "accept", "cleanup": "success"},
        {"id": "current-deep-array-100000-minus-zero", "surface": "current_json", "kind": "nested_array",
         "depth": 100000, "leaf": "-0", "expect": "integer_token", "cleanup": "error"},
        {"id": "current-large-wide-object-64mib", "surface": "current_json", "kind": "wide_object_long_keys",
         "keys": 65536, "key_bytes": 1020, "min_bytes": 67108864, "expect": "accept", "max_seconds": 10,
         "cleanup": "success"},
        {"id": "current-wide-object-100000", "surface": "current_json", "kind": "wide_object", "keys": 100000,
         "expect": "accept", "max_seconds": 10, "cleanup": "success"},
        {"id": "parse-large-wide-object-64mib-late-duplicate", "surface": "parse_exact",
         "kind": "wide_object_long_keys_late_duplicate", "keys": 65536, "key_bytes": 1020,
         "duplicate_key_index": 0, "min_bytes": 67108864, "expect": "duplicate_key", "max_seconds": 10,
         "cleanup": "error"},
        {"id": "current-large-wide-object-64mib-late-duplicate", "surface": "current_json",
         "kind": "wide_object_long_keys_late_duplicate", "keys": 65536, "key_bytes": 1020,
         "duplicate_key_index": 0, "min_bytes": 67108864, "expect": "duplicate_key", "max_seconds": 10,
         "cleanup": "error"},
    ]
    finish_generated_inputs(generated_inputs)
    for row in generated_inputs:
        if row["expect"] != "accept" or row["kind"] not in ("nested_array", "nested_object"):
            continue
        row["leaf_returns"] = reference_leaf(row)
    return {
        "fixture_id": "pm.bootstrap.fixture.exact_json", "fixture_version": FIXTURE_VERSION,
        "plan_head": plan_head(root),
        "sources": sources(root, ["scripts/pm_event_numbers.py", "scripts/pm_event_numbers_corpus.py",
                                  "Plans/event_number_recipe_corpus.json"]),
        "guide": EXACT_JSON_GUIDE,
        "value_forms": {"str": "JSON string", "bool": "JSON true/false", "null": "{\"null\": true} is JSON null",
                        "num": "number token exactly as written, with integer = token has no fraction or exponent",
                        "int": "exact integer as a decimal string (current_json and integer results)",
                        "dec": "non-integer number token exactly as written, with its kind (float unless declared at that path)",
                        "arr": "array in order", "obj": "object as [key, value] pairs in input order"},
        "case_count": len(cases), "cases": cases, "excluded": excluded,
        "generated_inputs": generated_inputs,
    }


def backoff_payload(root: Path) -> dict[str, Any]:
    from pm_event_numbers import Refusal, loads_current_json
    import pm_executor_event_semantics as semantics

    fixtures = json.loads((root / "Plans/executor_event_contract_fixtures.json").read_text(encoding="utf-8"))
    family = {case["case"]: case for case in fixtures["cases"] if case["event_type"] == BACKOFF_FAMILY}
    positive = family["positive"]["payload"]

    def reference(raw: str) -> str:
        try:
            payload = loads_current_json(raw)
            semantics.schema_validate(BACKOFF_SCHEMA, payload)
            semantics.admit_integer_slots(BACKOFF_SCHEMA, payload)
            observed = semantics.instant(payload["ts"], backoff=True)
            until = semantics.instant(payload["backoff_until_utc"], backoff=True)
        except (Refusal, ValueError, KeyError, TypeError):
            return "reject"
        if payload["failure_class"] in ("graph_integrity", "verification_failed", "reviewer_findings", "quota_exceeded"):
            return "reject"
        return "reject" if until < observed else "accept"

    def raw_with(changes: dict[str, Any], drop: tuple[str, ...] = ()) -> str:
        payload = copy.deepcopy(positive)
        for key in drop:
            payload.pop(key)
        payload.update(changes)
        return json.dumps(payload, ensure_ascii=False)

    def raw_slot(field: str, token: str) -> str:
        text = raw_with({})
        old = f'"{field}": 1,'
        if text.count(old) != 1:
            raise SystemExit(f"{field}: the positive payload does not hold it once as 1")
        return text.replace(old, f'"{field}": {token},')

    cases = []
    for name, field in PLAN_PAYLOAD_CASES.items():
        source = family[name]
        raw = json.dumps(source["payload"], ensure_ascii=False)
        actual = reference(raw)
        if actual != source["expected"]:
            raise SystemExit(f"plan case {name} expects {source['expected']}, reference gives {actual}")
        row = {"id": "plan-" + name, "raw": raw, "expect": source["expected"], "origin": "plan_fixture"}
        if field:
            row["defect_field"] = field
        cases.append(row)
    for field in sorted(positive):
        name = "missing_" + field
        raw = json.dumps(family[name]["payload"], ensure_ascii=False)
        cases.append({"id": "plan-" + name, "raw": raw, "expect": family[name]["expected"],
                      "defect_field": field, "origin": "plan_fixture"})
    authored = {
        "schema-version-2": ({"schema_version": "2.0.0"}, "schema_version"),
        "schema-version-number": ({"schema_version": 1}, "schema_version"),
        "empty-project-id": ({"project_id": ""}, "project_id"),
        "empty-node-id": ({"node_id": ""}, "node_id"),
        "empty-run-id": ({"run_id": ""}, "run_id"),
        "empty-attempt-id": ({"attempt_id": ""}, "attempt_id"),
        "attempt-id-number": ({"attempt_id": 7}, "attempt_id"),
        "retry-count-negative": ({"retry_count": -1}, "retry_count"),
        "retry-count-zero": ({"retry_count": 0}, None),
        "sequence-zero": ({"event_sequence": 0}, None),
        "sequence-uint64-max": ({"event_sequence": 18446744073709551615}, None),
        "sequence-beyond-uint64": ({"event_sequence": 18446744073709551616}, None),
        "replan-generation-zero": ({"replan_generation": 0}, None),
        "replan-generation-negative": ({"replan_generation": -1}, "replan_generation"),
        "failure-class-uppercase": ({"failure_class": "PROVIDER_TRANSIENT"}, "failure_class"),
        "failure-class-storage-io": ({"failure_class": "storage_io"}, None),
        "failure-class-graph-integrity": ({"failure_class": "graph_integrity"}, "failure_class"),
        "failure-class-space-padded": ({"failure_class": " provider_transient "}, "failure_class"),
        "ts-offset": ({"ts": "2026-11-04T12:00:00+00:00"}, "ts"),
        "ts-lowercase-z": ({"ts": "2026-11-04T12:00:00z"}, "ts"),
        "ts-lowercase-t": ({"ts": "2026-11-04t12:00:00Z"}, "ts"),
        "ts-leap-second": ({"ts": "2016-12-31T23:59:60Z", "backoff_until_utc": "2017-01-01T00:00:00Z"}, "ts"),
        "ts-feb-30": ({"ts": "2026-02-30T12:00:00Z"}, "ts"),
        "ts-leap-second-fraction": ({"ts": "2016-12-31T23:59:60.5Z", "backoff_until_utc": "2017-01-01T00:00:00Z"},
                                    "ts"),
        "until-lowercase-t": ({"backoff_until_utc": "2026-11-04t12:00:01Z"}, "backoff_until_utc"),
        "until-offset": ({"backoff_until_utc": "2026-11-04T12:00:00+00:00"}, "backoff_until_utc"),
        "until-lowercase-z": ({"backoff_until_utc": "2026-11-04T12:00:00z"}, "backoff_until_utc"),
        "until-trailing-lf": ({"backoff_until_utc": "2026-11-04T12:00:00Z\n"}, "backoff_until_utc"),
        "until-feb-30": ({"backoff_until_utc": "2026-02-30T12:00:00Z"}, "backoff_until_utc"),
        "until-feb-30-isolated": ({"ts": "2026-02-28T12:00:00Z", "backoff_until_utc": "2026-02-30T12:00:00Z"},
                                  "backoff_until_utc"),
        "until-leap-second": ({"ts": "2016-12-31T23:59:59Z", "backoff_until_utc": "2016-12-31T23:59:60Z"},
                              "backoff_until_utc"),
        "until-leap-second-fraction": ({"ts": "2016-12-31T23:59:59Z",
                                        "backoff_until_utc": "2016-12-31T23:59:60.5Z"}, "backoff_until_utc"),
        "until-later": ({"backoff_until_utc": "2026-11-04T12:00:04Z"}, None),
        "until-unequal-width-later": ({"ts": "2026-11-04T12:00:00.11Z",
                                       "backoff_until_utc": "2026-11-04T12:00:00.9Z"}, None),
        "until-unequal-width-earlier": ({"ts": "2026-11-04T12:00:00.9Z",
                                         "backoff_until_utc": "2026-11-04T12:00:00.11Z"}, "backoff_until_utc"),
        "until-zero-fraction-equal": ({"ts": "2026-11-04T12:00:00.0Z",
                                      "backoff_until_utc": "2026-11-04T12:00:00Z"}, None),
        "until-zero-fraction-equal-reversed": ({"ts": "2026-11-04T12:00:00Z",
                                                "backoff_until_utc": "2026-11-04T12:00:00.0Z"}, None),
        "until-point-one-before-no-fraction": ({"ts": "2026-11-04T12:00:00.1Z",
                                                "backoff_until_utc": "2026-11-04T12:00:00Z"}, "backoff_until_utc"),
        "until-fraction-later": ({"ts": "2026-11-04T12:00:00.1000000000000000000001Z",
                                  "backoff_until_utc": "2026-11-04T12:00:00.1000000000000000000002Z"}, None),
        "until-fraction-earlier": ({"ts": "2026-11-04T12:00:00.1000000000000000000002Z",
                                    "backoff_until_utc": "2026-11-04T12:00:00.1000000000000000000001Z"},
                                   "backoff_until_utc"),
        "until-trailing-zero-equal": ({"ts": "2026-11-04T12:00:00.5Z",
                                       "backoff_until_utc": "2026-11-04T12:00:00.500Z"}, None),
        "until-trailing-zero-equal-reversed": ({"ts": "2026-11-04T12:00:00.500Z",
                                                "backoff_until_utc": "2026-11-04T12:00:00.5Z"}, None),
        "until-leading-zero-fraction-earlier": ({"ts": "2026-11-04T12:00:00.5Z",
                                                  "backoff_until_utc": "2026-11-04T12:00:00.05Z"},
                                                 "backoff_until_utc"),
        "until-leading-zero-fraction-later": ({"ts": "2026-11-04T12:00:00.05Z",
                                                "backoff_until_utc": "2026-11-04T12:00:00.5Z"}, None),
        "until-next-day": ({"ts": "2026-12-31T23:59:59.9Z", "backoff_until_utc": "2027-01-01T00:00:00Z"}, None),
        "distinct-readback": ({"project_id": "project-distinct", "run_id": "run-distinct", "node_id": "node-distinct",
                                 "attempt_id": "attempt-distinct", "event_sequence": 7, "retry_count": 2,
                                 "replan_generation": 3, "failure_class": "rate_limited",
                                 "ts": "2026-11-04T12:00:01Z", "backoff_until_utc": "2026-11-04T12:00:02Z"}, None),
        "sequence-negative": ({"event_sequence": -1}, "event_sequence"),
        "sequence-1e40": ({"event_sequence": 10**40}, None),
        "retry-count-1e40": ({"retry_count": 10**40}, None),
        "replan-generation-1e40": ({"replan_generation": 10**40}, None),
        "project-id-escaped-newline": ({"project_id": "project\nid"}, None),
        "project-id-whitespace-only": ({"project_id": " "}, None),
        "run-id-whitespace-bearing": ({"run_id": " run id "}, None),
        "attempt-id-non-ascii-trailing-space": ({"attempt_id": "attempt-π "}, None),
        **{"non-string-" + field.replace("_", "-"): ({field: 7}, field)
           for field in ("project_id", "run_id", "node_id", "ts", "backoff_until_utc", "failure_class")},
    }
    digit100_low = "0" * 99 + "1"
    digit100_high = "0" * 99 + "2"
    ts_low = "2026-11-04T12:00:00." + digit100_low + "Z"
    ts_high = "2026-11-04T12:00:00." + digit100_high + "Z"
    authored["until-digit-100-earlier"] = ({"ts": ts_high, "backoff_until_utc": ts_low}, "backoff_until_utc")
    authored["until-digit-100-later"] = ({"ts": ts_low, "backoff_until_utc": ts_high}, None)
    for failure_class in ("structured_output_invalid", "verification_failed", "reviewer_findings", "auth_expired",
                          "quota_exceeded", "rate_limited"):
        authored["failure-class-" + failure_class.replace("_", "-")] = ({"failure_class": failure_class}, "failure_class")
    for name, (changes, field) in authored.items():
        raw = raw_with(changes)
        row = {"id": "authored-" + name, "raw": raw, "expect": reference(raw), "origin": "authored_reference"}
        if field:
            row["defect_field"] = field
        cases.append(row)
    def reordered_escaped(changes: dict[str, Any]) -> str:
        payload = copy.deepcopy(positive)
        payload.update(changes)
        text = json.dumps(dict(reversed(list(payload.items()))), ensure_ascii=False)
        for old, new in (('"ts": "' + payload["ts"] + '"', '"\\u0074s": "' + payload["ts"] + '"'),
                         ('"backoff_until_utc": "' + payload["backoff_until_utc"] + '"',
                          '"backoff_until_utc": "' + payload["backoff_until_utc"].replace("T", "\\u0054", 1) + '"')):
            if text.count(old) != 1:
                raise SystemExit(f"reordered payload does not hold {old} once")
            text = text.replace(old, new)
        if json.loads(text) != payload or list(json.loads(text)) != list(reversed(list(payload))):
            raise SystemExit("reordered escaped payload does not decode to the reversed distinct payload")
        return text

    raw_cases = {
        "distinct-readback-reordered-escaped": (reordered_escaped(authored["distinct-readback"][0]), None),
        "retry-count-float": (raw_with({}).replace('"retry_count": 1', '"retry_count": 1.0'), "retry_count"),
        "retry-count-exponent": (raw_with({}).replace('"retry_count": 1', '"retry_count": 1e0'), "retry_count"),
        "retry-count-bool": (raw_with({"retry_count": True}), "retry_count"),
        "retry-count-string": (raw_with({"retry_count": "1"}), "retry_count"),
        "sequence-minus-zero": (raw_with({}).replace('"event_sequence": 1', '"event_sequence": -0'), "event_sequence"),
        "retry-count-minus-zero": (raw_with({}).replace('"retry_count": 1', '"retry_count": -0'), "retry_count"),
        "replan-generation-minus-zero": (raw_with({}).replace('"replan_generation": 1', '"replan_generation": -0'),
                                         "replan_generation"),
        **{f"{slot_name}-{type_name}": (raw_slot(field, token), field)
           for slot_name, field in (("sequence", "event_sequence"), ("replan-generation", "replan_generation"))
           for type_name, token in (("float", "1.0"), ("exponent", "1e0"), ("bool", "true"), ("string", '"1"'))},
        "duplicate-key": (raw_with({})[:-1] + ', "retry_count": 2}', None),
        "not-an-object": ("[" + raw_with({}) + "]", None),
        "trailing-bytes": (raw_with({}) + " x", None),
    }
    for name, (raw, field) in raw_cases.items():
        row = {"id": "authored-" + name, "raw": raw, "expect": reference(raw), "origin": "authored_reference"}
        if field:
            row["defect_field"] = field
        cases.append(row)
    for row in cases:
        if row["expect"] == "accept":
            row.pop("defect_field", None)
    generated_inputs = [
        {"id": "payload-deep-unknown-100000", "kind": "payload_nested_unknown", "depth": 100000,
         "base_case": "plan-positive", "unknown_field": "nested", "expect": "reject", "defect_field": "nested",
         "cleanup": "error"},
        {"id": "payload-large-64mib", "kind": "payload_padded", "base_case": "plan-positive",
         "min_bytes": 67108864, "expect": "accept", "cleanup": "success"},
        {"id": "payload-large-64mib-last-padding-x", "kind": "payload_padded", "base_case": "plan-positive",
         "min_bytes": 67108864, "last_padding_byte": "x", "expect": "reject", "cleanup": "error"},
        {"id": "payload-wide-unknown-100000", "kind": "payload_wide_unknown", "keys": 100000,
         "base_case": "plan-positive", "unknown_field": "nested", "expect": "reject", "defect_field": "nested",
         "max_seconds": 10, "cleanup": "error"},
        {"id": "payload-deep-unknown-100000-malformed", "kind": "payload_nested_unknown", "depth": 100000,
         "omit_closers": 1, "base_case": "plan-positive", "unknown_field": "nested", "expect": "reject",
         "cleanup": "error"},
        {"id": "payload-fraction-digit-129-later", "kind": "payload_timestamp_pair", "base_case": "plan-positive",
         "date_time": "2026-11-04T12:00:00", "fraction_digits": 256, "difference_digit": 129, "ts_digit": "1",
         "until_digit": "2", "expect": "accept", "cleanup": "success"},
        {"id": "payload-fraction-digit-129-earlier", "kind": "payload_timestamp_pair", "base_case": "plan-positive",
         "date_time": "2026-11-04T12:00:00", "fraction_digits": 256, "difference_digit": 129, "ts_digit": "2",
         "until_digit": "1", "expect": "reject", "defect_field": "backoff_until_utc", "cleanup": "error"},
    ]
    base_cases = {row["id"]: row["raw"] for row in cases}
    finish_generated_inputs(generated_inputs, base_cases)
    for row in generated_inputs:
        if row["kind"] not in ("payload_padded", "payload_timestamp_pair"):
            continue
        built = build_generated_input(row, base_cases).decode("utf-8")
        actual = reference(built)
        if actual != row["expect"]:
            raise SystemExit(f"{row['id']}: generated input expects {row['expect']}, reference gives {actual}")
    return {
        "fixture_id": "pm.bootstrap.fixture.backoff_started_payload", "fixture_version": FIXTURE_VERSION,
        "guide": {
            "rows": "Each row: parse(raw as UTF-8 bytes). expect 'accept' means Ok; 'reject' means Err whose field() "
                    "equals the row's defect_field, or is None when the row has no defect_field. Each test reads "
                    "every row it is responsible for and asserts how many it read.",
            "generated": GENERATED_GUIDE,
            "generated:payload_nested_unknown": "Take the exact raw bytes of base_case, remove the final '}', append "
                    "',\"nested\":', then '[' repeated depth times, '0', ']' repeated depth times, and finally '}'. "
                    "If omit_closers is present, omit that many closing brackets from the end of the nested value.",
            "generated:payload_padded": "Take the exact raw bytes of base_case and insert ASCII space bytes 0x20 "
                    "immediately before the final '}' until the input is exactly min_bytes bytes. If last_padding_byte is present, "
                    "replace the final padding byte with it.",
            "generated:payload_timestamp_pair": "Build the fraction F: the ASCII digit pattern 1234567890 repeated "
                    "and truncated to exactly fraction_digits digits. The ts value is date_time, '.', F with its digit "
                    "at 1-based position difference_digit replaced by ts_digit, then 'Z'; the backoff_until_utc value "
                    "is built the same way with until_digit, so the two differ only at that fraction digit. Take the "
                    "exact raw text of base_case; it holds the text '\"ts\": \"' exactly once and the text "
                    "'\"backoff_until_utc\": \"' exactly once. Replace the characters after each of those, up to "
                    "the next '\"', with that field's built value, and change nothing else.",
            "generated:payload_wide_unknown": "Take the exact raw bytes of base_case, remove the final '}', append "
                    "',\"nested\":', then one object with keys k00000000, k00000001 and so on in ascending index "
                    "order through keys - 1, every value 0, no whitespace, commas between members and braces at the "
                    "ends, and finally '}'.",
        },
        "plan_head": plan_head(root),
        "sources": sources(root, [BACKOFF_SCHEMA, "Plans/executor_event_contract_fixtures.json",
                                  "scripts/pm_executor_event_semantics.py", "scripts/pm_event_numbers.py",
                                  "scripts/pm_event_datetime.py"]),
        "case_count": len(cases), "cases": cases,
        "generated_inputs": generated_inputs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the hand-made WorkNodes' fixtures from the plan's reference checkers.")
    parser.add_argument("--root", type=Path, default=Path("/mnt/Cursor/PuppetMaster"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, default=None,
                        help="folder that holds the temporary repinned plan copy (default: the system temporary folder)")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.scratch is not None:
        args.scratch.mkdir(parents=True, exist_ok=True)
    temporary = tempfile.TemporaryDirectory(dir=args.scratch)
    try:
        repinned_root = prepare_repinned_copy(root, Path(temporary.name))
        args.out.mkdir(parents=True, exist_ok=True)
        written = {}
        for name, build in (("event_time_cases.json", event_time), ("exact_json_cases.json", exact_json),
                            ("backoff_started_payload_cases.json", backoff_payload)):
            document = build(root, repinned_root) if name == "event_time_cases.json" else build(root)
            written[name] = {"sha256": write(args.out, name, document), "cases": document["case_count"],
                             "excluded": len(document.get("excluded", []))}
        print(json.dumps(written, indent=1))
        return 0
    finally:
        temporary.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
