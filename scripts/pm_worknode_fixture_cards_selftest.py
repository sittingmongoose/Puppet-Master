#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts/pm_worknode_fixture_cards.py"
PLANS = Path("/home/sittingmongoose/pm-worktrees/plans-29b05adb99-newformat")
PACKETS = Path("/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/newformat/arm2")
COVERAGE = Path("/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/quote-coverage")
DESCRIPTION = (
    "Red-first self-test for the fixture-file cards of the WorkNode compiler. It copies the arm2 packets, scores "
    "their packet text with quote_coverage.py before and after the fixture_cards module appends its cards, and "
    "requires every fixture-class segment the lead located in a visible fixture file to read absent before the "
    "cards and present after them, with no other segment losing presence; it names the three segments no card can "
    "reach because the draft joined three code lines with slashes in an order the fixture does not carry and checks "
    "that each of those codes is still printed on its own; and it checks that the module adds nothing for a packet "
    "that already prints the rows, nothing for a WorkNode whose units the plan does not hold, one summary line for "
    "a large fixture, one summary plus the entries the packet names for a large fixture, and no cards past the "
    "byte budget. Print the verdicts as JSON; exit 0 when every case "
    "passes, 1 otherwise."
)
UNREACHABLE = {
    '"expected_code": "frame_caps" / "expected_code": "reserved_nonzero" / "expected_code": "duplicate_header_envelope_identity"': (
        "the draft joined three code lines with ' / ' in an order that is neither the fixture's first-occurrence "
        "order (reserved_nonzero precedes frame_caps) nor its case order; each code is printed by its own row"
    )
}
CASES = (
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "frame_caps"'),
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "frame_caps"'),
    ("WN-G-002", "efc2984540dc333f", '"id": "huge_declared_payload"'),
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "frame_caps"'),
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "prefix_truncated"'),
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "frame_truncated"'),
    ("WN-G-002", "efc2984540dc333f", '"expected_class": "Corrupt", "expected_code": "frame_truncated"'),
    (
        "WN-G-002",
        "358b6a9e9c696f4e",
        '"base_frame_sha256": "b1e6b266ff862f34128b7862f3ea5ec4cf5946ab2542f2beeb3059faa4b5948a"',
    ),
    ("WN-G-004", "9156f625be218921", '"expected_class": "Corrupt", "expected_code": "frame_caps"'),
    (
        "WN-G-001",
        "f42942a3ab9e04c8",
        '"expected_code": "frame_caps" / "expected_code": "reserved_nonzero" '
        '/ "expected_code": "duplicate_header_envelope_identity"',
    ),
    (
        "WN-G-001",
        "ef1f838cf8edd19e",
        '"expected_code": "frame_caps" / "expected_code": "reserved_nonzero" '
        '/ "expected_code": "duplicate_header_envelope_identity"',
    ),
    (
        "WN-G-001",
        "57f5867aedf9c5f7",
        '"expected_code": "frame_caps" / "expected_code": "reserved_nonzero" '
        '/ "expected_code": "duplicate_header_envelope_identity"',
    ),
)


