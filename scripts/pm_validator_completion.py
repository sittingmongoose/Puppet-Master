from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import platform
import re
import signal
import sys
from typing import Any, Callable

EXCERPT_LIMIT = 8000
INFRASTRUCTURE_ERRORS = frozenset({"subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal"})
KILLED_ERROR = "validator_killed_by_signal"
DATETIME_SCAN_FATAL_ERRORS = frozenset({
    "scan_exclusions_invalid",
    "scan_failed",
    "scan_read_failed",
    "scan_walk_failed",
    "inventory_unreadable",
})
CRASH_ERRORS = frozenset({
    "subcheck_exception",
    "subcheck_crashed",
    "validator_crashed",
    "validator_exception",
    "validator_no_output",
    "validator_output_not_json",
    "validator_report_unreadable",
    "validator_report_incomplete",
    "validator_failed_without_reported_failures",
    "validator_output_contract_invalid",
    "jsonschema_unavailable",
    "dependency_preflight_failed",
    "datetime_inventory_scan_failed",
    "datetime_inventory_zero_nodes",
}) | DATETIME_SCAN_FATAL_ERRORS
CRASH_CODES = frozenset({
    "validator_exception",
    "subcheck_exception",
    "validator_crashed",
    "subcheck_crashed",
})
DEFAULT_REQUIREMENTS_REL = "scripts/requirements-executor-events.txt"
DATETIME_INVENTORY_REL = "Plans/event_datetime_inventory.json"
DATETIME_MODULE_CHECKS = (
    ("yaml", "PyYAML", "safe_load"),
    ("markdown_it", "markdown-it-py", "MarkdownIt"),
    ("jsonschema", "jsonschema", "Draft202012Validator"),
)
DATETIME_GENERATOR_CHECKS = (
    ("pm_plan_index", "scripts/pm-plan-index.py", ("cached_plan_doc", "normalize_unit", "acceptance_units")),
    ("pm_shard_plans", "scripts/pm-shard-plans.py", ("split_markdown", "extract_shard_body_bytes")),
)

