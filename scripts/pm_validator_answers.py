from __future__ import annotations

import hashlib
import json
import re
import signal
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from pm_shared_runs import RUN_COST_FIELDS

ROOT = Path(__file__).resolve().parents[1]
EXCERPT_LIMIT = 8000
FIRST_WORDS_LIMIT = 600
RED_WITHOUT_FINDINGS_ERROR = "validator_failed_without_reported_failures"
SAYS_NOTHING_OF_A_FAULT = frozenset({
    "schema_id", "check", "status", "returncode", "command_exit_code",
    "stderr", "stdout_excerpt", "stderr_excerpt",
})
VALUE_KEYS = {"actual", "expected", "actual_count", "expected_count"}
VOLATILE_KEYS = {"timestamp", "duration_seconds", "elapsed_ms", *RUN_COST_FIELDS}
HASH_RE = re.compile(r"\b[0-9a-f]{32,}\b")
TIME_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?")


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def strip_root(text: str, root: Path) -> str:
    return text.replace(str(root) + "/", "").replace(str(root), "")


def scrub(value: Any, root: Path, *, keep_said_values: bool = False) -> Any:
    if isinstance(value, str):
        text = strip_root(value, root)
        text = HASH_RE.sub("<hash>", text)
        text = TIME_RE.sub("<time>", text)
        return text
    if isinstance(value, list):
        return [scrub(item, root, keep_said_values=keep_said_values) for item in value]
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key in sorted(value):
            if key in VOLATILE_KEYS or key.endswith("_at_utc"):
                continue
            if key in VALUE_KEYS and not (keep_said_values and isinstance(value[key], (str, list, dict))):
                out[key] = type_tag(value[key])
                continue
            out[key] = scrub(value[key], root, keep_said_values=keep_said_values)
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
    return "<object>"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def report_status(name: str, failures: list[dict[str, Any]], **extra: Any) -> dict[str, Any]:
    return {
        "schema_id": "pm.plans_verify.report.v1",
        "check": name,
        "generated_at_utc": utc_now(),
        "status": "pass" if not failures else "fail",
        "failures": failures,
        **extra,
    }


def passed(entry: Any) -> bool:
    return isinstance(entry, dict) and entry.get("status") == "pass"


def without_passed_entries(value: Any) -> Any:
    if isinstance(value, dict):
        return {name: entry for name, entry in value.items() if not passed(entry)}
    return [entry for entry in value if not passed(entry)] if isinstance(value, list) else value


def its_first_words(report: Any, root: Path) -> dict[str, str]:
    told = [report]
    if isinstance(report, dict):
        told = [report.get("status"), {
            field: without_passed_entries(value) for field, value in report.items()
            if (not isinstance(value, list) if field == "failures" else field not in SAYS_NOTHING_OF_A_FAULT and not passed(value))}]
    said = scrub(" ".join(canonical(scrub(part, root, keep_said_values=True)) for part in told), root)
    return {"report_says": said[:FIRST_WORDS_LIMIT], "report_digest": hashlib.sha256(said.encode()).hexdigest()[:12]}


def with_a_finding_for_red(report: dict[str, Any], returncode: int | None = None, *, root: Path = ROOT, **where: Any) -> dict[str, Any]:
    says_pass, failures = report.get("status") == "pass", report.get("failures") or []
    agrees_with_itself = not (failures or returncode) if says_pass else bool(failures)
    if agrees_with_itself:
        return report
    finding = {"error": RED_WITHOUT_FINDINGS_ERROR, **where, **its_first_words(report, root)}
    if returncode is not None:
        finding["returncode"] = returncode
    return {**report, **({"status": "fail"} if says_pass else {}), "failures": [finding, *failures]}


def with_its_report_file(proc: subprocess.CompletedProcess, report_file: Path) -> subprocess.CompletedProcess:
    written = report_file.read_bytes().decode(errors="replace") if report_file.is_file() else ""
    return subprocess.CompletedProcess(proc.args, proc.returncode, written if written.strip() else proc.stdout, proc.stderr)


def _signal_name(signum: int) -> str:
    try:
        return signal.Signals(signum).name
    except ValueError:
        return f"SIG{signum}"


def _ended_with(proc: subprocess.CompletedProcess) -> dict[str, Any]:
    return {"returncode": proc.returncode, "stdout_excerpt": (proc.stdout or "")[-EXCERPT_LIMIT:],
            "stderr_excerpt": (proc.stderr or "")[-EXCERPT_LIMIT:]}


def classify_validator_result(
    check_name: str,
    proc: subprocess.CompletedProcess,
    *,
    extra_failure_fields: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    ended = {**_ended_with(proc), **(extra_failure_fields or {})}
    if proc.returncode < 0:
        return report_status(check_name, [{
            "error": "validator_killed_by_signal", "signal": -proc.returncode, "signal_name": _signal_name(-proc.returncode),
            "likely_cause": "external_oom_or_signal_kill", **ended}])
    if not (proc.stdout or "").strip():
        return report_status(check_name, [{"error": "validator_no_output", **ended}])
    return None


def read_answer(
    check_name: str,
    proc: subprocess.CompletedProcess,
    *,
    extra_failure_fields: dict[str, Any] | None = None,
    read_as: Callable[[dict[str, Any]], dict[str, Any]] = dict,
    root: Path = ROOT,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    no_answer = classify_validator_result(check_name, proc, extra_failure_fields=extra_failure_fields)
    if no_answer is not None:
        return None, no_answer
    where = extra_failure_fields or {}

    def unusable(error: str, detail: str, said: dict[str, Any]) -> tuple[None, dict[str, Any]]:
        return None, report_status(check_name, [{"error": error, "detail": detail, **said, **where}])

    def wrong_form(detail: str) -> tuple[None, dict[str, Any]]:
        return unusable("validator_output_contract_invalid", detail, {"returncode": proc.returncode, **its_first_words(report, root)})

    try:
        report = json.loads(proc.stdout)
    except (ValueError, RecursionError) as exc:
        return unusable("validator_output_not_json", str(exc), _ended_with(proc))
    if not isinstance(report, dict):
        return wrong_form(f"the report is a {type(report).__name__}, not an object")
    report = read_as(report)
    if not isinstance(report.get("failures", []), list):
        return wrong_form(f"its failures are a {type(report['failures']).__name__}, not a list")
    report = with_a_finding_for_red(report, proc.returncode, root=root, **where)
    if proc.stderr:
        report.setdefault("stderr", proc.stderr[-EXCERPT_LIMIT:])
    return report, None


def parse_validator_json(check_name: str, proc: subprocess.CompletedProcess, **how: Any) -> dict[str, Any]:
    report, no_answer = read_answer(check_name, proc, **how)
    return no_answer if report is None else report