def load_module():
    spec = importlib.util.spec_from_file_location("pm_worknode_fixture_cards", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(scorer, findings, packets, out):
    result = subprocess.run(
        ["python3", "-I", str(scorer), "score", "--findings", str(findings), "--packets", str(packets), "--out", str(out)],
        capture_output=True,
        text=True,
        check=False,
    )
    if not out.is_file():
        raise RuntimeError("quote_coverage wrote no output: " + (result.stderr or result.stdout)[-400:])
    rows = {}
    with out.open(encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            rows[record["finding_key"]] = record
    return rows


def segment_status(scored, worknode_id, text, normalize):
    record = None
    for candidate in scored.values():
        if candidate["worknode_id"] != worknode_id:
            continue
        if any(normalize(segment["text"]) == normalize(text) for segment in candidate["segments"]):
            record = candidate
            break
    if record is None:
        return None
    for segment in record["segments"]:
        if normalize(segment["text"]) == normalize(text):
            return segment["status"]
    return None


def write_skeleton(path, worknode_id, read_set, unit_ids):
    document = {
        "schema_id": "pm.worknode.v1",
        "worknode_id": worknode_id,
        "request": {
            "read_set": list(read_set),
            "implementation_surfaces": [],
            "source_plan_unit_ids": list(unit_ids),
            "source_acceptance_unit_ids": [],
        },
        "unit_parts": [{"plan_unit_id": unit, "coverage": "whole", "covers": "the whole unit", "leftover": None} for unit in unit_ids],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=1), encoding="utf-8")
    return path


def case_red_first(module, scratch, scorer, findings, packets, plans):
    problems = []
    bare = scratch / "arm2-bare"
    cards = scratch / "arm2-cards"
    shutil.copytree(packets, bare)
    shutil.copytree(packets, cards)
    baseline = score(scorer, findings, bare, scratch / "bare.jsonl")
    appended = {}
    for packet in sorted(cards.glob("*/WN-*.context.md")):
        skeleton = packet.parent / (packet.name[: -len(".context.md")] + ".json")
        worknode_id = packet.name.split(".")[0]
        produced = module.fixture_cards(plans, skeleton, packet)
        text = module.render_cards(produced)
        appended[worknode_id] = (produced, text)
        if text:
            with packet.open("a", encoding="utf-8") as handle:
                handle.write(text if text.endswith("\n") else text + "\n")
    after = score(scorer, findings, cards, scratch / "cards.jsonl")
    reachable = 0
    unreachable = 0
    for worknode_id, finding_key, text in CASES:
        before = segment_status(baseline, worknode_id, text, module.normalize)
        later = segment_status(after, worknode_id, text, module.normalize)
        if before is None or later is None:
            problems.append("segment not scored: " + worknode_id + " " + finding_key + " " + text[:60])
            continue
        if text in UNREACHABLE:
            unreachable += 1
            if before != "absent":
                problems.append("unreachable segment was already present: " + text[:60])
            if later != "absent":
                problems.append("unreachable segment unexpectedly present: " + text[:60])
            labelled = module.normalize(appended[worknode_id][1])
            for code in re.findall(r'"expected_code": "([a-z_]+)"', text):
                if module.normalize('"expected_code": "' + code + '"') not in labelled:
                    problems.append("cards do not print code " + code + " for " + worknode_id)
            continue
        if before != "absent":
            problems.append("segment was not absent before the cards: " + worknode_id + " " + text[:60])
        if later != "present":
            problems.append("segment did not read present after the cards: " + worknode_id + " " + text[:60])
        if later == "present":
            reachable += 1
    for finding_key, record in after.items():
        for index, segment in enumerate(record["segments"]):
            if segment["status"] != "present":
                continue
            previous = baseline.get(finding_key)
            if previous is None:
                continue
            earlier = previous["segments"][index]["status"] if index < len(previous["segments"]) else None
            known = {module.normalize(text) for _, _, text in CASES}
            if earlier == "absent" and module.normalize(segment["text"]) not in known:
                problems.append("a segment outside the fixture class turned present: " + segment["text"][:60])
    return problems, reachable, unreachable


def case_printed_unit(module, scratch):
    problems = []
    root = scratch / "printed-root"
    fixture = root / "Plans" / "demo_fixtures.json"
    fixture.parent.mkdir(parents=True, exist_ok=True)
    fixture.write_text(
        json.dumps(
            {
                "schema_id": "pm.demo.fixtures.v1",
                "cases": [
                    {"id": "cap_over_header", "length": 2089, "expected_class": "Corrupt", "expected_code": "frame_caps"},
                    {"id": "short_prefix", "length": 47, "expected_class": "Corrupt", "expected_code": "prefix_truncated"},
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    skeleton = write_skeleton(scratch / "printed" / "WN-X-001.json", "WN-X-001", ["Plans/demo_fixtures.json"], [])
    packet = scratch / "printed" / "WN-X-001.context.md"
    packet.write_text("### brief\n\nNo rows here yet.\n", encoding="utf-8")
    produced = module.fixture_cards(root, skeleton, packet)
    if not any(card["kind"] == "row" for card in produced):
        problems.append("the module printed no row for a fixture the read set names")
    printed = packet.read_text(encoding="utf-8") + module.render_cards(produced)
    packet.write_text(printed, encoding="utf-8")
    again = module.fixture_cards(root, skeleton, packet)
    if again:
        problems.append("the module added " + str(len(again)) + " cards to a packet that already prints the rows")
    return problems


def case_unlisted_unit(module, scratch, plans):
    problems = []
    skeleton = write_skeleton(scratch / "unlisted" / "WN-Z-999.json", "WN-Z-999", [], ["ZZ-999"])
    packet = scratch / "unlisted" / "WN-Z-999.context.md"
    packet.write_text("### brief\n\nNothing about a fixture file or a plan unit.\n", encoding="utf-8")
    produced = module.fixture_cards(plans, skeleton, packet)
    if produced:
        problems.append("the module added " + str(len(produced)) + " cards for a WorkNode the plan does not hold")
    return problems


def case_large_fixture(module, scratch):
    problems = []
    root = scratch / "large-root"
    fixture = root / "Plans" / "big_fixtures.json"
    fixture.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_id": "pm.big.fixtures.v1",
        "cases": [
            {"id": "case_" + str(index), "length": index + 4, "expected_code": "ok"} for index in range(3)
        ],
        "blob": "x" * (5 * 1024 * 1024),
    }
    fixture.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    size = fixture.stat().st_size
    digest = hashlib.sha256(fixture.read_bytes()).hexdigest()
    skeleton = write_skeleton(scratch / "large" / "WN-X-002.json", "WN-X-002", ["Plans/big_fixtures.json"], [])
    packet = scratch / "large" / "WN-X-002.context.md"
    packet.write_text("### brief\n\nNo row of this fixture is named here.\n", encoding="utf-8")
    produced = module.fixture_cards(root, skeleton, packet)
    if len(produced) != 1:
        problems.append("expected one summary card for a large fixture, got " + str(len(produced)))
    else:
        card = produced[0]
        if card["kind"] != "summary":
            problems.append("large fixture card is not a summary: " + card["kind"])
        if str(size) not in card["text"]:
            problems.append("summary does not carry the fixture size")
        if digest not in card["text"]:
            problems.append("summary does not carry the fixture sha256")
        if card["bytes"] > 500:
            problems.append("summary card is " + str(card["bytes"]) + " bytes")
    packet.write_text("### brief\n\nThe unit names the row case_2.\n", encoding="utf-8")
    produced = module.fixture_cards(root, skeleton, packet)
    entries = [card for card in produced if card["kind"] == "entry"]
    if len(entries) != 1:
        problems.append("expected one named entry for a large fixture, got " + str(len(entries)))
    elif '"id": "case_2"' not in entries[0]["text"]:
        problems.append("the named entry does not carry the row: " + entries[0]["text"][:80])
    if not any(card["kind"] == "summary" for card in produced):
        problems.append("the named entry came without its summary card")
    return problems


def case_budget(module, scratch, plans):
    problems = []
    skeleton = PACKETS / "b-g" / "WN-G-002.json"
    packet = PACKETS / "b-g" / "WN-G-002.context.md"
    produced = module.fixture_cards(plans, skeleton, packet, budget_bytes=1200)
    total = sum(card["bytes"] for card in produced)
    if total > 1400:
        problems.append("cards spent " + str(total) + " bytes against a 1200 byte budget")
    summaries = [card for card in produced if card["kind"] == "summary"]
    if not summaries:
        problems.append("no summary card under the budget")
    elif "left unprinted" not in summaries[0]["text"]:
        problems.append("summary does not count the rows left unprinted")
    return problems


def run(plans, packets, scorer, findings):
    module = load_module()
    scratch = Path(tempfile.mkdtemp(prefix="fixture-cards-selftest-", dir=os.environ.get("TMPDIR")))
    verdicts = []
    try:
        for case_id, work in (
            ("fixture-segments-red-first", lambda: case_red_first(module, scratch, scorer, findings, packets, plans)),
            ("nothing-for-a-printed-unit", lambda: case_printed_unit(module, scratch)),
            ("nothing-for-an-unlisted-unit", lambda: case_unlisted_unit(module, scratch, plans)),
            ("one-summary-line-for-a-large-fixture", lambda: case_large_fixture(module, scratch)),
            ("no-cards-past-the-budget", lambda: case_budget(module, scratch, plans)),
        ):
            try:
                outcome = work()
            except Exception as error:
                verdicts.append({"id": case_id, "status": "fail", "problems": [type(error).__name__ + ": " + str(error)]})
                continue
            if case_id == "fixture-segments-red-first":
                problems, reachable, unreachable = outcome
                verdicts.append(
                    {
                        "id": case_id,
                        "status": "fail" if problems else "pass",
                        "segments_reached": reachable,
                        "segments_named_unreachable": unreachable,
                        "problems": problems,
                    }
                )
                continue
            verdicts.append({"id": case_id, "status": "fail" if outcome else "pass", "problems": outcome})
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    failed = [verdict["id"] for verdict in verdicts if verdict["status"] == "fail"]
    return {
        "status": "fail" if failed else "pass",
        "module": str(MODULE_PATH),
        "plans": str(plans),
        "packets": str(packets),
        "cases": len(verdicts),
        "passed": len(verdicts) - len(failed),
        "failed": failed,
        "verdicts": verdicts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=DESCRIPTION, allow_abbrev=False)
    parser.add_argument("--plans", type=Path, default=PLANS, help="plans root the module reads")
    parser.add_argument("--packets", type=Path, default=PACKETS, help="packet folder holding the a, b-g and b-p sets")
    parser.add_argument("--scorer", type=Path, default=COVERAGE / "quote_coverage.py", help="quote_coverage.py")
    parser.add_argument("--findings", type=Path, default=COVERAGE / "findings.jsonl", help="the 72 findings")
    arguments = parser.parse_args()
    result = run(arguments.plans, arguments.packets, arguments.scorer, arguments.findings)
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
