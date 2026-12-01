#!/usr/bin/env python3
"""Run the three repository-wide landing checks and report only what is new or on this branch.

The three checks are `pm-plans-verify.py run-gates`, `pm-plans-verify.py audit-governance` and
`pm-plan-migration.py validate --run-dir <the current run>`. On this repository they fail on
thousands of pre-existing findings that name no file a landing branch touched: stale governance
hashes and a stale plan-migration snapshot. Reading that list at every landing costs ten minutes
and tells the lander nothing.

This script runs the same three checks, turns every failure into a stable key, and reports two
sets only:

  new        a failure whose key is not in the recorded baseline, or a check whose failure count
             rose above the baseline count
  on-branch  a failure that names a path from `git diff --name-only <base>..HEAD`, whether or not
             it is new

It also compares each check's per-subcheck failure totals against the baseline, because the checks
print only 50 (run-gates) or 100 (audit-governance) failures per subcheck: everything above that cap
is never keyed, and the on-branch match runs over the sample, not over the whole failure set. A rise
in a truncated subcheck is therefore reported and stops the landing, since what was added cannot be
matched against the branch's paths.

The two aggregates run the same validators. Where a run-gates subcheck prints only a sample and the
audit-governance copy of the same validator, run at the same version on the same inputs in the same
landing run, prints every failure with the same total, the audit-governance rows key the failures and
the run-gates copy is not judged: neither its rows nor its total (review L-07). Otherwise the
run-gates copy falls back to the truncated rule. The summary prints each such pairing and why, and
--json carries it as `validator_pairs`, so a replay shows which copy was judged.

A subcheck that prints only a sample is keyed from its export instead, where it has one (the exports
brief of 2026-09-24). Both aggregates re-invoke every subcheck as `pm-plans-verify.py <command> --report
<tmp> <arguments>`, count the rows of that report and print the first 50 or 100 of them, so the report
the same command line writes when this script runs it again is the complete list of what the subcheck
counts: its export. Read in pm-plans-verify.py and in every validator it calls, every command the
aggregates run writes a complete export (EXPORT_COMMANDS), including `validate-audit-closure` on target
verifiers that advertise `landing_closure_export_v1`; historical targets without that capability still
keep only the first 200 of pm-audit-closure.py's errors, so `validate-audit-closure` stays in
`no_complete_export` there. When the export's total equals the printed
total, every row the aggregate printed is among the export's rows, and the baseline holds that
subcheck's rows in full, printed or recorded from an export, every row is keyed from the export and the
subcheck is not truncated: the kind rules judge every row, and a rise in its total stops nothing by
itself. Otherwise the truncated rule applies as before, and the summary says which case and why: no
complete export, a baseline that holds only a sample, an export whose total disagrees, one that lacks a
row the aggregate printed (review X-09), or one that timed out or could not be read. The run header
lists the commands that write a complete export and the subchecks keyed from one. --record-baseline keys
from exports too and records their rows beside the printed ones, which stay what a landing whose export
falls back compares with.

Governance staleness is what AGENTS.md names: Spec Lock `stale_hash`, stale owner or artifact
evidence hashes (among them `event_authority_currentness_source_drift` and `_validator_drift`), stale
readiness rows and their growth counter, and the stale plan-migration snapshot. It never stops a
landing. The readiness validator's total is that growth counter: its rise is staleness, not a
truncated rise, when the rows it printed show stale readiness rows growing on the branch's own files
and nothing else new.

Event Authority edition staleness is the same thing for a CLOSED Event Authority edition, which the
readiness validator recomputes from the live tree: `event_authority_closure_frozen_pin_stale` and
`event_authority_closure_token_ledger_stale` rows whose every stale source is one the branch changed, the
edition's CURRENT_EVENT_SOURCE_INVENTORY.json hashes, and whose live bytes no longer match that inventory.
Only those two kinds, and only then (EventAuthorityEdition reruns the helper's own token check to read
every refusal the token ledger's row left unprinted, and binds the files that check reads from before the
checks to the decision, so the list it excuses is one readiness could have read); any other Event Authority
failure, or these kinds on a source the branch did not move, is judged as before. The report counts them apart and asks for an edition re-install (P), the way Spec Lock
staleness asks for a reseal.

A failure that is not staleness, in a baseline bucket whose count on the branch has not risen, is
pre-existing, whether or not its content changed: it never stops a landing, and it is reported as
"pre-existing" or "improved" with the baseline's count and the branch's. That is rule 2, and it
counts against the baseline's commit, not against main, so it applies only while the baseline is
current: its commit is an ancestor of the base, the branch's rebase target, and no more than seven
days older than it by commit time. Otherwise rule 2 is off for the landing, such a failure is judged
as it was before rule 2, and the report's first lines say that the baseline is stale and must be
re-recorded before the next landing, never to make this one pass.

A row in a subcheck the baseline only sampled is not in `baseline.json` at all when it sat above the
print cap. When a branch cuts the subcheck's total under that cap the row is printed for the first
time, names a file the branch touched, and is in no baseline bucket: T272's false block, on a row
main already had. Such a row is `unknown-pre-existing`, and it never stops the landing, when the
baseline's reported total covers the rows this run prints, that is the subcheck did not report more
than the baseline did. The report prints it in one line with the row and the baseline's total, and
says the run cannot tell it from an old failure. A subcheck that rose instead keeps the truncated
rule and stops the landing, because a real new failure whose total has not also been cut by the
branch raises it; one that has been cut is indistinguishable, and reported as unknown rather than
excused silently.

A subcheck that pm-plans-verify.py killed at --subcheck-timeout-seconds (1800 by default here), or that
something outside stopped with a signal, has no result. Its row (a timeout or a kill) is an
infrastructure result, printed on its own line with the subcheck, how long it ran and the limit; it is
never a new failure, growth or a blocker. The run it happened in was not fully verified, so it lifts
exit 0 to 1 and changes no other exit code. A baseline is never recorded from a run that has one.

The readiness audit inputs are gitignored. Both modes select --readiness-audit-root (the shared
currentness directory when present, otherwise this tree's), and expose it through a temporary
symlink when this tree has no local copy. Compatible targets read one private read-only snapshot at
any job count. Historical targets read the live edition serially. The baseline binds the five direct
inputs and the receipt's artifact dependencies by presence and SHA-256. The checker verifies the live
bytes and edition identity, and the snapshot when used, before it returns a verdict or writes a
baseline. A mismatch stops it with exit 3.

It exits 0 only when every subcheck finished and it has nothing to report.

A key is `check | subcheck | error kind | path | fingerprint`. The fingerprint is a short digest of
the failure's remaining fields after the parts that move on their own are removed: timestamps, hash
values, the absolute path of the checkout it ran in, and the measured `actual`/`expected` values.
What is left is what makes one failure distinct from another: which span, which unit, which field.
So a stale hash for one document keeps one key however often the document changes.

Baseline home: `reports/landing-checks/baseline.json`. Not `Plans/.evidence/`, because AGENTS.md
calls that a build-governance artifact, CLAUDE.md forbids hand-editing it, and AGENTS.md reserves
writing it to a reseal Jared assigns; a file that is refreshed on a schedule cannot live under
that rule. `reports/**` is the documented home for compact result bundles.

It refuses to run on a sparse worktree. The three checks read the whole tree, so everything outside
a sparse cone is reported as a missing file: a dry run on a worktree without `Concepts` and `tests`
produced three blocking items and 76 new failures that were all the absent cone. Run it in the
shared checkout at landing, or after `git sparse-checkout disable`; `--allow-sparse` runs it anyway
for a deliberate partial run.

Deterministic: same tree in, same bytes out. No network. Nothing read outside the repository except
the checks' own inputs.

The --json report keeps only the rows it reports, so a later replay cannot see the rest of a sampled
subcheck's printed rows. With --keep-check-reports DIR, a directory outside the repository, each
check's full report, every row it printed, is kept as DIR/<check>.json, so a landing can be
replayed exactly.

Exit codes:
  0  nothing to report, and every subcheck finished
  1  nothing it reports stops the landing: governance staleness on files the branch edited (Event
     Authority edition staleness among it),
     pre-existing failures whose count has not risen against a current baseline, or failures that
     are new but name none of the branch's files (push, and report them); or a subcheck timed out or
     was killed, so the run was not fully verified (rerun it on its own before pushing)
  2  it reports something that does stop the landing: a failure on the branch's files that is
     neither staleness nor pre-existing (nor `unknown-pre-existing`, a row in a subcheck the
     baseline only sampled whose total covers this run), a bucket that grew whose error kind is not
     staleness, or a rise in a subcheck whose failures are truncated, where the on-branch match
     cannot see what was added, other than the readiness growth counter; a subcheck keyed from its
     export is not truncated
  3  the script could not run a check or could not read the baseline or the branch paths, or a
     subcheck timed out or was killed while recording a baseline, or readiness audit inputs could
     not be compared
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager, nullcontext
import hashlib
import importlib.util
import json
import math
import os
import posixpath
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import textwrap
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
_saved_bytecode = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    from pm_evidence_paths import relative_parts
    from pm_readiness_audit import (
        AUDIT_REL as READINESS_AUDIT_REL,
        SNAPSHOT_CAPABILITY, SNAPSHOT_ENV, SNAPSHOT_ENV_NAMES, SNAPSHOT_REPO_ENV, SNAPSHOT_WALK_ENV,
    )
finally:
    sys.dont_write_bytecode = _saved_bytecode

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASELINE = "reports/landing-checks/baseline.json"
BASELINE_SCHEMA_ID = "pm.landing_check.baseline.v1"
CURRENT_RUN_POINTER = "Plans/.plan_migration/current_run.json"
PLAN_UNITS_INDEX = "Plans/.plan_index/plan_units.jsonl"
# Direct reads in pm_pnc019_currentness.event_authority_audit_failures and its quarantine check.
# The receipt names the other audit artifacts that validator rehashes.
READINESS_AUDIT_DIRECT_INPUTS = (
    "VALIDATOR_RECEIPT.json",
    "EVENT_FAMILY_DENOMINATOR_STATUS.json",
    "CURRENT_EVENT_SOURCE_INVENTORY.json",
    "adjudication/GROUP_ARTIFACT_MANIFEST.json",
    "adjudication/QUARANTINED_EVENT_DISPOSITIONS.jsonl",
)
READINESS_AUDIT_INPUTS_SCHEMA_ID = "pm.landing_check.readiness_audit_inputs.v1"
SHARED_CHECKOUT = Path("/mnt/Cursor/PuppetMaster")
SHARED_READINESS_AUDIT_ROOT = SHARED_CHECKOUT / READINESS_AUDIT_REL
# Files regenerated from every owner document. A branch that edits one document rewrites all of
# them, so their paths say nothing about what the branch decided and are kept out of the match.
DERIVED_PREFIXES = ("Plans/_shards/", "Plans/.plan_index/")

# Failure fields that carry a measured value rather than an identity. Their drift is exactly what
# the baseline absorbs, so the key keeps the field name and drops the number.
VALUE_KEYS = {"actual", "expected", "actual_count", "expected_count"}
# Failure fields that move on their own between two runs of the same tree.
VOLATILE_KEYS = {"generated_at_utc", "timestamp", "elapsed_seconds", "duration_seconds"}

HASH_RE = re.compile(r"\b[0-9a-f]{32,}\b")
TIME_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?")
SPAN_ID_RE_CACHE: dict[str, re.Pattern[str]] = {}

# Error kinds that a canon edit is expected to produce until the next reseal Jared assigns.
# AGENTS.md already carves these out of a landing refusal: Spec Lock `stale_hash`, stale owner or
# artifact evidence hashes, a stale readiness report, the stale plan-migration snapshot. The script
# only names them; reports/landing-checks/README.md lists them by that grouping.
STALENESS_ERRORS = {
    "stale_hash",
    "artifact_hash_stale",
    "stale_audit_status_index",
    "stale_batch_report_sha256_after",
    "pnc019_source_hash_stale",
    "buildability_gate_report_stale_or_not_canonical",
    "complete_final_summary_live_plan_unit_count_stale",
    "doc_count_mismatch",
    "inventory_doc_set_mismatch",
    "superseded_run_final_summary_missing",
    # The Event Authority currentness inventory stores a hash for every source it covers; an edited
    # source no longer matches it until the next currentness edition. A stale owner evidence hash.
    "event_authority_currentness_source_drift",
    # A readiness report whose recorded source hashes no longer match its sources: a stale report.
    "buildability_passed_with_stale_source_hashes",
    # The currentness receipt stores the hash of its validator, scripts/pm-event-authority-currentness.py.
    # A canon edit cannot move it, but an edit of that script does, and only a currentness edition,
    # which refreshes the gitignored receipt, clears it: a stale evidence hash of an edited file, like
    # the Spec Lock kinds of an edited validator script, reported with a reseal request.
    "event_authority_currentness_validator_drift",
}
STALENESS_ERROR_PREFIXES = ("current_snapshot_",)
# The readiness validator checks the Spec Lock hash of every file it certifies, one kind per family:
# event_record_, execution_unit_context_, non_executable_closure_ and storage_value_registry_ so far.
# An edited Spec-Locked file reads stale in each of them until the reseal, like `stale_hash` itself.
STALENESS_ERROR_SUFFIXES = ("_spec_lock_hash_stale",)
# pm-audit-closure.py emits stale hash mismatches as:
#   `<path_label>: <group_name> for <ref> is stale (stored <64-hex>, current <64-hex>)`
# Restrict detail-based staleness to that exact end-anchored form so broken evidence quotes that
# happen to mention "is stale" are never excused as governance staleness.
CLOSURE_STALE_DETAIL_RE = re.compile(r" is stale \(stored [0-9a-f]{64}, current [0-9a-f]{64}\)\Z")
CLOSURE_STALE_SCRUBBED_DETAIL_RE = re.compile(r" is stale \(stored <hash>, current <hash>\)\Z")

# The readiness validator, as each aggregate names it. Its total is the growth counter of the stale
# readiness rows above: where the gitignored currentness audit inputs are present, as in the shared
# checkout, every inventoried source whose stored hash has drifted adds a source-drift row, so a
# canon edit can lift it past the print cap. See readiness_counter_is_staleness.
READINESS_SUBCHECKS = {
    ("run-gates", "validate_implementation_readiness"),
    ("audit-governance", "implementation_readiness"),
}

CHECKS = ("run-gates", "audit-governance", "plan-migration-validate")

# The exports brief of 2026-09-24: the commands whose report is a complete export of the rows the
# aggregates count. Read in scripts/pm-plans-verify.py at bc1d99c11e: both aggregates re-invoke every
# subcheck as `pm-plans-verify.py <command> --report <tmp> <arguments>` (`_run_subprocess_check`), take its
# total as len(failures) of that report (`compact_gate_report`) and print report["failures"][:50]
# (`cmd_run_gates`) or [:100] (`cmd_audit_governance`) of it. run-gates runs `verify_spec_lock` in-process,
# through `cmd_verify_spec_lock`, the function its `verify-spec-lock` command runs. The command's `main()`
# writes the whole report with --report. So running a subcheck's command line again writes every row the
# aggregate counted, and none of these commands, nor any validator they call, drops rows before it
# reports them. Two keep only 50 entries of a list nested inside one row (`gui_asset_policy_failed`,
# `audit_closure_reopened_rows_present`), which changes what that row says, never how many rows there
# are. A command that is not listed here, such as one added later, has no export until someone reads it.
# Read 2026-11-04 for the projects refresh (lane F-d, 102a7e99e8): validate-settings-layering and
# validate-projects-refresh-contracts run like validate-new-contracts (`_projects_refresh_subcheck`:
# run_validator_subprocess, then parse_validator_json of the validator's whole JSON report), and neither
# pm-settings-layering-check.py nor pm-projects-refresh-contracts.py truncates its failure list.
# Read 2026-11-26: cmd_validate_audit_closure no longer truncates pm-audit-closure.py's errors at 200, so
# validate-audit-closure writes a complete export on target verifiers advertising CLOSURE_EXPORT_CAPABILITY.
# Historical targets without that capability still slice [:200] and keep it in no_complete_export.
EXPORT_COMMANDS = frozenset({
    "check-project-artifacts", "check-shards", "json-syntax", "lint-banned-phrases", "lint-contractrefs",
    "lint-path-refs", "validate-audit-closure", "validate-audit-status-index", "validate-auto-decisions",
    "validate-browser-event-admission", "validate-case-l-non-event-materialization", "validate-evidence",
    "validate-filesafe-security-policy", "validate-forge-backup-acceptance",
    "validate-github-project-integration", "validate-goal-runtime-event-fixtures", "validate-gui-asset-policy",
    "validate-implementation-readiness", "validate-new-contracts", "validate-plan-graph",
    "validate-plan-migration", "validate-plans-to-code-handoff-schema", "validate-pm7-gui-fixtures",
    "validate-prd-planning-runtime-contracts", "validate-project-output-fixtures",
    "validate-projects-refresh-contracts", "validate-runtime-artifact-schemas", "validate-server-command-gap",
    "validate-settings-layering", "validate-testing-session-event-admission", "validate-touch-closure",
    "validate-ui-command-response", "validate-usage-contract-drift", "validate-usage-gui-fixtures",
    "validate-web-capability-contracts", "validate-wiring-matrix", "validate-working-notebook-contracts",
    "verify-spec-lock",
})
# Commands the aggregates run whose own report is not a complete list, and why.
NO_EXPORT_COMMANDS: dict[str, str] = {}
LEGACY_AUDIT_CLOSURE_NO_EXPORT = (
    "cmd_validate_audit_closure keeps only the first 200 of pm-audit-closure.py's "
    "errors, so its own report is a sample whenever there are more"
)
# pm-plans-verify.py marks an aggregate's child with this variable, so that a validator the child starts
# stays in the child's process group and dies with it when the aggregate's bound runs out. An export is
# run the same way.
AGGREGATE_CHILD_ENV = "PM_PLANS_VERIFY_AGGREGATE_CHILD"

# One worker budget for the whole check (review N-F). --jobs counts every validator running at once
# across the three checks, not N per aggregate: this script creates that many slot files and passes
# them to the aggregates and exports, which take one for each validator's lifetime (the same names
# are read by scripts/pm-plans-verify.py). The memory floor limits concurrency, never progress (deep
# review 2, D2-1/D2-2): with no validator of the run running, one always starts whatever MemAvailable
# reads, and a second or later one starts only above the floor plus a headroom per validator already
# running, after a settle time. --jobs 1 is today's serial run: no budget, no floor, nothing to wait
# for.
SLOTS_DIR_ENV = "PM_LANDING_CHECK_SLOTS_DIR"
SLOTS_COUNT_ENV = "PM_LANDING_CHECK_SLOTS"
MEMORY_FLOOR_MB_ENV = "PM_LANDING_CHECK_MEMORY_FLOOR_MB"
MEMORY_HEADROOM_MB_ENV = "PM_LANDING_CHECK_MEMORY_HEADROOM_MB"
START_SETTLE_SECONDS_ENV = "PM_LANDING_CHECK_START_SETTLE_SECONDS"
MAX_JOBS = 8
DEFAULT_MEMORY_FLOOR_GB = 6.0
DEFAULT_MEMORY_HEADROOM_GB = 2.0
DEFAULT_START_SETTLE_SECONDS = 10.0

# Failure kinds that say a subcheck did not finish, not that the tree is wrong. pm-plans-verify.py
# kills a subcheck at --subcheck-timeout-seconds and reports that as the subcheck's only failure:
# `subprocess_timeout` for the subchecks it runs as processes, `subcheck_timeout` for the one it runs
# in-process. `validator_killed_by_signal` is a validator something outside stopped - the kernel's OOM
# killer, a watchdog - which is the same "reported nothing" (review N-A): treating it as a failure of
# the tree under-reported the landing and let --record-baseline write the kill down as a finding.
INFRASTRUCTURE_ERRORS = {"subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal"}
KILLED_ERROR = "validator_killed_by_signal"
# The bound handed to the aggregate checks. lint-contractrefs alone takes about 199 s in the shared
# checkout on the network mount, with 0 failures when run on its own at e44b9186fb; the old 180 s
# bound killed it in both aggregates at the terminal.workgroup_moved landing of 2026-09-24.
DEFAULT_SUBCHECK_TIMEOUT_SECONDS = 1800

# Rule 2 applies only while the baseline is current: the commit it names is an ancestor of the base,
# the branch's rebase target, and no more than this many days older than it by committer time. The
# nightly refresh keeps it within a day; seven days cover a run of failed nights without turning every
# landing red. Against an older baseline, a failure main fixed after the baseline's commit, brought
# back by a branch on a file it edits, would read as pre-existing.
MAX_BASELINE_AGE_DAYS = 7


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def display_path(path: Path, root: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(root.resolve()))
    except ValueError:
        return str(resolved)


@contextmanager
def readiness_audit_source(root: Path, source: Path):
    """Expose one audit source without copying, replacing, or writing its evidence.

    The validators still resolve canonical sources against root. Only the ignored currentness
    directory is linked; an existing local copy must be explicitly selected rather than overwritten.
    """
    local = root / READINESS_AUDIT_REL
    linked = False
    made_parent = False
    try:
        if local.resolve() != source:
            if local.exists() or local.is_symlink():
                raise RuntimeError(f"{local} already exists; select it explicitly with --readiness-audit-root "
                                   "or use a clean worktree; no audit inputs were replaced")
            if not source.is_dir():
                raise RuntimeError(f"readiness audit source is not a directory: {source}")
            made_parent = not local.parent.exists()
            local.parent.mkdir(parents=True, exist_ok=True)
            local.symlink_to(source, target_is_directory=True)
            linked = True
        yield
    finally:
        if linked:
            if not local.is_symlink() or local.resolve() != source:
                raise RuntimeError(f"temporary readiness audit link changed during the check: {local}")
            local.unlink()
        if made_parent:
            # Leave any files another process added alone, including when link creation failed.
            try:
                local.parent.rmdir()
            except OSError:
                pass


def readiness_audit_inputs(root: Path, edition: Path | None = None) -> dict[str, Any]:
    """Identity of the ignored audit bytes actually read, never the live canonical source hashes.

    A missing file is recorded as null. Malformed JSON is left for the validator to report;
    unreadable bytes cannot establish identity and stop the landing check instead.
    """
    files: dict[str, str | None] = {}
    edition = root / READINESS_AUDIT_REL if edition is None else edition

    def read(path: str) -> bytes | None:
        relative_parts(path)
        if not path.startswith(READINESS_AUDIT_REL + "/"):
            raise RuntimeError(f"readiness receipt artifact is outside its audit edition: {path}")
        try:
            data = (edition / path.removeprefix(READINESS_AUDIT_REL + "/")).read_bytes()
        except FileNotFoundError:
            data = None
        except OSError as exc:
            raise RuntimeError(f"cannot identify readiness audit input {path}: {exc}") from exc
        files[path] = hashlib.sha256(data).hexdigest() if data is not None else None
        return data

    receipt_path = f"{READINESS_AUDIT_REL}/VALIDATOR_RECEIPT.json"
    receipt = read(receipt_path)
    paths = {f"{READINESS_AUDIT_REL}/{name}" for name in READINESS_AUDIT_DIRECT_INPUTS}
    if receipt is not None:
        try:
            parsed = json.loads(receipt)
        except (ValueError, UnicodeError):
            parsed = None
        artifacts = parsed.get("artifact_hashes") if isinstance(parsed, dict) else None
        if isinstance(artifacts, dict):
            paths.update(artifacts)
    for path in sorted(paths - {receipt_path}):
        read(path)
    return {"schema_id": READINESS_AUDIT_INPUTS_SCHEMA_ID, "files": dict(sorted(files.items()))}


def readiness_edition_paths(edition: Path) -> Iterator[Path]:
    if edition.is_dir():
        yield edition
        yield from edition.rglob("*")


def stat_stamp(info: os.stat_result) -> tuple[int, ...]:
    return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_ctime_ns, info.st_mtime_ns


def audit_path_stamp(path: Path, *, follow_symlinks: bool = False) -> tuple[int, ...] | None:
    try:
        info = path.stat(follow_symlinks=follow_symlinks)
    except FileNotFoundError:
        return None
    return stat_stamp(info)


ReadinessSourceIdentity = tuple[Path, dict[Path, tuple[int, ...]], tuple[int, ...] | None]


def readiness_source_identity(path: Path, *, allow_missing: bool) -> ReadinessSourceIdentity:
    """Resolve the supplied path and stamp every link in its chain, including directory links."""
    resolved = Path(path.drive + os.sep)
    remaining = list(reversed(path.parts[1:]))
    links: dict[Path, tuple[int, ...]] = {}
    followed = 0
    while remaining:
        component = remaining.pop()
        if component == "..":
            resolved = resolved.parent
            continue
        candidate = resolved / component
        stamp = audit_path_stamp(candidate)
        if stamp is None or not stat.S_ISLNK(stamp[2]):
            resolved = candidate
            continue
        followed += 1
        if followed > 40:
            raise RuntimeError(f"too many symlinks in readiness audit source: {path}")
        links[candidate] = stamp
        target = candidate.readlink()
        if target.root:
            resolved = Path((target.drive or resolved.drive) + os.sep)
        remaining.extend(reversed(target.parts[1:] if target.root else target.parts))
    # The walk records link identities but can step over an unavailable component before "..".
    # Open the original spelling so the kernel confirms that the same directory can be read.
    resolved_stamp = audit_path_stamp(resolved)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    except (FileNotFoundError, NotADirectoryError) as exc:
        if allow_missing and isinstance(exc, FileNotFoundError) and not links and resolved_stamp is None:
            return resolved, links, None
        raise RuntimeError(f"readiness audit source is not a directory: {path} ({exc.strerror})") from exc
    except OSError as exc:
        raise RuntimeError(f"cannot read readiness audit source {path}: {exc.strerror}") from exc
    try:
        if stat_stamp(os.fstat(fd)) != resolved_stamp:
            raise RuntimeError(f"the readiness audit source changed while resolving {path}")
    finally:
        os.close(fd)
    return resolved, links, resolved_stamp


def readiness_edition_stamp(edition: Path) -> dict[str, Any]:
    """Notice replaced or rewritten files even when their original bytes were restored."""
    return {
        path.relative_to(edition).as_posix(): (
            audit_path_stamp(path), audit_path_stamp(path, follow_symlinks=True) if path.is_symlink() else None
        )
        for path in readiness_edition_paths(edition)
    }


def readiness_edition_hashes(edition: Path) -> dict[str, str | None]:
    return {
        path.relative_to(edition).as_posix():
            hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        for path in readiness_edition_paths(edition)
    }


def copy_readiness_edition(live: Path, snapshot: Path) -> None:
    directories = []
    for path in readiness_edition_paths(live):
        target = snapshot / path.relative_to(live)
        if path.is_dir() and (path == live or not path.is_symlink()):
            target.mkdir()
            directories.append(target)
        elif path.is_file():
            shutil.copyfile(path, target)
            target.chmod(0o400)
        else:
            raise RuntimeError(f"cannot snapshot readiness audit input {path}: expected a file or directory")
    for directory in directories:
        directory.chmod(0o500)


def require_same_readiness_audit_inputs(recorded: Any, current: dict[str, Any], when: str) -> None:
    if not isinstance(recorded, dict) or recorded.get("schema_id") != READINESS_AUDIT_INPUTS_SCHEMA_ID \
            or not isinstance(recorded.get("files"), dict):
        raise RuntimeError("baseline does not bind readiness audit inputs; comparison is unavailable. "
                           "Keep this baseline unchanged for the pending landing; adopt the new recorder "
                           "during a scheduled baseline refresh between landings")
    old, new = recorded["files"], current["files"]
    changed = [path for path in sorted(set(old) | set(new))
               if path not in old or path not in new or old[path] != new[path]]
    if changed:
        raise RuntimeError(f"readiness audit inputs {when}: " + ", ".join(changed) +
                           ". Restore the recorded inputs; do not re-record a baseline to make this landing pass")


# ---------------------------------------------------------------------------- running the checks


def sparse_paths(root: Path) -> list[str]:
    """The cone a sparse worktree is limited to; empty when the tree is whole.

    `git sparse-checkout list` exits non-zero and says the worktree is not sparse when it is whole;
    on a sparse one it prints the directories that are actually on disk.
    """
    proc = subprocess.run(
        ["git", "sparse-checkout", "list"], cwd=root, capture_output=True, text=True
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def current_run_dir(root: Path) -> str:
    pointer = root / CURRENT_RUN_POINTER
    doc = json.loads(pointer.read_text(encoding="utf-8"))
    run_path = doc.get("run_path")
    if not isinstance(run_path, str) or not run_path:
        raise ValueError(f"{CURRENT_RUN_POINTER} has no run_path")
    return run_path


def target_environment(base_env: dict[str, str] | None = None) -> dict[str, str]:
    # Historical target verifiers still read the retired cache controls. A cached report can
    # describe an entirely different set of inputs.
    return {name: value for name, value in (os.environ if base_env is None else base_env).items()
            if not name.startswith("PM_PLANS_VERIFY_DEDUPE")
            and (base_env is not None or name not in SNAPSHOT_ENV_NAMES)}


_TARGET_VERIFIER_HELP: dict[str, str] = {}
LANDING_BUDGET_CAPABILITY = "landing-budget-v1"
CLOSURE_EXPORT_CAPABILITY = "landing_closure_export_v1"


def target_verifier_help(root: Path) -> str:
    key = str(root.resolve())
    if key not in _TARGET_VERIFIER_HELP:
        help_text = ""
        try:
            proc = subprocess.run(
                [sys.executable, "-B", "scripts/pm-plans-verify.py", "run-gates", "--help"],
                cwd=root, capture_output=True, text=True, env=target_environment())
            if proc.returncode == 0:
                help_text = proc.stdout
        except OSError:
            pass
        _TARGET_VERIFIER_HELP[key] = help_text
    return _TARGET_VERIFIER_HELP[key]


def target_worker_support(root: Path) -> tuple[bool, bool]:
    """Discover jobs and the shared budget independently on the target verifier."""
    help_text = target_verifier_help(root)
    return "--jobs" in help_text, LANDING_BUDGET_CAPABILITY in help_text


def target_readiness_snapshot_support(root: Path) -> bool:
    return SNAPSHOT_CAPABILITY in target_verifier_help(root)


def target_closure_export_support(root: Path) -> bool:
    return CLOSURE_EXPORT_CAPABILITY in target_verifier_help(root)


def target_export_commands(supports_closure_export: bool) -> tuple[frozenset[str], dict[str, str]]:
    """The complete-export and no-complete-export command sets for this target checkout.

    A historical target whose scripts/pm-plans-verify.py lacks CLOSURE_EXPORT_CAPABILITY still keeps only
    the first 200 of pm-audit-closure.py's errors, so treating its capped report as complete would match
    201 == 201 and miss errors past 200; keep it in no_complete_export on those targets.
    """
    if supports_closure_export:
        return EXPORT_COMMANDS, dict(NO_EXPORT_COMMANDS)
    no_export = dict(NO_EXPORT_COMMANDS)
    no_export["validate-audit-closure"] = LEGACY_AUDIT_CLOSURE_NO_EXPORT
    return EXPORT_COMMANDS - {"validate-audit-closure"}, no_export


def target_accepts_jobs(root: Path) -> bool:
    return target_worker_support(root)[0]


def check_argv(name: str, report_file: Path | None, timeout_seconds: int, jobs: int,
               supports_jobs: bool) -> list[str]:
    """The command line for one aggregate check in the target checkout.

    `--jobs` is only passed to a verifier that lists it, so an older `--root` keeps its legacy
    invocation; `--quiet-progress` and the bound predate this branch and are always passed.
    """
    argv = [sys.executable, "scripts/pm-plans-verify.py", name, "--quiet-progress",
            "--subcheck-timeout-seconds", str(timeout_seconds)]
    if supports_jobs:
        argv += ["--jobs", str(jobs)]
    if report_file is not None:
        argv += ["--report", str(report_file)]
    return argv


def stream_check_stderr(stream) -> str:
    """Forward memory hold messages and retain the diagnostic tail for unreadable reports."""
    tail = ""
    for line in stream:
        if line.startswith("[pm-plans-verify] holding back "):
            print(line, end="", file=sys.stderr, flush=True)
        tail = (tail + line)[-400:]
    return tail


def run_check(name: str, root: Path, run_dir: str, timeout_seconds: int,
              jobs: int = 1, env: dict[str, str] | None = None,
              supports_jobs: bool | None = None) -> dict[str, Any]:
    """Invoke one check and return its JSON report. Raises RuntimeError when it cannot be read.

    `pm-plan-migration.py validate` prints its whole report. `run-gates` and `audit-governance`
    print a trimmed one that drops the per-subcheck failure totals, so they are asked for the full
    report in a scratch file that is deleted again; nothing is written inside the repository.
    Each call has its own TemporaryDirectory and its own report path, which is what lets the three
    checks run at once: two of them share no file, and the third writes none.
    """
    with tempfile.TemporaryDirectory(prefix="pm-landing-check-") as scratch:
        if name == "plan-migration-validate":
            argv = [sys.executable, "scripts/pm-plan-migration.py", "validate", "--run-dir", run_dir]
            report_file = None
        else:
            report_file = Path(scratch) / f"{name}.json"
            if supports_jobs is None:
                supports_jobs = target_accepts_jobs(root)
            argv = check_argv(name, report_file, timeout_seconds, jobs, supports_jobs)
        with subprocess.Popen(argv, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, env=target_environment(env)) as proc:
            # Drain stderr while reading stdout so a held-back start is visible during the wait.
            with ThreadPoolExecutor(max_workers=1) as readers:
                stderr = readers.submit(stream_check_stderr, proc.stderr)
                try:
                    stdout = proc.stdout.read()
                    returncode = proc.wait()
                    stderr_tail = stderr.result()
                except BaseException:
                    proc.kill()
                    raise
        payload = report_file.read_text(encoding="utf-8") if report_file and report_file.exists() else stdout
        try:
            report = json.loads(payload)
        except Exception as exc:  # noqa: BLE001 - a check that cannot be parsed stops the landing.
            raise RuntimeError(
                f"{name}: could not read the check's JSON output ({exc}); "
                f"returncode={returncode}; stderr tail: {stderr_tail}"
            ) from exc
    if not isinstance(report, dict):
        raise RuntimeError(f"{name}: the check's JSON output is not an object")
    return report


# ------------------------------------------------------------------------------- normalizing keys


def aggregate_reports(runner, jobs: int) -> dict[str, dict[str, Any]]:
    """Run each of CHECKS through `runner`, concurrently when `jobs` allows, and keep their reports.

    Every check gets its own temp directory and report path (`run_check`), so overlapping them
    shares no file. The reports are returned under their names, and a check that could not be read
    is raised in CHECKS order: the first unreadable check is still the one the serial loop named.
    `jobs == 1` is the serial loop itself.
    """
    if jobs <= 1:
        return {check: runner(check) for check in CHECKS}
    with ThreadPoolExecutor(max_workers=len(CHECKS), thread_name_prefix="pm-landing-check") as pool:
        futures = {check: pool.submit(runner, check) for check in CHECKS}
        reports: dict[str, dict[str, Any]] = {}
        first_error: BaseException | None = None
        for check in CHECKS:
            try:
                reports[check] = futures[check].result()
            except BaseException as exc:  # noqa: BLE001 - re-raised below in CHECKS order
                if first_error is None:
                    first_error = exc
        if first_error is not None:
            raise first_error
        return reports


_SLOT_POOL_CLASS: Any = None


def landing_slot_pool(directory, count: int, floor_mb: int, headroom_mb: int, settle_seconds: float):
    """The verifier's ValidatorSlots, from this checkout's scripts/pm-plans-verify.py.

    The aggregates hold their slots from their own processes; the exports run from this one, so they
    must share the class, the directory, the start lock and the memory arithmetic with them. Loaded
    by path and once per process: this script and the verifier ship together, while a target checkout
    under --root is a different tree whose verifier may predate the budget entirely.
    """
    global _SLOT_POOL_CLASS
    try:
        import fcntl  # noqa: PLC0415 - POSIX only; elsewhere the exports run unbudgeted, as before.
    except ImportError:  # pragma: no cover - Windows
        return None
    if _SLOT_POOL_CLASS is None:
        path = Path(__file__).resolve().with_name("pm-plans-verify.py")
        spec = importlib.util.spec_from_file_location("pm_plans_verify_landing_slots", path)
        if spec is None or spec.loader is None:
            raise RuntimeError("scripts/pm-plans-verify.py cannot be loaded")
        module = importlib.util.module_from_spec(spec)
        saved_path, saved_bytecode = list(sys.path), sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path[:] = saved_path
            sys.dont_write_bytecode = saved_bytecode
        pool_class = getattr(module, "ValidatorSlots", None)
        if pool_class is None:
            raise RuntimeError("scripts/pm-plans-verify.py has no ValidatorSlots")
        _SLOT_POOL_CLASS = pool_class
    return _SLOT_POOL_CLASS(directory, count, floor_mb, fcntl_module=fcntl, headroom_mb=headroom_mb,
                            settle_seconds=settle_seconds)


def strip_root(text: str, root: Path) -> str:
    """Rewrite this checkout's absolute paths to repository-relative ones.

    Failure details quote tracebacks that name the checkout they ran in, so a baseline recorded in
    one worktree would never match a run in another without this.
    """
    return text.replace(str(root) + "/", "").replace(str(root), "")


def scrub(value: Any, root: Path) -> Any:
    if isinstance(value, str):
        text = strip_root(value, root)
        text = HASH_RE.sub("<hash>", text)
        text = TIME_RE.sub("<time>", text)
        return text
    if isinstance(value, list):
        return [scrub(item, root) for item in value]
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key in sorted(value):
            if key in VOLATILE_KEYS or key.endswith("_at_utc"):
                continue
            if key in VALUE_KEYS:
                out[key] = type_tag(value[key])
                continue
            out[key] = scrub(value[key], root)
        return out
    return value


def type_tag(value: Any) -> str:
    if value is None:
        return "<null>"
    if isinstance(value, bool):
        return "<bool>"
    if isinstance(value, (int, float)):
        return "<number>"
    if isinstance(value, str):
        return "<string>"
    if isinstance(value, list):
        return "<list>"
    if isinstance(value, dict):
        return "<object>"
    return "<value>"


def normalize(check: str, subcheck: str, failure: Any, root: Path, context: "RenameContext | None" = None) -> dict[str, Any]:
    """Turn one raw failure into {key, check, subcheck, error, path, fields, stale}."""
    if not isinstance(failure, dict):
        raw: dict[str, Any] = {"error": str(failure)}
    else:
        raw = failure
    scrubbed = scrub(raw, root)
    error = str(scrubbed.get("error", "")) if not isinstance(scrubbed.get("error"), (dict, list)) else "<structured>"
    path = str(scrubbed.get("path", "")) if not isinstance(scrubbed.get("path"), (dict, list)) else ""
    rest = {k: v for k, v in scrubbed.items() if k not in {"error", "path"}}
    fingerprint = hashlib.sha256(canonical(rest).encode("utf-8")).hexdigest()[:12] if rest else "-"
    return {
        "key": f"{check}|{subcheck}|{error}|{path}|{fingerprint}",
        "check": check,
        "subcheck": subcheck,
        "error": error,
        "path": path,
        "fields": rest,
        "stale": is_staleness(error, scrubbed, raw) or renamed_shard_ref(error, raw, root, context),
        # The unscrubbed failure, for the branch-path match only. Scrubbing replaces the measured
        # `actual`/`expected` with a type tag, and some failures name a document only inside those
        # lists, so matching against the scrubbed fields would miss them. Keys starting with an
        # underscore are dropped before anything is printed.
        "_raw": raw,
    }


def is_staleness_kind(error: str) -> bool:
    """Governance staleness by error kind alone, as a row or as a bucket that grew."""
    return (
        error in STALENESS_ERRORS
        or error.startswith(STALENESS_ERROR_PREFIXES)
        or error.endswith(STALENESS_ERROR_SUFFIXES)
    )


def is_staleness(error: str, scrubbed: dict[str, Any], raw: dict[str, Any] | None = None) -> bool:
    if is_staleness_kind(error):
        return True
    if error != "audit_closure_validator_error":
        return False
    if raw is not None:
        detail = raw.get("detail")
        return isinstance(detail, str) and bool(CLOSURE_STALE_DETAIL_RE.search(detail))
    detail = scrubbed.get("detail")
    return isinstance(detail, str) and bool(CLOSURE_STALE_SCRUBBED_DETAIL_RE.search(detail))


# A line-range shard name: the document's shard ordinal and the source lines it holds. JSON and other
# documents sharded by line count are named this way, so an edit that adds or removes lines renames
# the shard while its ordinal stays.
LINE_RANGE_SHARD_RE = re.compile(r"^(\d+)-lines-\d+-\d+\.md$")
SEALED_EVIDENCE_PREFIX = "Plans/.evidence/"
SHARDS_PREFIX = "Plans/_shards/"


class RenameContext:
    """What the renamed-shard rule needs from git (T53): the base revision, whose files a renamed target
    must have existed in, and the paths the branch itself changed (`git diff --name-only <base>..HEAD`),
    which the referring evidence file must not be among. Only base-file lookups are cached; evidence
    cleanliness is checked against the current commits and working tree each time. A git failure answers no."""

    def __init__(self, root: Path, base: str, touched):
        self.root, self.base, self.touched = root, base, frozenset(touched)
        self._at_base: dict[str, bool] = {}
        # T88: why an evidence file is not left alone, by path (reported, so the landing agent can tell whose work it is)
        self.why: dict[str, str] = {}

    def _git(self, *args: str) -> subprocess.CompletedProcess:
        # T88: read-only and lock-free: never refresh or rewrite the checkout's index (the shared checkout's other threads)
        return subprocess.run(["git", "--no-optional-locks", "--literal-pathspecs", "-c", "core.quotePath=false", *args],
                              cwd=self.root, capture_output=True)

    def left_alone(self, path: str) -> bool:
        """T63 (REVIEW-etools-tb3-opus findings 7 and 8): the branch left the evidence file alone. It is not among the
        paths the branch's commits changed (`touched`, read from `git diff --name-only -z`, so a non-ASCII path is
        compared raw, never in git's quoted form); the working tree holds no change to it either (`git status`: not
        modified, staged, deleted or untracked); and neither it nor a folder above it is a symbolic link, whose target
        the branch could edit while the link itself stays unchanged. A git failure answers no."""
        if path in self.touched:
            self.why.setdefault(path, "the branch's commits changed it")
            return False
        alone, reason = self._alone(path)
        if reason:
            self.why[path] = reason
        else:
            self.why.pop(path, None)
        return alone

    def _alone(self, path: str) -> tuple[bool, str]:
        """T88 (TOOLBATCH4 pre-check findings 6 and 7): read only, with no optional lock (`git status` refreshed and
        wrote the shared checkout's index), and nothing hidden from it: `git status` with ignored files too (an untracked
        evidence file under a .gitignored or info/exclude'd folder kept the excuse); the index's own flags (an edit under
        skip-worktree or assume-unchanged does not show in status); and the file's Git blob ID after applying clean
        filters against the ID at HEAD, so checkout conversions such as CRLF do not look like edits (T137).
        Returns (alone, why not)."""
        parts = path.split("/")
        if any((self.root / "/".join(parts[:i])).is_symlink() for i in range(1, len(parts) + 1)):
            return False, "evidence is or sits under a symbolic link"
        # The context can outlive a later commit as well as a working-tree edit. Recheck the path,
        # with rename detection off so a renamed evidence file's old path cannot disappear.
        changed = self._git("diff", "--no-renames", "--no-ext-diff", "--name-only", "-z", f"{self.base}..HEAD", "--", path)
        if changed.returncode != 0:
            return False, "git diff failed"
        if changed.stdout:
            return False, "the branch's commits changed it"
        status = self._git("status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored=matching", "--", path)
        if status.returncode != 0:
            return False, "git status failed"
        if status.stdout:
            line = status.stdout.decode("utf-8", "surrogateescape").split("\0")[0]
            return False, "evidence has working-tree changes: " + line
        flags = self._git("ls-files", "-v", "-z", "--", path)
        if flags.returncode != 0:
            return False, "git ls-files failed"
        tag = flags.stdout.decode("utf-8", "surrogateescape").split("\0")[0][:1]
        if tag == "S" or (tag and tag.islower()):
            return False, "evidence is flagged " + ("skip-worktree" if tag in ("S", "s") else "assume-unchanged") + " in the index"
        head_blob = self._git("rev-parse", "--verify", "HEAD:" + path)
        if head_blob.returncode != 0:
            reason = "evidence is not in HEAD"
            if (self.root / path).exists():
                reason += " but is on disk"
            return False, reason
        blob = self._git("hash-object", f"--path={path}", "--", path)
        if blob.returncode != 0:
            return False, "git hash-object failed for the evidence on disk"
        if blob.stdout != head_blob.stdout:
            return False, "evidence differs from HEAD on disk"
        return True, ""

    def existed_at_base(self, path: str) -> bool:
        if path not in self._at_base:
            proc = subprocess.run(["git", "cat-file", "-e", f"{self.base}:{path}"], cwd=self.root,
                                  capture_output=True, text=True)
            self._at_base[path] = proc.returncode == 0
        return self._at_base[path]


def plain_repository_path(path: str) -> bool:
    """A relative POSIX path in its normal form (T53): no leading slash or backslash, and no empty, `.` or
    `..` segment, so `Plans/.evidence/../x` is not under Plans/.evidence/ by its prefix alone."""
    return (bool(path) and not path.startswith("/") and "\\" not in path and posixpath.normpath(path) == path
            and all(part not in ("", ".", "..") for part in path.split("/")))


def renamed_shard_ref(error: str, raw: Any, root: Path, context: RenameContext | None = None) -> bool:
    """A `missing_ref` from sealed evidence to a regenerated shard whose line-range name changed.

    It is governance staleness, the same kind of thing as `artifact_hash_stale` on that evidence: the
    reseal refreshes the evidence's artifact list. All of these must hold, read from the checkout and
    from git:
    - the failure is a `missing_ref` whose referring file (`path`) is sealed evidence under Plans/.evidence/,
      written in its normal form (T53: `Plans/.evidence/../x` is not evidence), and the branch did not
      change that file (T63, RenameContext.left_alone: it is not in `git diff --name-only -z <base>..HEAD`,
      the working tree holds no change to it, and it is no symbolic link): generated evidence is only
      rewritten by a reseal, so a branch-edited evidence file's references are the branch's own;
    - its target (`artifact_ref`, else `artifact`, else `ref`) is a line-range shard, directly under
      Plans/_shards/<document>/, in its normal form, that no longer exists, and that did exist at the base
      revision (`git cat-file -e <base>:<target>`, T53): a range name that never existed is not a rename;
    - that document's current manifest still holds a shard with the same ordinal (`shard_id`), under
      another line-range name, and that shard exists.
    Any other `missing_ref` (a deleted unit, a missing path outside the shards, a reference from a
    file that is not sealed evidence) keeps its class, and so does every `missing_ref` when there is no
    base to compare with (no context: --record-baseline).
    """
    if error != "missing_ref" or not isinstance(raw, dict) or context is None:
        return False
    source = raw.get("path")
    target = next((raw[k] for k in ("artifact_ref", "artifact", "ref") if isinstance(raw.get(k), str)), None)
    if not isinstance(source, str) or not source.startswith(SEALED_EVIDENCE_PREFIX) or not isinstance(target, str):
        return False
    if not plain_repository_path(source) or not plain_repository_path(target) or not context.left_alone(source):
        return False
    parts = target.split("/")
    if not target.startswith(SHARDS_PREFIX) or len(parts) != 4 or not parts[2] or ".." in parts:
        return False
    match = LINE_RANGE_SHARD_RE.fullmatch(parts[3])
    if not match or (root / target).exists() or not context.existed_at_base(target):
        return False
    manifest_path = root / "Plans" / "_shards" / parts[2] / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    shards = manifest.get("shards") if isinstance(manifest, dict) else None
    if not isinstance(shards, list):
        return False
    ordinal = match.group(1)
    for shard in shards:
        if not isinstance(shard, dict) or shard.get("shard_id") != ordinal:
            continue
        path = shard.get("path")
        if (isinstance(path, str) and path != target and path.startswith(SHARDS_PREFIX + parts[2] + "/")
                and len(path.split("/")) == 4 and LINE_RANGE_SHARD_RE.fullmatch(path.split("/")[3])
                and LINE_RANGE_SHARD_RE.fullmatch(path.split("/")[3]).group(1) == ordinal
                and (root / path).is_file()):
            return True
    return False


# Event Authority edition staleness (DG5 checker D, rulings pm-ea-lead 1130223109 and pm7-build 1130222933).
# A CLOSED Event Authority edition is recomputed from the live tree on every readiness run
# (pm_pnc019_currentness.event_authority_closure_failures). Two of its kinds say only that a source the
# edition hashes no longer has the bytes the edition pinned: the frozen check receipt's pin on
# Plans/Decision_Log.md, and the S6 token ledger's row and window pins on Plans documents. A branch that
# edits such a source drifts them exactly as it drifts the Spec Lock, and only an edition re-install (P)
# clears them. They are Event Authority edition staleness only when every source that made them stale
# is one the branch itself changed and the edition hashes; see EventAuthorityEdition.
EA_EDITION_STALENESS_ERRORS = frozenset({
    "event_authority_closure_frozen_pin_stale",
    "event_authority_closure_token_ledger_stale",
})
EA_TOKEN_LEDGER_STALE = "event_authority_closure_token_ledger_stale"
EA_STALE_PIN_RE = re.compile(r"stale pin: (?P<path>[^\n]+)")
EA_EDITION_STALENESS = "event_authority_edition"
# A row the checker cannot bind to a refusal list it read is neither judged nor excused: the report says so and
# says to file a fresh one (tools-lead ruling 1201014809: a fresh validator run at landing time is acceptable).
EA_UNBOUND_PREFIX = "unbound refusal evidence: "
EA_UNBOUND_ADVICE = ("re-run the readiness validator (pm-plans-verify.py validate-implementation-readiness) so a "
                     "fresh run files a row this check can bind")


@contextmanager
def recorded_pin_refusals(helper: Any, refused: list[tuple[str, Any]]):
    """While it is open, record every ClosureInputError the helper's two token-pin readers raise.

    _closure_token_ledger files a token under `..._token_ledger_stale` exactly when one of `_pin_value` or
    `_window_pin_ok` raises ClosureInputError inside its per-token try block, and it stops reading that
    token's pins at the first one. So the refusals recorded here, in order, are the row's entries one for
    one: `count` of them and the first 20 its `sample`. Each is kept with the pin that raised it, which is
    where its stored SHA-256 comes from; see `pin_refusal_evidence`. The module attributes are restored on
    the way out; this runs in the checker's own process, after every check and export has finished, never
    in a validator.
    """
    pin_value, window_pin_ok = helper._pin_value, helper._window_pin_ok

    def recording_pin_value(root, pin, cache):
        try:
            return pin_value(root, pin, cache)
        except helper.ClosureInputError as exc:
            refused.append((str(exc), pin))
            raise

    def recording_window_pin_ok(root, token, pin, cache):
        try:
            return window_pin_ok(root, token, pin, cache)
        except helper.ClosureInputError as exc:
            refused.append((str(exc), pin))
            raise

    helper._pin_value, helper._window_pin_ok = recording_pin_value, recording_window_pin_ok
    try:
        yield refused
    finally:
        helper._pin_value, helper._window_pin_ok = pin_value, window_pin_ok


def pin_refusal_evidence(helper: Any, root: Path, detail: str, pin: Any) -> list[Any]:
    """One refusal as the run's complete evidence holds it, which the row's 20 printed entries cannot say.

    [the refusal's text, the source it names, the SHA-256 the pin stored for that source, and the SHA-256 the
    source has now]. The stored hash is the pin that raised the refusal, so a pin the edition's inventory
    disagrees with stays visible here even when the printed entry looks the same as a clean one.
    """
    match = EA_STALE_PIN_RE.fullmatch(detail)
    path = match["path"] if match else None
    observed = helper._sha_rel(root, path) if path is not None else None
    stored = pin.get("sha256") if isinstance(pin, dict) else None
    return [detail, path, stored, observed]


def refusal_evidence_sha256(entries: list[list[Any]]) -> str:
    """The digest of a complete refusal list: the one value that says two runs read the same refusals."""
    payload = json.dumps([[str(row[0]), row[1], row[2], row[3]] for row in entries],
                         separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class EventAuthorityEdition:
    """Decides whether an `event_authority_closure_frozen_pin_stale` or `..._token_ledger_stale` row is
    Event Authority edition staleness. It reads the edition the validators read and the branch's tree,
    and it decides with the helper that raised the row (scripts/pm_pnc019_currentness.py), never with a
    copy of the helper's rules. Only rows of the readiness subchecks are considered.

    The helper is loaded from the tree being checked, from the path a readiness validator of that tree loads
    it from, so a `--root` at another checkout is judged by that checkout's version of it.

    A source is moved by the branch when all of these hold: the branch changed its bytes (it is in `git diff
    --name-only <base>..HEAD` outside the regenerated paths, and the object name Git stores for it at HEAD
    differs from the one at the base, so a mode-only change does not count and line-ending conversion cannot
    fake one); the working tree holds the bytes Git checks out for HEAD there, line endings as this checkout
    writes them, so the drift the validators saw is the branch's committed edit and a clean CRLF checkout is
    not a dirty file; the edition's CURRENT_EVENT_SOURCE_INVENTORY.json lists it, so the edition hashes it;
    and its live SHA-256 differs from the one that inventory stored.

    frozen pin: the row's `pin` is one of the receipt's input pins (EA_FROZEN_RECEIPT_PIN_PATHS) and its
    `path` the path that pin names; the edition's FROZEN_CHECK_RECEIPT.json holds for it the SHA-256 the
    inventory stored for that path, which the live file no longer has; and that path is moved by the
    branch. A malformed pin, a pin the inventory disagrees with, a missing file or a pin that still
    matches keeps the row blocking.

    token ledger: the row's sample holds 20 of possibly thousands of entries, so the checker binds the run
    itself rather than trusting those 20 (`begin` before the checks, `inputs_changed` at the decision). The
    governed helper is not the landing check's to change, so nothing in it may carry evidence: the checker
    reads the whole refusal list itself, from the helper's own token check, `_closure_token_ledger`, run over
    the same edition, registry and denominator inputs `compute_closure_evidence` gives it, while
    recorded_pin_refusals records every entry it files. It turns that list into the run's complete refusal
    evidence - one [refusal, source path, the pin's stored SHA-256, the source's observed SHA-256] entry per
    refusal, with a digest of the list - and requires the reported row to be that list: the row's count must
    be that many refusals (and an int) and its 20 printed entries their first 20. Every one must be
    `stale pin: <path>` raised on a pin whose SHA-256 is the one the inventory stored, for a path the branch
    moved. Which pins are read is the helper's choice, by disposition, resolution state and rule, so a pin it
    never reads never decides anything here. The evidence is reported with the row, under
    `event_authority_edition_staleness.evidence`.

    Any failure to read the edition, the tree or git answers no. `why` keeps, by row key, why a row of
    these kinds was not excused, for the report.
    """

    def __init__(self, root: Path, edition: Path, touched: list[str], base: str):
        self.root, self.edition, self.base = root, edition, base
        self.touched = frozenset(split_touched(touched)[0])
        self.why: dict[str, str] = {}
        self.evidence: dict[str, dict[str, Any]] = {}
        self._helper: Any = None
        self._inventory: dict[str, str] | str | None = None
        self._ledger: tuple[list[tuple[str, Any]], dict[str, Any] | None, str | None] | None = None
        self._moved: dict[str, str | None] = {}
        self._inputs: dict[str, str | None] | None = None
        self._bind_reason: str | None = None
        self._last_evidence: dict[str, Any] | None = None

    def begin(self) -> None:
        """Bind the files this check reads, as they are before any check runs; a target without the helper binds nothing."""
        try:
            self._inputs = self.run_inputs()
        except Exception as exc:  # noqa: BLE001 - nothing to bind is a reason on the rows, never a crash.
            self._inputs = None
            self._bind_reason = f"{type(exc).__name__}: {exc}"

    def run_inputs(self) -> dict[str, str | None]:
        """Every file the token check reads, hashed; None records one that is not there.

        The edition's closure evidence and the helper's own constants name the set: the edition's files, the S6
        ledger, every source its pins name, the landed ledgers, the registry, the Known37 and cohort pins, the
        recount list and receipt, the frozen validator and the admission records. Hashing them before the checks
        and again at the decision is what lets the checker say a refusal list it reads is the one the readiness
        run read: any file that moved while the checks ran is named instead.
        """
        h = self.helper()
        inputs: dict[str, str | None] = {}

        def add(path: Path) -> None:
            key = str(path)
            if key not in inputs:
                try:
                    inputs[key] = hashlib.sha256(path.read_bytes()).hexdigest()
                except OSError:
                    inputs[key] = None

        def add_relative(relative: Any) -> None:
            if not isinstance(relative, str) or not relative:
                return
            try:
                add(h._contained_file(self.root, relative))
            except Exception:  # noqa: BLE001 - a path the helper refuses is a file the run cannot read.
                inputs[str(self.root / relative)] = None

        def listing(base: Path, pattern: str) -> list[str]:
            names = sorted(path.name for path in base.glob(pattern)) if base.is_dir() else []
            inputs[f"{base}/*{pattern}"] = hashlib.sha256("\n".join(names).encode("utf-8")).hexdigest()
            return names

        edition = Path(self.edition)
        if edition.is_dir():
            for path in sorted(edition.rglob("*")):
                if path.is_file():
                    add(path)
        ledger: Any = None
        try:
            ledger = self.edition_json(h.EVENT_AUTHORITY_CLOSURE_EVIDENCE_REL_PATH)["token_ledger"]["path"]
        except Exception:  # noqa: BLE001 - an unreadable edition is hashed by its files; the rerun says why.
            ledger = None
        add_relative(ledger)
        rows: list[Any] = []
        if isinstance(ledger, str):
            try:
                rows = h._strict_jsonl(h._contained_file(self.root, ledger).read_bytes())
            except Exception:  # noqa: BLE001
                rows = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            for pin in row.get("source_rows") or []:
                if isinstance(pin, dict):
                    add_relative(pin.get("path"))
        for name in ("EVENT_FAMILY_REGISTRY_REL_PATH", "EA_KNOWN37_REL_PATH", "EA_COHORT_PINS_REL_PATH",
                     "EA_DISPOSITION_LEDGER_REL_PATH", "EA_RECOUNT_LIST_REL_PATH", "EA_RECOUNT_RECEIPT_REL_PATH",
                     "EA_RECOUNT_OUTCOMES_REL_PATH", "EA_FROZEN_VALIDATOR_REL_PATH"):
            add_relative(getattr(h, name, None))
        for directory in getattr(h, "EA_LEDGER_DIRS", ()) or ():
            base = self.root / directory
            for name in listing(base, "*.jsonl"):
                add(base / name)
        records = getattr(h, "EA_ADMISSION_RECORD_DIR_REL_PATH", None)
        if isinstance(records, str):
            base = self.root / records
            for name in listing(base, "*.json"):
                add(base / name)
        return inputs

    def inputs_changed(self) -> list[str]:
        """The files this check reads whose bytes differ from the ones the run started with."""
        if self._inputs is None:
            return ["(the run's inputs were not bound before the checks)"]
        now = self.run_inputs()
        return sorted(key for key in set(now) | set(self._inputs) if now.get(key) != self._inputs.get(key))

    def helper(self) -> Any:
        """The helper the target's validators load: the one beside their own script, in this target's tree.

        `scripts/pm-implementation-readiness.py` loads `scripts/pm_pnc019_currentness.py` from its own
        directory, so a `--root` at another checkout has to be judged by that checkout's helper, not by this
        checkout's version of it: the two can file different rows for the same tree (review B3).
        """
        if self._helper is None:
            path = self.root / "scripts" / "pm_pnc019_currentness.py"
            name = "pm_landing_check_target_currentness_" + hashlib.sha256(str(path).encode("utf-8")).hexdigest()[:16]
            spec = importlib.util.spec_from_file_location(name, path)
            if spec is None or spec.loader is None:
                raise RuntimeError(f"no helper to load at {path}")
            module = importlib.util.module_from_spec(spec)
            saved_bytecode, saved_path = sys.dont_write_bytecode, list(sys.path)
            try:
                sys.dont_write_bytecode = True
                # The helper imports its sibling modules from its own directory.
                sys.path.insert(0, str(path.parent))
                sys.modules[name] = module
                spec.loader.exec_module(module)
            except BaseException:
                sys.modules.pop(name, None)
                raise
            finally:
                sys.path[:] = saved_path
                sys.dont_write_bytecode = saved_bytecode
            self._helper = module
        return self._helper

    def edition_json(self, logical: str) -> Any:
        h = self.helper()
        return h._strict_json(h._edition_path(self.edition, logical).read_bytes())

    def inventory(self) -> dict[str, str] | str:
        """The edition's stored SHA-256 per source path, or why it cannot be read."""
        if self._inventory is None:
            try:
                doc = self.edition_json(self.helper().EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH)
                sources = doc["sources"]
                if not isinstance(sources, list):
                    raise ValueError("sources is not a list")
                stored: dict[str, str] = {}
                for row in sources:
                    if not isinstance(row, dict) or not isinstance(row.get("path"), str) \
                            or not self.helper()._is_hex64(row.get("sha256")):
                        raise ValueError("a source row without a path and a SHA-256")
                    stored[row["path"]] = row["sha256"]
                self._inventory = stored
            except Exception as exc:  # noqa: BLE001 - an unreadable inventory only means nothing is excused.
                self._inventory = f"the edition's source inventory cannot be read ({type(exc).__name__}: {exc})"
        return self._inventory

    def blob(self, rev: str, path: str) -> str | None:
        """The object name Git stores for `rev:path`, or None when that revision holds no such file.

        Line-ending conversion does not change it, so two blob identities say whether a commit changed the
        bytes of a path, and a mode-only change leaves them equal.
        """
        proc = subprocess.run(["git", "--no-optional-locks", "rev-parse", "--verify", "--quiet", f"{rev}:{path}"],
                              cwd=self.root, capture_output=True, text=True)
        name = proc.stdout.strip()
        return name if proc.returncode == 0 and name else None

    def checked_out_sha256(self, rev: str, path: str) -> str | None:
        """SHA-256 of the bytes Git checks out for `rev:path` here, line endings as this checkout writes them.

        A blob can hold LF while the working tree holds CRLF (`core.autocrlf`, `text` in .gitattributes), so
        the working tree is compared with the bytes Git would write for that revision, not with the raw blob,
        and the edition's stored hashes were taken from the same representation.
        """
        proc = subprocess.run(["git", "--no-optional-locks", "cat-file", "--filters", f"{rev}:{path}"],
                              cwd=self.root, capture_output=True)
        if proc.returncode != 0:
            proc = subprocess.run(["git", "--no-optional-locks", "cat-file", "blob", f"{rev}:{path}"],
                                  cwd=self.root, capture_output=True)
            if proc.returncode != 0:
                return None
        return hashlib.sha256(proc.stdout).hexdigest()

    def unmoved(self, path: str) -> str | None:
        """None when the branch moved `path`, a source the edition hashes; otherwise why not."""
        if path not in self._moved:
            self._moved[path] = self._unmoved(path)
        return self._moved[path]

    def _unmoved(self, path: str) -> str | None:
        stored = self.inventory()
        if isinstance(stored, str):
            return stored
        if path not in self.touched:
            return f"{path} is not among the paths this branch changed"
        if path not in stored:
            return f"{path} is not a source the edition hashes"
        live = self.helper()._sha_rel(self.root, path)
        if live is None:
            return f"{path} is missing or not a contained file"
        head = self.blob("HEAD", path)
        if head is None:
            return f"{path} is not in HEAD"
        if live != self.checked_out_sha256("HEAD", path):
            return f"{path} on disk is not its committed bytes at HEAD"
        if self.blob(self.base, path) == head:
            return f"this branch did not change the bytes of {path}"
        if live == stored[path]:
            return f"the edition's stored hash of {path} still matches it"
        return None

    def frozen_pin(self, raw: dict[str, Any]) -> str | None:
        h = self.helper()
        name, path = raw.get("pin"), raw.get("path")
        if not isinstance(name, str) or h.EA_FROZEN_RECEIPT_PIN_PATHS.get(name) != path:
            return f"pin {name!r} is not a frozen receipt input pin on {path!r}"
        try:
            receipt = self.edition_json(h.EVENT_AUTHORITY_FROZEN_CHECK_RECEIPT_REL_PATH)
            stored = receipt["input_pins"][name]
        except Exception as exc:  # noqa: BLE001
            return f"the edition's frozen check receipt cannot be read ({type(exc).__name__}: {exc})"
        if not h._is_hex64(stored):
            return f"the receipt's pin {name} is not a SHA-256, so it is malformed, not stale"
        if h._sha_rel(self.root, path) == stored:
            return f"the receipt's pin {name} still matches {path}"
        reason = self.unmoved(path)
        if reason:
            return reason
        if self.inventory()[path] != stored:
            return f"the receipt's pin {name} is not the hash the edition's inventory stored for {path}"
        return None

    def ledger(self) -> tuple[list[tuple[str, Any]], dict[str, Any] | None, str | None]:
        """The helper's token check rerun: its pin refusals, its token_ledger_stale row, and why it cannot be read."""
        if self._ledger is None:
            self._ledger = self._rerun_token_check()
        return self._ledger

    def _rerun_token_check(self) -> tuple[list[tuple[str, Any]], dict[str, Any] | None, str | None]:
        h = self.helper()
        refused: list[tuple[str, Any]] = []
        failures: list[dict[str, Any]] = []
        try:
            evidence = self.edition_json(h.EVENT_AUTHORITY_CLOSURE_EVIDENCE_REL_PATH)
            relative = h._safe_relative(evidence["token_ledger"]["path"])
            occurrences_raw = h._edition_path(self.edition, h.EVENT_AUTHORITY_OCCURRENCES_REL_PATH).read_bytes()
            # The inputs compute_closure_evidence hands _closure_token_ledger; their own failures are other kinds.
            others: list[dict[str, Any]] = []
            _summary, live = h._closure_registry(self.root, others)
            known37 = h._closure_known37(self.root)
            records = h._closure_admission_records(self.root, others)
            _denominator, outcome_rows, recount_names = h._closure_denominator(
                self.root, live, known37, records, others)
            with recorded_pin_refusals(h, refused):
                h._closure_token_ledger(self.root, relative, occurrences_raw, live, outcome_rows, recount_names,
                                        failures)
        except Exception as exc:  # noqa: BLE001 - a token check that cannot be rerun excuses nothing.
            return [], None, f"the token check cannot be rerun ({type(exc).__name__}: {exc})"
        rows = [row for row in failures if row.get("error") == EA_TOKEN_LEDGER_STALE]
        if len(rows) != 1:
            return refused, None, f"the token check rerun files {len(rows)} {EA_TOKEN_LEDGER_STALE} rows, not one"
        return refused, rows[0], None

    def token_ledger(self, raw: dict[str, Any]) -> str | None:
        """Decide one token-ledger row from the complete refusal list this checker reads, not from its 20."""
        self._last_evidence = None
        if self._inputs is None:
            detail = f" ({self._bind_reason})" if self._bind_reason else ""
            return (f"{EA_UNBOUND_PREFIX}this run could not bind the files the token check reads{detail}, so "
                    f"nothing says the row's refusals are the ones readiness read; {EA_UNBOUND_ADVICE}")
        moved = self.inputs_changed()
        if moved:
            shown = ", ".join(moved[:3])
            more = f" and {len(moved) - 3} more" if len(moved) > 3 else ""
            return (f"{EA_UNBOUND_PREFIX}{len(moved)} of the files the token check reads changed while the checks "
                    f"ran ({shown}{more}), so a refusal list read now is not the one readiness read; "
                    f"{EA_UNBOUND_ADVICE}")
        refused, row, reason = self.ledger()
        if reason:
            return f"{EA_UNBOUND_PREFIX}{reason}; {EA_UNBOUND_ADVICE}"
        h = self.helper()
        entries = [pin_refusal_evidence(h, self.root, detail, pin) for detail, pin in refused]
        count = raw.get("count")
        if type(count) is not int or count != row["count"] or raw.get("sample") != row["sample"]:
            return (f"{EA_UNBOUND_PREFIX}this tree does not reproduce the row: it filed {raw.get('count')!r} "
                    f"refusals with its 20 printed entries, this tree has {len(entries)}; {EA_UNBOUND_ADVICE}")
        if len(entries) != count:
            return f"{EA_UNBOUND_PREFIX}the rerun recorded {len(entries)} refusals for a row of {count}; {EA_UNBOUND_ADVICE}"
        stored = self.inventory()
        if isinstance(stored, str):
            return stored
        for detail, path, pin_sha256, _observed in entries:
            if path is None:
                return f"a token ledger pin fails for another reason: {detail}"
            reason = self.unmoved(path)
            if reason:
                return f"a stale pin is not moved by this branch: {reason}"
            if pin_sha256 != stored[path]:
                return f"a stale pin on {path} does not hold the hash the edition's inventory stored for it"
        self._last_evidence = {
            "refusals": len(entries),
            "evidence_sha256": refusal_evidence_sha256(entries),
            "stale_paths": sorted({entry[1] for entry in entries if entry[1] is not None}),
        }
        return None

    def excuses(self, item: dict[str, Any]) -> bool:
        raw = item.get("_raw")
        if (item["error"] not in EA_EDITION_STALENESS_ERRORS or not isinstance(raw, dict)
                or (item["check"], item["subcheck"]) not in READINESS_SUBCHECKS):
            return False
        try:
            if item["error"] == "event_authority_closure_frozen_pin_stale":
                reason = self.frozen_pin(raw)
            else:
                reason = self.token_ledger(raw)
        except Exception as exc:  # noqa: BLE001 - a decision that cannot be made excuses nothing.
            reason = f"{type(exc).__name__}: {exc}"
        if reason:
            self.why[item["key"]] = reason
            self.evidence.pop(item["key"], None)
            return False
        self.why.pop(item["key"], None)
        if self._last_evidence is not None:
            self.evidence[item["key"]] = self._last_evidence
            self._last_evidence = None
        return True


def mark_event_authority_edition_staleness(items: list[dict[str, Any]], edition: "EventAuthorityEdition") -> int:
    """Mark the rows `edition` excuses as staleness, tagged `staleness: event_authority_edition`."""
    marked = 0
    for item in items:
        if not item["stale"] and edition.excuses(item):
            item["stale"] = True
            item["staleness"] = EA_EDITION_STALENESS
            marked += 1
    return marked


def excused_by_kind(on_branch: list[dict[str, Any]]) -> dict[str, int]:
    """How many reported items each staleness error kind excuses.

    One prefix can carry thousands of them, so a new failure kind underneath it would otherwise
    arrive as a slightly larger number in one line. Counting by kind makes it show up by name.
    """
    counts: dict[str, int] = {}
    for item in on_branch:
        if item["stale"]:
            counts[item["error"]] = counts.get(item["error"], 0) + 1
    return dict(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])))