_REQ_NAME_RE = re.compile(r"^([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)\s*(.*)$")
_CLAUSE_RE = re.compile(r"^(===|==|!=|<=|>=|~=|<|>)\s*([^\s,]+)$")
_WILDCARD_VERSION_RE = re.compile(r"^v?(?:(?P<epoch>[0-9]+)!)?(?P<release>[0-9]+(?:\.[0-9]+)*)\.\*$", re.IGNORECASE)
_PEP440_RE = re.compile(
    r"^v?(?:(?P<epoch>[0-9]+)!)?"
    r"(?P<release>[0-9]+(?:\.[0-9]+)*)"
    r"(?:[-_.]?(?P<pre_l>a|alpha|b|beta|c|rc|pre|preview)[-_.]?(?P<pre_n>[0-9]+)?)?"
    r"(?:(?:-(?P<post_n1>[0-9]+))|(?:[-_.]?(?P<post_l>post|rev|r)[-_.]?(?P<post_n2>[0-9]+)?))?"
    r"(?:[-_.]?(?P<dev_l>dev)[-_.]?(?P<dev_n>[0-9]+)?)?"
    r"(?:\+(?P<local>[a-z0-9]+(?:[-_.][a-z0-9]+)*))?$",
    re.IGNORECASE,
)
_PRE_TAG_RANK = {
    "a": 0,
    "alpha": 0,
    "b": 1,
    "beta": 1,
    "c": 2,
    "rc": 2,
    "pre": 2,
    "preview": 2,
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def default_report(check_name: str, failures: list[dict[str, Any]], **extra: Any) -> dict[str, Any]:
    return {
        "schema_id": "pm.plans_verify.report.v1",
        "check": check_name,
        "generated_at_utc": _utc_now(),
        "status": "pass" if not failures else "fail",
        "failures": failures,
        **extra,
    }


def signal_name(signum: int) -> str:
    try:
        return signal.Signals(signum).name
    except ValueError:
        return f"SIG{signum}"


def crash_failure_kind(raw: Any) -> str | None:
    if not isinstance(raw, dict):
        return None
    error = raw.get("error") if isinstance(raw.get("error"), str) else ""
    if error in INFRASTRUCTURE_ERRORS:
        return None
    if error in CRASH_ERRORS or error.endswith("_validator_unavailable"):
        return error
    code = raw.get("code") if isinstance(raw.get("code"), str) else ""
    if code in CRASH_CODES:
        return code
    check = raw.get("check") if isinstance(raw.get("check"), str) else ""
    if check == "crashed" or raw.get("crashed") not in (None, False, ""):
        return "subcheck_crashed"
    return None


def normalize_crash_rows(items: list[Any]) -> None:
    for item in items:
        if isinstance(item, dict) and not item.get("error"):
            kind = crash_failure_kind(item)
            if kind is not None:
                item["error"] = kind


def classify_process_result(
    check_name: str,
    returncode: int | None,
    stdout: str,
    stderr: str,
    *,
    extra_failure_fields: dict[str, Any] | None = None,
    make_report: Callable[[str, list[dict[str, Any]]], dict[str, Any]] | None = None,
    require_stdout: bool = True,
) -> dict[str, Any] | None:
    extra = dict(extra_failure_fields or {})
    builder = make_report or default_report
    out = stdout or ""
    err = stderr or ""
    if returncode is not None and returncode < 0:
        signum = -returncode
        return builder(
            check_name,
            [
                {
                    "error": KILLED_ERROR,
                    "signal": signum,
                    "signal_name": signal_name(signum),
                    "returncode": returncode,
                    "likely_cause": "external_oom_or_signal_kill",
                    "stdout_excerpt": out[-EXCERPT_LIMIT:],
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )
    if require_stdout and not out.strip():
        return builder(
            check_name,
            [
                {
                    "error": "validator_no_output",
                    "returncode": returncode,
                    "stdout_excerpt": out[-EXCERPT_LIMIT:],
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )
    return None


def evaluate_validator_result(
    check_name: str,
    returncode: int | None,
    stdout: str,
    stderr: str,
    *,
    report_path: Path | None = None,
    extra_failure_fields: dict[str, Any] | None = None,
    status_field: str | None = "status",
    valid_field: str | None = None,
    pass_statuses: tuple[str, ...] = ("pass",),
    fail_statuses: tuple[str, ...] = ("fail",),
    items_field: str | None = "failures",
    require_status: bool = True,
    require_items_list: bool = True,
    allow_empty_items_on_fail: bool = False,
    required_keys: tuple[str, ...] = (),
    make_report: Callable[[str, list[dict[str, Any]]], dict[str, Any]] | None = None,
) -> tuple[bool, dict[str, Any]]:
    extra = dict(extra_failure_fields or {})
    builder = make_report or default_report
    out = stdout or ""
    err = stderr or ""

    signal_report = classify_process_result(
        check_name,
        returncode,
        out,
        err,
        extra_failure_fields=extra,
        make_report=builder,
        require_stdout=False,
    )
    if signal_report is not None:
        return False, signal_report

    from_file = False
    payload = out
    if report_path is not None:
        try:
            exists = report_path.exists()
            size = report_path.stat().st_size if exists else 0
            if exists and size > 0:
                payload = report_path.read_text(encoding="utf-8")
                from_file = True
        except (OSError, UnicodeError) as exc:
            return False, builder(
                check_name,
                [
                    {
                        "error": "validator_report_unreadable",
                        "detail": str(exc),
                        "returncode": returncode,
                        "stdout_excerpt": out[-EXCERPT_LIMIT:],
                        "stderr_excerpt": err[-EXCERPT_LIMIT:],
                        **extra,
                    }
                ],
            )

    if not payload.strip():
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_no_output",
                    "returncode": returncode,
                    "stdout_excerpt": out[-EXCERPT_LIMIT:],
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    excerpt = (payload if from_file else out)[-EXCERPT_LIMIT:]
    try:
        parsed = json.loads(payload)
    except Exception as exc:
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_output_not_json",
                    "detail": str(exc),
                    "returncode": returncode,
                    "stdout_excerpt": excerpt,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    if not isinstance(parsed, dict):
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_report_incomplete",
                    "detail": "validator report is not a JSON object",
                    "returncode": returncode,
                    "stdout_excerpt": excerpt,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    missing_keys = [key for key in required_keys if key not in parsed]
    if missing_keys:
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_report_incomplete",
                    "detail": "missing required keys: " + ", ".join(missing_keys),
                    "returncode": returncode,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    if items_field is not None:
        if items_field in parsed and not isinstance(parsed[items_field], list):
            return False, builder(
                check_name,
                [
                    {
                        "error": "validator_report_incomplete",
                        "detail": f"{items_field} is not a list",
                        "returncode": returncode,
                        "stderr_excerpt": err[-EXCERPT_LIMIT:],
                        **extra,
                    }
                ],
            )
        if require_items_list and items_field not in parsed:
            return False, builder(
                check_name,
                [
                    {
                        "error": "validator_report_incomplete",
                        "detail": f"missing {items_field} list",
                        "returncode": returncode,
                        "stderr_excerpt": err[-EXCERPT_LIMIT:],
                        **extra,
                    }
                ],
            )

    is_pass: bool | None = None
    if valid_field is not None:
        if valid_field in parsed:
            if not isinstance(parsed[valid_field], bool):
                return False, builder(
                    check_name,
                    [
                        {
                            "error": "validator_report_incomplete",
                            "detail": f"{valid_field} is not a boolean",
                            "returncode": returncode,
                            "stderr_excerpt": err[-EXCERPT_LIMIT:],
                            **extra,
                        }
                    ],
                )
            is_pass = parsed[valid_field]
        elif require_status:
            return False, builder(
                check_name,
                [
                    {
                        "error": "validator_report_incomplete",
                        "detail": f"missing {valid_field}",
                        "returncode": returncode,
                        "stderr_excerpt": err[-EXCERPT_LIMIT:],
                        **extra,
                    }
                ],
            )
    elif status_field is not None:
        if status_field in parsed:
            status_value = parsed[status_field]
            if status_value not in pass_statuses and status_value not in fail_statuses:
                return False, builder(
                    check_name,
                    [
                        {
                            "error": "validator_report_incomplete",
                            "detail": f"unexpected {status_field}: {status_value!r}",
                            "returncode": returncode,
                            "stderr_excerpt": err[-EXCERPT_LIMIT:],
                            **extra,
                        }
                    ],
                )
            is_pass = status_value in pass_statuses
        elif require_status:
            return False, builder(
                check_name,
                [
                    {
                        "error": "validator_report_incomplete",
                        "detail": f"missing {status_field}",
                        "returncode": returncode,
                        "stderr_excerpt": err[-EXCERPT_LIMIT:],
                        **extra,
                    }
                ],
            )

    if items_field == "failures" and isinstance(parsed.get("failures"), list):
        normalize_crash_rows(parsed["failures"])

    if (
        is_pass is True
        and items_field is not None
        and isinstance(parsed.get(items_field), list)
        and len(parsed[items_field]) > 0
    ):
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_report_incomplete",
                    "detail": f"{valid_field or status_field} indicates pass with non-empty {items_field}",
                    "returncode": returncode,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    if returncode is not None and returncode != 0 and is_pass is True:
        if items_field == "failures" and status_field == "status":
            parsed["status"] = "fail"
            parsed.setdefault("failures", []).append(
                {
                    "error": "validator_failed_without_reported_failures",
                    "returncode": returncode,
                    **extra,
                }
            )
            if err:
                parsed.setdefault("stderr", err[-EXCERPT_LIMIT:])
            return False, parsed
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_failed_without_reported_failures",
                    "returncode": returncode,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    if (
        is_pass is False
        and items_field is not None
        and not allow_empty_items_on_fail
        and not parsed.get(items_field)
    ):
        if items_field == "failures" and status_field == "status":
            parsed.setdefault("failures", []).append(
                {
                    "error": "validator_failed_without_reported_failures",
                    "returncode": returncode,
                    **extra,
                }
            )
            if err:
                parsed.setdefault("stderr", err[-EXCERPT_LIMIT:])
            return False, parsed
        return False, builder(
            check_name,
            [
                {
                    "error": "validator_failed_without_reported_failures",
                    "returncode": returncode,
                    "stderr_excerpt": err[-EXCERPT_LIMIT:],
                    **extra,
                }
            ],
        )

    if err:
        parsed.setdefault("stderr", err[-EXCERPT_LIMIT:])
    return True, parsed


def datetime_inventory_scan_stop_rows(
    report: dict[str, Any],
    inventory_rel: str = DATETIME_INVENTORY_REL,
) -> list[dict[str, Any]]:
    failures = report.get("failures")
    existing = failures if isinstance(failures, list) else []
    has_fatal = any(
        isinstance(row, dict) and row.get("error") in DATETIME_SCAN_FATAL_ERRORS
        for row in existing
    )
    nodes = report.get("nodes")
    node_comparison = report.get("node_comparison")
    added: list[dict[str, Any]] = []
    if not isinstance(nodes, int) or isinstance(nodes, bool) or nodes <= 0:
        if not has_fatal:
            added.append(
                {
                    "path": inventory_rel,
                    "error": "datetime_inventory_zero_nodes",
                    "nodes": nodes,
                    "node_comparison": node_comparison,
                }
            )
    elif node_comparison != "run":
        if not has_fatal:
            added.append(
                {
                    "path": inventory_rel,
                    "error": "datetime_inventory_scan_failed",
                    "nodes": nodes,
                    "node_comparison": node_comparison,
                }
            )
    return added


def _trim_release(release: tuple[int, ...]) -> tuple[int, ...]:
    end = len(release)
    while end > 1 and release[end - 1] == 0:
        end -= 1
    return release[:end]


def parse_pep440_version(text: str) -> dict[str, Any]:
    match = _PEP440_RE.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"not a PEP 440 version: {text!r}")
    epoch = int(match.group("epoch") or 0)
    release = tuple(int(part) for part in match.group("release").split("."))
    pre_l = match.group("pre_l")
    pre_rank: tuple[int, int] | None = None
    if pre_l is not None:
        pre_rank = (_PRE_TAG_RANK[pre_l.lower()], int(match.group("pre_n") or 0))
    post_n1 = match.group("post_n1")
    post_l = match.group("post_l")
    post_n: int | None = None
    if post_n1 is not None:
        post_n = int(post_n1)
    elif post_l is not None:
        post_n = int(match.group("post_n2") or 0)
    dev_l = match.group("dev_l")
    dev_n = int(match.group("dev_n") or 0) if dev_l is not None else None
    local_raw = match.group("local")
    local: tuple[tuple[int, int | str], ...] | None = None
    if local_raw is not None:
        parts = re.split(r"[-_.]", local_raw.lower())
        local = tuple((1, int(part)) if part.isdigit() else (0, part) for part in parts)
    if pre_rank is None and post_n is None and dev_n is not None:
        cmp_pre = (-2, 0)
        cmp_post = (-1, 0)
        cmp_dev = (0, dev_n)
    else:
        cmp_pre = pre_rank if pre_rank is not None else (3, 0)
        cmp_post = (0, post_n) if post_n is not None else (-1, 0)
        cmp_dev = (0, dev_n) if dev_n is not None else (1, 0)
    public_key = (epoch, _trim_release(release), cmp_pre, cmp_post, cmp_dev)
    return {
        "raw": text.strip(),
        "epoch": epoch,
        "release": release,
        "pre": pre_rank,
        "post": post_n,
        "dev": dev_n,
        "local": local,
        "public_key": public_key,
    }


def _wildcard_prefix_match(installed: dict[str, Any], target_text: str) -> bool:
    match = _WILDCARD_VERSION_RE.fullmatch(target_text.strip())
    if match is None:
        raise ValueError(f"invalid wildcard version: {target_text!r}")
    epoch = int(match.group("epoch") or 0)
    prefix = tuple(int(part) for part in match.group("release").split("."))
    if installed["epoch"] != epoch:
        return False
    padded = installed["release"] + (0,) * max(0, len(prefix) - len(installed["release"]))
    return padded[: len(prefix)] == prefix


def _clause_matches(installed_raw: str, installed: dict[str, Any] | None, op: str, operand: str) -> bool:
    if op == "===":
        return installed_raw.strip().lower() == operand.strip().lower()
    if installed is None:
        return False
    if operand.endswith(".*"):
        if op not in {"==", "!="}:
            raise ValueError(f"wildcard only allowed with == or !=: {op}{operand}")
        matched = _wildcard_prefix_match(installed, operand)
        return matched if op == "==" else not matched
    target = parse_pep440_version(operand)
    if op == "~=":
        if len(target["release"]) < 2:
            raise ValueError(f"compatible release requires at least two release segments: {op}{operand}")
        prefix_str = (
            (f"{target['epoch']}!" if target["epoch"] else "")
            + ".".join(str(part) for part in target["release"][:-1])
            + ".*"
        )
        return installed["public_key"] >= target["public_key"] and _wildcard_prefix_match(installed, prefix_str)
    if op in {"==", "!="}:
        equal = installed["public_key"] == target["public_key"]
        if equal and target["local"] is not None:
            equal = installed["local"] == target["local"]
        return equal if op == "==" else not equal
    if op == ">=":
        return installed["public_key"] >= target["public_key"]
    if op == "<=":
        return installed["public_key"] <= target["public_key"]
    if op == ">":
        return installed["public_key"] > target["public_key"]
    if op == "<":
        return installed["public_key"] < target["public_key"]
    raise ValueError(f"unsupported operator: {op}")


def parse_specifier_clauses(specifier: str) -> list[tuple[str, str]]:
    text = specifier.strip()
    if not text:
        return []
    clauses: list[tuple[str, str]] = []
    for raw_clause in text.split(","):
        clause = raw_clause.strip()
        match = _CLAUSE_RE.fullmatch(clause)
        if match is None:
            raise ValueError(f"invalid version specifier clause: {clause!r}")
        op, operand = match.group(1), match.group(2)
        if op == "===":
            clauses.append((op, operand))
        elif operand.endswith(".*"):
            if op not in {"==", "!="} or _WILDCARD_VERSION_RE.fullmatch(operand) is None:
                raise ValueError(f"invalid wildcard specifier: {clause!r}")
            clauses.append((op, operand))
        else:
            parsed = parse_pep440_version(operand)
            if op == "~=" and len(parsed["release"]) < 2:
                raise ValueError(f"invalid compatible release specifier: {clause!r}")
            clauses.append((op, operand))
    return clauses


def version_matches_specifier(installed: str, specifier: str) -> bool:
    clauses = parse_specifier_clauses(specifier)
    if not clauses:
        return True
    try:
        parsed_installed: dict[str, Any] | None = parse_pep440_version(installed)
    except ValueError:
        parsed_installed = None
    return all(_clause_matches(installed, parsed_installed, op, operand) for op, operand in clauses)


def parse_requirements_file(path: Path) -> tuple[str, list[tuple[str, str]]]:
    raw_bytes = path.read_bytes()
    digest = hashlib.sha256(raw_bytes).hexdigest()
    requirements: list[tuple[str, str]] = []
    seen: set[str] = set()
    for line_no, raw_line in enumerate(raw_bytes.decode("utf-8").splitlines(), start=1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("-") or "://" in line or "@" in line or ";" in line:
            raise ValueError(f"{path.name}:{line_no}: unsupported requirement syntax: {line!r}")
        match = _REQ_NAME_RE.fullmatch(line)
        if match is None:
            raise ValueError(f"{path.name}:{line_no}: cannot parse requirement: {line!r}")
        name, spec = match.group(1), match.group(2).strip()
        parse_specifier_clauses(spec)
        normalized = re.sub(r"[-_.]+", "-", name).lower()
        if normalized in seen:
            raise ValueError(f"{path.name}:{line_no}: duplicate package requirement: {name}")
        seen.add(normalized)
        requirements.append((name, spec))
    if not requirements:
        raise ValueError(f"{path.name}: no requirements declared")
    return digest, requirements


def check_declared_dependencies(
    root: Path,
    *,
    requirements_rel: str = DEFAULT_REQUIREMENTS_REL,
    fallback_dir: Path | None = None,
    version_lookup: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    root_path = Path(root).resolve()
    req_path = root_path / requirements_rel
    label = requirements_rel
    if not req_path.exists() and not req_path.is_symlink() and fallback_dir is not None:
        candidate = Path(fallback_dir).resolve() / Path(requirements_rel).name
        if candidate.is_file():
            req_path = candidate
    try:
        digest, requirements = parse_requirements_file(req_path)
    except (OSError, UnicodeError, ValueError) as exc:
        return {
            "ok": False,
            "requirements_file": label,
            "requirements_sha256": None,
            "python": platform.python_version(),
            "packages": {},
            "missing": [],
            "mismatched": [],
            "error": str(exc),
        }

    lookup = version_lookup or importlib.metadata.version
    packages: dict[str, dict[str, Any]] = {}
    missing: list[dict[str, str]] = []
    mismatched: list[dict[str, str]] = []
    for name, spec in sorted(requirements, key=lambda pair: pair[0].lower()):
        try:
            installed = lookup(name)
        except importlib.metadata.PackageNotFoundError:
            installed = None
        if installed is None or not isinstance(installed, str) or not installed.strip():
            packages[name] = {"specifier": spec, "installed": None, "status": "missing"}
            missing.append({"package": name, "specifier": spec})
            continue
        if version_matches_specifier(installed, spec):
            packages[name] = {"specifier": spec, "installed": installed, "status": "ok"}
        else:
            packages[name] = {"specifier": spec, "installed": installed, "status": "wrong_version"}
            mismatched.append({"package": name, "specifier": spec, "installed": installed})

    return {
        "ok": not missing and not mismatched,
        "requirements_file": label,
        "requirements_sha256": digest,
        "python": platform.python_version(),
        "packages": packages,
        "missing": missing,
        "mismatched": mismatched,
        "error": None,
    }


def format_dependency_refusal(result: dict[str, Any]) -> str:
    req = result.get("requirements_file") or DEFAULT_REQUIREMENTS_REL
    if result.get("error"):
        return f"dependency preflight failed reading {req}: {result['error']}"
    parts: list[str] = []
    missing = result.get("missing") or []
    if missing:
        items = ", ".join(f"{row['package']}{row['specifier']}" for row in missing)
        parts.append(f"missing: {items}")
    mismatched = result.get("mismatched") or []
    if mismatched:
        items = ", ".join(
            f"{row['package']} {row['installed']} (requires {row['specifier']})"
            for row in mismatched
        )
        parts.append(f"wrong version: {items}")
    detail = "; ".join(parts) if parts else "unknown mismatch"
    return f"dependency preflight failed against {req}: {detail}"


def format_dependency_summary(result: dict[str, Any]) -> str:
    packages = result.get("packages") or {}
    versions = ", ".join(
        f"{name} {info['installed']}"
        for name, info in sorted(packages.items())
    )
    return f"dependencies ({result.get('requirements_file') or DEFAULT_REQUIREMENTS_REL}): {versions}"


def check_datetime_inventory_preflight(
    root: Path,
    *,
    import_module: Callable[[str], Any] | None = None,
    version_lookup: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    root_path = Path(root).resolve()
    importer = import_module or importlib.import_module
    lookup = version_lookup or importlib.metadata.version
    modules: dict[str, dict[str, Any]] = {}
    generators: dict[str, dict[str, Any]] = {}
    failures: list[dict[str, str]] = []

    for mod_name, dist_name, attr_name in DATETIME_MODULE_CHECKS:
        try:
            installed = lookup(dist_name)
        except importlib.metadata.PackageNotFoundError:
            installed = None
        try:
            loaded = importer(mod_name)
            attr = getattr(loaded, attr_name, None)
            if not callable(attr):
                raise AttributeError(f"{mod_name}.{attr_name} is not callable")
        except Exception as exc:
            detail = f"{type(exc).__name__}: {exc}"
            modules[mod_name] = {"package": dist_name, "installed": installed, "status": "error", "detail": detail}
            failures.append({"target": mod_name, "package": dist_name, "detail": detail})
        else:
            modules[mod_name] = {"package": dist_name, "installed": installed, "status": "ok"}

    for gen_name, rel_path, callables in DATETIME_GENERATOR_CHECKS:
        script_path = root_path / rel_path
        if not script_path.is_file():
            detail = f"{rel_path} is missing"
            generators[gen_name] = {"path": rel_path, "status": "missing", "detail": detail}
            failures.append({"target": rel_path, "package": gen_name, "detail": detail})
            continue
        probe_name = f"_pm_preflight_{gen_name}"
        spec = importlib.util.spec_from_file_location(probe_name, script_path)
        if spec is None or spec.loader is None:
            detail = f"cannot load spec for {rel_path}"
            generators[gen_name] = {"path": rel_path, "status": "error", "detail": detail}
            failures.append({"target": rel_path, "package": gen_name, "detail": detail})
            continue
        module = importlib.util.module_from_spec(spec)
        saved_bytecode = sys.dont_write_bytecode
        saved_path = list(sys.path)
        sys.dont_write_bytecode = True
        try:
            if str(script_path.parent) not in sys.path:
                sys.path.insert(0, str(script_path.parent))
            sys.modules[probe_name] = module
            spec.loader.exec_module(module)
            missing_callables = [name for name in callables if not callable(getattr(module, name, None))]
            if missing_callables:
                detail = f"missing callable(s): {', '.join(missing_callables)}"
                generators[gen_name] = {"path": rel_path, "status": "error", "detail": detail}
                failures.append({"target": rel_path, "package": gen_name, "detail": detail})
            else:
                generators[gen_name] = {"path": rel_path, "status": "ok", "callables": list(callables)}
        except Exception as exc:
            detail = f"{type(exc).__name__}: {exc}"
            generators[gen_name] = {"path": rel_path, "status": "error", "detail": detail}
            failures.append({"target": rel_path, "package": gen_name, "detail": detail})
        finally:
            sys.modules.pop(probe_name, None)
            sys.path[:] = saved_path
            sys.dont_write_bytecode = saved_bytecode

    return {
        "ok": not failures,
        "modules": modules,
        "generators": generators,
        "failures": failures,
    }


def format_datetime_preflight_refusal(result: dict[str, Any]) -> str:
    failures = result.get("failures") or []
    parts = [f"{row['target']} ({row['package']}): {row['detail']}" for row in failures]
    detail = "; ".join(parts) if parts else "unknown loader failure"
    return f"datetime inventory preflight failed: {detail}"
