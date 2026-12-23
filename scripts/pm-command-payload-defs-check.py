#!/usr/bin/env python3
"""Check the typed command payload definitions for UI_Command_Catalog UCC-049..UCC-105 (DL-333).

Static and read-only. The catalog keeps command ids, labels, availability and aliases; each active
command gets one ``pm.command_payload_definitions.v1`` definition in the owner doc that the catalog's
map unit UCC-230 names. This script reads:

* ``Plans/UI_Command_Catalog.md``: the PlanUnits UCC-049..UCC-105, the map unit UCC-230
  (``command_payload_definition_map``), the strict schema overlay section (closed code sets, common
  fields and the row-specific identity table) and every catalog table that has a ``command_kind``
  column;
* every top-level ``Plans/*.md``: each ```` ```yaml ```` fence whose top-level key is
  ``command_payload_definitions`` and the PlanUnit its ``owner_unit`` names;
* ``Plans/ui_command_response.schema.json`` (``$defs.UICommandError.properties.code.enum``);
* ``Plans/Wiring_Matrix.production.json`` (``ui_command_id``, ``request_schema_ref``) and
  ``Plans/Wiring_Matrix.production.exclusions.json`` (``excluded_tokens``);
* the targets of contract refs: JSON ``$defs`` entries and PlanUnits in named Plans docs.

Units are parsed with ``scripts/pm-plan-index.py``'s ``PLAN_UNIT_FENCE_PATTERN`` and
``UniqueKeySafeLoader``, so they parse exactly as the plan index parses them and duplicate YAML keys
are rejected. Every finding carries a stable code (C01..C14). Exit codes: 0 pass (warnings allowed),
1 findings, 2 parse or usage error. Output is sorted and has no timestamps.
"""

from __future__ import annotations

import argparse
import copy
import datetime
import importlib.util
import json
import math
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterator
from urllib.parse import urlparse

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent


def _load_plan_index_module():
    """Load scripts/pm-plan-index.py so units parse identically (fence pattern and loader)."""
    module_name = "pm_plan_index_for_payload_defs"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing
    path = SCRIPT_DIR / "pm-plan-index.py"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"unable to load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(module_name, None)
        raise
    return module


_PLAN_INDEX = _load_plan_index_module()
PLAN_UNIT_FENCE_PATTERN: re.Pattern[str] = _PLAN_INDEX.PLAN_UNIT_FENCE_PATTERN
UniqueKeySafeLoader = _PLAN_INDEX.UniqueKeySafeLoader

FORMAT = "pm.command_payload_definitions.v1"
TYPED_FORMAT = "pm.typed_contracts.v1"
TYPED_ROOT_KEY = "typed_contracts"
CATALOG = "Plans/UI_Command_Catalog.md"
MAP_UNIT = "UCC-230"
MAP_KEY = "command_payload_definition_map"
OVERLAY_REF = f"{CATALOG}#{MAP_UNIT}"
RESPONSE_SCHEMA = "Plans/ui_command_response.schema.json"
WIRING = "Plans/Wiring_Matrix.production.json"
EXCLUSIONS = "Plans/Wiring_Matrix.production.exclusions.json"
DECISION_LOG = "Plans/Decision_Log.md"
OVERLAY_HEADING = "UCC-049 through UCC-105 strict schema overlay and UCC-106 lineage exclusion"
UNIT_RANGE = ("UCC-049", "UCC-105")

# Pinned contract: changing any of these is a deliberate edit of this script and of UCC-230.
TYPE_VOCABULARY = (
    "id", "ref", "secret_ref", "string", "boolean", "integer", "sha256", "timestamp",
    "url", "path", "enum", "const", "list", "object", "contract",
)
CONSTRAINT_KEYS = ("min_length", "max_length", "pattern", "minimum", "maximum", "min_items", "max_items", "unique_items")
CONDITIONAL_KEYS = ("required_when", "forbidden_when")
COMMAND_KINDS = ("shell_view", "navigation_wrapper", "domain_action")
RESPONSE_KINDS = ("owner_operation", "local_projection")
OVERLAY_DISABLED_REASON_CODES = (
    "unsupported", "not_configured", "unauthorized", "unreachable", "degraded",
    "partial_capability", "blocked_state_required", "stale_projection", "permission_required",
)
PRIMITIVE_REFS = ("Primitive:RouteTarget", "Primitive:OpenSubject", "Primitive:ExecutionContext")
ALIAS_KINDS = ("compatibility_alias", "family_alias", "deprecated_alias", "alias")
NON_DEFINITION_DISPOSITIONS = ALIAS_KINDS + (
    "superseded_alias", "retired", "retired_non_alias", "source_lineage", "owned_outside_range",
)
ERROR_NARROWING = {
    "always": ["handler_unavailable", "internal_error", "invalid_args", "permission_denied"],
    "domain_action_or_stale_disabled": ["stale_projection"],
    "blocked_disabled_or_runtime_group": ["blocked_state_required"],
    "navigation_or_route_args": ["invalid_route"],
    "never": ["unknown_command"],
}
RUNTIME_GROUP = "UCC-089..UCC-095"
ROUTE_ARGS = ("route_target", "OpenSubject")

FIELD_KEYS = {"type", "required", "default", "values", "value", "item", "fields", "ref", "constraints",
              "required_when", "forbidden_when", "provenance", "source", "gap_note", "nullable", "discriminator_source"}
ITEM_KEYS = {"type", "values", "value", "item", "fields", "ref", "constraints", "discriminator_source"}
DEFINITION_KEYS = {"command_id", "ucc_units", "command_kind", "response_kind", "args", "owner_request", "result",
                   "error_codes", "disabled_reason_codes", "aliases", "identity_exemptions", "narrowing_gap_note",
                   "judgments", "owner_state_codes"}
# DL-341: a definition records each judgment it makes in `judgments`; a definitions block holds no YAML comment.
JUDGMENT_ENTRY_KEYS = {"key", "choice", "gap_note"}
JUDGMENT_FIXED_KEYS = ("command_kind", "response_kind", "disabled_reason_codes", "error_codes", "owner_request", "owner_result",
                       "aliases")
JUDGMENT_LIST_KEYS = ("disabled_reason_codes", "error_codes")
JUDGMENT_PATH_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:\[\])?(?:\.[A-Za-z_][A-Za-z0-9_]*(?:\[\])?)*$")
# DL-341 (P0c, lead proposal): a definition may tie each owner state it shows to the closed code
# owner_state_code_map gives it.
OWNER_STATE_CODE_KEYS = {"owner_state", "code"}
# The word JUDGMENT in any case (also JUDGEMENT, the plurals and inside snake_case compounds such as
# judgment_basis): a canon field that says it is a judgment hides one (DL-341).
JUDGMENT_WORD_RE = re.compile(r"(?<![A-Za-z])judge?ments?(?![A-Za-z])", re.I)
# Review and evidence material named inside a definitions block (DL-341, P0c): canon text stands on
# canon, so a definition never cites review rounds or findings, fix rounds, review files, the
# owner-answers folder or the evidence share. Only a unit fence's source_lineage cites evidence.
# This list catches known citation forms. Reviewers check for other references.
REVIEW_REFERENCE_RE = re.compile(
    r"(?i:(?P<amendment>\bamended\s+\d{4}-\d{2}-\d{2}"
    r"(?:,\s*review\s+r\d+|\s+\(r\d+\s+review)(?=\s*[,):;]))"
    r"|\breview(?:er)?s?[\s-]+r\d+\b"
    r"|\b(?:review|fix)[\s-]+round[\s-]*\d+\b"
    r"|\bround[\s-]*\d+[\s-]+(?:review|finding|fix)"
    r"|\br\d+[\s-]+(?:finding|review)"
    r"|\bfix[\s-]*r\d+\b"
    r"|\bfix[\s-]+round\b"
    r"|\br\d+-(?:opus|sol|astra|sonnet|fable)\b"
    r"|\bround[\s-]*\d+\s+S\d+\b"
    r"|\bS[1-6]\s+(?:finding|map\s+item|[CMUF]\d+)\b"
    r"|\b(?:Sol|Astra|Opus|Sonnet|Fable)\s+r\d+\b"
    r"|\bP0[a-c]\b|\bpm-mail\s+\d"
    r"|\bround[\s-]+(?:one|two|three|four|five|six|seven|eight|nine|ten)[\s-]+(?:review|finding|fix)\b"
    r"|(?<![\w.-])design\.md\s+\d"
    r"|defs-review|\bowner-answers\b|PuppetMaster-Evidence|closure-reaudit|Plans/ledgers/"
    r"|\bledgers/v\d+/|\bpldg-\d{8}-\d{3}\b"
    r"|\bR\d+-DECISIONS\b|-(?:BRIEF|REPORT|NOTE)\.md\b"
    r"|\bcanon\s+conflict\s+C\d+\b)"
    r"|\bDESIGN(?:\.md)?\s+(?:§\s*|section\s+)?\d")
REQUIRED_IDENTITY_WHEN = ("always", "domain_action", "mutating")
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
REQUIRED_DEFINITION_KEYS = {"command_id", "ucc_units", "command_kind", "response_kind", "args", "owner_request",
                            "result", "error_codes", "disabled_reason_codes", "aliases"}
BLOCK_KEYS = {"format", "owner_unit", "overlay", "definitions", "results"}

CONCRETE_RE = re.compile(r"cmd\.[a-z0-9_.]+")
UNIT_ID_RE = re.compile(r"UCC-(\d{3})")
NAMESPACE_RE = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*")
BACKTICK_RE = re.compile(r"`([^`]+)`")
DEFS_ROOT_KEY = "command_payload_definitions"
YAML_ESCAPE_RE = re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8}))")
# Every escaped line break YAML accepts in a double-quoted scalar: CRLF, LF, CR, NEL, LS and PS,
# with the next line's leading indentation (Sol r7).
YAML_ESCAPED_BREAK_RE = re.compile("\\\\(?:\r\n|[\r\n\x85\u2028\u2029])[ \t]*")


def _decode_escape(match: re.Match) -> str:
    code = int(next(g for g in match.groups() if g), 16)
    if code > 0x10FFFF or 0xD800 <= code <= 0xDFFF:
        return "\ufffd"  # not a code point: substitute and keep searching (never raise)
    return chr(code)


def _decoded_for_key_search(block: str) -> str:
    """The fence text with YAML's hex and unicode escapes and escaped line breaks decoded, so an
    escaped spelling of the root key can be found in YAML that cannot be parsed. Total over any
    text: an escape that names no code point becomes U+FFFD instead of raising."""
    text = YAML_ESCAPED_BREAK_RE.sub("", block)
    return YAML_ESCAPE_RE.sub(_decode_escape, text)
JSON_DEF_REF_RE = re.compile(r"^(Plans/[A-Za-z0-9_.\-/]+\.json)#/\$defs/([A-Za-z0-9_]+)$")
DOC_UNIT_REF_RE = re.compile(r"^(Plans/[A-Za-z0-9_.\-]+\.md)#([A-Z][A-Z0-9]*-\d+)$")
TYPED_REF_RE = re.compile(r"^(Plans/[A-Za-z0-9_.\-]+\.md)#([A-Z][A-Z0-9]*-\d+)/([A-Za-z][A-Za-z0-9_]*)$")
LOCAL_REF_RE = re.compile(r"^local:([A-Za-z][A-Za-z0-9_]*)$")
DL_RE = re.compile(r"^DL-\d+$")
AMENDED_PREFIX_RE = re.compile(r"^Amended \d{4}-\d{2}-\d{2} \([^)]*\):\s*")
COPULA_RE = re.compile(r"\s(?:is|are)\s|:\s")
MARKER_RE = re.compile(r"(alias|retire|lineage|superseded|deprecated)", re.I)
SUBJECT_TOKEN_RE = re.compile(r"(cmd\.[a-z0-9_.]*[a-z0-9_])((?:/[a-z0-9_]+)*)")
CONTINUATION_RE = re.compile(r"^(?:\s*,\s*(?:and\s+)?|\s+and\s+)([a-z][a-z0-9_]*)\b")

CODE_NAMES = {
    "C00": "C00_internal_error",
    "C01": "C01_overlay_codes",
    "C02": "C02_expected_set",
    "C03": "C03_placement",
    "C04": "C04_no_alias_defs",
    "C05": "C05_types",
    "C06": "C06_defaults",
    "C07": "C07_identity",
    "C08": "C08_envelope",
    "C09": "C09_narrowing",
    "C10": "C10_result",
    "C11": "C11_provenance",
    "C12": "C12_kind",
    "C13": "C13_owner_request",
    "C14": "C14_format",
}
WARNING_CODES = {"C13"}


class ParseError(Exception):
    """An input the check cannot do without is missing or unreadable (exit 2)."""


# --------------------------------------------------------------------------------------------
# Inputs


class Corpus:
    """Read-only view of the Plans tree: either a directory or an in-memory mapping (self-test)."""

    def __init__(self, plans_root: Path | None = None, files: dict[str, str] | None = None) -> None:
        self.plans_root = plans_root
        self.files = files
        self._json: dict[str, Any] = {}
        self._units: dict[str, dict[str, "Unit"]] = {}

    def text(self, rel: str) -> str | None:
        if not rel.startswith("Plans/") or ".." in rel.split("/"):
            return None
        if self.files is not None:
            return self.files.get(rel)
        assert self.plans_root is not None
        path = self.plans_root / rel[len("Plans/"):]
        if not path.is_file():
            return None
        return path.read_text(encoding="utf-8")

    def top_level_docs(self) -> list[str]:
        if self.files is not None:
            names = [rel for rel in self.files if re.fullmatch(r"Plans/[^/]+\.md", rel)]
        else:
            assert self.plans_root is not None
            names = [f"Plans/{p.name}" for p in self.plans_root.glob("*.md") if p.is_file()]
        return sorted(names)

    def json(self, rel: str) -> Any:
        if rel not in self._json:
            text = self.text(rel)
            if text is None:
                self._json[rel] = None
            else:
                try:
                    self._json[rel] = json.loads(text)
                except json.JSONDecodeError:
                    self._json[rel] = None
        return self._json[rel]

    def units(self, rel: str) -> dict[str, "Unit"]:
        if rel not in self._units:
            text = self.text(rel)
            self._units[rel] = parse_units(text, rel, strict=False)[0] if text is not None else {}
        return self._units[rel]


@dataclass
class Unit:
    data: dict[str, Any]
    path: str
    line: int
    start: int
    end: int


@dataclass
class Block:
    path: str
    line: int
    start: int
    text: str
    data: Any = None
    error: str | None = None


@dataclass
class Finding:
    code: str
    kind: str
    path: str
    command_id: str = ""
    unit: str = ""
    field: str = ""
    detail: str = ""

    def as_dict(self) -> dict[str, Any]:
        row = {
            "code": CODE_NAMES[self.code],
            "severity": "warning" if self.code in WARNING_CODES else "error",
            "kind": self.kind,
            "path": self.path,
        }
        for name in ("command_id", "unit", "field", "detail"):
            value = getattr(self, name)
            if value:
                row[name] = value
        return row

    def sort_key(self) -> tuple[str, ...]:
        return (self.code, self.path, self.command_id, self.unit, self.field, self.kind, self.detail)


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def add(self, code: str, kind: str, path: str, **kwargs: Any) -> None:
        self.findings.append(Finding(code, kind, path, **{k: ("" if v is None else str(v)) for k, v in kwargs.items()}))


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _root_key_by_tokens(block: str, root_key: str = DEFS_ROOT_KEY) -> tuple[bool, bool]:
    """(found, scanner_failed): whether a top-level mapping key spelled command_payload_definitions
    occurs before the YAML scanner stops, in any quoting, flow or explicit-key form."""
    depth, key_next, pending_anchor = 0, False, None
    anchors: dict[str, str] = {}
    try:
        for token in yaml.scan(block, Loader=yaml.SafeLoader):
            kind = type(token).__name__
            if kind in ("BlockMappingStartToken", "BlockSequenceStartToken", "FlowMappingStartToken", "FlowSequenceStartToken"):
                depth += 1
                pending_anchor = None
            elif kind in ("BlockEndToken", "FlowMappingEndToken", "FlowSequenceEndToken"):
                depth -= 1
            elif kind == "KeyToken":
                key_next = depth == 1
                continue
            elif kind == "AnchorToken":
                pending_anchor = token.value  # a node property: the key may still follow
                continue
            elif kind == "TagToken":
                continue  # a node property: the key may still follow
            elif kind == "AliasToken":
                if key_next and anchors.get(token.value) == root_key:
                    return True, False
            elif kind == "ScalarToken":
                if pending_anchor is not None:
                    anchors[pending_anchor] = token.value
                    pending_anchor = None
                if key_next and token.value == root_key:
                    return True, False
            key_next = False
    except Exception:  # noqa: BLE001 - the scanner stopped; report what it saw
        return False, True
    return False, False


def is_definitions_block(block: str, root_key: str = DEFS_ROOT_KEY) -> bool:
    """A yaml fence is a definitions block when its YAML root mapping has the key
    command_payload_definitions, in any spelling YAML allows (plain, quoted, indented, flow or
    explicit key), whatever its value. The composer decides for well-formed YAML, so the key text
    inside a scalar never counts; for YAML the composer rejects, a scanner pass finds a top-level
    key before the error, and only YAML the scanner cannot read falls back to the plain key at
    column zero. A detected block then gets the C14 shape and format checks."""
    try:
        nodes = list(yaml.compose_all(block, Loader=yaml.SafeLoader))
    except Exception:  # noqa: BLE001 - malformed YAML: fail closed (Sol r6)
        # YAML that cannot be composed is a definitions block when the scanner reads a top-level
        # root key before its error, or when the key text appears anywhere in the fence, escapes
        # decoded. The reader and scanner may stop before yielding any key (an unterminated or
        # badly escaped flow value, a NUL or other forbidden character), so text presence alone
        # suffices: a malformed fence that mentions the key gets C14 instead of a silent pass.
        found, _scanner_failed = _root_key_by_tokens(block, root_key)
        if found:
            return True
        try:
            return root_key in _decoded_for_key_search(block)
        except Exception:  # noqa: BLE001 - discovery never raises; fall back to the raw text
            return root_key in block
    for node in nodes:
        if isinstance(node, yaml.MappingNode) and _mapping_has_root_key(node, set(), root_key):
            return True
    return False


YAML_MERGE_TAG = "tag:yaml.org,2002:merge"


def _is_merge_key(key: Any) -> bool:
    """A real YAML merge key: the composer resolved it to the merge tag. A `<<` the author tagged
    as a string stays a literal key (Sol r9)."""
    return isinstance(key, yaml.ScalarNode) and key.tag == YAML_MERGE_TAG


def _mapping_has_root_key(node: yaml.MappingNode, seen: set[int], root_key: str = DEFS_ROOT_KEY) -> bool:
    """Whether a mapping node has the root key, literally or through YAML merge keys (`<<`), whose
    merged mappings and aliases are followed with cycle protection (Q5 Astra r1)."""
    if id(node) in seen:
        return False
    seen.add(id(node))
    for key, value in node.value:
        # The literal key counts whatever tag it carries, before any merge is followed (Sol r9).
        if isinstance(key, yaml.ScalarNode) and key.value == root_key:
            return True
        if _is_merge_key(key):
            targets = value.value if isinstance(value, yaml.SequenceNode) else [value]
            if any(isinstance(t, yaml.MappingNode) and _mapping_has_root_key(t, seen, root_key) for t in targets):
                return True
    return False


def _block_uses_merge(block: str) -> bool:
    """Whether a well-formed block uses a YAML merge key anywhere (cycle-safe walk)."""
    try:
        nodes = list(yaml.compose_all(block, Loader=yaml.SafeLoader))
    except Exception:  # noqa: BLE001 - malformed blocks are reported as YAML errors
        return False
    seen: set[int] = set()
    stack = [n for n in nodes if n is not None]
    while stack:
        node = stack.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if _is_merge_key(key):
                    return True
                stack.extend([key, value])
        elif isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)
    return False


def _has_key_anywhere(data: Any, wanted: str) -> bool:
    """Whether any mapping in parsed data has the key, whatever its YAML spelling (cycle-safe)."""
    seen: set[int] = set()
    stack = [data]
    while stack:
        item = stack.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        if isinstance(item, dict):
            if wanted in item:
                return True
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return False


def json_equal(a: Any, b: Any) -> bool:
    """Equality of JSON values by type: a boolean never equals a number, recursively."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(json_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(json_equal(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


def parse_units(text: str, rel: str, *, strict: bool) -> tuple[dict[str, Unit], list[str]]:
    """Parse PlanUnit fences exactly as pm-plan-index.py does; definitions blocks are not units."""
    units: dict[str, Unit] = {}
    errors: list[str] = []
    for match in PLAN_UNIT_FENCE_PATTERN.finditer(text):
        block = match.group(1)
        if is_definitions_block(block) or is_definitions_block(block, TYPED_ROOT_KEY) or "plan_unit_id:" not in block:
            continue
        line = line_of(text, match.start())
        try:
            data = yaml.load(block, Loader=UniqueKeySafeLoader)
        except Exception as exc:  # noqa: BLE001 - reported with its location
            message = f"{rel}:{line}: plan unit YAML error: {exc}"
            if strict:
                raise ParseError(message) from exc
            errors.append(message)
            continue
        if not isinstance(data, dict) or not data.get("plan_unit_id"):
            continue
        uid = str(data["plan_unit_id"])
        if uid in units:
            message = f"{rel}:{line}: duplicate plan_unit_id {uid}"
            if strict:
                raise ParseError(message)
            errors.append(message)
            continue
        units[uid] = Unit(data, rel, line, match.start(), match.end())
    return units, errors


def find_blocks(text: str, rel: str, root_key: str = DEFS_ROOT_KEY) -> list[Block]:
    blocks = []
    for match in PLAN_UNIT_FENCE_PATTERN.finditer(text):
        block = match.group(1)
        if not is_definitions_block(block, root_key):
            continue
        item = Block(rel, line_of(text, match.start()), match.start(), block)
        try:
            item.data = yaml.load(block, Loader=UniqueKeySafeLoader)
        except Exception as exc:  # noqa: BLE001 - becomes a C14 finding
            item.error = " ".join(str(exc).split())
        blocks.append(item)
    return blocks


def split_row(line: str) -> list[str]:
    """Split a markdown table row on pipes outside backticks."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells, current, in_code, i = [], [], False, 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            current.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
        i += 1
    cells.append("".join(current).strip())
    return cells


def unit_number(uid: str) -> int | None:
    match = UNIT_ID_RE.fullmatch(uid)
    return int(match.group(1)) if match else None


def in_range(uid: str, first: str, last: str) -> bool:
    n, a, b = unit_number(uid), unit_number(first), unit_number(last)
    return None not in (n, a, b) and a <= n <= b  # type: ignore[operator]


def normalize_space(value: str) -> str:
    return " ".join(value.split())


def field_text(value: Any) -> str:
    if isinstance(value, list):
        return "\n".join(str(item) for item in value)
    return "" if value is None else str(value)


# --------------------------------------------------------------------------------------------
# Overlay


@dataclass
class Overlay:
    error_codes: list[str]
    disabled_codes: list[str]
    payload_required: list[str]
    payload_optional: list[str]
    rows: dict[tuple[str, str], tuple[list[str], list[str]]]  # (first, last) -> (required, optional)


def parse_overlay(text: str) -> Overlay:
    lines = text.split("\n")
    start = next((i for i, line in enumerate(lines) if line.strip() == f"### {OVERLAY_HEADING}"), None)
    if start is None:
        raise ParseError(f"{CATALOG}: overlay section '### {OVERLAY_HEADING}' not found")
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"^#{1,3}\s", lines[j])), len(lines))
    section = lines[start + 1:end]
    bullets: dict[str, list[str]] = {}
    rows: dict[tuple[str, str], tuple[list[str], list[str]]] = {}
    for line in section:
        bullet = re.match(r"^- `([a-z_]+)`:(.*)$", line)
        if bullet:
            bullets[bullet.group(1)] = BACKTICK_RE.findall(bullet.group(2))
            continue
        if line.startswith("| `UCC-"):
            cells = split_row(line)
            ids = re.findall(r"UCC-\d{3}", cells[0]) if cells else []
            if not ids or len(cells) < 3:
                continue
            first, last = ids[0], ids[-1]
            required, optional = [], []
            # The identity list ends at the first ';' (a trailing clause such as UCC-089..UCC-095's
            # "pre-attempt blocked rows MUST NOT fabricate an `attempt_id`" is a rule, not a field).
            for token in BACKTICK_RE.findall(cells[2].split(";", 1)[0]):
                name = token.rstrip("?")
                if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                    continue
                (optional if token.endswith("?") else required).append(name)
            rows[(first, last)] = (required, optional)
    for name in ("error_codes", "disabled_reason_codes", "payload_required", "payload_optional"):
        if name not in bullets:
            raise ParseError(f"{CATALOG}: overlay bullet `{name}` not found")

    def clean(token: str) -> str:
        return token.rstrip("?").removesuffix("[]")

    return Overlay(
        error_codes=bullets["error_codes"],
        disabled_codes=bullets["disabled_reason_codes"],
        payload_required=[clean(t) for t in bullets["payload_required"]],
        payload_optional=[clean(t) for t in bullets["payload_optional"]],
        rows=rows,
    )


def catalog_command_kinds(text: str) -> dict[str, set[tuple[str, int]]]:
    """Command kinds the catalog states in tables that have a ``command_kind`` column."""
    kinds: dict[str, set[tuple[str, int]]] = defaultdict(set)
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*:?-{3,}", lines[i + 1]):
            header = [cell.strip().strip("`").strip() for cell in split_row(line)]
            j = i + 2
            if "command_kind" in header:
                index = header.index("command_kind")
                while j < len(lines) and lines[j].startswith("|"):
                    cells = split_row(lines[j])
                    if len(cells) > index:
                        ids = BACKTICK_RE.findall(cells[0])
                        kind = cells[index].strip().strip("`").strip()
                        if len(ids) == 1 and CONCRETE_RE.fullmatch(ids[0]) and kind in COMMAND_KINDS:
                            kinds[ids[0]].add((kind, j + 1))
                    j += 1
            else:
                while j < len(lines) and lines[j].startswith("|"):
                    j += 1
            i = j
            continue
        i += 1
    return kinds


def marked_tokens(entry: str) -> set[str]:
    """Concrete tokens a compatibility or stale note marks as alias, retired or lineage (subject rule)."""
    text = AMENDED_PREFIX_RE.sub("", normalize_space(entry))
    marked: set[str] = set()
    for clause in re.split(r";\s+|\.\s+", text):
        copula = COPULA_RE.search(clause)
        if not copula:
            continue
        subject, predicate = clause[:copula.start()], clause[copula.end():]
        if not MARKER_RE.search(predicate):
            continue
        for match in SUBJECT_TOKEN_RE.finditer(subject):
            token, slashes = match.group(1), match.group(2)
            prefix = token.rsplit(".", 1)[0] + "."
            marked.add(token)
            for part in [p for p in slashes.split("/") if p]:
                marked.add(prefix + part)
            rest = subject[match.end():]
            while True:
                more = CONTINUATION_RE.match(rest)
                if not more:
                    break
                marked.add(prefix + more.group(1))
                rest = rest[more.end():]
    return marked


# --------------------------------------------------------------------------------------------
# The check


@dataclass
class Context:
    corpus: Corpus
    report: Report
    overlay: Overlay
    catalog_units: dict[str, Unit]
    map: dict[str, Any]
    error_set: set[str]
    disabled_set: set[str]
    row_groups: dict[str, dict[str, Any]] = field(default_factory=dict)
    expected: set[str] = field(default_factory=set)
    primary: dict[str, str] = field(default_factory=dict)
    covering: dict[str, set[str]] = field(default_factory=dict)
    group_of: dict[str, str] = field(default_factory=dict)
    non_def: dict[str, dict[str, Any]] = field(default_factory=dict)
    contested: dict[str, dict[str, Any]] = field(default_factory=dict)
    owner_units: dict[str, str] = field(default_factory=dict)
    routes: list[dict[str, Any]] = field(default_factory=list)
    exceptions: dict[str, str] = field(default_factory=dict)
    common_optional: dict[str, dict[str, Any]] = field(default_factory=dict)
    envelope_required: set[str] = field(default_factory=set)
    exemptions: dict[tuple[str, str], str] = field(default_factory=dict)
    exemption_entries: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    identity_aliases: dict[str, dict[str, str]] = field(default_factory=dict)  # row group -> overlay name -> canon name
    mutating: dict[tuple[str, str], dict[str, set[str]]] = field(default_factory=dict)  # (row group, field) -> lists
    owner_state_codes: dict[str, str] = field(default_factory=dict)  # owner state -> closed code (owner_state_code_map)
    judgments: dict[str, int] = field(default_factory=dict)
    pre_attempt: tuple[str, set[str]] = ("attempt_id", set())
    excluded: set[str] = field(default_factory=set)
    wiring_requests: dict[str, set[str]] = field(default_factory=dict)
    catalog_kinds: dict[str, set[tuple[str, int]]] = field(default_factory=dict)
    gap_fields: dict[str, int] = field(default_factory=dict)
    external_commands: dict[str, dict[str, Any]] = field(default_factory=dict)
    typed_contracts: dict[str, dict[str, Any]] = field(default_factory=dict)


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def load_context(corpus: Corpus, report: Report) -> Context:
    catalog_text = corpus.text(CATALOG)
    if catalog_text is None:
        raise ParseError(f"{CATALOG}: missing")
    catalog_units, _ = parse_units(catalog_text, CATALOG, strict=True)
    corpus._units[CATALOG] = catalog_units
    map_unit = catalog_units.get(MAP_UNIT)
    if map_unit is None:
        raise ParseError(f"{CATALOG}: map unit {MAP_UNIT} not found")
    mapping = map_unit.data.get(MAP_KEY)
    if not isinstance(mapping, dict):
        raise ParseError(f"{CATALOG}: {MAP_UNIT} has no `{MAP_KEY}` mapping")
    overlay = parse_overlay(catalog_text)
    schema = corpus.json(RESPONSE_SCHEMA)
    try:
        enum = schema["$defs"]["UICommandError"]["properties"]["code"]["enum"]
    except (TypeError, KeyError) as exc:
        raise ParseError(f"{RESPONSE_SCHEMA}: $defs.UICommandError.properties.code.enum unavailable") from exc
    wiring = corpus.json(WIRING)
    if not isinstance(wiring, dict) or not isinstance(wiring.get("entries"), dict):
        raise ParseError(f"{WIRING}: missing or has no entries object")
    exclusions = corpus.json(EXCLUSIONS)
    if not isinstance(exclusions, dict) or not isinstance(exclusions.get("excluded_tokens"), list):
        raise ParseError(f"{EXCLUSIONS}: missing or has no excluded_tokens list")

    ctx = Context(
        corpus=corpus,
        report=report,
        overlay=overlay,
        catalog_units=catalog_units,
        map=mapping,
        error_set=set(overlay.error_codes),
        disabled_set=set(overlay.disabled_codes),
    )
    ctx.excluded = {str(t) for t in exclusions["excluded_tokens"]}
    for row in wiring["entries"].values():
        if isinstance(row, dict) and isinstance(row.get("ui_command_id"), str):
            refs = ctx.wiring_requests.setdefault(row["ui_command_id"], set())
            if isinstance(row.get("request_schema_ref"), str):
                refs.add(row["request_schema_ref"])
    ctx.catalog_kinds = catalog_command_kinds(catalog_text)

    # C01: the overlay's closed sets.
    if set(overlay.error_codes) != set(enum) or len(overlay.error_codes) != len(set(overlay.error_codes)):
        report.add("C01", "overlay_error_set_differs_from_UICommandError_code", CATALOG,
                   detail=f"overlay={sorted(overlay.error_codes)} schema={sorted(enum)}")
    if set(overlay.disabled_codes) != set(OVERLAY_DISABLED_REASON_CODES) or len(overlay.disabled_codes) != len(OVERLAY_DISABLED_REASON_CODES):
        report.add("C01", "overlay_disabled_set_differs_from_nine_codes", CATALOG,
                   detail=f"overlay={sorted(overlay.disabled_codes)}")
    return ctx


def evidence_found(ctx: Context, evidence: dict[str, Any], *, outside_map: bool = False) -> bool:
    """Whether an evidence quote occurs in canon: in the named field of the named unit when a unit
    is given (canonical_text by default), else anywhere in the named doc; whitespace-normalized.
    With outside_map (the DL-341 evidence rules), UCC-230 never counts as its own evidence: a unit
    citation may not name it, and a doc-wide search of the catalog skips its fence, where every
    quote the map records is written."""
    doc, quote = str(evidence["doc"]), normalize_space(str(evidence["quote"]))
    if evidence.get("unit"):
        if outside_map and doc == CATALOG and str(evidence["unit"]) == MAP_UNIT:
            return False
        unit = ctx.corpus.units(doc).get(str(evidence["unit"]))
        haystack = field_text(unit.data.get(str(evidence.get("field", "canonical_text")))) if unit else None
    else:
        haystack = ctx.corpus.text(doc)
        map_unit = ctx.catalog_units.get(MAP_UNIT)
        if outside_map and haystack is not None and doc == CATALOG and map_unit is not None:
            haystack = haystack[:map_unit.start] + haystack[map_unit.end:]
    return haystack is not None and quote in normalize_space(haystack)


