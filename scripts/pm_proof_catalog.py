from __future__ import annotations

import importlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, NamedTuple

MAIN_BLOCK = re.compile(r"^if __name__ == ['\"]__main__['\"]:", re.MULTILINE)
NAME_PATTERNS = ("*mutation*.py", "*proof*.py", "*guard-tables*.py", "*schema-check*.py")


class ProofError(Exception):
    pass


class Tally(NamedTuple):
    killed: int
    total: int


@dataclass(frozen=True)
class Proof:
    name: str
    script: str
    steps: tuple[tuple[str, ...], ...]
    tally: Callable[[Path], Tally]
    at_least: int
    memory_mb: int
    jobs: int = 1


def report_in(scratch: Path, name: str = "report.json") -> dict[str, Any]:
    try:
        return json.loads((scratch / name).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ProofError(f"no readable report: {error}") from error


def counted(killed: str, total: str) -> Callable[[Path], Tally]:
    def tally(scratch: Path) -> Tally:
        report = report_in(scratch)
        if report.get("baseline") == "baseline_fail" or report.get("baseline_clean") is False:
            raise ProofError("the unchanged copy already fails, so nothing was proved")
        if killed not in report or total not in report:
            raise ProofError(f"the report has no {killed} or {total}")
        return Tally(report[killed], report[total])

    return tally


def bsd_groups(scratch: Path) -> Tally:
    report = report_in(scratch)
    if report.get("baseline_errors"):
        raise ProofError("the unchanged copy already fails, so nothing was proved")
    groups = report["groups"].values()
    return Tally(sum(group["killed"] for group in groups), sum(group["total"] for group in groups))


def bsd_derivations(scratch: Path) -> Tally:
    counts = report_in(scratch)["counts"]
    judged = {status: count for status, count in counts.items() if status not in {"entailed", "not_mutated", "gate"}}
    return Tally(judged.get("killed", 0) + judged.get("killed_joint", 0), sum(judged.values()))


def datetime_mutations(scratch: Path) -> Tally:
    report = report_in(scratch)
    if report["intact_failures"] or report["intact_errors"]:
        raise ProofError("the unchanged copy already fails, so nothing was proved")
    totals = report["totals"]
    return Tally(totals["caught"], totals["mutations"] - totals["declared_survivors"])


def certification_mutations(scratch: Path) -> Tally:
    report = report_in(scratch, "mutations.json")
    return Tally(report["killed"], len(report["mutations"]) - len(report["expected_invalid_diagnostics"]))


def schema_mutations(scratch: Path) -> Tally:
    report = report_in(scratch, "schema-mutations.json")
    return Tally(report["killed"], len(report["mutations"]))


def certification_isolation(scratch: Path) -> Tally:
    tables = report_in(scratch, "guard-summary.json")["tables"]
    proved = sum(len(table["proved"]) for table in tables)
    return Tally(proved, proved + sum(len(table["unproved"]) for table in tables))


def guard_rows(scratch: Path) -> Tally:
    report = report_in(scratch, "summary.json")
    return Tally(report["proved"], report["rows"] - len(report["unproved_with_proof"]))


def trials(scratch: Path) -> Tally:
    cases = report_in(scratch)["cases"]
    return Tally(sum(bool(case["passed"]) for case in cases), len(cases))


def orchestrator_suites(scratch: Path) -> Tally:
    suites = [name for _table, name, _module in importlib.import_module("pm_orchestrator_event_guards").SUITES]
    written = {path.name.removesuffix(".summary.json") for path in scratch.glob("*.summary.json")}
    passed = [name for name in suites if name in written and report_in(scratch, name + ".summary.json")["status"] == "PASS"]
    return Tally(len(passed), len(suites))


SCRATCH_AND_REPORT = ("--scratch", "{scratch}/work", "--json", "{scratch}/report.json")
REPORT_ONLY = (("--json", "{scratch}/report.json"),)
GUARD_STEPS = (("collect", "--out", "{scratch}"), ("run", "--out", "{scratch}"))

PROOFS = (
    Proof("grr", "scripts/pm-grr-mutation-proof.py", ((*SCRATCH_AND_REPORT, "--jobs", "{jobs}"),),
          counted("killed", "mutants"), at_least=60, memory_mb=1200, jobs=2),
    Proof("w3b", "scripts/pm-w3b-mutation-proof.py", ((*SCRATCH_AND_REPORT, "--jobs", "{jobs}"),),
          counted("killed", "mutants"), at_least=29, memory_mb=2000, jobs=2),
    Proof("w3c", "scripts/pm-w3c-mutations.py", (SCRATCH_AND_REPORT,),
          counted("killed", "total"), at_least=20, memory_mb=800),
    Proof("w3d", "scripts/pm_w3d_bsd_mutation_proof.py", REPORT_ONLY, bsd_groups, at_least=39, memory_mb=800),
    Proof("w3d-derivations", "scripts/pm_w3d_bsd_derivation_mutations.py", REPORT_ONLY, bsd_derivations,
          at_least=421, memory_mb=800),
    Proof("w3e", "scripts/pm-w3e-mutations.py", ((*SCRATCH_AND_REPORT, "--jobs", "{jobs}"),),
          counted("killed", "mutations"), at_least=42, memory_mb=1200, jobs=2),
    Proof("w3e-guards", "scripts/pm-w3e-guard-proof.py", GUARD_STEPS, guard_rows, at_least=305, memory_mb=2800),
    Proof("w3i", "scripts/pm-w3i-mutations.py", ((*SCRATCH_AND_REPORT, "--jobs", "{jobs}"),),
          counted("killed", "mutations"), at_least=43, memory_mb=1200, jobs=2),
    Proof("w3i-guards", "scripts/pm-w3i-guard-proof.py", GUARD_STEPS, guard_rows, at_least=215, memory_mb=2800),
    Proof("s4b", "scripts/pm-s4b-mutations.py", (SCRATCH_AND_REPORT,),
          counted("killed", "mutations"), at_least=54, memory_mb=800),
    Proof("s4b-tokens", "scripts/pm-s4b-token-mutations.py", REPORT_ONLY,
          counted("passed", "mutations"), at_least=10, memory_mb=800),
    Proof("s4b-guards", "scripts/pm-s4b-guard-proof.py", GUARD_STEPS, guard_rows, at_least=343, memory_mb=2800),
    Proof("pnc019", "scripts/pm-pnc019-s4o3-proof.py", (("mutations", "--out", "{scratch}"),),
          certification_mutations, at_least=107, memory_mb=800),
    Proof("pnc019-guards", "scripts/pm-pnc019-s4o3-proof.py", (("isolation", "--out", "{scratch}"),),
          certification_isolation, at_least=109, memory_mb=2800),
    Proof("pnc019-schema", "scripts/pm-pnc019-s4o3-schema-check.py",
          (("--out", "{scratch}"), ("--out", "{scratch}", "--action", "mutations")),
          schema_mutations, at_least=492, memory_mb=400),
    Proof("orchestrator-guards", "scripts/pm-orchestrator-guard-proof.py",
          (("check",), ("run", "--out", "{scratch}")), orchestrator_suites, at_least=132, memory_mb=2800),
    Proof("duplicate-proof-keys", "scripts/pm_goal_dg5_proofs_dupkeys_selftest.py",
          (("--out", "{scratch}/report.json"),), trials, at_least=10, memory_mb=500),
    Proof("event-datetime", "scripts/pm_event_datetime_mutations.py",
          (("--mutations", "--out", "{scratch}/report.json"),), datetime_mutations, at_least=147, memory_mb=4000),
)

NOT_A_PROOF = {
    "scripts/pm-filesafe-c12-proof-reuse.py": "compares an earlier proof's inputs with today's; it proves nothing itself",
    "scripts/pm-proofs.py": "this runner",
    "scripts/pm_goal_dg5_methodb_stage9_c3_settlement_proof_copy.py": "builds one case for the Method B judge; it has no faults of its own",
    "scripts/pm_goal_dg5_proof_reviews.py": "looks up the reviews of written proofs",
    "scripts/pm_goal_dg5_proofs_dedup_selftest.py": "needs the proof gate, which lives outside this repository",
}


NO_ROW_YET = (
    "scripts/pm-card2-guard-tables.py",
    "scripts/pm-collab-guard-tables.py",
    "scripts/pm-dch-guard-tables.py",
    "scripts/pm-dcw-guard-tables.py",
    "scripts/pm-dg6a-guard-tables.py",
    "scripts/pm-dg6b-guard-tables.py",
    "scripts/pm-ds-guard-tables.py",
    "scripts/pm-ds15-guard-tables.py",
    "scripts/pm-dt-guard-tables.py",
    "scripts/pm-executor-guard-tables.py",
    "scripts/pm-filemanager-guard-tables.py",
    "scripts/pm-filesafe-guard-tables.py",
    "scripts/pm-goal-gc-guard-tables.py",
    "scripts/pm-grr-guard-tables.py",
    "scripts/pm-memory-guard-tables.py",
    "scripts/pm-runtime-artifact-guard-tables.py",
    "scripts/pm-s2-guard-tables.py",
    "scripts/pm-small-owner-guard-tables.py",
    "scripts/pm-w3a-guard-tables.py",
    "scripts/pm-w3b-guard-tables.py",
    "scripts/pm-w3c-guard-tables.py",
    "scripts/pm-w3f-guard-tables.py",
    "scripts/pm-w3g-guard-tables.py",
    "scripts/pm-w3h-guard-tables.py",
)


def runs_by_itself(path: Path) -> bool:
    return MAIN_BLOCK.search(path.read_text(encoding="utf-8")) is not None


def unlisted_scripts(root: Path, proofs: tuple[Proof, ...], accounted_for: Iterable[str]) -> list[str]:
    known = {proof.script for proof in proofs} | set(accounted_for)
    found = {path for pattern in NAME_PATTERNS for path in (root / "scripts").glob(pattern)}
    return sorted(
        relative for path in found
        if (relative := path.relative_to(root).as_posix()) not in known and runs_by_itself(path)
    )
