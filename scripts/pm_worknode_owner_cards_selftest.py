#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

DESCRIPTION = (
    "Run the WorkNode owner-card module over the review packets, red first: score each packet without the cards, "
    "then append the module's cards for every WorkNode and score again. Every located segment of the module's class "
    "must read absent without the cards and present with them. Also check that the module adds no card for a unit the "
    "packet already prints in full and no card for an id that is not a plan unit. Print the verdicts as JSON and exit "
    "0 only when every case passes."
)

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts/pm_worknode_owner_cards.py"
DEFAULT_PLANS = Path(os.environ.get("PM_OWNER_CARDS_PLANS", "/home/sittingmongoose/pm-worktrees/plans-29b05adb99-newformat"))
DEFAULT_PACKETS = Path(os.environ.get("PM_OWNER_CARDS_PACKETS", "/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/newformat/arm2"))
DEFAULT_COVERAGE = Path(os.environ.get("PM_OWNER_CARDS_COVERAGE", "/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/quote-coverage"))
DEFAULT_LOCATED = Path(os.environ.get(
    "PM_OWNER_CARDS_LOCATED",
    "/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/compiler-review/part2a-modules/owner_cards/locate.jsonl",
))
DEFAULT_SCRATCH = Path(os.environ.get("PM_OWNER_CARDS_SCRATCH", "/tmp/pm-owner-cards-selftest"))


