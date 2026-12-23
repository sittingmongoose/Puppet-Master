#!/usr/bin/env python3
from __future__ import annotations

import argparse
import contextlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_proof_catalog import NO_ROW_YET, NOT_A_PROOF, PROOFS, Proof, ProofError, unlisted_scripts

ROOT = Path(__file__).resolve().parents[1]
MEMORY_SAMPLE_SECONDS = 1.0
RUNNING: set[int] = set()


@dataclass
class Outcome:
    name: str
    green: bool = False
    reason: str = ""
    killed: int | None = None
    total: int | None = None
    seconds: float = 0.0
    cpu_seconds: float = 0.0
    memory_mb: int = 0
    ran: bool = False

    def line(self) -> str:
        count = "- of -" if self.total is None else f"{self.killed} of {self.total}"
        text = (f"{'green' if self.green else 'RED  '} {self.name:<20} {count:>12} killed "
                f"{self.seconds:>7.0f} s {self.cpu_seconds:>7.0f} CPU s {self.memory_mb:>6} MB")
        return text if self.green else f"{text}  {self.reason}"


class Reservations:
    def __init__(self, memory_mb: int, jobs: int):
        self._most_memory_mb = memory_mb
        self._memory_mb = memory_mb
        self._most_jobs = jobs
        self._jobs = jobs
        self._changed = threading.Condition()

    def refusal(self, proof: Proof) -> str | None:
        if proof.memory_mb > self._most_memory_mb:
            return f"needs {proof.memory_mb} MB, the limit is {self._most_memory_mb} MB"
        if self._most_jobs < 1:
            return f"needs a process, the limit is {self._most_jobs}"
        return None

    @contextlib.contextmanager
    def held(self, proof: Proof):
        jobs = min(proof.jobs, self._most_jobs)
        with self._changed:
            self._changed.wait_for(lambda: proof.memory_mb <= self._memory_mb and jobs <= self._jobs)
            self._memory_mb -= proof.memory_mb
            self._jobs -= jobs
        try:
            yield jobs
        finally:
            with self._changed:
                self._memory_mb += proof.memory_mb
                self._jobs += jobs
                self._changed.notify_all()


def group_memory_mb(group: int) -> int:
    listed = subprocess.run(["ps", "-A", "-o", "pgid=,rss="], capture_output=True, text=True, check=True).stdout
    pairs = (line.split() for line in listed.splitlines())
    return sum(int(rss) for pgid, rss in pairs if int(pgid) == group) // 1024


def stop_group(group: int) -> None:
    with contextlib.suppress(ProcessLookupError):
        os.killpg(group, signal.SIGKILL)


def stop_everything(number: int, _frame: object) -> None:
    for group in tuple(RUNNING):
        stop_group(group)
    os._exit(128 + number)


class Watch:
    def __init__(self, group: int, memory_mb: int, deadline: float):
        self.peak_mb = 0
        self.stopped_for: str | None = None
        self._ended = threading.Event()
        self._thread = threading.Thread(target=self._follow, args=(group, memory_mb, deadline), daemon=True)

    def _follow(self, group: int, memory_mb: int, deadline: float) -> None:
        while not self._ended.wait(MEMORY_SAMPLE_SECONDS):
            try:
                self.peak_mb = max(self.peak_mb, group_memory_mb(group))
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                self.stopped_for = f"stopped: could not be watched ({type(error).__name__})"
                stop_group(group)
                return
            if self.peak_mb > memory_mb:
                self.stopped_for = f"stopped: used {self.peak_mb} MB of its {memory_mb} MB"
            elif time.monotonic() > deadline:
                self.stopped_for = "stopped: did not finish in time"
            else:
                continue
            stop_group(group)
            return

    def __enter__(self) -> Watch:
        self._thread.start()
        return self

    def __exit__(self, *_error: object) -> None:
        self._ended.set()
        self._thread.join()


