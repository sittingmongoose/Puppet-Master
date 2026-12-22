from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Callable, Mapping

from pm_readiness_audit import SNAPSHOT_ENV
from pm_tree_reads import tree_inputs, tree_unchanged

SHARED_RUNS_DIR_ENV = "PM_LANDING_CHECK_SHARED_RUNS_DIR"
UNFINISHED_ERRORS = frozenset({
    "subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal", "validator_no_output",
    "validator_output_not_json",
})
READS_BEYOND_THE_TREE = frozenset({"json-syntax"})


def finished(report: dict[str, Any]) -> bool:
    failures = report.get("failures")
    return isinstance(failures, list) and not any(
        isinstance(failure, dict) and failure.get("error") in UNFINISHED_ERRORS for failure in failures
    )


class SharedRuns:
    def __init__(self, directory: Path, root: Path, *, fcntl_module: Any):
        self._directory = Path(directory)
        self._root = root
        self._fcntl = fcntl_module

    @classmethod
    def from_environment(cls, root: Path, env: Mapping[str, str]) -> "SharedRuns | None":
        directory = env.get(SHARED_RUNS_DIR_ENV)
        if not directory:
            return None
        try:
            import fcntl  # noqa: PLC0415
        except ImportError:
            return None
        return cls(Path(directory), root, fcntl_module=fcntl)

    def report(
        self,
        argv: list[str],
        env: Mapping[str, str],
        run: Callable[[Callable[[], None]], dict[str, Any]],
    ) -> tuple[dict[str, Any], bool]:
        if not READS_BEYOND_THE_TREE.isdisjoint(argv):
            return run(lambda: None), False
        snapshot = env.get(SNAPSHOT_ENV)
        key = hashlib.sha256(json.dumps([argv, sorted(env.items())]).encode()).hexdigest()
        kept_path = self._directory / f"{key}.json"
        with (self._directory / f"{key}.lock").open("a+b") as handle:
            self._fcntl.flock(handle.fileno(), self._fcntl.LOCK_EX)
            if kept_path.exists():
                kept = json.loads(kept_path.read_text(encoding="utf-8"))
                if tree_unchanged(kept["inputs"], self._root, snapshot):
                    return kept["report"], True
            started_with: list[dict[str, Any]] = []
            report = run(lambda: started_with.append(tree_inputs(self._root, snapshot)))
            if started_with and finished(report):
                kept_path.write_text(json.dumps({"inputs": started_with[-1], "report": report}), encoding="utf-8")
            else:
                kept_path.unlink(missing_ok=True)
            return report, False