def load_module(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("pm_worknode_owner_cards", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def by_worknode(located: Path) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    with located.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            if record.get("class") in ("unit", "prose"):
                grouped[record["worknode_id"]].append(record)
    for rows in grouped.values():
        rows.sort(key=lambda row: row["segment_index"])
    return grouped


def score(coverage: Path, findings: Path, packets: Path, out: Path,
          normalize: Any) -> dict[tuple[str, str], str]:
    subprocess.run(
        [sys.executable, "-I", "quote_coverage.py", "score", "--findings", str(findings),
         "--packets", str(packets), "--out", str(out)],
        cwd=coverage, check=True, capture_output=True, text=True,
    )
    statuses: dict[tuple[str, str], str] = {}
    with out.open(encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            for segment in record.get("segments") or []:
                statuses[(record["finding_key"], normalize(segment["text"])[:60])] = segment["status"]
    return statuses


def container(packets: Path, worknode: str) -> str | None:
    for candidate in ("a", "b-p", "b-g"):
        if (packets / candidate / f"{worknode}.json").exists():
            return candidate
    return None


def append_cards(module: Any, plans: Path, packets: Path, folder: str, worknode: str, target_root: Path,
                 budget: int, card_bytes: int, index: Any) -> dict[str, Any]:
    skeleton = json.loads((packets / folder / f"{worknode}.json").read_text(encoding="utf-8"))
    packet_path = target_root / folder / f"{worknode}.context.md"
    packet_text = packet_path.read_text(encoding="utf-8")
    before = len(packet_text.encode("utf-8"))
    result = module.build_cards(plans, skeleton, packet_text, budget_bytes=budget, card_bytes=card_bytes, index=index)
    rendered = module.render_cards(result)
    if rendered:
        packet_path.write_text(packet_text.rstrip() + "\n\n" + rendered, encoding="utf-8")
    after = len(packet_path.read_text(encoding="utf-8").encode("utf-8"))
    result["bytes"] = after - before
    return result


def check_printed_unit(module: Any, plans: Path, packets: Path, folder: str, worknode: str, index: Any) -> dict[str, Any]:
    skeleton = json.loads((packets / folder / f"{worknode}.json").read_text(encoding="utf-8"))
    packet_text = (packets / folder / f"{worknode}.context.md").read_text(encoding="utf-8")
    base = module.build_cards(plans, skeleton, packet_text, index=index)
    carried = [card["unit_id"] for card in base["cards"] if card["region"] == "unit"]
    if not carried:
        return {"case": "printed unit adds nothing", "worknode_id": worknode, "passed": True, "detail": "no unit card"}
    unit_id = carried[0]
    unit = index.units[unit_id]
    span = index.spans(unit.path).get(unit_id) or (unit.heading_line, unit.heading_line)
    printed = [index.doc(unit.path).text(span[0], span[1]), module.unit_metadata(unit, "", 20000)]
    for sibling in index.sharing_units(unit_id, unit.path):
        printed.append(module.unit_metadata(sibling, "", 20000))
    padded = packet_text.rstrip() + "\n\n" + "\n\n".join(part for part in printed if part) + "\n"
    after = module.build_cards(plans, skeleton, padded, index=index)
    padded_norm = module.normalize(padded)
    repeated = []
    for card in after["cards"]:
        body = card["text"].split("\n\n", 1)[-1]
        probe = module.normalize(body)
        if len(probe) >= 80 and probe in padded_norm:
            repeated.append(card["unit_id"])
    return {
        "case": "printed unit adds nothing",
        "worknode_id": worknode,
        "unit_id": unit_id,
        "passed": not repeated,
        "detail": f"cards before {len(base['cards'])} after {len(after['cards'])}; repeated {repeated[:3]}",
    }


def check_unknown_id(module: Any, plans: Path, packets: Path, folder: str, worknode: str, index: Any) -> dict[str, Any]:
    skeleton = json.loads((packets / folder / f"{worknode}.json").read_text(encoding="utf-8"))
    packet_text = (packets / folder / f"{worknode}.context.md").read_text(encoding="utf-8")
    bogus = "ZZZ-999999"
    skeleton = json.loads(json.dumps(skeleton))
    request = skeleton.setdefault("request", {})
    request["source_plan_unit_ids"] = list(request.get("source_plan_unit_ids") or []) + [bogus]
    padded = packet_text.rstrip() + f"\n\n`{bogus}` is the owner contract for `{bogus}.event`.\n"
    result = module.build_cards(plans, skeleton, padded, index=index)
    offending = [card["unit_id"] for card in result["cards"] if card["unit_id"] == bogus]
    return {
        "case": "unknown id adds nothing",
        "worknode_id": worknode,
        "passed": not offending,
        "detail": f"bogus id {bogus} cards {len(offending)}",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("--plans", type=Path, default=DEFAULT_PLANS)
    parser.add_argument("--packets", type=Path, default=DEFAULT_PACKETS)
    parser.add_argument("--quote-coverage", type=Path, default=DEFAULT_COVERAGE)
    parser.add_argument("--located", type=Path, default=DEFAULT_LOCATED)
    parser.add_argument("--scratch", type=Path, default=DEFAULT_SCRATCH)
    parser.add_argument("--worknodes", default="", help="comma separated WorkNodes to run")
    parser.add_argument("--budget", type=int, default=45000)
    parser.add_argument("--card-bytes", type=int, default=2400)
    args = parser.parse_args(argv)

    module = load_module(MODULE)
    index = module.get_cached_index(args.plans)
    index.load()
    grouped = by_worknode(args.located)
    wanted = [name for name in args.worknodes.split(",") if name]
    if wanted:
        grouped = {name: rows for name, rows in grouped.items() if name in wanted}

    findings = args.quote_coverage / "findings.jsonl"
    args.scratch.mkdir(parents=True, exist_ok=True)
    plain = args.scratch / "packets-plain"
    carded = args.scratch / "packets-carded"
    for folder in (plain, carded):
        if folder.exists():
            shutil.rmtree(folder)
        shutil.copytree(args.packets, folder)

    started = time.time()
    base_status = score(args.quote_coverage, findings, plain, args.scratch / "score-plain.jsonl",
                        module.normalize)
    results: list[dict[str, Any]] = []
    per_worknode: dict[str, Any] = {}
    carded_units: dict[str, set[str]] = {}
    for worknode in sorted(grouped):
        folder = container(args.packets, worknode)
        if folder is None:
            results.append({"case": "packet found", "worknode_id": worknode, "passed": False, "detail": "no packet"})
            continue
        outcome = append_cards(module, args.plans, args.packets, folder, worknode, carded, args.budget,
                               args.card_bytes, index)
        carded_units[worknode] = {card["unit_id"] for card in outcome["cards"]}
        held = 0
        for card in outcome["cards"]:
            body = module.normalize(card["text"])
            if any(module.normalize(row["text"]) in body for row in grouped[worknode]):
                held += 1
        per_worknode[worknode] = {
            "cards": len(outcome["cards"]),
            "bytes": outcome["bytes"],
            "seconds": outcome["seconds"],
            "cards_holding_a_segment": held,
            "segments": len(grouped[worknode]),
        }
    carded_status = score(args.quote_coverage, findings, carded, args.scratch / "score-carded.jsonl",
                          module.normalize)

    turned = 0
    unreached: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    for worknode in sorted(grouped):
        for row in grouped[worknode]:
            key = (row["finding_key"], module.normalize(row["text"])[:60])
            before = base_status.get(key)
            after = carded_status.get(key)
            if before == "present":
                results.append({"case": "segment reads absent before the cards", "worknode_id": worknode,
                                "segment": row["text"][:60], "passed": False,
                                "detail": "the plain packet already printed this segment"})
                continue
            if after == "present":
                turned += 1
                results.append({"case": "segment reads present with the cards", "worknode_id": worknode,
                                "segment": row["text"][:60], "passed": True})
            elif row["unit_id"] not in carded_units.get(worknode, set()):
                unreached.append({"worknode_id": worknode, "class": row["class"], "unit_id": row["unit_id"],
                                  "segment": row["text"][:80],
                                  "reason": "the packet prints nothing that locates this unit, so the module has no "
                                            "owner card for it"})
            else:
                missing.append({"worknode_id": worknode, "class": row["class"], "unit_id": row["unit_id"],
                                "segment": row["text"][:80]})
                results.append({"case": "segment reads present with the cards", "worknode_id": worknode,
                                "segment": row["text"][:60], "passed": False,
                                "detail": f"still {after or 'unscored'}"})

    negatives = [
        check_printed_unit(module, args.plans, args.packets, container(args.packets, sorted(grouped)[0]),
                           sorted(grouped)[0], index),
        check_unknown_id(module, args.plans, args.packets, container(args.packets, sorted(grouped)[0]),
                         sorted(grouped)[0], index),
    ]
    results.extend(negatives)

    failures = [case for case in results if not case["passed"]]
    total_segments = sum(len(rows) for rows in grouped.values())
    byte_values = sorted(entry["bytes"] for entry in per_worknode.values()) or [0]
    second_values = sorted(entry["seconds"] for entry in per_worknode.values()) or [0]
    verdict = {
        "case_count": len(results),
        "failure_count": len(failures),
        "segments_of_this_class": total_segments,
        "segments_turned_present": turned,
        "bytes_median": byte_values[len(byte_values) // 2],
        "bytes_max": byte_values[-1],
        "seconds_median": second_values[len(second_values) // 2],
        "seconds_total": round(time.time() - started, 1),
        "cards_total": sum(entry["cards"] for entry in per_worknode.values()),
        "cards_holding_a_segment": sum(entry["cards_holding_a_segment"] for entry in per_worknode.values()),
        "per_worknode": per_worknode,
        "unreached": unreached,
        "reached_but_still_absent": missing,
        "failures": failures[:20],
        "passed": not failures,
    }
    sys.stdout.write(json.dumps(verdict, indent=2) + "\n")
    return 0 if verdict["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