def split_infrastructure(items: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Rule 3: take out the rows that say a subcheck did not finish.

    It was killed at its time bound, or by a signal from outside (the kernel's OOM killer, a
    watchdog). Such a subcheck has no result: what it would have reported is unknown, neither zero nor
    one. Its row is an infrastructure result, printed on its own line, and is never a new failure,
    growth or a blocker. Returns (infrastructure results, the other items).
    """
    infrastructure = [infrastructure_row(item) for item in items if item["error"] in INFRASTRUCTURE_ERRORS]
    rest = [item for item in items if item["error"] not in INFRASTRUCTURE_ERRORS]
    return infrastructure, rest


def infrastructure_row(item: dict[str, Any]) -> dict[str, Any]:
    raw = item["_raw"] if isinstance(item["_raw"], dict) else {}
    killed = item["error"] == KILLED_ERROR
    bound = raw.get("timeout_seconds")
    known = isinstance(bound, (int, float)) and not isinstance(bound, bool)
    row = {
        "check": item["check"],
        "subcheck": item["subcheck"],
        "error": item["error"],
        "command_id": raw.get("command_id"),
        # A timeout is killed when its bound runs out, so the bound is how long it ran; a validator
        # killed from outside reported no bound.
        "elapsed_seconds": None if killed else (bound if known else None),
    }
    if killed:
        row["kind"] = "killed"
        row["signal"] = raw.get("signal")
        row["signal_name"] = raw.get("signal_name")
    return row


def describe_infrastructure(row: dict[str, Any]) -> str:
    """One line for a subcheck that did not finish: the bound it ran to, or the signal that killed it."""
    command = f" ({row['command_id']})" if row.get("command_id") else ""
    if row.get("kind") == "killed":
        signal_name = row.get("signal_name") or (f"signal {row['signal']}" if row.get("signal") else "a signal")
        return (f"  [infrastructure] {row['check']}/{row['subcheck'] or '-'}  {row['error']}{command}  "
                f"killed by {signal_name} (an OOM kill or a watchdog); what it would report is unknown")
    limit = row.get("limit_seconds")
    at = f"at its limit of {limit} s" if limit is not None else "at its time limit"
    ran = (f"killed after {row['elapsed_seconds']} s, {at}" if row["elapsed_seconds"] is not None
           else f"killed {at}, after a time the check does not report")
    return (f"  [infrastructure] {row['check']}/{row['subcheck'] or '-'}  {row['error']}{command}  "
            f"{ran}; what it would report is unknown")


def public(item: dict[str, Any]) -> dict[str, Any]:
    """The item without the working fields that are not meant to be printed."""
    return {key: value for key, value in item.items() if not key.startswith("_")}


def bucket_of(item: dict[str, Any]) -> str:
    return f"{item['check']}|{item['subcheck']}|{item['error']}|{item['path']}"


def keyed_rows(counted: dict[str, Any]) -> int:
    """How many of a subcheck's failures are keyed: every one when its rows came from its export (its
    `exported` count, the exports brief), otherwise the ones it printed (`sampled`)."""
    return max(int(counted.get("sampled", 0) or 0), int(counted.get("exported", 0) or 0))


def grown_subchecks(
    counts: dict[str, dict[str, dict[str, int]]],
    baseline_checks: dict[str, Any],
) -> list[dict[str, Any]]:
    """Subchecks reporting more failures than the baseline recorded.

    Each check reports a true total per subcheck but prints only the first 50 or 100 of them, so
    most of a large subcheck is never keyed and never matched against the branch's paths. Comparing
    the totals is the only way a failure added above the cap announces itself. When the subcheck is
    truncated the rise stops the landing, because nothing can say whether what was added names a
    file the branch touched. A subcheck keyed from its export is not truncated: every row it counts
    was keyed and matched, so its rise is marked `keyed_from_export` and stops nothing by itself.
    """
    rows = []
    for check in sorted(counts):
        recorded = (baseline_checks.get(check) or {}).get("subchecks") or {}
        for subcheck in sorted(counts[check]):
            now = counts[check][subcheck]
            was = int((recorded.get(subcheck) or {}).get("reported", 0))
            if now["reported"] <= was:
                continue
            row = {
                "check": check,
                "subcheck": subcheck,
                "baseline_reported": was,
                "reported": now["reported"],
                "sampled": now["sampled"],
                "truncated": keyed_rows(now) < now["reported"],
            }
            if now.get("exported"):
                row["keyed_from_export"] = True
            rows.append(row)
    return rows


def partial_subchecks(
    counts: dict[str, dict[str, dict[str, int]]],
    baseline_checks: dict[str, Any],
) -> set[tuple[str, str]]:
    """Subchecks whose printed failures are only a sample, in this run or when the baseline was taken.

    Which rows land inside a 50- or 100-row sample can change without a single failure being added
    or removed, so a fingerprint appearing there for the first time means nothing. For these the
    total is the only sound comparison, and it is compared. Their rows are still read, because the
    branch match does not depend on the baseline. A subcheck keyed from its export, in this run or when
    the baseline was recorded, counts as printing every failure on that side (`keyed_rows`).
    """
    out: set[tuple[str, str]] = set()
    for check in counts:
        for name, counted in counts[check].items():
            if keyed_rows(counted) < counted["reported"]:
                out.add((check, name))
    for check, entry in (baseline_checks or {}).items():
        for name, counted in ((entry or {}).get("subchecks") or {}).items():
            if keyed_rows(counted) < int(counted.get("reported", 0)):
                out.add((check, name))
    return out


def bucket_subcheck(name: str) -> tuple[str, str]:
    check, subcheck, _rest = name.split("|", 2)
    return check, subcheck


def bucket_counts(items: list[dict[str, Any]]) -> dict[str, int]:
    """How many printed rows each bucket holds in this run, sampled subchecks included.

    In a subcheck that prints only a sample, this is the count inside the sample, and so is the
    baseline's count for it, because the baseline was built from the printed rows too.
    """
    counts: dict[str, int] = {}
    for item in items:
        name = bucket_of(item)
        counts[name] = counts.get(name, 0) + 1
    return counts


def bucket_rose(count: int, baseline_count: int | None) -> bool:
    """A bucket the baseline never saw, or one holding more rows than it recorded."""
    return baseline_count is None or count > baseline_count


def standing_of(count: int, baseline_count: int | None) -> str | None:
    """Rule 2: "pre-existing" or "improved" for a bucket the baseline holds whose count has not risen.

    A failure in such a bucket was on `main` before the branch, whatever its content says now: the
    self-test failure that listed seven failing checks on `main` and three on the branch is one row
    of one bucket both times, and only its fingerprint moved. None means the bucket is new or grew.
    """
    if bucket_rose(count, baseline_count):
        return None
    return "pre-existing" if count == baseline_count else "improved"


UNKNOWN_PRE_EXISTING = "unknown-pre-existing"


def unknown_pre_existing_subchecks(
    compared: dict[str, dict[str, dict[str, int]]],
    baseline_checks: dict[str, Any],
    run_counts: dict[str, int],
    baseline_counts: dict[str, int],
) -> dict[tuple[str, str], dict[str, int]]:
    """Subchecks the baseline only sampled, whose reported total covers every row this run prints.

    The baseline's buckets hold the rows it printed, so a row above the print cap is not in
    `baseline.json` at all. When a branch cuts the subcheck's total under the cap, that row is
    printed for the first time, names a file the branch touched, and is in no baseline bucket: it
    reads as neither staleness nor pre-existing and blocks, although main had it all along (T272;
    the audit-closure row after the stage-2 append). For such a subcheck whose total did not rise,
    no printed row can be shown to be new: every one of them was counted in the baseline's total
    whether or not its sample held it, and which rows a sample holds changes on its own. Those rows
    are `unknown-pre-existing`: reported with the row and the baseline's total, never blocking.

    A subcheck that reports more than the baseline did is not covered: a real new failure raised its
    total, and the truncated-rise rule judges that as before. One whose baseline printed every row is
    not truncated, so a row absent from the baseline there is new, as before.
    """
    out: dict[tuple[str, str], dict[str, int]] = {}
    for check in sorted(compared):
        for name in sorted(compared[check]):
            recorded = ((baseline_checks.get(check) or {}).get("subchecks") or {}).get(name) or {}
            reported = int(recorded.get("reported", 0))
            sampled = keyed_rows(recorded)
            if sampled >= reported:
                continue  # the baseline printed every row, so absence from it means new
            if compared[check][name]["reported"] > reported:
                continue  # it rose: the truncated-rise rule judges what was added
            unprinted = reported - sampled
            unmatched = sum(
                max(0, count - baseline_counts.get(bucket, 0))
                for bucket, count in run_counts.items()
                if bucket_subcheck(bucket) == (check, name)
            )
            if unmatched > unprinted:
                # T287: more unmatched rows exist than the baseline left unprinted, so at least one
                # must be new rather than hidden above the baseline's print cap.
                continue
            out[(check, name)] = {
                "baseline_total": reported,
                "baseline_sampled": sampled,
                "unprinted_rows": unprinted,
                "unmatched_rows": unmatched,
            }
    return out


def readiness_counter_is_staleness(
    row: dict[str, Any],
    items: list[dict[str, Any]],
    run_counts: dict[str, int],
    baseline_counts: dict[str, int],
    on_branch_keys: set[str] | None = None,
) -> bool:
    """Whether a readiness subcheck's rise is the growth counter of stale readiness rows.

    The readiness validator prints 50 or 100 rows of a total that every canon edit can lift, so the
    rise itself cannot be matched row by row, and a rise in a truncated subcheck otherwise stops the
    landing. It counts as staleness when the rows it did print say so: at least one printed row is a
    staleness kind whose bucket is new or grew and that names a file the branch touched (its key is
    in `on_branch_keys`), so the stale growth is visible and is the branch's, and no printed row that
    is not staleness is new or in a grown bucket, so nothing else is visibly growing. Stale growth
    that names only files the branch did not touch, such as main's own drift, does not count. Rows
    above the print cap stay unseen either way; README.md says what that leaves open.
    """
    if (row["check"], row["subcheck"]) not in READINESS_SUBCHECKS:
        return False
    stale_growth = False
    for item in items:
        if (item["check"], item["subcheck"]) != (row["check"], row["subcheck"]):
            continue
        name = bucket_of(item)
        rose = bucket_rose(run_counts.get(name, 0), baseline_counts.get(name))
        if item["stale"]:
            stale_growth = stale_growth or (rose and (on_branch_keys is None or item["key"] in on_branch_keys))
        elif rose:
            return False
    return stale_growth


def blocking_items(
    on_branch: list[dict[str, Any]],
    grown: list[dict[str, Any]],
    subcheck_growth: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """What stops a landing, by the rule in AGENTS.md.

    A failure on a file the branch touched that is neither governance staleness nor pre-existing
    (`standing` on the item, rule 2, which includes `unknown-pre-existing`); a bucket that grew whose
    error kind is not staleness; and a rise in a truncated subcheck, whose added failures nothing can
    match against the branch's paths, unless it is the readiness growth counter of stale readiness
    rows (`stale` on the row). A failure that is new but names none of the branch's files does not
    stop the landing: it is reported and pushed, exactly as the shard-check rule reads.
    """
    return (
        [item for item in on_branch if not item["stale"] and not item.get("standing")]
        + [row for row in grown if not row["stale"]]
        + [row for row in subcheck_growth if row["truncated"] and not row.get("stale")]
    )


def exit_code(
    reported: list[Any],
    grown: list[Any],
    subcheck_growth: list[Any],
    blocking: list[Any],
    infrastructure: list[Any] | tuple[Any, ...] = (),
) -> int:
    """0 only for a complete run with nothing to report (review L-08).

    A subcheck that did not finish - killed at its bound, or by a signal from outside - hides whatever
    it would have reported, so a run with one was not fully verified. Exit 1 means reported, nothing
    stops the landing, which is exactly that, so it lifts 0 to 1. It never turns a 1 into a 2 or a 2
    into a 1: a result nobody read is not evidence either way.
    """
    if not reported and not grown and not subcheck_growth and not infrastructure:
        return 0
    return 2 if blocking else 1


def bucket_evidence(
    items: list[dict[str, Any]],
    excluded: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> tuple[dict[str, int], dict[str, int], dict[str, Counter[str]]]:
    """This run's per-bucket rows, renamed-shard rows and closure fingerprints, skipping an excluded subcheck.

    `excluded` is a subcheck the check does not judge by its rows: a sample, or a run-gates copy judged by its
    complete audit-governance twin. The closure fingerprints are the run's non-stale `audit_closure_validator_error`
    rows, per bucket, which is what the whole-bucket exemption proves against the baseline's recorded ones.
    """
    seen: dict[str, int] = {}
    renamed: dict[str, int] = {}
    closure: dict[str, Counter[str]] = {}
    for item in items:
        if (item["check"], item["subcheck"]) in excluded:
            continue
        bucket = bucket_of(item)
        seen[bucket] = seen.get(bucket, 0) + 1
        if item["error"] == "missing_ref" and item["stale"]:
            renamed[bucket] = renamed.get(bucket, 0) + 1
        if item["error"] == "audit_closure_validator_error" and not item["stale"]:
            closure.setdefault(bucket, Counter())[item["key"].rsplit("|", 1)[1]] += 1
    return seen, renamed, closure


def grown_bucket_row(bucket: str, count: int, baseline_count: int,
                     renamed: dict[str, int] | None, fingerprints: set[str] | None,
                     closure: Counter[str] | None,
                     nonstale_baseline_count: int | None = None) -> dict[str, Any] | None:
    """One bucket's grown row, or None when it did not grow: the check's whole-bucket classification in one place.

    Staleness by error kind; a `missing_ref` bucket whose rows above the baseline's count are all renamed-shard
    staleness; and a complete `audit_closure_validator_error` bucket whose every current non-stale row is one
    recorded baseline fingerprint with count one (review L-07). `fingerprints` is None for a bucket the baseline
    matches by count alone, so neither row-based excuse applies to it. For `audit_closure_validator_error`, when
    the baseline recorded `nonstale_count`, any rise in non-stale rows blocks even if stale rows fell and kept
    the total bucket count level or lower.
    """
    error = bucket.split("|")[2]
    nonstale_count = sum((closure or {}).values()) if error == "audit_closure_validator_error" else 0
    nonstale_grew = (error == "audit_closure_validator_error"
                     and nonstale_baseline_count is not None
                     and nonstale_count > nonstale_baseline_count)
    if count <= baseline_count and not nonstale_grew:
        return None
    by_rename = (error == "missing_ref" and renamed is not None
                 and count - renamed.get(bucket, 0) <= baseline_count)
    stale = is_staleness_kind(error) or by_rename
    if (not stale and not nonstale_grew and error == "audit_closure_validator_error" and fingerprints is not None
            and all(n == 1 and fingerprint in fingerprints for fingerprint, n in (closure or {}).items())):
        stale = True
    row: dict[str, Any] = {"bucket": bucket, "baseline_count": baseline_count, "count": count, "stale": stale}
    if by_rename:
        row["renamed_shard_refs"] = renamed.get(bucket, 0)
    if nonstale_grew:
        row["baseline_nonstale_count"] = nonstale_baseline_count
        row["nonstale_count"] = nonstale_count
    return row


def grown_buckets(seen: dict[str, int], baseline: dict[str, int],
                  renamed: dict[str, int] | None = None,
                  fingerprints: dict[str, set[str] | None] | None = None,
                  closure: dict[str, Counter[str]] | None = None,
                  nonstale_baseline: dict[str, int] | None = None,
                  nonstale_fingerprints: dict[str, set[str] | None] | None = None) -> list[dict[str, Any]]:
    """Buckets that hold more failures than the baseline recorded.

    A bucket the baseline has never seen is left out: its failures are already named one by one in
    the new set, and reporting the bucket as well would say the same thing twice. This is the only
    way growth inside a bucket the baseline matches by count alone can be seen.

    `renamed` counts, per bucket, the `missing_ref` rows that are renamed-shard staleness
    (renamed_shard_ref). `fingerprints` is the baseline's recorded fingerprints per bucket (None for a
    count-only bucket) and `closure` this run's non-stale closure rows per bucket; `grown_bucket_row` is
    the one classification both this and the --row-report writer use.
    """
    rows = []
    for name in sorted(seen):
        if name not in baseline:
            continue
        nonstale_base = (nonstale_baseline or {}).get(name)
        expected_fps = (
            nonstale_fingerprints[name]
            if nonstale_fingerprints is not None and name in nonstale_fingerprints
            else (fingerprints or {}).get(name)
        )
        row = grown_bucket_row(name, seen[name], baseline[name], renamed,
                               expected_fps, (closure or {}).get(name), nonstale_base)
        if row is not None:
            rows.append(row)
    return rows


# ------------------------------------------------------------------------------ reading a report


def extract(check: str, report: dict[str, Any], root: Path,
            context: RenameContext | None = None) -> tuple[list[dict[str, Any]], dict[str, dict[str, int]]]:
    """Return (normalized failures, {subcheck: {"reported": n, "sampled": m}}).

    `reported` is the check's own count of failures for that subcheck; `sampled` is how many it
    printed. run-gates prints at most 50 per subcheck and audit-governance at most 100, so a rise in
    `reported` is the only way to see growth that the sample hides.
    """
    items: list[dict[str, Any]] = []
    counts: dict[str, dict[str, int]] = {}
    if check == "plan-migration-validate":
        failures = report.get("failures") or []
        counts[""] = {"reported": len(failures), "sampled": len(failures)}
        items.extend(normalize(check, "", failure, root, context) for failure in failures)
        return items, counts

    for block in report.get("failures") or []:
        if not isinstance(block, dict):
            items.append(normalize(check, "", block, root, context))
            continue
        subcheck = str(block.get("check", ""))
        sampled = block.get("failures") or []
        counts[subcheck] = {"reported": reported_count(report, subcheck, len(sampled)), "sampled": len(sampled)}
        items.extend(normalize(check, subcheck, failure, root, context) for failure in sampled)
    return items, counts


def reported_count(report: dict[str, Any], subcheck: str, fallback: int) -> int:
    """run-gates keeps per-subcheck totals under `checks`; audit-governance keeps them at top level."""
    for holder in (report.get("checks") or {}, report):
        entry = holder.get(subcheck) if isinstance(holder, dict) else None
        if isinstance(entry, dict) and isinstance(entry.get("failures"), int):
            return int(entry["failures"])
    return fallback


# ------------------------------------------------------------------------------- branch path match


def branch_paths(root: Path, base: str) -> list[str]:
    """The paths the branch's commits changed. T63: read with -z (NUL-separated, never quoted) and
    core.quotePath=false, so a path with non-ASCII characters is the path itself, as every other reader names
    it, not git's quoted form ("Plans/.evidence/\\303\\251.json")."""
    # T88 (TOOLBATCH4 pre-check finding 5): --no-renames, so a renamed file's old path is one of the branch's paths (git
    # diff's default rename detection named only the new one: on main's 9ddfa95b51, 66,989 paths against 66,990);
    # --no-ext-diff and no optional lock, so no configuration changes what is listed and nothing writes the index
    proc = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.quotePath=false", "diff", "--no-renames", "--no-ext-diff", "--name-only", "-z", f"{base}..HEAD"],
        cwd=root,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git diff --name-only {base}..HEAD failed: {(proc.stderr or b'').decode('utf-8', 'replace').strip()}")
    return sorted({path for path in proc.stdout.decode("utf-8", "surrogateescape").split("\0") if path})


