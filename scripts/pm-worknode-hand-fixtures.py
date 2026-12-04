#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

FIXTURE_VERSION = "2"
NUMBER_OPS = ("token", "slot", "integer", "uint64", "boolean", "parse", "parse_token",
              "current_json", "current_json_slot", "json_number")
BACKOFF_SCHEMA = "Plans/event_payload_run_node_backoff_started.schema.json"
BACKOFF_FAMILY = "run.node_backoff_started"
PLAN_PAYLOAD_CASES = {
    "positive": None, "unknown_secret_field": "secret", "invalid_failure_class": "failure_class",
    "F7-shape-LF-ts": "ts", "F10-shape-valid-clock-backoff-before-observation": "backoff_until_utc",
}
TIME_EDGES = (
    "0000-01-01T00:00:00Z", "0000-02-29T00:00:00Z", "1900-02-29T00:00:00Z", "2000-02-29T00:00:00Z",
    "2100-02-29T00:00:00Z", "2026-04-31T00:00:00Z", "2026-13-01T00:00:00Z", "2026-00-10T00:00:00Z",
    "2016-12-31T23:59:60Z", "2016-12-31T23:59:60z", "2016-12-31T23:59:60+00:00", "2017-01-01T08:59:60+09:00",
    "2016-12-31T15:59:60-08:00", "2015-06-30T23:59:60Z", "2026-06-30T23:59:60Z", "2016-12-31T23:58:60Z",
    "2026-01-01T00:00:00.000000000000000000000000000001Z", "2026-01-01T00:00:00.Z", "2026-01-01T00:00:00,5Z",
    "2026-01-01 00:00:00Z", "2026-01-01T00:00:00", "2026-01-01T00:00:00Z\n", " 2026-01-01T00:00:00Z",
    "2026-01-01T24:00:00Z", "2026-01-01T23:60:00Z", "2026-01-01T23:59:61Z", "2026-01-01T00:00:00+24:00",
    "2026-01-01T00:00:00+23:60", "2026-01-01T00:00:00-00:00", "2026-01-01T00:00:00+0000",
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
PARSE_PRECEDENCE = (
    "ff7b", "7b2261223a312c2261223a322c", "5b7b2261223a312c2261223a327d2c",
    "7b2261223a312c2261223a322c2262223a4e614e7d", "5b225c7564383030222c204e614e5d",
    "7b2261223a225c7564383030222c2261223a317d", "5b225c7564383030222c", "225c75643833645c756465303022",
    "7b2261223a312c2261223a32", "5b4e614e2c2030315d", "225c75646330305c756438303022",
)
EVENT_TIME_GUIDE = (
    "Each row: call date_time(value, profile) with the row's profile (event_record -> EventRecord, storage_utc_z -> "
    "StorageUtcZ, coordination_utc_z -> CoordinationUtcZ, legacy_normalization_output -> LegacyNormalizationOutput). "
    "expect 'accept' means Ok(v) with v byte-equal to value; any other expect is the refusal's code() string. Rows "
    "under 'excluded' are not run: the typed signature cannot express them. A test reads every row it is responsible "
    "for and asserts how many it read.")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan_head(root: Path) -> str:
    return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True,
                          capture_output=True, text=True).stdout.strip()


def sources(root: Path, paths: list[str]) -> dict[str, str]:
    return {path: sha256_file(root / path) for path in paths}


def write(out: Path, name: str, document: dict[str, Any]) -> str:
    ids = [case["id"] for case in document["cases"]]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"{name}: duplicate case ids")
    target = out / name
    target.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return sha256_file(target)