def evidence_usable(evidence: Any) -> bool:
    return isinstance(evidence, dict) and bool(evidence.get("doc")) and bool(evidence.get("quote"))


def check_mutating_entry(ctx: Context, gid: str, entry: dict[str, Any]) -> bool:
    """A required identity with when: mutating (DL-341) lists, with canon evidence naming each
    command, the commands that mutate the state (they must carry the field) and the domain_action
    commands of the row group that do not (they need not). Both lists are required keys; the
    not_mutating list may be empty only when no domain_action of the group leaves the state alone."""
    rep = ctx.report
    lists: dict[str, set[str]] = {"commands": set(), "not_mutating": set()}
    ok = isinstance(entry.get("commands"), list) and bool(entry["commands"]) and isinstance(entry.get("not_mutating"), list)
    if not ok:
        return False
    field_name = str(entry.get("field"))
    for key in ("commands", "not_mutating"):
        for item in entry.get(key) or []:
            if not isinstance(item, dict) or not isinstance(item.get("command_id"), str) or not evidence_usable(item.get("evidence")):
                rep.add("C07", "map_mutating_entry_malformed", CATALOG, unit=MAP_UNIT, field=field_name,
                        detail=f"{gid} {key}: {json.dumps(item, sort_keys=True, default=str)}")
                continue
            cmd = item["command_id"]
            if cmd in lists["commands"] or cmd in lists["not_mutating"]:
                rep.add("C07", "map_mutating_command_listed_twice", CATALOG, unit=MAP_UNIT, command_id=cmd, field=field_name, detail=gid)
            lists[key].add(cmd)
            evidence = item["evidence"]
            if not evidence_found(ctx, evidence, outside_map=True):
                rep.add("C07", "map_mutating_evidence_not_found", CATALOG, unit=MAP_UNIT, command_id=cmd, field=field_name,
                        detail=f"{evidence.get('doc')} {evidence.get('unit', '')} {evidence.get('field', '')}".strip())
            elif not re.search(r"(?<![A-Za-z0-9_.])" + re.escape(cmd) + r"(?![A-Za-z0-9_])", normalize_space(str(evidence["quote"]))):
                rep.add("C07", "map_mutating_evidence_does_not_name_command", CATALOG, unit=MAP_UNIT, command_id=cmd, field=field_name)
    ctx.mutating[(gid, field_name)] = {"mutating": lists["commands"], "not_mutating": lists["not_mutating"]}
    return True