PM7_INVENTORY = "Plans/settings_inventory.json"
PM7_INVENTORY_MESSAGE = "Plans inventory changed; regenerate the PM7 pages"


def pm7_inventory_stale(paths: list[str], root: Path, runner=None) -> str | None:
    """When the settings inventory is in the branch diff, the PM7 pages have to be rebuilt from it.

    Returns the blocking message only when that file changed and
    `build.py --publish-pm7 --check` fails. A clean check, or a diff that does not name the
    inventory, returns None and runs nothing.
    """
    if PM7_INVENTORY not in paths:
        return None
    run = runner or subprocess.run
    proc = run(
        ["python3", "Concepts/onboarding/opus-5.5/tools/build.py", "--publish-pm7", "--check"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        return None
    return PM7_INVENTORY_MESSAGE


def apply_pm7_inventory(code: int, message: str | None, json_mode: bool) -> int:
    """Leave `code` as exit_code computed it, unless the inventory check is blocking."""
    if not message:
        return code
    print(message, file=sys.stderr if json_mode else sys.stdout)
    return 2


def split_touched(paths: list[str]) -> tuple[list[str], list[str]]:
    """Separate the paths the branch decided from the ones regeneration rewrote.

    `Plans/_shards/**` and `Plans/.plan_index/**` are regenerated whole whenever any owner document
    changes, so every branch that edits canon "touches" the index row of every unit in the
    repository. Matching on those paths made a failure about a unit the branch never opened stop its
    landing. They are matched on unit identity instead, below.
    """
    derived = [path for path in paths if path.startswith(DERIVED_PREFIXES)]
    direct = [path for path in paths if not path.startswith(DERIVED_PREFIXES)]
    return direct, derived


def units_of_touched_docs(root: Path, paths: list[str]) -> dict[str, str]:
    """{plan_unit_id: owner document} for every unit owned by a document this branch changed.

    This is what replaces the derived paths: a failure recorded against a generated index belongs to
    the branch when the unit it names is one the branch's own documents own.
    """
    owners = {path for path in paths if path.startswith("Plans/") and path.endswith(".md")}
    index = root / PLAN_UNITS_INDEX
    if not owners or not index.is_file():
        return {}
    units: dict[str, str] = {}
    with index.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                unit = json.loads(line)
            except Exception:  # noqa: BLE001 - a malformed index row is the index's problem, not ours.
                continue
            owner = unit.get("owner_doc")
            unit_id = unit.get("plan_unit_id")
            if owner in owners and isinstance(unit_id, str) and unit_id:
                units[unit_id] = owner
    return units


def path_tokens(paths: list[str]) -> list[tuple[str, str]]:
    """(path, span-id stem) pairs. Snapshot failures name a document only through its span ids,
    for example `assistant-chat-design-S0001` for `Plans/assistant-chat-design.md`."""
    out = []
    for path in paths:
        stem = Path(path).stem if path.endswith(".md") else ""
        out.append((path, stem))
    return out


def names_branch_path(
    item: dict[str, Any],
    tokens: list[tuple[str, str]],
    root: Path,
    units: dict[str, str] | None = None,
) -> list[str]:
    """Which of the branch's paths this failure names. Wide on purpose: reporting a failure that
    only mentions a branch path is safe, missing one is not. Reads the unscrubbed failure, so a
    document named only inside a measured `actual` or `expected` list still counts.

    A failure recorded against a generated index is matched on the unit it names instead of on the
    index's own path, which every canon edit rewrites."""
    text = strip_root(canonical(item["_raw"]), root)
    hits = []
    for path, stem in tokens:
        if contains_path(text, path):
            hits.append(path)
            continue
        if stem and mentions_span_stem(text, stem):
            hits.append(path)
    if units and item["path"].startswith(DERIVED_PREFIXES):
        owner = units.get(unit_named_by(item))
        if owner and owner not in hits:
            hits.append(owner)
    return hits


def unit_named_by(item: dict[str, Any]) -> str | None:
    raw = item["_raw"]
    unit = raw.get("plan_unit_id") if isinstance(raw, dict) else None
    return unit if isinstance(unit, str) else None


def contains_path(text: str, path: str) -> bool:
    start = 0
    while True:
        index = text.find(path, start)
        if index < 0:
            return False
        after = text[index + len(path) : index + len(path) + 1]
        if after not in {"/", "-", "_"} and not after.isalnum():
            return True
        start = index + 1


def mentions_span_stem(text: str, stem: str) -> bool:
    """A snapshot failure names a document only through its span ids: `<stem>-S0001` for
    `Plans/<stem>.md`. The quotes keep the id a whole JSON value, so `assistant-chat` does not
    match `assistant-chat-design-S0001`."""
    pattern = SPAN_ID_RE_CACHE.get(stem)
    if pattern is None:
        pattern = re.compile('"' + re.escape(stem) + r'-S\d+"')
        SPAN_ID_RE_CACHE[stem] = pattern
    return pattern.search(text) is not None


# -------------------------------------------------------------------------------------- baseline


def build_baseline(
    commit: str,
    run_dir: str,
    items: list[dict[str, Any]],
    counts: dict[str, dict[str, dict[str, int]]],
    statuses: dict[str, str],
    max_fingerprints: int,
    untracked_inputs: list[str],
    export_items: list[dict[str, Any]] | tuple[dict[str, Any], ...] = (),
    readiness_inputs: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """The baseline document. `items` are the rows the checks printed; `export_items` the complete rows
    of the subchecks keyed from their export (the exports brief), whose counts carry `exported`.

    `buckets` holds the printed rows of every subcheck, the exported ones included, because a landing
    whose export falls back compares its printed sample with the baseline's printed sample, as before.
    `export_buckets` holds the exported rows, which a landing keyed from its own export, or printing
    every failure, compares with instead.
    """
    return {
        "schema_id": BASELINE_SCHEMA_ID,
        "recorded_at_utc": utc_now(),
        "commit": commit,
        "run_dir": run_dir,
        "max_fingerprints_per_bucket": max_fingerprints,
        "untracked_inputs": sorted(untracked_inputs),
        "readiness_audit_inputs": readiness_inputs,
        "checks": {
            check: {
                "status": statuses.get(check, "unknown"),
                "failure_total": sum(c["reported"] for c in counts.get(check, {}).values()),
                "subchecks": {name: counts[check][name] for name in sorted(counts.get(check, {}))},
            }
            for check in CHECKS
        },
        "buckets": bucket_rows(items, max_fingerprints),
        # Complete-export subchecks record fingerprints for every row regardless of --max-fingerprints,
        # so large exported buckets (e.g. >200 audit-closure rows) never degrade to count-only.
        "export_buckets": bucket_rows(list(export_items), None),
    }


def bucket_rows(items: list[dict[str, Any]], max_fingerprints: int | None) -> list[dict[str, Any]]:
    """The baseline's rows for these failures: one per bucket, with its count and fingerprints."""
    buckets: dict[str, list[str]] = {}
    nonstale_buckets: dict[str, list[str]] = {}
    for item in items:
        name = bucket_of(item)
        fingerprint = item["key"].rsplit("|", 1)[1]
        buckets.setdefault(name, []).append(fingerprint)
        if item["error"] == "audit_closure_validator_error" and not item["stale"]:
            nonstale_buckets.setdefault(name, []).append(fingerprint)
    rows = []
    for name in sorted(buckets):
        check, subcheck, error, path = name.split("|", 3)
        fingerprints = sorted(set(buckets[name]))
        row: dict[str, Any] = {
            "check": check,
            "subcheck": subcheck,
            "error": error,
            "path": path,
            "count": len(buckets[name]),
        }
        # Big buckets are the mass residue. Storing every fingerprint would make a file that is
        # rewritten on a schedule megabytes long, so they are matched by count instead, and the
        # baseline says which ones those are. Complete-export buckets pass max_fingerprints=None.
        row["fingerprints"] = (
            fingerprints if max_fingerprints is None or len(fingerprints) <= max_fingerprints else None
        )
        if error == "audit_closure_validator_error":
            nonstale = nonstale_buckets.get(name, [])
            nonstale_fps = sorted(set(nonstale))
            row["nonstale_count"] = len(nonstale)
            row["nonstale_fingerprints"] = (
                nonstale_fps if max_fingerprints is None or len(nonstale_fps) <= max_fingerprints else None
            )
        rows.append(row)
    return rows


def load_baseline(path: Path) -> dict[str, Any]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("schema_id") != BASELINE_SCHEMA_ID:
        raise ValueError(f"{path} is not a {BASELINE_SCHEMA_ID} document")
    return doc


def baseline_index(
    doc: dict[str, Any],
    exported: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> tuple[dict[str, set[str] | None], dict[str, int]]:
    """({bucket: fingerprints, or None for a count-only bucket}, {bucket: count}) of a baseline.

    A subcheck in `exported` is read from `export_buckets`, the complete rows the baseline recorded from
    its export, instead of from its printed sample in `buckets` (the exports brief).
    """
    known: dict[str, set[str] | None] = {}
    counts: dict[str, int] = {}
    for field in ("buckets", "export_buckets"):
        for row in doc.get(field) or []:
            if ((row["check"], row.get("subcheck", "")) in exported) != (field == "export_buckets"):
                continue
            name = f"{row['check']}|{row.get('subcheck', '')}|{row['error']}|{row.get('path', '')}"
            fingerprints = row.get("fingerprints")
            known[name] = set(fingerprints) if isinstance(fingerprints, list) else None
            counts[name] = int(row.get("count", 0))
    return known, counts


def baseline_closure_nonstale(
    doc: dict[str, Any],
    exported: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> tuple[dict[str, set[str] | None], dict[str, int]]:
    """({bucket: non-stale fingerprints, or None if count-only}, {bucket: non-stale count}) for closure buckets.

    Only buckets whose baseline row records `nonstale_count` appear here; older baselines omit it and
    fall back to the bucket's total count and fingerprints.
    """
    known_nonstale: dict[str, set[str] | None] = {}
    counts_nonstale: dict[str, int] = {}
    for field in ("buckets", "export_buckets"):
        for row in doc.get(field) or []:
            if ((row["check"], row.get("subcheck", "")) in exported) != (field == "export_buckets"):
                continue
            if row.get("error") != "audit_closure_validator_error" or "nonstale_count" not in row:
                continue
            name = f"{row['check']}|{row.get('subcheck', '')}|{row['error']}|{row.get('path', '')}"
            fps = row.get("nonstale_fingerprints")
            known_nonstale[name] = set(fps) if isinstance(fps, list) else None
            counts_nonstale[name] = int(row["nonstale_count"])
    return known_nonstale, counts_nonstale


def git_out(root: Path, *args: str) -> str | None:
    """A git command's stdout, stripped, or None when the command fails."""
    proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def commit_of(root: Path, rev: str) -> str | None:
    return git_out(root, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")


def baseline_currency(
    root: Path,
    baseline_commit: Any,
    base: str,
    max_age_days: int = MAX_BASELINE_AGE_DAYS,
) -> dict[str, Any]:
    """Whether rule 2 may be applied at this landing: only against a current baseline (review L-05).

    Current means that the commit the baseline names is an ancestor of the base, the branch's rebase
    target, and at most `max_age_days` older than it by committer time. Rule 2 compares a bucket's
    count with the baseline's, not with main's, so a failure main fixed after the baseline's commit,
    and that a branch brings back on a file it edits, reads as pre-existing; the older the baseline,
    the more such regressions it would excuse. Returns what was found, `rule_two_applies`, and the
    reason in words.
    """
    found: dict[str, Any] = {
        "baseline_commit": baseline_commit if isinstance(baseline_commit, str) else None,
        "base": base,
        "base_commit": commit_of(root, base),
        "ancestor": None,
        "age_days": None,
        "max_age_days": max_age_days,
        "rule_two_applies": False,
    }
    if not isinstance(baseline_commit, str) or not baseline_commit.strip():
        found["reason"] = "the baseline names no commit"
        return found
    name = baseline_commit[:12]
    commit = commit_of(root, baseline_commit)
    if commit is None:
        found["reason"] = f"its commit {name} is not a commit this repository has"
        return found
    if found["base_commit"] is None:
        found["reason"] = f"the base {base} is not a commit this repository has"
        return found
    # `--base` is usually a name such as origin/main; say which commit it named.
    named = "" if found["base_commit"].startswith(base) else f" ({found['base_commit'][:12]})"
    where = f"the base {base}{named}"
    found["ancestor"] = subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, found["base_commit"]], cwd=root, capture_output=True
    ).returncode == 0
    times = [git_out(root, "show", "-s", "--format=%ct", rev) for rev in (commit, found["base_commit"])]
    seconds = int(times[1]) - int(times[0]) if all(t and t.isdigit() for t in times) else None
    if seconds is not None:
        found["age_days"] = round(seconds / 86400, 2)
    if not found["ancestor"]:
        found["reason"] = f"its commit {name} is not an ancestor of {where}"
    elif seconds is None:
        found["reason"] = f"the commit times of {name} and {where} could not be read"
    elif seconds > max_age_days * 86400:
        found["reason"] = (f"its commit {name} is {seconds / 86400:.2f} days older than {where}, more than "
                           f"the {max_age_days} rule 2 allows")
    else:
        found["rule_two_applies"] = True
        found["reason"] = (f"its commit {name} is an ancestor of {where} and {max(seconds, 0) / 86400:.2f} "
                           f"days older than it, within {max_age_days}")
    return found


def stale_baseline_notice(currency: dict[str, Any]) -> list[str]:
    """The first lines of a report whose baseline is not current: rule 2 is off, and why."""
    return [
        "pm-landing-check: the baseline is stale, so rule 2 (pre-existing failures never block) is off "
        f"for this landing: {currency['reason']}.",
        "  A failure in a baseline bucket whose count has not risen is judged as it was before rule 2: "
        "on a file this branch touched it stops the landing, and one whose content changed is new.",
        "  Re-record the baseline before the next landing (--record-baseline in a full checkout at main, "
        "by the nightly runbook in reports/landing-checks/README.md), never to make this landing pass.",
    ]


# --------------------------------------------------------------------- validators both aggregates run


def listed_totals(check: str, report: dict[str, Any]) -> dict[str, int]:
    """Every subcheck an aggregate ran, passing ones too, with its reported total.

    run-gates keeps them under `checks`, audit-governance at its top level. The failure blocks name
    only the subcheck that failed, so a copy that passed is found here, with 0.
    """
    if check == "run-gates":
        holder = report.get("checks") if isinstance(report.get("checks"), dict) else {}
    elif check == "audit-governance":
        holder = report
    else:
        return {}
    return {
        name: int(entry["failures"])
        for name, entry in holder.items()
        if isinstance(entry, dict) and isinstance(entry.get("failures"), int) and not isinstance(entry.get("failures"), bool)
    }


def escape_newlines(text: str) -> str:
    return text.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")


def subcheck_totals(
    counts: dict[str, dict[str, dict[str, int]]],
    listed: dict[str, dict[str, int]],
    did_not_finish: set[tuple[str, str]],
) -> dict[str, int | None]:
    """Every subcheck's total in this run by `check/subcheck`, passing ones too; None for one that did not finish
    (timed out or killed).

    Reported only, for comparing one run with the next (scripts/pm-land.py does, inside a batch). Nothing here
    judges it, and the baseline does not record it.
    """
    totals: dict[str, int | None] = {}
    for check in CHECKS:
        here, others = counts.get(check) or {}, listed.get(check) or {}
        for name in sorted(set(here) | set(others)):
            total = None if (check, name) in did_not_finish else here[name]["reported"] if name in here else others[name]
            totals[f"{check}/{name or '-'}"] = total
    return totals


def write_row_report(
    path: Path,
    root: Path,
    base: str,
    touched: list[str],
    items: list[dict[str, Any]],
    counts: dict[str, dict[str, dict[str, int]]],
    listed: dict[str, dict[str, int]],
    did_not_finish: set[tuple[str, str]],
    partial: set[tuple[str, str]],
    paired: set[tuple[str, str]],
    fingerprints: dict[str, set[str] | None],
    validate_inputs: Callable[[], None] | None = None,
    nonstale_fingerprints: dict[str, set[str] | None] | None = None,
) -> None:
    """--row-report: every row each subcheck gave in this run, for telling what one run added since another.

    A subcheck is `complete` when every row it counted is here: it printed them all, or is keyed from an export whose
    total matches. Each staleness row carries `names`, the paths of `branch_paths` it names, the regenerated ones too, and
    a deleted or renamed path, since evidence rows name shards. `touched` is that list, already read with the hardened
    diff, so this never runs a second, unhardened one. `grown_stale` is `grown_bucket_row`, the check's own
    whole-bucket classification, asked of it so that the two cannot differ: a row can be `stale` by its detail text
    alone, a renamed shard counts only in a subcheck compared by its rows, and the audit-closure exemption needs the
    bucket's whole set of non-stale fingerprints, which `bucket_evidence` supplies. Nothing here judges any of it,
    and it is written only when asked for. scripts/pm-land.py reads it inside a batch.
    """
    direct, derived = split_touched(touched)
    tokens = path_tokens(direct) + [(name, "") for name in derived]
    units = units_of_touched_docs(root, direct)
    named: dict[tuple[str, str], list[str]] = {}
    rows: dict[str, list[dict[str, Any]]] = {}
    excluded = set(partial) | set(paired)
    _seen, renamed, closure = bucket_evidence(items, excluded)
    for item in items:
        names: list[str] = []
        if item["stale"]:
            seen = (canonical(item["_raw"]), item["path"])
            if seen not in named:
                named[seen] = names_branch_path(item, tokens, root, units)
            names = named[seen]
        bucket = bucket_of(item)
        mine = (item["check"], item["subcheck"]) not in excluded
        row_renamed = ({bucket: 1} if item["error"] == "missing_ref" and item["stale"] and mine else {})
        closure_fps = (nonstale_fingerprints[bucket]
                       if nonstale_fingerprints is not None and bucket in nonstale_fingerprints
                       else fingerprints.get(bucket))
        grown = (grown_bucket_row(bucket, 1, 0, row_renamed, closure_fps, closure.get(bucket))
                 if mine else None)
        rows.setdefault(f"{item['check']}/{item['subcheck'] or '-'}", []).append(
            {"key": item["key"], "stale": item["stale"],
             # Staleness by error kind alone, which no sample or missing baseline can make uncertain: `grown_stale`
             # is the whole-bucket classification and is false when the baseline only sampled the subcheck, so a
             # batch needs both to excuse a stale row it can see in full (review ASTRA A2-5).
             "kind_stale": is_staleness_kind(item["error"]),
             "grown_stale": bool(grown and grown["stale"]), "names": names})
    subchecks = {}
    for name, total in subcheck_totals(counts, listed, did_not_finish).items():
        mine = rows.get(name, [])
        complete = total is not None and len(mine) == total
        subchecks[name] = {"reported": total, "complete": complete, "rows": mine if complete else []}
    payload = json.dumps({"schema_id": "pm.landing_check.rows.v1", "base": base, "subchecks": subchecks},
                         sort_keys=True) + "\n"
    if validate_inputs is not None:
        validate_inputs()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")


def aggregate_subcheck_commands(
    root: Path,
    names: dict[str, set[str]],
    timeout_seconds: int,
) -> dict[tuple[str, str], str]:
    """What each aggregate subcheck runs, as scripts/pm-plans-verify.py itself decides it (review L-07).

    Both aggregates re-invoke a subcheck as `pm-plans-verify.py <command> --report <tmp> <arguments>`
    and take the command and the arguments from the subcheck's name with the script's own
    `_aggregate_subcheck_command_id` and `_aggregate_subcheck_cli_args`, read here from the checked
    tree. Two subchecks that map to the same command line run the same validator; `verify_spec_lock`,
    which run-gates runs in-process, calls the function its `verify-spec-lock` command runs. Raises
    when the script or those two functions cannot be read. Writes no bytecode and leaves sys.path as
    it found it.
    """
    return {key: " ".join(argv) for key, argv in aggregate_subcheck_argv(root, names, timeout_seconds).items()}


def aggregate_subcheck_argv(
    root: Path,
    names: dict[str, set[str]],
    timeout_seconds: int,
) -> dict[tuple[str, str], list[str]]:
    """The command and the arguments each aggregate subcheck runs, as a list: what
    aggregate_subcheck_commands joins into one line, and what run_export runs (the exports brief).
    Read from the checked tree's scripts/pm-plans-verify.py with its own `_aggregate_subcheck_command_id`
    and `_aggregate_subcheck_cli_args`; raises when the script or those two functions cannot be read.
    """
    path = root / "scripts" / "pm-plans-verify.py"
    if not path.is_file():
        raise RuntimeError("scripts/pm-plans-verify.py is missing")
    spec = importlib.util.spec_from_file_location("pm_plans_verify_subcheck_commands", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("scripts/pm-plans-verify.py cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    saved_path, saved_bytecode = list(sys.path), sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = saved_path
        sys.dont_write_bytecode = saved_bytecode
    command_of = getattr(module, "_aggregate_subcheck_command_id")
    arguments_of = getattr(module, "_aggregate_subcheck_cli_args")
    # The aggregates give their subchecks neither a run directory nor a registry of their own.
    namespace = argparse.Namespace(subcheck_timeout_seconds=timeout_seconds)
    return {
        (check, name): [str(command_of(name)),
                        *(str(arg) for arg in arguments_of(name, namespace, timeout_seconds=timeout_seconds))]
        for check in sorted(names)
        for name in sorted(names[check])
    }


def tree_state(root: Path) -> dict[str, Any]:
    """HEAD and a digest of every file under scripts/, where the validators live (review L-07).

    Taken before the first aggregate and after the second: when neither moved, both aggregates ran
    the same validator code at the same commit.
    """
    scripts = root / "scripts"
    files = sorted(
        path for path in scripts.rglob("*") if path.is_file() and "__pycache__" not in path.parts
    ) if scripts.is_dir() else []
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0")
        try:
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        except OSError:
            digest.update(b"<unreadable>")
    return {"head": git_out(root, "rev-parse", "HEAD"), "scripts_sha256": digest.hexdigest()}


def version_change(before: dict[str, Any] | None, after: dict[str, Any] | None) -> str | None:
    """Why the two aggregates may not have run the same validator version, or None."""
    if before is None or after is None:
        return "the validator version could not be compared between the two aggregate runs"
    if before["head"] != after["head"]:
        return (f"HEAD moved from {str(before['head'])[:12]} to {str(after['head'])[:12]} between the two "
                "aggregate runs")
    if before["scripts_sha256"] != after["scripts_sha256"]:
        return "a file under scripts/ changed between the two aggregate runs"
    return None


def row_tail(item: dict[str, Any]) -> str:
    """A failure's key without its check and subcheck: the same failure, printed by either aggregate."""
    return item["key"].split("|", 2)[2]


def pair_validators(
    counts: dict[str, dict[str, dict[str, int]]],
    listed: dict[str, dict[str, int]],
    baseline_checks: dict[str, Any],
    did_not_finish: set[tuple[str, str]],
    items: list[dict[str, Any]],
    commands: dict[tuple[str, str], str] | str,
    changed: str | None,
    keyed: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
    killed_checks: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> list[dict[str, Any]]:
    """Review L-07: which run-gates copies of a validator are judged by their audit-governance copy.

    One row for every run-gates subcheck whose printed failures are only a sample, in this run or
    when the baseline was recorded, since those are the copies the baseline cannot key in full. Such
    a copy is paired with the audit-governance subcheck that runs the same command, and judged by its
    rows, only when both ran the same validator at the same version in this run (`changed` is None),
    both finished, their totals agree, the audit-governance copy printed every failure now and at
    the baseline, and every row the run-gates copy printed is among its rows, which with the equal
    totals is the evidence that both saw the same inputs. Otherwise the row says why not, and the
    run-gates copy keeps the truncated rule. `commands` is what each subcheck runs, or why that could
    not be read. A run-gates copy in `keyed` has every failure keyed from an export, in this run and at
    the baseline or printed in full on the other side, so it is no sample and gets no row (the exports
    brief).
    """
    recorded = {check: ((baseline_checks.get(check) or {}).get("subchecks") or {})
                for check in ("run-gates", "audit-governance")}

    def now(check: str, name: str) -> dict[str, int]:
        counted = (counts.get(check) or {}).get(name)
        if counted:
            return {"reported": int(counted["reported"]), "sampled": int(counted["sampled"])}
        return {"reported": int((listed.get(check) or {}).get(name, 0)), "sampled": 0}

    def then(check: str, name: str) -> dict[str, int]:
        entry = recorded[check].get(name) or {}
        return {"baseline_reported": int(entry.get("reported", 0)), "baseline_sampled": int(entry.get("sampled", 0))}

    def rows_of(check: str, name: str) -> Counter:
        return Counter(row_tail(item) for item in items if (item["check"], item["subcheck"]) == (check, name))

    pairs = []
    for name in sorted(set(counts.get("run-gates") or {}) | set(recorded["run-gates"])):
        if ("run-gates", name) in keyed:
            continue
        own = {**now("run-gates", name), **then("run-gates", name)}
        if own["sampled"] >= own["reported"] and own["baseline_sampled"] >= own["baseline_reported"]:
            continue
        row: dict[str, Any] = {
            "run_gates": name, "audit_governance": None, "command": None, "paired": False,
            "judged": f"run-gates/{name}", "run_gates_counts": own, "audit_governance_counts": None,
        }
        pairs.append(row)
        if isinstance(commands, str):
            row["reason"] = f"what each subcheck runs could not be read from scripts/pm-plans-verify.py ({commands})"
            continue
        row["command"] = commands.get(("run-gates", name))
        twins = sorted(other for (check, other), line in commands.items()
                       if check == "audit-governance" and row["command"] is not None and line == row["command"])
        if len(twins) != 1:
            row["reason"] = ("no audit-governance subcheck runs the same command" if not twins else
                             f"more than one audit-governance subcheck runs the same command: {', '.join(twins)}")
            continue
        twin = twins[0]
        other = {**now("audit-governance", twin), **then("audit-governance", twin)}
        row["audit_governance"], row["audit_governance_counts"] = twin, other
        unmatched = 0
        if ("run-gates", name) in did_not_finish:
            outcome = "was killed by a signal" if ("run-gates", name) in killed_checks else "timed out"
            row["reason"] = f"the run-gates copy {outcome}"
        elif ("audit-governance", twin) in did_not_finish:
            outcome = "was killed by a signal" if ("audit-governance", twin) in killed_checks else "timed out"
            row["reason"] = f"the audit-governance copy {outcome}"
        elif changed:
            row["reason"] = changed
        elif own["reported"] != other["reported"]:
            row["reason"] = f"the totals disagree: run-gates {own['reported']}, audit-governance {other['reported']}"
        elif other["sampled"] < other["reported"]:
            row["reason"] = (f"the audit-governance copy prints {other['sampled']} of {other['reported']}, so its "
                             "rows do not key every failure")
        elif other["baseline_sampled"] < other["baseline_reported"]:
            row["reason"] = (f"the audit-governance copy printed {other['baseline_sampled']} of "
                             f"{other['baseline_reported']} when the baseline was recorded, so the baseline does "
                             "not key every failure either")
        else:
            missing = rows_of("run-gates", name)
            missing.subtract(rows_of("audit-governance", twin))
            unmatched = sum(count for count in missing.values() if count > 0)
            if unmatched:
                row["reason"] = (f"{unmatched} of the rows the run-gates copy printed "
                                 f"{'is' if unmatched == 1 else 'are'} not among the audit-governance copy's rows")
            else:
                row["paired"] = True
                row["judged"] = f"audit-governance/{twin}"
                row["reason"] = (f"the same command ({row['command']}) at the same version, totals "
                                 f"{own['reported']} = {other['reported']}, and every run-gates row is among the "
                                 f"audit-governance rows, which are all {other['reported']} of its failures "
                                 f"(all {other['baseline_reported']} at the baseline)")
    return pairs


def describe_pair(row: dict[str, Any]) -> str:
    counted = row["run_gates_counts"]
    own = f"{counted['sampled']} of {counted['reported']} printed"
    if counted["baseline_sampled"] < counted["baseline_reported"]:
        own += f", {counted['baseline_sampled']} of {counted['baseline_reported']} in the baseline"
    if row["paired"]:
        return (f"    [paired    ] run-gates/{row['run_gates']} ({own}) is judged by "
                f"audit-governance/{row['audit_governance']}: {row['reason']}")
    twin = f" and audit-governance/{row['audit_governance']}" if row["audit_governance"] else ""
    return (f"    [not paired] run-gates/{row['run_gates']}{twin} ({own}): {row['reason']}; the run-gates copy "
            "is judged on its own, by the truncated rule")


# ------------------------------------------------------------- subchecks keyed from their export


def run_export(root: Path, argv: list[str], timeout_seconds: int,
               base_env: dict[str, str] | None = None,
               slot_pool=None) -> dict[str, Any]:
    """Run one subcheck's command on its own and read the report it writes: its export (the exports brief).

    `argv` is the command and its arguments exactly as pm-plans-verify.py builds them for the aggregates
    (aggregate_subcheck_argv). It runs the way an aggregate runs it: `python3 scripts/pm-plans-verify.py
    <command> --report <file> <arguments>` from the root, in a process group of its own, marked as an
    aggregate's child so that a validator it starts stays in that group, and killed with the whole group
    when `timeout_seconds` runs out. The file is in a scratch directory outside the repository and is
    deleted again; like the aggregates, it reads the command's stdout when the file is empty. Returns
    {"report": the report or None, "timed_out": bool, "error": why it could not be read or None,
    "elapsed_seconds": how long it ran}. `slot_pool` is the run's shared ValidatorSlots: the export
    holds one slot while it runs, exactly as an aggregate validator does, and the start gate lets it
    start at once because it runs after the checks, with nothing else of the run alive.
    """
    held = slot_pool.hold(argv[0] if argv else "an export") if slot_pool is not None else nullcontext()
    with held:
        started = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="pm-landing-check-export-") as scratch:
            report_file = Path(scratch) / "export.json"
            command = [sys.executable, "scripts/pm-plans-verify.py", argv[0], "--report", str(report_file),
                       *argv[1:]]
            env = target_environment(base_env)
            env[AGGREGATE_CHILD_ENV] = "1"
            proc = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, start_new_session=True, env=env)
            try:
                out, err = proc.communicate(timeout=timeout_seconds if timeout_seconds > 0 else None)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except OSError:
                    try:
                        proc.kill()
                    except OSError:
                        pass
                try:
                    proc.communicate(timeout=5)
                except Exception:  # noqa: BLE001 - the group is killed; nothing more to read.
                    pass
                return {"report": None, "timed_out": True, "error": None,
                        "elapsed_seconds": round(time.monotonic() - started, 1)}
            elapsed = round(time.monotonic() - started, 1)
            written = report_file.is_file() and report_file.stat().st_size > 0
            payload = report_file.read_text(encoding="utf-8") if written else out
    try:
        report = json.loads(payload)
    except Exception as exc:  # noqa: BLE001 - an unreadable export only means the truncated rule applies.
        return {"report": None, "timed_out": False, "elapsed_seconds": elapsed,
                "error": f"its report is not JSON ({exc}); returncode {proc.returncode}; "
                         f"stderr tail: {(err or '')[-300:].strip()}"}
    if not isinstance(report, dict) or not isinstance(report.get("failures"), list):
        return {"report": None, "timed_out": False, "elapsed_seconds": elapsed,
                "error": "its report holds no list of failures"}
    return {"report": report, "timed_out": False, "error": None, "elapsed_seconds": elapsed}


def keep_export(keep_dir: Path, name: str, argv: list[str], result: dict[str, Any]) -> None:
    """With --keep-check-reports, keep an export as DIR/exports/<name>.json beside the check reports, so a
    replay can feed it back: its command line, how the run ended and the report it wrote."""
    folder = keep_dir / "exports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.json").write_text(json.dumps({"argv": argv, **result}, indent=1, sort_keys=True) + "\n",
                                         encoding="utf-8")


def key_from_exports(
    root: Path,
    counts: dict[str, dict[str, dict[str, int]]],
    baseline_checks: dict[str, Any] | None,
    did_not_finish: set[tuple[str, str]],
    argv_map: dict[tuple[str, str], list[str]] | str,
    timeout_seconds: int,
    keep_dir: Path | None = None,
    items: list[dict[str, Any]] | tuple[dict[str, Any], ...] = (),
    context: RenameContext | None = None,
    env: dict[str, str] | None = None,
    slot_pool=None,
    *,
    export_commands: frozenset[str] | None = None,
    no_export_commands: dict[str, str] | None = None,
) -> tuple[dict[tuple[str, str], list[dict[str, Any]]], list[dict[str, Any]]]:
    """The exports brief: key each subcheck that prints only a sample from its complete export.

    One row for every run-gates or audit-governance subcheck whose printed failures are a sample in this
    run and that did not time out, saying whether it was keyed and why. It is keyed when its command
    writes a complete export (EXPORT_COMMANDS), the baseline holds its rows in full, printed or recorded
    from an export (`baseline_checks` is None when a baseline is being recorded), the export finished
    within `timeout_seconds` and could be read, the export's total equals the printed total, and every row
    the aggregate printed for it (`items`) is among the export's rows, the evidence that the second run saw
    what the aggregate saw (review X-09, as L-07 takes the same evidence). One
    command line is run once, for every subcheck that runs it. Sets `exported` on the count of every
    keyed subcheck and returns ({(check, subcheck): the export's rows, normalized}, the rows).
    """
    allowed_exports = EXPORT_COMMANDS if export_commands is None else export_commands
    disallowed_exports = NO_EXPORT_COMMANDS if no_export_commands is None else no_export_commands
    rows: list[dict[str, Any]] = []
    planned: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for check in ("run-gates", "audit-governance"):
        for name in sorted(counts.get(check) or {}):
            counted = counts[check][name]
            if counted["sampled"] >= counted["reported"] or (check, name) in did_not_finish:
                continue
            row: dict[str, Any] = {
                "check": check, "subcheck": name, "command": None, "reported": counted["reported"],
                "sampled": counted["sampled"], "keyed": False, "case": "no_export", "reason": "", "exported": None,
            }
            rows.append(row)
            if isinstance(argv_map, str):
                # Not `no_export`: that says the producer named a validator that writes no complete export. Here
                # nothing could be read, so no batch may take the sample as permanent (review ASTRA A2-1).
                row["case"] = "mapping_unreadable"
                row["reason"] = f"what it runs could not be read from scripts/pm-plans-verify.py ({argv_map})"
                continue
            argv = argv_map.get((check, name))
            if not argv:
                row["case"] = "mapping_unreadable"
                row["reason"] = "scripts/pm-plans-verify.py names no command for it"
                continue
            row["command"] = argv[0]
            if argv[0] not in allowed_exports:
                if argv[0] in disallowed_exports:
                    row["reason"] = f"{argv[0]} writes no complete export: {disallowed_exports[argv[0]]}"
                else:
                    # Not `no_export`: only a validator the producer positively names as writing no complete export
                    # is a permanent sample. A command in neither list is unaudited, so its counts are unknown
                    # (review R7-B2).
                    row["case"] = "command_unread"
                    row["reason"] = f"{argv[0]} is not among the commands read to write a complete export"
                continue
            if baseline_checks is not None:
                was = ((baseline_checks.get(check) or {}).get("subchecks") or {}).get(name) or {}
                if keyed_rows(was) < int(was.get("reported", 0)):
                    row["case"] = "baseline_sample"
                    row["reason"] = (f"the baseline printed {int(was.get('sampled', 0))} of its "
                                     f"{int(was.get('reported', 0))} and recorded no export, so it holds no complete "
                                     "rows to compare an export with")
                    continue
            planned.setdefault(tuple(argv), []).append(row)

    exported: dict[tuple[str, str], list[dict[str, Any]]] = {}
    commands = Counter(argv[0] for argv in planned)
    for argv in sorted(planned):
        result = run_export(root, list(argv), timeout_seconds, env, slot_pool)
        if keep_dir is not None:
            unique = commands[argv[0]] == 1
            keep_export(keep_dir, argv[0] if unique else f"{argv[0]}-{hashlib.sha256(' '.join(argv).encode()).hexdigest()[:8]}",
                        list(argv), result)
        report = result.get("report")
        failures = report.get("failures") if isinstance(report, dict) else None
        # An export interrupted at its bound or by a signal cannot key the aggregate's rows.
        errors = {failure.get("error") for failure in failures if isinstance(failure, dict)
                  and isinstance(failure.get("error"), str)} if isinstance(failures, list) else set()
        for row in planned[argv]:
            row["elapsed_seconds"] = result.get("elapsed_seconds")
            if KILLED_ERROR in errors:
                row["case"] = "export_killed"
                row["reason"] = f"its export ({argv[0]}) was killed by a signal"
            elif result.get("timed_out") or errors & INFRASTRUCTURE_ERRORS:
                row["case"] = "export_timeout"
                row["reason"] = f"its export ({argv[0]}) did not finish within {timeout_seconds} s"
            elif not isinstance(failures, list):
                row["case"] = "export_unreadable"
                row["reason"] = f"its export ({argv[0]}) could not be read: {result.get('error')}"
            elif len(failures) != row["reported"]:
                row["case"], row["exported"] = "total_mismatch", len(failures)
                row["reason"] = (f"its export ({argv[0]}) holds {len(failures)} rows, but the printed total is "
                                 f"{row['reported']}")
            else:
                key = (row["check"], row["subcheck"])
                rows_now = [normalize(row["check"], row["subcheck"], failure, root, context) for failure in failures]
                printed = Counter(item["key"] for item in items if (item["check"], item["subcheck"]) == key)
                printed.subtract(Counter(item["key"] for item in rows_now))
                unmatched = sum(count for count in printed.values() if count > 0)
                if unmatched:
                    row["case"], row["exported"] = "rows_mismatch", len(failures)
                    row["reason"] = (f"its export ({argv[0]}) holds all {len(failures)} rows, but {unmatched} of the "
                                     f"rows the aggregate printed {'is' if unmatched == 1 else 'are'} not among them")
                    continue
                row["case"], row["exported"], row["keyed"] = "keyed", len(failures), True
                row["reason"] = f"its export ({argv[0]}) holds all {len(failures)} rows, the printed total"
                exported[key] = rows_now
                counts[row["check"]][row["subcheck"]]["exported"] = len(failures)
    return exported, rows


def replace_rows(
    items: list[dict[str, Any]],
    exported: dict[tuple[str, str], list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """`items` with the printed rows of every subcheck keyed from its export replaced, where they stood,
    by the export's rows."""
    out: list[dict[str, Any]] = []
    done: set[tuple[str, str]] = set()
    for item in items:
        key = (item["check"], item["subcheck"])
        if key not in exported:
            out.append(item)
        elif key not in done:
            out.extend(exported[key])
            done.add(key)
    for key in sorted(set(exported) - done):
        out.extend(exported[key])
    return out


def describe_export_commands(
    width: int = 150,
    *,
    export_commands: frozenset[str] | None = None,
    no_export_commands: dict[str, str] | None = None,
) -> list[str]:
    """The run header's list of the commands whose report is a complete export, and of those whose report
    is not (the exports brief)."""
    allowed = EXPORT_COMMANDS if export_commands is None else export_commands
    disallowed = NO_EXPORT_COMMANDS if no_export_commands is None else no_export_commands
    wrap = dict(width=width, subsequent_indent="      ", break_on_hyphens=False, break_long_words=False)
    lines = textwrap.wrap(
        f"  complete exports, read in scripts/pm-plans-verify.py: the report each of these {len(allowed)} "
        "commands writes with --report holds every row it counts, so a subcheck that runs one and prints only a "
        "sample is keyed from it when its total equals the printed total: " + ", ".join(sorted(allowed)),
        **wrap)
    for command, why in sorted(disallowed.items()):
        lines += textwrap.wrap(f"    no complete export: {command}, because {why}", **wrap)
    return lines


def describe_export(row: dict[str, Any], fallback: str = "the truncated rule applies") -> str:
    """One line per subcheck that prints only a sample: keyed from its export, with what its rows are, or
    why not, and what follows from that (`fallback`)."""
    head = (f"    [{'keyed' if row['keyed'] else 'not keyed':<9}] {row['check']}/{row['subcheck']} "
            f"({row['sampled']} of {row['reported']} printed): {row['reason']}")
    if not row["keyed"]:
        return f"{head}; {fallback}"
    classes = row.get("classes") or {}
    return head + (": " + ", ".join(f"{count} {name}" for name, count in classes.items()) if classes else "")


# ---------------------------------------------------------------------------------------- output


def plural(count: int, word: str) -> str:
    return f"{count} {word}" + ("" if count == 1 else "s")


def item_tag(item: dict[str, Any], on_branch: bool) -> str:
    """What a reported failure is: staleness, pre-existing or improved (rule 2), blocking, or new."""
    if item["stale"]:
        return "staleness"
    if item.get("standing"):
        return item["standing"]
    return "blocking" if on_branch else "new"


def describe(item: dict[str, Any], tag: str, width: int = 150) -> str:
    """One line per failure. Only the trailing fields are cut to fit, never the identity or the
    baseline and branch counts that rule 2 reports."""
    where = item["path"] or "(no path)"
    counted = (f"  {item['baseline_count']} -> {item['count']}"
               if item.get("standing") and item.get("baseline_count") is not None else "")
    head = f"  [{tag:<12}] {item['check']}/{item['subcheck'] or '-'}  {item['error']}  {where}{counted}"
    fields = canonical(item["fields"])
    room = width - len(head) - 2
    if len(fields) > room:
        fields = fields[: max(room - 3, 0)] + "..."
    return f"{head}  {fields}"


def _load_pm_land() -> Any:
    """pm-land.py owns the list of ignored inputs it copies; the guard reads that one list."""
    spec = importlib.util.spec_from_file_location("pm_land_inputs", Path(__file__).resolve().with_name("pm-land.py"))
    if spec is None or spec.loader is None:
        raise ImportError("unable to load scripts/pm-land.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ignored_input_guard(root: Path, allow_missing: bool) -> int | None:
    """Refuse a baseline (exit 2) when ignored inputs the shared checkout has are missing here.

    A baseline recorded without them holds missing-file failures that a real landing never sees.
    The currentness edition is left out: --readiness-audit-root binds and exposes it on its own.
    """
    return _load_pm_land().ignored_input_guard(
        "pm-landing-check", "record a baseline", root, allow_missing=allow_missing,
        shared=SHARED_CHECKOUT, exclude=(READINESS_AUDIT_REL,),
        extra_hint=("copy-inputs also copies the currentness edition; record with --readiness-audit-root "
                    f"{READINESS_AUDIT_REL} once it is here, or move it aside first."))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(ROOT), help="repository root (default: this checkout)")
    # --ro abbreviated --root before --row-report existed; named here so that it still does.
    parser.add_argument("--ro", dest="root", help=argparse.SUPPRESS)
    parser.add_argument("--base", default="origin/main", help="revision this branch is measured against")
    parser.add_argument("--row-report", metavar="FILE", help="also write every row of each subcheck to FILE, outside the "
                                                             "repository, for comparing one run with another; judges nothing")
    parser.add_argument("--baseline", default=DEFAULT_BASELINE, help=f"baseline file (default: {DEFAULT_BASELINE})")
    parser.add_argument("--record-baseline", action="store_true", help="run the three checks and write the baseline")
    parser.add_argument("--run-dir", default=None, help="plan-migration run directory (default: the current run)")
    parser.add_argument("--max-fingerprints", type=int, default=200, help="largest bucket the baseline enumerates")
    parser.add_argument("--subcheck-timeout-seconds", type=int, default=DEFAULT_SUBCHECK_TIMEOUT_SECONDS,
                        help="passed to the aggregate checks; a subcheck still running at this bound is "
                             f"killed and reported as an infrastructure result (default: "
                             f"{DEFAULT_SUBCHECK_TIMEOUT_SECONDS})")
    parser.add_argument("--jobs", type=int, default=min(os.cpu_count() or 1, 4),
                        help="cap concurrent validator subprocesses across both aggregates and allow "
                             "the three checks to overlap on compatible targets. Results use the original "
                             f"order. Use 1 for serial scheduling (default: {min(os.cpu_count() or 1, 4)}; "
                             f"at most {MAX_JOBS}).")
    parser.add_argument("--memory-floor-gb", type=float, default=DEFAULT_MEMORY_FLOOR_GB,
                        help="with --jobs above 1, the first validator of the run always starts, and a "
                             "second or later one only while MemAvailable is at least this many GiB plus "
                             "the headroom for each validator already running (default: "
                             f"{DEFAULT_MEMORY_FLOOR_GB:g})")
    parser.add_argument("--memory-headroom-gb", type=float, default=DEFAULT_MEMORY_HEADROOM_GB,
                        help="with --jobs above 1, memory reserved for each validator already running when "
                             "another start is considered; the heaviest validators measure about 1.9 GiB "
                             f"(default: {DEFAULT_MEMORY_HEADROOM_GB:g})")
    parser.add_argument("--start-settle-seconds", type=float, default=DEFAULT_START_SETTLE_SECONDS,
                        help="with --jobs above 1, a start waits this long after the previous start before "
                             "it reads memory, so the reading includes the process just started (default: "
                             f"{DEFAULT_START_SETTLE_SECONDS:g})")
    parser.add_argument("--json", action="store_true", help="print the machine-readable report instead of the summary")
    parser.add_argument("--allow-sparse", action="store_true",
                        help="run on a sparse worktree anyway; everything outside the cone reads as missing")
    parser.add_argument("--readiness-audit-root", metavar="DIR",
                        help="currentness audit directory used by both recording and checking (default: "
                             "the shared checkout's when present, otherwise this checkout's)")
    parser.add_argument("--keep-check-reports", default=None, metavar="DIR",
                        help="also keep each check's full report, every row it printed, as DIR/<check>.json, "
                             "so the run can be replayed exactly; DIR must be outside the repository")
    parser.add_argument("--allow-missing-inputs", action="store_true",
                        help="with --record-baseline, record even when gitignored inputs that the shared "
                             "checkout has are missing here; prints a warning, and such a baseline must not "
                             "be committed")
    args = parser.parse_args()
    if args.allow_missing_inputs and not args.record_baseline:
        parser.error("--allow-missing-inputs goes only with --record-baseline")
    if not 1 <= args.jobs <= MAX_JOBS:
        parser.error(f"--jobs must be between 1 and {MAX_JOBS}")
    for option, value in (("--memory-floor-gb", args.memory_floor_gb),
                          ("--memory-headroom-gb", args.memory_headroom_gb),
                          ("--start-settle-seconds", args.start_settle_seconds)):
        if not math.isfinite(value):
            parser.error(f"{option} must be finite")
        if value < 0:
            parser.error(f"{option} must not be negative")

    root = Path(args.root).resolve()
    # A sparse tree keeps its own exit-3 diagnostic below, which says what is actually wrong.
    try:
        sparse_first = bool(sparse_paths(root)) and not args.allow_sparse
    except OSError:
        sparse_first = False
    if args.record_baseline and not sparse_first:
        refused = ignored_input_guard(root, args.allow_missing_inputs)
        if refused is not None:
            return refused
    shared_source = not args.readiness_audit_root and SHARED_READINESS_AUDIT_ROOT.is_dir()
    source_path = (root / args.readiness_audit_root if args.readiness_audit_root else
                   SHARED_READINESS_AUDIT_ROOT if shared_source else root / READINESS_AUDIT_REL)
    allow_missing_source = not (args.readiness_audit_root or shared_source)
    args.slots_root = None
    try:
        source_identity = readiness_source_identity(source_path, allow_missing=allow_missing_source)
        source = source_identity[0]
        # One scratch directory for the run's worker slots, outside the repository.
        try:
            args.slots_root = Path(tempfile.mkdtemp(prefix="pm-landing-check-slots-"))
        except OSError:
            pass
        with ExitStack() as scratch, readiness_audit_source(root, source):
            return check_main(args, root, source_path, source_identity, scratch,
                              allow_missing_source=allow_missing_source)
    except (RuntimeError, OSError) as exc:
        print(f"pm-landing-check: {exc}", file=sys.stderr)
        return 3
    finally:
        if args.slots_root is not None:
            shutil.rmtree(args.slots_root, ignore_errors=True)


def check_main(args: argparse.Namespace, root: Path, source_path: Path,
               source_identity: ReadinessSourceIdentity, scratch: ExitStack, *,
               allow_missing_source: bool) -> int:
    audit_source = source_identity[0]
    baseline_path = Path(args.baseline)
    if not baseline_path.is_absolute():
        baseline_path = root / baseline_path
    baseline_label = display_path(baseline_path, root)

    sparse = sparse_paths(root)
    if sparse and not args.allow_sparse:
        print(f"pm-landing-check: this worktree is sparse, limited to: {', '.join(sparse)}", file=sys.stderr)
        print("pm-landing-check: the three checks read the whole tree, so every file outside that set "
              "reads as missing and is reported as a failure of yours. Run this in the shared checkout "
              "at landing, or here after `git sparse-checkout disable`. Pass --allow-sparse to run it "
              "on this tree anyway.", file=sys.stderr)
        return 3

    keep_dir: Path | None = None
    if args.keep_check_reports:
        keep_dir = Path(args.keep_check_reports).resolve()
        if keep_dir == root or root in keep_dir.parents:
            print("pm-landing-check: --keep-check-reports must name a directory outside the repository; "
                  "nothing is written inside it.", file=sys.stderr)
            return 3
        try:
            keep_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"pm-landing-check: cannot create {keep_dir}: {exc}", file=sys.stderr)
            return 3

    if args.row_report and (Path(args.row_report).resolve() == root or root in Path(args.row_report).resolve().parents):
        print("pm-landing-check: --row-report must name a file outside the repository; nothing is written inside it.",
              file=sys.stderr)
        return 3

    try:
        run_dir = args.run_dir or current_run_dir(root)
    except Exception as exc:  # noqa: BLE001
        print(f"pm-landing-check: cannot resolve the plan-migration run: {exc}", file=sys.stderr)
        return 3

    # In compare mode the baseline and the branch paths are read before the checks run: they take
    # about ten minutes, and a missing baseline or an unknown base should say so at once.
    baseline: dict[str, Any] = {}
    touched: list[str] = []
    currency: dict[str, Any] = {}
    live_edition = root / READINESS_AUDIT_REL
    live_stamp = readiness_edition_stamp(live_edition)
    live_hashes = readiness_edition_hashes(audit_source)
    audit_inputs = readiness_audit_inputs(root)

    def require_live_edition(when: str) -> None:
        if (source_identity != readiness_source_identity(source_path, allow_missing=allow_missing_source)
                or live_hashes != readiness_edition_hashes(audit_source)
                or live_stamp != readiness_edition_stamp(live_edition)
                or source_identity != readiness_source_identity(source_path, allow_missing=allow_missing_source)):
            raise RuntimeError(f"the live readiness audit source or edition changed {when}")

    rename_context = None
    if not args.record_baseline:
        try:
            baseline = load_baseline(baseline_path)
        except Exception as exc:  # noqa: BLE001
            print(f"pm-landing-check: cannot read the baseline {args.baseline}: {exc}", file=sys.stderr)
            print("pm-landing-check: record one with --record-baseline in a full checkout at main.", file=sys.stderr)
            return 3
        require_same_readiness_audit_inputs(baseline.get("readiness_audit_inputs"), audit_inputs,
                                          "differ from the baseline")
        try:
            touched = branch_paths(root, args.base)
        except RuntimeError as exc:
            print(f"pm-landing-check: {exc}", file=sys.stderr)
            return 3
        currency = baseline_currency(root, baseline.get("commit"), args.base)
        rename_context = RenameContext(root, args.base, touched)

    items: list[dict[str, Any]] = []
    counts: dict[str, dict[str, dict[str, int]]] = {}
    listed: dict[str, dict[str, int]] = {}
    statuses: dict[str, str] = {}
    # Review L-07: whether both aggregates ran the same validator code at the same commit. Read
    # before any check, in both modes.
    before = tree_state(root)
    after = None
    supports_jobs, supports_budget = target_worker_support(root)
    supports_snapshot = target_readiness_snapshot_support(root)
    supports_closure_export = target_closure_export_support(root)
    export_commands, no_export_commands = target_export_commands(supports_closure_export)
    jobs = args.jobs
    if args.json and not args.record_baseline and not currency["rule_two_applies"]:
        # The JSON report carries this notice in baseline_currency. Keep it first on stderr too.
        for line in stale_baseline_notice(currency):
            print(line, file=sys.stderr)
    if not supports_snapshot:
        print("pm-landing-check: historical target: serial with end-of-run check", file=sys.stderr)
        jobs = 1
    else:
        print("pm-landing-check: readiness pinned", file=sys.stderr)
    if jobs > 1 and not (supports_jobs and supports_budget):
        reason = "the current shared validator budget" if supports_jobs else "--jobs"
        print(f"pm-landing-check: the target verifier lacks {reason}; running serially.", file=sys.stderr)
        jobs = 1

    # Every child gets an explicit environment built here (review A3).
    child_env = target_environment()
    # Only this run sets the worker budget and the aggregate-child flag; inherited copies would let a --jobs 1 run
    # honour another run's slots or switch off subcheck timeouts (cheap review r2 N2).
    for name in (SLOTS_DIR_ENV, SLOTS_COUNT_ENV, MEMORY_FLOOR_MB_ENV, MEMORY_HEADROOM_MB_ENV,
                 START_SETTLE_SECONDS_ENV, AGGREGATE_CHILD_ENV):
        child_env.pop(name, None)

    snapshot = None
    if supports_snapshot:
        snapshot_dir = scratch.enter_context(tempfile.TemporaryDirectory(prefix="pm-landing-readiness-"))
        snapshot = Path(snapshot_dir).resolve() / "edition"
        copy_readiness_edition(audit_source, snapshot)
        snapshot_hashes = readiness_edition_hashes(snapshot)
        snapshot_stamp = readiness_edition_stamp(snapshot)
        if snapshot_hashes != live_hashes:
            raise RuntimeError("readiness audit edition changed while taking its snapshot")
        snapshot_inputs = readiness_audit_inputs(root, snapshot)
        require_same_readiness_audit_inputs(audit_inputs, snapshot_inputs, "changed while taking the snapshot")
        audit_inputs = snapshot_inputs
        child_env[SNAPSHOT_ENV] = str(snapshot)
        child_env[SNAPSHOT_REPO_ENV] = str(root)
        child_env[SNAPSHOT_WALK_ENV] = "1" if live_edition.is_dir() and not live_edition.is_symlink() else "0"
    require_live_edition("before dispatch")

    export_pool = None
    if jobs > 1:
        floor_mb = int(args.memory_floor_gb * 1024)
        headroom_mb = int(args.memory_headroom_gb * 1024)
        settle_seconds = args.start_settle_seconds
        slot_dir = args.slots_root
        if slot_dir is not None:
            try:
                for index in range(jobs):
                    (slot_dir / f"slot-{index}.lock").touch()
                export_pool = landing_slot_pool(slot_dir, jobs, floor_mb, headroom_mb, settle_seconds)
            except (RuntimeError, OSError):
                pass
        if export_pool is None:
            print("pm-landing-check: cannot set up the shared validator budget; running serially.",
                  file=sys.stderr)
            jobs = 1
        else:
            child_env[SLOTS_DIR_ENV] = str(slot_dir)
            child_env[SLOTS_COUNT_ENV] = str(jobs)
            child_env[MEMORY_FLOOR_MB_ENV] = str(floor_mb)
            child_env[MEMORY_HEADROOM_MB_ENV] = str(headroom_mb)
            child_env[START_SETTLE_SECONDS_ENV] = f"{settle_seconds:g}"

    # Event Authority edition staleness decides with the helper's own token check and has to say its refusal list
    # is the one readiness read, so the files that check reads are bound here, before any check runs.
    ea_edition = EventAuthorityEdition(root, snapshot if snapshot is not None else audit_source, touched, args.base)
    if not args.record_baseline:
        ea_edition.begin()

    def consume(check: str, report: dict[str, Any]) -> None:
        nonlocal after
        statuses[check] = str(report.get("status", "unknown"))
        check_items, check_counts = extract(check, report, root, rename_context)
        items.extend(check_items)
        counts[check] = check_counts
        listed[check] = listed_totals(check, report)
        if check == "audit-governance" and jobs <= 1:
            after = tree_state(root)

    def run_with_readiness_check(check: str) -> dict[str, Any]:
        report = run_check(check, root, run_dir, args.subcheck_timeout_seconds, jobs, child_env,
                           supports_jobs)
        if keep_dir is not None:
            (keep_dir / f"{check}.json").write_text(
                json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        require_same_readiness_audit_inputs(audit_inputs, readiness_audit_inputs(root),
                                            f"changed during {check}")
        return report

    if jobs <= 1:
        for check in CHECKS:
            consume(check, run_with_readiness_check(check))
    else:
        reports = aggregate_reports(run_with_readiness_check, jobs)
        for check in CHECKS:
            consume(check, reports[check])
        # The pairing below asks whether both aggregates ran the same validator code; with the three
        # checks overlapping, that window ends when all of them have finished.
        after = tree_state(root)

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True
    ).stdout.strip()

    infrastructure, items = split_infrastructure(items)
    for row in infrastructure:
        row["limit_seconds"] = args.subcheck_timeout_seconds
    did_not_finish = {(row["check"], row["subcheck"]) for row in infrastructure}
    killed_checks = {(row["check"], row["subcheck"]) for row in infrastructure if row.get("kind") == "killed"}

    if args.record_baseline and infrastructure:
        # A baseline describes what each subcheck reports on main; a subcheck that was killed reported
        # nothing, and recording it as passing or as failing once would mislead every later landing.
        print("pm-landing-check: not recording a baseline: these subchecks did not finish, so what "
              "they report is unknown:", file=sys.stderr)
        for row in infrastructure:
            print(describe_infrastructure(row), file=sys.stderr)
        if killed_checks:
            print("pm-landing-check: a validator killed by a signal was stopped from outside; rerun when it "
                  "finishes, and raise --subcheck-timeout-seconds for one killed at its bound.",
                  file=sys.stderr)
        else:
            print(f"pm-landing-check: rerun with a --subcheck-timeout-seconds above "
                  f"{args.subcheck_timeout_seconds}.", file=sys.stderr)
        return 3

    # The exports brief: a run-gates or audit-governance subcheck that prints only a sample is keyed from
    # the complete report its command writes, when that report's total equals the printed total and the
    # baseline holds its rows in full. A baseline is recorded from exports too, so that landings can be.
    sampled = {check: {name for name, counted in (counts.get(check) or {}).items()
                       if counted["sampled"] < counted["reported"]}
               for check in ("run-gates", "audit-governance")}
    argv_map: dict[tuple[str, str], list[str]] | str = {}
    if any(sampled.values()):
        try:
            argv_map = aggregate_subcheck_argv(root, sampled, args.subcheck_timeout_seconds)
        except Exception as exc:  # noqa: BLE001 - an unreadable map only means that nothing is keyed from an export.
            argv_map = f"{type(exc).__name__}: {exc}"
    exported, export_rows = key_from_exports(
        root, counts, None if args.record_baseline else (baseline.get("checks") or {}), did_not_finish, argv_map,
        args.subcheck_timeout_seconds, keep_dir, items, context=rename_context, env=child_env,
        slot_pool=export_pool, export_commands=export_commands, no_export_commands=no_export_commands)
    require_same_readiness_audit_inputs(audit_inputs, readiness_audit_inputs(root),
                                      "changed during the exports")
    def require_final_edition() -> None:
        if snapshot is not None and (snapshot_hashes != readiness_edition_hashes(snapshot)
                                     or snapshot_stamp != readiness_edition_stamp(snapshot)):
            raise RuntimeError("the readiness audit snapshot changed during the checks")
        require_live_edition("during the checks")

    if args.record_baseline:
        untracked = untracked_check_inputs(root)
        doc = build_baseline(commit, run_dir, items, counts, statuses, args.max_fingerprints, untracked,
                             [item for key in sorted(exported) for item in exported[key]], audit_inputs)
        payload = json.dumps(doc, indent=1, sort_keys=True) + "\n"
        require_final_edition()
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(payload, encoding="utf-8")
        print(f"pm-landing-check: baseline written to {baseline_label} at commit {commit}")
        print(f"  readiness audit source: {audit_source}; {len(audit_inputs['files'])} inputs bound by presence and SHA-256")
        for check in CHECKS:
            entry = doc["checks"][check]
            print(f"  {check:24s} {entry['status']:5s} {entry['failure_total']:7d} failures "
                  f"in {plural(len(entry['subchecks']), 'check')}")
        print(f"  buckets: {len(doc['buckets'])}, "
              f"of which {sum(1 for row in doc['buckets'] if row['fingerprints'] is None)} matched by count only")
        for line in describe_export_commands(export_commands=export_commands, no_export_commands=no_export_commands):
            print(line)
        print(f"  export buckets: {len(doc['export_buckets'])}, the complete rows of "
              f"{plural(len(exported), 'subcheck')} keyed from their export")
        for row in export_rows:
            print(describe_export(row, "the baseline records only its printed sample, so landings keep the "
                                       "truncated rule for it"))
        if untracked:
            print("  recorded with these gitignored inputs present: " + ", ".join(sorted(untracked)))
        return 0

    keyed_now = set(exported)
    items = replace_rows(items, exported)
    # Event Authority edition staleness: decided on every row, the export-keyed ones too, before anything
    # below reads `stale`, against the edition the validators read (the private snapshot when there is one).
    mark_event_authority_edition_staleness(items, ea_edition)
    baseline_checks = baseline.get("checks") or {}
    current_partial = {(check, name) for check in counts for name, counted in counts[check].items()
                       if keyed_rows(counted) < counted["reported"]}
    # A subcheck the baseline recorded from its export is compared with those complete rows wherever this
    # run keys every one of its failures too; where it is a sample now, the printed samples are compared,
    # as before, because the baseline keeps its printed rows as well.
    from_export = {
        (check, name)
        for check, entry in baseline_checks.items()
        for name, counted in ((entry or {}).get("subchecks") or {}).items()
        if int(counted.get("sampled", 0)) < int(counted.get("reported", 0)) <= int(counted.get("exported", 0) or 0)
    } - current_partial - did_not_finish
    known, baseline_counts = baseline_index(baseline, from_export)
    known_nonstale, baseline_nonstale_counts = baseline_closure_nonstale(baseline, from_export)
    direct, derived = split_touched(touched)
    tokens = path_tokens(direct)
    units = units_of_touched_docs(root, direct)
    # A subcheck that timed out has no total to compare, so it is left out of every comparison.
    compared = {
        check: {name: counted for name, counted in counts[check].items() if (check, name) not in did_not_finish}
        for check in counts
    }
    # Review L-07: a run-gates copy judged by its complete audit-governance copy is taken out of the
    # judgement: its rows are the same failures the audit-governance rows list in full, and its total
    # is not used for growth. The baseline keeps both copies, for a landing where they do not pair.
    names = {
        check: set(listed.get(check) or {}) | set(counts.get(check) or {})
        | set(((baseline.get("checks") or {}).get(check) or {}).get("subchecks") or {})
        for check in ("run-gates", "audit-governance")
    }
    try:
        commands: dict[tuple[str, str], str] | str = aggregate_subcheck_commands(
            root, names, args.subcheck_timeout_seconds)
    except Exception as exc:  # noqa: BLE001 - an unreadable map only means that no copy is paired.
        commands = f"{type(exc).__name__}: {exc}"
    pairs = pair_validators(counts, listed, baseline.get("checks") or {}, did_not_finish, items, commands,
                            version_change(before, after), keyed_now | from_export, killed_checks)
    paired = {("run-gates", row["run_gates"]) for row in pairs if row["paired"]}
    all_items = items
    items = [item for item in items if (item["check"], item["subcheck"]) not in paired]
    compared = {
        check: {name: counted for name, counted in compared[check].items() if (check, name) not in paired}
        for check in compared
    }
    partial = partial_subchecks(compared, baseline.get("checks") or {})

    run_counts = bucket_counts(items)
    run_nonstale_closure_counts = Counter(
        bucket_of(item) for item in items
        if item["error"] == "audit_closure_validator_error" and not item["stale"]
    )
    rule_two = currency["rule_two_applies"]
    unknown_covered = (unknown_pre_existing_subchecks(compared, baseline_checks, run_counts, baseline_counts)
                       if rule_two else {})
    new_items: list[dict[str, Any]] = []
    on_branch: list[dict[str, Any]] = []
    pre_existing: list[dict[str, Any]] = []
    unknown_pre_existing: list[dict[str, Any]] = []
    changed_on_branch = 0
    for item in items:
        name = bucket_of(item)
        in_partial = (item["check"], item["subcheck"]) in partial
        closure_split = (not in_partial and item["error"] == "audit_closure_validator_error"
                         and not item["stale"] and name in baseline_nonstale_counts)
        fresh = False
        if not in_partial:
            fingerprints = known_nonstale[name] if closure_split and name in known_nonstale else known.get(name, set())
            fingerprint = item["key"].rsplit("|", 1)[1]
            fresh = fingerprints is not None and fingerprint not in fingerprints
        # Rule 2: a failure that is not staleness, in a bucket the baseline holds whose count has not
        # risen, is pre-existing, content changed or not. It never blocks and is reported with both
        # counts whenever it would have been reported at all: on a branch file, or with new content.
        # Only against a current baseline; against a stale one every failure is judged as before.
        # For complete audit-closure buckets recording `nonstale_count`, compare non-stale counts so
        # resolving a stale hash never excuses a newly introduced non-stale closure error.
        if item["stale"] or not rule_two:
            standing = None
            standing_counts = None
        elif closure_split:
            standing = standing_of(run_nonstale_closure_counts[name], baseline_nonstale_counts[name])
            standing_counts = (baseline_nonstale_counts[name], run_nonstale_closure_counts[name])
        else:
            standing = standing_of(run_counts[name], baseline_counts.get(name))
            standing_counts = (baseline_counts.get(name), run_counts[name])
        covered = (None if standing or item["stale"] or not rule_two
                   else unknown_covered.get((item["check"], item["subcheck"])))
        if covered is not None:
            standing = UNKNOWN_PRE_EXISTING
        if standing == UNKNOWN_PRE_EXISTING:
            counted = {"standing": standing, "baseline_count": None, "count": run_counts[name], **covered}
        elif standing and standing_counts is not None:
            counted = {"standing": standing, "baseline_count": standing_counts[0], "count": standing_counts[1]}
        else:
            counted = {}
        hits = names_branch_path(item, tokens, root, units)
        # What the row is, for the line of a subcheck keyed from its export.
        item["_class"] = ("staleness" if item["stale"] else standing if standing else "blocking" if hits
                          else "new" if fresh else "in a baseline bucket")
        if fresh and not standing:
            new_items.append(item)
        if standing == UNKNOWN_PRE_EXISTING:
            # Only the rows that would be reported at all: one that names no branch path is not
            # blocking, and listing every other row of a large sampled subcheck would drown the report.
            if hits:
                unknown_pre_existing.append({**public(item), **counted, "branch_paths": hits})
        elif standing and (fresh or hits):
            pre_existing.append({**public(item), **counted, "branch_paths": hits})
            # Same bucket count, different content, on a file the branch touched: the brief's rule
            # excuses it, but it may be one failure fixed and another added. Say so.
            changed_on_branch += 1 if (fresh and hits) else 0
        if hits:
            on_branch.append({**public(item), "branch_paths": hits, **counted})

    for row in export_rows:
        if row["keyed"]:
            tally = Counter(item["_class"] for item in items
                            if (item["check"], item["subcheck"]) == (row["check"], row["subcheck"]))
            row["classes"] = dict(sorted(tally.items(), key=lambda pair: (-pair[1], pair[0])))

    # The same whole-bucket classification the --row-report writer asks for each row, so `grown_stale` and the
    # check cannot disagree: closure uses one error kind for stale hashes and other failures, a recorded
    # fingerprint proves one baseline occurrence, and growth is excused only when that accounts for every current
    # non-stale row. Sampled and paired subchecks do not enter the evidence in the first place.
    seen_buckets, renamed_buckets, nonstale_closure_fingerprints = bucket_evidence(items, partial)
    grown = grown_buckets(seen_buckets, baseline_counts, renamed_buckets, known, nonstale_closure_fingerprints,
                          baseline_nonstale_counts, known_nonstale)
    subcheck_growth = grown_subchecks(compared, baseline.get("checks") or {})
    for row in subcheck_growth:
        row["stale"] = readiness_counter_is_staleness(row, items, run_counts, baseline_counts,
                                                      {item["key"] for item in on_branch})
    resolved = sorted(
        name for name in set(baseline_counts) - set(seen_buckets)
        if bucket_subcheck(name) not in partial and bucket_subcheck(name) not in did_not_finish
        and bucket_subcheck(name) not in paired
    )

    reported_keys = (
        {item["key"] for item in new_items}
        | {item["key"] for item in on_branch}
        | {item["key"] for item in pre_existing}
        | {item["key"] for item in unknown_pre_existing}
    )
    reported = [item for item in items if item["key"] in reported_keys]
    blocking = blocking_items(on_branch, grown, subcheck_growth)
    totals = subcheck_totals(counts, listed, did_not_finish)

    inventory_message = pm7_inventory_stale(touched, root)
    # Rows of the two kinds the edition rule did not excuse, among those reported on this branch's files:
    # an off-branch row stops nothing either way, and a paired run-gates copy is not judged at all.
    ea_not_excused = {key: why for key, why in sorted(ea_edition.why.items())
                      if key in {item["key"] for item in on_branch}}
    # The complete refusal evidence behind each row the rule excused, so a re-check can redo the decision.
    ea_evidence = {key: evidence for key, evidence in sorted(ea_edition.evidence.items())
                   if key in {item["key"] for item in on_branch}}
    if args.row_report:
        write_row_report(Path(args.row_report).resolve(), root, args.base, touched, all_items, counts, listed,
                         did_not_finish, partial, paired, known, require_final_edition, known_nonstale)
    else:
        require_final_edition()

    if args.json:
        print(json.dumps(
            {
                "schema_id": "pm.landing_check.report.v1",
                "baseline_currency": currency,
                "readiness_audit_source": str(audit_source),
                "readiness_audit_inputs": audit_inputs,
                "branch_units": len(units),
                "derived_paths_excluded": derived,
                "subchecks_compared_by_total_only": sorted(f"{c}/{s}" for c, s in partial - paired),
                "validator_pairs": pairs,
                "exports": {
                    "complete_export_commands": sorted(export_commands),
                    "no_complete_export": dict(sorted(no_export_commands.items())),
                    "subchecks": export_rows,
                    "compared_with_baseline_exports": sorted(f"{c}/{s}" for c, s in from_export - keyed_now),
                },
                "generated_at_utc": utc_now(),
                "commit": commit,
                "base": args.base,
                "baseline_commit": baseline.get("commit"),
                "branch_paths": touched,
                "checks": {
                    check: {
                        "status": statuses[check],
                        "failure_total": sum(c["reported"] for c in counts[check].values()),
                        "baseline_failure_total": (baseline.get("checks", {}).get(check) or {}).get("failure_total", 0),
                        "subchecks": {name: counts[check][name] for name in sorted(counts[check])},
                    }
                    for check in CHECKS
                },
                "new": [public(item) for item in new_items],
                "on_branch": on_branch,
                "pre_existing": pre_existing,
                "unknown_pre_existing": unknown_pre_existing,
                "grown_buckets": grown,
                "grown_subchecks": subcheck_growth,
                "rename_excuse_lost": dict(sorted(rename_context.why.items())) if rename_context else {},
                "excused_by_kind": excused_by_kind(on_branch),
                "event_authority_edition_staleness": {
                    "on_branch": sum(1 for item in on_branch if item.get("staleness") == EA_EDITION_STALENESS),
                    "not_excused": ea_not_excused,
                    "evidence": ea_evidence,
                    # A row filed before the evidence existed is named here, with what to do about it: neither
                    # silently blocking nor silently excused (tools-lead ruling 1201014809).
                    "unbound": sorted(key for key, why in ea_not_excused.items()
                                      if why.startswith(EA_UNBOUND_PREFIX)),
                    "unbound_advice": EA_UNBOUND_ADVICE,
                },
                "resolved_buckets": resolved,
                "subcheck_totals": totals,
                "bucket_counts": seen_buckets,
                # The text report's "N of them with changed content on files this branch touched": a batch
                # reads it as its own trigger input, and it is printed only when nothing blocks.
                "changed_on_branch": changed_on_branch,
                "infrastructure": infrastructure,
                "subcheck_timeout_seconds": args.subcheck_timeout_seconds,
                "kept_check_reports": str(keep_dir) if keep_dir else None,
                "blocking": len(blocking),
            },
            indent=1,
            sort_keys=True,
        ))
    else:
        if not rule_two:
            for line in stale_baseline_notice(currency):
                print(line)
        print(f"pm-landing-check: baseline {baseline_label} recorded at "
              f"{str(baseline.get('commit'))[:12]}; this checkout is at {commit[:12]}")
        print(f"  readiness audit source: {audit_source}; {len(audit_inputs['files'])} inputs match the baseline")
        if rule_two:
            print(f"  the baseline is current, so rule 2 applies: {currency['reason']}")
        for check in CHECKS:
            total = sum(c["reported"] for c in counts[check].values())
            was = baseline.get("checks", {}).get(check, {}).get("failure_total", 0)
            infra = sum(1 for row in infrastructure if row["check"] == check)
            note = f", {plural(infra, 'infrastructure result')} among them" if infra else ""
            print(f"  {check:24s} {statuses[check]:5s} {total:7d} failures (baseline {was}){note}")
        print(f"  branch paths from git diff --no-renames --name-only {args.base}..HEAD: {len(touched)}")
        if rename_context and rename_context.why:
            # T88: whose work it is: an evidence file the renamed-shard rule found not left alone, and why
            print(f"  renamed-shard rule: {len(rename_context.why)} evidence file(s) not left alone, so their missing_ref rows keep their class:")
            for where, why in sorted(rename_context.why.items())[:20]:
                print(f"    {where}: {why}")
        if keep_dir is not None:
            print(f"  full check reports kept in {keep_dir}")
        for line in describe_export_commands(export_commands=export_commands, no_export_commands=no_export_commands):
            print(line)
        if export_rows:
            keyed_count = sum(1 for row in export_rows if row["keyed"])
            one = len(export_rows) == 1
            print(f"  {plural(len(export_rows), 'subcheck')} {'prints' if one else 'print'} only a sample of "
                  f"{'its' if one else 'their'} failures in this run; {keyed_count} of them "
                  f"{'is' if keyed_count == 1 else 'are'} keyed from the export of {'its' if one else 'their'} "
                  "command (the exports brief):")
            for row in export_rows:
                print(describe_export(row))
        if from_export - keyed_now:
            print("  compared with the complete rows the baseline recorded from their export, since they print every "
                  "failure now: " + ", ".join(sorted(f"{c}/{s}" for c, s in from_export - keyed_now)))
        truncated = [
            f"{check}/{name}" for check in CHECKS for name in sorted(counts[check])
            if keyed_rows(counts[check][name]) < counts[check][name]["reported"] and (check, name) not in paired
        ]
        if truncated:
            hidden = sum(
                counts[check][name]["reported"] - keyed_rows(counts[check][name])
                for check in CHECKS for name in counts[check] if (check, name) not in paired
            )
            print(f"  {len(truncated)} subchecks print only part of their failures: "
                  f"{hidden} failures are never keyed, and the on-branch match runs over the rest")
            print(f"  {len(partial - paired)} subchecks are compared by their total only, because which rows "
                  f"they print can change on its own")
        if pairs:
            judged = sum(1 for row in pairs if row["paired"])
            sample = "prints only a sample of its" if len(pairs) == 1 else "print only a sample of their"
            print(f"  {plural(len(pairs), 'run-gates subcheck')} {sample} failures, now or in the baseline; "
                  f"{judged} of them {'is' if judged == 1 else 'are'} judged by the audit-governance copy of "
                  "the same validator, which prints every failure (review L-07):")
            for row in pairs:
                print(describe_pair(row))
        if derived:
            print(f"  {len(derived)} regenerated files are matched on the units they name, "
                  f"not on their own paths ({len(units)} units owned by documents this branch changed)")
        print()
        on_branch_keys = {item["key"] for item in on_branch}
        print(f"New since the baseline: {len(new_items)}")
        for item in new_items[:40]:
            print(describe(item, item_tag(item, item["key"] in on_branch_keys)))
        if len(new_items) > 40:
            print(f"  ... {len(new_items) - 40} more")
        off = "" if rule_two else " (rule 2 is off: the baseline is stale, see the first lines)"
        print(f"Pre-existing, in a baseline bucket whose count has not risen (never blocks): {len(pre_existing)}{off}")
        if pre_existing:
            # Rule 2 counts against the baseline's commit, not main: a failure main fixed after that
            # commit and this branch brings back reads as pre-existing.
            print(f"  counted against the baseline recorded at {str(baseline.get('commit'))[:12]}, not against "
                  "main: a failure main fixed after that commit and this branch brings back reads as pre-existing")
        for item in pre_existing[:40]:
            where = f"  (names {', '.join(item['branch_paths'])})" if item["branch_paths"] else "  (content changed)"
            print(describe(item, item_tag(item, bool(item["branch_paths"]))) + where)
        if len(pre_existing) > 40:
            print(f"  ... {len(pre_existing) - 40} more")
        if unknown_pre_existing:
            print(f"In a subcheck the baseline only sampled, its reported total covering this run's rows, "
                  f"so neither provably old nor new (never blocks): {len(unknown_pre_existing)}")
            for item in unknown_pre_existing[:40]:
                where = f"; names {', '.join(item['branch_paths'])}" if item["branch_paths"] else ""
                print(describe(item, "unknown-pre-existing")
                      + f"  (baseline reported {item['baseline_total']}, printed {item['baseline_sampled']}, "
                        f"{item['unprinted_rows']} never keyed{where})")
            if len(unknown_pre_existing) > 40:
                print(f"  ... {len(unknown_pre_existing) - 40} more")
        print(f"Checks whose failure count rose: {len(grown)}")
        for row in grown[:40]:
            extra = (f" (non-stale {row['baseline_nonstale_count']} -> {row['nonstale_count']})"
                     if "nonstale_count" in row else "")
            print(f"  [{'staleness' if row['stale'] else 'blocking '}] {row['bucket']}  "
                  f"{row['baseline_count']} -> {row['count']}{extra}")
        print(f"Subchecks reporting more failures than the baseline: {len(subcheck_growth)}")
        for row in subcheck_growth[:40]:
            if row["stale"]:
                tag = "staleness"
                note = (" (the readiness growth counter: its printed rows show stale readiness rows "
                        "growing on this branch's files and nothing else new)")
            elif row["truncated"]:
                tag = "blocking "
                note = f" (only {row['sampled']} of {row['reported']} are printed, so what was added cannot be matched)"
            elif row.get("keyed_from_export"):
                tag = "keyed    "
                note = " (keyed from its export: every row is judged above, so the rise itself stops nothing)"
            else:
                tag = "off-branch"
                note = ""
            print(f"  [{tag}] {row['check']}/{row['subcheck'] or '-'}  "
                  f"{row['baseline_reported']} -> {row['reported']}{note}")
        print(f"Naming a path this branch touches: {len(on_branch)}")
        excused = excused_by_kind(on_branch)
        if excused:
            print(f"  of which excused as governance staleness, by kind ({sum(excused.values())} in total):")
            for kind, count in excused.items():
                print(f"      {count:7d}  {kind}")
        ea_on_branch = sum(1 for item in on_branch if item.get("staleness") == EA_EDITION_STALENESS)
        if ea_on_branch:
            print(f"  of which Event Authority edition staleness, a source the edition hashes that this branch "
                  f"changed, cleared only by an edition re-install (P): {ea_on_branch}")
        for key, evidence in list(ea_evidence.items())[:20]:
            print(f"      {escape_newlines(key)}: {evidence['refusals']} refusals over "
                  f"{len(evidence['stale_paths'])} sources, evidence_sha256 {evidence['evidence_sha256']}")
        if ea_not_excused:
            print(f"  of which not Event Authority edition staleness, so judged as before: {len(ea_not_excused)}")
            for key, why in list(ea_not_excused.items())[:20]:
                print(f"      {escape_newlines(key)}: {escape_newlines(why)}")
            unbound = [(key, why) for key, why in ea_not_excused.items() if why.startswith(EA_UNBOUND_PREFIX)]
            if unbound:
                print(f"  of which {len(unbound)} filed before the evidence this check binds, so this run neither "
                      f"judged nor excused them: {EA_UNBOUND_ADVICE}")
        pre_on_branch = sum(1 for item in on_branch
                            if item.get("standing") and item["standing"] != UNKNOWN_PRE_EXISTING)
        if pre_on_branch:
            print(f"  of which pre-existing or improved, listed above: {pre_on_branch}")
        unknown_on_branch = sum(1 for item in on_branch if item.get("standing") == UNKNOWN_PRE_EXISTING)
        if unknown_on_branch:
            print(f"  of which unknown-pre-existing, listed above: {unknown_on_branch}")
        on_branch_listed = [item for item in on_branch if item.get("standing") != UNKNOWN_PRE_EXISTING]
        for item in on_branch_listed[:40]:
            print(describe(item, item_tag(item, True)))
        if len(on_branch_listed) > 40:
            print(f"  ... {len(on_branch_listed) - 40} more")
        print(f"Infrastructure results, not failures of this tree (never new, growth or blocking): "
              f"{len(infrastructure)}")
        for row in infrastructure:
            print(describe_infrastructure(row))
        print(f"Gone since the baseline (nothing to do): {len(resolved)}")
        # One line each: a validator's error text can hold a newline, and it is part of the bucket's id.
        for name in resolved:
            print(f"  [gone] {escape_newlines(name)}")
        print(f"Subcheck totals this run: {len(totals)}")
        killed_totals = {f"{check}/{subcheck or '-'}" for check, subcheck in killed_checks}
        for name, total in totals.items():
            if name in killed_totals:
                print(f"  [total] {name}  killed by a signal")
            else:
                print(f"  [total] {name}  {'timed out' if total is None else total}")
        print(f"Bucket counts this run: {len(seen_buckets)}")
        for name, count in sorted(seen_buckets.items()):
            print(f"  [count] {escape_newlines(name)}  {count}")
        print()
        if not reported and not grown and not subcheck_growth:
            if infrastructure:
                print("Nothing reported by the subchecks that finished. This is not a clean result: the "
                      "subchecks named below did not finish, so the run was not fully verified and exits 1, "
                      "not 0.")
            else:
                print("Nothing to report. The three checks found only what the baseline already knew.")
        elif not blocking:
            advice = []
            if any(item["stale"] and item.get("staleness") != EA_EDITION_STALENESS for item in on_branch):
                advice.append("governance staleness for what this branch edited, so report a reseal request to Jared")
            if any(item.get("staleness") == EA_EDITION_STALENESS for item in on_branch):
                advice.append("Event Authority edition staleness for sources this branch changed, so report a "
                              "request for an Event Authority edition re-install (P) to Jared, as a reseal request")
            if pre_existing and changed_on_branch:
                advice.append(f"pre-existing failures whose count has not risen, {changed_on_branch} of them "
                              "with changed content on files this branch touched, so compare those with the "
                              "baseline's rows: the same count can hide one failure fixed and another added")
            elif pre_existing:
                advice.append("pre-existing failures whose count has not risen, so nothing for this branch to fix")
            if unknown_pre_existing:
                advice.append(f"{len(unknown_pre_existing)} in a subcheck the baseline only sampled, so this "
                              "run cannot tell them from old failures and they never stop a landing")
            if any(item["key"] not in {other["key"] for other in on_branch} for item in new_items):
                advice.append("new but names no file this branch touched, so report it to Jared")
            if any(row["stale"] for row in subcheck_growth):
                advice.append("the readiness growth counter of stale readiness rows, so include it in the reseal request to Jared")
            if any(not row["stale"] and not row.get("keyed_from_export") for row in subcheck_growth):
                advice.append("a subcheck that reports more than the baseline, with every failure still printed")
            if any(not row["stale"] and row.get("keyed_from_export") for row in subcheck_growth):
                advice.append("a subcheck that reports more than the baseline, with every failure keyed from its "
                              "export")
            print("Nothing reported stops the landing: it is " + "; and ".join(advice) + ".")
        else:
            print(f"{plural(len(blocking), 'item')} the baseline does not excuse. Fix them on this branch.")
        if infrastructure:
            ran = ", ".join(
                f"{row['check']}/{row['subcheck'] or '-'} "
                + (("killed by " + (row.get("signal_name") or "a signal")) if row.get("kind") == "killed"
                   else f"killed after {row['elapsed_seconds']} s" if row["elapsed_seconds"] is not None
                   else "killed at the limit")
                for row in infrastructure)
            deadline = "" if killed_checks else f" within {args.subcheck_timeout_seconds} s, the limit"
            print(f"{plural(len(infrastructure), 'subcheck')} did not finish{deadline} ({ran}), so what they would "
                  "report is unknown and this run was not fully verified: it cannot exit 0, and it exits 1 "
                  "unless something above stops the landing. Rerun each on its own and judge what it "
                  "reports by the same rules before pushing main.")

    return apply_pm7_inventory(
        exit_code(reported, grown, subcheck_growth, blocking, infrastructure),
        inventory_message, args.json)


def untracked_check_inputs(root: Path) -> list[str]:
    """Gitignored paths under tests/ that the checks read. Recorded so the baseline says what it
    depended on: these files exist only in the shared checkout, so a baseline taken without them
    is not the same baseline."""
    proc = subprocess.run(
        ["git", "status", "--porcelain", "--ignored=matching", "tests"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    out = []
    for line in proc.stdout.splitlines():
        if not line.startswith("!! "):
            continue
        path = line[3:].strip()
        if "__pycache__" in path:
            continue
        out.append(path)
    return out


if __name__ == "__main__":
    raise SystemExit(main())