def event_time(root: Path) -> dict[str, Any]:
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
                    "path mixes object keys (strings) and array indexes (numbers); every integer token anywhere in the "
                    "text must pass the current integer token rule, so -0 anywhere refuses integer_token; accept "
                    "returns the neutral tree",
    "current_json_slot": "current_json(raw as UTF-8 bytes, no numeric_kinds), then current_integer_value(value at path, "
                         "bounds); a decimal, string, boolean, null, array or object at the path refuses integer_type",
    "json_number": "JsonNumber::new(token, integer); accept returns num and integer, plus exact_int (the exact integer, "
                   "so -0 gives 0) when integer is true",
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
    from pm_event_numbers import Refusal, loads_exact
    for position, raw_hex in enumerate(PARSE_PRECEDENCE):
        row = {"id": f"precedence-{position:02d}", "op": "parse", "raw_hex": raw_hex}
        try:
            row["returns"] = neutral_tree(loads_exact(bytes.fromhex(raw_hex)))
            row["expect"] = "accept"
        except Refusal as error:
            row["expect"] = error.reason
        cases.append(row)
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
            observed = semantics.instant(payload["ts"])
            until = semantics.instant(payload["backoff_until_utc"], backoff=True)
        except (Refusal, ValueError, KeyError, TypeError):
            return "reject"
        return "reject" if until < observed else "accept"

    def raw_with(changes: dict[str, Any], drop: tuple[str, ...] = ()) -> str:
        payload = copy.deepcopy(positive)
        for key in drop:
            payload.pop(key)
        payload.update(changes)
        return json.dumps(payload, ensure_ascii=False)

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
        "replan-generation-negative": ({"replan_generation": -1}, "replan_generation"),
        "failure-class-uppercase": ({"failure_class": "PROVIDER_TRANSIENT"}, "failure_class"),
        "failure-class-storage-io": ({"failure_class": "storage_io"}, None),
        "failure-class-graph-integrity": ({"failure_class": "graph_integrity"}, None),
        "ts-offset": ({"ts": "2026-11-04T12:00:00+00:00"}, "ts"),
        "ts-lowercase-z": ({"ts": "2026-11-04T12:00:00z"}, "ts"),
        "ts-lowercase-t": ({"ts": "2026-11-04t12:00:00Z"}, None),
        "ts-leap-second": ({"ts": "2016-12-31T23:59:60Z", "backoff_until_utc": "2017-01-01T00:00:00Z"}, "ts"),
        "ts-feb-30": ({"ts": "2026-02-30T12:00:00Z"}, "ts"),
        "until-lowercase-t": ({"backoff_until_utc": "2026-11-04t12:00:01Z"}, "backoff_until_utc"),
        "until-leap-second": ({"ts": "2016-12-31T23:59:59Z", "backoff_until_utc": "2016-12-31T23:59:60Z"},
                              "backoff_until_utc"),
        "until-later": ({"backoff_until_utc": "2026-11-04T12:00:04Z"}, None),
        "until-fraction-later": ({"ts": "2026-11-04T12:00:00.1000000000000000000001Z",
                                  "backoff_until_utc": "2026-11-04T12:00:00.1000000000000000000002Z"}, None),
        "until-fraction-earlier": ({"ts": "2026-11-04T12:00:00.1000000000000000000002Z",
                                    "backoff_until_utc": "2026-11-04T12:00:00.1000000000000000000001Z"},
                                   "backoff_until_utc"),
        "until-trailing-zero-equal": ({"ts": "2026-11-04T12:00:00.5Z",
                                       "backoff_until_utc": "2026-11-04T12:00:00.500Z"}, None),
        "until-trailing-zero-equal-reversed": ({"ts": "2026-11-04T12:00:00.500Z",
                                                "backoff_until_utc": "2026-11-04T12:00:00.5Z"}, None),
        "until-next-day": ({"ts": "2026-12-31T23:59:59.9Z", "backoff_until_utc": "2027-01-01T00:00:00Z"}, None),
        "sequence-negative": ({"event_sequence": -1}, "event_sequence"),
    }
    for failure_class in ("structured_output_invalid", "verification_failed", "reviewer_findings", "auth_expired",
                          "quota_exceeded", "rate_limited"):
        authored["failure-class-" + failure_class.replace("_", "-")] = ({"failure_class": failure_class}, None)
    for name, (changes, field) in authored.items():
        raw = raw_with(changes)
        row = {"id": "authored-" + name, "raw": raw, "expect": reference(raw), "origin": "authored_reference"}
        if field:
            row["defect_field"] = field
        cases.append(row)
    raw_cases = {
        "retry-count-float": (raw_with({}).replace('"retry_count": 1', '"retry_count": 1.0'), "retry_count"),
        "retry-count-exponent": (raw_with({}).replace('"retry_count": 1', '"retry_count": 1e0'), "retry_count"),
        "retry-count-bool": (raw_with({"retry_count": True}), "retry_count"),
        "retry-count-string": (raw_with({"retry_count": "1"}), "retry_count"),
        "sequence-minus-zero": (raw_with({}).replace('"event_sequence": 1', '"event_sequence": -0'), "event_sequence"),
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
    return {
        "fixture_id": "pm.bootstrap.fixture.backoff_started_payload", "fixture_version": FIXTURE_VERSION,
        "guide": "Each row: parse(raw as UTF-8 bytes). expect 'accept' means Ok; 'reject' means Err whose field() "
                 "equals the row's defect_field, or is None when the row has no defect_field. Each test reads every "
                 "row it is responsible for and asserts how many it read.",
        "plan_head": plan_head(root),
        "sources": sources(root, [BACKOFF_SCHEMA, "Plans/executor_event_contract_fixtures.json",
                                  "scripts/pm_executor_event_semantics.py", "scripts/pm_event_numbers.py",
                                  "scripts/pm_event_datetime.py"]),
        "case_count": len(cases), "cases": cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the hand-made WorkNodes' fixtures from the plan's reference checkers.")
    parser.add_argument("--root", type=Path, default=Path("/mnt/Cursor/PuppetMaster"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / "scripts"))
    args.out.mkdir(parents=True, exist_ok=True)
    written = {}
    for name, build in (("event_time_cases.json", event_time), ("exact_json_cases.json", exact_json),
                        ("backoff_started_payload_cases.json", backoff_payload)):
        document = build(root)
        written[name] = {"sha256": write(args.out, name, document), "cases": document["case_count"],
                         "excluded": len(document.get("excluded", []))}
    print(json.dumps(written, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