def run_steps(proof: Proof, jobs: int, root: Path, scratch: Path, outcome: Outcome, deadline: float) -> None:
    for step in proof.steps:
        argv = [sys.executable, "-B", str(root / proof.script)]
        argv += [part.format(scratch=scratch, jobs=jobs) for part in step]
        with (scratch / "output.txt").open("ab") as output:
            process = subprocess.Popen(argv, cwd=root, stdout=output, stderr=output, start_new_session=True)
            RUNNING.add(process.pid)
            try:
                with Watch(process.pid, proof.memory_mb, deadline) as watch:
                    _pid, status, usage = os.wait4(process.pid, 0)
            finally:
                stop_group(process.pid)
                RUNNING.discard(process.pid)
        process.returncode = os.waitstatus_to_exitcode(status)
        outcome.cpu_seconds += usage.ru_utime + usage.ru_stime
        outcome.memory_mb = max(outcome.memory_mb, watch.peak_mb, usage.ru_maxrss // 1024)
        if watch.stopped_for:
            raise ProofError(watch.stopped_for)
        if outcome.memory_mb > proof.memory_mb:
            raise ProofError(f"used {outcome.memory_mb} MB of its {proof.memory_mb} MB")
        if process.returncode != 0:
            raise ProofError(f"exit {process.returncode}")


def last_words(scratch: Path) -> str:
    output = scratch / "output.txt"
    lines = output.read_text(encoding="utf-8", errors="replace").splitlines() if output.exists() else []
    return lines[-1].strip()[:200] if lines else "no output"


def judge(proof: Proof, scratch: Path, outcome: Outcome) -> None:
    outcome.killed, outcome.total = proof.tally(scratch)
    if outcome.killed != outcome.total:
        raise ProofError(f"{outcome.total - outcome.killed} planted faults were not caught")
    if outcome.total < proof.at_least:
        raise ProofError(f"only {outcome.total} planted faults, it had {proof.at_least}")


def is_running(process: int) -> bool:
    try:
        os.kill(process, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def reports_folder(parent: Path, proof: Proof) -> Path:
    return parent / f"pm-proof-red-{proof.name}-{os.getpid()}"


def forget_ended_runs(own: Path) -> None:
    for kept in own.parent.glob(f"{own.name.rpartition('-')[0]}-*"):
        owner = kept.name.removeprefix(own.name.rpartition("-")[0] + "-")
        if kept == own or owner.isdigit() and not is_running(int(owner)):
            shutil.rmtree(kept, ignore_errors=True)


def keep_reports(scratch: Path, kept: Path) -> None:
    kept.mkdir(parents=True)
    for report in scratch.iterdir():
        if report.is_file() and not report.is_symlink():
            shutil.copy2(report, kept)


def prove(proof: Proof, root: Path, scratch_root: Path | None, reservations: Reservations, limit_seconds: float) -> Outcome:
    outcome = Outcome(proof.name)
    if not (root / proof.script).is_file():
        outcome.reason = f"not found: {proof.script}"
        return outcome
    refusal = reservations.refusal(proof)
    if refusal:
        outcome.reason = f"not run: {refusal}"
        return outcome
    with (reservations.held(proof) as jobs,
          tempfile.TemporaryDirectory(prefix=f"pm-proof-{proof.name}-", dir=scratch_root) as made):
        scratch = Path(made)
        kept = reports_folder(scratch.parent, proof)
        forget_ended_runs(kept)
        started = time.monotonic()
        outcome.ran = True
        failure = None
        try:
            run_steps(proof, jobs, root, scratch, outcome, started + limit_seconds)
        except ProofError as error:
            failure = f"{error}: {last_words(scratch)}"
        outcome.seconds = time.monotonic() - started
        try:
            judge(proof, scratch, outcome)
        except ProofError as error:
            failure = str(error) if failure is None or outcome.total is not None else f"{failure}; {error}"
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            failure = f"{failure or 'unreadable report'}; {type(error).__name__}: {error}"
        outcome.green = failure is None
        outcome.reason = failure or ""
        if failure:
            keep_reports(scratch, kept)
            outcome.reason = f"{failure}; its reports: {kept}"
    return outcome


def outcomes(args: argparse.Namespace, root: Path, proofs: tuple[Proof, ...], not_a_proof: dict[str, str],
             no_row_yet: tuple[str, ...], record: Callable[[list[Outcome]], None]) -> list[Outcome]:
    chosen = [proof for proof in proofs if not args.only or proof.name in args.only]
    reservations = Reservations(args.memory_mb, args.jobs)
    found = [Outcome(script, reason="a proof script that is not in the catalog")
             for script in unlisted_scripts(root, proofs, (*not_a_proof, *no_row_yet))]
    found += [Outcome(script, reason="not run: has no row in the catalog yet") for script in no_row_yet]
    found += [Outcome(proof.name, reason="not run: not chosen") for proof in proofs if proof not in chosen]
    for outcome in found:
        print(outcome.line(), flush=True)
    waiting = {proof.name: Outcome(proof.name, reason="not run: this run has not come to its end") for proof in chosen}
    record([*found, *waiting.values()])
    largest_first = sorted(chosen, key=lambda proof: -proof.memory_mb)
    with ThreadPoolExecutor(max_workers=max(1, len(largest_first))) as pool:
        runs = [pool.submit(prove, proof, root, args.scratch, reservations, args.limit_minutes * 60)
                for proof in largest_first]
        for run in as_completed(runs):
            outcome = run.result()
            print(outcome.line(), flush=True)
            found.append(outcome)
            del waiting[outcome.name]
            record([*found, *waiting.values()])
    return found


def main(
    argv: list[str] | None = None,
    root: Path = ROOT,
    proofs: tuple[Proof, ...] = PROOFS,
    not_a_proof: dict[str, str] = NOT_A_PROOF,
    no_row_yet: tuple[str, ...] = NO_ROW_YET,
) -> int:
    parser = argparse.ArgumentParser(
        description="Run every proof that plants faults in a checker, side by side, and print one line for each. "
        "A proof that did not run, was not found or whose unchanged copy already fails is red.")
    parser.add_argument("--memory-mb", type=int, default=6000, help="memory all running proofs may use together")
    parser.add_argument("--jobs", type=int, default=4, help="processes all running proofs may use together")
    parser.add_argument("--limit-minutes", type=float, default=240, help="a proof that takes longer is stopped and red")
    parser.add_argument("--only", nargs="+", choices=[proof.name for proof in proofs], metavar="NAME",
                        help="run these; the others still count as not run")
    parser.add_argument("--scratch", type=Path, help="folder on disk for the working copies")
    parser.add_argument("--json", type=Path, help="also write the results here")
    parser.add_argument("--list", action="store_true", help="print the names and stop")
    args = parser.parse_args(argv)
    if args.list:
        for proof in proofs:
            print(f"{proof.name:<20} {proof.script} (at least {proof.at_least})")
        return 0
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, stop_everything)

    def record(results: list[Outcome]) -> None:
        if args.json:
            args.json.write_text(json.dumps([asdict(outcome) for outcome in results], indent=1) + "\n", encoding="utf-8")

    results = outcomes(args, root, proofs, not_a_proof, no_row_yet, record)
    red = [outcome for outcome in results if not outcome.green]
    print(f"{len(results) - len(red)} green, {len(red)} red, {sum(not outcome.ran for outcome in red)} of them not run")
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
