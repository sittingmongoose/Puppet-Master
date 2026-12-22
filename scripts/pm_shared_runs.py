from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from contextlib import suppress
from pathlib import Path
from typing import Any, Callable, Mapping

from pm_readiness_audit import snapshot_for
from pm_tree_reads import LANDING_BASE_ENV, Reach, tree_inputs, tree_unchanged

SHARED_RUNS_DIR_ENV = "PM_LANDING_CHECK_SHARED_RUNS_DIR"
NOT_SHARED_LINE = "[pm-plans-verify] not kept: "
UNFINISHED_ERRORS = frozenset({
    "subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal", "validator_no_output",
    "validator_output_not_json",
})
KIND_OF_EACH_INPUT = {"files": str, "contents": dict, "objects": list, "revisions": dict}
PEAK_SINCE_THE_PROGRAM_BEGAN = re.compile(r"^VmHWM:\s+(\d+) kB$", re.MULTILINE)
RUN_COST_FIELDS = ("elapsed_seconds", "cpu_seconds", "peak_memory_mb", "reused_run")


def landing_shares_runs_of(root: Path, env: Mapping[str, str]) -> bool:
    return bool(env.get(SHARED_RUNS_DIR_ENV)) and snapshot_for(root, env) is not None


def peak_memory_mb(usage: Any) -> int:
    return usage.ru_maxrss // (1024 * 1024 if sys.platform == "darwin" else 1024)


def peak_since_the_program_began_mb() -> int | None:
    try:
        stated = PEAK_SINCE_THE_PROGRAM_BEGAN.search(Path("/proc/self/status").read_text(encoding="utf-8"))
    except OSError:
        return None
    return None if stated is None else int(stated[1]) // 1024


def finished(report: Any) -> bool:
    failures = report.get("failures") if isinstance(report, dict) else None
    return isinstance(failures, list) and not any(
        isinstance(failure, dict) and failure.get("error") in UNFINISHED_ERRORS for failure in failures
    )


def kept_run(path: Path) -> dict[str, Any] | None:
    try:
        kept = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    inputs = kept.get("inputs") if isinstance(kept, dict) else None
    whole = isinstance(inputs, dict) and finished(kept.get("report")) and all(
        isinstance(inputs.get(part), kind) for part, kind in KIND_OF_EACH_INPUT.items())
    return kept if whole else None


def forget_run(path: Path) -> None:
    for kept in (path, path.with_suffix(".unfinished")):
        with suppress(OSError):
            kept.unlink()


def keep_run(path: Path, run: dict[str, Any]) -> None:
    unfinished = path.with_suffix(".unfinished")
    try:
        unfinished.write_text(json.dumps(run), encoding="utf-8")
        os.replace(unfinished, path)
    except OSError:
        forget_run(path)
        raise


def say_not_shared(argv: list[str], problem: OSError) -> None:
    print(f"{NOT_SHARED_LINE}no later use can share this run of {' '.join(argv[1:])}: {problem}",
          file=sys.stderr, flush=True)


class SharedRuns:
    def __init__(self, directory: Path, root: Path, *, fcntl_module: Any):
        self._directory = Path(directory)
        self._root = root
        self._fcntl = fcntl_module

    @classmethod
    def from_environment(cls, root: Path, env: Mapping[str, str]) -> "SharedRuns | None":
        if not landing_shares_runs_of(root, env):
            return None
        try:
            import fcntl  # noqa: PLC0415
        except ImportError:
            return None
        return cls(Path(env[SHARED_RUNS_DIR_ENV]), root, fcntl_module=fcntl)

    def report(
        self,
        argv: list[str],
        env: Mapping[str, str],
        run: Callable[[Callable[[], None]], dict[str, Any]],
    ) -> tuple[dict[str, Any], bool]:
        reach = Reach(self._root, snapshot_for(self._root, env), env.get(LANDING_BASE_ENV), tuple(argv), env)
        key = hashlib.sha256(json.dumps([str(self._root), argv, sorted(env.items())]).encode()).hexdigest()
        kept_path = self._directory / f"{key}.json"
        try:
            handle = (self._directory / f"{key}.lock").open("a+b")
        except OSError as problem:
            say_not_shared(argv, problem)
            return run(lambda: None), False
        with handle:
            self._fcntl.flock(handle.fileno(), self._fcntl.LOCK_EX)
            kept = kept_run(kept_path)
            if kept is not None and tree_unchanged(kept["inputs"], reach):
                return kept["report"], True
            started_with: list[dict[str, Any]] = []
            report = run(lambda: started_with.append(tree_inputs(reach)))
            if not (started_with and finished(report)):
                forget_run(kept_path)
                return report, False
            try:
                keep_run(kept_path, {"inputs": started_with[-1], "report": report})
            except OSError as problem:
                say_not_shared(argv, problem)
            return report, False