def check_map(ctx: Context) -> None:
    rep, mp = ctx.report, ctx.map
    if mp.get("format") != FORMAT:
        rep.add("C14", "map_format", CATALOG, unit=MAP_UNIT, detail=str(mp.get("format")))
    if list(as_list(mp.get("type_vocabulary"))) != list(TYPE_VOCABULARY):
        rep.add("C05", "map_type_vocabulary_differs", CATALOG, unit=MAP_UNIT)
    if sorted(as_list(mp.get("literal_default_forbidden_types"))) != sorted(LITERAL_DEFAULT_FORBIDDEN_TYPES):
        rep.add("C05", "map_literal_default_rule_differs", CATALOG, unit=MAP_UNIT)
    if sorted(as_list(mp.get("constraint_keys"))) != sorted(CONSTRAINT_KEYS):
        rep.add("C05", "map_constraint_keys_differ", CATALOG, unit=MAP_UNIT)
    if sorted(as_list(mp.get("conditional_keys"))) != sorted(CONDITIONAL_KEYS):
        rep.add("C05", "map_conditional_keys_differ", CATALOG, unit=MAP_UNIT)
    narrowing = mp.get("error_narrowing")
    if not isinstance(narrowing, dict) or {k: sorted(as_list(v)) for k, v in narrowing.items()} != ERROR_NARROWING:
        rep.add("C09", "map_error_narrowing_differs", CATALOG, unit=MAP_UNIT)

    # Envelope (C08 map side).
    envelope = mp.get("envelope") if isinstance(mp.get("envelope"), dict) else {}
    ctx.envelope_required = {str(x) for x in as_list(envelope.get("required_not_restated"))}
    overlay_required = set(ctx.overlay.payload_required) - {"row_specific_identity"}
    if ctx.envelope_required != overlay_required:
        rep.add("C08", "map_envelope_required_differs_from_overlay", CATALOG, unit=MAP_UNIT,
                detail=f"map={sorted(ctx.envelope_required)} overlay={sorted(overlay_required)}")
    common = envelope.get("common_optional")
    ctx.common_optional = {str(k): v for k, v in common.items()} if isinstance(common, dict) else {}
    if set(ctx.common_optional) != set(ctx.overlay.payload_optional):
        rep.add("C08", "map_common_optional_differs_from_overlay", CATALOG, unit=MAP_UNIT,
                detail=f"map_only={sorted(set(ctx.common_optional) - set(ctx.overlay.payload_optional))} "
                       f"overlay_only={sorted(set(ctx.overlay.payload_optional) - set(ctx.common_optional))}")
    for name, spec in sorted(ctx.common_optional.items()):
        if not isinstance(spec, dict) or spec.get("type") not in TYPE_VOCABULARY:
            rep.add("C08", "map_common_optional_type_invalid", CATALOG, unit=MAP_UNIT, field=name)

    # Row groups (C07 map side) against the overlay identity table.
    groups = as_list(mp.get("row_groups"))
    map_ranges = {}
    for group in groups:
        if not isinstance(group, dict):
            rep.add("C07", "map_row_group_malformed", CATALOG, unit=MAP_UNIT)
            continue
        first, last = str(group.get("first")), str(group.get("last"))
        gid = str(group.get("id"))
        if gid != f"{first}..{last}":
            rep.add("C07", "map_row_group_id_mismatch", CATALOG, unit=MAP_UNIT, detail=gid)
        required = []
        for entry in as_list(group.get("required_identity")):
            if not isinstance(entry, dict) or entry.get("when") not in REQUIRED_IDENTITY_WHEN:
                rep.add("C07", "map_required_identity_malformed", CATALOG, unit=MAP_UNIT, detail=gid)
                continue
            if entry.get("when") == "mutating" and not check_mutating_entry(ctx, gid, entry):
                rep.add("C07", "map_required_identity_malformed", CATALOG, unit=MAP_UNIT,
                        detail=f"{gid}: when mutating needs a non-empty commands list and a not_mutating list")
                continue
            required.append(entry)
        group = dict(group)
        group["required_identity"] = required
        ctx.row_groups[gid] = group
        map_ranges[(first, last)] = gid
    overlay_ranges = {key: value for key, value in ctx.overlay.rows.items() if in_range(key[0], *UNIT_RANGE) and in_range(key[1], *UNIT_RANGE)}
    if set(map_ranges) != set(overlay_ranges):
        rep.add("C07", "map_row_groups_differ_from_overlay_rows", CATALOG, unit=MAP_UNIT,
                detail=f"map={sorted(map_ranges)} overlay={sorted(overlay_ranges)}")
    for key, gid in sorted(map_ranges.items()):
        if key not in overlay_ranges:
            continue
        o_required, o_optional = overlay_ranges[key]
        group = ctx.row_groups[gid]
        m_required = sorted(str(e.get("field")) for e in group["required_identity"])
        m_optional = sorted(str(x) for x in as_list(group.get("optional_identity")))
        if m_required != sorted(o_required) or m_optional != sorted(o_optional):
            rep.add("C07", "map_row_group_identity_differs_from_overlay_cell", CATALOG, unit=MAP_UNIT,
                    detail=f"{gid}: map required={m_required} optional={m_optional}; overlay required={sorted(o_required)} optional={sorted(o_optional)}")
    all_numbers = []
    for (first, last) in map_ranges:
        a, b = unit_number(first), unit_number(last)
        if a is None or b is None:
            continue
        all_numbers.extend(range(a, b + 1))
    expected_numbers = list(range(unit_number(UNIT_RANGE[0]) or 0, (unit_number(UNIT_RANGE[1]) or 0) + 1))
    if sorted(all_numbers) != expected_numbers:
        rep.add("C07", "map_row_groups_do_not_partition_range", CATALOG, unit=MAP_UNIT)

    pre = mp.get("pre_attempt_admissible") if isinstance(mp.get("pre_attempt_admissible"), dict) else {}
    ctx.pre_attempt = (str(pre.get("field", "attempt_id")), {str(c) for c in as_list(pre.get("commands"))})

    # Owners (C03 map side).
    owners = mp.get("owners") if isinstance(mp.get("owners"), dict) else {}
    units = owners.get("units") if isinstance(owners.get("units"), dict) else {}
    ctx.owner_units = {str(k): str(v) for k, v in units.items()}
    for uid, doc in sorted(ctx.owner_units.items()):
        if not re.fullmatch(r"Plans/[^/]+\.md", doc):
            rep.add("C03", "map_owner_doc_invalid", CATALOG, unit=uid, detail=doc)
    for route in as_list(owners.get("routes")):
        # A route names its namespace without the literal "cmd." prefix (the catalog's wiring gate reads every
        # cmd.* token in the catalog as a command id); it matches ids that start with "cmd.<namespace>.".
        if (not isinstance(route, dict) or str(route.get("unit")) not in ctx.owner_units
                or str(route.get("row_group")) not in ctx.row_groups
                or not NAMESPACE_RE.fullmatch(str(route.get("namespace", "")))):
            rep.add("C03", "map_route_invalid", CATALOG, unit=MAP_UNIT, detail=json.dumps(route, sort_keys=True))
            continue
        ctx.routes.append({"row_group": str(route["row_group"]), "prefix": f"cmd.{route['namespace']}.", "unit": str(route["unit"])})
    for entry in as_list(owners.get("exceptions")):
        if not isinstance(entry, dict) or str(entry.get("unit")) not in ctx.owner_units or not entry.get("command_id"):
            rep.add("C03", "map_exception_invalid", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        ctx.exceptions[str(entry["command_id"])] = str(entry["unit"])

    # DL-471: only this closed list extends command coverage beyond the range's tokens.
    for entry in as_list(mp.get("outside_range_commands")):
        if (not isinstance(entry, dict) or not CONCRETE_RE.fullmatch(str(entry.get("command_id", "")))
                or entry.get("owner_unit") not in ctx.owner_units
                or entry.get("catalog_unit") not in ctx.catalog_units
                or entry.get("row_group") not in ctx.row_groups
                or not evidence_usable(entry.get("evidence"))):
            rep.add("C03", "map_external_command_malformed", CATALOG, unit=MAP_UNIT)
            continue
        cmd = entry["command_id"]
        if cmd in ctx.external_commands:
            rep.add("C03", "map_external_command_duplicate", CATALOG, unit=MAP_UNIT, command_id=cmd)
        ctx.external_commands[cmd] = entry
        registration = ctx.catalog_units[entry["catalog_unit"]]
        if (cmd not in as_list(registration.data.get("preserved_exact_tokens"))
                or entry["evidence"].get("doc") != CATALOG
                or entry["evidence"].get("unit") != entry["catalog_unit"]
                or cmd not in str(entry["evidence"].get("quote"))
                or not evidence_found(ctx, entry["evidence"], outside_map=True)):
            rep.add("C03", "map_external_registration_not_found", CATALOG,
                    unit=MAP_UNIT, command_id=cmd)
    unresolved_seen: set[str] = set()
    for entry in as_list(mp.get("unresolved_tokens")):
        if (not isinstance(entry, dict) or not CONCRETE_RE.fullmatch(str(entry.get("token", "")))
                or not entry.get("question_id") or not entry.get("judgment") or not entry.get("alternative")
                or not evidence_usable(entry.get("evidence"))
                or not evidence_found(ctx, entry["evidence"], outside_map=True)):
            rep.add("C04", "map_unresolved_token_malformed", CATALOG, unit=MAP_UNIT)
            continue
        token = entry["token"]
        if token in unresolved_seen or token in ctx.external_commands:
            rep.add("C04", "map_unresolved_token_duplicate_or_routed", CATALOG, unit=MAP_UNIT, command_id=token)
        unresolved_seen.add(token)

    # Exemptions, contested, owner-state map.
    for entry in as_list(mp.get("identity_exemptions")):
        if not isinstance(entry, dict) or not DL_RE.match(str(entry.get("decision", ""))) or not entry.get("command_id") or not entry.get("field"):
            rep.add("C07", "map_identity_exemption_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        # A conditional exemption (DL-341) keeps the field, required only on the branches other than
        # exempt_branch of branch_field: condition required_when, branch_field and exempt_branch.
        conditional_keys = {"condition", "branch_field", "exempt_branch"}
        if conditional_keys & set(entry) and (entry.get("condition") != "required_when"
                                              or not IDENTIFIER_RE.match(str(entry.get("branch_field", "")))
                                              or not isinstance(entry.get("exempt_branch"), str) or not entry["exempt_branch"].strip()):
            rep.add("C07", "map_identity_exemption_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        decision = str(entry["decision"])
        if decision not in ctx.corpus.units(DECISION_LOG):
            rep.add("C07", "map_identity_exemption_decision_missing", CATALOG, unit=MAP_UNIT,
                    command_id=entry["command_id"], detail=decision)
        ctx.exemptions[(str(entry["command_id"]), str(entry["field"]))] = decision
        ctx.exemption_entries[(str(entry["command_id"]), str(entry["field"]))] = entry
    # Identity aliases (DL-341): a canon name that stands for an overlay identity name in one row group.
    seen_aliases: set[tuple[str, str]] = set()
    for entry in as_list(mp.get("identity_aliases")):
        if (not isinstance(entry, dict) or str(entry.get("row_group")) not in ctx.row_groups
                or not IDENTIFIER_RE.match(str(entry.get("overlay_name", ""))) or not IDENTIFIER_RE.match(str(entry.get("canon_name", "")))
                or entry.get("overlay_name") == entry.get("canon_name") or not DL_RE.match(str(entry.get("decision", "")))
                or not evidence_usable(entry.get("evidence"))):
            rep.add("C07", "map_identity_alias_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True, default=str))
            continue
        gid, overlay_name, canon_name = str(entry["row_group"]), str(entry["overlay_name"]), str(entry["canon_name"])
        group = ctx.row_groups[gid]
        identity = {str(e.get("field")) for e in group["required_identity"]} | {str(x) for x in as_list(group.get("optional_identity"))}
        if overlay_name not in identity:
            rep.add("C07", "map_identity_alias_overlay_name_not_in_row_group", CATALOG, unit=MAP_UNIT, field=overlay_name, detail=gid)
            continue
        if canon_name in identity or canon_name in ctx.common_optional or canon_name in ctx.envelope_required:
            rep.add("C07", "map_identity_alias_canon_name_already_named", CATALOG, unit=MAP_UNIT, field=canon_name, detail=gid)
            continue
        if (gid, overlay_name) in seen_aliases or canon_name in ctx.identity_aliases.get(gid, {}).values():
            rep.add("C07", "map_identity_alias_duplicate", CATALOG, unit=MAP_UNIT, field=overlay_name, detail=gid)
            continue
        seen_aliases.add((gid, overlay_name))
        if str(entry["decision"]) not in ctx.corpus.units(DECISION_LOG):
            rep.add("C07", "map_identity_alias_decision_missing", CATALOG, unit=MAP_UNIT, field=overlay_name, detail=str(entry["decision"]))
        evidence = entry["evidence"]
        if not evidence_found(ctx, evidence, outside_map=True):
            rep.add("C07", "map_identity_alias_evidence_not_found", CATALOG, unit=MAP_UNIT, field=canon_name,
                    detail=f"{evidence.get('doc')} {evidence.get('unit', '')} {evidence.get('field', '')}".strip())
            continue
        if not re.search(r"(?<![A-Za-z0-9_])" + re.escape(canon_name) + r"(?![A-Za-z0-9_])", str(evidence["quote"])):
            rep.add("C07", "map_identity_alias_evidence_does_not_name_canon_name", CATALOG, unit=MAP_UNIT, field=canon_name, detail=gid)
            continue
        ctx.identity_aliases.setdefault(gid, {})[overlay_name] = canon_name
    for entry in as_list(mp.get("contested")):
        if not isinstance(entry, dict) or not entry.get("command_id") or not entry.get("question_id") or not entry.get("reason"):
            rep.add("C02", "map_contested_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        ctx.contested[str(entry["command_id"])] = entry
    for entry in as_list(mp.get("owner_state_code_map")):
        if not isinstance(entry, dict) or str(entry.get("maps_to")) not in ctx.disabled_set or not entry.get("owner_state"):
            rep.add("C09", "map_owner_state_code_invalid", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        # A definition's owner_state_codes (DL-341) look an owner state up here, so each is mapped once.
        state = str(entry["owner_state"])
        if state in ctx.owner_state_codes:
            rep.add("C09", "map_owner_state_duplicate", CATALOG, unit=MAP_UNIT, detail=state)
            continue
        ctx.owner_state_codes[state] = str(entry["maps_to"])


def compute_expected(ctx: Context) -> None:
    rep, mp = ctx.report, ctx.map
    token_units: dict[str, set[str]] = defaultdict(set)
    marked: dict[str, set[str]] = defaultdict(set)
    first_n, last_n = unit_number(UNIT_RANGE[0]), unit_number(UNIT_RANGE[1])
    for n in range(first_n or 0, (last_n or 0) + 1):
        uid = f"UCC-{n:03d}"
        unit = ctx.catalog_units.get(uid)
        if unit is None:
            rep.add("C02", "range_unit_missing", CATALOG, unit=uid)
            continue
        for token in as_list(unit.data.get("preserved_exact_tokens")):
            if isinstance(token, str) and CONCRETE_RE.fullmatch(token):
                token_units[token].add(uid)
        for key in ("compatibility_only_notes", "stale_retired_dispositions"):
            for entry in as_list(unit.data.get(key)):
                for token in marked_tokens(str(entry)):
                    marked[token].add(f"{uid}.{key}")

    # Non-definition tokens and their canon evidence (C04 map side).
    for entry in as_list(mp.get("non_definition_tokens")):
        if not isinstance(entry, dict) or not entry.get("token"):
            rep.add("C04", "map_non_definition_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        token = str(entry["token"])
        if token in ctx.non_def:
            rep.add("C04", "map_non_definition_duplicate", CATALOG, unit=MAP_UNIT, command_id=token)
        ctx.non_def[token] = entry
        if entry.get("disposition") not in NON_DEFINITION_DISPOSITIONS:
            rep.add("C04", "map_non_definition_disposition_invalid", CATALOG, unit=MAP_UNIT, command_id=token,
                    detail=str(entry.get("disposition")))
        evidence = entry.get("evidence")
        if not isinstance(evidence, dict) or not evidence.get("doc") or not evidence.get("quote"):
            rep.add("C04", "map_non_definition_evidence_missing", CATALOG, unit=MAP_UNIT, command_id=token)
            continue
        if not evidence_found(ctx, evidence, outside_map=True):
            rep.add("C04", "map_non_definition_evidence_not_found", CATALOG, unit=MAP_UNIT, command_id=token,
                    detail=f"{evidence['doc']} {evidence.get('unit', '')} {evidence.get('field', '')}".strip())

    prose_adds: dict[str, set[str]] = defaultdict(set)
    prose_covers: dict[str, set[str]] = defaultdict(set)
    catalog_text = ctx.corpus.text(CATALOG) or ""
    for entry in as_list(mp.get("prose_unit_resolution")):
        if not isinstance(entry, dict) or not in_range(str(entry.get("unit")), *UNIT_RANGE):
            rep.add("C02", "map_prose_entry_malformed", CATALOG, unit=MAP_UNIT, detail=json.dumps(entry, sort_keys=True))
            continue
        uid = str(entry["unit"])
        for cmd in as_list(entry.get("adds")):
            if not re.search(r"(?<![a-z0-9_.])" + re.escape(str(cmd)) + r"(?![a-z0-9_])", catalog_text):
                rep.add("C02", "map_prose_add_not_in_catalog", CATALOG, unit=uid, command_id=cmd)
            prose_adds[str(cmd)].add(uid)
        for cmd in as_list(entry.get("covers")):
            prose_covers[str(cmd)].add(uid)

    candidates = set(token_units) | set(prose_adds)
    ctx.expected = {c for c in candidates if c not in ctx.non_def}
    for cmd in sorted(ctx.expected):
        units = token_units.get(cmd) or prose_adds[cmd]
        ctx.primary[cmd] = min(units, key=lambda u: unit_number(u) or 0)
        ctx.covering[cmd] = set(token_units.get(cmd, set())) | prose_adds.get(cmd, set()) | prose_covers.get(cmd, set())
        for gid, group in ctx.row_groups.items():
            if in_range(ctx.primary[cmd], str(group.get("first")), str(group.get("last"))):
                ctx.group_of[cmd] = gid
    for cmd in sorted(prose_covers):
        if cmd not in ctx.expected:
            rep.add("C02", "map_prose_cover_not_expected", CATALOG, unit=MAP_UNIT, command_id=cmd)
    for cmd, entry in sorted(ctx.external_commands.items()):
        if cmd in ctx.expected or cmd in ctx.non_def or cmd in ctx.excluded:
            rep.add("C02", "map_external_command_already_scoped_or_excluded", CATALOG, unit=MAP_UNIT, command_id=cmd)
            continue
        ctx.expected.add(cmd)
        ctx.primary[cmd] = entry["catalog_unit"]
        ctx.covering[cmd] = {entry["catalog_unit"]}
        ctx.group_of[cmd] = entry["row_group"]
    for cmd in sorted(set(marked) & candidates):
        if cmd not in ctx.non_def:
            rep.add("C04", "marked_token_not_in_non_definition_tokens", CATALOG, unit=MAP_UNIT, command_id=cmd,
                    detail=",".join(sorted(marked[cmd])))
    for cmd in sorted(ctx.expected & ctx.excluded):
        rep.add("C04", "excluded_production_token_expected", CATALOG, unit=MAP_UNIT, command_id=cmd)
    for cmd in sorted(ctx.contested):
        if cmd not in ctx.expected:
            rep.add("C02", "map_contested_not_expected", CATALOG, unit=MAP_UNIT, command_id=cmd)
    for (cmd, _field) in sorted(ctx.exemptions):
        if cmd not in ctx.expected:
            rep.add("C07", "map_identity_exemption_not_expected", CATALOG, unit=MAP_UNIT, command_id=cmd)
    for cmd in sorted(ctx.pre_attempt[1]):
        if cmd not in ctx.expected:
            rep.add("C07", "map_pre_attempt_command_not_expected", CATALOG, unit=MAP_UNIT, command_id=cmd)
    for (gid, field_name), lists in sorted(ctx.mutating.items()):
        for cmd in sorted(lists["mutating"] | lists["not_mutating"]):
            if cmd not in ctx.expected or ctx.group_of.get(cmd) != gid:
                rep.add("C07", "map_mutating_command_not_in_row_group", CATALOG, unit=MAP_UNIT, command_id=cmd, field=field_name, detail=gid)
    for cmd in sorted(ctx.expected):
        if route_for(ctx, cmd) is None:
            rep.add("C03", "map_unrouted_command", CATALOG, unit=MAP_UNIT, command_id=cmd)
        kinds = {k for k, _ in ctx.catalog_kinds.get(cmd, set())}
        if len(kinds) > 1:
            rep.add("C12", "catalog_states_conflicting_kinds", CATALOG, command_id=cmd, detail=",".join(sorted(kinds)))


def route_for(ctx: Context, cmd: str) -> str | None:
    if cmd in ctx.external_commands:
        return ctx.external_commands[cmd]["owner_unit"]
    if cmd in ctx.exceptions:
        return ctx.exceptions[cmd]
    group = ctx.group_of.get(cmd)
    best: tuple[int, str] | None = None
    for route in ctx.routes:
        if route["row_group"] == group and cmd.startswith(route["prefix"]):
            candidate = (len(route["prefix"]), route["unit"])
            if best is None or candidate[0] > best[0]:
                best = candidate
    return best[1] if best else None


# ---- field specs


def resolve_ref(ctx: Context, ref: Any, results: dict[str, Any], *, owner_boundary: bool = False) -> bool:
    if not isinstance(ref, str):
        return False
    if ref in PRIMITIVE_REFS:
        return True
    local = LOCAL_REF_RE.match(ref)
    if local:
        return local.group(1) in results
    json_ref = JSON_DEF_REF_RE.match(ref)
    if json_ref:
        document = ctx.corpus.json(json_ref.group(1))
        return isinstance(document, dict) and isinstance(document.get("$defs"), dict) and json_ref.group(2) in document["$defs"]
    doc_ref = TYPED_REF_RE.fullmatch(ref)
    if doc_ref:
        contract = ctx.typed_contracts.get(ref)
        # Scalar owner carriers cannot declare the source required by an external union.
        return contract is not None and not (owner_boundary and contract.get("discriminator_source") == "external")
    return False


CONSTRAINT_NUMBER_KEYS = ("minimum", "maximum")
CONSTRAINT_COUNT_KEYS = ("min_length", "max_length", "min_items", "max_items")
# Which side each bound constrains: a local value may move a "high" bound only down and a "low"
# bound only up (DESIGN 4.3 narrowing); any other move widens the inherited constraint.
BOUND_DIRECTIONS = {
    "minimum": "low", "min_length": "low", "min_items": "low",
    "maximum": "high", "max_length": "high", "max_items": "high",
}


def constraint_value_ok(key: str, value: Any) -> bool:
    """A constraint value is well-formed enough to apply: numeric bounds are finite numbers,
    lengths and counts are non-negative integers, booleans are booleans, and a pattern compiles."""
    if key in CONSTRAINT_NUMBER_KEYS:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        # An int is always finite (and may exceed float range, which math.isfinite cannot take);
        # a float bound must be finite: NaN and infinity are never usable bounds.
        return not isinstance(value, float) or math.isfinite(value)
    if key in CONSTRAINT_COUNT_KEYS:
        return isinstance(value, int) and not isinstance(value, bool) and value >= 0
    if key == "unique_items":
        return isinstance(value, bool)
    if key == "pattern":
        if not isinstance(value, str):
            return False
        try:
            re.compile(value)
        except Exception:  # noqa: BLE001 - re.error, OverflowError, RecursionError, MemoryError, ...
            return False
        return True
    return True


# Literal defaults of these types are refused outright (DL-333 coordinator resolution 11): the
# owners (webfetch for URLs, FileSafe for paths, RFC 3339 consumers for timestamps) validate their
# syntax at run time, and no definition may carry one until an owner that needs it adds its
# validation here. Failing closed means no invalid literal can pass.
LITERAL_DEFAULT_FORBIDDEN_TYPES = ("timestamp", "url", "path")


def forbidden_literal_type(spec: dict[str, Any], value: Any) -> str | None:
    """The forbidden type a literal default would carry, looking through list items and object
    children the literal supplies; None when it carries none."""
    kind = spec.get("type") if isinstance(spec, dict) else None
    if kind in LITERAL_DEFAULT_FORBIDDEN_TYPES:
        return kind
    if kind == "list" and isinstance(value, list) and isinstance(spec.get("item"), dict):
        for item in value:
            found = forbidden_literal_type(spec["item"], item)
            if found:
                return found
    if kind == "object" and isinstance(value, dict) and isinstance(spec.get("fields"), dict):
        for child, child_value in value.items():
            if isinstance(spec["fields"].get(child), dict):
                found = forbidden_literal_type(spec["fields"][child], child_value)
                if found:
                    return found
    return None


def merged_constraints(spec: dict[str, Any], inherited: dict[str, Any] | None) -> dict[str, Any]:
    """Inherited and local constraints applied conjunctively (DESIGN 4.3: a local constraint may
    narrow an inherited common-field constraint but never widen or replace it): the effective
    maximum is the smaller bound, the effective minimum the larger one, and the same for lengths
    and counts; every applicable pattern must match; uniqueness demanded by either binds.
    Malformed values are dropped here (C05 reports them), so no invalid bound is ever applied."""
    base: dict[str, Any] = inherited.get("constraints") if isinstance(inherited, dict) and isinstance(inherited.get("constraints"), dict) else {}
    local: dict[str, Any] = spec.get("constraints") if isinstance(spec.get("constraints"), dict) else {}
    merged: dict[str, Any] = {}
    for key in set(base) | set(local):
        inh, loc = base.get(key), local.get(key)
        if key in BOUND_DIRECTIONS:
            valid = [v for v in (inh, loc) if constraint_value_ok(key, v)]
            if valid:
                merged[key] = min(valid) if BOUND_DIRECTIONS[key] == "high" else max(valid)
        elif key == "unique_items":
            merged[key] = inh is True or loc is True
        elif key == "pattern":
            patterns = [p for p in (inh, loc) if isinstance(p, str)]
            if patterns:
                merged[key] = patterns if len(patterns) > 1 else patterns[0]
        else:
            merged[key] = loc if loc is not None else inh
    return merged


def constraint_widening(spec: dict[str, Any], inherited: dict[str, Any]) -> list[str]:
    """Local bounds looser than the inherited ones: DESIGN 4.3 permits narrowing a common
    optional field's constraints only, so a wider bound is itself a finding."""
    local: dict[str, Any] = spec.get("constraints") if isinstance(spec.get("constraints"), dict) else {}
    base: dict[str, Any] = inherited.get("constraints") if isinstance(inherited.get("constraints"), dict) else {}
    widened = []
    for key, direction in sorted(BOUND_DIRECTIONS.items()):
        if key not in local or key not in base:
            continue
        loc, inh = local[key], base[key]
        if not (constraint_value_ok(key, loc) and constraint_value_ok(key, inh)):
            continue  # invalid values are already C05 findings
        if (direction == "high" and loc > inh) or (direction == "low" and loc < inh):
            widened.append(f"{key}={loc!r} loosens inherited {key}={inh!r}")
    return widened


def literal_ok(spec: dict[str, Any], value: Any, inherited: dict[str, Any] | None = None) -> bool:
    """A literal default is valid against its spec, recursively: list item specs, required
    object children, primitive semantics of DESIGN 4.2, and applicable constraints, applied
    conjunctively with the constraints a common optional field inherits from UCC-230. Malformed
    constraint values are skipped here (C05 reports them), so this never compares against
    invalid bounds."""
    kind = spec.get("type")
    if value is None and spec.get("nullable") is True:
        return True  # JSON null is a value of a field marked nullable: true (DL-341)
    constraints = merged_constraints(spec, inherited)

    def bound(key: str) -> Any | None:
        candidate = constraints.get(key)
        return candidate if constraint_value_ok(key, candidate) else None

    if kind == "enum":
        return any(json_equal(value, candidate) for candidate in as_list(spec.get("values")))
    if kind == "const":
        return json_equal(value, spec.get("value"))
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            return False
        minimum, maximum = bound("minimum"), bound("maximum")
        if minimum is not None and value < minimum:
            return False
        if maximum is not None and value > maximum:
            return False
        return True
    if kind in ("string", "id", "ref", "secret_ref", "sha256", "timestamp", "url", "path"):
        if not isinstance(value, str):
            return False
        min_length, max_length = bound("min_length"), bound("max_length")
        if min_length is not None and len(value) < min_length:
            return False
        if max_length is not None and len(value) > max_length:
            return False
        pattern = constraints.get("pattern")
        patterns = pattern if isinstance(pattern, list) else [pattern] if isinstance(pattern, str) else []
        for one in patterns:
            try:
                if re.fullmatch(one, value) is None:
                    return False
            except Exception:  # noqa: BLE001 - malformed pattern: C05 reports it; never raise here
                pass
        if kind == "id":
            # DESIGN 4.2: string, 1..256 characters, no whitespace.
            if not value or len(value) > 256 or re.search(r"\s", value):
                return False
        elif kind == "ref":
            # DESIGN 4.2: string, 1..256 characters.
            if not value or len(value) > 256:
                return False
        elif kind == "sha256":
            if re.fullmatch(r"[0-9a-f]{64}", value) is None:
                return False
        elif kind in LITERAL_DEFAULT_FORBIDDEN_TYPES:
            return False  # never a valid literal (resolution 11); C06 literal_default_not_allowed says why
        return True
    if kind == "list":
        if not isinstance(value, list):
            return False
        min_items, max_items = bound("min_items"), bound("max_items")
        if min_items is not None and len(value) < min_items:
            return False
        if max_items is not None and len(value) > max_items:
            return False
        if constraints.get("unique_items") is True:
            fingerprints = [json.dumps(entry, sort_keys=True, default=str) for entry in value]
            if len(set(fingerprints)) != len(fingerprints):
                return False
        item_spec = spec.get("item")
        if isinstance(item_spec, dict):
            return all(literal_ok(item_spec, entry) for entry in value)
        return True
    if kind == "object":
        if not isinstance(value, dict):
            return False
        fields = spec.get("fields")
        if isinstance(fields, dict):
            for child_name, child_spec in fields.items():
                if isinstance(child_spec, dict) and child_spec.get("required") is True and child_name not in value:
                    return False
            for child_name, child_value in value.items():
                child_spec = fields.get(child_name)
                if not isinstance(child_spec, dict) or not literal_ok(child_spec, child_value):
                    return False
        return True
    return False


def selector_supplied(selector: Any, profile: dict[str, Any], fields: dict[str, Any]) -> bool:
    """Prove non-null supply: required, checked literal default, or covering condition."""
    if not isinstance(selector, dict) or selector.get("nullable") is True:
        return False
    if selector.get("required") is True:
        return True
    default = selector.get("default", "none")
    if default != "none" and default is not None and literal_ok(selector, default):
        return True
    condition = selector.get("required_when")
    if (not isinstance(condition, dict) or set(condition) != {"field", "in"}
            or not isinstance(condition["field"], str) or not isinstance(condition["in"], list) or not condition["in"]):
        return False
    controller = fields.get(condition["field"])
    if not isinstance(controller, dict):
        return False
    values = controller.get("values") if controller.get("type") == "enum" else [controller.get("value")] if controller.get("type") == "const" else None
    if not isinstance(values, list) or not values or not all(any(json_equal(v, c) for c in values) for v in condition["in"]):
        return False
    # required_when alone does not forbid the profile in other cases. Only an explicit
    # forbidden_when can remove controller values from its possible presence domain.
    if controller.get("required") is not True or controller.get("nullable") is True:
        return False
    forbidden = profile.get("forbidden_when")
    if (isinstance(forbidden, dict) and set(forbidden) == {"field", "in"}
            and forbidden["field"] == condition["field"] and isinstance(forbidden["in"], list)):
        values = [v for v in values if not any(json_equal(v, f) for f in forbidden["in"])]
    return all(any(json_equal(v, c) for c in condition["in"]) for v in values)


def check_type_spec(ctx: Context, spec: Any, where: dict[str, str], name: str, results: dict[str, Any], *, item: bool, siblings: set[str],
                    scope_fields: dict[str, Any], presence_spec: dict[str, Any] | None = None) -> None:
    rep = ctx.report
    if not isinstance(spec, dict):
        rep.add("C05", "field_spec_not_mapping", field=name, **where)
        return
    allowed = ITEM_KEYS if item else FIELD_KEYS
    for key in sorted(set(spec) - allowed):
        rep.add("C05", "item_has_field_only_key" if item and key in FIELD_KEYS else "unknown_field_key", field=name, detail=key, **where)
    kind = spec.get("type")
    if kind not in TYPE_VOCABULARY:
        rep.add("C05", "type_not_in_vocabulary", field=name, detail=str(kind), **where)
    elif kind == "enum":
        values = spec.get("values")
        if not isinstance(values, list) or not values:
            rep.add("C05", "enum_without_values", field=name, **where)
        elif (not all(isinstance(v, str) and v != "" and v == v.strip() for v in values)
              or len(set(values)) != len(values)):
            # Enum values keep canon's exact spelling (DL-341): non-empty strings without surrounding
            # whitespace, unique within the field. Kebab-case and other canon spellings are allowed.
            rep.add("C05", "enum_values_not_unique_trimmed_strings", field=name, **where)
    elif kind == "const":
        if "value" not in spec:
            rep.add("C05", "const_without_value", field=name, **where)
    elif kind == "list":
        if "item" not in spec:
            rep.add("C05", "list_without_item", field=name, **where)
        else:
            check_type_spec(ctx, spec["item"], where, f"{name}[]", results, item=True, siblings=siblings,
                            scope_fields=scope_fields, presence_spec=presence_spec or spec)
    elif kind == "object":
        fields = spec.get("fields")
        if not isinstance(fields, dict) or not fields:
            rep.add("C05", "object_without_fields", field=name, **where)
        else:
            check_fields(ctx, fields, where, results, prefix=f"{name}.")
    elif kind == "contract":
        if not resolve_ref(ctx, spec.get("ref"), results):
            finding = "named_contract_not_found" if isinstance(spec.get("ref"), str) and TYPED_REF_RE.fullmatch(spec["ref"]) else "contract_ref_unresolved"
            rep.add("C05", finding, field=name, detail=str(spec.get("ref")), **where)
    contract = ctx.typed_contracts.get(spec.get("ref")) if isinstance(spec.get("ref"), str) else None
    external = kind == "contract" and isinstance(contract, dict) and contract.get("discriminator_source") == "external"
    supply = spec.get("discriminator_source")
    if kind == "contract" and isinstance(contract, dict) and not external:
        selector_spec = scope_fields.get(contract.get("discriminator"))
        if selector_spec is not None and (not isinstance(selector_spec, dict) or selector_spec.get("type") != "enum"
                or set(as_list(selector_spec.get("values"))) != set(contract.get("branches", {}))):
            rep.add("C05", "contract_discriminator_values_mismatch", field=name, **where)
    if external:
        selector = contract.get("discriminator")
        valid = isinstance(supply, dict) and len(supply) == 1
        if valid and "arg" in supply:
            valid = isinstance(supply["arg"], str) and supply["arg"] == selector and supply["arg"] in siblings
            if valid:
                selector_spec = scope_fields[supply["arg"]]
                if (not isinstance(selector_spec, dict) or selector_spec.get("type") != "enum"
                        or set(as_list(selector_spec.get("values"))) != set(contract.get("branches", {}))):
                    rep.add("C05", "contract_discriminator_values_mismatch", field=name, **where)
                if not selector_supplied(selector_spec, presence_spec or spec, scope_fields):
                    rep.add("C05", "external_discriminator_not_guaranteed", field=name, **where)
        elif valid and "owner" in supply:
            value = supply["owner"]
            valid = (isinstance(value, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+", value)
                     is not None and value.rsplit(".", 1)[-1] == selector)
        else:
            valid = False
        if not valid:
            rep.add("C05", "external_discriminator_source_missing_or_invalid", field=name, **where)
    elif "discriminator_source" in spec:
        rep.add("C05", "unexpected_discriminator_source", field=name, **where)
    constraints = spec.get("constraints")
    if constraints is not None:
        if not isinstance(constraints, dict):
            rep.add("C05", "constraints_not_mapping", field=name, **where)
        else:
            for key in sorted(set(constraints) - set(CONSTRAINT_KEYS)):
                rep.add("C05", "unknown_constraint_key", field=name, detail=key, **where)
            for key in sorted(set(constraints) & set(CONSTRAINT_KEYS)):
                if not constraint_value_ok(key, constraints[key]):
                    rep.add("C05", "constraint_value_invalid", field=name, detail=f"{key}={constraints[key]!r}", **where)
            # Bound sanity: an inverted range (lower bound above the upper one) is unusable.
            for low_key, high_key in (("minimum", "maximum"), ("min_length", "max_length"), ("min_items", "max_items")):
                low, high = constraints.get(low_key), constraints.get(high_key)
                if constraint_value_ok(low_key, low) and constraint_value_ok(high_key, high) and low > high:
                    rep.add("C05", "constraint_value_invalid", field=name,
                            detail=f"{low_key}={low!r} above {high_key}={high!r}", **where)
    if not item and "nullable" in spec and not isinstance(spec["nullable"], bool):
        rep.add("C05", "nullable_not_boolean", field=name, detail=repr(spec["nullable"]), **where)
    if not item:
        for key in CONDITIONAL_KEYS:
            if key not in spec:
                continue
            cond = spec[key]
            if not isinstance(cond, dict) or set(cond) != {"field", "in"} or not isinstance(cond.get("in"), list) or not cond["in"]:
                rep.add("C05", "conditional_malformed", field=name, detail=key, **where)
            elif str(cond["field"]) not in siblings or str(cond["field"]) == name.rsplit(".", 1)[-1]:
                rep.add("C05", "conditional_field_unknown", field=name, detail=f"{key}.field={cond['field']}", **where)


def check_fields(ctx: Context, fields: dict[str, Any], where: dict[str, str], results: dict[str, Any], *, prefix: str = "",
                 inherited_common: bool = False) -> None:
    rep = ctx.report
    siblings = {str(k) for k in fields}
    for raw_name in sorted(fields, key=str):
        name = f"{prefix}{raw_name}"
        spec = fields[raw_name]
        check_type_spec(ctx, spec, where, name, results, item=False, siblings=siblings, scope_fields=fields)
        if not isinstance(spec, dict):
            continue
        # A restated common optional field keeps the constraints UCC-230 gives it and may only
        # narrow them (DESIGN 4.3): a local bound looser than the inherited one is itself a finding.
        inherited = ctx.common_optional.get(str(raw_name)) if inherited_common and not prefix else None
        if isinstance(inherited, dict):
            widened = constraint_widening(spec, inherited)
            if widened:
                rep.add("C05", "constraint_widens_inherited", field=name, detail="; ".join(widened), **where)
            # Effective range sanity across inheritance, whether or not a default is present: the
            # conjunction of inherited and local bounds must leave a usable range.
            effective = merged_constraints(spec, inherited)
            local = spec.get("constraints") if isinstance(spec.get("constraints"), dict) else {}
            for low_key, high_key in (("minimum", "maximum"), ("min_length", "max_length"), ("min_items", "max_items")):
                low, high = effective.get(low_key), effective.get(high_key)
                local_inverted = (constraint_value_ok(low_key, local.get(low_key)) and constraint_value_ok(high_key, local.get(high_key))
                                  and local[low_key] > local[high_key])
                if low is not None and high is not None and low > high and not local_inverted:
                    rep.add("C05", "constraint_value_invalid", field=name,
                            detail=f"effective {low_key}={low!r} above inherited-or-local {high_key}={high!r}", **where)
        # C06 defaults
        if not isinstance(spec.get("required"), bool):
            rep.add("C06", "required_missing_or_not_boolean", field=name, **where)
        if "default" not in spec:
            rep.add("C06", "default_missing", field=name, **where)
        else:
            default = spec["default"]
            if spec.get("required") is True and default != "none":
                rep.add("C06", "required_field_has_literal_default", field=name, detail=repr(default), **where)
            elif default != "none" and spec.get("type") in TYPE_VOCABULARY:
                forbidden = forbidden_literal_type(spec, default)
                if forbidden:
                    rep.add("C06", "literal_default_not_allowed", field=name,
                            detail=f"type {forbidden} takes default none (DL-333 resolution 11)", **where)
                elif not literal_ok(spec, default, inherited):
                    rep.add("C06", "literal_default_type_mismatch", field=name, detail=repr(default), **where)
        # C11 provenance
        provenance = spec.get("provenance")
        if provenance == "canon":
            if not isinstance(spec.get("source"), str) or not spec["source"].strip():
                rep.add("C11", "canon_without_source", field=name, **where)
            # A field cannot claim canon while its own text says it is a judgment (DL-341): such a
            # field is a gap, or its judgment belongs in the definition's judgments list.
            for key in ("source", "gap_note"):
                if spec.get(key) is not None and JUDGMENT_WORD_RE.search(str(spec[key])):
                    rep.add("C11", "canon_field_marked_judgment", field=name, detail=key, **where)
        elif provenance == "gap":
            if not isinstance(spec.get("gap_note"), str) or not spec["gap_note"].strip():
                rep.add("C11", "gap_without_gap_note", field=name, **where)
            else:
                ctx.gap_fields[where["path"]] = ctx.gap_fields.get(where["path"], 0) + 1
        else:
            rep.add("C11", "provenance_missing", field=name, detail=str(provenance), **where)


def same_type(spec: dict[str, Any], canonical: dict[str, Any]) -> bool:
    if spec.get("type") != canonical.get("type"):
        return False
    if canonical.get("type") == "contract":
        return spec.get("ref") == canonical.get("ref")
    if canonical.get("type") == "list":
        item, c_item = spec.get("item"), canonical.get("item")
        return isinstance(item, dict) and isinstance(c_item, dict) and same_type(item, c_item)
    return True


# ---- definitions


PATH_FOUND, PATH_ABSENT, PATH_NO_PARENT, PATH_NOT_A_LIST = "found", "absent", "no_parent", "not_a_list"


def resolve_arg_path(args: dict[str, Any], path: str) -> str:
    """How a dotted arg path resolves: a segment `name` steps into an object field's `fields`,
    `name[]` into a list field's `item` (whose `fields` the next segment reads). PATH_FOUND: the
    leaf exists; PATH_ABSENT: its parent exists and it does not; PATH_NO_PARENT: a step before the
    leaf does not exist; PATH_NOT_A_LIST: a `name[]` step names a field that is not a list of this
    definition, absent or of another type (DL-341: `[]` only on a list)."""
    fields: Any = args
    segments = path.split(".")
    for index, segment in enumerate(segments):
        last = index == len(segments) - 1
        name, into_item = (segment[:-2], True) if segment.endswith("[]") else (segment, False)
        if not isinstance(fields, dict):
            return PATH_NO_PARENT
        spec = fields.get(name)
        if into_item and (not isinstance(spec, dict) or spec.get("type") != "list"):
            if isinstance(spec, dict) or last:
                return PATH_NOT_A_LIST
            return PATH_NO_PARENT
        if not isinstance(spec, dict):
            return PATH_ABSENT if last else PATH_NO_PARENT
        if into_item:
            spec = spec.get("item")
            if not isinstance(spec, dict):
                return PATH_ABSENT if last else PATH_NO_PARENT
        if last:
            return PATH_FOUND
        fields = spec.get("fields")
    return PATH_NO_PARENT


def judgment_choice_ok(choice: Any) -> bool:
    """A non-blank string, or a non-empty list of non-blank strings without repeats."""
    if isinstance(choice, str):
        return bool(choice.strip())
    return (isinstance(choice, list) and bool(choice) and all(isinstance(c, str) and c.strip() for c in choice)
            and len(set(choice)) == len(choice))


def check_judgments(ctx: Context, definition: dict[str, Any], args: dict[str, Any], where: dict[str, str]) -> int:
    """DL-341 judgments: every entry is {key, choice, gap_note}; key names a part of the definition
    (one of JUDGMENT_FIXED_KEYS, field:<arg path> that exists, or omitted:<arg path> that does not,
    a `[]` step only on a list field); choice is what the definition chose and, for a fixed key,
    equals the definition's own value (for aliases, the alias tokens it records, or none); a list
    choice has no repeats; gap_note says what canon lacks or where it disagrees; no key repeats; no
    entry claims provenance. Returns the number of complete judgments."""
    rep = ctx.report
    if "judgments" not in definition:
        return 0
    entries = definition["judgments"]
    if not isinstance(entries, list):
        rep.add("C14", "judgments_not_list", detail=type(entries).__name__, **where)
        return 0
    seen: set[str] = set()
    complete = 0
    result = definition.get("result") if isinstance(definition.get("result"), dict) else {}
    for index, entry in enumerate(entries):
        label = f"judgments[{index}]"
        if not isinstance(entry, dict):
            rep.add("C14", "judgment_malformed", detail=f"{label}: not a mapping", **where)
            continue
        if "provenance" in entry:
            # A judgment is never canon; only a field can carry provenance (DL-341).
            rep.add("C11", "judgment_has_provenance", detail=f"{label}: provenance={entry['provenance']!r}", **where)
        for key in sorted((set(map(str, entry)) - JUDGMENT_ENTRY_KEYS) - {"provenance"}):
            rep.add("C14", "judgment_unknown_key", detail=f"{label}: {key}", **where)
        for key in ("key", "choice"):
            if key not in entry:
                rep.add("C14", "judgment_missing_key", detail=f"{label}: {key}", **where)
        gap_note = entry.get("gap_note")
        gap_ok = isinstance(gap_note, str) and bool(gap_note.strip())
        if not gap_ok:
            rep.add("C11", "judgment_without_gap_note", detail=label, **where)
        choice = entry.get("choice")
        choice_ok = judgment_choice_ok(choice)
        if "choice" in entry and not choice_ok:
            rep.add("C14", "judgment_choice_invalid", detail=f"{label}: {choice!r}", **where)
        key = entry.get("key")
        if "key" not in entry:
            continue
        if not isinstance(key, str) or not key.strip():
            rep.add("C14", "judgment_key_invalid", detail=f"{label}: {key!r}", **where)
            continue
        if key in seen:
            rep.add("C14", "judgment_duplicate_key", detail=key, **where)
        seen.add(key)
        key_ok = True
        if key in JUDGMENT_FIXED_KEYS:
            present = "owner_result" in result if key == "owner_result" else key in definition
            value = result.get("owner_result") if key == "owner_result" else definition.get(key)
            if not present:
                rep.add("C14", "judgment_key_names_nothing", detail=key, **where)
                key_ok = False
            elif choice_ok:
                if key == "aliases":
                    # The alias tokens the definition records (DL-341, P0c), or none when it records none.
                    value = [str(a.get("command_id")) for a in as_list(value) if isinstance(a, dict)]
                    same = (choice == "none" and not value) or (isinstance(choice, list) and set(choice) == set(value))
                elif key in JUDGMENT_LIST_KEYS:
                    same = isinstance(choice, list) and isinstance(value, list) and set(choice) == set(map(str, value))
                else:
                    same = isinstance(choice, str) and isinstance(value, str) and choice == value
                if not same:
                    rep.add("C14", "judgment_choice_differs_from_definition", detail=f"{key}: choice {choice!r}, definition {value!r}", **where)
        elif key.startswith(("field:", "omitted:")):
            form, path = key.split(":", 1)
            if not JUDGMENT_PATH_RE.match(path):
                rep.add("C14", "judgment_key_form_invalid", detail=key, **where)
                key_ok = False
            else:
                status = resolve_arg_path(args, path)
                if status == PATH_NOT_A_LIST:
                    rep.add("C14", "judgment_key_path_not_a_list", detail=f"{key}: a [] step names a field that is not a list", **where)
                    key_ok = False
                elif form == "field" and status != PATH_FOUND:
                    rep.add("C14", "judgment_key_names_nothing", detail=key, **where)
                    key_ok = False
                elif form == "omitted" and status == PATH_FOUND:
                    rep.add("C14", "judgment_omitted_field_present", detail=key, **where)
                    key_ok = False
                elif form == "omitted" and status == PATH_NO_PARENT:
                    rep.add("C14", "judgment_key_names_nothing", detail=f"{key}: no parent field", **where)
                    key_ok = False
        else:
            rep.add("C14", "judgment_key_form_invalid", detail=key, **where)
            key_ok = False
        if key_ok and gap_ok and choice_ok:
            complete += 1
    return complete


def check_owner_state_codes(ctx: Context, definition: dict[str, Any], where: dict[str, str]) -> None:
    """DL-341 (P0c): the optional owner_state_codes list ties an owner state the definition shows
    as a disabled reason to its closed code: each entry is {owner_state, code}; the owner state is
    in UCC-230 owner_state_code_map, the code is the map's code for it, and the code is one of the
    definition's disabled_reason_codes."""
    rep = ctx.report
    if "owner_state_codes" not in definition:
        return
    entries = definition["owner_state_codes"]
    if not isinstance(entries, list) or not entries:
        rep.add("C14", "owner_state_codes_not_list", detail="a non-empty list, or leave the key out", **where)
        return
    disabled = {str(c) for c in as_list(definition.get("disabled_reason_codes"))}
    seen: set[str] = set()
    for index, entry in enumerate(entries):
        label = f"owner_state_codes[{index}]"
        if (not isinstance(entry, dict) or set(map(str, entry)) != OWNER_STATE_CODE_KEYS
                or not all(isinstance(entry.get(k), str) and entry[k].strip() for k in OWNER_STATE_CODE_KEYS)):
            rep.add("C14", "owner_state_code_entry_malformed", detail=f"{label}: needs exactly owner_state and code", **where)
            continue
        state, code = entry["owner_state"], entry["code"]
        if state in seen:
            rep.add("C14", "owner_state_code_duplicate", detail=state, **where)
        seen.add(state)
        mapped = ctx.owner_state_codes.get(state)
        if mapped is None:
            rep.add("C09", "owner_state_not_in_map", detail=state, **where)
        elif code != mapped:
            rep.add("C09", "owner_state_code_differs_from_map", detail=f"{state}: {code}, map {mapped}", **where)
        if code not in disabled:
            rep.add("C09", "owner_state_code_not_in_disabled_reason_codes", detail=f"{state}: {code}", **where)


def check_definition(ctx: Context, block: Block, owner_unit: str, definition: Any, results: dict[str, Any],
                     defined: dict[str, list[tuple[str, str]]]) -> None:
    rep = ctx.report
    base = {"path": block.path, "unit": owner_unit}
    if not isinstance(definition, dict) or not isinstance(definition.get("command_id"), str):
        rep.add("C14", "definition_malformed", **base)
        return
    cmd = definition["command_id"]
    where = {**base, "command_id": cmd}
    defined[cmd].append((block.path, owner_unit))
    for key in sorted(set(definition) - DEFINITION_KEYS):
        rep.add("C14", "definition_unknown_key", detail=key, **where)
    for key in sorted(REQUIRED_DEFINITION_KEYS - set(definition)):
        rep.add("C14", "definition_missing_key", detail=key, **where)

    # C04 no definitions for non-definition, excluded or contested tokens.
    if cmd in ctx.non_def:
        rep.add("C04", "definition_for_non_definition_token", detail=str(ctx.non_def[cmd].get("disposition")), **where)
    if cmd in ctx.excluded:
        rep.add("C04", "definition_for_excluded_production_token", **where)
    if cmd in ctx.contested:
        rep.add("C04", "definition_for_contested_command", detail=str(ctx.contested[cmd].get("question_id")), **where)
    for alias in as_list(definition.get("aliases")):
        if not isinstance(alias, dict) or not alias.get("command_id"):
            rep.add("C04", "alias_entry_malformed", **where)
            continue
        token = str(alias["command_id"])
        entry = ctx.non_def.get(token)
        if entry is None:
            rep.add("C04", "alias_not_a_non_definition_token", detail=token, **where)
            continue
        if entry.get("disposition") not in ALIAS_KINDS + ("superseded_alias",):
            rep.add("C04", "alias_token_is_not_an_alias", detail=f"{token}={entry.get('disposition')}", **where)
        if alias.get("kind") not in ALIAS_KINDS or (entry.get("disposition") in ALIAS_KINDS and alias.get("kind") != entry.get("disposition")):
            rep.add("C04", "alias_kind_mismatch", detail=f"{token}: {alias.get('kind')} vs {entry.get('disposition')}", **where)
        targets = as_list(entry.get("targets"))
        if targets and cmd not in targets:
            rep.add("C04", "alias_target_mismatch", detail=f"{token} -> {targets}", **where)
        if not isinstance(alias.get("source"), str) or not alias["source"].strip():
            rep.add("C04", "alias_without_source", detail=token, **where)

    # C03 placement and coverage.
    if cmd in ctx.expected:
        unit_ids = as_list(definition.get("ucc_units"))
        if not unit_ids or str(unit_ids[0]) != ctx.primary[cmd] or {str(u) for u in unit_ids} != ctx.covering[cmd] or len(unit_ids) != len(set(map(str, unit_ids))):
            rep.add("C03", "ucc_units_mismatch", detail=f"expected primary {ctx.primary[cmd]} then {sorted(ctx.covering[cmd] - {ctx.primary[cmd]})}; got {unit_ids}", **where)
        target = route_for(ctx, cmd)
        if target is not None and (target != owner_unit or ctx.owner_units.get(target) != block.path):
            rep.add("C03", "definition_in_wrong_owner", detail=f"routed to {target} in {ctx.owner_units.get(target)}", **where)

    kind = definition.get("command_kind")
    response_kind = definition.get("response_kind")
    args = definition.get("args")
    group_id = ctx.group_of.get(cmd)
    if kind not in COMMAND_KINDS:
        rep.add("C12", "command_kind_invalid", detail=str(kind), **where)
    else:
        stated = {k for k, _ in ctx.catalog_kinds.get(cmd, set())}
        if len(stated) == 1 and kind not in stated:
            line = min(n for _, n in ctx.catalog_kinds[cmd])
            rep.add("C12", "command_kind_differs_from_catalog", detail=f"catalog {sorted(stated)[0]} at {CATALOG}:{line}", **where)

    # C05/C06/C11 field specs; C07 identity; C08 envelope.
    if not isinstance(args, dict):
        rep.add("C14", "args_not_mapping", **where)
        args = {}
    check_fields(ctx, args, where, results, inherited_common=True)
    count = check_judgments(ctx, definition, args, where)
    if count:
        ctx.judgments[block.path] = ctx.judgments.get(block.path, 0) + count
    check_owner_state_codes(ctx, definition, where)
    for name in sorted(set(map(str, args)) & ctx.envelope_required):
        rep.add("C08", "envelope_field_restated", field=name, **where)
    for name in sorted(set(map(str, args)) & set(ctx.common_optional)):
        spec, canonical = args[name], ctx.common_optional[name]
        if isinstance(spec, dict) and isinstance(canonical, dict) and not same_type(spec, canonical):
            rep.add("C08", "common_field_type_changed", field=name, detail=f"canonical {canonical.get('type')}", **where)
        # A restated common field keeps its canonical type, which is never nullable: neither the
        # overlay's payload_optional bullet nor UCC-230 common_optional records a nullable common
        # field, so the checker has no source that could make one nullable (DL-341, P0c).
        if isinstance(spec, dict) and spec.get("nullable") is True:
            rep.add("C08", "common_field_nullable", field=name,
                    detail="no common optional field is nullable in the overlay or UCC-230 common_optional", **where)

    exemptions_here: set[str] = set()
    for entry in as_list(definition.get("identity_exemptions")):
        if not isinstance(entry, dict) or not entry.get("field") or not DL_RE.match(str(entry.get("decision", ""))):
            rep.add("C07", "identity_exemption_malformed", **where)
            continue
        recorded = ctx.exemptions.get((cmd, str(entry["field"])))
        if recorded is None or recorded != str(entry["decision"]):
            rep.add("C07", "identity_exemption_not_recorded_in_map", field=entry["field"], detail=str(entry["decision"]), **where)
            continue
        exemptions_here.add(str(entry["field"]))
    # Conditional exemptions (DL-341) are not optional: the definition lists each one and defines
    # both shapes, the field required on every branch of branch_field except exempt_branch.
    conditional: set[str] = set()
    for (exempt_cmd, name), entry in sorted(ctx.exemption_entries.items()):
        if exempt_cmd != cmd or "condition" not in entry:
            continue
        conditional.add(name)
        branch_field, exempt_branch = str(entry["branch_field"]), str(entry["exempt_branch"])
        if name not in exemptions_here:
            rep.add("C07", "conditional_exemption_not_applied", field=name,
                    detail=f"{entry['decision']}: list it in identity_exemptions and require {name} only off the {exempt_branch} branch of {branch_field}", **where)
            continue
        spec = args.get(name)
        cond = spec.get("required_when") if isinstance(spec, dict) else None
        branches = cond.get("in") if isinstance(cond, dict) else None
        if (not isinstance(spec, dict) or spec.get("required") is not False or not isinstance(cond, dict)
                or cond.get("field") != branch_field or not isinstance(branches, list) or not branches
                or exempt_branch in branches):
            rep.add("C07", "conditional_exemption_shape_invalid", field=name,
                    detail=f"needs required: false and required_when {{field: {branch_field}, in: [branches other than {exempt_branch}]}}", **where)
            continue
        # The exempt branch's shape has no such field (HITL-038: cross-variant fields refuse), so the
        # field is forbidden there and on no branch that requires it (DL-341, P0c).
        forbid = spec.get("forbidden_when")
        forbidden = forbid.get("in") if isinstance(forbid, dict) else None
        if (not isinstance(forbid, dict) or forbid.get("field") != branch_field or not isinstance(forbidden, list)
                or exempt_branch not in forbidden or any(b in forbidden for b in branches)):
            rep.add("C07", "conditional_exemption_not_forbidden_on_exempt_branch", field=name,
                    detail=f"needs forbidden_when {{field: {branch_field}, in: [{exempt_branch}]}}", **where)
        branch_spec = args.get(branch_field)
        offered = branch_spec.get("values") if isinstance(branch_spec, dict) and branch_spec.get("type") == "enum" else None
        # UCC-230 requires the field on every branch except the exempt one, so the discriminator offers
        # exactly the exempt branch and the branches that require it, and is never null (Sol max 6).
        always_known = isinstance(branch_spec, dict) and (
            branch_spec.get("required") is True or branch_spec.get("required") is False and branch_spec.get("default") in branches)
        if (not isinstance(offered, list) or exempt_branch not in offered or any(b not in offered for b in branches)
                or set(map(str, offered)) != set(map(str, branches)) | {str(exempt_branch)}
                or not always_known or branch_spec.get("nullable") is True):
            rep.add("C07", "conditional_exemption_branch_not_offered", field=branch_field,
                    detail=f"{branch_field} must be a non-nullable enum offering exactly {exempt_branch} and {branches}, required or with one of {branches} as its default", **where)
        elif branch_spec.get("provenance") != "gap":
            # Canon names only the exempt branch's value (the chat-tool const); the other branches'
            # values are not canon, so the definition marks the discriminator a gap (DL-341, P0c).
            rep.add("C07", "conditional_exemption_branch_field_not_gap", field=branch_field,
                    detail=f"canon names only {exempt_branch}; {branches} are not canon, so {branch_field} is a gap field", **where)
    group = ctx.row_groups.get(group_id or "")
    aliases = ctx.identity_aliases.get(group_id or "", {})
    if group is not None:
        for entry in group["required_identity"]:
            name = str(entry.get("field"))
            when = entry.get("when")
            if when == "domain_action" and kind != "domain_action":
                continue
            if when == "mutating":
                lists = ctx.mutating.get((group_id or "", name), {"mutating": set(), "not_mutating": set()})
                if cmd not in lists["mutating"]:
                    # A domain_action the map does not classify fails closed: the overlay requires the
                    # field when the command mutates, and only canon evidence says it does not.
                    if kind == "domain_action" and cmd not in lists["not_mutating"]:
                        rep.add("C07", "mutating_classification_missing", field=name,
                                detail=f"{group_id}: UCC-230 lists the command neither as mutating nor as not mutating", **where)
                    continue
            # A recorded identity alias's canon name stands for the overlay name (DL-341).
            present = name if name in args else aliases.get(name, name)
            spec = args.get(present)
            # A required row-group identity is never null: the overlay's identity cells and UCC-230's
            # row_groups record no nullable identity, so the checker has no source that could make one
            # nullable; an exemption only lets the definition leave the field out (DL-341, P0c).
            if isinstance(spec, dict) and spec.get("nullable") is True:
                rep.add("C07", "required_identity_nullable", field=present,
                        detail=f"{group_id} when={when}: a required row-group identity is never null", **where)
            if name in exemptions_here or name in conditional:
                continue
            if not isinstance(spec, dict) or spec.get("required") is not True:
                rep.add("C07", "required_identity_missing", field=name, detail=f"{group_id} when={when}", **where)
        identity = {str(e.get("field")) for e in group["required_identity"]} | {str(x) for x in as_list(group.get("optional_identity"))}
        for overlay_name, canon_name in sorted(aliases.items()):
            if overlay_name in identity:
                identity.add(canon_name)
                if overlay_name in args and canon_name in args:
                    rep.add("C07", "identity_alias_and_overlay_name_both_present", field=canon_name,
                            detail=f"{canon_name} stands for {overlay_name} ({group_id})", **where)
        for name in sorted(identity & set(map(str, args))):
            spec = args[name]
            if name in ctx.common_optional or not isinstance(spec, dict):
                continue
            if name.endswith("_id") and spec.get("type") != "id":
                rep.add("C07", "identity_field_type_not_id", field=name, **where)
            if name.endswith("_ref") and spec.get("type") != "ref":
                rep.add("C07", "identity_field_type_not_ref", field=name, **where)
    pre_field, pre_commands = ctx.pre_attempt
    if cmd in pre_commands and isinstance(args.get(pre_field), dict) and args[pre_field].get("required") is True:
        rep.add("C07", "pre_attempt_field_required", field=pre_field, **where)

    # C09 narrowing.
    errors = definition.get("error_codes")
    disabled = definition.get("disabled_reason_codes")
    if not isinstance(errors, list) or not errors:
        rep.add("C09", "error_codes_empty", **where)
        errors = []
    if not isinstance(disabled, list) or not disabled:
        rep.add("C09", "disabled_reason_codes_empty", **where)
        disabled = []
    for code in sorted(set(map(str, errors)) - ctx.error_set):
        rep.add("C09", "error_code_outside_closed_set", detail=code, **where)
    if "unknown_command" in errors:
        rep.add("C09", "unknown_command_listed", **where)
    for code in sorted(set(map(str, disabled)) - ctx.disabled_set):
        rep.add("C09", "disabled_reason_outside_closed_set", detail=code, **where)
    if len(set(map(str, errors))) != len(errors) or len(set(map(str, disabled))) != len(disabled):
        rep.add("C09", "duplicate_code", **where)
    note = definition.get("narrowing_gap_note")
    note_usable = isinstance(note, str) and bool(note.strip())
    if not note_usable:
        # Only a nonblank string honours the exemption; a boolean, number or blank string is
        # itself a finding, and the minimum error-code check still applies.
        if "narrowing_gap_note" in definition:
            rep.add("C09", "narrowing_gap_note_malformed", detail=repr(note), **where)
        required_codes = set(ERROR_NARROWING["always"])
        if kind == "domain_action" or "stale_projection" in disabled:
            required_codes.add("stale_projection")
        if "blocked_state_required" in disabled or group_id == RUNTIME_GROUP:
            required_codes.add("blocked_state_required")
        if kind == "navigation_wrapper" or any(name in args for name in ROUTE_ARGS):
            required_codes.add("invalid_route")
        for code in sorted(required_codes - set(map(str, errors))):
            rep.add("C09", "narrowing_rule_code_missing", detail=code, **where)

    # C10 result.
    result = definition.get("result")
    if response_kind not in RESPONSE_KINDS:
        rep.add("C10", "response_kind_invalid", detail=str(response_kind), **where)
    if not isinstance(result, dict):
        rep.add("C10", "result_not_mapping", **where)
    else:
        if result.get("response") != RESPONSE_SCHEMA:
            rep.add("C10", "result_response_not_cv333", detail=str(result.get("response")), **where)
        for key in sorted(set(result) - {"response", "owner_result"}):
            rep.add("C10", "result_unknown_key", detail=key, **where)
        owner_result = result.get("owner_result")
        if owner_result == "none":
            if response_kind != "local_projection":
                rep.add("C10", "owner_result_none_on_owner_operation", **where)
            else:
                # DESIGN 4.4 reserves local_projection for route/open or view state without an
                # owner result, and CV-333 fixes the response kind by the actual owner contract,
                # never chosen to evade durable dispatch: a domain_action — whether its kind is
                # stated by the definition itself or by a catalog kind cell (most catalogued
                # commands have none) — or a command whose owner_request names an owner operation
                # cannot be a local-only projection.
                catalogued = {k for k, _ in ctx.catalog_kinds.get(cmd, set())}
                owner_request = definition.get("owner_request")
                reasons = []
                if kind == "domain_action":
                    reasons.append(f"definition command_kind {kind}")
                if catalogued == {"domain_action"}:
                    reasons.append(f"catalog command_kind {sorted(catalogued)[0]}")
                if owner_request is not None and owner_request != "none":
                    reasons.append(f"owner_request {owner_request}")
                if reasons:
                    rep.add("C10", "local_projection_ineligible", detail="; ".join(reasons), **where)
        else:
            if response_kind == "local_projection":
                rep.add("C10", "local_projection_with_owner_result", detail=str(owner_result), **where)
            if not resolve_ref(ctx, owner_result, results, owner_boundary=True):
                rep.add("C10", "owner_result_unresolved", detail=str(owner_result), **where)

    # owner_request resolves (C05) and agrees with wiring (C13 warning).
    owner_request = definition.get("owner_request")
    if owner_request != "none":
        if not resolve_ref(ctx, owner_request, results, owner_boundary=True):
            rep.add("C05", "owner_request_unresolved", detail=str(owner_request), **where)
        wired = ctx.wiring_requests.get(cmd, set())
        if wired and owner_request not in wired:
            rep.add("C13", "owner_request_differs_from_wiring", detail=f"wiring {sorted(wired)}", **where)


def scalar_value_start(text: str, token: yaml.ScalarToken) -> int:
    """Skip a block scalar's header, whose comment is outside the value."""
    start, end = token.start_mark.index, token.end_mark.index
    if token.style in ("|", ">"):
        newline = re.search(r"\r\n|[\r\n\x85\u2028\u2029]", text[start:end])
        return start + newline.end() if newline else end
    return start


def yaml_comments(text: str) -> list[tuple[int, int, str, bool]]:
    """The YAML comments of a well-formed fence as (first line, last line, text, whole-line), 0-based
    lines. A comment is a `#` at a line start or after a space or tab that no scalar token spans, so
    a `#` inside a quoted, plain or block scalar is not one. A comment on the line after another
    comment that starts its own line continues it. Empty when the scanner cannot read the text."""
    spans: list[tuple[int, int]] = []
    try:
        for token in yaml.scan(text, Loader=yaml.SafeLoader):
            if isinstance(token, yaml.ScalarToken):
                spans.append((scalar_value_start(text, token), token.end_mark.index))
    except Exception:  # noqa: BLE001 - malformed YAML is reported as a C14 YAML error
        return []
    spans.sort()
    found: list[tuple[int, str, bool]] = []  # (line, comment text, whole-line comment)
    offset = 0
    for number, line in enumerate(text.split("\n")):
        position = -1
        while True:
            position = line.find("#", position + 1)
            if position < 0:
                break
            if position > 0 and line[position - 1] not in " \t":
                continue
            index = offset + position
            if any(start <= index < end for start, end in spans):
                continue
            found.append((number, line[position:], not line[:position].strip()))
            break
        offset += len(line) + 1
    comments: list[tuple[int, int, str, bool]] = []
    for number, comment, whole in found:
        if comments and whole and comments[-1][1] == number - 1:
            first, _, joined, first_whole = comments[-1]
            comments[-1] = (first, number, joined + " " + comment, first_whole)
        else:
            comments.append((number, number, comment, whole))
    return comments


def definition_line_spans(text: str) -> list[tuple[int, int, str]]:
    """(first line, end line, command_id) of each definitions entry of a well-formed block, from the
    composed YAML nodes; empty when the block cannot be composed or has no such entries."""
    try:
        root = yaml.compose(text, Loader=yaml.SafeLoader)
    except Exception:  # noqa: BLE001 - malformed YAML is reported elsewhere
        return []

    def child(node: Any, key: str) -> Any:
        if isinstance(node, yaml.MappingNode):
            for k, v in node.value:
                if isinstance(k, yaml.ScalarNode) and k.value == key:
                    return v
        return None

    items = child(child(root, DEFS_ROOT_KEY), "definitions")
    spans = []
    if isinstance(items, yaml.SequenceNode):
        for item in items.value:
            cmd = child(item, "command_id")
            spans.append((item.start_mark.line, item.end_mark.line, cmd.value if isinstance(cmd, yaml.ScalarNode) else ""))
    return spans


def comment_definition(spans: list[tuple[int, int, str]], skip_lines: set[int], line_count: int,
                       first: int, last: int, whole: bool) -> str:
    """The command_id of the definition a comment belongs to, or "" for the block. An inline
    comment belongs to the definition its line is in. A whole-line comment belongs to the
    definition of the next line that is neither blank nor a whole-line comment (skip_lines), so a
    note written directly above `- command_id: X` is X's, not the previous definition's (a
    sequence item's end mark is the next item's start line)."""
    anchor = first
    if whole:
        anchor = last + 1
        while anchor in skip_lines:
            anchor += 1
        if anchor >= line_count:
            return ""
    return next((c for start, end, c in spans if start <= anchor < max(end, start + 1)), "")


def check_block_comments(ctx: Context, block: Block, base: dict[str, str]) -> None:
    """DL-341: a definitions block holds no YAML comment. A comment is invisible to tools and no
    word list can tell a recorded choice from a note, so every `#` comment inside the fence is a
    C11 finding, whatever it says; a judgment belongs in the definition's judgments list, and a
    citation in the field's source or gap_note."""
    spans = definition_line_spans(block.text)
    lines = block.text.split("\n")
    comments = yaml_comments(block.text)
    skip_lines = {n for n, line in enumerate(lines) if not line.strip()}
    skip_lines |= {n for f, l, _, whole in comments if whole for n in range(f, l + 1)}
    for first, last, comment, whole in comments:
        cmd = comment_definition(spans, skip_lines, len(lines), first, last, whole)
        # Doc lines: the fence line is block.line, so block line 0 is block.line + 1.
        doc_lines = f"{block.line + 1 + first}" + (f"-{block.line + 1 + last}" if last != first else "")
        rep_detail = f"line {doc_lines}: {normalize_space(comment)[:160]}"
        ctx.report.add("C11", "yaml_comment_in_definitions_block", command_id=cmd, detail=rep_detail, **base)


def review_reference_strings(data: Any) -> list[tuple[str, str, list[str]]]:
    """(command_id, field path, citation names) for every string in a parsed definitions block, keys and
    values, that names review or evidence material (REVIEW_REFERENCE_RE). A string inside a
    definition carries its command_id, one inside a local result `local:<Name>`, any other the
    block's own path."""
    found: list[tuple[str, str, list[str]]] = []
    seen: set[int] = set()

    def record(value: Any, cmd: str, path: str) -> None:
        if isinstance(value, str):
            names = sorted({m.group(0) for m in REVIEW_REFERENCE_RE.finditer(value) if m.group("amendment") is None})
            if names:
                found.append((cmd, path, names))

    def walk(value: Any, cmd: str, path: str) -> None:
        if isinstance(value, (dict, list)):
            if id(value) in seen:
                return  # YAML aliases share a node; each is read once (merge keys are refused elsewhere)
            seen.add(id(value))
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = f"{path}.{key}" if path else str(key)
                record(key, cmd, child_path)
                walk(child, cmd, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, cmd, f"{path}[{index}]")
        else:
            record(value, cmd, path)

    body = data.get(DEFS_ROOT_KEY) if isinstance(data, dict) else None
    if not isinstance(body, dict):
        walk(data, "", "")
        return found
    for key, value in body.items():
        record(key, "", str(key))
        if key == "definitions" and isinstance(value, list):
            for index, definition in enumerate(value):
                cmd = definition.get("command_id") if isinstance(definition, dict) else None
                walk(definition, cmd if isinstance(cmd, str) else "", "" if isinstance(cmd, str) else f"definitions[{index}]")
        elif key == "results" and isinstance(value, dict):
            for name, spec in value.items():
                walk(spec, f"local:{name}", "")
        else:
            walk(value, "", str(key))
    return found


def check_review_references(ctx: Context, block: Block, base: dict[str, str]) -> None:
    """DL-341: canon text stands on canon. A string in a definitions block that names review or
    evidence material (review rounds and findings, fix rounds, review files, the owner-answers
    folder, the evidence share, the Q5 design's sections or the fix reports' canon-conflict labels)
    is a C11 finding. A unit fence's source_lineage may cite evidence; a definitions block may not."""
    for cmd, path, names in review_reference_strings(block.data):
        ctx.report.add("C11", "review_reference_in_definitions_block", command_id=cmd, field=path,
                       detail=f"line {block.line}: names {', '.join(names)}", **base)


def check_typed_blocks(ctx: Context) -> None:
    """Discover all named contracts first, then validate them, including forward references.

    A bare unit id is never a type. Discriminated contracts are closed unions of named records
    in the same unit. Supply is explicitly in_record (required branch const) or external
    (every use site names its arg or owner-held selector).
    """
    pending: list[tuple[Block, dict[str, Any], dict[str, Any]]] = []
    seen: set[tuple[str, str]] = set()
    for doc in ctx.corpus.top_level_docs():
        text = ctx.corpus.text(doc) or ""
        for block in find_blocks(text, doc, TYPED_ROOT_KEY):
            base = {"path": doc, "unit": ""}
            check_evidence_lines(ctx, block.data, doc)
            if block.error:
                ctx.report.add("C14", "typed_block_yaml_error", detail=block.error, **base)
                continue
            if (not isinstance(block.data, dict) or set(block.data) != {TYPED_ROOT_KEY}
                    or not isinstance(block.data[TYPED_ROOT_KEY], dict)):
                ctx.report.add("C14", "typed_block_top_level_malformed", **base)
                continue
            body = block.data[TYPED_ROOT_KEY]
            uid = str(body.get("owner_unit", ""))
            base["unit"] = uid
            if (_has_key_anywhere(block.data, "plan_unit_id") or _block_uses_merge(block.text)
                    or set(body) != {"format", "owner_unit", "vocabulary", "contracts"}
                    or body.get("format") != TYPED_FORMAT or body.get("vocabulary") != OVERLAY_REF):
                ctx.report.add("C14", "typed_block_format", **base)
            check_block_comments(ctx, block, base)
            check_review_references(ctx, block, base)
            unit = ctx.corpus.units(doc).get(uid)
            if (unit is None or unit.data.get("unit_type") != "schema_contract"
                    or unit.data.get("owner_doc") != doc or block.start < unit.end
                    or text[unit.end:block.start].strip()):
                ctx.report.add("C03", "typed_block_owner_or_placement", **base)
            if (doc, uid) in seen:
                ctx.report.add("C03", "second_typed_block_for_owner_unit", **base)
            seen.add((doc, uid))
            contracts = body.get("contracts")
            if not isinstance(contracts, dict) or not contracts:
                ctx.report.add("C05", "typed_contracts_not_mapping", **base)
                continue
            for name, contract in contracts.items():
                ref = f"{doc}#{uid}/{name}"
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", str(name)) or not isinstance(contract, dict):
                    ctx.report.add("C05", "typed_contract_malformed", field=str(name), **base)
                    continue
                ctx.typed_contracts[ref] = contract
            pending.append((block, base, contracts))
    for block, base, contracts in pending:
        for name, contract in contracts.items():
            where = {**base, "command_id": f"contract:{name}"}
            if not isinstance(contract, dict):
                continue
            if set(contract) == {"fields"} and isinstance(contract["fields"], dict) and contract["fields"]:
                check_fields(ctx, contract["fields"], where, {})
            elif set(contract) == {"discriminator", "discriminator_source", "branches"}:
                selector, branches = contract["discriminator"], contract["branches"]
                if (contract["discriminator_source"] not in ("in_record", "external")
                        or not isinstance(selector, str) or not IDENTIFIER_RE.fullmatch(selector)
                        or not isinstance(branches, dict) or not branches):
                    ctx.report.add("C05", "typed_discriminator_malformed", **where)
                    continue
                for value, target in branches.items():
                    branch = contracts.get(target) if isinstance(target, str) else None
                    if (not isinstance(value, str) or not value or value != value.strip()
                            or not isinstance(branch, dict) or set(branch) != {"fields"}
                            or not isinstance(branch["fields"], dict) or not branch["fields"]):
                        ctx.report.add("C05", "typed_discriminator_branch_unresolved", field=str(value), **where)
                        continue
                    discriminator = branch["fields"].get(selector)
                    if (contract["discriminator_source"] == "in_record" or discriminator is not None) and (not isinstance(discriminator, dict)
                            or discriminator.get("type") != "const" or discriminator.get("value") != value
                            or discriminator.get("required") is not True or discriminator.get("nullable") is True):
                        ctx.report.add("C05", "typed_discriminator_branch_value_mismatch", field=str(value), **where)
            else:
                ctx.report.add("C05", "typed_contract_shape", **where)


def check_blocks(ctx: Context) -> dict[str, list[tuple[str, str]]]:
    rep = ctx.report
    defined: dict[str, list[tuple[str, str]]] = defaultdict(list)
    seen_owner_units: dict[str, str] = {}
    for doc in ctx.corpus.top_level_docs():
        text = ctx.corpus.text(doc)
        if text is None:
            continue
        # No textual prefilter: a quoted, escaped or spaced root key is found only by reading the
        # YAML of every fence (Sol r5).
        for block in find_blocks(text, doc):
            base = {"path": doc}
            check_evidence_lines(ctx, block.data, doc)
            if block.error is not None:
                rep.add("C14", "block_yaml_error", detail=f"line {block.line}: {block.error}", **base)
                continue
            if "plan_unit_id:" in block.text or _has_key_anywhere(block.data, "plan_unit_id"):
                rep.add("C14", "block_contains_plan_unit_id", detail=f"line {block.line}", **base)
            if _block_uses_merge(block.text):
                rep.add("C14", "block_yaml_merge_not_allowed", detail=f"line {block.line}", **base)
            body_guess = block.data.get(DEFS_ROOT_KEY) if isinstance(block.data, dict) else None
            block_base = {**base, "unit": str(body_guess.get("owner_unit", "")) if isinstance(body_guess, dict) else ""}
            check_block_comments(ctx, block, block_base)
            check_review_references(ctx, block, block_base)
            if not isinstance(block.data, dict) or set(block.data) != {"command_payload_definitions"} or not isinstance(block.data["command_payload_definitions"], dict):
                rep.add("C14", "block_top_level_malformed", detail=f"line {block.line}", **base)
                continue
            body = block.data["command_payload_definitions"]
            owner_unit = str(body.get("owner_unit", ""))
            base["unit"] = owner_unit
            for key in sorted(set(body) - BLOCK_KEYS):
                rep.add("C14", "block_unknown_key", detail=key, **base)
            if body.get("format") != FORMAT:
                rep.add("C14", "block_format", detail=str(body.get("format")), **base)
            if body.get("overlay") != OVERLAY_REF:
                rep.add("C14", "block_overlay_ref", detail=str(body.get("overlay")), **base)
            # C03 owner unit.
            units = ctx.corpus.units(doc)
            unit = units.get(owner_unit)
            if owner_unit in seen_owner_units:
                rep.add("C03", "second_block_for_owner_unit", detail=seen_owner_units[owner_unit], **base)
            seen_owner_units[owner_unit] = f"{doc}:{block.line}"
            if owner_unit not in ctx.owner_units:
                rep.add("C03", "owner_unit_not_in_map", **base)
            elif ctx.owner_units[owner_unit] != doc:
                rep.add("C03", "owner_unit_mapped_to_other_doc", detail=ctx.owner_units[owner_unit], **base)
            tokens: set[str] = set()
            if unit is None:
                rep.add("C03", "owner_unit_not_found_in_doc", **base)
            else:
                if unit.data.get("unit_type") != "command_contract":
                    rep.add("C03", "owner_unit_not_command_contract", detail=str(unit.data.get("unit_type")), **base)
                if unit.data.get("owner_doc") != doc:
                    rep.add("C03", "owner_unit_owner_doc_mismatch", detail=str(unit.data.get("owner_doc")), **base)
                # UCC-230 requires the block directly after the owner unit fence: a block that
                # starts before the owner ends is misplaced even though the slice between them
                # is empty.
                if block.start < unit.end or text[unit.end:block.start].strip():
                    rep.add("C03", "block_not_directly_after_owner_unit", detail=f"line {block.line}", **base)
                tokens = {str(t) for t in as_list(unit.data.get("preserved_exact_tokens"))}
            results = body.get("results") or {}
            if not isinstance(results, dict):
                rep.add("C14", "results_not_mapping", **base)
                results = {}
            for name in sorted(results, key=str):
                spec = results[name]
                where = {**base, "command_id": f"local:{name}"}
                if not isinstance(spec, dict) or set(spec) != {"fields"} or not isinstance(spec["fields"], dict) or not spec["fields"]:
                    rep.add("C05", "result_definition_malformed", **where)
                    continue
                check_fields(ctx, spec["fields"], where, results)
            definitions = body.get("definitions")
            if not isinstance(definitions, list):
                rep.add("C14", "definitions_not_list", **base)
                continue
            for definition in definitions:
                try:
                    check_definition(ctx, block, owner_unit, definition, results, defined)
                except ParseError:
                    raise
                except Exception as exc:  # noqa: BLE001 - a deterministic finding, never a traceback
                    cmd = definition.get("command_id") if isinstance(definition, dict) else None
                    rep.add("C00", "internal_error", doc, command_id=str(cmd) if cmd else "", unit=owner_unit,
                            detail=internal_detail("check_definition", exc))
                if isinstance(definition, dict) and isinstance(definition.get("command_id"), str) and unit is not None:
                    if definition["command_id"] not in tokens:
                        rep.add("C03", "command_not_in_owner_unit_preserved_exact_tokens", command_id=definition["command_id"], **base)
    return defined


def internal_detail(check: str, exc: BaseException) -> str:
    """A deterministic one-line description of an unexpected exception inside a check."""
    return f"{check}: {type(exc).__name__}: {' '.join(str(exc).split())}"


class _AliasSpanLoader(yaml.SafeLoader):
    """SafeLoader that records which mapping keys have a YAML alias as their value.

    The composer resolves an alias to the anchored node itself, so that node's marks describe the
    anchor's site, not the alias use; a field span built from them would point into another key
    (T232). compose_mapping_node composes each value with its key node as ``index``. A key alias
    reuses one key node in several parent mappings, so an alias-valued key is recorded as its
    (parent mapping, key) occurrence, not the key node alone (T242).
    """

    def __init__(self, stream: str) -> None:
        super().__init__(stream)
        self.alias_value_keys: set[tuple[int, int]] = set()
        # Scalar events/nodes start at properties; scanner tokens start at the value.
        # Block tokens also include their header comment, so skip the complete header.
        self.scalar_value_starts: dict[int, int] = {}
        for token in yaml.scan(stream):
            if isinstance(token, yaml.tokens.ScalarToken):
                self.scalar_value_starts[token.end_mark.index] = scalar_value_start(stream, token)

    def compose_node(self, parent: yaml.Node | None, index: yaml.Node | int | None) -> yaml.Node:
        if self.check_event(yaml.AliasEvent) and isinstance(index, yaml.Node):
            node = super().compose_node(parent, index)
            self.alias_value_keys.add((id(parent), id(index)))
            return node
        node = super().compose_node(parent, index)
        if isinstance(node, yaml.ScalarNode):
            # An implicit empty scalar has no value token and contributes no source text.
            node.value_start = self.scalar_value_starts.get(node.end_mark.index, node.end_mark.index)
        return node


def _compose_unit_fence(text: str) -> tuple[yaml.Node | None, set[tuple[int, int]]]:
    """(root node, (parent mapping, key) occurrences whose value is an alias) of one YAML document."""
    loader = _AliasSpanLoader(text)
    try:
        return loader.get_single_node(), loader.alias_value_keys
    finally:
        loader.dispose()


def _value_spans(node: yaml.Node, left: int, right: int) -> Iterator[tuple[int, int]]:
    """Physical source spans of a field value's own scalar nodes (T243).

    A collection's outer bounds include comments and the whitespace between items; a line hint
    must land on a value token's own text, never properties or a header comment (T245).
    An alias resolves to the anchored
    node, whose marks describe the anchor's site: that span counts only when the anchor lies
    physically inside this field's own source bounds (left, right), never when it sits in
    another key. Shared nodes are visited once, so an alias cycle cannot loop the walk.
    """
    seen: set[int] = set()

    def walk(current: yaml.Node) -> Iterator[tuple[int, int]]:
        if id(current) in seen:
            return
        seen.add(id(current))
        if isinstance(current, yaml.ScalarNode):
            if left <= current.value_start and current.end_mark.index <= right:
                yield (current.value_start, current.end_mark.index)
        elif isinstance(current, yaml.SequenceNode):
            for item in current.value:
                yield from walk(item)
        elif isinstance(current, yaml.MappingNode):
            for key, value in current.value:
                yield from walk(key)
                yield from walk(value)

    yield from walk(node)


def check_evidence_lines(ctx: Context, value: Any = None, doc: str = CATALOG) -> None:
    """Check all evidence records with line hints, including nested definition records."""
    outside_map = value is None
    spans: dict[tuple[str, str, str], list[tuple[int, int]]] = {}

    def source_spans(evidence: dict[str, Any], text: str) -> list[tuple[int, int]]:
        target = str(evidence["doc"])
        uid = str(evidence.get("unit", ""))
        field = str(evidence.get("field", "canonical_text"))
        key = (target, uid, field)
        if key not in spans:
            allowed = [(0, len(text))]
            if uid:
                allowed = []
                unit = ctx.corpus.units(target).get(uid)
                if unit:
                    match = PLAN_UNIT_FENCE_PATTERN.match(text, unit.start)
                    root, aliased = _compose_unit_fence(match.group(1)) if match else (None, set())
                    if isinstance(root, yaml.MappingNode):
                        for name, node in root.value:
                            if name.value == field:
                                if (id(root), id(name)) in aliased:
                                    # T232: the value is an alias, so the resolved node's marks
                                    # describe the anchor's site in another key, not this field;
                                    # refuse the hint instead of accepting the anchor's line.
                                    continue
                                allowed.extend((match.start(1) + start, match.start(1) + end)
                                               for start, end in _value_spans(node, node.start_mark.index,
                                                                              node.end_mark.index))
            map_unit = ctx.catalog_units.get(MAP_UNIT)
            if outside_map and target == CATALOG and map_unit:
                allowed = [(left, right) for start, end in allowed
                           for left, right in ((start, min(end, map_unit.start)),
                                               (max(start, map_unit.end), end)) if left < right]
            spans[key] = allowed
        return spans[key]

    sources: dict[str, tuple[str, list[int]]] = {}

    def matches_hint(evidence: dict[str, Any]) -> bool:
        line = evidence["line"]
        words = str(evidence["quote"]).split()
        if not isinstance(line, int) or isinstance(line, bool) or line < 1 or not words:
            return False
        target = str(evidence["doc"])
        if target not in sources:
            text = ctx.corpus.text(target) or ""
            sources[target] = text, [-1, *(m.start() for m in re.finditer("\n", text)), len(text)]
        text, breaks = sources[target]
        if line >= len(breaks):
            return False
        first, last = breaks[line - 1] + 1, breaks[line]
        pattern = re.compile(r"\s+".join(re.escape(word) for word in words))
        for start, end in source_spans(evidence, text):
            # Start inside both the hinted line and the scalar value. An earlier match
            # (such as one starting in an anchor name) must not consume an eligible start.
            start = max(start, first)
            if start < min(last, end):
                match = pattern.search(text, start, end)
                if match is not None and match.start() < last:
                    return True
        return False

    def walk(value: Any, doc: str) -> None:
        if isinstance(value, list):
            for child in value:
                walk(child, doc)
        elif isinstance(value, dict):
            if "line" in value and "doc" in value and "quote" in value and not matches_hint(value):
                ctx.report.add("C05", "evidence_line_mismatch", path=doc,
                               detail=f"{value['doc']}:{value['line']}: {value['quote']}")
            for child in value.values():
                walk(child, doc)
    walk(ctx.map if value is None else value, doc)


def run_check(corpus: Corpus) -> dict[str, Any]:
    report = Report()
    ctx = load_context(corpus, report)
    for phase in (check_evidence_lines, check_map, compute_expected):
        try:
            phase(ctx)
        except ParseError:
            raise
        except Exception as exc:  # noqa: BLE001 - a deterministic finding, never a traceback
            report.add("C00", "internal_error", CATALOG, detail=internal_detail(phase.__name__, exc))
    try:
        check_typed_blocks(ctx)
    except ParseError:
        raise
    except Exception as exc:  # noqa: BLE001 - deterministic, never a traceback
        report.add("C00", "internal_error", "", detail=internal_detail("check_typed_blocks", exc))
    defined: dict[str, list[tuple[str, str]]] = {}
    try:
        defined = check_blocks(ctx)
    except ParseError:
        raise
    except Exception as exc:  # noqa: BLE001 - a deterministic finding, never a traceback
        report.add("C00", "internal_error", "", detail=internal_detail("check_blocks", exc))

    # C02 coverage.
    missing_by_unit: dict[str, int] = defaultdict(int)
    try:
        for cmd in sorted(ctx.expected):
            places = defined.get(cmd, [])
            target = route_for(ctx, cmd)
            doc = ctx.owner_units.get(target or "", "")
            if not places:
                if cmd in ctx.contested:
                    continue
                missing_by_unit[target or "unrouted"] += 1
                report.add("C02", "missing_definition", doc or CATALOG, command_id=cmd, unit=target or "")
            elif len(places) > 1:
                report.add("C02", "duplicate_definition", CATALOG, command_id=cmd,
                           detail="; ".join(f"{p}#{u}" for p, u in sorted(places)))
        for cmd in sorted(defined):
            if cmd not in ctx.expected and cmd not in ctx.non_def and cmd not in ctx.excluded:
                report.add("C02", "unexpected_definition", defined[cmd][0][0], command_id=cmd, unit=defined[cmd][0][1])
    except Exception as exc:  # noqa: BLE001 - a deterministic finding, never a traceback
        report.add("C00", "internal_error", CATALOG, detail=internal_detail("coverage", exc))

    findings = sorted(report.findings, key=Finding.sort_key)
    errors = [f.as_dict() for f in findings if f.code not in WARNING_CODES]
    warnings = [f.as_dict() for f in findings if f.code in WARNING_CODES]
    by_code: dict[str, int] = defaultdict(int)
    for f in findings:
        by_code[CODE_NAMES[f.code]] += 1
    contested = [
        {
            "command_id": cmd,
            "question_id": str(entry.get("question_id")),
            "reason": str(entry.get("reason")),
            "defined": cmd in defined,
        }
        for cmd, entry in sorted(ctx.contested.items())
    ]
    return {
        "check": "command-payload-defs",
        "format": FORMAT,
        "status": "fail" if errors else "pass",
        "counts": {
            "expected_commands": len(ctx.expected),
            "defined_expected_commands": len([c for c in ctx.expected if c in defined]),
            "missing_definitions": sum(missing_by_unit.values()),
            "contested_commands": len(ctx.contested),
            "non_definition_tokens": len(ctx.non_def),
            "owner_units": len(ctx.owner_units),
            "gap_fields": sum(ctx.gap_fields.values()),
            "judgments": sum(ctx.judgments.values()),
            "errors": len(errors),
            "warnings": len(warnings),
            "outside_range_commands": len(ctx.external_commands),
            "typed_contracts": len(ctx.typed_contracts),
            "unresolved_tokens": len(as_list(ctx.map.get("unresolved_tokens"))),
        },
        "findings_by_code": dict(sorted(by_code.items())),
        "missing_by_owner_unit": dict(sorted(missing_by_unit.items())),
        "gap_fields_by_doc": dict(sorted(ctx.gap_fields.items())),
        "judgments_by_doc": dict(sorted(ctx.judgments.items())),
        "contested": contested,
        "unresolved_tokens": as_list(ctx.map.get("unresolved_tokens")),
        "errors": errors,
        "warnings": warnings,
    }


def render_text(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        f"command-payload-defs: {result['status']}",
        "expected {expected_commands}; defined {defined_expected_commands}; missing {missing_definitions}; "
        "contested {contested_commands}; non-definition tokens {non_definition_tokens}; owner units {owner_units}; "
        "gap fields {gap_fields}; judgments {judgments}; errors {errors}; warnings {warnings}".format(**counts),
        "findings by code: " + (", ".join(f"{k}={v}" for k, v in result["findings_by_code"].items()) or "none"),
        "missing by owner unit: " + (", ".join(f"{k}={v}" for k, v in result["missing_by_owner_unit"].items()) or "none"),
        "gap fields by doc: " + (", ".join(f"{k}={v}" for k, v in result["gap_fields_by_doc"].items()) or "none"),
        "judgments by doc: " + (", ".join(f"{k}={v}" for k, v in result["judgments_by_doc"].items()) or "none"),
    ]
    lines.append("contested:" + ("" if result["contested"] else " none"))
    for entry in result["contested"]:
        lines.append(f"  {entry['command_id']} {entry['question_id']} defined={str(entry['defined']).lower()}: {entry['reason']}")
    for title, rows in (("errors", result["errors"]), ("warnings", result["warnings"])):
        lines.append(f"{title}:" + ("" if rows else " none"))
        for row in rows:
            extra = " ".join(f"{k}={row[k]}" for k in ("command_id", "unit", "field", "detail") if k in row)
            lines.append(f"  {row['code']} {row['kind']} {row['path']} {extra}".rstrip())
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------
# Self-test fixtures (in memory; no repository reads)

ROW_GROUPS = [
    ("UCC-049", "UCC-053", [("capability_snapshot_ref", "domain_action")], ["container_ref", "image_ref", "compose_project_ref", "kubernetes_context", "namespace"]),
    ("UCC-054", "UCC-055", [("repo_id", "always"), ("worktree_lifecycle_state", "mutating")], ["worktree_id", "branch_ref", "safe_point_id"]),
    ("UCC-056", "UCC-060", [("thread_id", "always")], ["message_id", "context_lens_mode", "worktree_id", "usage_detail_ref", "context_projection_ref"]),
    ("UCC-061", "UCC-065", [], ["browser_session_id", "preview_subject_ref", "selection_ref", "screenshot_ref", "agent_share_scope"]),
    ("UCC-066", "UCC-072", [], ["terminal_session_id", "pane_id", "dev_session_id", "command_ref", "layout_target"]),
    ("UCC-073", "UCC-076", [("thread_id", "always")], ["message_id", "code_block_id", "checkpoint_ref", "activity_dimension"]),
    ("UCC-077", "UCC-083", [("thread_id", "always")], ["debug_session_id", "web_operation_id", "slash_command_id", "route_target", "provider_route_ref"]),
    ("UCC-084", "UCC-088", [], ["memory_item_id", "artifact_id", "ledger_ref", "query_session_id", "replacement", "index_scope"]),
    ("UCC-089", "UCC-095", [("run_id", "always"), ("blocked_sequence", "always"), ("allowed_action_id", "always")], ["node_id", "attempt_id", "safe_point_id", "baseline_ref", "permission_carry_ref"]),
    ("UCC-096", "UCC-100", [], ["goal_id", "thread_id", "planning_session_id", "plan_pack_ref", "plan_compile_run_id", "history_query_ref", "target_identity_ref"]),
    ("UCC-101", "UCC-105", [], ["image_ref", "teach_session_id", "notification_destination_id", "sound_asset_id", "settings_key", "host_capability_ref", "host_profile_id"]),
]
COMMON_OPTIONAL_TYPES: dict[str, dict[str, Any]] = {
    "route_target": {"type": "contract", "ref": "Primitive:RouteTarget"},
    "OpenSubject": {"type": "contract", "ref": "Primitive:OpenSubject"},
    "project_id": {"type": "id"}, "repo_id": {"type": "id"}, "worktree_id": {"type": "id"},
    "run_id": {"type": "id"}, "attempt_id": {"type": "id"}, "node_id": {"type": "id"}, "thread_id": {"type": "id"},
    "usage_event_ref": {"type": "ref"}, "usage_record_id": {"type": "id"}, "provider_attempt_ref": {"type": "ref"},
    "tool_call_id": {"type": "id"}, "trace_ref": {"type": "ref"}, "receipt_ref": {"type": "ref"},
    "receipt_refs": {"type": "list", "item": {"type": "ref"}}, "raw_payload_ref": {"type": "ref"},
    "query_session_id": {"type": "id"}, "selection_ref": {"type": "ref"}, "confirmation_ref": {"type": "ref"},
    "idempotency_key": {"type": "string", "constraints": {"max_length": 256}},
}


def fixture_overlay(error_codes: list[str] | None = None) -> str:
    codes = error_codes or ["invalid_route", "unknown_command", "invalid_args", "permission_denied",
                            "blocked_state_required", "stale_projection", "handler_unavailable", "internal_error"]
    optional = ", ".join(f"`{n}[]?`" if n == "receipt_refs" else f"`{n}?`" for n in COMMON_OPTIONAL_TYPES)
    lines = [
        f"### {OVERLAY_HEADING}",
        "",
        "Common fields for every covered row:",
        "",
        "- `command_id`: every concrete current `cmd.*` token.",
        "- `payload_required`: `dispatch_id`, `command_id`, `source_surface`, `actor_ref`, and the row-specific identity listed below.",
        f"- `payload_optional`: {optional}, and family-specific args defined by the owner-doc definition that UCC-230 names.",
        "- `result_fields`: CV-333.",
        "- `error_codes`: closed to " + ", ".join(f"`{c}`" for c in codes) + "; family owners may narrow.",
        "- `disabled_reason_codes`: closed to " + ", ".join(f"`{c}`" for c in OVERLAY_DISABLED_REASON_CODES) + ".",
        "- `owner_doc_ref`: the owner-doc definition unit that UCC-230 names for the command.",
        "",
        "| Rows | Family owner reference | Row-specific required identity |",
        "|---|---|---|",
    ]
    for first, last, required, optional_names in ROW_GROUPS:
        cell = ", ".join([f"`{n}?`" for n in optional_names] + [f"`{n}`" for n, _ in required])
        tail = "; pre-attempt blocked rows MUST NOT fabricate an `attempt_id`." if first == "UCC-089" else " for the concrete command."
        lines.append(f"| `{first}` through `{last}` | owner | {cell}{tail} |")
    lines.append("| `UCC-106` | Onboarding | Not applicable: `pm.product_onboarding.action_request.v2`. |")
    lines.append("")
    return "\n".join(lines)


def fence(data: Any) -> str:
    return "```yaml\n" + yaml.safe_dump(data, sort_keys=False, width=1000).rstrip("\n") + "\n```\n"


FIXTURE_MUTATING = {
    "commands": [{"command_id": "cmd.git.worktree.create",
                  "evidence": {"doc": CATALOG, "unit": "UCC-054", "field": "canonical_text",
                               "quote": "cmd.git.worktree.create creates a new git worktree"}}],
    "not_mutating": [{"command_id": "cmd.git.worktree.request_prune",
                      "evidence": {"doc": CATALOG, "unit": "UCC-054", "field": "canonical_text",
                                   "quote": "cmd.git.worktree.request_prune requests a prune without mutating the worktree"}}],
}
FIXTURE_APPROVE_EXEMPTION = {"decision": "DL-341", "condition": "required_when", "branch_field": "approval_kind",
                             "exempt_branch": "chat_tool", "reason": "fixture: the chat-tool branch has no blocked episode"}


def fixture_map() -> dict[str, Any]:
    mapping = _fixture_map_base()
    for group in mapping["row_groups"]:
        for entry in group["required_identity"]:
            if entry["when"] == "mutating":
                entry.update(copy.deepcopy(FIXTURE_MUTATING))
    return mapping


def _fixture_map_base() -> dict[str, Any]:
    return {
        "format": FORMAT,
        "type_vocabulary": list(TYPE_VOCABULARY),
        "literal_default_forbidden_types": list(LITERAL_DEFAULT_FORBIDDEN_TYPES),
        "constraint_keys": list(CONSTRAINT_KEYS),
        "conditional_keys": list(CONDITIONAL_KEYS),
        "error_narrowing": copy.deepcopy(ERROR_NARROWING),
        "envelope": {
            "required_not_restated": ["dispatch_id", "command_id", "source_surface", "actor_ref"],
            "common_optional": copy.deepcopy(COMMON_OPTIONAL_TYPES),
        },
        "row_groups": [
            {"id": f"{a}..{b}", "first": a, "last": b,
             "required_identity": [{"field": n, "when": w} for n, w in req], "optional_identity": list(opt)}
            for a, b, req, opt in ROW_GROUPS
        ],
        "pre_attempt_admissible": {"field": "attempt_id", "commands": ["cmd.runtime.approve", "cmd.runtime.start_fresh_attempt"], "source": "fixture"},
        "owners": {
            "units": {
                "CRAU-115": "Plans/Containers_Registry_and_Unraid.md",
                "CRAU-116": "Plans/Containers_Registry_and_Unraid.md",
                "EP-236": "Plans/Executor_Protocol.md",
                "ACD-637": "Plans/assistant-chat-design.md",
                "ACD-638": "Plans/assistant-chat-design.md",
                "W-095": "Plans/WorktreeGitImprovement.md",
                "AMS-141": "Plans/assistant-memory-subsystem.md",
            },
            "routes": [
                {"row_group": "UCC-049..UCC-053", "namespace": "docker", "unit": "CRAU-115"},
                {"row_group": "UCC-101..UCC-105", "namespace": "docker", "unit": "CRAU-116"},
                {"row_group": "UCC-089..UCC-095", "namespace": "runtime", "unit": "EP-236"},
                {"row_group": "UCC-056..UCC-060", "namespace": "chat", "unit": "ACD-637"},
                {"row_group": "UCC-073..UCC-076", "namespace": "chat", "unit": "ACD-638"},
                {"row_group": "UCC-054..UCC-055", "namespace": "git.worktree", "unit": "W-095"},
                {"row_group": "UCC-084..UCC-088", "namespace": "chat.memory", "unit": "AMS-141"},
            ],
            "exceptions": [],
        },
        "prose_unit_resolution": [{"unit": "UCC-105", "adds": ["cmd.docker.run"], "covers": [], "basis": "fixture"}],
        "non_definition_tokens": [
            {"token": "cmd.docker.logs", "disposition": "compatibility_alias", "targets": ["cmd.docker.container.view_logs"],
             "evidence": {"doc": CATALOG, "unit": "UCC-049", "field": "compatibility_only_notes", "quote": "cmd.docker.logs is a compatibility alias"}},
            {"token": "cmd.terminal.split_pane", "disposition": "retired",
             "evidence": {"doc": CATALOG, "unit": "UCC-067", "field": "stale_retired_dispositions", "quote": "the detach and pane rows retire"}},
        ],
        "owner_state_code_map": [{"owner_state": "dirty_worktree", "maps_to": "blocked_state_required", "sources": ["fixture"]},
                                 {"owner_state": "maintenance_cutoffs_pending", "maps_to": "not_configured", "sources": ["fixture DL-403"]}],
        "identity_exemptions": [
            {"command_id": "cmd.runtime.open_queue_analysis", "field": "blocked_sequence", "decision": "DL-333", "reason": "fixture"},
            {"command_id": "cmd.runtime.open_queue_analysis", "field": "allowed_action_id", "decision": "DL-333", "reason": "fixture"},
            {"command_id": "cmd.runtime.approve", "field": "allowed_action_id", **FIXTURE_APPROVE_EXEMPTION},
            {"command_id": "cmd.runtime.approve", "field": "blocked_sequence", **FIXTURE_APPROVE_EXEMPTION},
        ],
        "identity_aliases": [
            {"row_group": "UCC-084..UCC-088", "overlay_name": "memory_item_id", "canon_name": "gist_id", "decision": "DL-341",
             "evidence": {"doc": CATALOG, "unit": "UCC-084", "field": "canonical_text", "quote": "cmd.chat.memory.verify takes { project_id, gist_id }"}},
        ],
        "contested": [{"command_id": "cmd.chat.worktree.bind_existing", "question_id": "fixture-q", "reason": "fixture"}],
    }


FIXTURE_UNIT_EXTRAS: dict[str, dict[str, Any]] = {
    "UCC-049": {
        "preserved_exact_tokens": ["cmd.docker.image.tag", "cmd.docker.container.view_logs", "cmd.docker.logs"],
        "compatibility_only_notes": ["cmd.docker.logs is a compatibility alias for cmd.docker.container.view_logs."],
        "stale_retired_dispositions": [],
    },
    "UCC-054": {"preserved_exact_tokens": ["cmd.git.worktree.create", "cmd.git.worktree.request_prune"],
                "canonical_text": ("cmd.git.worktree.create creates a new git worktree. cmd.git.worktree.request_prune requests a prune "
                                   "without mutating the worktree.")},
    "UCC-058": {"preserved_exact_tokens": ["cmd.chat.worktree.bind_existing"]},
    "UCC-067": {
        "preserved_exact_tokens": ["cmd.terminal.split_pane"],
        "stale_retired_dispositions": ["Amended 2026-10-09 (DL-181): the detach and pane rows retire; replacements in UCC-201."],
    },
    "UCC-073": {"preserved_exact_tokens": ["cmd.chat.copy_message"],
                "canonical_text": "cmd.chat.copy_message copies one message of a conversation named by conversation_id."},
    "UCC-084": {"preserved_exact_tokens": ["cmd.chat.memory.verify"],
                "canonical_text": "cmd.chat.memory.verify takes { project_id, gist_id } and verifies one gist."},
    "UCC-089": {"preserved_exact_tokens": ["cmd.runtime.*", "cmd.runtime.approve", "cmd.runtime.start_fresh_attempt"]},
    "UCC-091": {"preserved_exact_tokens": ["cmd.runtime.open_queue_analysis"]},
    "UCC-105": {"preserved_exact_tokens": ["cmd.docker.*"], "canonical_text": "Registered ids include cmd.docker.run."},
}


def canon(source: str = "fixture canon") -> dict[str, Any]:
    return {"provenance": "canon", "source": source}


def fixture_definitions() -> dict[str, dict[str, Any]]:
    std = ["invalid_args", "permission_denied", "handler_unavailable", "internal_error"]
    defs = {
        "cmd.docker.image.tag": {
            "command_id": "cmd.docker.image.tag", "ucc_units": ["UCC-049"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "image_ref": {"type": "ref", "required": True, "default": "none", **canon()},
                "capability_snapshot_ref": {"type": "ref", "required": True, "default": "none", **canon()},
                "new_tag": {"type": "string", "required": True, "default": "none", "constraints": {"min_length": 1, "max_length": 256},
                            "provenance": "gap", "gap_note": "no field carried the new tag"},
                "mode": {"type": "enum", "values": ["move", "copy"], "required": False, "default": "copy", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "local:DockerImageTagResultV1"},
            "error_codes": std + ["stale_projection"], "disabled_reason_codes": ["stale_projection"], "aliases": [],
            "judgments": [
                {"key": "owner_request", "choice": "none", "gap_note": "fixture: no typed owner request exists"},
                {"key": "omitted:target_repository", "choice": "omitted", "gap_note": "fixture: a tag stays in the source repository"},
            ],
        },
        "cmd.docker.container.view_logs": {
            "command_id": "cmd.docker.container.view_logs", "ucc_units": ["UCC-049"], "command_kind": "navigation_wrapper",
            "response_kind": "local_projection",
            "args": {
                "container_ref": {"type": "ref", "required": True, "default": "none", **canon()},
                "route_target": {"type": "contract", "ref": "Primitive:RouteTarget", "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "none"},
            "error_codes": ["invalid_route"] + std, "disabled_reason_codes": ["unreachable"],
            "aliases": [{"command_id": "cmd.docker.logs", "kind": "compatibility_alias", "source": "fixture UCC-049"}],
        },
        "cmd.docker.run": {
            "command_id": "cmd.docker.run", "ucc_units": ["UCC-105"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {"image_ref": {"type": "ref", "required": True, "default": "none", **canon()}},
            "owner_request": "Plans/fixture_contracts.schema.json#/$defs/DockerRunRequestV1",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection"], "disabled_reason_codes": ["unreachable"], "aliases": [],
        },
        "cmd.runtime.approve": {
            "command_id": "cmd.runtime.approve", "ucc_units": ["UCC-089"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "run_id": {"type": "id", "required": True, "default": "none", **canon()},
                "approval_kind": {"type": "enum", "values": ["node", "chat_tool"], "required": True, "default": "none",
                                  "provenance": "gap", "gap_note": "fixture: canon's node branch carries no discriminator"},
                "blocked_sequence": {"type": "integer", "required": False, "default": "none", "constraints": {"minimum": 0},
                                     "required_when": {"field": "approval_kind", "in": ["node"]},
                                     "forbidden_when": {"field": "approval_kind", "in": ["chat_tool"]}, **canon()},
                "allowed_action_id": {"type": "id", "required": False, "default": "none",
                                      "required_when": {"field": "approval_kind", "in": ["node"]},
                                      "forbidden_when": {"field": "approval_kind", "in": ["chat_tool"]}, **canon()},
                "node_id": {"type": "id", "required": False, "default": "none",
                            "required_when": {"field": "approval_kind", "in": ["node"]}, **canon()},
                "tool_id": {"type": "id", "required": False, "default": "none",
                            "required_when": {"field": "approval_kind", "in": ["chat_tool"]}, **canon()},
                "attempt_id": {"type": "id", "required": False, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection", "blocked_state_required"], "disabled_reason_codes": ["blocked_state_required"], "aliases": [],
            "identity_exemptions": [
                {"field": "blocked_sequence", "decision": "DL-341", "reason": "fixture"},
                {"field": "allowed_action_id", "decision": "DL-341", "reason": "fixture"},
            ],
        },
        "cmd.runtime.start_fresh_attempt": {
            "command_id": "cmd.runtime.start_fresh_attempt", "ucc_units": ["UCC-089"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "run_id": {"type": "id", "required": True, "default": "none", **canon()},
                "blocked_sequence": {"type": "integer", "required": True, "default": "none", **canon()},
                "allowed_action_id": {"type": "id", "required": True, "default": "none", **canon()},
                "attempt_id": {"type": "id", "required": False, "default": "none", **canon()},
                "baseline_target": {"type": "enum", "values": ["safe_point", "historical_commit", "worktree_head"], "required": False, "default": "none", **canon()},
                "safe_point_id": {"type": "id", "required": False, "default": "none", "required_when": {"field": "baseline_target", "in": ["safe_point"]}, **canon()},
                "idempotency_key": {"type": "string", "required": True, "default": "none", "constraints": {"max_length": 256}, **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection", "blocked_state_required"], "disabled_reason_codes": ["blocked_state_required"], "aliases": [],
        },
        "cmd.runtime.open_queue_analysis": {
            "command_id": "cmd.runtime.open_queue_analysis", "ucc_units": ["UCC-091"], "command_kind": "navigation_wrapper",
            "response_kind": "local_projection",
            "args": {
                "run_id": {"type": "id", "required": True, "default": "none", **canon()},
                "scheduler_pass_id": {"type": "id", "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "none"},
            "error_codes": ["invalid_route", "blocked_state_required"] + std, "disabled_reason_codes": ["unsupported"], "aliases": [],
            "identity_exemptions": [
                {"field": "blocked_sequence", "decision": "DL-333", "reason": "fixture"},
                {"field": "allowed_action_id", "decision": "DL-333", "reason": "fixture"},
            ],
        },
        "cmd.chat.copy_message": {
            "command_id": "cmd.chat.copy_message", "ucc_units": ["UCC-073"], "command_kind": "shell_view",
            "response_kind": "local_projection",
            "args": {
                "thread_id": {"type": "id", "required": True, "default": "none", **canon()},
                "message_id": {"type": "id", "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "none"},
            "error_codes": list(std), "disabled_reason_codes": ["unsupported"], "aliases": [],
        },
        "cmd.git.worktree.create": {
            "command_id": "cmd.git.worktree.create", "ucc_units": ["UCC-054"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "repo_id": {"type": "id", "required": True, "default": "none", **canon()},
                "worktree_lifecycle_state": {"type": "enum", "values": ["reserved", "active", "blocked_preserved", "released", "orphaned"],
                                             "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection"], "disabled_reason_codes": ["not_configured"], "aliases": [],
        },
        "cmd.git.worktree.request_prune": {
            "command_id": "cmd.git.worktree.request_prune", "ucc_units": ["UCC-054"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "repo_id": {"type": "id", "required": True, "default": "none", **canon()},
                "worktree_id": {"type": "id", "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection"], "disabled_reason_codes": ["not_configured"], "aliases": [],
        },
        "cmd.chat.memory.verify": {
            "command_id": "cmd.chat.memory.verify", "ucc_units": ["UCC-084"], "command_kind": "domain_action",
            "response_kind": "owner_operation",
            "args": {
                "project_id": {"type": "id", "required": True, "default": "none", **canon()},
                "gist_id": {"type": "id", "required": True, "default": "none", **canon()},
            },
            "owner_request": "none",
            "result": {"response": RESPONSE_SCHEMA, "owner_result": "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"},
            "error_codes": std + ["stale_projection"], "disabled_reason_codes": ["not_configured"], "aliases": [],
        },
    }
    return defs


FIXTURE_BLOCKS = {
    "CRAU-115": ("Plans/Containers_Registry_and_Unraid.md", ["cmd.docker.image.tag", "cmd.docker.container.view_logs"]),
    "CRAU-116": ("Plans/Containers_Registry_and_Unraid.md", ["cmd.docker.run"]),
    "EP-236": ("Plans/Executor_Protocol.md", ["cmd.runtime.approve", "cmd.runtime.start_fresh_attempt", "cmd.runtime.open_queue_analysis"]),
    "ACD-638": ("Plans/assistant-chat-design.md", ["cmd.chat.copy_message"]),
    "W-095": ("Plans/WorktreeGitImprovement.md", ["cmd.git.worktree.create", "cmd.git.worktree.request_prune"]),
    "AMS-141": ("Plans/assistant-memory-subsystem.md", ["cmd.chat.memory.verify"]),
}


@dataclass
class Fixture:
    map: dict[str, Any] = field(default_factory=fixture_map)
    units: dict[str, dict[str, Any]] = field(default_factory=lambda: copy.deepcopy(FIXTURE_UNIT_EXTRAS))
    definitions: dict[str, dict[str, Any]] = field(default_factory=fixture_definitions)
    blocks: dict[str, tuple[str, list[str]]] = field(default_factory=lambda: copy.deepcopy(FIXTURE_BLOCKS))
    owner_unit_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    results: dict[str, dict[str, Any]] = field(default_factory=lambda: {"CRAU-115": {"DockerImageTagResultV1": {"fields": {
        "image_ref": {"type": "ref", "required": True, "default": "none", "provenance": "gap", "gap_note": "the tagged image"}}}}})
    block_extra: dict[str, dict[str, Any]] = field(default_factory=dict)
    raw_block_suffix: dict[str, str] = field(default_factory=dict)
    raw_block_replace: dict[str, list[tuple[str, str]]] = field(default_factory=dict)
    between_unit_and_block: dict[str, str] = field(default_factory=dict)
    block_before_unit: dict[str, str] = field(default_factory=dict)
    error_codes: list[str] | None = None
    schema_enum: list[str] | None = None
    catalog_kinds: list[tuple[str, str]] = field(default_factory=lambda: [("cmd.docker.image.tag", "domain_action")])
    map_unit_present: bool = True
    doc_suffix: dict[str, str] = field(default_factory=dict)

    def files(self) -> dict[str, str]:
        out: dict[str, str] = {}
        parts = ["# UI Command Catalog (fixture)", "", "### 2.5A Docker", "", "| Command ID | Label | command_kind |", "|---|---|---|"]
        parts += [f"| `{cmd}` | label | `{kind}` |" for cmd, kind in self.catalog_kinds]
        parts += ["", fixture_overlay(self.error_codes)]
        if self.map_unit_present:
            parts += [f"### {MAP_UNIT} - Strict Schema Overlay Owner Definition Map", "",
                      fence({"plan_unit_id": MAP_UNIT, "unit_type": "schema_contract", "owner_doc": CATALOG, MAP_KEY: self.map})]
        parts += ["## PlanUnits", ""]
        for n in range(49, 106):
            uid = f"UCC-{n:03d}"
            data = {"plan_unit_id": uid, "unit_type": "requirement", "owner_doc": CATALOG, "preserved_exact_tokens": []}
            data.update(copy.deepcopy(self.units.get(uid, {})))
            parts += [f"### {uid} - fixture", "", fence(data)]
        out[CATALOG] = "\n".join(parts) + self.doc_suffix.get(CATALOG, "")

        docs: dict[str, list[str]] = defaultdict(list)
        docs["Plans/Executor_Protocol.md"] += ["# Executor (fixture)", "", "### EP-200 - recovery result", "",
                                               fence({"plan_unit_id": "EP-200", "unit_type": "contract", "owner_doc": "Plans/Executor_Protocol.md"})]
        for uid, (doc, cmds) in self.blocks.items():
            unit = {"plan_unit_id": uid, "unit_type": "command_contract", "owner_doc": doc, "preserved_exact_tokens": list(cmds)}
            unit.update(self.owner_unit_overrides.get(uid, {}))
            body: dict[str, Any] = {"format": FORMAT, "owner_unit": uid, "overlay": OVERLAY_REF,
                                    "definitions": [self.definitions[c] for c in cmds if c in self.definitions]}
            if uid in self.results:
                body["results"] = self.results[uid]
            body.update(self.block_extra.get(uid, {}))
            block = fence({"command_payload_definitions": body})
            if uid in self.raw_block_suffix:
                block = block.replace("\n```\n", "\n" + self.raw_block_suffix[uid] + "\n```\n")
            for old, new in self.raw_block_replace.get(uid, []):
                assert block.count(old) == 1, (uid, old)
                block = block.replace(old, new)
            if uid in self.block_before_unit:
                # The definitions block placed before its owner unit fence (the value is the
                # text between the block and the unit).
                docs[doc] += [f"### {uid} - typed payload definitions", "", block,
                              self.block_before_unit[uid], fence(unit).rstrip("\n")]
            else:
                docs[doc] += [f"### {uid} - typed payload definitions", "", fence(unit).rstrip("\n"),
                              self.between_unit_and_block.get(uid, ""), block]
        for doc, parts_ in docs.items():
            out[doc] = "\n".join(parts_) + self.doc_suffix.get(doc, "")
        for doc, suffix in self.doc_suffix.items():
            if doc not in out:
                out[doc] = "# Probe document (fixture)\n" + suffix
        out[DECISION_LOG] = ("# Decision Log (fixture)\n\n### DL-333 - fixture\n\n" + fence({"plan_unit_id": "DL-333", "unit_type": "decision"})
                             + "\n### DL-341 - fixture\n\n" + fence({"plan_unit_id": "DL-341", "unit_type": "decision"}))
        enum = self.schema_enum or ["invalid_route", "unknown_command", "invalid_args", "permission_denied",
                                    "blocked_state_required", "stale_projection", "handler_unavailable", "internal_error"]
        out[RESPONSE_SCHEMA] = json.dumps({"$defs": {"UICommandError": {"properties": {"code": {"enum": enum}}}}})
        out["Plans/fixture_contracts.schema.json"] = json.dumps({"$defs": {"DockerRunRequestV1": {}, "DockerRunResultV1": {}}})
        wiring = {f"catalog.{c.replace('.', '_')}": {"ui_command_id": c} for c in self.definitions}
        wiring["catalog.cmd_docker_run"]["request_schema_ref"] = "Plans/fixture_contracts.schema.json#/$defs/DockerRunRequestV1"
        out[WIRING] = json.dumps({"entries": wiring})
        out[EXCLUSIONS] = json.dumps({"excluded_tokens": ["cmd.docker.set_context"]})
        return out


def _defs(fx: Fixture, cmd: str) -> dict[str, Any]:
    return fx.definitions[cmd]


def build_cases() -> tuple[list[tuple[str, Callable[[Fixture], None], int, set[str], set[str]]],
                           list[tuple[str, Callable[[Fixture], None], int, set[str], set[str]]],
                           dict[str, Callable[[dict[str, Any]], bool]]]:
    """(in-memory cases, CLI cases, post-checks); each case (name, mutation, expected exit, expected
    error codes, expected warning codes). CLI cases run this script as a subprocess against a
    temporary Plans directory and additionally require valid JSON on stdout and an empty stderr. A
    post-check, keyed by case name, must also hold on the case's result: DL-341 cases name the
    finding kinds they test, so a case cannot pass on another finding of the same code."""
    cases: list[tuple[str, Callable[[Fixture], None], int, set[str], set[str]]] = []
    cli_cases: list[tuple[str, Callable[[Fixture], None], int, set[str], set[str]]] = []
    post_checks: dict[str, Callable[[dict[str, Any]], bool]] = {}

    def case(name: str, exit_code: int, errors: set[str], warnings: set[str] | None = None,
             kinds: set[str] | None = None, check: Callable[[dict[str, Any]], bool] | None = None):
        def register(fn: Callable[[Fixture], None]) -> Callable[[Fixture], None]:
            cases.append((name, fn, exit_code, errors, warnings or set()))
            if kinds or check:
                def post(result: dict[str, Any], kinds=kinds, check=check) -> bool:
                    found = {row["kind"] for row in result["errors"] + result["warnings"]}
                    return (not kinds or kinds <= found) and (check is None or check(result))
                post_checks[name] = post
            return fn
        return register

    def cli_case(name: str, exit_code: int, errors: set[str], warnings: set[str] | None = None):
        def register(fn: Callable[[Fixture], None]) -> Callable[[Fixture], None]:
            cli_cases.append((name, fn, exit_code, errors, warnings or set()))
            return fn
        return register

    @case("pass: minimal catalog with token units, one prose unit, one alias and owner docs; contested command reported", 0, set())
    def _(fx: Fixture) -> None:
        pass

    @case("pass: runtime definition with optional attempt_id and required_when on baseline_target", 0, set())
    def _(fx: Fixture) -> None:
        assert "required_when" in _defs(fx, "cmd.runtime.start_fresh_attempt")["args"]["safe_point_id"]

    @case("pass: local_projection navigation definition with owner_result none and recorded exemptions", 0, set())
    def _(fx: Fixture) -> None:
        assert _defs(fx, "cmd.runtime.open_queue_analysis")["result"]["owner_result"] == "none"

    @case("fail C02: missing definition", 1, {"C02"})
    def _(fx: Fixture) -> None:
        fx.blocks["ACD-638"] = ("Plans/assistant-chat-design.md", ["cmd.chat.copy_message"])
        del fx.definitions["cmd.chat.copy_message"]

    @case("fail C02/C03: duplicate definition in two docs (the copy is also misplaced)", 1, {"C02", "C03"})
    def _(fx: Fixture) -> None:
        fx.blocks["EP-236"][1].append("cmd.docker.run")

    @case("fail C02: definition for an unknown command id", 1, {"C02"})
    def _(fx: Fixture) -> None:
        d = copy.deepcopy(_defs(fx, "cmd.docker.run"))
        d["command_id"] = "cmd.docker.does_not_exist"
        fx.definitions["cmd.docker.does_not_exist"] = d
        fx.blocks["CRAU-116"][1].append("cmd.docker.does_not_exist")

    @case("fail C03: definition in the wrong doc", 1, {"C03"})
    def _(fx: Fixture) -> None:
        fx.blocks["CRAU-116"] = ("Plans/Containers_Registry_and_Unraid.md", [])
        fx.blocks["EP-236"][1].append("cmd.docker.run")

    @case("fail C03: owner_unit is not a command_contract unit", 1, {"C03"})
    def _(fx: Fixture) -> None:
        fx.owner_unit_overrides["CRAU-116"] = {"unit_type": "requirement"}

    @case("fail C03: id missing from the owner unit's preserved_exact_tokens", 1, {"C03"})
    def _(fx: Fixture) -> None:
        fx.owner_unit_overrides["CRAU-116"] = {"preserved_exact_tokens": []}

    @case("fail C03: block not directly after its owner unit fence", 1, {"C03"})
    def _(fx: Fixture) -> None:
        fx.between_unit_and_block["CRAU-116"] = "Some prose between the unit and its definitions.\n"

    @case("fail C03: definitions block placed before its owner unit fence", 1, {"C03"})
    def _(fx: Fixture) -> None:
        fx.block_before_unit["CRAU-116"] = ""

    @case("fail C03: ucc_units does not match the catalog coverage", 1, {"C03"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["ucc_units"] = ["UCC-104", "UCC-105"]

    @case("fail C04: definition for cmd.docker.logs (alias)", 1, {"C04"})
    def _(fx: Fixture) -> None:
        d = copy.deepcopy(_defs(fx, "cmd.docker.container.view_logs"))
        d["command_id"] = "cmd.docker.logs"
        d["aliases"] = []
        fx.definitions["cmd.docker.logs"] = d
        fx.blocks["CRAU-115"][1].append("cmd.docker.logs")

    @case("fail C04: definition for cmd.terminal.split_pane (retired)", 1, {"C04"})
    def _(fx: Fixture) -> None:
        d = copy.deepcopy(_defs(fx, "cmd.chat.copy_message"))
        d["command_id"] = "cmd.terminal.split_pane"
        fx.definitions["cmd.terminal.split_pane"] = d
        fx.blocks["ACD-638"][1].append("cmd.terminal.split_pane")

    @case("fail C04: definition for a contested command", 1, {"C04"})
    def _(fx: Fixture) -> None:
        d = copy.deepcopy(_defs(fx, "cmd.chat.copy_message"))
        d.update({"command_id": "cmd.chat.worktree.bind_existing", "ucc_units": ["UCC-058"]})
        fx.definitions["cmd.chat.worktree.bind_existing"] = d
        fx.blocks["ACD-637"] = ("Plans/assistant-chat-design.md", ["cmd.chat.worktree.bind_existing"])

    @case("fail C04: alias that is not a non-definition token", 1, {"C04"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["aliases"] = [{"command_id": "cmd.docker.tag", "kind": "compatibility_alias", "source": "x"}]

    @case("fail C04: alias attached to a command that is not its target", 1, {"C04"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["aliases"] = [{"command_id": "cmd.docker.logs", "kind": "compatibility_alias", "source": "x"}]

    @case("fail C04: a token the unit fields mark as alias is missing from non_definition_tokens", 1, {"C04"})
    def _(fx: Fixture) -> None:
        fx.units["UCC-049"]["preserved_exact_tokens"].append("cmd.docker.exec")
        fx.units["UCC-049"]["compatibility_only_notes"] = ["cmd.docker.logs/exec are compatibility aliases for selected canonical Docker paths."]
        fx.map["non_definition_tokens"][0]["evidence"]["quote"] = "cmd.docker.logs/exec are compatibility aliases"
        fx.map["owners"]["exceptions"].append({"command_id": "cmd.docker.exec", "unit": "CRAU-115", "reason": "x"})
        fx.map["contested"].append({"command_id": "cmd.docker.exec", "question_id": "x", "reason": "x"})

    @case("fail C04: non-definition evidence quote not found in canon", 1, {"C04"})
    def _(fx: Fixture) -> None:
        fx.map["non_definition_tokens"][1]["evidence"]["quote"] = "the pane rows stay"

    @case("fail T108: doc-wide non-definition evidence found only in UCC-230", 1, {"C04"},
          kinds={"map_non_definition_evidence_not_found"})
    def _(fx: Fixture) -> None:
        fx.map["non_definition_tokens"][0]["evidence"] = {
            "doc": CATALOG, "quote": "only the map claims this alias"}

    @case("pass T108: doc-wide non-definition evidence found outside UCC-230", 0, set())
    def _(fx: Fixture) -> None:
        evidence = fx.map["non_definition_tokens"][0]["evidence"]
        del evidence["unit"]
        del evidence["field"]

    @case("fail C05: type str", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["new_tag"]["type"] = "str"

    @case("fail C05: enum without values", 1, {"C05"})
    def _(fx: Fixture) -> None:
        spec = _defs(fx, "cmd.docker.image.tag")["args"]["mode"]
        del spec["values"]
        spec["default"] = "none"

    @case("fail C05: unresolvable contract ref", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["target"] = {"type": "contract", "ref": "Plans/fixture_contracts.schema.json#/$defs/Missing", "required": False, "default": "none", **canon()}

    @case("fail C05: unknown field key and required_when on an unknown field", 1, {"C05"})
    def _(fx: Fixture) -> None:
        spec = _defs(fx, "cmd.runtime.start_fresh_attempt")["args"]["safe_point_id"]
        spec["nullish"] = True  # nullable is a field key since DL-341; nullish is not
        spec["required_when"] = {"field": "baseline", "in": ["safe_point"]}

    @case("fail C05: constraint value minimum is not a number (default none)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["retry_count"] = {
            "type": "integer", "required": False, "default": "none",
            "constraints": {"minimum": "oops"}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: constraint value minimum is not a number (literal default must not raise)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["retry_count"] = {
            "type": "integer", "required": False, "default": 0,
            "constraints": {"minimum": "oops"}, "provenance": "canon", "source": "fixture"}

    @case("fail C06: missing default key", 1, {"C06"})
    def _(fx: Fixture) -> None:
        del _defs(fx, "cmd.docker.image.tag")["args"]["image_ref"]["default"]

    @case("fail C06: required true with a literal default", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["new_tag"]["default"] = "latest"

    @case("fail C06: enum default not in values", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["mode"]["default"] = "rename"

    @case("fail C06: list default whose items violate the item spec", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["extra_refs"] = {
            "type": "list", "item": {"type": "ref"}, "required": False, "default": [17],
            "provenance": "canon", "source": "fixture"}

    @case("fail C06: object default missing a required child", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["limits"] = {
            "type": "object", "required": False, "default": {},
            "fields": {"count": {"type": "integer", "required": True, "default": "none",
                                 "provenance": "canon", "source": "fixture"}},
            "provenance": "canon", "source": "fixture"}

    @case("fail C06: id default is the empty string", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["image_alias"] = {
            "type": "id", "required": False, "default": "", "provenance": "canon", "source": "fixture"}

    @case("fail C06: id default contains whitespace", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["image_alias"] = {
            "type": "id", "required": False, "default": "has space", "provenance": "canon", "source": "fixture"}

    @case("fail C06: string default violates its pattern constraint", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["slug"] = {
            "type": "string", "required": False, "default": "123",
            "constraints": {"pattern": "^[a-z]+$"}, "provenance": "canon", "source": "fixture"}

    @case("fail C06: common idempotency_key default exceeds the UCC-230 maximum 256", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["idempotency_key"] = {
            "type": "string", "required": False, "default": "x" * 300,
            "provenance": "canon", "source": "fixture"}

    @case("pass: literal defaults that satisfy recursive specs and inherited common constraints", 0, set())
    def _(fx: Fixture) -> None:
        args = _defs(fx, "cmd.docker.image.tag")["args"]
        args["extra_refs"] = {"type": "list", "item": {"type": "ref"}, "required": False,
                              "default": ["receipt:1"], "provenance": "canon", "source": "fixture"}
        args["limits"] = {"type": "object", "required": False, "default": {"count": 2},
                          "fields": {"count": {"type": "integer", "required": True, "default": "none",
                                               "constraints": {"minimum": 0}, "provenance": "canon", "source": "fixture"}},
                          "provenance": "canon", "source": "fixture"}
        args["idempotency_key"] = {"type": "string", "required": False, "default": "x" * 256,
                                   "provenance": "canon", "source": "fixture"}

    @case("fail C07: thread_id missing on a UCC-073 command", 1, {"C07"})
    def _(fx: Fixture) -> None:
        del _defs(fx, "cmd.chat.copy_message")["args"]["thread_id"]

    @case("fail C07: capability_snapshot_ref missing on a UCC-049 domain_action", 1, {"C07"})
    def _(fx: Fixture) -> None:
        del _defs(fx, "cmd.docker.image.tag")["args"]["capability_snapshot_ref"]

    @case("fail C07: attempt_id required on cmd.runtime.approve", 1, {"C07"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.runtime.approve")["args"]["attempt_id"]["required"] = True

    @case("fail C07: identity exemption not recorded in UCC-230", 1, {"C07"})
    def _(fx: Fixture) -> None:
        fx.map["identity_exemptions"] = fx.map["identity_exemptions"][:1]

    @case("fail C07: identity field typed against the suffix rule", 1, {"C07"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.container.view_logs")["args"]["container_ref"]["type"] = "string"

    @case("fail C07: UCC-230 row group differs from the overlay identity cell", 1, {"C07"})
    def _(fx: Fixture) -> None:
        fx.map["row_groups"][3]["optional_identity"].append("tab_id")

    @case("fail C08: dispatch_id restated as integer", 1, {"C08"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["dispatch_id"] = {"type": "integer", "required": True, "default": "none", **canon()}

    @case("fail C08: common optional field changes its type", 1, {"C08"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["args"]["project_id"] = {"type": "string", "required": True, "default": "none", **canon()}

    @case("fail C08: UCC-230 envelope differs from the overlay payload_required bullet", 1, {"C08"})
    def _(fx: Fixture) -> None:
        fx.map["envelope"]["required_not_restated"] = ["dispatch_id", "command_id", "source_surface"]

    @case("fail C09: error code timeout", 1, {"C09"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["error_codes"].append("timeout")

    @case("fail C09: disabled reason dirty_worktree", 1, {"C09"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["disabled_reason_codes"] = ["dirty_worktree"]

    @case("fail C09: unknown_command listed", 1, {"C09"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["error_codes"].append("unknown_command")

    @case("fail C09: narrowing rule code missing without a narrowing_gap_note", 1, {"C09"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["error_codes"].remove("stale_projection")

    @case("pass: narrowing below the rule with a narrowing_gap_note", 0, set())
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.run")
        d["error_codes"].remove("stale_projection")
        d["narrowing_gap_note"] = "fixture: owner narrows further"

    @case("fail C09: narrowing_gap_note is a boolean, not a nonblank string", 1, {"C09"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.run")
        d["error_codes"].remove("stale_projection")
        d["narrowing_gap_note"] = True

    @case("fail C09: narrowing_gap_note is a blank string", 1, {"C09"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.run")
        d["error_codes"].remove("stale_projection")
        d["narrowing_gap_note"] = "   "

    @case("fail C10: owner_result none on an owner_operation", 1, {"C10"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["result"]["owner_result"] = "none"

    @case("fail C10: local_projection with an owner result", 1, {"C10"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.chat.copy_message")["result"]["owner_result"] = "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"

    @case("fail C10: catalogued domain_action declares local_projection with owner_result none", 1, {"C10"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.image.tag")
        d["response_kind"] = "local_projection"
        d["result"]["owner_result"] = "none"

    @case("fail C10: local_projection with owner_result none but an owner_request owner operation", 1, {"C10"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.run")
        d["response_kind"] = "local_projection"
        d["result"]["owner_result"] = "none"

    @case("fail C11: field without provenance", 1, {"C11"})
    def _(fx: Fixture) -> None:
        spec = _defs(fx, "cmd.docker.run")["args"]["image_ref"]
        del spec["provenance"]
        del spec["source"]

    @case("fail C12: command_kind differs from the catalog metadata", 1, {"C12"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["command_kind"] = "shell_view"

    @case("fail C12: command_kind outside the three Contracts_V0 values", 1, {"C12"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.chat.copy_message")["command_kind"] = "local_action"

    @case("warn C13: owner_request differs from the wiring request_schema_ref", 0, set(), {"C13"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.run")["owner_request"] = "Plans/fixture_contracts.schema.json#/$defs/DockerRunResultV1"

    @case("fail C14: block containing plan_unit_id:", 1, {"C14"})
    def _(fx: Fixture) -> None:
        fx.block_extra["CRAU-116"] = {"plan_unit_id": "CRAU-116"}

    @case("fail C14/C02: duplicate YAML key in a block (its definitions are then unreadable)", 1, {"C14", "C02"})
    def _(fx: Fixture) -> None:
        fx.raw_block_suffix["CRAU-116"] = "  format: pm.command_payload_definitions.v1"

    @case("fail C14: wrong format string", 1, {"C14"})
    def _(fx: Fixture) -> None:
        fx.block_extra["CRAU-116"] = {"format": "pm.command_payload_definitions.v0"}

    @case("fail C01: overlay error set differs from the UICommandError.code enum", 1, {"C01"})
    def _(fx: Fixture) -> None:
        fx.schema_enum = ["invalid_route", "unknown_command", "invalid_args", "permission_denied",
                          "blocked_state_required", "stale_projection", "handler_unavailable", "internal_error", "timeout"]

    @case("exit 2: map unit UCC-230 missing", 2, set())
    def _(fx: Fixture) -> None:
        fx.map_unit_present = False

    # Round-2 fixes: C10 without a catalog kind cell, conjunctive inherited constraints,
    # exception-free pattern handling, primitive defaults and bound sanity.

    @case("fail C10: domain_action definition without a catalog kind cell declares local_projection", 1, {"C10"})
    def _(fx: Fixture) -> None:
        assert ("cmd.runtime.approve", "domain_action") not in fx.catalog_kinds
        d = _defs(fx, "cmd.runtime.approve")
        d["response_kind"] = "local_projection"
        d["result"]["owner_result"] = "none"

    @case("fail C05/C06: local max_length cannot replace the inherited idempotency_key maximum 256", 1, {"C05", "C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["idempotency_key"] = {
            "type": "string", "required": False, "default": "x" * 300,
            "constraints": {"max_length": 512}, "provenance": "canon", "source": "fixture"}

    @case("pass: local constraint narrows the inherited idempotency_key maximum", 0, set())
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["idempotency_key"] = {
            "type": "string", "required": False, "default": "x" * 128,
            "constraints": {"max_length": 200}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: inverted numeric range (minimum above maximum)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["retry_count"] = {
            "type": "integer", "required": False, "default": "none",
            "constraints": {"minimum": 5, "maximum": 3}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: inverted length range (min_length above max_length)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["slug"] = {
            "type": "string", "required": False, "default": "none",
            "constraints": {"min_length": 10, "max_length": 4}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: inverted item-count range (min_items above max_items)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["extra_refs"] = {
            "type": "list", "item": {"type": "ref"}, "required": False, "default": "none",
            "constraints": {"min_items": 5, "max_items": 2}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: NaN numeric bound", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["retry_count"] = {
            "type": "integer", "required": False, "default": "none",
            "constraints": {"minimum": float("nan")}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: infinite numeric bound", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["retry_count"] = {
            "type": "integer", "required": False, "default": "none",
            "constraints": {"maximum": float("inf")}, "provenance": "canon", "source": "fixture"}

    @case("fail C06: timestamp default is not RFC 3339 UTC", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["opened_at"] = {
            "type": "timestamp", "required": False, "default": "not a timestamp", "provenance": "canon", "source": "fixture"}

    @case("fail C06: timestamp default has a non-zero offset (+01:00)", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["opened_at"] = {
            "type": "timestamp", "required": False, "default": "2026-11-04T12:34:56+01:00",
            "provenance": "canon", "source": "fixture"}

    @case("fail C06: url default is not an absolute URL", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["docs_link"] = {
            "type": "url", "required": False, "default": "relative/path", "provenance": "canon", "source": "fixture"}

    @case("fail C06: path default is not an absolute path", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["manifest_path"] = {
            "type": "path", "required": False, "default": "relative/path", "provenance": "canon", "source": "fixture"}

    @case("fail C06: path default contains a dot-dot segment", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["manifest_path"] = {
            "type": "path", "required": False, "default": "/data/../etc/passwd", "provenance": "canon", "source": "fixture"}

    @case("fail C06: timestamp, url and path literal defaults are not allowed (resolution 11)", 1, {"C06"})
    def _(fx: Fixture) -> None:
        args = _defs(fx, "cmd.docker.image.tag")["args"]
        args["opened_at"] = {"type": "timestamp", "required": False, "default": "2026-11-04T12:34:56Z",
                             "provenance": "canon", "source": "fixture"}
        args["docs_link"] = {"type": "url", "required": False, "default": "https://example.com/docs",
                             "provenance": "canon", "source": "fixture"}
        args["manifest_path"] = {"type": "path", "required": False, "default": "/tmp/manifest.yaml",
                                 "provenance": "canon", "source": "fixture"}

    @cli_case("cli fail C05: pattern repetition count beyond compile limits (default none)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["slug"] = {
            "type": "string", "required": False, "default": "none",
            "constraints": {"pattern": "a{4294967296}"}, "provenance": "canon", "source": "fixture"}

    @cli_case("cli fail C05: pattern repetition count beyond compile limits (literal default)", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["slug"] = {
            "type": "string", "required": False, "default": "aaa",
            "constraints": {"pattern": "a{4294967296}"}, "provenance": "canon", "source": "fixture"}

    # Round-3 redesign: owner grammars for timestamp, url and path; inline-root blocks; effective
    # inherited ranges. Each primitive gets negative cases and positive controls.

    def _prim(fx: Fixture, kind: str, default: Any) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["probe"] = {
            "type": kind, "required": False, "default": default, "provenance": "canon", "source": "fixture"}

    for kind, value in [("timestamp", "2026-11-04T12:34:56Z"), ("url", "https://example.com/docs"), ("path", "/tmp/manifest.yaml"),
                        ("timestamp", "garbage"), ("url", "https://user@@example.com/x"), ("path", "\\\\server\\share/../bad")]:
        @case(f"fail C06: {kind} literal default {value!r} is not allowed", 1, {"C06"})
        def _(fx: Fixture, kind=kind, value=value) -> None:
            _prim(fx, kind, value)

    for label, kind, value, ok in [
        ("timestamp +00:00 offset", "timestamp", "2026-11-04T12:34:56+00:00", True),
        ("timestamp lower-case t and z", "timestamp", "2026-11-04t12:34:56.250z", True),
        ("timestamp leap second at month end", "timestamp", "2016-12-31T23:59:60Z", True),
        ("timestamp leap second mid-month", "timestamp", "2026-11-04T12:34:60Z", False),
        ("timestamp leap second at 23:59 not month end", "timestamp", "2026-11-04T23:59:60Z", False),
        ("timestamp -00:00 (unknown local offset)", "timestamp", "2026-11-04T12:34:56-00:00", False),
        ("timestamp full-width digits", "timestamp", "\uff12\uff10\uff12\uff16-11-04T12:34:56Z", False),
        ("timestamp hour 24", "timestamp", "2026-11-04T24:00:00Z", False),
        ("timestamp invalid date", "timestamp", "2026-02-30T12:00:00Z", False),
        ("url https with path", "url", "https://example.com/docs?x=1#top", True),
        ("url http with port", "url", "http://example.com:8080/x", True),
        ("url https IPv6 host", "url", "https://[2001:db8::1]/x", True),
        ("url https IPv4 host", "url", "https://192.0.2.10/x", True),
        ("url space in host", "url", "https://exa mple.com/docs", False),
        ("url non-numeric port", "url", "https://example.com:bad/docs", False),
        ("url port out of range", "url", "https://example.com:99999/docs", False),
        ("url empty port", "url", "https://example.com:/docs", False),
        ("url NUL in path", "url", "https://example.com/\x00", False),
        ("url ftp scheme", "url", "ftp://example.com/docs", False),
        ("url file scheme", "url", "file://example.com/docs", False),
        ("url javascript scheme", "url", "javascript:alert(1)", False),
        ("url upper-case host (not normalized)", "url", "https://Example.com/docs", False),
        ("url bad percent escape", "url", "https://example.com/a%zz", False),
        ("url invalid IPv4", "url", "https://999.1.1.1/x", False),
        ("url label with leading hyphen", "url", "https://-bad.example.com/x", False),
        ("path POSIX root", "path", "/", True),
        ("path POSIX file", "path", "/tmp/manifest.yaml", True),
        ("path Windows drive forward slashes", "path", "C:/work/manifest.yaml", True),
        ("path Windows drive backslashes", "path", "C:\\work\\manifest.yaml", True),
        ("path Windows drive root", "path", "C:\\", True),
        ("path UNC share", "path", "\\\\server\\share\\dir\\file.txt", True),
        ("path NUL in segment", "path", "/tmp/a\x00b", False),
        ("path relative", "path", "relative/path", False),
        ("path dot segment", "path", "/a/./b", False),
        ("path empty interior segment", "path", "/a//b", False),
        ("path trailing slash", "path", "/a/b/", False),
        ("path Windows drive without separator", "path", "C:work", False),
        ("path UNC without share", "path", "\\\\server", False),
    ]:
        @case(f"fail C06 (resolution 11{'; formerly a pass control' if ok else ''}): {label}", 1, {"C06"})
        def _(fx: Fixture, kind=kind, value=value) -> None:
            _prim(fx, kind, value)

    for kind in LITERAL_DEFAULT_FORBIDDEN_TYPES:
        @case(f"pass: {kind} field with default none", 0, set())
        def _(fx: Fixture, kind=kind) -> None:
            _prim(fx, kind, "none")

    @case("fail C06: a url inside a list literal default is not allowed", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["mirrors"] = {
            "type": "list", "item": {"type": "url"}, "required": False, "default": ["https://example.com/a"],
            "provenance": "canon", "source": "fixture"}

    @case("fail C06: a timestamp inside an object literal default is not allowed", 1, {"C06"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["window"] = {
            "type": "object", "fields": {"since": {"type": "timestamp", "required": False, "default": "none",
                                                   "provenance": "canon", "source": "fixture"}},
            "required": False, "default": {"since": "2026-11-04T00:00:00Z"}, "provenance": "canon", "source": "fixture"}

    @case("fail C05: the map's literal-default rule differs from the checker", 1, {"C05"})
    def _(fx: Fixture) -> None:
        fx.map["literal_default_forbidden_types"] = ["url"]

    for label, text in [("double-quoted key", '"command_payload_definitions": false'),
                        ("single-quoted key", "'command_payload_definitions': false"),
                        ("indented root mapping", "  command_payload_definitions: false"),
                        ("space before the colon", "command_payload_definitions : false"),
                        ("flow mapping root", "{command_payload_definitions: false}"),
                        ("explicit key", "? command_payload_definitions\n: false")]:
        @case(f"fail C14: definitions block with a {label} is detected", 1, {"C14"})
        def _(fx: Fixture, text=text) -> None:
            fx.doc_suffix["Plans/Containers_Registry_and_Unraid.md"] = "\n\n```yaml\n" + text + "\n```\n"

    for label, text in [("escaped CR line break in an explicit key, NUL value",
                         '? "command_payload_' + chr(92) + chr(13) + '  definitions"' + chr(10) + ': "bad' + chr(0) + 'value"'),
                        ("escaped NEL line break in a flow key, NUL value",
                         '{"command_payload_' + chr(92) + chr(0x85) + 'definitions": "bad' + chr(0) + 'value"}'),
                        ("escaped LINE SEPARATOR in a key, NUL value",
                         '"command_payload_' + chr(92) + chr(0x2028) + 'definitions": "bad' + chr(0) + 'value"'),
                        ("escaped PARAGRAPH SEPARATOR in a key, NUL value",
                         '"command_payload_' + chr(92) + chr(0x2029) + 'definitions": "bad' + chr(0) + 'value"'),
                        ("out-of-range unicode escape in a flow value", '{command_payload_definitions: "bad' + chr(92) + 'U00110000"}'),
                        ("out-of-range escape in an escaped key's value",
                         '{"command' + chr(92) + 'x5fpayload_definitions": "bad' + chr(92) + 'U00110000"}'),
                        ("flow mapping with an unterminated value", '{command_payload_definitions: "unterminated}'),
                        ("flow mapping with a bad escape", '{command_payload_definitions: "bad\\qescape"}'),
                        ("quoted flow key with a bad escape", '{"command_payload_definitions": "bad\\qescape"}'),
                        ("flow mapping with a bad tag", "{command_payload_definitions: !<bad%xx> false}"),
                        ("NUL in a quoted value", '"command_payload_definitions": "bad\x00value"'),
                        ("U+0001 in a quoted value", '"command_payload_definitions": "bad\x01value"'),
                        ("escaped key with a NUL value", '"command\\x5fpayload_definitions": "bad\x00value"'),
                        ("double-quoted key", '"command_payload_definitions": false'),
                        ("escaped key", '"command\\x5fpayload_definitions": false'),
                        ("space before the colon", "command_payload_definitions : false"),
                        ("explicit multi-line key", "? command_payload_definitions\n: false"),
                        ("anchored key, malformed value", "&k command_payload_definitions: {unclosed"),
                        ("tagged key, malformed value", "!!str command_payload_definitions: {unclosed"),
                        ("alias key, malformed value", "a: &k command_payload_definitions\n*k : {unclosed")]:
        @case(f"fail C14: a {label} in a document with no other definitions block is detected", 1, {"C14"})
        def _(fx: Fixture, text=text) -> None:
            fx.doc_suffix["Plans/Probe_Doc.md"] = "\n\n```yaml\n" + text + "\n```\n"

    @case("pass: an unrelated malformed fence with an out-of-range escape is not a block", 0, set())
    def _(fx: Fixture) -> None:
        fx.doc_suffix["Plans/Probe_Doc.md"] = "\n\n```yaml\n" + '{note: "x' + chr(92) + 'U00110000"}' + "\n```\n"

    @case("fail C14: definitions supplied through a root YAML merge are detected and the merge is rejected", 1, {"C14"})
    def _(fx: Fixture) -> None:
        fx.doc_suffix["Plans/Probe_Doc.md"] = ("\n\n```yaml\nbase: &b\n  command_payload_definitions:\n    format: pm.command_payload_definitions.v1\n"
                                               "<<: *b\n```\n")

    for label, text in [("short merge tag", "!!merge command_payload_definitions: false"),
                        ("full merge tag", "!<tag:yaml.org,2002:merge> command_payload_definitions: false"),
                        ("merge-tagged quoted key", '!!merge "command_payload_definitions": false')]:
        @case(f"fail C14: a {label} on the literal definitions key does not hide the block", 1, {"C14"})
        def _(fx: Fixture, text=text) -> None:
            fx.doc_suffix["Plans/Probe_Doc.md"] = "\n\n```yaml\n" + text + "\n```\n"

    @case("pass: a string-tagged << key in an unrelated fence is a literal, not a merge", 0, set())
    def _(fx: Fixture) -> None:
        fx.doc_suffix["Plans/Probe_Doc.md"] = "\n\n```yaml\n!!str <<: 1\nother: {!!str <<: 2}\n```\n"

    @case("fail C14: a merged duplicate definitions block in a separate document is not lost", 1, {"C14"})
    def _(fx: Fixture) -> None:
        fx.doc_suffix["Plans/Probe_Doc.md"] = ("\n\n```yaml\nx: &d {command_payload_definitions: {format: pm.command_payload_definitions.v1, "
                                               "owner_unit: CRAU-116, overlay: Plans/UI_Command_Catalog.md#UCC-230, definitions: []}}\n<<: [*d]\n```\n")

    @case("fail C14: a quoted plan_unit_id key inside a block is forbidden", 1, {"C14"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["meta"] = {
            "type": "object", "fields": {"plan_unit_id": {"type": "string", "required": False, "default": "none",
                                                          "provenance": "canon", "source": "fixture"}},
            "required": False, "default": "none", "provenance": "canon", "source": "fixture"}

    for label, spec in [("const true default against const 1", {"type": "const", "value": 1, "default": True}),
                        ("const 1 default against const true", {"type": "const", "value": True, "default": 1}),
                        ("const 0 default against const false", {"type": "const", "value": False, "default": 0}),
                        ("nested const list with a boolean for a number", {"type": "const", "value": [1, {"a": 0}], "default": [True, {"a": 0}]})]:
        @case(f"fail C06: {label} (typed JSON equality)", 1, {"C06"})
        def _(fx: Fixture, spec=spec) -> None:
            _defs(fx, "cmd.docker.image.tag")["args"]["probe"] = dict(spec, required=False, provenance="canon", source="fixture")

    for label, spec in [("const 1 default equals const 1", {"type": "const", "value": 1, "default": 1}),
                        ("const true default equals const true", {"type": "const", "value": True, "default": True}),
                        ("nested const equal", {"type": "const", "value": [1, {"a": False}], "default": [1, {"a": False}]})]:
        @case(f"pass: {label}", 0, set())
        def _(fx: Fixture, spec=spec) -> None:
            _defs(fx, "cmd.docker.image.tag")["args"]["probe"] = dict(spec, required=False, provenance="canon", source="fixture")

    for label, text in [("multi-line double-quoted scalar", 'description: "The text\ncommand_payload_definitions: false\nis illustrative."'),
                        ("multi-line single-quoted scalar", "description: 'The text\ncommand_payload_definitions: false\nis illustrative.'"),
                        ("literal block scalar", "description: |\n  command_payload_definitions: false"),
                        ("nested key, not root", "outer:\n  command_payload_definitions: false")]:
        @case(f"pass: the key text inside a {label} is prose, not a block", 0, set())
        def _(fx: Fixture, text=text) -> None:
            fx.doc_suffix["Plans/Containers_Registry_and_Unraid.md"] = "\n\n```yaml\n" + text + "\n```\n"

    for label, text, codes in [("inline false root", "command_payload_definitions: false", {"C14"}),
                               ("inline flow mapping with a wrong format", "command_payload_definitions: {format: nonsense}", {"C03", "C14"}),
                               ("inline unknown tag", "command_payload_definitions: !unknown {}", {"C14"})]:
        @case(f"fail {'/'.join(sorted(codes))}: malformed definitions block with an {label} is detected", 1, codes)
        def _(fx: Fixture, text=text) -> None:
            fx.doc_suffix["Plans/Containers_Registry_and_Unraid.md"] = "\n\n```yaml\n" + text + "\n```\n"

    @case("fail C05: local min_length above the inherited idempotency_key maximum, no default", 1, {"C05"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["idempotency_key"] = {
            "type": "string", "required": False, "default": "none",
            "constraints": {"min_length": 257}, "provenance": "canon", "source": "fixture"}

    @case("pass: local min_length below the inherited idempotency_key maximum, no default", 0, set())
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["idempotency_key"] = {
            "type": "string", "required": False, "default": "none",
            "constraints": {"min_length": 8}, "provenance": "canon", "source": "fixture"}

    # ---- DL-341 (Q5 P0b): judgments, nullable, canon enum spelling, the mutating identity,
    # identity aliases and the conditional approve/decline exemption.

    def tag_args(fx: Fixture) -> dict[str, Any]:
        return _defs(fx, "cmd.docker.image.tag")["args"]

    def judgments(fx: Fixture) -> list[Any]:
        return _defs(fx, "cmd.docker.image.tag")["judgments"]

    def counted(n: int, doc: str = "Plans/Containers_Registry_and_Unraid.md") -> Callable[[dict[str, Any]], bool]:
        return lambda result: result["counts"]["judgments"] == n and result["judgments_by_doc"].get(doc) == n

    @case("pass: the base fixture's two judgments are counted next to gap fields", 0, set(), check=counted(2))
    def _(fx: Fixture) -> None:
        pass

    @case("pass: judgments on every fixed key, a field, a nested field, a list item and an omitted nested field are counted",
          0, set(), check=counted(11))
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.image.tag")
        d["args"]["limits"] = {"type": "object", "required": False, "default": "none", "provenance": "canon", "source": "fixture",
                               "fields": {"count": {"type": "integer", "required": False, "default": "none", "provenance": "canon", "source": "fixture"}}}
        d["args"]["extra_refs"] = {"type": "list", "item": {"type": "ref"}, "required": False, "default": "none", "provenance": "canon", "source": "fixture"}
        d["judgments"] += [
            {"key": "command_kind", "choice": "domain_action", "gap_note": "fixture: canon states no kind"},
            {"key": "response_kind", "choice": "owner_operation", "gap_note": "fixture"},
            {"key": "owner_result", "choice": "local:DockerImageTagResultV1", "gap_note": "fixture"},
            {"key": "error_codes", "choice": list(reversed(d["error_codes"])), "gap_note": "fixture: order does not matter"},
            {"key": "disabled_reason_codes", "choice": ["stale_projection"], "gap_note": "fixture"},
            {"key": "field:new_tag", "choice": "string bounded 1..256", "gap_note": "fixture"},
            {"key": "field:limits.count", "choice": "optional", "gap_note": "fixture"},
            {"key": "field:extra_refs[]", "choice": "ref", "gap_note": "fixture"},
            {"key": "omitted:limits.ceiling", "choice": "omitted", "gap_note": "fixture"},
        ]

    for label, mutate_j, kind in [
            ("judgments is not a list", lambda fx: _defs(fx, "cmd.docker.image.tag").update(judgments={"key": "command_kind"}), "judgments_not_list"),
            ("a judgments entry is not a mapping", lambda fx: judgments(fx).append("command_kind: domain_action"), "judgment_malformed"),
            ("a judgments entry has no choice", lambda fx: judgments(fx).append({"key": "command_kind", "gap_note": "x"}), "judgment_missing_key"),
            ("a judgments entry has no key", lambda fx: judgments(fx).append({"choice": "domain_action", "gap_note": "x"}), "judgment_missing_key"),
            ("a judgments entry has an unknown key", lambda fx: judgments(fx).append(
                {"key": "command_kind", "choice": "domain_action", "gap_note": "x", "source": "y"}), "judgment_unknown_key"),
            ("a judgment key is not a string", lambda fx: judgments(fx).append({"key": 7, "choice": "x", "gap_note": "x"}), "judgment_key_invalid"),
            ("a field judgment key names an arg that does not exist", lambda fx: judgments(fx).append(
                {"key": "field:no_such_arg", "choice": "x", "gap_note": "x"}), "judgment_key_names_nothing"),
            ("a field judgment key names a nested field that does not exist", lambda fx: judgments(fx).append(
                {"key": "field:new_tag.inner", "choice": "x", "gap_note": "x"}), "judgment_key_names_nothing"),
            ("a judgment key outside the allowed forms (ucc_units)", lambda fx: judgments(fx).append(
                {"key": "ucc_units", "choice": "UCC-049", "gap_note": "x"}), "judgment_key_form_invalid"),
            ("a judgment key with a malformed path", lambda fx: judgments(fx).append(
                {"key": "field:new tag", "choice": "x", "gap_note": "x"}), "judgment_key_form_invalid"),
            ("an omitted judgment names a field the definition has", lambda fx: judgments(fx).append(
                {"key": "omitted:new_tag", "choice": "omitted", "gap_note": "x"}), "judgment_omitted_field_present"),
            ("an omitted judgment under a parent that does not exist", lambda fx: judgments(fx).append(
                {"key": "omitted:no_parent.child", "choice": "omitted", "gap_note": "x"}), "judgment_key_names_nothing"),
            ("two judgments share a key", lambda fx: judgments(fx).append(
                {"key": "owner_request", "choice": "none", "gap_note": "again"}), "judgment_duplicate_key"),
            ("a command_kind judgment's choice differs from the definition", lambda fx: judgments(fx).append(
                {"key": "command_kind", "choice": "shell_view", "gap_note": "x"}), "judgment_choice_differs_from_definition"),
            ("a disabled_reason_codes judgment's choice differs from the definition", lambda fx: judgments(fx).append(
                {"key": "disabled_reason_codes", "choice": ["degraded"], "gap_note": "x"}), "judgment_choice_differs_from_definition"),
            ("a judgment's choice is blank", lambda fx: judgments(fx).append(
                {"key": "field:new_tag", "choice": "  ", "gap_note": "x"}), "judgment_choice_invalid")]:
        @case(f"fail C14: {label}", 1, {"C14"}, kinds={kind})
        def _(fx: Fixture, mutate_j=mutate_j) -> None:
            mutate_j(fx)

    for label, entry, kind in [
            ("a judgment with a blank gap_note", {"key": "command_kind", "choice": "domain_action", "gap_note": " "}, "judgment_without_gap_note"),
            ("a judgment without a gap_note", {"key": "command_kind", "choice": "domain_action"}, "judgment_without_gap_note"),
            ("a judgment that carries a provenance key, even gap", {"key": "command_kind", "choice": "domain_action", "gap_note": "x",
                                                                 "provenance": "gap"}, "judgment_has_provenance"),
            ("a judgment that claims canon provenance", {"key": "command_kind", "choice": "domain_action", "gap_note": "x",
                                                         "provenance": "canon"}, "judgment_has_provenance")]:
        @case(f"fail C11: {label}", 1, {"C11"}, kinds={kind})
        def _(fx: Fixture, entry=entry) -> None:
            judgments(fx).append(dict(entry))

    @case("fail C11: a canon field whose source contains JUDGMENT", 1, {"C11"}, kinds={"canon_field_marked_judgment"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["image_ref"]["source"] = "UCC-049 identity; JUDGMENT: required because a tag needs an image"

    @case("fail C11: a canon field whose gap_note contains judgment in lower case", 1, {"C11"}, kinds={"canon_field_marked_judgment"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["mode"]["gap_note"] = "a judgment between move and copy"

    @case("fail C11: a canon result field whose source says Judgement", 1, {"C11"}, kinds={"canon_field_marked_judgment"})
    def _(fx: Fixture) -> None:
        fx.results["CRAU-115"]["DockerImageTagResultV1"]["fields"]["image_ref"] = {
            "type": "ref", "required": True, "default": "none", "provenance": "canon", "source": "Judgement: the tagged image"}

    @case("fail C11: a canon field whose source says judgment_basis (a snake_case compound)", 1, {"C11"},
          kinds={"canon_field_marked_judgment"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["image_ref"]["source"] = "judgment_basis: required because a tag needs an image"

    @case("pass: a canon field whose source says judge or adjudicated is not marked", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["image_ref"]["source"] = "UCC-049 identity; the owner may judge later; adjudicated in UCC-051"

    @case("pass: a gap field whose gap_note contains JUDGMENT", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["gap_note"] = "JUDGMENT: no field carried the new tag"

    # No YAML comment in a definitions block, whatever it says (DL-341, P0c).
    def comment_rows(result: dict[str, Any]) -> list[dict[str, Any]]:
        return [e for e in result["errors"] if e["kind"] == "yaml_comment_in_definitions_block"]

    @case("fail C11: a whole-line YAML comment at the end of a definitions block", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"})
    def _(fx: Fixture) -> None:
        fx.raw_block_suffix["CRAU-116"] = "  # JUDGMENT: fixture comment at the end of the block"

    @case("fail C11: an inline YAML comment is found and tied to its definition", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"},
          check=lambda r: [e.get("command_id") for e in comment_rows(r)] == ["cmd.docker.run"])
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["CRAU-116"] = [("command_kind: domain_action", "command_kind: domain_action  # a judgment, fixture")]

    @case("fail C11: a YAML comment that says no JUDGMENT (a plain canon citation) is still a finding", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"}, check=lambda r: len(comment_rows(r)) == 1)
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["CRAU-116"] = [("command_kind: domain_action", "command_kind: domain_action  # canon: fixture row")]

    @case("fail C11: a two-line YAML comment is one finding", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"}, check=lambda r: len(comment_rows(r)) == 1)
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["CRAU-116"] = [("  - command_id: cmd.docker.run", "  # canon names no kind here;\n  # chose domain_action\n  - command_id: cmd.docker.run")]

    @case("fail C11: a whole-line comment directly above a definition is that definition's, not the previous one's", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"},
          check=lambda r: [e.get("command_id") for e in comment_rows(r)] == ["cmd.runtime.start_fresh_attempt"])
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["EP-236"] = [("  - command_id: cmd.runtime.start_fresh_attempt",
                                           "  # note about start_fresh_attempt\n\n  - command_id: cmd.runtime.start_fresh_attempt")]

    @case("fail C11: a whole-line comment above a key inside a definition stays with that definition", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"},
          check=lambda r: [e.get("command_id") for e in comment_rows(r)] == ["cmd.runtime.open_queue_analysis"])
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["EP-236"] = [("    command_kind: navigation_wrapper",
                                           "    # note inside open_queue_analysis\n    command_kind: navigation_wrapper")]

    @case("fail C11: a comment above the definitions key belongs to the block, not to a definition", 1, {"C11"},
          kinds={"yaml_comment_in_definitions_block"},
          check=lambda r: [e.get("command_id", "") for e in comment_rows(r)] == [""])
    def _(fx: Fixture) -> None:
        fx.raw_block_replace["CRAU-116"] = [("  definitions:", "  # shared conventions for this block\n  definitions:")]

    for style in (">-", "|"):
        @case(f"fail T109: YAML comment on a {style} block-scalar header", 1, {"C11"},
              kinds={"yaml_comment_in_definitions_block"},
              check=lambda r: len(comment_rows(r)) == 1
              and comment_rows(r)[0]["command_id"] == "cmd.docker.image.tag"
              and comment_rows(r)[0]["detail"].endswith("# header comment"))
        def _(fx: Fixture, style=style) -> None:
            tag_args(fx)["new_tag"]["gap_note"] = "fixture marker"
            fx.raw_block_replace["CRAU-115"] = [
                ("gap_note: fixture marker", f"gap_note: {style} # header comment\n          # literal hash text")]

    @case("pass: '# JUDGMENT' inside a quoted scalar and a block scalar of gap fields is not a comment", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["gap_note"] = "see note # JUDGMENT inside a quoted string"
        fx.raw_block_replace["CRAU-116"] = [
            ("    args:\n      image_ref:", "    args:\n      note_probe:\n        type: string\n        required: false\n        default: none\n"
                                           "        provenance: gap\n        gap_note: |\n          # JUDGMENT: block scalar text\n      image_ref:")]

    # nullable (DL-341)
    @case("pass: nullable true on a required field and on an optional field with default null", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["nullable"] = True
        tag_args(fx)["note"] = {"type": "string", "required": False, "nullable": True, "default": None, "provenance": "canon", "source": "fixture"}

    @case("fail C05: nullable is not a boolean", 1, {"C05"}, kinds={"nullable_not_boolean"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["nullable"] = "yes"

    @case("fail C05: nullable on a list item spec is a field-only key", 1, {"C05"}, kinds={"item_has_field_only_key"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["extra_refs"] = {"type": "list", "item": {"type": "ref", "nullable": True}, "required": False, "default": "none",
                                      "provenance": "canon", "source": "fixture"}

    @case("fail C06: default null on a field that is not nullable", 1, {"C06"}, kinds={"literal_default_type_mismatch"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["note"] = {"type": "string", "required": False, "default": None, "provenance": "canon", "source": "fixture"}

    # Enum values keep canon's spelling (DL-341).
    @case("pass: kebab-case enum values keep canon's exact spelling", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["owner_class"] = {"type": "enum", "values": ["thread", "orchestrator-lane", "agent-role"], "required": False,
                                       "default": "agent-role", "provenance": "canon", "source": "fixture W-075"}

    for label, values in [("with surrounding whitespace", ["move", " copy"]), ("that is the empty string", ["move", ""]),
                          ("repeated", ["move", "move"]), ("that is not a string", ["move", 3]),
                          ("that is a mapping (unhashable)", ["move", {"a": 1}])]:
        @case(f"fail C05: an enum value {label}", 1, {"C05"}, kinds={"enum_values_not_unique_trimmed_strings"})
        def _(fx: Fixture, values=values) -> None:
            tag_args(fx)["mode"].update(values=list(values), default="none")

    # Maintenance hold (DL-341 resolution 3 maps it; the owner-state rule itself is DL-333's).
    @case("fail C09: an owner state mapped outside the closed disabled set", 1, {"C09"}, kinds={"map_owner_state_code_invalid"})
    def _(fx: Fixture) -> None:
        fx.map["owner_state_code_map"][1]["maps_to"] = "maintenance_hold"

    # worktree_lifecycle_state when mutating (DL-341, the overlay's "when mutating worktree state").
    def mutating_entry(fx: Fixture) -> dict[str, Any]:
        return next(e for g in fx.map["row_groups"] for e in g["required_identity"] if e["when"] == "mutating")

    @case("fail C07: a mutating command without worktree_lifecycle_state", 1, {"C07"}, kinds={"required_identity_missing"})
    def _(fx: Fixture) -> None:
        del _defs(fx, "cmd.git.worktree.create")["args"]["worktree_lifecycle_state"]

    @case("fail C07: a mutating command typed shell_view still needs worktree_lifecycle_state", 1, {"C07"}, kinds={"required_identity_missing"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.git.worktree.create")
        d["command_kind"] = "shell_view"
        del d["args"]["worktree_lifecycle_state"]

    @case("pass: a domain_action the map lists as not mutating (request_prune) needs no worktree_lifecycle_state", 0, set())
    def _(fx: Fixture) -> None:
        assert "worktree_lifecycle_state" not in _defs(fx, "cmd.git.worktree.request_prune")["args"]

    @case("fail C07: a domain_action the map classifies neither way fails closed", 1, {"C07"}, kinds={"mutating_classification_missing"})
    def _(fx: Fixture) -> None:
        mutating_entry(fx)["not_mutating"] = []

    @case("pass: a non-domain command the map does not classify needs no worktree_lifecycle_state (as before)", 0, set())
    def _(fx: Fixture) -> None:
        mutating_entry(fx)["not_mutating"] = []
        _defs(fx, "cmd.git.worktree.request_prune")["command_kind"] = "shell_view"

    for label, mutate_m, kind in [
            ("the map's mutating evidence is not found in canon",
             lambda fx: mutating_entry(fx)["commands"][0]["evidence"].update(quote="cmd.git.worktree.create deletes a worktree"),
             "map_mutating_evidence_not_found"),
            ("the map's mutating evidence does not name its command",
             lambda fx: mutating_entry(fx)["commands"][0]["evidence"].update(quote="creates a new git worktree"),
             "map_mutating_evidence_does_not_name_command"),
            ("the map lists one command as both mutating and not mutating",
             lambda fx: mutating_entry(fx)["not_mutating"].append(copy.deepcopy(mutating_entry(fx)["commands"][0])),
             "map_mutating_command_listed_twice"),
            ("the map's mutating list names a command outside the row group",
             lambda fx: mutating_entry(fx)["commands"].append({"command_id": "cmd.docker.image.tag", "evidence": {
                 "doc": CATALOG, "unit": "UCC-049", "field": "preserved_exact_tokens", "quote": "cmd.docker.image.tag"}}),
             "map_mutating_command_not_in_row_group"),
            ("the map's mutating entry has no commands",
             lambda fx: mutating_entry(fx).update(commands=[]), "map_required_identity_malformed"),
            ("a mutating list item has no evidence",
             lambda fx: mutating_entry(fx)["not_mutating"][0].pop("evidence"), "map_mutating_entry_malformed"),
            ("the map's mutating evidence occurs only in UCC-230 itself",
             lambda fx: mutating_entry(fx)["commands"][0].update(evidence={"doc": CATALOG, "quote": "cmd.git.worktree.create mutates the worktree"}),
             "map_mutating_evidence_not_found")]:
        @case(f"fail C07: {label}", 1, {"C07"}, kinds={kind})
        def _(fx: Fixture, mutate_m=mutate_m) -> None:
            mutate_m(fx)

    # Identity aliases (DL-341).
    def thread_alias(fx: Fixture) -> None:
        fx.map["identity_aliases"].append({"row_group": "UCC-073..UCC-076", "overlay_name": "thread_id", "canon_name": "conversation_id",
                                           "decision": "DL-341", "evidence": {"doc": CATALOG, "unit": "UCC-073", "field": "canonical_text",
                                                                              "quote": "a conversation named by conversation_id"}})

    def use_conversation_id(fx: Fixture) -> None:
        args = _defs(fx, "cmd.chat.copy_message")["args"]
        args["conversation_id"] = args.pop("thread_id")

    @case("pass: doc-wide evidence for an identity alias found outside UCC-230 counts", 0, set())
    def _(fx: Fixture) -> None:
        fx.map["identity_aliases"][0]["evidence"] = {"doc": CATALOG, "quote": "cmd.chat.memory.verify takes { project_id, gist_id }"}

    @case("fail C07: a recorded alias in use (gist_id) is typed as the identity it stands for", 1, {"C07"}, kinds={"identity_field_type_not_id"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.chat.memory.verify")["args"]["gist_id"]["type"] = "string"

    @case("pass: without the recorded alias, gist_id is an ordinary arg and its type is free", 0, set())
    def _(fx: Fixture) -> None:
        fx.map["identity_aliases"] = []
        _defs(fx, "cmd.chat.memory.verify")["args"]["gist_id"]["type"] = "string"

    @case("fail C07: a definition carries both memory_item_id and its recorded alias gist_id", 1, {"C07"},
          kinds={"identity_alias_and_overlay_name_both_present"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.chat.memory.verify")["args"]["memory_item_id"] = {"type": "id", "required": False, "default": "none", **canon()}

    @case("pass: a recorded alias stands in for a required overlay identity (conversation_id for thread_id)", 0, set())
    def _(fx: Fixture) -> None:
        thread_alias(fx)
        use_conversation_id(fx)

    @case("fail C07: an alias the map does not record does not stand in for a required overlay identity", 1, {"C07"},
          kinds={"required_identity_missing"})
    def _(fx: Fixture) -> None:
        use_conversation_id(fx)

    for label, mutate_a, kind in [
            ("an identity alias's evidence is not found in canon",
             lambda fx: fx.map["identity_aliases"][0]["evidence"].update(quote="cmd.chat.memory.verify takes { gist_id, memory_id }"),
             "map_identity_alias_evidence_not_found"),
            ("an identity alias's evidence does not name the canon name",
             lambda fx: fx.map["identity_aliases"][0]["evidence"].update(quote="verifies one gist"),
             "map_identity_alias_evidence_does_not_name_canon_name"),
            ("an identity alias's overlay name is not an identity of its row group",
             lambda fx: fx.map["identity_aliases"][0].update(overlay_name="artifact_ref"), "map_identity_alias_overlay_name_not_in_row_group"),
            ("an identity alias's canon name is already an overlay identity",
             lambda fx: fx.map["identity_aliases"][0].update(canon_name="artifact_id"), "map_identity_alias_canon_name_already_named"),
            ("an identity alias's decision is not in the Decision Log",
             lambda fx: fx.map["identity_aliases"][0].update(decision="DL-999"), "map_identity_alias_decision_missing"),
            ("an identity alias recorded twice",
             lambda fx: fx.map["identity_aliases"].append(copy.deepcopy(fx.map["identity_aliases"][0])), "map_identity_alias_duplicate"),
            ("an identity alias without evidence",
             lambda fx: fx.map["identity_aliases"][0].pop("evidence"), "map_identity_alias_malformed"),
            ("an identity alias whose doc-wide evidence occurs only in UCC-230 itself",
             lambda fx: fx.map["identity_aliases"][0].update(evidence={"doc": CATALOG, "quote": "gist_id names the memory item"}),
             "map_identity_alias_evidence_not_found"),
            # The quote occurs in UCC-230's own map field and names gist_id, so only the refusal of
            # UCC-230 as its own evidence can fail this case (round 2 S6 finding 8).
            ("an identity alias whose evidence cites UCC-230 itself",
             lambda fx: fx.map["identity_aliases"][0].update(evidence={"doc": CATALOG, "unit": MAP_UNIT, "field": MAP_KEY,
                                                                       "quote": "'canon_name': 'gist_id'"}),
             "map_identity_alias_evidence_not_found")]:
        @case(f"fail C07: {label}", 1, {"C07"}, kinds={kind})
        def _(fx: Fixture, mutate_a=mutate_a) -> None:
            mutate_a(fx)

    # The approve/decline chat-tool branch (DL-341, HITL-038): a conditional exemption.
    def approve(fx: Fixture) -> dict[str, Any]:
        return _defs(fx, "cmd.runtime.approve")

    def node_only_approve(fx: Fixture) -> None:
        d = approve(fx)
        for name in ("blocked_sequence", "allowed_action_id", "node_id"):
            d["args"][name]["required"] = True
            del d["args"][name]["required_when"]
            d["args"][name].pop("forbidden_when", None)
        del d["args"]["approval_kind"], d["args"]["tool_id"]
        del d["identity_exemptions"]

    @case("pass: approve defines both shapes, the blocked identity required only on the node branch", 0, set())
    def _(fx: Fixture) -> None:
        assert approve(fx)["args"]["blocked_sequence"]["required_when"] == {"field": "approval_kind", "in": ["node"]}

    @case("fail C07: a node-only approve leaves the chat-tool branch without a command (exemption not applied)", 1, {"C07"},
          kinds={"conditional_exemption_not_applied"},
          check=lambda r: {e.get("field") for e in r["errors"] if e["kind"] == "conditional_exemption_not_applied"} == {"blocked_sequence", "allowed_action_id"})
    def _(fx: Fixture) -> None:
        node_only_approve(fx)

    @case("fail C07: approve lists the exemption but leaves blocked_sequence optional without required_when", 1, {"C07"},
          kinds={"conditional_exemption_shape_invalid"})
    def _(fx: Fixture) -> None:
        del approve(fx)["args"]["blocked_sequence"]["required_when"]

    @case("fail C07: approve lists the exemption but keeps blocked_sequence required on every branch", 1, {"C07"},
          kinds={"conditional_exemption_shape_invalid"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["blocked_sequence"]["required"] = True

    @case("fail C07: approve requires allowed_action_id on the chat_tool branch too", 1, {"C07"}, kinds={"conditional_exemption_shape_invalid"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["allowed_action_id"]["required_when"]["in"] = ["node", "chat_tool"]

    @case("fail C07: approve's approval_kind does not offer the chat_tool branch", 1, {"C07"}, kinds={"conditional_exemption_branch_not_offered"})
    def _(fx: Fixture) -> None:
        d = approve(fx)
        d["args"]["approval_kind"]["values"] = ["node"]
        del d["args"]["tool_id"]

    @case("fail C07: approve's approval_kind offers a branch that requires neither identity", 1, {"C07"},
          kinds={"conditional_exemption_branch_not_offered"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["approval_kind"]["values"] = ["node", "chat_tool", "another_node"]

    @case("fail C07: approve's approval_kind is nullable, so null requires neither identity", 1, {"C07"},
          kinds={"conditional_exemption_branch_not_offered"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["approval_kind"]["nullable"] = True

    @case("pass: approve may leave approval_kind out when its default is the branch that requires both identities", 0, set())
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["approval_kind"].update(required=False, default="node")

    for left_out, default in (("the exempt branch", "chat_tool"), ("no branch", "none")):
        @case(f"fail C07: approve may leave approval_kind out and its default is {left_out}", 1, {"C07"},
              kinds={"conditional_exemption_branch_not_offered"})
        def _(fx: Fixture, default=default) -> None:
            approve(fx)["args"]["approval_kind"].update(required=False, default=default)

    @case("fail C07: a definition claims a conditional exemption the map does not record", 1, {"C07"},
          kinds={"identity_exemption_not_recorded_in_map"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.runtime.start_fresh_attempt")["identity_exemptions"] = [{"field": "blocked_sequence", "decision": "DL-341", "reason": "x"}]

    @case("fail C07: a conditional exemption in the map without exempt_branch is malformed", 1, {"C07"},
          kinds={"map_identity_exemption_malformed"})
    def _(fx: Fixture) -> None:
        del fx.map["identity_exemptions"][2]["exempt_branch"]

    # ---- DL-341 round 2 (Q5 P0c): the chat-tool branch forbids the node-only fields; the node branch
    # value is a gap.
    @case("fail C07: approve leaves blocked_sequence allowed on the chat_tool branch (no forbidden_when)", 1, {"C07"},
          kinds={"conditional_exemption_not_forbidden_on_exempt_branch"},
          check=lambda r: {e.get("field") for e in r["errors"]} == {"blocked_sequence"})
    def _(fx: Fixture) -> None:
        del approve(fx)["args"]["blocked_sequence"]["forbidden_when"]

    @case("fail C07: approve's forbidden_when names a field other than approval_kind", 1, {"C07"},
          kinds={"conditional_exemption_not_forbidden_on_exempt_branch"})
    def _(fx: Fixture) -> None:
        d = approve(fx)
        d["args"]["allowed_action_id"]["forbidden_when"] = {"field": "run_id", "in": ["chat_tool"]}

    @case("fail C07: approve's forbidden_when also forbids the node branch that requires the field", 1, {"C07"},
          kinds={"conditional_exemption_not_forbidden_on_exempt_branch"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["allowed_action_id"]["forbidden_when"]["in"] = ["chat_tool", "node"]

    @case("fail C07: approve marks approval_kind canon although canon names only its chat_tool value", 1, {"C07"},
          kinds={"conditional_exemption_branch_field_not_gap"})
    def _(fx: Fixture) -> None:
        spec = approve(fx)["args"]["approval_kind"]
        spec.update(provenance="canon", source="fixture")
        del spec["gap_note"]

    # nullable is refused on a required row-group identity and on a restated common field (DL-341, P0c).
    @case("fail C07: nullable on a required row-group identity (blocked_sequence)", 1, {"C07"},
          kinds={"required_identity_nullable"}, check=lambda r: {e.get("field") for e in r["errors"]} == {"blocked_sequence"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.runtime.start_fresh_attempt")["args"]["blocked_sequence"]["nullable"] = True

    @case("fail C07/C08: nullable on run_id, a required identity that is also a common field", 1, {"C07", "C08"},
          kinds={"required_identity_nullable", "common_field_nullable"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.runtime.start_fresh_attempt")["args"]["run_id"]["nullable"] = True

    @case("fail C07: nullable on a conditionally exempted identity (approve blocked_sequence)", 1, {"C07"},
          kinds={"required_identity_nullable"})
    def _(fx: Fixture) -> None:
        approve(fx)["args"]["blocked_sequence"]["nullable"] = True

    @case("fail C07: nullable on a fully exempted identity the definition still carries", 1, {"C07"},
          kinds={"required_identity_nullable"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.runtime.open_queue_analysis")["args"]["blocked_sequence"] = {
            "type": "integer", "required": False, "nullable": True, "default": "none", **canon()}

    @case("fail C07: nullable on a recorded alias's canon name standing for a required identity", 1, {"C07"},
          kinds={"required_identity_nullable"}, check=lambda r: {e.get("field") for e in r["errors"]} == {"conversation_id"})
    def _(fx: Fixture) -> None:
        thread_alias(fx)
        use_conversation_id(fx)
        _defs(fx, "cmd.chat.copy_message")["args"]["conversation_id"]["nullable"] = True

    @case("pass: nullable on an optional row-group identity and on an identity whose rule does not apply", 0, set())
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.container.view_logs")["args"]["container_ref"]["nullable"] = True
        _defs(fx, "cmd.docker.container.view_logs")["args"]["capability_snapshot_ref"] = {
            "type": "ref", "required": False, "nullable": True, "default": "none", **canon()}

    @case("fail C08: a restated common optional field marked nullable", 1, {"C08"}, kinds={"common_field_nullable"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["idempotency_key"] = {"type": "string", "required": False, "nullable": True, "default": "none",
                                           "constraints": {"max_length": 256}, **canon()}

    @case("fail C08: a restated common optional field nullable with default null", 1, {"C08"}, kinds={"common_field_nullable"})
    def _(fx: Fixture) -> None:
        tag_args(fx)["idempotency_key"] = {"type": "string", "required": False, "nullable": True, "default": None, **canon()}

    @case("pass: a restated common optional field kept optional with its canonical type", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["project_id"] = {"type": "id", "required": False, "default": "none", **canon()}

    # Judgment paths: a [] step only on a list field; a list choice has no repeats (DL-341, P0c).
    @case("fail C14: an omitted judgment steps into [] of a field that is not a list", 1, {"C14"},
          kinds={"judgment_key_path_not_a_list"})
    def _(fx: Fixture) -> None:
        judgments(fx).append({"key": "omitted:new_tag[]", "choice": "omitted", "gap_note": "x"})

    @case("fail C14: a field judgment steps into [] of a field that is not a list", 1, {"C14"},
          kinds={"judgment_key_path_not_a_list"})
    def _(fx: Fixture) -> None:
        judgments(fx).append({"key": "field:new_tag[]", "choice": "x", "gap_note": "x"})

    @case("fail C14: an omitted judgment steps into [] of a field the definition does not have", 1, {"C14"},
          kinds={"judgment_key_path_not_a_list"})
    def _(fx: Fixture) -> None:
        judgments(fx).append({"key": "omitted:no_such_list[]", "choice": "omitted", "gap_note": "x"})

    @case("pass: an omitted field under the item of a list field is counted", 0, set(), check=counted(3))
    def _(fx: Fixture) -> None:
        tag_args(fx)["entries"] = {"type": "list", "required": False, "default": "none", **canon(), "item": {
            "type": "object", "fields": {"name": {"type": "string", "required": True, "default": "none", **canon()}}}}
        judgments(fx).append({"key": "omitted:entries[].note", "choice": "omitted", "gap_note": "x"})

    @case("fail C14: a list choice repeats a code", 1, {"C14"}, kinds={"judgment_choice_invalid"})
    def _(fx: Fixture) -> None:
        d = _defs(fx, "cmd.docker.image.tag")
        judgments(fx).append({"key": "error_codes", "choice": d["error_codes"] + ["invalid_args"], "gap_note": "x"})

    @case("fail C07: the map's mutating entry has no not_mutating key", 1, {"C07"}, kinds={"map_required_identity_malformed"})
    def _(fx: Fixture) -> None:
        del mutating_entry(fx)["not_mutating"]

    # The aliases judgment key (DL-341, P0c lead proposal).
    @case("pass: an aliases judgment whose choice is the alias tokens the definition records", 0, set(), check=counted(3))
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.container.view_logs")["judgments"] = [
            {"key": "aliases", "choice": ["cmd.docker.logs"], "gap_note": "fixture: only the compatibility alias is claimed"}]

    @case("pass: an aliases judgment with choice none on a definition that records no alias", 0, set(), check=counted(3))
    def _(fx: Fixture) -> None:
        judgments(fx).append({"key": "aliases", "choice": "none", "gap_note": "fixture: no alias is claimed"})

    @case("fail C14: an aliases judgment names a token the definition does not record", 1, {"C14"},
          kinds={"judgment_choice_differs_from_definition"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.container.view_logs")["judgments"] = [
            {"key": "aliases", "choice": ["cmd.docker.logs", "cmd.docker.tail"], "gap_note": "x"}]

    @case("fail C14: an aliases judgment says none on a definition that records an alias", 1, {"C14"},
          kinds={"judgment_choice_differs_from_definition"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.container.view_logs")["judgments"] = [{"key": "aliases", "choice": "none", "gap_note": "x"}]

    # owner_state_codes (DL-341, P0c lead proposal).
    def verify(fx: Fixture) -> dict[str, Any]:
        return _defs(fx, "cmd.chat.memory.verify")

    @case("pass: owner_state_codes ties maintenance_cutoffs_pending to its mapped code not_configured", 0, set())
    def _(fx: Fixture) -> None:
        verify(fx)["owner_state_codes"] = [{"owner_state": "maintenance_cutoffs_pending", "code": "not_configured"}]

    for label, entries, code, kind in [
            ("owner_state_codes is not a list", {"owner_state": "maintenance_cutoffs_pending", "code": "not_configured"},
             "C14", "owner_state_codes_not_list"),
            ("owner_state_codes is an empty list", [], "C14", "owner_state_codes_not_list"),
            ("an owner_state_codes entry has no code", [{"owner_state": "maintenance_cutoffs_pending"}],
             "C14", "owner_state_code_entry_malformed"),
            ("an owner_state_codes entry has an unknown key",
             [{"owner_state": "maintenance_cutoffs_pending", "code": "not_configured", "note": "x"}], "C14", "owner_state_code_entry_malformed"),
            ("an owner state listed twice", [{"owner_state": "maintenance_cutoffs_pending", "code": "not_configured"},
                                             {"owner_state": "maintenance_cutoffs_pending", "code": "not_configured"}],
             "C14", "owner_state_code_duplicate"),
            ("an owner state the map does not record", [{"owner_state": "dedup_hold_pending", "code": "not_configured"}],
             "C09", "owner_state_not_in_map"),
            ("an owner state code that is not one of the definition's disabled_reason_codes",
             [{"owner_state": "dirty_worktree", "code": "blocked_state_required"}], "C09", "owner_state_code_not_in_disabled_reason_codes")]:
        @case(f"fail {code}: {label}", 1, {code}, kinds={kind})
        def _(fx: Fixture, entries=entries) -> None:
            verify(fx)["owner_state_codes"] = copy.deepcopy(entries)

    @case("fail C09: an owner state code that differs from the map's code", 1, {"C09"},
          kinds={"owner_state_code_differs_from_map"},
          check=lambda r: {e["kind"] for e in r["errors"]} == {"owner_state_code_differs_from_map"})
    def _(fx: Fixture) -> None:
        verify(fx)["disabled_reason_codes"] = ["not_configured", "degraded"]
        verify(fx)["owner_state_codes"] = [{"owner_state": "maintenance_cutoffs_pending", "code": "degraded"}]

    @case("fail C09: the map records one owner state twice", 1, {"C09"}, kinds={"map_owner_state_duplicate"})
    def _(fx: Fixture) -> None:
        fx.map["owner_state_code_map"].append({"owner_state": "dirty_worktree", "maps_to": "degraded", "sources": ["fixture"]})

    # No review or evidence references inside a definitions block (DL-341, P0c).
    def review_rows(result: dict[str, Any]) -> list[dict[str, Any]]:
        return [e for e in result["errors"] if e["kind"] == "review_reference_in_definitions_block"]

    for label, text in [
            ("a review round and finding", "no field carried the new tag (review r1 finding 9)"),
            ("a round-1 finding", "fixed after the round 1 finding on tags"),
            ("a fix-round report name", "a spelling drift listed as a canon conflict in fix-r1-S1"),
            ("the fix-round brief", "the definition follows the table, as the fix-round brief directs"),
            ("a review file name", "see r2-opus-S3 for the reasoning"),
            ("the review folder", "per defs-review/R1-DECISIONS call 5"),
            ("the owner-answers folder", "settled in owner-answers/q5/RESOLUTIONS.md"),
            ("the evidence share", "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/notes.md"),
            ("a ledger lineage path", "the name comes from Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/matrix.json"),
            ("a fix report's canon-conflict label", "Canon conflict C2: the row says query?"),
            ("a Q5 design section", "classed with the context selector (DESIGN 4.6)")]:
        @case(f"fail C11: a gap_note names review or evidence material ({label})", 1, {"C11"},
              kinds={"review_reference_in_definitions_block"},
              check=lambda r: [(e.get("command_id"), e.get("field")) for e in review_rows(r)] == [("cmd.docker.image.tag", "args.new_tag.gap_note")])
        def _(fx: Fixture, text=text) -> None:
            tag_args(fx)["new_tag"]["gap_note"] = text

    for reference in ("ledgers/v2/intake/state/matrix.json", "pldg-20260627-001-feature-intake"):
        @case(f"fail T173: ledger lineage {reference}", 1, {"C11"},
              kinds={"review_reference_in_definitions_block"})
        def _(fx: Fixture, reference=reference) -> None:
            tag_args(fx)["new_tag"]["gap_note"] = f"The field name comes from {reference}"

    @case("pass T173: product ledger names are allowed", 0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["gap_note"] = "The ledger_ref may be used by cmd.artifacts.show_in_ledger."

    for reference in ("round 2 S1 finding 6", "Round 1 S4 U1", "S3 finding 7", "S2 map item 1",
                      "Sol r6", "Astra r1", "P0c worker", "owner-answers q5", "design.md 4.3",
                      "pm-mail 1107140349-9370", "round-two review", "amended 2026-10-17, review r1 finding 6",
                      "(amended 2026-10-17, review r1), then see Sol r6"):
        @case(f"fail T110: review citation {reference}", 1, {"C11"},
              kinds={"review_reference_in_definitions_block"},
              check=lambda r: [e.get("field") for e in review_rows(r)] == ["args.new_tag.gap_note"])
        def _(fx: Fixture, reference=reference) -> None:
            tag_args(fx)["new_tag"]["gap_note"] = reference

    for quote in ("the pane opens (amended 2026-10-17, review r1: use the picker)",
                  "Amended 2026-10-10 (R35 review, SMPFS-092): the access policy keeps its rows"):
        @case(f"pass T110: canon amendment marker in {quote}", 0, set())
        def _(fx: Fixture, quote=quote) -> None:
            tag_args(fx)["image_ref"]["source"] = quote

    @case("fail C11: a judgment's gap_note names a review finding", 1, {"C11"},
          kinds={"review_reference_in_definitions_block"},
          check=lambda r: [(e.get("command_id"), e.get("field")) for e in review_rows(r)] == [("cmd.docker.image.tag", "judgments[0].gap_note")])
    def _(fx: Fixture) -> None:
        judgments(fx)[0]["gap_note"] = "no typed owner request exists (review r1 finding 11)"

    @case("fail C11: a local result field's source names the evidence share", 1, {"C11"},
          kinds={"review_reference_in_definitions_block"},
          check=lambda r: [(e.get("command_id"), e.get("field")) for e in review_rows(r)] == [("local:DockerImageTagResultV1", "fields.image_ref.gap_note")])
    def _(fx: Fixture) -> None:
        fx.results["CRAU-115"]["DockerImageTagResultV1"]["fields"]["image_ref"]["gap_note"] = "see PuppetMaster-Evidence/q5"

    @case("pass: preview, reviewed, the compile review, a Plans design doc and a canon conflict without a label are not review references",
          0, set())
    def _(fx: Fixture) -> None:
        tag_args(fx)["new_tag"]["gap_note"] = ("the preview names it; the reviewed dry-run scan record; the compile review may "
                                               "re-token it; assistant-chat-design.md:341; Canon conflict: two rows disagree; round 2 of retries")

    @case("pass: an evidence path in the owner unit's source_lineage is not in a definitions block", 0, set())
    def _(fx: Fixture) -> None:
        fx.owner_unit_overrides["CRAU-115"] = {"source_lineage": [
            "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/defs-review/r1-opus-S1.md (review r1 finding 9)"]}

    def external(fx: Fixture, defined: bool = True) -> None:
        cmd = "cmd.docker.container.stats"
        fx.doc_suffix[CATALOG] = fence({"plan_unit_id": "UCC-231", "unit_type": "requirement",
            "canonical_text": f"{cmd} shows container stats", "preserved_exact_tokens": [cmd]})
        fx.map["outside_range_commands"] = [{"command_id": cmd, "catalog_unit": "UCC-231",
            "owner_unit": "CRAU-115", "row_group": "UCC-049..UCC-053",
            "evidence": {"doc": CATALOG, "unit": "UCC-231", "field": "canonical_text",
                         "quote": f"{cmd} shows container stats"}}]
        if defined:
            definition = copy.deepcopy(_defs(fx, "cmd.docker.image.tag"))
            definition.update(command_id=cmd, ucc_units=["UCC-231"], aliases=[])
            fx.definitions[cmd] = definition
            fx.blocks["CRAU-115"][1].append(cmd)

    @case("pass Q5b: closed external route gets the ordinary definition rules", 0, set())
    def _(fx: Fixture) -> None:
        external(fx)

    @case("fail Q5b: missing external definition", 1, {"C02"}, kinds={"missing_definition"})
    def _(fx: Fixture) -> None:
        external(fx, False)

    @case("fail Q5b: duplicate external route", 1, {"C03"}, kinds={"map_external_command_duplicate"})
    def _(fx: Fixture) -> None:
        external(fx)
        fx.map["outside_range_commands"] *= 2

    @case("fail Q5b: external registration quote is false", 1, {"C03"}, kinds={"map_external_registration_not_found"})
    def _(fx: Fixture) -> None:
        external(fx)
        fx.map["outside_range_commands"][0]["evidence"]["quote"] += " invented"

    @case("fail Q5b: malformed external route", 1, {"C03"}, kinds={"map_external_command_malformed"})
    def _(fx: Fixture) -> None:
        external(fx, False)
        fx.map["outside_range_commands"][0].pop("owner_unit")

    @case("fail Q5b: scoped command cannot be smuggled into external list", 1, {"C02", "C03"},
          kinds={"map_external_command_already_scoped_or_excluded"})
    def _(fx: Fixture) -> None:
        external(fx, False)
        fx.map["outside_range_commands"][0]["command_id"] = "cmd.docker.image.tag"

    @case("fail Q5b: duplicate external definition gets ordinary coverage rule", 1, {"C02"},
          kinds={"duplicate_definition"})
    def _(fx: Fixture) -> None:
        external(fx)
        fx.blocks["CRAU-115"][1].append("cmd.docker.container.stats")

    @case("fail Q5b: external field still needs provenance", 1, {"C11"}, kinds={"canon_without_source"})
    def _(fx: Fixture) -> None:
        external(fx)
        fx.definitions["cmd.docker.container.stats"]["args"]["image_ref"].pop("source")

    @case("pass Q5b: unresolved token stays a question without expanding scope", 0, set())
    def _(fx: Fixture) -> None:
        fx.map["unresolved_tokens"] = [{"token": "cmd.docker.remove", "question_id": "Q-ID1",
            "judgment": "propose an alias", "alternative": "retire",
            "evidence": {"doc": CATALOG, "quote": "cmd.docker.image.tag"}}]

    @case("fail Q5b: unresolved standing without an alternative", 1, {"C04"}, kinds={"map_unresolved_token_malformed"})
    def _(fx: Fixture) -> None:
        fx.map["unresolved_tokens"] = [{"token": "cmd.docker.remove", "question_id": "Q-ID1",
            "judgment": "propose an alias", "evidence": {"doc": CATALOG, "quote": "cmd.docker.image.tag"}}]

    @case("fail Q5b: unresolved standing duplicated", 1, {"C04"}, kinds={"map_unresolved_token_duplicate_or_routed"})
    def _(fx: Fixture) -> None:
        entry = {"token": "cmd.docker.remove", "question_id": "Q-ID1", "judgment": "propose alias",
                 "alternative": "retire", "evidence": {"doc": CATALOG, "quote": "cmd.docker.image.tag"}}
        fx.map["unresolved_tokens"] = [entry, copy.deepcopy(entry)]

    def typed(fx: Fixture) -> dict[str, Any]:
        body = {"format": TYPED_FORMAT, "owner_unit": "CV-369", "vocabulary": OVERLAY_REF,
                "contracts": {
                    "SlackDestinationProfileV1": {"fields": {
                        "credential_ref": {"type": "secret_ref", "required": True, "default": "none", **canon()}}},
                    "NotificationDestinationProfileV1": {"discriminator": "provider", "discriminator_source": "external",
                        "branches": {"slack": "SlackDestinationProfileV1"}}}}
        fx.doc_suffix["Plans/Contracts_V0.md"] = fence({"plan_unit_id": "CV-369", "unit_type": "schema_contract",
            "owner_doc": "Plans/Contracts_V0.md"}) + fence({TYPED_ROOT_KEY: body})
        _defs(fx, "cmd.docker.image.tag")["args"].update({
            "provider": {"type": "enum", "values": ["slack"], "required": True, "default": "none", **canon()},
            "profile": {"type": "contract", "ref": "Plans/Contracts_V0.md#CV-369/NotificationDestinationProfileV1",
                        "discriminator_source": {"arg": "provider"},
                        "required": True, "default": "none", **canon()}})
        return body

    def replace_typed(fx: Fixture, body: dict[str, Any]) -> None:
        fx.doc_suffix["Plans/Contracts_V0.md"] = fence({"plan_unit_id": "CV-369", "unit_type": "schema_contract",
            "owner_doc": "Plans/Contracts_V0.md"}) + fence({TYPED_ROOT_KEY: body})

    @case("pass Q5b: named typed contract and provider discriminator", 0, set())
    def _(fx: Fixture) -> None:
        typed(fx)

    for carrier in ("owner_request", "owner_result"):
        @case(f"fail ASTRA: external union as {carrier}", 1, {"C05" if carrier == "owner_request" else "C10"},
              kinds={f"{carrier}_unresolved"})
        def _(fx: Fixture, carrier=carrier) -> None:
            typed(fx)
            definition = _defs(fx, "cmd.docker.image.tag")
            target = definition if carrier == "owner_request" else definition["result"]
            target[carrier] = "Plans/Contracts_V0.md#CV-369/NotificationDestinationProfileV1"
            definition["judgments"] = [entry for entry in definition["judgments"] if entry["key"] != carrier]

    @case("pass ASTRA: in-record union as owner_result", 0, set())
    def _(fx: Fixture) -> None:
        body = internal_typed(fx)
        replace_typed(fx, body)
        _defs(fx, "cmd.docker.image.tag")["result"]["owner_result"] = (
            "Plans/Contracts_V0.md#CV-369/NotificationDestinationProfileV1")

    @case("fail Q5b: bare unit reference is not a typed contract", 1, {"C05"}, kinds={"contract_ref_unresolved"})
    def _(fx: Fixture) -> None:
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"] = {
            "type": "contract", "ref": "Plans/Executor_Protocol.md#EP-200", "required": True, "default": "none", **canon()}

    @case("fail Q5b: missing named contract", 1, {"C05"}, kinds={"named_contract_not_found"})
    def _(fx: Fixture) -> None:
        typed(fx)
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"]["ref"] = "Plans/Contracts_V0.md#CV-369/Missing"

    @case("fail Q5b: typed field obeys required default and provenance rules", 1, {"C05", "C06", "C11"},
          kinds={"type_not_in_vocabulary", "required_field_has_literal_default", "provenance_missing"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["credential_ref"] = {
            "type": "untyped", "required": True, "default": "raw"}
        replace_typed(fx, body)

    @case("fail Q5b: unknown discriminator branch", 1, {"C05"}, kinds={"typed_discriminator_branch_unresolved"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["NotificationDestinationProfileV1"]["branches"]["slack"] = "Missing"
        replace_typed(fx, body)

    @case("fail Q5b: discriminator differs from provider enum", 1, {"C05"}, kinds={"contract_discriminator_values_mismatch"})
    def _(fx: Fixture) -> None:
        typed(fx)
        _defs(fx, "cmd.docker.image.tag")["args"]["provider"]["values"] = ["discord"]

    @case("pass Q5b: internal discriminator uses required const values", 0, set())
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["NotificationDestinationProfileV1"]["discriminator_source"] = "in_record"
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"].pop("discriminator_source")
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"] = {
            "type": "const", "value": "slack", "required": True, "default": "none", **canon()}
        replace_typed(fx, body)

    @case("fail Q5b: internal discriminator const mismatch", 1, {"C05"}, kinds={"typed_discriminator_branch_value_mismatch"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["NotificationDestinationProfileV1"]["discriminator_source"] = "in_record"
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"].pop("discriminator_source")
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"] = {
            "type": "const", "value": "discord", "required": True, "default": "none", **canon()}
        replace_typed(fx, body)

    def internal_typed(fx: Fixture) -> dict[str, Any]:
        body = typed(fx)
        body["contracts"]["NotificationDestinationProfileV1"]["discriminator_source"] = "in_record"
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"].pop("discriminator_source")
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"] = {
            "type": "const", "value": "slack", "required": True, "default": "none", **canon()}
        return body

    @case("fail R2: nullable in-record const", 1, {"C05"}, kinds={"typed_discriminator_branch_value_mismatch"})
    def _(fx: Fixture) -> None:
        body = internal_typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"]["nullable"] = True
        replace_typed(fx, body)

    for mode in ("nullable", "optional", "omitted"):
        @case(f"fail R2: {mode} external selector", 1, {"C05"},
              kinds={"external_discriminator_source_missing_or_invalid"} if mode == "omitted" else {"external_discriminator_not_guaranteed"})
        def _(fx: Fixture, mode=mode) -> None:
            typed(fx)
            args = _defs(fx, "cmd.docker.image.tag")["args"]
            if mode == "omitted":
                del args["provider"]
            elif mode == "optional":
                args["provider"]["required"] = False
            else:
                args["provider"]["nullable"] = True

    for location in ("nested", "list", "nested_list"):
        for supplied in (True, False):
            @case(f"{'pass' if supplied else 'fail'} R2: {location} selector supply {supplied}",
                  0 if supplied else 1, set() if supplied else {"C05"},
                  kinds=set() if supplied else {"external_discriminator_not_guaranteed"})
            def _(fx: Fixture, location=location, supplied=supplied) -> None:
                typed(fx)
                args = _defs(fx, "cmd.docker.image.tag")["args"]
                provider, profile = args.pop("provider"), args.pop("profile")
                provider["required"] = supplied
                if "list" in location:
                    item = {k: v for k, v in profile.items() if k not in ("required", "default", "provenance", "source")}
                    profile = {"type": "list", "item": item, "required": True, "default": "none", **canon()}
                if "nested" in location:
                    args["bundle"] = {"type": "object", "fields": {"provider": provider, "profile": profile},
                                      "required": True, "default": "none", **canon()}
                else:
                    args.update(provider=provider, profile=profile)

    @case("pass R2: external selector checked default", 0, set())
    def _(fx: Fixture) -> None:
        typed(fx)
        _defs(fx, "cmd.docker.image.tag")["args"]["provider"].update(required=False, default="slack")

    for covered in (True, False):
        @case(f"{'pass' if covered else 'fail'} R2: conditional selector coverage {covered}",
              0 if covered else 1, set() if covered else {"C05"},
              kinds=set() if covered else {"external_discriminator_not_guaranteed"})
        def _(fx: Fixture, covered=covered) -> None:
            typed(fx)
            args = _defs(fx, "cmd.docker.image.tag")["args"]
            args["mode"] = {"type": "enum", "values": ["a", "b"], "required": True, "default": "none", **canon()}
            args["provider"].update(required=False, required_when={"field": "mode", "in": ["a"]})
            args["profile"].update(required=False, required_when={"field": "mode", "in": ["a"]},
                                   forbidden_when={"field": "mode", "in": ["b"]} if covered else {"field": "mode", "in": ["a"]})

    for correct in (True, False):
        @case(f"{'pass' if correct else 'fail'} R2: evidence line {correct}",
              0 if correct else 1, set() if correct else {"C05"},
              kinds=set() if correct else {"evidence_line_mismatch"})
        def _(fx: Fixture, correct=correct) -> None:
            evidence = fx.map["non_definition_tokens"][0]["evidence"]
            fx.doc_suffix["Plans/LineHint.md"] = evidence["quote"] + "\n"
            evidence["doc"] = "Plans/LineHint.md"
            evidence.pop("unit", None)
            evidence.pop("field", None)
            evidence["line"] = 2 if correct else 3

    for location in ("correct", "map", "other_unit", "other_field", "doc_map"):
        @case(f"{'pass' if location == 'correct' else 'fail'} ASTRA: evidence hint {location}",
              0 if location == "correct" else 1, set() if location == "correct" else {"C05"},
              kinds=set() if location == "correct" else {"evidence_line_mismatch"})
        def _(fx: Fixture, location=location) -> None:
            external(fx)
            evidence = fx.map["outside_range_commands"][0]["evidence"]
            quote = evidence["quote"]
            fx.doc_suffix[CATALOG] += fence({"plan_unit_id": "UCC-232", "canonical_text": quote})
            # Also duplicate the quote in a different field of the correctly named unit.
            fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
                "preserved_exact_tokens:", f"other_field: {quote}\npreserved_exact_tokens:", 1)
            if location == "doc_map":
                evidence = fx.map["non_definition_tokens"][0]["evidence"]
                quote = evidence["quote"]
                evidence.pop("unit")
                evidence.pop("field")
            evidence["line"] = 1
            text = fx.files()[CATALOG]
            occurrences = list(re.finditer(re.escape(quote), text))
            selected = {"map": 0, "doc_map": 0, "correct": 1, "other_field": 2, "other_unit": 3}[location]
            evidence["line"] = line_of(text, occurrences[selected].start())

    @case("fail T232: evidence hint at an aliased field's anchor", 1, {"C05"}, kinds={"evidence_line_mismatch"})
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        # The named field's value becomes an alias; the quote stays on the anchor's line in another key.
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "other_source: &q " + quote + "\ncanonical_text: *q", 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("other_source: &q " + quote))

    @case("pass T242: reused anchored key with an alias value in another mapping keeps a correct hint", 0, set())
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        # The nested mapping reuses the anchored key with an alias value; the root field's own
        # value is a physically present scalar, so its hint stays valid.
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "&k canonical_text: &q " + quote + "\nother_source:\n  *k: *q", 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("&k canonical_text:"))

    @case("pass T242: anchored key reused at root with a plain value keeps a correct hint", 0, set())
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        # The key is first anchored in a nested mapping with an alias value, then reused at the
        # root with a plain value; only the nested occurrence is alias-valued.
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "other_source: &q " + quote + "\nmetadata:\n  &k canonical_text: *q\n*k: " + quote, 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("*k: " + quote))

    @case("fail T243: evidence hint into a comment inside an alias-containing sequence", 1, {"C05"},
          kinds={"evidence_line_mismatch"})
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        # The sequence resolves to the quote, but the hinted line is a YAML comment inside the
        # sequence's outer source bounds, not a source occurrence of the field's value.
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "other_source: &q " + quote + "\ncanonical_text:\n- *q\n# " + quote, 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("# " + quote))

    @case("pass T243: alias-containing sequence with a local item keeps a correct local hint", 0, set())
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "other_source: &q " + quote + "\ncanonical_text:\n- *q\n- " + quote, 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("- " + quote))

    @case("fail T243: alias-containing sequence refuses a hint at the other field's anchor", 1, {"C05"},
          kinds={"evidence_line_mismatch"})
    def _(fx: Fixture) -> None:
        external(fx)
        evidence = fx.map["outside_range_commands"][0]["evidence"]
        quote = evidence["quote"]
        fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
            "canonical_text: " + quote,
            "other_source: &q " + quote + "\ncanonical_text:\n- *q", 1)
        evidence["line"] = 1
        text = fx.files()[CATALOG]
        evidence["line"] = line_of(text, text.index("other_source: &q " + quote))

    for shape in ("anchor", "tag", "literal_header", "folded_header", "tag_comment", "anchor_comment", "alias_header"):
        for correct in (False, True):
            @case(f"{'pass' if correct else 'fail'} T245: {shape} hint at {'value' if correct else 'property or comment'}",
                  0 if correct else 1, set() if correct else {"C05"},
                  kinds=set() if correct else {"evidence_line_mismatch"})
            def _(fx: Fixture, shape=shape, correct=correct) -> None:
                external(fx)
                entry = fx.map["outside_range_commands"][0]
                command_quote = entry["evidence"]["quote"]
                quote = {"anchor": "attempt_id", "tag": "str"}.get(shape, command_quote)
                prefix = {"anchor": "&attempt_id", "tag": "!!str", "literal_header": "|",
                          "folded_header": ">", "tag_comment": "!!str", "anchor_comment": "&q",
                          "alias_header": "|"}[shape]
                header = prefix + (" # " + quote if "header" in shape or "comment" in shape else "")
                replacement = f"canonical_text:\n- {header}\n  {quote}\n- {command_quote}"
                if shape == "alias_header":
                    replacement = (f"other_source: &q {command_quote}\ncanonical_text:\n- *q\n"
                                   f"- {header}\n  {quote}")
                fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
                    "canonical_text: " + command_quote, replacement, 1)
                # The ordinary registration stays intact; this nested locator isolates a
                # single-token property quote without weakening the command's evidence.
                evidence = entry["locator_probe"] = {"doc": CATALOG, "unit": "UCC-231",
                                                       "field": "canonical_text", "quote": quote, "line": 1}
                text = fx.files()[CATALOG]
                marker = "  " + quote if correct else "- " + header
                evidence["line"] = line_of(text, text.index(marker, text.index(replacement)))

    for correct in (True, False):
        @case(f"{'pass' if correct else 'fail'} T255: repeated quote {'inside the value' if correct else 'starts in the anchor'}",
              0 if correct else 1, set() if correct else {"C05"},
              kinds=set() if correct else {"evidence_line_mismatch"})
        def _(fx: Fixture, correct=correct) -> None:
            external(fx)
            evidence = fx.map["outside_range_commands"][0]["evidence"]
            cmd = fx.map["outside_range_commands"][0]["command_id"]
            quote = f"retry {cmd} retry"
            if correct:
                replacement = f"canonical_text: &retry {cmd} {quote}"
            else:
                replacement = f"canonical_text:\n- &retry {cmd} retry\n- {quote}"
            fx.doc_suffix[CATALOG] = fx.doc_suffix[CATALOG].replace(
                "canonical_text: " + evidence["quote"], replacement, 1)
            evidence.update(quote=quote, line=1)
            text = fx.files()[CATALOG]
            evidence["line"] = line_of(text, text.index("&retry", text.index(replacement)))

    @case("fail MAX1: deleted in-record discriminator", 1, {"C05"}, kinds={"typed_discriminator_branch_value_mismatch"})
    def _(fx: Fixture) -> None:
        body = internal_typed(fx)
        del body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"]
        replace_typed(fx, body)

    @case("fail MAX1: optional in-record discriminator", 1, {"C05"}, kinds={"typed_discriminator_branch_value_mismatch"})
    def _(fx: Fixture) -> None:
        body = internal_typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["provider"]["required"] = False
        replace_typed(fx, body)

    @case("fail MAX1: missing union supply declaration", 1, {"C05"}, kinds={"typed_contract_shape"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        del body["contracts"]["NotificationDestinationProfileV1"]["discriminator_source"]
        replace_typed(fx, body)

    @case("fail MAX1: missing external use-site source", 1, {"C05"}, kinds={"external_discriminator_source_missing_or_invalid"})
    def _(fx: Fixture) -> None:
        typed(fx)
        _defs(fx, "cmd.docker.image.tag")["args"]["profile"].pop("discriminator_source")

    @case("fail MAX1: external source names absent arg", 1, {"C05"}, kinds={"external_discriminator_source_missing_or_invalid"})
    def _(fx: Fixture) -> None:
        typed(fx)
        del _defs(fx, "cmd.docker.image.tag")["args"]["provider"]

    @case("pass MAX1: external owner selector", 0, set())
    def _(fx: Fixture) -> None:
        typed(fx)
        args = _defs(fx, "cmd.docker.image.tag")["args"]
        del args["provider"]
        args["profile"]["discriminator_source"] = {"owner": "stored_destination.provider"}

    @case("fail Q5b: typed block format and owner placement", 1, {"C03", "C14"},
          kinds={"typed_block_format", "typed_block_owner_or_placement"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["format"] = "unknown"
        replace_typed(fx, body)
        fx.doc_suffix["Plans/Contracts_V0.md"] = fx.doc_suffix["Plans/Contracts_V0.md"].replace("schema_contract", "requirement")

    @case("fail Q5b: typed contract unknown shape", 1, {"C05"}, kinds={"typed_contract_shape"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["extra"] = True
        replace_typed(fx, body)

    @case("fail Q5b: typed discriminator malformed", 1, {"C05"}, kinds={"typed_discriminator_malformed"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["NotificationDestinationProfileV1"]["discriminator"] = "not a field"
        replace_typed(fx, body)

    @case("fail Q5b: typed block cannot contain plan_unit_id", 1, {"C14"}, kinds={"typed_block_format"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["plan_unit_id"] = {
            "type": "string", "required": False, "default": "none", **canon()}
        replace_typed(fx, body)

    @case("fail Q5b: typed block must be adjacent to its unit", 1, {"C03"}, kinds={"typed_block_owner_or_placement"})
    def _(fx: Fixture) -> None:
        typed(fx)
        fx.doc_suffix["Plans/Contracts_V0.md"] = fx.doc_suffix["Plans/Contracts_V0.md"].replace(
            "\n```yaml\ntyped_contracts:", "\nintervening prose\n```yaml\ntyped_contracts:")

    @case("fail Q5b: duplicate typed block", 1, {"C03"}, kinds={"second_typed_block_for_owner_unit"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        fx.doc_suffix["Plans/Contracts_V0.md"] += fence({TYPED_ROOT_KEY: body})

    @case("fail Q5b: typed contracts needs a nonempty mapping", 1, {"C05"}, kinds={"typed_contracts_not_mapping"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"] = {}
        replace_typed(fx, body)

    @case("fail Q5b: typed contract name malformed", 1, {"C05"}, kinds={"typed_contract_malformed"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["invalid name"] = {"fields": {"ok": {"type": "boolean", "required": True, "default": "none", **canon()}}}
        replace_typed(fx, body)

    @case("fail Q5b: typed root has an extra top-level key", 1, {"C05", "C14"}, kinds={"typed_block_top_level_malformed"})
    def _(fx: Fixture) -> None:
        typed(fx)
        fx.doc_suffix["Plans/Contracts_V0.md"] = fx.doc_suffix["Plans/Contracts_V0.md"].replace(
            "\ntyped_contracts:\n", "\nextra: true\ntyped_contracts:\n")

    @case("fail Q5b: typed YAML comment", 1, {"C11"}, kinds={"yaml_comment_in_definitions_block"})
    def _(fx: Fixture) -> None:
        typed(fx)
        fx.doc_suffix["Plans/Contracts_V0.md"] = fx.doc_suffix["Plans/Contracts_V0.md"].replace(
            "\ntyped_contracts:\n", "\ntyped_contracts: # invisible choice\n")

    @case("fail Q5b: typed evidence reference", 1, {"C11"}, kinds={"review_reference_in_definitions_block"})
    def _(fx: Fixture) -> None:
        body = typed(fx)
        body["contracts"]["SlackDestinationProfileV1"]["fields"]["credential_ref"]["source"] = "owner-answers/q5"
        replace_typed(fx, body)

    @case("fail Q5b: malformed quoted typed block is discovered", 1, {"C14"}, kinds={"typed_block_yaml_error"})
    def _(fx: Fixture) -> None:
        fx.doc_suffix["Plans/Contracts_V0.md"] = '\n```yaml\n"typed_contracts": [broken\n```\n'

    return cases, cli_cases, post_checks


def run_cli_check(plans_files: dict[str, str]) -> tuple[int, str, str]:
    """Run this script as the CLI on an isolated temporary Plans directory (--plans-root --json)."""
    with tempfile.TemporaryDirectory(prefix="pm-command-payload-defs-") as tmp:
        root = Path(tmp)
        for rel, text in plans_files.items():
            dest = root / rel[len("Plans/"):]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
        proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--plans-root", str(root), "--json"],
                              capture_output=True, text=True, check=False)
        return proc.returncode, proc.stdout, proc.stderr


def self_test() -> int:
    failures = 0
    cases, cli_cases, post_checks = build_cases()
    for name, mutate, exit_expected, errors_expected, warnings_expected in cases:
        fx = Fixture()
        mutate(fx)
        try:
            result = run_check(Corpus(files=fx.files()))
            exit_code = 1 if result["status"] == "fail" else 0
            errors = {row["code"][:3] for row in result["errors"]}
            warnings = {row["code"][:3] for row in result["warnings"]}
        except ParseError:
            exit_code, errors, warnings, result = 2, set(), set(), None
        ok = exit_code == exit_expected and errors == errors_expected and warnings == warnings_expected
        if ok and name.startswith("pass: minimal") and result is not None:
            ok = [c["command_id"] for c in result["contested"]] == ["cmd.chat.worktree.bind_existing"] and result["counts"]["missing_definitions"] == 0
        if ok and name in post_checks:
            ok = result is not None and post_checks[name](result)
        status = "ok" if ok else "FAIL"
        print(f"{status} {name}")
        if not ok:
            failures += 1
            print(f"     expected exit={exit_expected} errors={sorted(errors_expected)} warnings={sorted(warnings_expected)}; "
                  f"got exit={exit_code} errors={sorted(errors)} warnings={sorted(warnings)}")
            if result is not None:
                for row in result["errors"] + result["warnings"]:
                    print("     ", json.dumps(row, sort_keys=True))
    for name, mutate, exit_expected, errors_expected, warnings_expected in cli_cases:
        fx = Fixture()
        mutate(fx)
        exit_code, stdout, stderr = run_cli_check(fx.files())
        ok = exit_code == exit_expected and stderr == ""
        result: dict[str, Any] | None = None
        try:
            result = json.loads(stdout)
        except json.JSONDecodeError:
            ok = False
        if ok and exit_code in (0, 1):
            errors = {row["code"][:3] for row in result["errors"]}
            warnings = {row["code"][:3] for row in result["warnings"]}
            ok = result.get("status") == ("fail" if exit_expected == 1 else "pass") and errors == errors_expected and warnings == warnings_expected
        status = "ok" if ok else "FAIL"
        print(f"{status} {name}")
        if not ok:
            failures += 1
            print(f"     expected exit={exit_expected} errors={sorted(errors_expected)} warnings={sorted(warnings_expected)}; "
                  f"got exit={exit_code} stderr={stderr!r} stdout={stdout[:500]!r}")
    # Unit checks of merge-key resolution: a string-tagged << is literal, a plain << is a merge.
    for name, text, expect in [("unit: string-tagged << is not a merge key", "!!str <<: 1", False),
                               ("unit: plain << with a mapping is a merge key", "<<: {a: 1}", True)]:
        root = yaml.compose(text, Loader=yaml.SafeLoader)
        got = _is_merge_key(root.value[0][0])
        print(f"{'ok' if got == expect else 'FAIL'} {name}")
        failures += got != expect
    for name, text, expect in [("unit: string-tagged << block does not use a merge", "command_payload_definitions:\n  x: {!!str <<: 1}", False),
                               ("unit: merge inside a block is detected", "a: &a {b: 1}\ncommand_payload_definitions:\n  <<: *a", True)]:
        got = _block_uses_merge(text)
        print(f"{'ok' if got == expect else 'FAIL'} {name}")
        failures += got != expect
    # A genuinely quoted or escaped nested plan_unit_id key, with no plain `plan_unit_id:` text in the
    # block, must give C14 block_contains_plan_unit_id; the name as scalar text must not (Astra r2).
    def _kinds(extra: str) -> set[str]:
        fx = Fixture()
        fx.doc_suffix["Plans/Probe_Doc.md"] = "\n\n```yaml\n" + extra + "\n```\n"
        return {row.get("kind") for row in run_check(Corpus(files=fx.files()))["errors"]}
    for name, extra, expect in [
            ("unit: a double-quoted nested plan_unit_id key is forbidden",
             'command_payload_definitions:\n  meta: {"plan_unit_id": "x"}', True),
            ("unit: an escaped nested plan_unit_id key is forbidden",
             'command_payload_definitions:\n  meta: {"plan' + chr(92) + 'x5funit_id": "x"}', True),
            ("unit: plan_unit_id as scalar text is not a forbidden key",
             'command_payload_definitions:\n  meta: {note: "plan_unit_id"}', False)]:
        assert "plan_unit_id:" not in extra
        got = "block_contains_plan_unit_id" in _kinds(extra)
        print(f"{'ok' if got == expect else 'FAIL'} {name}")
        failures += got != expect
    usage_cases = [("cli usage --json with a missing option value", ["--json", "--plans-root"]),
                   ("cli usage: an abbreviated --js is rejected (exit 2, plain usage error)", ["--js"]),
                   ("cli usage --json with an unknown option", ["--json", "--bogus-option"]),
                   ("cli usage --json with a nonexistent plans root", ["--json", "--plans-root", "/nonexistent/pm-defs-check-root"])]
    for name, args in usage_cases:
        run = subprocess.run([sys.executable, str(Path(__file__).resolve()), *args], capture_output=True, text=True)
        if "--json" not in args:
            ok = run.returncode == 2 and run.stdout == "" and "unrecognized arguments" in run.stderr
        else:
            try:
                body = json.loads(run.stdout)
                ok = run.returncode == 2 and run.stderr == "" and body.get("status") == "error" and bool(body.get("error"))
            except json.JSONDecodeError:
                ok = False
        print(f"{'ok' if ok else 'FAIL'} {name}")
        if not ok:
            failures += 1
            print(f"     got exit={run.returncode} stdout={run.stdout[:300]!r} stderr={run.stderr[:300]!r}")
    total = len(cases) + len(cli_cases) + len(usage_cases) + 4 + 3
    print(f"self-test: {total - failures}/{total} cases passed")
    return 0 if failures == 0 else 1


class _UsageError(Exception):
    pass


class _JsonAwareParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        raise _UsageError(message)


def _usage_failure(message: str, want_json: bool, parser: argparse.ArgumentParser | None = None) -> int:
    if want_json:
        print(json.dumps({"check": "command-payload-defs", "status": "error", "error": message}, indent=2, sort_keys=True))
    else:
        if parser is not None:
            parser.print_usage(sys.stderr)
        print(f"command-payload-defs: error: {message}", file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    want_json = "--json" in raw_args
    # No option abbreviations: `--js` is rejected like any unknown option, so the JSON decision
    # below and the parser agree on spelling (Sol r9).
    parser = _JsonAwareParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--json", action="store_true", help="print the sorted machine report")
    parser.add_argument("--self-test", action="store_true", help="run the in-memory fixture cases; reads no repository file")
    parser.add_argument("--plans-root", type=Path, default=ROOT / "Plans", help="Plans directory (default: this repository's)")
    try:
        args = parser.parse_args(raw_args)
    except _UsageError as exc:
        return _usage_failure(str(exc), want_json, parser)
    except SystemExit as exc:  # --help
        return 2 if exc.code else 0
    if args.self_test:
        return self_test()
    if not args.plans_root.is_dir():
        return _usage_failure(f"--plans-root {args.plans_root} is not a directory", args.json)
    try:
        result = run_check(Corpus(plans_root=args.plans_root.resolve()))
    except ParseError as exc:
        if args.json:
            print(json.dumps({"check": "command-payload-defs", "status": "error", "error": str(exc)}, indent=2, sort_keys=True))
        else:
            print(f"command-payload-defs: error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - the machine-readable report must always print
        if args.json:
            print(json.dumps({"check": "command-payload-defs", "status": "error",
                              "error": f"{type(exc).__name__}: {exc}"}, indent=2, sort_keys=True))
        else:
            print(f"command-payload-defs: error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if args.json else render_text(result))
    return 1 if result["status"] == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main())
