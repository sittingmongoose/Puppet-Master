#!/usr/bin/env python3
from __future__ import annotations

import argparse
import array
import bisect
import collections
import copy
import datetime
import difflib
import hashlib
import itertools
import json
import math
import os
import random
import re
import shlex
import subprocess
import sys
import zlib
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
COMPILER_VERSION = "0.16.0"
FORMAT_CHECKS_FROM = (0, 5, 0)
AMENDMENT_CHECKS_FROM = (0, 6, 0)
ROUND4_CHECKS_FROM = (0, 7, 0)
ROUND5_CHECKS_FROM = (0, 8, 0)
ROUND6_CHECKS_FROM = (0, 9, 0)
ROUND7_CHECKS_FROM = (0, 10, 0)
ROUND8_CHECKS_FROM = (0, 11, 0)
ROUND10_CHECKS_FROM = (0, 13, 0)
ROUND12_PACKET_FROM = (0, 15, 0)
ROUND12_CARDS_FROM = (0, 15, 1)
ROUND13_PACKET_FROM = (0, 16, 0)
CONTEXT_TARGET_BYTES = 200000
CONTEXT_CEILING_BYTES = 256000
OPTIONAL_POOL_BYTES = 50000
COORDINATOR_STATES = ("ready", "started", "landed", "done", "reopened", "revoked", "blocked")
EXPORTED_STATES = ("intake_pending",) + COORDINATOR_STATES
SCREENSHOT_HARNESS = "slint_headless_screenshot"
HARNESS_TABLE: tuple[tuple[tuple[str, ...], str, tuple[str, ...], str | None], ...] = (
    (("unit", "property", "api", "contract", "database"), "cargo_test", ("cap:rust_toolchain",), None),
    (("exit_code", "output", "filesystem"), "cli_run", ("cap:rust_toolchain",), None),
    (("launch", "window", "accessibility"), "slint_headless", ("cap:rust_toolchain", "cap:headless_display"), None),
    (("screenshot", "visual"), SCREENSHOT_HARNESS, ("cap:rust_toolchain", "cap:headless_display"),
     "visual_evidence_required"),
    (("browser_dom", "console", "network"), "browser_session", ("cap:browser",), "browser_session_required"),
    (("emulator_logs",), "emulator_session", ("cap:emulator",), "emulator_required"),
)
SHARE_ID = re.compile(r"(?P<id>[A-Za-z0-9][A-Za-z0-9_.-]*-[0-9A-Za-z]+)#(?P<n>[1-9][0-9]*)")
RUST_CHECK_ID = re.compile(r"[a-z][a-z0-9_]*")
RUST_KEYWORDS = frozenset((
    "as", "break", "const", "continue", "crate", "else", "enum", "extern", "false", "fn", "for", "if", "impl", "in", "let",
    "loop", "match", "mod", "move", "mut", "pub", "ref", "return", "self", "Self", "static", "struct", "super", "trait",
    "true", "type", "unsafe", "use", "where", "while", "async", "await", "dyn", "abstract", "become", "box", "do", "final",
    "macro", "override", "priv", "typeof", "unsized", "virtual", "yield", "try"))
STAYS_WORDING = "passes on base:"
NEON_DRAFTER = "gemini-4-neon-xhigh"
DESIGN_DRAFTERS = ("claude-opus-", "claude-fable-")
DRAFTING_STAGE = "nodeseed_candidate_drafting"
BUILD_PHASE_SCHEMA = "Plans/plans_to_code_handoff.schema.json"
EVIDENCE_REF = re.compile(r"(?P<path>.+)@(?P<sha>[0-9a-f]{64})")
UNBLOCK_KINDS = ("completeness", "referee")
PLAN_TEXT_ORACLE = "plan_text"
PLAN_TEXT_KEPT = re.compile(
    r"\b(?:heading|anchor|section boundary)(?:\s+and\s+[\w-]+)?\s+(?:remains?\b|(?:is|are)\s+(?:preserved|retained|kept)\b)")
FEATURE_STATES = ("checked", "accepted")
LATER_FEATURE_STATES = ("leftover", "intake_pending", "ready", "started", "landed", "done", "reopened", "revoked")
SCREEN_ROUTE = "gui_frontend_worker"
UNNAMED_LEFTOVER_STEP = ("the managing step names the later WorkNode before the gate, and --for-gate and --for-dispatch "
                         "refuse it unnamed")
CFG_TEST_DECLARATION = re.compile(
    r"#\s*\[\s*cfg\s*\(\s*test\s*\)\s*\]\s*(?:#\s*\[[^\]]*\]\s*)*(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+(\w+)\s*;")
MODULE_DECLARATION = re.compile(r"(?:#\s*\[[^\]]*\]\s*)*(?:pub(?:\s*\([^)]*\))?\s+)?\bmod\s+(\w+)\s*;")
T3_SETTLED_STATE = "contract-only"
T3_CONTRACT_ONLY = "no T3 overlap: contract code only"
T3_REFS_ROOT = Path("/mnt/Cursor/PM-Experiments/build-coord")
T3_KEY = re.compile(r"t3:(?P<area>[A-Za-z0-9][A-Za-z0-9_-]*)(?:@(?P<digest>[0-9a-f]{16}))?")
BUILT_SET = re.compile(r"H|P|L|W|S[1-9][0-9]*")
SET_NAME = re.compile(r"[A-RT-Z]|S[1-9][0-9]*")


def valid_set(name: Any) -> bool:
    return isinstance(name, str) and SET_NAME.fullmatch(name) is not None
SET_NUMBERS = 999
DECISION_STORE_NAME = "managing-decisions.jsonl"
SPEED_BOUNDS = ("at_most", "at_least")
CLOCK_SEAM_STUB = "stub:clock-seam"
SOURCE_NUMBER = re.compile(r"(?<![\w.,])(\d+(?:,\d{3})*)(?!\w|[.,]\d)")
RUST_AREAS = ("src", "tests", "benches", "examples")
BUILTIN_HOSTS = ("5950X", "1070ti", "Nas1")
LANDED_STATES = ("landed", "done")
HANDED_OFF_STATES = ("intake_pending", "ready", "started", "landed", "done", "reopened", "revoked")
FEATURE_SETS = ("P", "L")
SPEED_COUNT = re.compile(r"\b\d[\d,]*\s+(?:(?:timed|repeated|consecutive|measured|warm|cold|sequential|separate|independent)\s+)?"
                         r"(?:runs?|samples?|iterations?|repetitions?|trials?|measurements?|times)\b", re.I)
REGISTRATION_LINE = re.compile(r"(?:#\[cfg\(test\)\]\n)?(?:pub(?:\(crate\))? )?mod [A-Za-z_][A-Za-z0-9_]*;")
SCHEMA_ID = "pm.bootstrap.worknode.v0"
FILL = "__fill__"
LINEAGE_QUESTION = "Does anything in these lines still bind?"
LINEAGE_CUT_REASONS = {
    "lineage_block": "a lineage block", "self_retired": "retired by its own note", "pointed": "retired by a nearby note",
    "retraction": "a retirement note", "amended": "superseded by an amendment", "lineage_section": "a section marked lineage",
    "retired_heading": "under a retired heading", "retired_in_part": "retired in part, the rest shown",
    "marked": "marked in place by a retirement note, nothing cut",
}
GAP_REFUSED_STATUSES = ("checked", "accepted")
CREATIVE_SHOWN = ("gui", "creative")
CRITERION_NUMBER = re.compile(r"(?<![\w§.-])\d+(?:[.,]\d+)*")
CRITERION_MODAL = re.compile(r"\b(must|shall|never)\b", re.I)
CRITERION_CASE = re.compile(r"`([^`\n]{2,80})`|\"([^\"\n]{2,80})\"")

GOVERNANCE_DOCS = frozenset({
    "Plans/Decision_Log.md", "Plans/00-plans-index.md", "Plans/Plan_Document_System.md",
    "Plans/Planning_Ledger_System.md", "Plans/Bootstrap_Planning_Migration.md", "Plans/rewrite-tie-in-memo.md",
    "Plans/Crosswalk.md", "Plans/Document_Packaging_Policy.md", "Plans/DRY_Rules.md", "Plans/Glossary.md",
})
PLAN_WIDE_RULE_DOCS = ("Plans/DRY_Rules.md", "Plans/Architecture_Invariants.md")
DECISION_DOC = "Plans/Decision_Log.md"
OWNER_RULES_BUDGET = 40000
SIZE_FLAG_RANGES = 20
CONTEXT_SIZE_FLAG = 200000
MANAGING_GAP_DISPOSITIONS = ("open_gap", "owner_question", "card_for_jared")
OWNER_RULE_MAX_CHARS = 2400
CONTRACT_ONLY_MODE = re.compile(
    r"production_intent|without_admission|payload_definition|schema_only$|"
    r"(?:^|_)static_\w*(?:command|wiring|fixture|registration|registry|alias|note|audit)\w*_only$|wiring_(?:intent|rule)_only$|"
    r"(?:^|_)plan(?:ning)?_only|(?:^|_)planning(?:_[a-z]+)*_only$|reference_only$|lineage_only")
CODE_NOUN = r"(?:runtime(?! (?:proof|readiness|certification|acceptance))|(?:native )?handlers?|writers?|implementation|code)"
UNIT_WIDE_NO_CODE = re.compile(
    r"^Planning only\b|"
    rf"^No\b[^.]*\b{CODE_NOUN}\b[^.]*\b(?:follows?|is created|are created) (?:from|by) this "
    r"(?:PlanUnit|unit|preparation|specification)\b|"
    rf"^Acceptance of this (?:specification|PlanUnit|unit) creates no\b[^.]*\b{CODE_NOUN}\b|"
    r"\b(?:This|The) plan(?: itself)? (?:executes nothing|is not executed)\b|\bplan only, not executed\b", re.I)
NOT_BUILT = re.compile(
    r"\bplan document only\b|\b(?:this|the) (?:PlanUnit|unit|plan|specification)(?: itself)? must not be "
    r"(?:built|implemented|executed)\b|^Planning only\b|"
    r"\b(?:This|The) plan(?: itself)? (?:executes nothing|is not executed)\b|\bplan only, not executed\b", re.I)
EVIDENCE_MARKER = re.compile(
    r"\bnot (?:executable (?:work|tasks?|queues?)|implementation code)\b|\b(?:or|not) (?:WorkNodes or )?executable tasks\b|"
    r"\bevidence only\b|\bas (?:[\w/-]+ )*(?:source|source-lineage|presentation|compatibility) (?:evidence|concepts?)"
    r"(?: only)?\.?$", re.I)
EVIDENCE_SENTENCE = re.compile(
    r"^Preserve\b|\bpreserv\w* .*\bas .*\b(?:evidence|lineage|concepts?|metadata)\b|\bpreserv\w* .*\bevidence without creating\b", re.I)
CURRENT_DISPOSITION = re.compile(r"^Current (?:selected )?(?:assignment|disposition|registration)\b[^:\n]*:.*$", re.M)
ADOPTION_GATE = re.compile(r"\b(?:producer|native|owner) adoption\b", re.I)
ADOPTION_RECORDED = re.compile(
    r"\b(?:producer|native|owner) adoption (?:is|was|has been) (?:complete|completed|recorded|closed)\b|"
    r"\b(?:records?|recorded|completes?|completed) (?:the )?(?:producer|native|owner) adoption\b", re.I)
ADOPTION_PENDING = re.compile(
    r"\b(?:producer|native|owner) adoption (?:is |remains |stays )?(?:pending|open|incomplete|outstanding|"
    r"not (?:yet )?(?:complete|completed|recorded|closed))\b|"
    r"\b(?:pending|awaiting|until|before) (?:the )?(?:required )?(?:producer|native|owner) adoption\b", re.I)


def family_adopted(line: str) -> bool:
    return bool(ADOPTION_RECORDED.search(line)) and not ADOPTION_PENDING.search(line)
NATIVE_OBLIGATION = re.compile(
    r"^(?:Native|Actual)\b[^.]*\b(?:required and NOT_RUN|authored obligations, NOT_RUN|remains? NOT_RUN)\b|"
    r"\bstatic models? do not prove\b", re.I)
ADOPTION_BLOCKER = "producer_adoption:"
PREPARATION_NO_CODE = "No writer, handler or native availability follows from this preparation."
CHECKER_SCRIPT = re.compile(r"scripts/(pm7?[-_][\w.-]+\.py)")
PLAN_CHECKERS = frozenset({"pm-plan-index.py", "pm-plans-verify.py", "pm-plan-migration.py", "pm-shard-plans.py"})
RULE_TEXT = re.compile(
    r"\b(?:must|shall|never|always|only|default|defaults|required|requires|forbid\w*|cannot|may not|at most|at least|"
    r"precedence|wins|fails? closed|reject\w*|refus\w*|exactly|sole|invariant)\b", re.I)
STALE_HEADING = re.compile(
    r"\((?:retired|superseded|obsolete|deprecated|stale)\)|\([^)]*\blineage\b[^)]*\)|\bsource[- ]lineage (?:copy|only)\b|"
    r"\bduplicate\b.*\bcopy\b|^compatibility/source[- ]lineage\b|^(?:explicit )?superseded\b|\bsuperseded dispositions?\b|"
    r"\baudit-lineage notes\b|^historical note\b", re.I)
UNIT_HEADING = re.compile(r"[A-Z][A-Z0-9]{0,7}-\d{2,4}[A-Z]?\b")
STALE_NOTE = re.compile(r"^[>*\s]*(?:Superseded|Retired)\b")
SECTION_LINEAGE = re.compile(
    r"\bthis (?:section|block|subsection)\b[^.;]*\b(?:is|are) (?:lineage|retired|superseded)\b|"
    r"^[>*\s]*(?:Superseded|Retired)(?=\s*[\u2014(:]|\s+\d{4}-).{0,120}?\b(?:compatibility/)?source[- ]lineage only\b", re.I)
NOTE_LEAD = re.compile(r"^[\"'>*\s-]*(?:Superseded|Retired)\b(?: in part)?(?=\s+\d{4}-\d{2}-\d{2}|\s+by\b|\s+here\b|\s*[(:\u2014])")
NOTE_LABEL = re.compile(r"[\"'>*\s-]*(?:Superseded|Retired)\b[^:]*:")
SELF_RETIRED = re.compile(
    r"^[\"'>*\s-]*(?:Superseded|Retired)\b[^:\n]*?\b(?:lineage|clause|verbatim|findable|migration input)\b[^:\n]*:")
RETIRED_ITEM = re.compile(
    r"^(?:[-*+]|\d+[.)])\s+(?:\*\*[^*\n]*\((?:retired|superseded)\b[^*\n]*\*\*|(?:Superseded|Retired)\b[^:\n]*?\b(?:lineage|migration input)\b[^:\n]*:)")
STALE_CLAUSE = re.compile(
    r"\b(?:is|are|remains?|stays?|was|were|kept|retained|preserved|preserves?)\b[^.;]*?\b(?:lineage|superseded|retired|"
    r"historical|history|findable)\b|\bno longer (?:apply|applies|certify|certifies|binds?|exists?|holds?)\b|\bretires?\b", re.I)
LIVE_CLAUSE = re.compile(r"\b(?:stands?|survives?|unchanged|carr(?:y|ies) over|supersedes|replaces|governs?)\b", re.I)
STILL_CURRENT = re.compile(r"\b(?:remains?|stays?|still) current\b|\beverything else stands\b", re.I)
STALE_VERB = re.compile(
    r"\s*(?:\([^)]*\)\s*)?(?:is|are|remains?|stays?|was|were|no longer|preserves?)\b")
REPLACED = re.compile(r"\b(?:superseded|replaced|retired) by (?!DL-\d|its retirement)|\bgive way to\b|\bnow\b", re.I)
LOCATION = re.compile(r"\b(?!DL-)[A-Z][A-Z0-9]{0,7}-\d{2,4}[A-Z]?\b|Plans/[\w./-]+|#[A-Z][\w-]*-\d+")
POINTER = re.compile(
    r"\b(?P<noun>paragraphs?|composition|text|passages?|prose|dispositions|rules|units|fields|keys|accounting|tables?|rows?|"
    r"diagrams?|sketch|tree|matrix|matrices|block|lists?|bullets|items|entries|sentence|wording|clause|rule|line|signature|"
    r"example|statement)\s+(?P<dir>above|below)\b(?!\s+(?:on|about|for|that|which|of)\b)", re.I)
COLUMN_POINTER = re.compile(
    r"\bthe\s+(?P<column>(?:[\w`/-]+\s+){1,4}?)columns?\s+(?P<dir>above|below)\s+(?:is|are)\s+(?:now\s+)?"
    r"(?:history|historical|lineage|retired|superseded)\b", re.I)
TEXT_NOUN_WORDS = r"(?:sentences?|statements?|clauses?|wording|rules?|claims?|lines?)"
WORDED_RETIRED = re.compile(
    r"\b(?:the|its|their)\s+(?:(?:\d{4}-\d{2}-\d{2}|earlier|prior|former|original|old|previous)\s+)*" + TEXT_NOUN_WORDS +
    r"\s+(?:here\s+)?that\s+(?P<what>[^;]+?)(?:,\s+and\s+(?P<more>[^;]+?),)?\s+(?:is|are|was|were)\s+(?:now\s+)?"
    r"(?:retired|superseded|withdrawn)\b", re.I)
WORDED_DESCRIPTOR = re.compile(
    r"^(?:the|its|their)\s+(?P<desc>[\w`-]+(?:\s+[\w`-]+){0,3}?)\s+(?P<noun>" + TEXT_NOUN_WORDS + r")\s+(?P<dir>above|below)$",
    re.I)
NO_LONGER_HEADLINE = re.compile(
    r"^[\"'>*\s-]*(?:Amended|Updated|Revised)\b[^\u2014:\n]*(?:\u2014|--|:)\s*(?P<subject>(?:the|its|their)\s+[\w`-]+"
    r"(?:\s+[\w`-]+){0,3}?)\s+no longer\s+(?P<verb>[a-z]+)\b", re.I)
PRESERVED_THERE = re.compile(r"\b(?:is|are) (?:preserved|kept|retained) (?P<dir>above|below)\b", re.I)
LINEAGE_LABEL = re.compile(
    r"^(?![^:]*[.;]\s)(?=.{0,120}$)[>*\s-]*(?:(?![^:]*\b(?:must|shall|required|requires|never)\b)[^:]*\b(?:source|import|compatibility)[-/ ]lineage\b[^:]*|"
    r"[^:]*\b(?:is|are|remains?|stays?)\b[^:.;]*\blineage\b[^:]*|(?:primary )?(?:source[- ])?lineage):\s*$", re.I)
AMENDED = re.compile(
    r"(?:^|[,;(]\s*)(?P<subject>(?:(?!\b(?:above|below)\b)[^\s,;()]+\s+){1,14}?)"
    r"(?P<dir>above|below)\s+(?:(?:is|are|was|were)\s+(?:now\s+)?(?:superseded|retired|replaced|withdrawn)|"
    r"no longer appl(?:y|ies))\b(?!\s+(?:for|in|within|on|outside|only)\b)|"
    r"\b(?:the|its|their)\s+(?:earlier|prior|former)\s+(?P<earlier>(?:[^\s,;()]+\s+){0,8}?[^\s,;()]+)\s+(?:is|are)\s+"
    r"(?:superseded|retired|replaced)\b(?!\s+(?:for|in|within|on|outside|only)\b)", re.I)
SUBJECT_TAIL = re.compile(r"\s+(?:named|described|listed|shown|used|given|stated)(?:\s+here)?\s*$", re.I)
SUBJECT_SPLIT = re.compile(r",\s*|\s+(?:and|or)\s+", re.I)
COORDINATED = re.compile(r"^(?:and|or)\s|\s(?:and|or)\s", re.I)
NOT_A_CONJUNCT = re.compile(
    r"^(?:under|when|if|after|before|since|as|in|for|with|from|by|per|because|although|while|once|until|unless|where|on|"
    r"at|to|here|there|now|then|thus|so|not|no|nor|never|neither|except|excluding|but|rather|instead|only|unlike|other)\b|"
    r"\b(?:is|are|was|were|be|been|has|have|had|must|shall|will|may|can|does|do|did|not|never|except|instead|rather)\b|"
    r"[;:()\[\]{}=]|^(?:[-*+]|\d+[.)])\s", re.I)
LABEL = re.compile(r"\b[A-Z][\w-]*(?:\s+(?:in|of|to|on|for|with|as)\s+[A-Z][\w-]*)+|\b[A-Z][a-z]+ \d+\b")
CODE_NAME = re.compile(r"^(?:(?:the|its|their|these|those)\s+)?`([A-Za-z][\w.:/-]*[_.:/\d][\w.:/-]*)`", re.I)
RELATIVE = re.compile(r"\s(?:that|which|who|whose|where|saying|stating)\s", re.I)
ANAPHOR = re.compile(r"^[\"'(*\s]*(?:its|their|it|they|this|these|those|such)\b", re.I)
LIST_CONJUNCTION = re.compile(r"(?:and|or)\s+", re.I)
COORDINATED_HEAD = re.compile(r"(?:\b(?:and|or|nor)|[&/,])\s*$", re.I)
LIVE_IN_LINEAGE = re.compile(
    r"\b(?:remains?|stays?|still) current\b|\b(?:is|are|remains?) required\b|\bremains? the\b|\bstill requires?\b|" +
    LIVE_CLAUSE.pattern, re.I)
LIVE_CONTINUATION = re.compile(
    LIVE_CLAUSE.pattern + r"|\b(?:replaced|superseded) by\b|\b(?:is|are|remains?|stays?) (?:still )?(?:required|current)\b", re.I)
AMENDMENT_LEAD = re.compile(r"^[\"'>*\s-]*(?:Amended|Updated|Revised)\b")
CODE_SPAN = re.compile(r"`[^`]*`")
BACK_REFERENCE = re.compile(
    r"\b(?:this|that|these|those|such|the (?:same|retired|former|old|earlier|previous))\s+[a-z]|"
    r"^[\"'(*\s]*the\s+[a-z]+\s+(?:is|are|was|were|has|have|must|may|can|stays?|remains?)\b", re.I)
STOP_TERMS = frozenset({"the", "and", "with", "its", "their", "for", "from", "that", "this", "these", "those", "into", "onto",
                        "each", "every", "any", "all", "not", "are", "was", "were", "has", "have", "who", "which", "old",
                        "new", "now", "one", "two", "three", "four", "five", "six", "per", "via", "own"})
QUOTED = re.compile(r"[\"\u201c]([^\"\u201d]{12,})[\"\u201d]")
CLAUSE_END = re.compile(r"(?<=[.;:])\s+")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z`\"'(*])")
CLAUSE_PART = re.compile(r";\s+|:\s+")
ALTERNATIVE_JOINTS = (", or ", ", and ", " or ")
SHARED_QUALIFIER = re.compile(r"\s(subject to\b.*)$", re.I)
WHOLE_SPAN = frozenset({"paragraph", "paragraphs", "composition", "text", "passage", "passages", "prose", "dispositions",
                        "rules", "units", "accounting", "matrix", "matrices"})
ONE_SPAN = frozenset({"row", "fields", "keys"})
LIST_SPAN = frozenset({"list", "lists", "bullets", "items", "entries"})
NAMED_ITEM = frozenset({"sentence", "wording", "clause", "rule", "line", "signature", "example", "statement"})
TEXT_NOUNS = NAMED_ITEM | LIST_SPAN | WHOLE_SPAN | frozenset({"claim", "claims", "note", "notes", "statements", "sentences",
                                                               "bullet", "examples", "lines", "clauses"})
RULE_TERM = re.compile(r"[a-z][a-z0-9_.:/-]{2,}")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
YAML_KEY = re.compile(r"^\s*(?:- )?[\w-]+:(\s+(?![>|][-+]?\s*$).*)?$")
LIST_START = re.compile(r"^(?:[-*+]|\d+[.)])\s")
TABLE_RULE = re.compile(r"^\|[\s:|-]+\|?$")

UNIT_ID = re.compile(r"\b[A-Z][A-Z0-9]{0,7}-\d{2,4}[A-Z]?\b")
PLAN_PATH = re.compile(r"Plans/[\w./-]+\.(?:json|jsonl)")
STRICT_UNIT_ID = re.compile(r"(?<![\w-])(?P<prefix>[A-Z][A-Z0-9]{1,7})-(?P<number>\d{2,4}[A-Z]?)(?:-A\d{3})?(?![\w-])")
SECTION_NUMBER = r"\d+(?:\.\d+)*(?:[A-Za-z](?![A-Za-z]))?"
SECTION_REF = re.compile(
    r"(?:(?P<doc>(?:Plans/)?[A-Za-z][\w-]*(?:\.md)?)(?:\s*(?=\u00a7)|\s+(?=[Ss]ections?\s)))?"
    rf"(?:\u00a7\s*|\b[Ss]ections?\s+)(?P<first>{SECTION_NUMBER})")
SECTION_JOINER = re.compile(
    rf"\s*(?P<joint>,|\band\b|\bor\b|\bthrough\b|\bto\b|\u2013)\s*(?P<mark>\u00a7\s*)?(?P<number>{SECTION_NUMBER})(?![\w-])")
RANGE_JOINTS = frozenset({"through", "to", "\u2013"})
STANDARD_LEAD = re.compile(r"\b(?:RFC|ISO|IEC|ECMA|IEEE|POSIX|NIST|FIPS|W3C)\b[\s/-]*[\d.:-]*\s*$")
TRAILING_DOC = re.compile(
    r"^\s+(?:of|in)\s+(?:the\s+)?(?:(?P<standard>RFC|ISO|IEC|ECMA|IEEE|POSIX|NIST|FIPS|W3C)\b|"
    r"(?P<doc>(?:Plans/)?[A-Za-z][\w-]*(?:\.md)?))")
LINEAGE_SECTION_LEAD = frozenset({"source", "sources"})
DOC_ANCHOR = re.compile(r"(?P<path>(?:Plans/)?[A-Za-z][\w-]*\.md)#(?P<anchor>[A-Za-z0-9](?:[\w.-]*\w)?)")
ANCHOR_TAG = re.compile(r"<a\s+id=\"([^\"]+)\"\s*>")
BARE_ANCHOR = re.compile(r"`#([A-Za-z](?:[\w.-]*\w)?)`")
ANCHOR_ONLY = re.compile(r"^\s*<a\s+id=\"[^\"]+\"\s*>\s*</a>\s*$")
CONTRACT_REF_LINE = re.compile(r"^\s*ContractRef:")
KEY_TOKEN = re.compile(r"[A-Za-z][\w:/*-]*(?:[._][\w:/*-]+)+(?:\.\*)?")
TABLE_CAPTION = re.compile(r"^\*\*`([A-Za-z][\w.:/-]*)`[^*\n]{0,40}\*\*")
LIST_DEFINITION = re.compile(
    r"^\s{0,3}[-*+]\s+(?:\*\*)?`([A-Za-z][\w.:/-]*)`(?:\*\*)?\s*(?:MUST\b|must\b|:|\u2014|=|is\b|are\b|means\b)")
NAMED_SECTION = re.compile(r"\b(?P<label>Case|Appendix|Annex|Part)\s+(?P<name>[A-Z]?-?\d+(?:\.\d+)*[a-z]?)\b")
DOC_BINDING = re.compile(
    r"\b(?:(?:defined|specified|owned|governed|described|set out|required|listed)\s+(?:in|by)|per|follows?|"
    r"must follow|as (?:defined|specified) in)\s+(?:the\s+)?(?P<doc>(?:Plans/)?[A-Z][\w-]*(?:\.md)?)"
    r"(?!\s*(?:\u00a7|#|[Ss]ections?\s+\d|[A-Z][A-Z0-9]{0,7}-\d))(?![\w-])(?!\.[A-Za-z])")
DOC_LIST_MORE = re.compile(
    r"(?:\s*,\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+)(?:the\s+)?(?P<doc>(?:Plans/)?[A-Z][\w-]*(?:\.md)?)(?![\w-])(?!\.[A-Za-z])")
TITLE_PHRASE = re.compile(r"[ \t]+(?P<phrase>[A-Z][\w-]*(?:[ \t]+(?:[A-Z][\w-]*|\d[\w.-]*))*)")
TITLE_MATCHES = 3
TABLE_KEY = re.compile(r"^[A-Za-z][\w:/-]*(?:[._][\w:/-]+)+$")
FIELD_KEY_DOCS = 3
ROWS_PER_KEY = 6
WILDCARD_KEYS = 12
RISKY_TEXT = re.compile(
    r"state machine|lifecycle|idempoten|retry|retries|replay|recover|restore|crash|atomic|ordering|concurren|"
    r"lock|lease|multiple writers|single writer|permission|authori[sz]|secret|credential|encrypt",
    re.I,
)
BOILERPLATE = [re.compile(p) for p in (
    r"^(?:No|no) WorkNodes, NodeSeeds\b[^.]*\bare created(?: by this (?:PlanUnit|compile|unit|record|disposition))?"
    r"(?:; [^.]*)?\.$",
    r"^The retired bridge does not create WorkNodes, NodeSeeds\b[^.]*\.$",
    r"^\S+ no longer uses source_preserving_planunit mode and creates no WorkNodes\b[^.]*\.$",
    r"^Planning acceptance only; no implementation, WorkNodes, NodeSeeds\b[^.]*\.$",
    r"^No command, handler, event, or runtime behaviour is admitted, and no WorkNodes, NodeSeeds\b[^.]*\.$",
    r"^(?:Source examples|Source example paths|Checklists and placement notes)\b[^.]*\bare preserved as "
    r"(?:compatibility/source-lineage )?plan evidence(?: or attached coverage)? and do not create\b[^.]*\.$",
    r"^(?:The )?[Cc]overed source (?:span|spans|lines|spans or source lines) remains? losslessly available for "
    r"exact-text audit\.$",
    r"^The covered (?:fact|requirement) (?:is|remains) represented by a fine-grained PlanUnit instead of "
    r"(?:only )?the (?:residual|retired) source-preserving bridge\.$",
    r"^(?:Exact )?(?:ContractRefs|Exact tokens|Regexes|Exact regexes)\b[^.]*\b(?:source lineage|owner boundaries|"
    r"negative constraints|owner/consumer boundaries)\b[^.]*\bremain (?:traceable|preserved)\.$",
    r"^ContractRefs, anchors(?: or aliases)?, exact tokens, and negative constraints from the source spans? "
    r"remain preserved\.$",
    r"^ContractRefs, anchors(?: or aliases)?, examples, negative constraints, compatibility notes, "
    r"stale/retired dispositions,[^.]*remain traceable\.$",
    r"^ContractRefs, examples, negative constraints, compatibility notes, stale/retired dispositions,[^.]*"
    r"remain traceable\.$",
    r"^(?:The |This )?(?:covered )?behavior is addressable through (?:this )?(?:fine-grained )?[\w\s/-]*?PlanUnits? "
    r"instead of (?:broad )?\S+(?: source-preserving)? coverage\.$",
    r"^This behavior is addressable through \S+ instead of broad \S+ source-preserving coverage\.$",
    r"^The covered behavior is addressable through this fine-grained PlanUnit instead of \S+\.$",
    r"^.+ remains addressable as a fine-grained [\w\s/&-]+ PlanUnit(?: with source-span coverage)?\.$",
    r"^This [\w\s/-]+ PlanUnit remains addressable with source-span coverage for [^.]+\.$",
    r"^The covered [\w\s/-]+ (?:fact|requirement) (?:is|remains) represented by a fine-grained PlanUnit instead of "
    r"(?:only )?the (?:residual|retired) source-preserving bridge\.$",
    r"^(?:Plans/)?[\w./-]+ remains the owner for [^.]+ while referenced owners?(?: docs)? retain their own "
    r"contracts\.$",
    r"^OpenCode-derived behavior remains reference lineage unless the named Puppet Master owner doc explicitly "
    r"adopts it\.$",
    r"^The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as "
    r"canonical product prose\.$",
    r"^Duplicate source spans are recorded as duplicate coverage and do not create separate implementation "
    r"scope\.$",
    r"^Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future "
    r"audits through this PlanUnit\.$",
)]
TIER_RANK = {"low": 0, "medium": 1, "standard": 1, "high": 2, "xhigh": 3, "audit": 4}
KIND_PHASE = {
    "setup": "environment", "core": "core_runtime", "storage": "contracts_storage", "crossing": "contracts_storage",
    "deferred": "features", "screen": "gui_shell",
}


def jsonl_records(path: Path) -> list[tuple[int, str]]:
    return [(number, line) for number, line in enumerate(path.read_bytes().decode("utf-8").split("\n"), 1)
            if line.strip(" \t\r")]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def criterion_text(criterion: Any) -> str:
    if isinstance(criterion, str):
        return criterion
    return " ".join(f"{key}: {value}" for key, value in criterion.items())


def plain_text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


HISTORICAL_LABEL = re.compile(r"^\s*(Historical\b[^():«»\"“”\n]{0,80}?\s*\([^()\n]*\))\s*:")
HISTORICAL_CLAUSE = re.compile(r"(?<=[;.])\s+(Historical\b[^():«»\"“”\n]{0,80}?\s*\([^()\n]*\))\s*:")


def outside_quotes(text: str, position: int) -> bool:
    before = text[:position]
    return (before.count("«") == before.count("»") and before.count("“") == before.count("”")
            and before.count('"') % 2 == 0)


def historical_label(criterion: Any) -> str | None:
    match = HISTORICAL_LABEL.match(criterion_text(criterion))
    return " ".join(match.group(1).split()) if match else None


def historical_clauses(criterion: Any) -> list[str]:
    text = criterion_text(criterion)
    return [" ".join(match.group(1).split()) for match in HISTORICAL_CLAUSE.finditer(text) if outside_quotes(text, match.start(1))]


def criterion_suffix(criterion: str) -> str:
    label = historical_label(criterion)
    if label:
        return f" [retired: it labels itself \"{label}\", so it is history and maps to no item]"
    clauses = historical_clauses(criterion)
    if clauses:
        return (" [marked: its clause labelled " + ", ".join(f'"{clause}"' for clause in clauses)
                + " is history kept in place; the rest is live]")
    return ""


def shown_criterion(criterion: str) -> str:
    return criterion + criterion_suffix(criterion)


def is_boilerplate(text: str) -> bool:
    stripped = text.strip()
    return any(pattern.match(stripped) for pattern in BOILERPLATE)


def git_head(root: Path) -> str:
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else "0000000000"


def load_event_families(root: Path, units: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    registry_path = root / "Plans/event_family_registry.json"
    if not registry_path.exists():
        return {}
    families: dict[str, dict[str, Any]] = {}
    for family in json.loads(registry_path.read_text(encoding="utf-8"))["families"]:
        refs = [family.get("semantic_owner_doc") or "", family.get("payload_owner_doc") or ""] + family.get(
            "source_refs", [])
        owners = [ref.split("#", 1)[1] for ref in refs if "#" in ref and ref.split("#", 1)[1] in units]
        schema = (family.get("payload_schema_ref") or {}).get("path")
        families[family["event_type"]] = {"owner_unit_ids": list(dict.fromkeys(owners)),
                                          "schema_path": schema if schema and (root / schema).exists() else None}
    return families


def section_starts(root: Path, units: dict[str, dict[str, Any]]) -> dict[str, int]:
    siblings: dict[tuple[str, int], list[tuple[int, str]]] = collections.defaultdict(list)
    for unit_id, unit in units.items():
        location = unit["source_location"]
        if location["path"].endswith(".md") and "heading_line" in location:
            siblings[(location["path"], location["heading_line"])].append((location["line"], unit_id))
    documents: dict[str, list[str]] = {}
    starts: dict[str, int] = {}
    for (path, heading_line), members in siblings.items():
        members.sort()
        starts[members[0][1]] = heading_line
        if len(members) == 1:
            continue
        if path not in documents:
            source = root / path
            documents[path] = source.read_text(encoding="utf-8").split("\n") if source.exists() else []
        lines = documents[path]
        for (previous, _), (line, unit_id) in zip(members, members[1:]):
            stop = min(line, len(lines) + 1)
            number = next((number for number in range(previous + 1, stop) if lines[number - 1].strip().startswith("```")),
                          previous)
            number += 1
            while number < stop and (not lines[number - 1].strip() or lines[number - 1].startswith("ContractRef:")):
                number += 1
            starts[unit_id] = min(number, line) - 1
    return starts


def load_section_bodies(root: Path, units: dict[str, dict[str, Any]], starts: dict[str, int]) -> dict[str, str]:
    documents: dict[str, list[str]] = {}
    bodies: dict[str, str] = {}
    for unit_id, unit in units.items():
        location = unit["source_location"]
        path = location["path"]
        if unit_id not in starts:
            continue
        if path not in documents:
            source = root / path
            documents[path] = source.read_text(encoding="utf-8").split("\n") if source.exists() else []
        lines = documents[path][starts[unit_id]:max(location["line"] - 1, starts[unit_id])]
        body = "\n".join(line for line in lines if not line.startswith("```")).strip()
        if body:
            bodies[unit_id] = body
    return bodies


def anchor_or_blank(line: str) -> bool:
    return not line.strip() or ANCHOR_ONLY.match(line) is not None


SHARED_SCOPE = re.compile(
    r"\b(?:every|each|all|the)\s+(?:[\w-]+\s+){0,2}?(?:below|that follows?|in this section|under this "
    r"(?:heading|section))\b|\b(?:binds|applies to|governs)\s+(?:every|each|all)\b|\b(?:units?|sections?|entries) below\b",
    re.I)


def heading_top(lines: list[str], heading: int) -> int:
    top = heading
    number = heading - 1
    while number >= 1 and anchor_or_blank(lines[number - 1]):
        if lines[number - 1].strip():
            top = number
        number -= 1
    return top


def led_heading(lines: list[str], line: int) -> int | None:
    if not 0 < line <= len(lines) or not ANCHOR_ONLY.match(lines[line - 1]):
        return None
    number = line + 1
    while number <= len(lines) and anchor_or_blank(lines[number - 1]):
        number += 1
    return number if number <= len(lines) and HEADING.match(lines[number - 1]) else None


LABEL_OPEN = "\u27e6"
LABEL_CLOSE = "\u27e7"
LABEL_ONE = re.escape(LABEL_OPEN) + "[^" + re.escape(LABEL_CLOSE) + "]*" + re.escape(LABEL_CLOSE)
LABEL_RUN = re.compile(LABEL_ONE + r"(?: " + LABEL_ONE + r")*")
LABEL_TOKEN = re.compile(LABEL_ONE)
UNIT_YAML_FENCE = re.compile(r"(?:`{3,}|~{3,})[ \t]*ya?ml", re.IGNORECASE)
CONVERTED_HEADING = "## Converted plan text: the plan's words win over the labels"
NOT_CONVERTED_HEADING = "Not yet converted: original words"
TITLE_LINE = re.compile(r"^#[ \t]+")
SECTION_LINE = re.compile(r"^##[ \t]+")
PLAN_NEWLINE = r"\r\n|\n|\r(?!\n)"
PLAN_LINE_BREAK = re.compile(PLAN_NEWLINE)
CONVERTED_LEGEND_BREAK = re.compile(rf"(?:{PLAN_NEWLINE})({PLAN_NEWLINE})")


class ConvertedRefused(Exception):
    pass


def split_labelled(body: str) -> tuple[str, list[tuple[int, str]]]:
    parts: list[str] = []
    inserts: list[tuple[int, str]] = []
    cursor = 0
    held = 0
    for match in LABEL_RUN.finditer(body):
        start = match.start()
        if start and body[start - 1] == " ":
            start -= 1
            if start and body[start - 1] == "\n":
                start -= 1
                if start and body[start - 1] == "\r":
                    start -= 1
            elif start and body[start - 1] == "\r":
                start -= 1
        kept = body[cursor:start]
        parts.append(kept)
        held += len(kept)
        inserts.append((held, body[start:match.end()]))
        cursor = match.end()
    parts.append(body[cursor:])
    return "".join(parts), inserts


def strip_converted_labels(text: str) -> str:
    return split_labelled(text)[0]


def converted_first_difference(got: str, want: str) -> str:
    limit = min(len(got), len(want))
    at = next((index for index in range(limit) if got[index] != want[index]), limit)
    line = len(converted_line_starts(got[:at]))
    return (f"first difference at character {at} (line {line}): the converted copy has {got[at:at + 60]!r}, "
            f"the plan has {want[at:at + 60]!r}")


def converted_fence_blocks(text: str) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    fences: list[tuple[int, int, str, int]] = []
    at = 0
    for held in text.splitlines(keepends=True):
        content = held.rstrip("\r\n")
        stripped = content.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[0]
            fences.append((at, at + len(content), marker, len(stripped) - len(stripped.lstrip(marker))))
        at += len(held)
    blocks: list[tuple[tuple[int, int], tuple[int, int]]] = []
    opened: tuple[int, int, str, int] | None = None
    for start, end, marker, run in fences:
        if opened is None:
            opened = (start, end, marker, run)
        elif marker == opened[2] and run >= opened[3]:
            blocks.append(((opened[0], opened[1]), (start, end)))
            opened = None
    return blocks


def converted_in_fence(blocks: list[tuple[tuple[int, int], tuple[int, int]]], position: int) -> bool:
    return any(opened[1] < position <= closed[1] for opened, closed in blocks)


def converted_line_starts(text: str) -> list[int]:
    return [0] + [match.end() for match in PLAN_LINE_BREAK.finditer(text)]


def converted_normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def converted_title_line(lines: list[str], starts: list[int],
                         blocks: list[tuple[tuple[int, int], tuple[int, int]]]) -> str:
    for number, line in enumerate(lines, 1):
        if converted_in_fence(blocks, starts[number - 1]):
            continue
        if TITLE_LINE.match(line):
            return line
    return ""


def converted_parent_line(lines: list[str], starts: list[int],
                          blocks: list[tuple[tuple[int, int], tuple[int, int]]], first: int) -> str:
    for number in range(first, 0, -1):
        if converted_in_fence(blocks, starts[number - 1]):
            continue
        if SECTION_LINE.match(lines[number - 1]):
            return lines[number - 1]
    return ""


def converted_expected_part(text: str, lines: list[str], starts: list[int],
                            blocks: list[tuple[tuple[int, int], tuple[int, int]]],
                            first: int, last: int, newline: str = "\n") -> tuple[str, int, int, int, int]:
    slice_start = starts[first - 1]
    slice_end = starts[last] if last < len(starts) else len(text)
    body = text[slice_start:slice_end]
    title = converted_title_line(lines, starts, blocks)
    if title and slice_start == 0 and title in body:
        expected = body.lstrip("\r\n")
        return expected, slice_start, slice_end, 0, len(body) - len(expected)
    rest = body
    dropped = 0
    if title and rest.startswith(title):
        rest = rest[len(title):]
        dropped += len(title)
    held = rest.lstrip("\r\n")
    dropped += len(rest) - len(held)
    rest = held
    parent = converted_parent_line(lines, starts, blocks, first)
    head_parts: list[str] = []
    if title:
        head_parts.append(title.rstrip())
    if parent and not rest.startswith(parent):
        head_parts.append(parent.rstrip())
    separator = newline * 2
    head = separator.join(head_parts)
    expected = head + separator + rest if head and rest else (head or rest)
    rest_start = len(head) + len(separator) if head and rest else 0
    return expected, slice_start, slice_end, rest_start, dropped


class ConvertedQuote:
    def __init__(self, text: str, labels: list[tuple[int, str]] | None = None,
                 spans: list[tuple[int, int, str | None]] | None = None) -> None:
        self.text = text
        self.labels = labels or []
        self.spans = spans or []

    @classmethod
    def original(cls, text: str) -> ConvertedQuote:
        return cls(text, spans=[(0, len(text), None)] if text.strip() else [])

    @classmethod
    def join(cls, passages: list[ConvertedQuote], sep: str = "\n") -> ConvertedQuote:
        offset = 0
        labels = []
        spans = []
        for passage in passages:
            labels.extend((offset + at, label) for at, label in passage.labels)
            spans.extend((offset + start, offset + end, part) for start, end, part in passage.spans)
            offset += len(passage.text) + len(sep)
        return cls(sep.join(passage.text for passage in passages), labels, spans)

    def slice(self, first: int, last: int) -> ConvertedQuote:
        return ConvertedQuote(self.text[first:last], [(at - first, label) for at, label in self.labels if first < at <= last],
                              [(max(start, first) - first, min(end, last) - first, part)
                               for start, end, part in self.spans
                               if start < last and first < end and self.text[max(first, start):min(last, end)].strip()])

    def strip(self) -> ConvertedQuote:
        return self.slice(len(self.text) - len(self.text.lstrip()), len(self.text.rstrip()))

    def matched(self) -> bool:
        return all(part is not None for _, _, part in self.spans)

    def word_slice(self, start: int, end: int, offsets: list[tuple[int, int]]) -> ConvertedQuote:
        if start == end:
            return ConvertedQuote("")
        first, last = offsets[start][0], offsets[end - 1][1]
        return self.slice(first, last).collapse_spaces()

    def collapse_spaces(self) -> ConvertedQuote:
        if not re.search(r"(?:[^\S ]| {2})", self.text):
            return self
        words = list(re.finditer(r"\S+", self.text))
        starts = [word.start() for word in words]
        compressed = list(itertools.accumulate([0] + [len(word[0]) + 1 for word in words]))

        def project(at: int) -> int:
            pos = bisect.bisect_right(starts, at) - 1
            return compressed[pos] + min(at - starts[pos], len(words[pos][0])) if pos >= 0 else 0

        return ConvertedQuote(" ".join(word[0] for word in words),
                              [(project(at), label) for at, label in self.labels],
                              [(project(start), project(end), part) for start, end, part in self.spans])

    def render(self, markers: list[int] | None = None) -> str:
        edits: dict[int, list[str]] = collections.defaultdict(list)
        for at, label in self.labels:
            edits[at].append(label)
        for at in markers or []:
            edits[at].append(f"#### {NOT_CONVERTED_HEADING}\n")
        out = []
        cursor = 0
        for at, additions in sorted(edits.items()):
            out.extend((self.text[cursor:at], *additions))
            cursor = at
        return "".join(out) + self.text[cursor:]


class SingleConvertedPlan:
    def __init__(self, doc: str, text: str) -> None:
        self.doc = doc
        self.text = text
        self.lines = text.split("\n")
        self.starts = converted_line_starts(text)
        self.blocks = converted_fence_blocks(text)
        self.intervals: list[tuple[int, int, str]] = []
        self.interval_starts: list[int] = []
        self.insertions: dict[int, str] = {}
        self.insertion_positions: list[int] = []
        self.legends: list[str] = []
        self.files: list[dict[str, Any]] = []
        self.normalized: tuple[str, list[int]] | None = None

    def finish(self) -> None:
        self.intervals.sort()
        self.interval_starts = [first for first, _, _ in self.intervals]
        self.insertion_positions = sorted(self.insertions)

    def after_unit_fence(self, line: int, owned: tuple[tuple[int, int], ...]) -> tuple[str | None, tuple[str, ...]]:
        if not 1 <= line <= len(self.lines) or UNIT_YAML_FENCE.fullmatch(self.lines[line - 1].strip()) is None:
            return None, ()
        opening = self.starts[line - 1]
        at = next((closed[1] for opened, closed in self.blocks if opened[0] == opening), None)
        if at is None or not any(first <= line <= bisect.bisect_right(self.starts, at) <= last for first, last in owned):
            return None, ()
        insertion = self.insertions.get(at, "")
        runs = tuple(insertion[match.start() - 2:match.end()] for match in LABEL_RUN.finditer(insertion)
                     if match.start() >= 2 and insertion[match.start() - 2:match.start()] == "\n ")
        if not runs:
            return None, ()
        legend = next((part for _, _, part in self.segments(at - 1, at) if part is not None), None)
        return (legend, runs) if legend is not None else (None, ())

    def line_range(self, first: int, last: int) -> tuple[int, int]:
        first = max(first, 1)
        last = min(last, len(self.lines))
        if first > last:
            return (0, 0)
        return (self.starts[first - 1], self.starts[last] if last < len(self.starts) else len(self.text))

    def segments(self, start: int, end: int) -> Iterable[tuple[int, int, str | None]]:
        index = max(0, bisect.bisect_right(self.interval_starts, start) - 1)
        while index < len(self.intervals):
            first, last, part = self.intervals[index]
            if last <= start:
                index += 1
                continue
            if first >= end:
                break
            if start < first:
                yield start, first, None
                start = first
            stop = min(end, last)
            if start < stop:
                yield start, stop, part
                start = stop
            if start >= end:
                return
            index += 1
        if start < end:
            yield start, end, None

    def range_covered(self, start: int, end: int) -> bool:
        return all(part is not None or not self.text[first:last].strip() for first, last, part in self.segments(start, end))

    def line_covered(self, number: int) -> bool:
        if not 1 <= number <= len(self.lines):
            return False
        return self.range_covered(*self.line_range(number, number))

    def yaml_canonical(self, unit_id: str, line: int, canonical: str) -> ConvertedQuote | None:
        if not 1 <= line < len(self.lines) or self.lines[line - 1].strip() != "```yaml":
            return None
        block_start = self.starts[line]
        block_end = next((self.starts[number] for number in range(line, len(self.lines))
                          if self.lines[number].strip() == "```"), None)
        if block_end is None:
            return None
        try:
            block = yaml.compose(self.text[block_start:block_end], Loader=yaml.SafeLoader)
        except yaml.YAMLError:
            return None
        if not isinstance(block, yaml.MappingNode):
            return None
        fields = {}
        for key, value in block.value:
            if not isinstance(key, yaml.ScalarNode) or key.value in fields:
                return None
            fields[key.value] = value
        identity = fields.get("plan_unit_id")
        scalar = fields.get("canonical_text")
        if scalar is None:
            return None
        fallback = ConvertedQuote.original(canonical)
        if not isinstance(identity, yaml.ScalarNode) or identity.value != unit_id:
            return fallback
        if (not isinstance(scalar, yaml.ScalarNode) or scalar.tag != "tag:yaml.org,2002:str"
                or scalar.value != canonical):
            return fallback
        start = block_start + scalar.start_mark.index
        end = block_start + scalar.end_mark.index
        if scalar.style in ("'", '"'):
            if self.text[start] != scalar.style:
                return fallback
            start += 1
            end -= 1
        elif scalar.style in ("|", ">"):
            if self.text[start] != scalar.style:
                return fallback
            header_end = self.text.find("\n", start, end)
            if header_end < 0:
                return fallback
            start = header_end + 1
        return self.project_yaml(canonical, start, end, scalar.style) or fallback

    def project_yaml(self, canonical: str, start: int, end: int, style: str | None) -> ConvertedQuote | None:
        raw = self.text[start:end]
        pattern = {"'": r"''|\S", '"': r"\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|[\s\S])|\S"}
        glyphs: list[tuple[int, int]] = []
        decoded: list[str] = []
        for match in re.finditer(pattern.get(style, r"\S"), raw):
            text = match[0]
            if style == "'" and text == "''":
                text = "'"
            elif style == '"' and text.startswith("\\"):
                if text == "\\\n":
                    continue
                try:
                    text = yaml.safe_load('"' + text + '"')
                except yaml.YAMLError:
                    return None
            if text and not text.isspace():
                if len(text) != 1:
                    return None
                decoded.append(text)
                glyphs.append(match.span())
        if "".join(decoded) != "".join(char for char in canonical if not char.isspace()):
            return None
        return self.project(canonical, start, end, glyphs)

    def normalized_text(self) -> tuple[str, list[int]]:
        if self.normalized is None:
            words: list[str] = []
            offsets: list[int] = []
            for match in re.finditer(r"\S+", self.text):
                if words:
                    words.append(" ")
                    offsets.append(match.start() - 1)
                words.append(match.group(0))
                offsets.extend(range(match.start(), match.end()))
            offsets.append(len(self.text))
            self.normalized = ("".join(words), offsets)
        return self.normalized

    def locate(self, needle: str, hint: tuple[int, int]) -> tuple[int, int] | None:
        wanted = " ".join(needle.split())
        if not wanted:
            return None
        held, offsets = self.normalized_text()
        first, last = self.line_range(*hint)
        low, high = bisect.bisect_left(offsets, first), bisect.bisect_left(offsets, last)
        at = held.find(wanted, low, high)
        while at >= 0:
            after = at + len(wanted)
            if ((at == 0 or not (held[at - 1].isalnum() and wanted[0].isalnum())) and
                    (after >= len(held) or not (held[after].isalnum() and wanted[-1].isalnum()))):
                return offsets[at], offsets[after - 1] + 1
            at = held.find(wanted, at + 1, high)
        return None

    def project(self, excerpt: str, start: int, end: int,
                glyphs: list[tuple[int, int]] | None = None) -> ConvertedQuote:
        segments = list(self.segments(start, end))
        if self.text[start:end] == excerpt:
            anchor = lambda at: at - start
            spans = [(first - start, last - start, part) for first, last, part in segments
                     if self.text[first:last].strip()]
        else:
            source_glyphs = (glyphs if glyphs is not None else
                             [match.span() for match in re.finditer(r"\S", self.text[start:end])])
            projected = list(re.finditer(r"\S", excerpt))
            if len(source_glyphs) != len(projected):
                return ConvertedQuote.original(excerpt)
            starts = [start + first for first, _ in source_glyphs]
            ends = [start + last for _, last in source_glyphs]

            def anchor(at: int) -> int:
                index = bisect.bisect_left(ends, at)
                if index == len(ends) or starts[index] >= at:
                    index -= 1
                return projected[index].end() if index >= 0 else 0

            spans = []
            for first, last, part in segments:
                low = bisect.bisect_left(starts, first)
                high = bisect.bisect_left(starts, last)
                if low < high:
                    spans.append((projected[low].start(), projected[high - 1].end(), part))

        low = bisect.bisect_right(self.insertion_positions, start)
        high = bisect.bisect_right(self.insertion_positions, end)
        labels = [(anchor(at), self.insertions[at]) for at in self.insertion_positions[low:high]]
        return ConvertedQuote(excerpt, labels, spans)


class ConvertedPlans:
    def __init__(self, manifest_path: Path, root: Path) -> None:
        self.manifest_path = Path(manifest_path)
        self.root = root
        try:
            raw = self.manifest_path.read_bytes()
        except OSError as error:
            raise ConvertedRefused(f"--converted-plans {self.manifest_path} cannot be read: {error}") from error
        self.manifest_sha256 = sha256_bytes(raw)
        try:
            manifest = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as error:
            raise ConvertedRefused(f"--converted-plans {self.manifest_path} is not JSON: {error}") from error
        if not isinstance(manifest, dict):
            raise ConvertedRefused(f"--converted-plans {self.manifest_path} does not map plan paths to converted copies")
        self.plans: dict[str, SingleConvertedPlan] = {}
        self.cache: dict[tuple[str, str, tuple[tuple[int, int], ...]], ConvertedQuote] = {}
        self.units: dict[str, ConvertedQuote] = {}
        self.after_fence: dict[str, tuple[str | None, tuple[str, ...]]] = {}
        for doc, entry in manifest.items():
            self.plans[str(doc)] = self.load_plan(str(doc), entry)

    def plan_text(self, doc: str) -> str:
        try:
            raw = (self.root / doc).read_bytes()
        except OSError as error:
            raise ConvertedRefused(f"{doc}: the original plan cannot be read: {error}") from error
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ConvertedRefused(f"{doc}: the original plan is not UTF-8: {error}") from error

    def load_plan(self, doc: str, entry: Any) -> SingleConvertedPlan:
        text = self.plan_text(doc)
        bracket = re.search(r"[⟦⟧]", text)
        if bracket:
            starts = converted_line_starts(text)
            line = bisect.bisect_right(starts, bracket.start())
            column = bracket.start() - starts[line - 1] + 1
            raise ConvertedRefused(f"{doc}: the original plan holds the reserved label bracket {bracket[0]} "
                                   f"at line {line}, column {column}, so no converted copy of it can be read")
        plan = SingleConvertedPlan(doc, converted_normalize_newlines(text))
        raw_shape = (text, plan.lines, plan.starts, plan.blocks) if text == plan.text else (
            text, PLAN_LINE_BREAK.split(text), converted_line_starts(text), converted_fence_blocks(text))
        line_count = len(plan.lines) - int(not text or plan.text.endswith("\n"))
        whole = isinstance(entry, dict)
        entries = [entry] if whole else entry
        if not isinstance(entries, list) or not entries or not all(isinstance(item, dict) for item in entries):
            raise ConvertedRefused(f"{doc}: the manifest entry is neither a converted file nor a list of parts")
        if not whole:
            spans: list[tuple[int, int]] = []
            for item in entries:
                held = item.get("lines")
                if (not isinstance(held, list) or len(held) != 2
                        or not all(type(number) is int for number in held)):
                    raise ConvertedRefused(f"{doc}: a converted part names no lines [first, last]")
                first, last = held
                if not 1 <= first <= last <= line_count:
                    raise ConvertedRefused(
                        f"{doc}: converted part lines [{first}, {last}] fall outside the plan (1..{line_count})")
                spans.append((first, last))
            for (_, last), (first, _) in zip(sorted(spans), sorted(spans)[1:]):
                if first <= last:
                    raise ConvertedRefused(f"{doc}: converted parts overlap at line {first}")
        for item in entries:
            self.load_file(plan, item, whole, raw_shape)
        plan.finish()
        return plan

    def load_file(self, plan: SingleConvertedPlan, item: dict[str, Any], whole: bool,
                  raw_shape: tuple[str, list[str], list[int], list[tuple[tuple[int, int], tuple[int, int]]]]) -> None:
        doc = plan.doc
        named = item.get("file")
        given = item.get("sha256")
        if not isinstance(named, str) or not named or not isinstance(given, str) or not given:
            raise ConvertedRefused(f"{doc}: a converted copy names no file or sha256")
        target = Path(named)
        if not target.is_absolute():
            target = self.manifest_path.parent / target
        try:
            raw = target.read_bytes()
        except OSError as error:
            raise ConvertedRefused(f"{doc}: converted file {target} cannot be read: {error}") from error
        actual = sha256_bytes(raw)
        if actual != given.lower():
            raise ConvertedRefused(f"{doc}: converted file {target} has sha256 {actual}, the manifest records {given}")
        try:
            held = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ConvertedRefused(f"{doc}: converted file {target} is not UTF-8: {error}") from error
        split = CONVERTED_LEGEND_BREAK.search(held)
        if split is None:
            raise ConvertedRefused(f"{doc}: converted file {target} has no legend and blank line; "
                                   + converted_first_difference(held, raw_shape[0]))
        legend = converted_normalize_newlines(held[:split.start()])
        body = held[split.end():]
        stripped, raw_inserts = split_labelled(body)
        record: dict[str, Any] = {"plan": doc, "file": str(target), "sha256": actual}
        if whole:
            if stripped != raw_shape[0]:
                raise ConvertedRefused(f"{doc}: converted file {target} without its labels is not the plan; "
                                       + converted_first_difference(stripped, raw_shape[0]))
            first_offset, last_offset, rest_start = 0, len(plan.text), 0
        else:
            first, last = item["lines"]
            record["lines"] = [first, last]
            expected, slice_start, last_offset, rest_start, dropped = converted_expected_part(
                plan.text, plan.lines, plan.starts, plan.blocks, first, last)
            if raw_shape[0] is not plan.text or split[1] != "\n":
                expected, *_ = converted_expected_part(*raw_shape, first, last, split[1])
            if stripped != expected:
                raise ConvertedRefused(f"{doc}: converted file {target} without its labels is not lines "
                                       f"{first}..{last} of the plan under its heading lines; "
                                       + converted_first_difference(stripped, expected))
            first_offset = slice_start + dropped
        if legend not in plan.legends:
            plan.legends.append(legend)
        plan.intervals.append((first_offset, last_offset, legend))
        inserts = split_labelled(converted_normalize_newlines(body))[1] if "\r" in body else raw_inserts
        for position, inserted in inserts:
            if rest_start < position <= rest_start + last_offset - first_offset:
                at = first_offset + position - rest_start
                plan.insertions[at] = plan.insertions.get(at, "") + inserted
        plan.files.append(record)

    def receipt(self) -> dict[str, Any]:
        files = [record for doc in sorted(self.plans) for record in self.plans[doc].files]
        grouped: dict[str, list[str]] = collections.OrderedDict()
        for doc, plan in self.plans.items():
            for legend in plan.legends:
                grouped.setdefault(legend, [])
                if doc not in grouped[legend]:
                    grouped[legend].append(doc)
        return {"manifest": {"path": str(self.manifest_path), "sha256": self.manifest_sha256}, "files": files,
                "legends": [{"sha256": sha256_bytes(legend.encode("utf-8")), "plans": docs}
                            for legend, docs in grouped.items()]}

    def legend_groups(self, used: dict[str, set[str]]) -> list[tuple[str, list[str]]]:
        grouped: dict[str, list[str]] = {}
        for doc, plan in self.plans.items():
            for legend in plan.legends:
                if legend in used.get(doc, ()):
                    grouped.setdefault(legend, []).append(doc)
        return list(grouped.items())

    def quote(self, doc: str, text: str, spans: tuple[tuple[int, int], ...]) -> ConvertedQuote:
        key = (doc, text, spans)
        if key not in self.cache:
            plan = self.plans.get(doc)
            located = next((location for span in spans for location in [plan.locate(text, span)] if location),
                           None) if plan is not None else None
            self.cache[key] = plan.project(text, *located) if located is not None else ConvertedQuote.original(text)
        return self.cache[key]

    def quote_lines(self, doc: str, pieces: Iterable[tuple[int, str]]) -> ConvertedQuote:
        return ConvertedQuote.join([self.quote(doc, text, ((line, line),)) for line, text in pieces])

    def passage(self, doc: str, text: str, hint: tuple[int, int] | None = None) -> tuple[str, bool]:
        quote = self.quote(doc, text, (hint,) if hint else ())
        return quote.render(), quote.matched()

    def after_unit_fence(self, index: PlanIndex, unit_id: str) -> tuple[str | None, tuple[str, ...]]:
        if unit_id not in self.after_fence:
            location = index.units[unit_id]["source_location"]
            plan = self.plans.get(location["path"])
            self.after_fence[unit_id] = (plan.after_unit_fence(location.get("line") or 0,
                                                              converted_unit_spans(index, unit_id))
                                         if plan is not None else (None, ()))
        return self.after_fence[unit_id]

    def unit_problem(self, index: Any, unit_id: str) -> str | None:
        unit = index.units[unit_id]
        doc = unit["source_location"]["path"]
        plan = self.plans.get(doc)
        if plan is None:
            return f"{unit_id} in {doc} has no converted copy in the manifest"
        for first, last in converted_unit_spans(index, unit_id):
            for number in range(first, last + 1):
                if not plan.line_covered(number):
                    return f"{unit_id} in {doc} holds line {number} outside every converted part"
        return None


class ConvertedStats:
    def __init__(self) -> None:
        self.parts: dict[str, set[str]] = collections.defaultdict(set)
        self.not_yet: list[dict[str, Any]] = []
        self.criteria_index: list[dict[str, Any]] = []
        self.unlocated: list[dict[str, Any]] = []
        self.dropped_labels = 0
        self.after_fence_labels = dict(available=0, printed=0, dropped_shorthand=0, dropped_not_printed=0)

    def record_after_fence(self, doc: str, legend: str | None, runs: tuple[str, ...], disposition: str) -> None:
        self.after_fence_labels["available"] += len(runs)
        self.after_fence_labels[disposition] = self.after_fence_labels.get(disposition, 0) + len(runs)
        if disposition == "printed":
            if legend is not None and runs:
                self.parts[doc].add(legend)
        elif disposition != "labelled_elsewhere":
            self.dropped_labels += sum(len(LABEL_TOKEN.findall(run)) for run in runs)

    def marker_fragments(self, quote: ConvertedQuote, kind: str, doc: str,
                         unit: str | None) -> dict[int, list[dict[str, Any]]]:
        markers: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
        gaps: list[tuple[int, int]] = []
        for start, end, part in quote.spans:
            if part is not None:
                self.parts[doc].add(part)
            elif gaps and not quote.text[gaps[-1][1]:start].strip():
                gaps[-1] = (gaps[-1][0], end)
            else:
                gaps.append((start, end))
        for start, end in gaps:
            before = quote.text.rfind("\n", 0, start) + 1
            markers[before].append({"kind": kind, "plan": doc, "unit": unit,
                                    "chars": len(quote.text[start:end].strip("\n"))})
        return markers

    def record_marker(self, fragments: list[dict[str, Any]], subject: tuple[str, str, str | None] | None = None) -> None:
        head = fragments[0]
        kind, doc, unit = subject or (head["kind"], head["plan"], head["unit"])
        entry = {"kind": kind, "plan": doc, "unit": unit, "chars": sum(fragment["chars"] for fragment in fragments)}
        if len(fragments) > 1 or entry != head:
            entry["fragments"] = fragments
        self.not_yet.append(entry)

    def record(self, quote: ConvertedQuote, kind: str, doc: str, unit: str | None, whole_block: bool = False) -> list[int]:
        markers = self.marker_fragments(quote, kind, doc, unit)
        if whole_block and markers:
            markers = {0: list(itertools.chain.from_iterable(markers.values()))}
        for fragments in markers.values():
            self.record_marker(fragments)
        return sorted(markers)

    def render(self, quote: ConvertedQuote, kind: str, doc: str, unit: str | None, own: bool = False) -> str:
        if own and not quote.matched():
            raise ConvertedRefused(f"{unit} in {doc}: its {kind} text cannot be cut from the converted copy, so the "
                                   "packet would quote the original words as converted")
        return quote.render(self.record(quote, kind, doc, unit))

    def note_criterion(self, unit: str, doc: str, criterion: str) -> None:
        self.criteria_index.append({"unit": unit, "plan": doc, "criterion": criterion})

    def receipt(self, packet_chars: int) -> dict[str, Any]:
        chars = sum(entry["chars"] for entry in self.not_yet)
        return {"not_yet_converted_passages": len(self.not_yet), "not_yet_converted_chars": chars,
                "not_yet_converted_percent": round(100 * chars / packet_chars, 1) if packet_chars else 0.0,
                "not_yet_converted": list(self.not_yet), "criteria_in_index_words": len(self.criteria_index),
                "criteria_index": list(self.criteria_index), "unlocated_passages": len(self.unlocated),
                "unlocated": list(self.unlocated), "dropped_labels": self.dropped_labels,
                "after_fence_labels": self.after_fence_labels.copy()}


class PlanIndex:
    def input_sha256(self, attribute: str) -> str:
        cache = self.__dict__.setdefault("input_sha256_cache", {})
        if attribute not in cache:
            cache[attribute] = sha256_file(getattr(self, attribute))
        return cache[attribute]

    def __init__(self, root: Path, decision_dir: Path | None) -> None:
        self.root = root
        index_dir = root / "Plans/.plan_index"
        self.units_path = index_dir / "plan_units.jsonl"
        self.acceptance_path = index_dir / "acceptance_units.jsonl"
        self.registry_path = root / "Plans/deferred_acceptance_criteria_registry.json"
        self.units: dict[str, dict[str, Any]] = {}
        for _, line in jsonl_records(self.units_path):
            unit = json.loads(line)
            self.units[unit["plan_unit_id"]] = unit
        self.acceptance: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        for _, line in jsonl_records(self.acceptance_path):
            record = json.loads(line)
            self.acceptance[record["plan_unit_id"]].append(record)
        registry = json.loads(self.registry_path.read_text(encoding="utf-8"))
        self.deferrals = {
            item["plan_unit_id"]: item for item in registry["items"] if item["state"] in ("approved", "criteria_added")
        }
        self.decisions = load_decision_records(decision_dir)
        self.decision_records_sha256 = digest_decision_records(decision_dir)
        self.section_starts = section_starts(root, self.units)
        self.section_bodies = load_section_bodies(root, self.units, self.section_starts)
        self.families = load_event_families(root, self.units)
        self.mentions: dict[str, set[str]] = {}
        self.consumers: dict[str, set[str]] = collections.defaultdict(set)
        for unit_id, unit in self.units.items():
            found = self.text_mentions(unit) | set(unit["depends_on"])
            found.discard(unit_id)
            self.mentions[unit_id] = found
            for target in found:
                self.consumers[target].add(unit_id)
        self.family_users: dict[str, set[str]] = collections.defaultdict(set)
        for unit_id in self.units:
            for event_type in self.unit_families(unit_id):
                for owner in self.families[event_type]["owner_unit_ids"]:
                    self.family_users[owner].add(unit_id)
        self.text_cost = TextCost(self)
        self.order = {unit_id: position for position, unit_id in enumerate(
            sorted(self.units, key=lambda key: (self.units[key]["owner_doc"], self.units[key]["source_location"]["line"]))
        )}
        self.owner_rules = OwnerRules(self)
        self.references = BindingReferences(self)
        self.plan_text_rules: dict[str, dict[str, str] | None] = {}

    def text(self, unit_id: str) -> str:
        unit = self.units[unit_id]
        body = self.section_bodies.get(unit_id, "")
        if not body or unit["canonical_text"][:80] in body:
            return body or unit["canonical_text"]
        return unit["canonical_text"] + "\n\n" + body

    def unit_families(self, unit_id: str) -> list[str]:
        tokens = {plain_text(token).strip("`") for token in self.units[unit_id].get("preserved_exact_tokens") or []}
        return sorted(token for token in tokens if token in self.families)

    def text_mentions(self, unit: dict[str, Any]) -> set[str]:
        text = self.text(unit["plan_unit_id"]) + " " + " ".join(criterion_text(item) for item in unit["acceptance_criteria"])
        return {found for found in UNIT_ID.findall(text) if found in self.units}

    def kind(self, unit_id: str) -> str:
        unit = self.units[unit_id]
        if unit["status"] in ("retired", "superseded"):
            return "retired"
        if unit["unit_type"] == "compatibility_disposition":
            return "compat"
        if unit["owner_doc"] in GOVERNANCE_DOCS:
            return "governance"
        return "product"

    def checker_commands(self, unit_id: str) -> tuple[list[str], list[str]]:
        scripts: list[str] = []
        commands: list[str] = []
        for surface in self.units[unit_id].get("validation_surfaces") or []:
            named = [name for name in CHECKER_SCRIPT.findall(surface) if name not in PLAN_CHECKERS]
            if not named:
                continue
            scripts.extend(f"scripts/{name}" for name in named if f"scripts/{name}" not in scripts)
            if surface.startswith(("python", "scripts/")):
                commands.append(surface if surface.startswith("python") else f"python3 {surface}")
        return scripts, commands

    def current_dispositions(self, unit_id: str) -> list[str]:
        return [match.group(0) for match in CURRENT_DISPOSITION.finditer(self.units[unit_id]["canonical_text"])]

    def adoption_gated(self, unit_id: str) -> bool:
        return bool(ADOPTION_GATE.search(self.units[unit_id]["canonical_text"])) and self.adoption_pending(unit_id)

    def adoption_pending(self, unit_id: str) -> bool:
        lines = self.current_dispositions(unit_id)
        return not lines or not all(family_adopted(line) for line in lines)

    def adopted_preparation(self, unit_id: str) -> bool:
        unit = self.units[unit_id]
        if not self.current_dispositions(unit_id) or self.adoption_gated(unit_id):
            return False
        mode = (unit.get("node_compile_hint") or {}).get("mode") or ""
        if CONTRACT_ONLY_MODE.search(mode):
            return not any(UNIT_WIDE_NO_CODE.search(plain_text(text)) for text in unit.get("negative_constraints") or [])
        if mode != "contract_only":
            return False
        sentences = [" ".join(sentence.split()) for text in [unit["canonical_text"]] + [
            plain_text(text) for text in unit.get("negative_constraints") or []]
                     for sentence in re.split(r"(?<=\.)\s+", text) if sentence.strip()]
        marked = [sentence for sentence in sentences if UNIT_WIDE_NO_CODE.search(sentence)]
        return bool(marked) and all(sentence == PREPARATION_NO_CODE for sentence in marked)

    def contract_only(self, unit_id: str) -> bool:
        unit = self.units[unit_id]
        if self.adopted_preparation(unit_id):
            return False
        if CONTRACT_ONLY_MODE.search((unit.get("node_compile_hint") or {}).get("mode") or ""):
            return True
        canonical = [sentence for sentence in re.split(r"(?<=\.)\s+", unit["canonical_text"]) if sentence.strip()]
        own = [sentence for text in unit.get("negative_constraints") or []
               for sentence in re.split(r"(?<=\.)\s+", plain_text(text))] + canonical
        if any(UNIT_WIDE_NO_CODE.search(sentence) for sentence in own):
            return True
        clauses = [clause for clause in re.split(r"(?<=[.;])\s+", unit["canonical_text"]) if clause.strip()]
        return any(EVIDENCE_MARKER.search(sentence) for sentence in own) and all(
            EVIDENCE_SENTENCE.search(clause) for clause in clauses)

    def build_role(self, unit_id: str) -> str:
        if not self.contract_only(unit_id):
            return "build"
        return "check" if self.checker_commands(unit_id)[0] else "contract"

    def native_obligations(self, unit_id: str) -> list[str]:
        if not self.contract_only(unit_id) or not self.adoption_gated(unit_id):
            return []
        sentences = [" ".join(sentence.split()) for sentence in re.split(r"(?<=[.])\s+", self.text(unit_id))]
        return list(dict.fromkeys(sentence for sentence in sentences if NATIVE_OBLIGATION.search(sentence)))

    def context_only(self, unit_id: str) -> bool:
        return self.kind(unit_id) == "product" and self.build_role(unit_id) == "contract" and not self.native_obligations(
            unit_id)

    def built(self, unit_id: str) -> bool:
        return self.kind(unit_id) == "product" and not self.context_only(unit_id)

    def context_carriers(self, unit_id: str) -> list[str]:
        linked = self.consumers[unit_id] | self.mentions[unit_id] | self.family_users[unit_id]
        return sorted((other for other in linked if other != unit_id and self.built(other)), key=self.order.__getitem__)

    def real_acceptance(self, unit_id: str) -> list[dict[str, Any]]:
        return [record for record in self.acceptance[unit_id]
                if not is_boilerplate(record["criterion"]) and not historical_label(record["criterion"])]

    def retired_acceptance(self, unit_id: str) -> list[tuple[dict[str, Any], str]]:
        return [(record, label) for record in self.acceptance[unit_id]
                for label in [historical_label(record["criterion"])] if label]

    def marked_acceptance(self, unit_id: str) -> list[tuple[dict[str, Any], list[str]]]:
        return [(record, clauses) for record in self.real_acceptance(unit_id)
                for clauses in [historical_clauses(record["criterion"])] if clauses]

    def not_built_statement(self, unit_id: str) -> str | None:
        unit = self.units[unit_id]
        own = re.split(r"(?<=\.)\s+", unit["canonical_text"]) + [plain_text(text) for text in unit.get("negative_constraints") or []]
        return next((" ".join(sentence.split()) for sentence in own if NOT_BUILT.search(sentence)), None)

    def criteria_state(self, unit_id: str) -> str:
        if unit_id in self.deferrals:
            return "deferred"
        if self.real_acceptance(unit_id):
            return "real"
        return "placeholder_only"

    def plan_paths(self, unit_id: str) -> set[str]:
        return {path for path in PLAN_PATH.findall(self.text(unit_id)) if (self.root / path).exists()}

    def plan_text_rule(self, unit_id: str) -> dict[str, str] | None:
        if unit_id not in self.plan_text_rules:
            self.plan_text_rules[unit_id] = self.read_plan_text_rule(unit_id)
        return self.plan_text_rules[unit_id]

    def read_plan_text_rule(self, unit_id: str) -> dict[str, str] | None:
        unit = self.units[unit_id]
        surfaces = [str(surface).removeprefix("./") for surface in unit.get("implementation_surfaces") or []]
        if not surfaces or not all(under_plans(surface) for surface in surfaces) or not PLAN_TEXT_KEPT.search(
                unit["canonical_text"]):
            return None
        tokens = [plain_text(token).replace("`", "").strip() for token in unit.get("preserved_exact_tokens") or []]
        for surface in surfaces:
            target = self.root / surface
            lines = target.read_text(encoding="utf-8").split("\n") if surface.endswith(".md") and target.is_file() else []
            for token in tokens:
                if token and token not in self.units and heading_section(lines, token)[0] is not None:
                    return {"doc": surface, "anchor": token}
        return {"doc": unit["source_location"]["path"], "anchor": unit_id}


def load_decision_records(decision_dir: Path | None) -> dict[str, list[dict[str, Any]]]:
    by_unit: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    if decision_dir is None or not decision_dir.exists():
        return by_unit
    for path in sorted(decision_dir.glob("*.jsonl")):
        for _, line in jsonl_records(path):
            record = json.loads(line)
            record["ref"] = f"{path.name}#{record['decision_id']}"
            for unit_id in record["plan_unit_ids"]:
                by_unit[unit_id].append(record)
    return by_unit


def digest_decision_records(decision_dir: Path | None) -> str | None:
    if decision_dir is None or not decision_dir.exists():
        return None
    digest = hashlib.sha256()
    for path in sorted(decision_dir.glob("*.jsonl")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def select_units(index: PlanIndex, select: dict[str, Any]) -> list[str]:
    if "units" in select:
        chosen = [unit_id for unit_id in select["units"] if unit_id in index.units]
    else:
        chosen = list(index.units)
        if "owner_doc" in select:
            chosen = [unit_id for unit_id in chosen if index.units[unit_id]["owner_doc"] == select["owner_doc"]]
        if "context_scope" in select:
            chosen = [unit_id for unit_id in chosen if index.units[unit_id]["context_scope"] == select["context_scope"]]
        if "from_unit" in select or "to_unit" in select:
            low = index.units[select["from_unit"]]["source_location"]["line"] if "from_unit" in select else 0
            high = index.units[select["to_unit"]]["source_location"]["line"] if "to_unit" in select else 10 ** 9
            chosen = [unit_id for unit_id in chosen if low <= index.units[unit_id]["source_location"]["line"] <= high]
    return sorted(set(chosen), key=index.order.__getitem__)


class TextCost:
    def __init__(self, index: "PlanIndex") -> None:
        self.index = index
        self.words: dict[str, list[str]] = {}
        self.similar: dict[tuple[str, str], float] = {}
        self.ranges: dict[tuple[str, str], list[tuple[int, int, int, int]]] = {}

    def tokens(self, unit_id: str) -> list[str]:
        if unit_id not in self.words:
            self.words[unit_id] = list(map(sys.intern, self.index.text(unit_id).split()))
        return self.words[unit_id]

    def similarity(self, left_id: str, right_id: str) -> float:
        key = (left_id, right_id)
        if key not in self.similar:
            left, right = self.tokens(left_id), self.tokens(right_id)
            shorter, longer = sorted((len(left), len(right)))
            if not longer or 2.0 * shorter / (shorter + longer) < 0.85:
                self.similar[key] = 0.0
            else:
                matcher = difflib.SequenceMatcher(None, left, right, autojunk=False)
                self.similar[key] = (0.0 if matcher.real_quick_ratio() < 0.85 or matcher.quick_ratio() < 0.85
                                     else matcher.ratio())
        return self.similar[key]

    def change_ranges(self, head_id: str, unit_id: str) -> list[tuple[int, int, int, int]]:
        key = (head_id, unit_id)
        if key not in self.ranges:
            matcher = difflib.SequenceMatcher(None, self.tokens(head_id), self.tokens(unit_id), autojunk=False)
            self.ranges[key] = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]
        return self.ranges[key]

    def changes(self, head_id: str, unit_id: str) -> list[tuple[str, str]]:
        head = self.tokens(head_id)
        words = self.tokens(unit_id)
        return [(" ".join(head[i1:i2]), " ".join(words[j1:j2]))
                for i1, i2, j1, j2 in self.change_ranges(head_id, unit_id)]

    def expanded_ranges(self, head_id: str, unit_id: str, context: int = 3) -> list[tuple[int, int, int, int]]:
        head = self.tokens(head_id)
        words = self.tokens(unit_id)
        expanded: list[tuple[int, int, int, int]] = []
        for i1, i2, j1, j2 in self.change_ranges(head_id, unit_id):
            held = (max(0, i1 - context), min(len(head), i2 + context),
                    max(0, j1 - context), min(len(words), j2 + context))
            if expanded and (held[0] <= expanded[-1][1] or held[2] <= expanded[-1][3]):
                last = expanded[-1]
                expanded[-1] = (last[0], max(last[1], held[1]), last[2], max(last[3], held[3]))
            else:
                expanded.append(held)
        return expanded

    def expanded_changes(self, head_id: str, unit_id: str) -> list[tuple[str, str]]:
        head = self.tokens(head_id)
        words = self.tokens(unit_id)
        return [(" ".join(head[i1:i2]), " ".join(words[j1:j2]))
                for i1, i2, j1, j2 in self.expanded_ranges(head_id, unit_id)]

    def shorthand_whole(self, head_id: str, unit_id: str) -> bool:
        ranges = self.change_ranges(head_id, unit_id)
        if len(ranges) > 1 and any(i1 == i2 or j1 == j2 for i1, i2, j1, j2 in ranges):
            return True
        words = self.tokens(unit_id)
        shown = sum(j2 - j1 for _, _, j1, j2 in self.expanded_ranges(head_id, unit_id))
        return bool(words) and shown > 0.6 * len(words)

    def incremental(self, heads: list[str], unit_id: str) -> tuple[int, str | None]:
        full = len(self.index.text(unit_id))
        best = full
        best_head = None
        for head_id in heads:
            if self.similarity(head_id, unit_id) < 0.85:
                continue
            cost = sum(len(old) + len(new) for old, new in self.changes(head_id, unit_id))
            if cost < best:
                best = cost
                best_head = head_id
        return best, best_head

    def deduped(self, unit_ids: list[str]) -> int:
        heads: list[str] = []
        total = 0
        for unit_id in unit_ids:
            cost, head = self.incremental(heads, unit_id)
            if head is None:
                heads.append(unit_id)
            total += cost
        return total


def rule_terms(text: str) -> set[str]:
    return {sys.intern(term.rstrip(".:/-")) for term in RULE_TERM.findall(text.lower())} - {""}


def content_terms(text: str) -> set[str]:
    return {term[:-3] + "y" if len(term) > 5 and term.endswith("ies") else
            term[:-1] if len(term) > 4 and term.endswith("s") and not term.endswith("ss") else term
            for term in rule_terms(text.replace("\u2019", "'").replace("'s ", " ")) - STOP_TERMS}


def distinctive(term: str) -> bool:
    return bool(re.search(r"[-_.\d/]", term))


def split_outside_code(text: str, joint: str) -> list[str]:
    parts: list[str] = []
    start = 0
    position = text.find(joint)
    while position >= 0:
        if text.count("`", 0, position) % 2 == 0:
            parts.append(text[start:position])
            start = position + len(joint)
            position = text.find(joint, start)
        else:
            position = text.find(joint, position + 1)
    return parts + [text[start:]]


def listed_before(prefix: str) -> list[str]:
    if not prefix.rstrip().endswith(","):
        return []
    listed: list[str] = []
    for element in reversed(split_outside_code(prefix.rstrip().rstrip(","), ", ")):
        element = element.strip()
        if not element or len(element.split()) > 14 or element.count("`") % 2 or NOT_A_CONJUNCT.search(element):
            break
        listed.insert(0, element)
    return listed


def amended_matches(text: str) -> list[tuple[int, str, str, list[tuple[set[str], str, list[str]]], str]]:
    found = []
    for clause in CLAUSE_END.split(text):
        for match in AMENDED.finditer(clause):
            subject = match.group("subject") or match.group("earlier") or ""
            subject = SUBJECT_TAIL.sub("", subject.strip())
            parts = [" ".join(part.split()) for part in SUBJECT_SPLIT.split(subject)]
            if match.group("subject") and COORDINATED.search(subject):
                parts = [" ".join(part.split()) for part in listed_before(clause[:match.start("subject")])] + parts
            parts = [re.sub(r"^(?:and|or)\s+", "", part, flags=re.I) for part in parts]
            conjuncts = [(content_terms(part), re.sub(r"^(?:the|its|their|these|those)\s+", "", re.sub(
                r"[\"'\u201c\u201d`]", "", part.strip()), flags=re.I).lower(), subject_labels(part)) for part in parts]
            usable = [(terms, phrase, labels) for terms, phrase, labels in conjuncts if len(terms) >= 2]
            direction = (match.group("dir") or "").lower()
            lead = SUBJECT_TAIL.sub("", clause[:match.start("dir")].strip()) if direction else ""
            found.append((1 if direction == "below" else -1, direction, subject, usable, lead))
    return found


def amended_subjects(text: str) -> list[tuple[int, list[tuple[set[str], str, list[str]]]]]:
    return [(step, usable) for step, _, _, usable, _ in amended_matches(text) if usable]


def unreadable_retirements(text: str) -> list[tuple[int, set[str], bool]]:
    return [(step, content_terms(lead), "`" not in lead and not COORDINATED.search(lead))
            for step, direction, subject, usable, lead in amended_matches(text) if not usable and direction and not (
                {word.lower() for word in re.findall(r"[A-Za-z]+", subject)} & TEXT_NOUNS)]


def subject_labels(part: str) -> list[str]:
    head = RELATIVE.split(part, 1)[0].strip()
    if {word.lower() for word in re.findall(r"[A-Za-z]+", head)} & TEXT_NOUNS:
        return []
    return LABEL.findall(re.sub(r"[\"'\u201c\u201d`]", "", head)) + CODE_NAME.findall(head)


def names_phrase(text: str, phrase: str) -> bool:
    return phrase in re.sub(r"[\"'\u201c\u201d`]", "", text).lower()


def retired_names(clause: str, subjects: list[tuple[set[str], str, list[str]]]) -> list[str]:
    terms = content_terms(clause)
    plain = re.sub(r"[\"'\u201c\u201d`]", "", clause)
    return [phrase for subject, phrase, _ in subjects if subject <= terms] + [
        label.lower() for _, _, labels in subjects for label in labels if re.search(rf"\b{re.escape(label)}\b", plain)]


def phrase_pattern(phrase: str) -> str:
    quote = r"[\"'`\u201c\u201d]*"
    return rf"(?:\b(?:the|its|their|these|those|this|a|an)\s+)?{quote}" + rf"{quote}\s+{quote}".join(
        re.escape(word) for word in phrase.split()) + rf"(?!\w){quote}"


def first_element_cut(element: str, phrase: str) -> str:
    found = re.search(phrase_pattern(phrase), element, re.I)
    if found is None:
        return "mark"
    before, after = element[:found.start()], element[found.end():]
    if not before.strip():
        return "element"
    if COORDINATED_HEAD.search(before):
        return "drop" if after.strip() else "element"
    return "element" if len(element.split()) <= len(phrase.split()) + 2 else "mark"


def element_cut(clause: str, phrase: str) -> tuple[str, str | None]:
    end = clause[-1] if clause.endswith((".", ";", ":")) else ""
    body = clause[:len(clause) - len(end)]
    elements = split_outside_code(body, ", ")
    if len(elements) >= 4:
        hits = [position for position, element in enumerate(elements) if names_phrase(element, phrase)]
        if len(hits) != 1:
            return "drop", None
        cut = first_element_cut(elements[0], phrase) if hits[0] == 0 else "element"
        if cut != "element":
            return cut, None
        position = hits[0]
        conjunction = LIST_CONJUNCTION.match(elements[position])
        del elements[position]
        if conjunction and position >= 2:
            elements[position - 1] = conjunction.group(0) + elements[position - 1]
            if position < len(elements):
                elements[position - 1:position + 1] = [f"{elements[position - 1]} {elements[position]}"]
        return "trim", ", ".join(elements) + end
    for joint in ALTERNATIVE_JOINTS:
        parts = split_outside_code(body, joint)
        hits = [position for position, part in enumerate(parts) if names_phrase(part, phrase)]
        if len(parts) < 2 or len(hits) != 1:
            continue
        cut = first_element_cut(parts[0], phrase) if hits[0] == 0 else "element"
        if cut != "element":
            return cut, None
        last = hits[0] == len(parts) - 1
        dropped = parts.pop(hits[0])
        rest = joint.join(parts).rstrip(",")
        if len(rest.split()) < 4:
            return "drop", None
        qualifier = SHARED_QUALIFIER.search(dropped) if last else None
        if qualifier and not names_phrase(qualifier.group(1), phrase):
            rest += f", {qualifier.group(1)}"
        return "trim", rest + end
    return "drop", None


def passage_ref(passage: dict[str, Any]) -> str:
    return f"{passage['doc']}:L{passage['start']}" + (f"-L{passage['end']}" if passage["end"] > passage["start"] else "")


def note_mark(note: dict[str, Any], whole: bool = False) -> dict[str, Any]:
    return {"ref": passage_ref(note), "text": " ".join(note["text"].split()), "whole": whole}


def add_mark(item: dict[str, Any], mark: dict[str, Any]) -> None:
    marks = item.setdefault("retired_by", [])
    if all(existing["ref"] != mark["ref"] for existing in marks):
        marks.append(mark)


def plain_words(text: str) -> set[str]:
    return {word for word in re.split(r"[^a-z0-9_]+", text.lower().replace("`", "")) if word} - STOP_TERMS


def verb_stem(verb: str) -> str:
    stem = verb.lower()[:-1] if verb.lower().endswith("s") else verb.lower()
    return stem[:-2] if stem.endswith("ie") else stem


def worded_retirements(text: str) -> list[dict[str, Any]]:
    flat = " ".join(text.split())
    found: list[dict[str, Any]] = []
    headline = NO_LONGER_HEADLINE.match(flat)
    if headline:
        subject = plain_words(re.sub(r"^(?:the|its|their)\s+", "", headline.group("subject"), flags=re.I))
        if subject:
            found.append({"form": "no_longer", "phrase": f"{headline.group('subject')} no longer {headline.group('verb')}",
                          "words": subject, "stem": verb_stem(headline.group("verb")), "step": -1, "all": True})
    for clause in CLAUSE_END.split(flat):
        for match in WORDED_RETIRED.finditer(clause):
            what = re.sub(r"^(?:the|its|their)\s+", "", match.group("what").strip(), flags=re.I)
            terms = content_terms(what)
            if len(terms) >= 2:
                found.append({"form": "described", "phrase": what, "terms": terms, "step": -1, "all": True})
            more = WORDED_DESCRIPTOR.match((match.group("more") or "").strip())
            if more:
                found.append({"form": "descriptor", "phrase": more.group(0), "words": plain_words(more.group("desc")),
                              "step": 1 if more.group("dir").lower() == "below" else -1,
                              "all": more.group("noun").lower().endswith("s")})
    return found


def worded_match(sentence: str, retirement: dict[str, Any]) -> bool:
    if retirement["form"] == "described":
        return retirement["terms"] <= content_terms(sentence)
    words = plain_words(sentence)
    if not retirement["words"] or not retirement["words"] <= words:
        return False
    return retirement["form"] == "descriptor" or any(word.startswith(retirement["stem"]) for word in words)


def add_worded(item: dict[str, Any], note: dict[str, Any], sentences: list[str]) -> None:
    mark = dict(note_mark(note), sentences=[], worded=True)
    marks = item.setdefault("retired_by", [])
    existing = next((entry for entry in marks if entry["ref"] == mark["ref"]), None)
    if existing is None:
        marks.append(mark)
        existing = mark
    existing.setdefault("sentences", [])
    existing["worded"] = True
    existing["sentences"] += [sentence for sentence in sentences if sentence not in existing["sentences"]]


def add_pointer(item: dict[str, Any], note: dict[str, Any], column: str | None = None) -> None:
    mark = dict(note_mark(note), column=column) if column else note_mark(note)
    notes = item.setdefault("columns_by" if column else "pointed_by", [])
    if all(existing["ref"] != mark["ref"] for existing in notes):
        notes.append(mark)


def worded_line(mark: dict[str, Any]) -> str:
    return (f"Marked as history in place by {mark['ref']}, a retirement in words matched by paraphrase, so nothing is cut: "
            + " ".join(f"\u00ab{sentence}\u00bb" for sentence in mark["sentences"]) + f" The note: {mark['text']}")


def retirement_lines(passage: dict[str, Any]) -> list[str]:
    return [worded_line(mark) if mark.get("worded") else
            f"This passage is {'retired' if mark['whole'] else 'retired in part'} by {mark['ref']}: {mark['text']}"
            for mark in passage.get("retired_by", [])] + [
        f"This row's {mark['column']} column is history under {mark['ref']}: {mark['text']}" for mark in passage.get("columns_by", [])]


def unresolved_retirement(mark: dict[str, Any], passage: dict[str, Any] | None, unit: str | None,
                          step: int | None = None) -> dict[str, Any]:
    doc, note_lines = mark["ref"].split(":", 1)
    where = passage_ref(passage) if passage else None
    if step is None:
        text = (f"Unresolved retirement note: {mark['ref']} marks {where} as retired, but no brief can show that passage, "
                f"so the retirement reaches no builder: {mark['text']}")
    else:
        direction = "below" if step > 0 else "above"
        text = (f"Unresolved retirement note: {mark['ref']} retires something {direction} it, but "
                + (f"the nearest passage {where} shares no term with it" if where else
                   f"no passage {direction} it shares its section")
                + f", so nothing is marked: {mark['text']}")
    return {"finding_id": f"F-{doc_slug(doc)}-{note_lines}" + (f"-{where.split(':', 1)[1]}" if where else "")
                          + "-unresolved-retirement",
            "kind": "contract_gap", "plan_unit_id": unit or doc, "note": mark["ref"], "passage": where, "text": text,
            "disposition": "open_gap", "severity": "medium"}


class OwnerRules:
    def __init__(self, index: "PlanIndex") -> None:
        self.index = index
        self.by_doc: dict[str, list[dict[str, Any]]] = {}
        self.owned: dict[str, dict[str, list[dict[str, Any]]]] = {}
        self.unowned: dict[str, dict[str, list[dict[str, Any]]]] = {}
        self.classified: dict[tuple[str, str], list[dict[str, Any]]] = {}
        self.weights: dict[str, dict[str, float]] = {}
        self.unresolved: dict[str, list[dict[str, Any]]] = {}
        self.kept_history: dict[str, dict[int, dict[str, Any]]] = {}
        self.text_only_loads: set[str] = set()
        self.rule_loads: set[str] = set()

    def new_document_notes(self) -> list[dict[str, Any]]:
        return [finding for doc in sorted(self.text_only_loads - self.rule_loads)
                for finding in self.retirement_findings(doc)]

    def unit_spans(self, doc: str, lines: list[str]) -> list[str | None]:
        heads = [(number, len(match.group(1))) for number, line in enumerate(lines, 1)
                 for match in [HEADING.match(line)] if match]
        sections: dict[tuple[int, int], list[tuple[int, str]]] = collections.defaultdict(list)
        for unit_id, unit in self.index.units.items():
            location = unit["source_location"]
            if unit["owner_doc"] != doc or location.get("path") != doc or "heading_line" not in location:
                continue
            first = self.index.section_starts[unit_id]
            start = first if first == location["heading_line"] else first + 1
            sections[(location["heading_line"], location.get("heading_level", 3))].append((start, unit_id))
        spans = []
        for (heading_line, level), members in sections.items():
            end = next((heading_top(lines, number) - 1 for number, depth in heads if number > heading_line and depth <= level),
                       len(lines))
            members.sort()
            for position, (start, unit_id) in enumerate(members):
                stop = members[position + 1][0] - 1 if position + 1 < len(members) else end
                spans.append((stop - start, start, stop, unit_id))
        owners: list[str | None] = [None] * (len(lines) + 2)
        for _, start, end, unit_id in sorted(spans, reverse=True):
            for number in range(start, end + 1):
                owners[number] = unit_id
        return owners

    def segment(self, doc: str) -> list[dict[str, Any]]:
        source = self.index.root / doc
        lines = source.read_text(encoding="utf-8").split("\n") if source.exists() else []
        owners = self.unit_spans(doc, lines)
        first_unit = next((number for number in range(1, len(lines) + 1) if owners[number]), len(lines) + 1)
        found: list[dict[str, Any]] = []
        path: list[tuple[int, str]] = []
        fenced = False
        current: dict[str, Any] | None = None
        table_head: tuple[int, str] | None = None
        lead_in = False
        anchors: list[tuple[int, str]] = []

        def close() -> None:
            nonlocal current
            if current:
                current["text"] = "\n".join(current["lines"]).strip()
                current["rule"] = bool(RULE_TEXT.search(current["text"]))
                found.append(current)
            current = None

        yaml_key: str | None = None

        def begin(number: int, opening: list[str], led: list[tuple[int, str]] | None = None) -> dict[str, Any]:
            first = led[0][0] if led else number
            return {"start": first, "end": number, "lines": [anchor for _, anchor in led or []] + opening,
                    "numbers": [anchor_line for anchor_line, _ in led or []] + [number] * len(opening), "doc": doc,
                    "unit": owners[first],
                    "key": yaml_key if fenced else None,
                    "text_end": False, "listed": False, "titles": [title for _, title in path], "block": fenced,
                    "heading": " > ".join(title for _, title in path), "front": first < first_unit,
                    "document_level": first < first_unit and (
                        len(path) < 2 or re.match(r"^[01](?:\.|\s|$)", path[1][1]) is not None)}

        for number, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                fenced = not fenced
                yaml_key = None
                close()
                anchors.clear()
                continue
            if fenced:
                key = YAML_KEY.match(line)
                if key and not line[:1].isspace():
                    yaml_key = line.split(":", 1)[0]
                if not stripped or key or stripped.startswith("- ") or not current or current["text_end"]:
                    close()
                    value = (key.group(1) or "").strip() if key else stripped.removeprefix("- ")
                    if not value:
                        continue
                    current = begin(number, [value])
                else:
                    current["lines"].append(stripped)
                    current["numbers"].append(number)
                    current["end"] = number
                current["text_end"] = stripped.endswith((".", ";"))
                continue
            heading = HEADING.match(line)
            if heading:
                close()
                anchors.clear()
                level = len(heading.group(1))
                path = [entry for entry in path if entry[0] < level] + [(level, heading.group(2).strip())]
                table_head, lead_in = None, False
                continue
            if not stripped:
                anchors.clear()
                if current and not lead_in:
                    close()
                continue
            if ANCHOR_ONLY.match(line):
                anchors.append((number, line))
                continue
            if stripped.startswith("|"):
                anchors.clear()
                if TABLE_RULE.match(stripped):
                    continue
                close()
                if table_head is None:
                    table_head = (number, stripped)
                    continue
                current = begin(number, [table_head[1], stripped])
                current["quote_numbers"] = (table_head[0], number)
                current["block"] = True
                close()
                continue
            table_head = None
            starts_item = bool(LIST_START.match(line))
            if current and (line[:1].isspace() or (lead_in and starts_item) or (not starts_item and not lead_in)):
                current["lines"] += [anchor for _, anchor in anchors] + [line]
                current["numbers"] += [anchor_line for anchor_line, _ in anchors] + [number]
                current["end"] = number
                current["listed"] = current["listed"] or (lead_in and starts_item)
                anchors.clear()
                continue
            close()
            current = begin(number, [line], anchors[:])
            anchors.clear()
            lead_in = stripped.endswith(":")
        close()
        return found

    @staticmethod
    def pointers(text: str) -> list[tuple[str, int, str | None]]:
        found = []
        for clause in CLAUSE_END.split(text):
            for match in POINTER.finditer(clause):
                tail = clause[match.start():]
                if not STALE_CLAUSE.search(tail) or LIVE_CLAUSE.search(tail):
                    continue
                noun = match.group("noun").lower()
                lead = clause[:match.start()].lower().split()
                quote = QUOTED.search(clause)
                if noun in NAMED_ITEM:
                    if not quote:
                        continue
                    span, named = "named", quote.group(1)
                elif not STALE_VERB.match(clause, match.end()):
                    continue
                elif noun in WHOLE_SPAN:
                    span, named = "whole", None
                elif noun in ONE_SPAN and not (lead and lead[-1] in ("every", "all")):
                    span, named = "one", None
                elif noun in LIST_SPAN:
                    span, named = "list", None
                else:
                    span, named = "run", None
                found.append((span, 1 if match.group("dir").lower() == "below" else -1, named))
            for match in COLUMN_POINTER.finditer(clause):
                found.append(("column", 1 if match.group("dir").lower() == "below" else -1,
                              " ".join(match.group("column").replace("`", "").split())))
            there = PRESERVED_THERE.search(clause)
            if there and re.search(r"\b(?:retired|superseded|lineage)\b", clause, re.I):
                found.append(("whole", 1 if there.group("dir").lower() == "below" else -1, None))
        return found

    @staticmethod
    def states_current(text: str) -> bool:
        for clause in CLAUSE_END.split(text):
            if REPLACED.search(clause) or LOCATION.search(clause):
                return True
            if NOTE_LABEL.fullmatch(clause) or STALE_CLAUSE.search(clause) or PRESERVED_THERE.search(clause):
                continue
            if POINTER.search(clause):
                continue
            if len(clause.split()) >= 4:
                return True
        return False

    @staticmethod
    def without_retired_items(text: str) -> str:
        kept_lines: list[str] = []
        skip_indent: int | None = None
        for line in text.split("\n"):
            indent = len(line) - len(line.lstrip())
            if skip_indent is not None and line.strip() and indent > skip_indent:
                continue
            skip_indent = None
            if RETIRED_ITEM.match(line.strip()):
                skip_indent = indent
                continue
            kept_lines.append(line)
        return "\n".join(kept_lines).strip()

    @staticmethod
    def scope_run(found: list[dict[str, Any]], position: int, step: int) -> list[dict[str, Any]]:
        note = found[position]
        scope = (note["heading"], note["unit"], note.get("key"))
        run = []
        other = position + step
        while 0 <= other < len(found) and (found[other]["heading"], found[other]["unit"], found[other].get("key")) == scope:
            run.append(found[other])
            other += step
        return run

    @staticmethod
    def clause_action(clause: str, matched: list[str], dropped: bool, lead: bool, headline: bool) -> tuple[str, str | None]:
        plain = CODE_SPAN.sub(" ", clause)
        live = bool(LIVE_CONTINUATION.search(plain))
        if dropped and (lead or ANAPHOR.match(clause)):
            return ("mark" if live else "drop"), None
        if matched:
            return element_cut(clause, matched[0])
        if headline:
            return ("mark" if live else "drop"), None
        if dropped and BACK_REFERENCE.search(plain):
            return "mark", None
        return "keep", clause

    @classmethod
    def resolve_amendment(cls, found: list[dict[str, Any]], position: int, step: int,
                          subjects: list[tuple[set[str], str, list[str]]]) -> None:
        run = cls.scope_run(found, position, step)
        retired: list[set[str]] = []
        touched: list[int] = []
        for offset, item in enumerate(run):
            if item.get("stale"):
                continue
            clauses = CLAUSE_END.split(" ".join(item["text"].split()))
            keep: list[str] = []
            cut: list[set[str]] = []
            dropped = lead = headline = marked = False
            for number, clause in enumerate(clauses):
                matched = retired_names(clause, subjects)
                action, text = cls.clause_action(clause, matched, dropped, lead, headline)
                if action == "mark":
                    marked = True
                    break
                if action == "drop":
                    cut.append(content_terms(clause))
                    headline = headline or number == 0 and bool(AMENDMENT_LEAD.match(clause))
                    lead = clause.endswith(":")
                else:
                    keep.append(text)
                    if action == "trim":
                        cut.append(content_terms(matched[0]))
                dropped = action == "drop"
            if marked:
                add_mark(item, note_mark(found[position]))
                continue
            if cut:
                retired.extend(cut)
                touched.append(offset)
                item["text"] = " ".join(keep).strip()
                item["amended"] = "directional"
        if not touched:
            return
        for item in run[:max(touched)] if step < 0 else []:
            if item.get("stale") or not AMENDMENT_LEAD.match(item["text"]):
                continue
            clauses = CLAUSE_END.split(" ".join(item["text"].split()))
            keep = []
            for clause in clauses:
                terms = content_terms(clause)
                if not LIVE_CLAUSE.search(clause) and any(
                        len({term for term in terms & old if distinctive(term)}) >= 2 or len(terms & old) >= 4
                        for old in retired):
                    continue
                keep.append(clause)
            if len(keep) < len(clauses):
                item["text"] = " ".join(keep).strip()
                item["amended"] = "directional"
        for item in run:
            if item.get("amended") and not any(
                    len(clause.split()) >= 4 and not NOTE_LABEL.fullmatch(clause) for clause in CLAUSE_END.split(item["text"])):
                item["stale"] = "amended"

    @staticmethod
    def keep_live_lineage(passage: dict[str, Any]) -> None:
        items: list[list[tuple[int, str]]] = []
        for number, line in zip(passage["numbers"][1:], passage["lines"][1:]):
            if LIST_START.match(line.strip()) or not items:
                items.append([])
            items[-1].append((number, line.strip()))
        kept = []
        for item in items:
            flat = " ".join(" ".join(line for _, line in item).split())
            marker = LIST_START.match(flat)
            sentences = [sentence for sentence in SENTENCE_END.split(flat[marker.end():] if marker else flat) if sentence]
            if not any(LIVE_IN_LINEAGE.search(sentence) for sentence in sentences):
                continue
            chosen = [position for position, sentence in enumerate(sentences) if LIVE_IN_LINEAGE.search(sentence) or not all(
                STALE_CLAUSE.search(part) for part in CLAUSE_PART.split(sentence))]
            words = [sentences[position] for position in chosen]
            named = UNIT_HEADING.search(sentences[0])
            if chosen[0] > 0 and named and not UNIT_HEADING.search(words[0]):
                words[0] = f"{named.group(0)}: {words[0]}"
            text = (marker.group(0) if marker else "") + " ".join(words)
            kept.append({"start": item[0][0], "end": item[-1][0], "text": text, "rule": bool(RULE_TEXT.search(text))})
        if kept:
            passage["pieces"] = kept
            passage["text"] = "\n".join(piece["text"] for piece in kept)
            passage["amended"] = "lineage"
        else:
            passage["stale"] = "lineage_block"

    def mark_stale(self, found: list[dict[str, Any]]) -> set[tuple[str, str | None]]:
        sections = {(passage["heading"], passage["unit"]) for passage in found
                    if STALE_NOTE.match(passage["text"]) and SECTION_LINEAGE.search(passage["text"])}
        for position, passage in enumerate(found):
            if passage.get("stale") == "lineage_block":
                continue
            if LINEAGE_LABEL.match(passage["lines"][0].strip()):
                following = found[position + 1] if position + 1 < len(found) else None
                same = following is not None and (following["heading"], following["unit"]) == (
                    passage["heading"], passage["unit"])
                if len(passage["lines"]) > 1:
                    self.keep_live_lineage(passage)
                    continue
                if same and following["block"]:
                    passage["stale"] = "lineage_block"
                    other = position + 1
                    while other < len(found) and found[other]["block"] and (
                            found[other]["heading"], found[other]["unit"]) == (passage["heading"], passage["unit"]):
                        found[other]["stale"] = "lineage_block"
                        other += 1
                    continue
            if not passage.get("stale") and not STILL_CURRENT.search(passage["text"]):
                for step, subjects in amended_subjects(passage["text"]):
                    self.resolve_amendment(found, position, step, subjects)
                self.mark_worded(found, position)
                for step, terms, whole in unreadable_retirements(passage["text"]):
                    nearest = next((item for item in self.scope_run(found, position, step) if not item.get("stale")), None)
                    if nearest is not None and terms & content_terms(nearest["text"]):
                        add_mark(nearest, note_mark(passage, whole))
                    else:
                        passage.setdefault("unmatched", []).append((note_mark(passage, whole), nearest, step))
            text = passage["text"]
            if any(RETIRED_ITEM.match(line.strip()) for line in text.split("\n")):
                passage["text"] = text = self.without_retired_items(text)
                if not any(LIST_START.match(line.strip()) for line in text.split("\n")) and (
                        passage["listed"] or LIST_START.match(passage["lines"][0].strip())):
                    passage["stale"] = "self_retired"
                    continue
            lead = NOTE_LEAD.match(text)
            if lead and SELF_RETIRED.match(text):
                passage["stale"] = "self_retired"
                continue
            fenced = passage["block"] and not passage["lines"][0].lstrip().startswith("|")
            marks = [] if fenced or STILL_CURRENT.search(text) else self.pointers(text)
            for span, step, named in marks:
                run = []
                other = position + step
                while 0 <= other < len(found) and (found[other]["heading"], found[other]["unit"]) == (
                        passage["heading"], passage["unit"]):
                    run.append(found[other])
                    other += step
                if span == "one":
                    run = run[:1]
                elif span == "list":
                    run = run[:1] if run and (run[0]["listed"] or run[0]["block"]) else []
                elif span in ("run", "column"):
                    run = list(itertools.takewhile(lambda item: item["block"], itertools.dropwhile(
                        lambda item: not item["block"], run)))
                if span == "column":
                    for item in run:
                        if item["lines"][0].lstrip().startswith("|"):
                            add_pointer(item, passage, named)
                    continue
                elif span == "named":
                    wanted = " ".join(named.split())
                    for item in run:
                        flat = " ".join(item["text"].split())
                        if wanted in flat:
                            item["text"] = re.sub(r"[^.]*" + re.escape(wanted) + r"[^.]*\.?\s*", "", flat, count=1).strip()
                            if not item["text"]:
                                item["stale"] = "pointed"
                            add_pointer(item, passage)
                            break
                    run = []
                for item in run:
                    item.setdefault("stale", "pointed")
                    add_pointer(item, passage)
            if (lead or marks) and not self.states_current(text):
                passage["stale"] = "retraction"
        return sections

    def mark_worded(self, found: list[dict[str, Any]], position: int) -> None:
        passage = found[position]
        for retirement in worded_retirements(passage["text"]):
            hits = 0
            for item in self.scope_run(found, position, retirement["step"]):
                if item.get("stale"):
                    continue
                sentences = [sentence for sentence in SENTENCE_END.split(" ".join(item["text"].split()))
                             if sentence and worded_match(sentence, retirement)]
                if not retirement["all"]:
                    sentences = sentences[-1:] if retirement["step"] < 0 else sentences[:1]
                if sentences:
                    add_worded(item, passage, sentences)
                    hits += 1
                    if not retirement["all"]:
                        break
            if not hits:
                nearest = next((item for item in self.scope_run(found, position, retirement["step"]) if not item.get("stale")),
                               None)
                passage.setdefault("unmatched", []).append((note_mark(passage), nearest, retirement["step"]))

    @staticmethod
    def kept_out(sections: set[tuple[str, str | None]], passage: dict[str, Any]) -> str | None:
        if passage.get("stale"):
            return passage["stale"]
        if (passage["heading"], passage["unit"]) in sections:
            return "lineage_section"
        titles = passage["titles"]
        inner = titles[max((position for position, title in enumerate(titles) if UNIT_HEADING.match(title)), default=-1) + 1:]
        if any(STALE_HEADING.search(re.sub(r"^[\d.]+\s+", "", title)) for title in inner):
            return "retired_heading"
        return None

    def compact(self, found: list[dict[str, Any]], sections: set[tuple[str, str | None]]) -> dict[str, list[dict[str, Any]]]:
        owned: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        for passage in found:
            if passage["unit"]:
                raw = "\n".join(passage["lines"]).strip()
                owned[passage["unit"]].append({"start": passage["start"], "end": passage["end"], "block": passage["block"],
                                               "out": self.kept_out(sections, passage),
                                               "text": None if passage["text"] == raw else passage["text"],
                                               "marks": passage.get("retired_by") or []})
        return owned

    def unit_passages(self, doc: str, unit_id: str, wanted: set[str]) -> list[dict[str, Any]]:
        if doc in self.owned:
            return self.owned[doc].get(unit_id, [])
        if (doc, unit_id) not in self.classified:
            if doc not in self.unowned:
                grouped: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
                for passage in self.segment(doc):
                    if passage["unit"] in wanted:
                        grouped[passage["unit"]].append(passage)
                self.unowned[doc] = grouped
            found = self.unowned[doc].pop(unit_id, [])
            self.classified[(doc, unit_id)] = self.compact(found, self.mark_stale(found)).get(unit_id, [])
        return self.classified[(doc, unit_id)]

    def passages(self, doc: str) -> list[dict[str, Any]]:
        if doc in self.by_doc:
            return self.by_doc[doc]
        found = self.segment(doc)
        kept = []
        sections = self.mark_stale(found)
        self.owned[doc] = self.compact(found, sections)
        self.kept_history[doc] = self.line_history(found, sections)
        seen: set[str] = set()
        settled: set[int] = set()
        for origin, passage in [(passage, piece) for passage in found for piece in (
                [{**passage, **part} for part in passage["pieces"]] if passage.get("pieces") and not passage.get("stale")
                else [passage])]:
            passage["preamble"] = passage["front"] and passage["heading"].count(" > ") == 0
            if passage["unit"] and self.index.kind(passage["unit"]) == "retired":
                settled.add(id(origin))
                continue
            if self.kept_out(sections, passage):
                settled.add(id(origin))
                continue
            if not (RULE_TEXT.search(passage["text"]) or passage["listed"] or passage.get("amended") and passage["rule"]) or len(
                    passage["text"]) > OWNER_RULE_MAX_CHARS:
                continue
            same_text = " ".join(passage["text"].split())
            if same_text in seen:
                continue
            seen.add(same_text)
            passage["terms"] = rule_terms(passage["text"])
            passage["ref"] = passage_ref(passage)
            kept.append(passage)
            settled.add(id(origin))
        self.unresolved[doc] = [unresolved_retirement(mark, origin, origin["unit"]) for origin in found
                                if id(origin) not in settled for mark in origin.get("retired_by", [])] + [
            unresolved_retirement(mark, nearest, (nearest or note)["unit"], step)
            for note in found for mark, nearest, step in note.get("unmatched", [])]
        counts = collections.Counter(term for passage in kept for term in passage["terms"])
        self.weights[doc] = {term: 0.0 if count > 0.3 * len(kept) else math.log((len(kept) + 1) / (count + 0.5)) * (
            2.0 if re.search(r"[_.\d]", term) else 1.0) for term, count in counts.items()}
        self.by_doc[doc] = kept
        return kept

    def select(self, group: list[str], shown: set[str], budget: int,
               held: dict[str, set[int]] | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        query: set[str] = set()
        for unit_id in group:
            unit = self.index.units[unit_id]
            query |= rule_terms(self.index.text(unit_id) + " " + " ".join(
                criterion_text(item) for item in unit["acceptance_criteria"]) + " " + " ".join(
                plain_text(token) for token in unit.get("preserved_exact_tokens") or []))
        docs = list(dict.fromkeys(self.index.units[unit_id]["owner_doc"] for unit_id in group))
        ranked_by_doc: dict[str, list[tuple[bool, float, int, int, dict[str, Any]]]] = {}
        for position, doc in enumerate(docs):
            self.rule_loads.add(doc)
            passages = self.passages(doc)
            weights = self.weights[doc]
            ranked = []
            for passage in passages:
                if passage["unit"] in shown:
                    continue
                if held and set(range(passage["start"], passage["end"] + 1)) <= held.get(passage["doc"], set()):
                    continue
                shared = {term for term in passage["terms"] & query if weights[term]}
                score = sum(weights[term] for term in shared) / math.sqrt(max(len(passage["terms"]), 8))
                score *= 2.0 if passage["document_level"] else (1.5 if passage["front"] else 1.0)
                if passage["preamble"] or len(shared) >= 2:
                    ranked.append((not passage["preamble"], -score, position, passage["start"], passage))
            ranked_by_doc[doc] = sorted(ranked, key=lambda entry: entry[:4])
        chosen: list[dict[str, Any]] = []
        taken: set[int] = set()
        used = 0

        def take(entries: list[tuple[bool, float, int, int, dict[str, Any]]], cap: int,
                 into: list[dict[str, Any]], seen: set[int]) -> int:
            spent = 0
            for entry in entries:
                passage = entry[-1]
                cost = len(passage["text"]) + len(passage["heading"]) + len(passage["unit"] or "") + 32
                if id(passage) in seen or spent + cost > cap:
                    continue
                into.append(passage)
                seen.add(id(passage))
                spent += cost
            return spent

        share = budget // max(len(docs), 1)
        for doc in docs:
            used += take(ranked_by_doc[doc], share, chosen, taken)
        used += take(sorted((entry for doc in docs for entry in ranked_by_doc[doc]), key=lambda entry: entry[:4]),
                     budget - used, chosen, taken)
        alone: list[dict[str, Any]] = []
        for doc in docs:
            take(ranked_by_doc[doc], budget, alone, set())
        displaced = [passage for passage in dict((id(passage), passage) for passage in alone).values() if id(passage) not in taken]
        order = lambda passage: (passage["doc"], passage["start"])
        return sorted(chosen, key=order), sorted(displaced, key=order)

    def line_history(self, found: list[dict[str, Any]], sections: set[tuple[str, str | None]]) -> dict[int, dict[str, Any]]:
        lines: dict[int, dict[str, Any]] = {}
        for passage in found:
            reason = self.kept_out(sections, passage)
            columns = passage.get("columns_by") or []
            if reason:
                entry = {"out": reason, "notes": (passage.get("pointed_by") or []) + columns}
            elif columns:
                entry = {"out": "column", "notes": columns}
            elif passage.get("retired_by"):
                entry = {"out": "marked", "notes": passage["retired_by"]}
            elif passage["text"] != "\n".join(passage["lines"]).strip():
                entry = {"out": "retired_in_part", "notes": [], "live": passage["text"]}
            else:
                continue
            for number in passage["numbers"]:
                lines.setdefault(number, {**entry, "start": passage["start"], "end": passage["end"]})
        return lines

    def history(self, doc: str, for_text: bool = False) -> dict[int, dict[str, Any]]:
        if not for_text:
            self.rule_loads.add(doc)
        elif doc not in self.by_doc:
            self.text_only_loads.add(doc)
        self.passages(doc)
        return self.kept_history[doc]

    def retirement_findings(self, doc: str) -> list[dict[str, Any]]:
        self.passages(doc)
        return self.unresolved[doc]

    def lookup(self, ref: str) -> dict[str, Any] | None:
        doc = ref.split(":L", 1)[0]
        self.rule_loads.add(doc)
        return next((passage for passage in self.passages(doc) if passage["ref"] == ref), None)


def doc_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.removeprefix("Plans/").removesuffix(".md").lower())


def heading_slug(title: str) -> str:
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", title.lower()).strip())


def unnumbered_title(title: str) -> str:
    return re.sub(rf"^(?:§\s*|Section\s+)?{SECTION_NUMBER}[.):]?\s+", "", title)


def section_title_number(title: str) -> str | None:
    match = re.match(rf"^(?:§\s*|Section\s+)?({SECTION_NUMBER})(?:\.(?!\d)|[\s):]|$)", title)
    return match.group(1) if match else None


def passage_cost(passage: dict[str, Any]) -> int:
    return len(passage["text"]) + len(passage["heading"]) + len(passage.get("owner") or "") + 32 + sum(
        len(entry["current"]["text"]) + 160 for _, entry in passage.get("history") or [] if entry.get("current"))


def line_spans(numbers: list[int]) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for number in sorted(set(numbers)):
        if spans and number == spans[-1][1] + 1:
            spans[-1] = (spans[-1][0], number)
        else:
            spans.append((number, number))
    return spans


def span_names(doc: str, numbers: list[int]) -> str:
    return f"{doc}:" + ",".join(f"L{start}" + (f"-L{end}" if end > start else "") for start, end in line_spans(numbers))


def history_reason(entry: dict[str, Any]) -> str:
    reason = {"marked": "marked by an unclear retirement note",
              "column": "one column retired by a column pointer"}.get(entry["out"]) or LINEAGE_CUT_REASONS[entry["out"]]
    return reason + "".join((f", its {note['column']} column under " if note.get("column") else ", ")
                            + f"{note['ref']}: \"{note['text']}\"" for note in entry.get("notes") or [])


LIVE_MARKS = ("marked", "column")


def current_lines(number: int, current: dict[str, Any] | None) -> list[str]:
    if current:
        return [f"Current owner text for `{current['key']}`, where {current['note']} leads through {current['via']}: "
                f"{current['unit']}, {current['doc']}:L{current['start']}-L{current['end']}:", f"```\n{current['text']}\n```"]
    return [f"No current owner text: the compiler cannot resolve where that note leads for L{number}; "
            "an open_gap asks the managing AI."]


def history_text(passage: dict[str, Any], annotated: ConvertedHistory | None = None) -> list[str]:
    marked = dict(passage["history"])
    out: list[str] = []
    grouped = lambda numbers: itertools.groupby(sorted(numbers), key=lambda number: history_reason(marked[number]))
    show_current = annotated.current if annotated else current_lines

    def show_row(number: int, text: str, historical: bool) -> str:
        if annotated:
            return annotated.row(text, number, historical)
        return f"[history] {text}" if historical else text

    if passage.get("rows"):
        rows = dict(zip(passage["rows"], passage["text"].split("\n")[1:]))
        gone = [number for number in passage["rows"] if number in marked and marked[number]["out"] not in LIVE_MARKS]
        live = [number for number in passage["rows"] if number not in gone]
        if live:
            out.append("\n".join([show_row(passage["table"], passage["head"], False)] +
                                  [show_row(number, rows[number], False) for number in live]))
        for reason, numbers in grouped([number for number in live if number in marked]):
            numbers = list(numbers)
            out.append(f"Live, with a mark: {span_names(passage['doc'], numbers)}, {reason}.")
            for number in numbers:
                if marked[number]["out"] == "column":
                    out.extend(show_current(number, marked[number].get("current")))
        for reason, numbers in grouped(gone):
            numbers = list(numbers)
            out.append(f"History, not binding: {span_names(passage['doc'], numbers)}, {reason}.")
            out.append(show_row(passage["table"], passage["head"], True))
            out.extend(show_row(number, rows[number], True) for number in numbers)
            for number in numbers:
                out.extend(show_current(number, marked[number].get("current")))
        return out
    text_lines = passage["text"].split("\n")
    cursor = 0
    historical: set[int] = set()
    for number in sorted(marked):
        wanted = marked[number]["line"].strip()
        if not wanted or marked[number]["out"] in LIVE_MARKS:
            continue
        for position in range(cursor, len(text_lines)):
            if text_lines[position].strip() == wanted:
                text_lines[position] = f"[history] {text_lines[position]}"
                historical.add(position)
                cursor = position + 1
                break
    out.append(annotated.body(historical) if annotated else "\n".join(text_lines))
    for reason, numbers in grouped(marked):
        numbers = list(numbers)
        entry = marked[numbers[0]]
        if entry["out"] in LIVE_MARKS:
            out.append(f"Live, with a mark: {span_names(passage['doc'], numbers)}.")
            out.extend(worded_line(note) if note.get("worded") else f"Marked by {note['ref']}: {note['text']}"
                       for note in entry.get("notes") or [])
            continue
        out.append(f"History, not binding, marked in place with [history]: {span_names(passage['doc'], numbers)}, {reason}.")
        live = list(dict.fromkeys(marked[number].get("live") for number in numbers if marked[number].get("live")))
        out.extend(f"Live text of those lines, as the plan's own amendment leaves it: {text}" for text in live)
    return out


def marked_rule_findings(index: PlanIndex, worknode_id: str, refs: list[str]) -> list[dict[str, Any]]:
    findings = []
    for ref in refs:
        passage = None if ref in index.units else index.owner_rules.lookup(ref)
        if not passage or not passage.get("retired_by"):
            continue
        notes = "; ".join(f"{mark['ref']}" + (f" (sentences: {' '.join(chr(171) + s + chr(187) for s in mark['sentences'])})"
                                              if mark.get("sentences") else "") for mark in passage["retired_by"])
        findings.append({
            "finding_id": f"F-{worknode_id}-marked-{doc_slug(passage['doc'])}-L{passage['start']}", "kind": "unsettled_detail",
            "plan_unit_id": passage["unit"] or passage["doc"],
            "text": f"Plan-wide rule text marked as history in place: {passage_ref(passage)}, by {notes}. The packet shows it "
                    f"whole with the mark, and cuts nothing. {LINEAGE_QUESTION}",
            "disposition": "open_gap", "severity": "medium"})
    return findings


def history_findings(worknode_id: str, binding: dict[str, Any]) -> list[dict[str, Any]]:
    findings = []
    for passage in binding["passages"]:
        open_lines = [number for number, entry in passage.get("history") or [] if not entry.get("current")]
        if not open_lines:
            continue
        marked = dict(passage["history"])
        reasons = list(dict.fromkeys(history_reason(marked[number]) for number in open_lines))
        findings.append({
            "finding_id": f"F-{worknode_id}-history-{doc_slug(passage['doc'])}-L{min(open_lines)}",
            "kind": "unsettled_detail", "plan_unit_id": passage["named_by"][0],
            "text": f"Named owner text marked as history: {span_names(passage['doc'], open_lines)} (named by "
                    f"{', '.join(passage['named_by'])} as \"{passage['written']}\"), {'; '.join(reasons)}. The packet marks "
                    f"these lines in place and shows no current owner text for them. {LINEAGE_QUESTION}",
            "disposition": "open_gap", "severity": "medium"})
    return findings


def binding_passage_ref(passage: dict[str, Any]) -> str:
    if passage.get("rows"):
        return f"{passage['doc']}:" + ",".join(f"L{number}" for number in passage["rows"])
    return passage_ref(passage)


def binding_lines(passage: dict[str, Any]) -> set[int]:
    return set(passage["rows"]) if passage.get("rows") else set(range(passage["start"], passage["end"] + 1))


def binding_ref_name(ref: dict[str, Any]) -> str:
    return f"{ref['target']} (named by {', '.join(ref['named_by'])} as \"{ref['written']}\")"


class BindingReferences:
    def __init__(self, index: "PlanIndex") -> None:
        self.index = index
        self.lines: dict[str, list[str]] = {}
        self.heads: dict[str, list[tuple[int, int, str]]] = {}
        self.anchors: dict[str, dict[str, int]] = {}
        self.loose_anchors: dict[str, dict[str, int]] = {}
        self.prefix_homes: dict[str, str] | None = None
        self.owners: dict[str, list[str | None]] = {}
        self.unit_heads: dict[str, list[tuple[int, str]]] = collections.defaultdict(list)
        for unit_id, unit in index.units.items():
            location = unit["source_location"]
            if "heading_line" in location:
                self.unit_heads[location["path"]].append((location["heading_line"], unit_id))
        for heads in self.unit_heads.values():
            heads.sort()
        plans = index.root / "Plans"
        self.docs: dict[str, str] = {}
        for path in sorted(plans.glob("*.md")) if plans.exists() else []:
            self.docs.setdefault(doc_key(path.name), f"Plans/{path.name}")
        shortened: dict[str, list[str]] = collections.defaultdict(list)
        for key, doc in list(self.docs.items()):
            for suffix in ("system", "spec", "plan"):
                if key.endswith(suffix) and len(key) > len(suffix):
                    shortened[key[:-len(suffix)]].append(doc)
        for key, docs in shortened.items():
            if key not in self.docs and len(docs) == 1:
                self.docs[key] = docs[0]
        self.prefixes = {unit_id.rsplit("-", 1)[0] for unit_id in index.units}
        self.rows: dict[str, list[dict[str, Any]]] | None = None
        self.lineage: dict[tuple[str, str], set[str]] | None = None
        self.lineage_places: dict[str, tuple[str, int, int, str]] | None = None
        self.prose: dict[str, tuple[str, list[tuple[str, int, int, str]]]] = {}
        self.prose_quotes: dict[str, list[tuple[str, tuple[int, int] | None]]] = {}
        self.preceding: dict[str, tuple[str, list[int], set[int]]] = {}
        self.preceding_spans: dict[tuple[str, int, int], tuple[str, list[int], set[int]]] = {}
        self.shared: dict[str, tuple[str, list[int], set[int]]] = {}
        self.depths: dict[str, dict[int, int]] = {}
        self.with_prose: dict[str, set[str]] = {}
        self.cache: dict[str, list[dict[str, Any]]] = {}
        self.bodies: dict[str, list[tuple[int, dict[str, Any]]]] = {}

    def find_doc(self, written: str | None) -> str | None:
        return self.docs.get(doc_key(written)) if written else None

    def doc_lines(self, doc: str) -> list[str]:
        if doc not in self.lines:
            source = self.index.root / doc
            self.lines[doc] = source.read_text(encoding="utf-8").split("\n") if source.exists() else []
        return self.lines[doc]

    def headings(self, doc: str) -> list[tuple[int, int, str]]:
        if doc not in self.heads:
            found: list[tuple[int, int, str]] = []
            anchors: dict[str, int] = {}
            loose: dict[str, int] = {}
            fenced = False
            for number, line in enumerate(self.doc_lines(doc), 1):
                if line.strip().startswith("```"):
                    fenced = not fenced
                    continue
                if fenced:
                    continue
                match = HEADING.match(line)
                if match:
                    found.append((number, len(match.group(1)), match.group(2).strip()))
                    anchors.setdefault(heading_slug(match.group(2)), number)
                    loose.setdefault(heading_slug(unnumbered_title(match.group(2).strip())), number)
                for anchor in ANCHOR_TAG.findall(line):
                    anchors.setdefault(anchor.lower(), number)
            self.heads[doc] = found
            self.anchors[doc] = anchors
            self.loose_anchors[doc] = loose
        return self.heads[doc]

    def line_owners(self, doc: str) -> list[str | None]:
        if doc not in self.owners:
            self.owners[doc] = self.index.owner_rules.unit_spans(doc, self.doc_lines(doc))
        return self.owners[doc]

    def owner_at(self, doc: str, line: int) -> str | None:
        owners = self.line_owners(doc)
        return owners[line] if line < len(owners) else None

    def heading_path(self, doc: str, line: int) -> str:
        path: list[tuple[int, str]] = []
        for number, level, title in self.headings(doc):
            if number > line:
                break
            path = [entry for entry in path if entry[0] < level] + [(level, title)]
        return " > ".join(title for _, title in path)

    def span(self, doc: str, line: int) -> tuple[int, int, str]:
        heads = self.headings(doc)
        position = next(position for position, head in enumerate(heads) if head[0] == line)
        level, title = heads[position][1], heads[position][2]
        lines = self.doc_lines(doc)
        end = next((heading_top(lines, head[0]) - 1 for head in heads[position + 1:] if head[1] <= level), len(lines))
        return line, end, title

    def numbered(self, doc: str, number: str) -> int | None:
        return next((line for line, level, title in self.headings(doc)
                     if level > 1 and section_title_number(title) == number), None)

    def titled(self, doc: str, number: str) -> bool:
        return any(level == 1 and section_title_number(title) == number for _, level, title in self.headings(doc))

    def anchored(self, doc: str, anchor: str) -> int | None:
        self.headings(doc)
        line = self.anchors[doc].get(anchor.lower())
        if line is None:
            line = self.loose_anchors[doc].get(heading_slug(anchor))
        if line is None:
            return None
        led = led_heading(self.doc_lines(doc), line)
        if led is not None and any(number == led for number, _, _ in self.headings(doc)):
            return led
        return max((number for number, _, _ in self.headings(doc) if number <= line), default=None)

    def units_within(self, doc: str, start: int, end: int) -> list[str]:
        return [unit_id for line, unit_id in self.unit_heads.get(doc, [])
                if start <= line <= end and self.index.kind(unit_id) != "retired"]

    def lineage_units(self, doc: str, title: str) -> list[str]:
        if self.lineage is None:
            self.lineage = collections.defaultdict(set)
            spans: dict[str, dict[str, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
            for unit_id, unit in self.index.units.items():
                if self.index.kind(unit_id) == "retired":
                    continue
                for ref in unit.get("source_lineage") or []:
                    path, _, span_id = ref.partition(":")
                    if span_id and path.endswith(".jsonl"):
                        spans[path][span_id].add(unit_id)
            for path, owners in spans.items():
                source = self.index.root / path
                if not source.exists():
                    continue
                for _, line in jsonl_records(source):
                    row = json.loads(line)
                    found = owners.get(row.get("span_id", ""))
                    if found and row.get("heading_text") and row.get("source_path"):
                        self.lineage[(row["source_path"], " ".join(row["heading_text"].lower().split()))] |= found
        return sorted(self.lineage.get((doc, " ".join(title.lower().split())), ()), key=self.index.order.__getitem__)

    def lineage_place(self, ref: str) -> tuple[str, int, int, str] | None:
        if self.lineage_places is None:
            self.lineage_places = {}
            span_maps = sorted({ref.partition(":")[0] for unit in self.index.units.values()
                                for ref in unit.get("source_lineage") or [] if ref.partition(":")[0].endswith(".jsonl")})
            for span_map in span_maps:
                source = self.index.root / span_map
                if not source.exists():
                    continue
                rows: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
                for _, line in jsonl_records(source):
                    row = json.loads(line)
                    if row.get("source_path") and row.get("heading_text") and row.get("span_id"):
                        rows[row["source_path"]].append(row)
                for doc, found in rows.items():
                    heads = self.headings(doc)
                    positions: dict[str, list[int]] = collections.defaultdict(list)
                    for position, (_, _, title) in enumerate(heads):
                        positions[" ".join(title.lower().split())].append(position)
                    seen: collections.Counter[str] = collections.Counter()
                    for row in sorted(found, key=lambda row: row.get("line_start", 0)):
                        title = " ".join(row["heading_text"].lower().split())
                        matches = positions.get(title, [])
                        nth = seen[title]
                        seen[title] += 1
                        if not matches:
                            continue
                        position = matches[min(nth, len(matches) - 1)]
                        lines = self.doc_lines(doc)
                        end = heading_top(lines, heads[position + 1][0]) - 1 if position + 1 < len(heads) else len(lines)
                        self.lineage_places[f"{span_map}:{row['span_id']}"] = (doc, heads[position][0], end,
                                                                               heads[position][2])
        return self.lineage_places.get(ref)

    def lineage_spans(self, unit_id: str) -> list[dict[str, Any]]:
        location = self.index.units[unit_id]["source_location"]
        spans: list[dict[str, Any]] = []
        for ref in self.index.units[unit_id].get("source_lineage") or []:
            place = self.lineage_place(ref)
            if place is None:
                continue
            doc, start, end, title = place
            if doc == location.get("path") and start <= location.get("heading_line", 0) <= end:
                continue
            lines = self.doc_lines(doc)
            body = [number for number in range(start + 1, end + 1) if lines[number - 1].strip()
                    and not HEADING.match(lines[number - 1]) and not CONTRACT_REF_LINE.match(lines[number - 1])
                    and not ANCHOR_ONLY.match(lines[number - 1]) and not lines[number - 1].strip().startswith("```")]
            if body and all(span["start"] != start or span["doc"] != doc for span in spans):
                spans.append({"doc": doc, "start": start, "end": end, "title": title, "body": body})
        return spans

    def prose_region(self, unit_id: str) -> tuple[int, list[int]]:
        location = self.index.units[unit_id]["source_location"]
        doc = location.get("path", "")
        lines = self.doc_lines(doc) if "heading_line" in location and doc.endswith(".md") else []
        opening = location.get("line", 0)
        if not 0 < opening <= len(lines) or not lines[opening - 1].strip().startswith("```"):
            return 0, []
        close = next((number for number in range(opening + 1, len(lines) + 1) if lines[number - 1].strip().startswith("```")),
                     len(lines))
        owners = self.line_owners(doc)
        region = [number for number in range(close + 1, len(lines) + 1) if owners[number] == unit_id]
        return (close, region) if any(lines[number - 1].strip() for number in region) else (close, [])

    def prose_units(self, doc: str) -> set[str]:
        if doc not in self.with_prose:
            self.with_prose[doc] = {unit_id for _, unit_id in self.unit_heads.get(doc, []) if self.prose_region(unit_id)[1]}
        return self.with_prose[doc]

    def body_history(self, unit_id: str) -> list[tuple[int, dict[str, Any]]]:
        if unit_id in self.bodies:
            return self.bodies[unit_id]
        self.bodies[unit_id] = []
        location = self.index.units[unit_id].get("source_location") or {}
        doc = location.get("path", "")
        if unit_id not in self.index.section_bodies or unit_id not in self.index.section_starts or not doc.endswith(".md"):
            return self.bodies[unit_id]
        kept = self.index.owner_rules.history(doc)
        lines = self.doc_lines(doc)
        for number in range(self.index.section_starts[unit_id] + 1, min(location.get("line", 0), len(lines) + 1)):
            if number not in kept:
                continue
            entry = dict(kept[number], line=lines[number - 1])
            if entry["line"].lstrip().startswith("|") and entry["out"] in ("pointed", "column"):
                entry["current"] = self.current_owner(doc, number, entry["notes"])
            self.bodies[unit_id].append((number, entry))
        return self.bodies[unit_id]

    def unit_prose(self, unit_id: str) -> tuple[str, list[tuple[str, int, int, str]]]:
        if unit_id in self.prose:
            return self.prose[unit_id]
        self.prose[unit_id] = ("", [])
        location = self.index.units[unit_id]["source_location"]
        doc = location.get("path", "")
        close, region = self.prose_region(unit_id)
        if not region:
            return self.prose[unit_id]
        lines = self.doc_lines(doc)
        holder: dict[int, dict[str, Any]] = {}
        for passage in self.index.owner_rules.unit_passages(doc, unit_id, self.prose_units(doc)):
            if passage["start"] > close:
                for number in range(passage["start"], passage["end"] + 1):
                    holder[number] = passage
        groups: list[list[int]] = []
        position = 0
        while position < len(region):
            stripped = lines[region[position] - 1].strip()
            stop = position
            if stripped.startswith("```"):
                stop = next((later for later in range(position + 1, len(region))
                             if lines[region[later] - 1].strip().startswith("```")), len(region) - 1)
            elif stripped.startswith("|"):
                while stop + 1 < len(region) and lines[region[stop + 1] - 1].strip().startswith("|"):
                    stop += 1
            groups.append(region[position:stop + 1])
            position = stop + 1
        kept: list[str] = []
        quotes: list[tuple[str, tuple[int, int] | None]] = []

        def keep(text: str, span: tuple[int, int] | None) -> None:
            kept.append(text)
            quotes.append((text, span))

        cut: list[tuple[str, int, int, str]] = []
        written: set[int] = set()
        for group in groups:
            reasons = {holder[number]["out"] for number in group if number in holder}
            if len(group) > 1 and reasons and None not in reasons:
                cut.append((doc, group[0], group[-1], min(reasons)))
                continue
            for number in group:
                passage = holder.get(number)
                reason = passage["out"] if passage else None
                if reason:
                    cut.append((doc, number, number, reason))
                elif passage is None or passage["block"] or passage["text"] is None:
                    keep(lines[number - 1], (number, number))
                elif id(passage) not in written:
                    written.add(id(passage))
                    keep(passage["text"], (passage["start"], passage["end"]))
                    cut.append((doc, passage["start"], passage["end"], "retired_in_part"))
                if not reason and passage and passage.get("marks") and number == passage["end"]:
                    for line in retirement_lines({"retired_by": passage["marks"]}):
                        keep(f"[history] {line}", None)
                    cut.append((doc, passage["start"], passage["end"], "marked"))
        merged: list[tuple[str, int, int, str]] = []
        for entry in cut:
            if merged and merged[-1][3] == entry[3] and all(
                    not lines[number - 1].strip() for number in range(merged[-1][2] + 1, entry[1])):
                merged[-1] = (doc, merged[-1][1], max(merged[-1][2], entry[2]), entry[3])
            else:
                merged.append(entry)
        self.prose[unit_id] = ("\n".join(kept).strip(), merged)
        self.prose_quotes[unit_id] = quotes
        return self.prose[unit_id]

    def parent_heading(self, doc: str, heading_line: int, level: int) -> int | None:
        parent = None
        for number, depth, _ in self.headings(doc):
            if number >= heading_line:
                break
            if depth < level:
                parent = number
        return parent

    def heading_depths(self, doc: str) -> dict[int, int]:
        if doc not in self.depths:
            self.depths[doc] = {number: depth for number, depth, _ in self.headings(doc)}
        return self.depths[doc]

    def prose_block(self, doc: str, numbers: list[int]) -> tuple[str, list[int], set[int]]:
        lines = self.doc_lines(doc)
        while numbers and not lines[numbers[0] - 1].strip():
            numbers = numbers[1:]
        while numbers and not lines[numbers[-1] - 1].strip():
            numbers = numbers[:-1]
        depths = self.heading_depths(doc)
        if not any(lines[number - 1].strip() and number not in depths for number in numbers):
            return "", [], set()
        history = self.index.owner_rules.history(doc, for_text=True)
        historical = {number for number in numbers
                      if history.get(number, {}).get("out") not in (None, *LIVE_MARKS)}
        text = "\n".join(("[history] " if number in historical and lines[number - 1].strip() else "")
                         + lines[number - 1] for number in numbers).strip()
        return text, numbers, historical

    def adjacent_numbers(self, doc: str, heading_line: int, level: int) -> list[int]:
        lines = self.doc_lines(doc)
        owners = self.line_owners(doc)
        depths = self.heading_depths(doc)
        numbers: list[int] = []
        number = heading_top(lines, heading_line) - 1
        while number >= 1 and owners[number] is None:
            numbers.append(number)
            if depths.get(number, level + 1) <= level:
                break
            number -= 1
        numbers.reverse()
        return numbers

    def preceding_prose(self, unit_id: str) -> tuple[str, list[int], set[int]]:
        if unit_id in self.preceding:
            return self.preceding[unit_id]
        self.preceding[unit_id] = ("", [], set())
        location = self.index.units[unit_id]["source_location"]
        doc = location.get("path", "")
        if "heading_line" not in location or not doc.endswith(".md") or not self.doc_lines(doc):
            return self.preceding[unit_id]
        key = (doc, location["heading_line"], location.get("heading_level", 3))
        if key not in self.preceding_spans:
            self.preceding_spans[key] = self.prose_block(doc, self.adjacent_numbers(*key))
        self.preceding[unit_id] = self.preceding_spans[key]
        return self.preceding[unit_id]

    def shared_intro(self, unit_id: str) -> tuple[str, list[int], set[int]]:
        if unit_id in self.shared:
            return self.shared[unit_id]
        self.shared[unit_id] = ("", [], set())
        location = self.index.units[unit_id]["source_location"]
        doc = location.get("path", "")
        if "heading_line" not in location or not doc.endswith(".md") or not self.doc_lines(doc):
            return self.shared[unit_id]
        parent = self.parent_heading(doc, location["heading_line"], location.get("heading_level", 3))
        own = self.preceding_prose(unit_id)[1]
        if parent is None or parent in own:
            return self.shared[unit_id]
        lines = self.doc_lines(doc)
        owners = self.line_owners(doc)
        depths = self.heading_depths(doc)
        numbers = [parent]
        number = parent + 1
        while number <= len(lines) and owners[number] is None and number not in depths:
            numbers.append(number)
            number += 1
        block = self.prose_block(doc, numbers)
        body = "\n".join(lines[number - 1] for number in block[1] if number not in depths)
        if block[0] and SHARED_SCOPE.search(body):
            self.shared[unit_id] = block
        return self.shared[unit_id]

    def definitions(self) -> dict[str, list[dict[str, Any]]]:
        if self.rows is not None:
            return self.rows
        self.rows = collections.defaultdict(list)
        for doc in sorted(set(self.docs.values())):
            self.doc_definitions(doc)
        return self.rows

    def add_definition(self, doc: str, key: str, path: list[tuple[int, str]], passage: dict[str, Any]) -> None:
        if len(key) < 5 or not TABLE_KEY.match(key):
            return
        if any(STALE_HEADING.search(re.sub(r"^[\d.]+\s+", "", title)) for _, title in path):
            return
        owner = self.owner_at(doc, passage["start"])
        if owner and self.index.kind(owner) == "retired":
            return
        self.rows[key].append({"doc": doc, "heading": " > ".join(title for _, title in path), "owner": owner, **passage})

    def entry_block(self, doc: str, first: int, last: int, pattern: re.Pattern[str]) -> tuple[int, int, str] | None:
        lines = self.doc_lines(doc)
        start = next((number for number in range(first, min(last, len(lines)) + 1) if pattern.match(lines[number - 1])), None)
        if start is None:
            return None
        indent = len(lines[start - 1]) - len(lines[start - 1].lstrip())
        end = start
        for number in range(start + 1, min(last, len(lines)) + 1):
            line = lines[number - 1]
            if line.strip().startswith("```"):
                break
            if line.strip() and len(line) - len(line.lstrip()) <= indent:
                break
            if line.strip():
                end = number
        return start, end, "\n".join(lines[start - 1:end])

    def current_owner(self, doc: str, line: int, notes: list[dict[str, Any]]) -> dict[str, Any] | None:
        key = self.doc_lines(doc)[line - 1].strip().strip("|").split("|", 1)[0].strip().strip("`").strip()
        if not TABLE_KEY.match(key):
            return None
        found = [current for note in notes for current in [self.pointer_home(doc, key, note)] if current]
        return found[0] if len({(current["unit"], current["start"]) for current in found}) == 1 else None

    def pointer_home(self, doc: str, key: str, note: dict[str, Any]) -> dict[str, Any] | None:
        named = [unit_id for unit_id in dict.fromkeys(UNIT_ID.findall(note["text"]))
                 if unit_id in self.index.units and self.index.units[unit_id]["owner_doc"] != DECISION_DOC]
        homes: dict[str, str] = {}
        for via in named:
            for unit_id in sorted({via} | self.index.mentions[via] | self.index.consumers[via]):
                unit = self.index.units[unit_id]
                tokens = {plain_text(token).strip("`") for token in unit.get("preserved_exact_tokens") or []}
                if key in tokens and unit["owner_doc"] != doc and self.index.kind(unit_id) != "retired":
                    homes.setdefault(unit_id, via)
        if len(homes) != 1:
            return None
        (unit_id, via), = homes.items()
        location = self.index.units[unit_id]["source_location"]
        home = location["path"]
        first, last, _ = self.span(home, location["heading_line"])
        found = self.entry_block(home, first, last, re.compile(
            rf"^\s*(?:-\s+)?(?:[\w-]+:\s*)?[\"'`]?{re.escape(key)}[\"'`]?:?\s*$"))
        found = found or self.entry_block(home, first, last, re.compile(r"^\s*canonical_text:"))
        if found is None:
            return None
        start, end, text = found
        return {"key": key, "unit": unit_id, "via": via, "note": note["ref"], "doc": home, "start": start, "end": end,
                "text": text}

    def history_of(self, passage: dict[str, Any]) -> list[tuple[int, dict[str, Any]]]:
        kept = self.index.owner_rules.history(passage["doc"])
        numbers = passage.get("rows") or range(passage["start"], passage["end"] + 1)
        marked = []
        for number in numbers:
            if number not in kept:
                continue
            entry = dict(kept[number], line=self.doc_lines(passage["doc"])[number - 1])
            if passage.get("rows") and entry["out"] in ("pointed", "column"):
                entry["current"] = self.current_owner(passage["doc"], number, entry["notes"])
            marked.append((number, entry))
        return marked

    def doc_definitions(self, doc: str) -> None:
        lines = self.doc_lines(doc)
        path: list[tuple[int, str]] = []
        fenced = False
        table: dict[str, Any] | None = None
        caption: tuple[int, str] | None = None

        def close_table() -> None:
            nonlocal table
            if table and table["caption"] and len(table["lines"]) > 1:
                number, key = table["caption"]
                self.add_definition(doc, key, path, {
                    "start": number, "end": table["end"], "kind": "table",
                    "text": "\n".join([lines[number - 1].strip()] + table["lines"]),
                    "quote_numbers": [number] + table["numbers"]})
            table = None

        for number, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                close_table()
                fenced, caption = not fenced, None
                continue
            if fenced:
                continue
            match = HEADING.match(line)
            if match:
                close_table()
                level = len(match.group(1))
                path = [entry for entry in path if entry[0] < level] + [(level, match.group(2).strip())]
                caption = None
                continue
            if not stripped:
                close_table()
                continue
            if not stripped.startswith("|"):
                close_table()
                found = TABLE_CAPTION.match(stripped)
                caption = (number, found.group(1)) if found else None
                item = LIST_DEFINITION.match(line)
                if item:
                    stop = number
                    while stop < len(lines) and lines[stop].startswith((" ", "\t")) and lines[stop].strip() and not LIST_DEFINITION.match(lines[stop]):
                        stop += 1
                    self.add_definition(doc, item.group(1), path, {
                        "start": number, "end": stop, "kind": "item", "text": "\n".join(lines[number - 1:stop]).strip()})
                continue
            if TABLE_RULE.match(stripped):
                continue
            if table is None:
                table = {"head": stripped, "start": number, "end": number, "lines": [stripped], "numbers": [number], "caption": caption}
                caption = None
                continue
            table["lines"].append(stripped)
            table["numbers"].append(number)
            table["end"] = number
            key = stripped.strip("|").split("|", 1)[0].strip().strip("`").strip()
            self.add_definition(doc, key, path, {"start": number, "end": number, "kind": "row", "table": table["start"],
                                                 "head": table["head"], "text": f"{table['head']}\n{stripped}"})
        close_table()

    def section_passage(self, doc: str, start: int, end: int, title: str) -> tuple[str, list[str], dict[str, Any] | None]:
        lines = self.doc_lines(doc)
        units = self.units_within(doc, start, end)
        stop = heading_top(lines, min(self.index.units[unit_id]["source_location"]["heading_line"]
                                      for unit_id in units)) - 1 if units else end
        quote_numbers = [number for number in range(start, stop + 1) if not ANCHOR_ONLY.match(lines[number - 1])]
        lead = [lines[number - 1] for number in quote_numbers]
        body = [line for line in lead[1:] if line.strip() and not HEADING.match(line) and not CONTRACT_REF_LINE.match(line)
                and not line.strip().startswith("```")]
        if not body:
            return ("resolved" if units else "heading_only"), units, None
        owner = self.owner_at(doc, start)
        return "resolved", units, {"doc": doc, "start": start, "end": stop, "text": "\n".join(lead).strip(),
                                   "heading": self.heading_path(doc, start), "owner": owner, "quote_numbers": quote_numbers,
                                   "lineage": [unit_id for unit_id in self.lineage_units(doc, title) if unit_id != owner]}

    def section_ref(self, doc: str | None, numbers: list[str], written: str) -> dict[str, Any]:
        if doc is None:
            return {"kind": "section", "written": written, "status": "missing", "units": [], "passages": [],
                    "target": f"{written}: no plan document by that name", "key": ("missing", written)}
        lines = [self.numbered(doc, number) for number in numbers]
        absent = [number for number, line in zip(numbers, lines) if line is None]
        if absent:
            return {"kind": "section", "written": written, "status": "missing", "units": [], "passages": [],
                    "target": f"{doc} §{', §'.join(absent)}: no such heading", "key": ("missing", doc, tuple(absent))}
        start, _, title = self.span(doc, min(lines))
        end = max(self.span(doc, line)[1] for line in lines)
        status, units, passage = self.section_passage(doc, start, end, title)
        target = f"{doc} §{numbers[0]}" + (f"-§{numbers[-1]}" if len(numbers) > 1 else "") + f" ({title}, L{start}-L{end})"
        return {"kind": "section", "written": written, "status": status, "units": units,
                "passages": [passage] if passage else [], "target": target, "key": ("section", doc, start, end)}

    def prefix_home(self, prefix: str) -> str | None:
        if self.prefix_homes is None:
            counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
            for unit_id, unit in self.index.units.items():
                counts[unit_id.rsplit("-", 1)[0]][unit["owner_doc"]] += 1
            self.prefix_homes = {key: counter.most_common(1)[0][0] for key, counter in counts.items()}
        return self.prefix_homes.get(prefix)

    def id_heading_ref(self, written: str) -> dict[str, Any]:
        wanted = re.compile(rf"^{re.escape(written)}(?![\w-]|\.\d)")
        heading = lambda doc: next((line for line, level, title in self.headings(doc) if level > 1 and wanted.match(title)), None)
        home = self.prefix_home(written.rsplit("-", 1)[0])
        homes = [(home, heading(home))] if home and heading(home) else [
            (doc, line) for doc in sorted(set(self.docs.values())) for line in [heading(doc)] if line]
        if len(homes) != 1:
            return {"kind": "unit", "written": written, "status": "missing", "units": [], "passages": [],
                    "target": f"{written}: no such plan unit" + (f", and {len(homes)} plans hold a heading for it" if homes else
                                                                  " or heading"), "key": ("missing", written)}
        doc, line = homes[0]
        start, end, title = self.span(doc, line)
        status, units, passage = self.section_passage(doc, start, end, title)
        return {"kind": "section", "written": written, "status": status, "units": units,
                "passages": [passage] if passage else [], "target": f"{doc} {title} (L{start}-L{end}; no plan unit)",
                "key": ("section", doc, start, end)}

    def named_docs(self, text: str) -> list[str]:
        found = [self.find_doc(match.group("doc")) for match in SECTION_REF.finditer(text) if match.group("doc")]
        found += [self.find_doc(path) for path in re.findall(r"(?:Plans/)?[A-Za-z][\w-]*\.md\b", text)]
        return list(dict.fromkeys(doc for doc in found if doc))

    def bare_doc(self, own_doc: str, numbers: list[str], others: list[str], bound: dict[str, str]) -> str:
        earlier = {bound.get(number) for number in numbers}
        if len(earlier) == 1 and None not in earlier:
            return earlier.pop()
        holds = lambda doc: all(self.numbered(doc, number) for number in numbers)
        if holds(own_doc):
            return own_doc
        hits = [doc for doc in others if doc != own_doc and holds(doc)]
        if not hits:
            hits = [doc for doc in sorted(set(self.docs.values())) if holds(doc)]
        return hits[0] if len(hits) == 1 else own_doc

    def section_refs(self, text: str, own_doc: str) -> list[dict[str, Any]]:
        refs = []
        others = self.named_docs(text)
        bound: dict[str, str] = {}
        for match in SECTION_REF.finditer(text):
            written_doc = match.group("doc")
            lineage = bool(written_doc and doc_key(written_doc) in LINEAGE_SECTION_LEAD)
            if lineage:
                if not self.numbered(own_doc, match.group("first")):
                    continue
                written_doc = None
            if STANDARD_LEAD.search(text[max(0, match.start() - 24):match.start()] + (written_doc or "")):
                continue
            numbers = [match.group("first")]
            ranged = False
            position = match.end()
            depth = numbers[0].count(".")
            while True:
                more = SECTION_JOINER.match(text, position)
                if not more or not (more.group("mark") or more.group("number").count(".") == depth):
                    break
                ranged = ranged or more.group("joint") in RANGE_JOINTS
                numbers.append(more.group("number"))
                position = more.end()
            trailing = TRAILING_DOC.match(text, position)
            if trailing and trailing.group("standard") or re.match(r"\s*`?#[A-Za-z]", text[position:position + 4]):
                continue
            written = " ".join(text[match.start():position].split())
            if trailing and self.find_doc(trailing.group("doc")):
                doc: str | None = self.find_doc(trailing.group("doc"))
                written += " " + " ".join(trailing.group(0).split())
            elif written_doc and self.find_doc(written_doc):
                doc = self.find_doc(written_doc)
            elif written_doc and (written_doc.endswith(".md") or written_doc.startswith("Plans/")):
                doc = None
            else:
                if written_doc:
                    written = written[len(written_doc):].strip()
                doc = self.bare_doc(own_doc, numbers, others, bound)
            if doc and doc != own_doc and (trailing or written_doc) and self.find_doc(
                    (trailing.group("doc") if trailing else None) or written_doc) == doc:
                bound.update((number, doc) for number in numbers if self.numbered(doc, number))
            if doc and len(numbers) == 1 and not self.numbered(doc, numbers[0]) and self.titled(doc, numbers[0]):
                continue
            groups = [numbers] if ranged else [[number] for number in numbers]
            refs.extend(self.section_ref(doc, group, written) for group in groups)
        return refs

    def anchor_home(self, anchor: str, own_doc: str, others: list[str]) -> str | None:
        for doc in [own_doc] + others:
            if self.anchored(doc, anchor) is not None:
                return doc
        homes = [doc for doc in sorted(set(self.docs.values())) if self.anchored(doc, anchor) is not None]
        return homes[0] if len(homes) == 1 else None

    def anchor_refs(self, text: str, own_doc: str) -> list[dict[str, Any]]:
        refs = []
        others = self.named_docs(text)
        found = [(match.group(0), match.group("path"), match.group("anchor")) for match in DOC_ANCHOR.finditer(text)]
        found += [(match.group(0).strip("`"), None, match.group(1)) for match in BARE_ANCHOR.finditer(text)]
        for written, path, anchor in found:
            if UNIT_ID.fullmatch(anchor):
                continue
            doc = self.find_doc(path) if path else self.anchor_home(anchor, own_doc, others)
            if doc is None:
                if path is None or path.startswith("Plans/"):
                    refs.append({"kind": "anchor", "written": written, "status": "missing", "units": [], "passages": [],
                                 "target": f"{written}: no plan document holds it", "key": ("missing", written)})
                continue
            line = self.anchored(doc, anchor)
            if line is None:
                refs.append({"kind": "anchor", "written": written, "status": "missing", "units": [], "passages": [],
                             "target": f"{doc}#{anchor}: no such anchor", "key": ("missing", doc, anchor)})
                continue
            start, end, title = self.span(doc, line)
            status, units, passage = self.section_passage(doc, start, end, title)
            refs.append({"kind": "anchor", "written": written, "status": status, "units": units,
                         "passages": [passage] if passage else [], "target": f"{doc}#{anchor} ({title}, L{start}-L{end})",
                         "key": ("section", doc, start, end)})
        return refs

    def row_refs(self, text: str, own_doc: str) -> list[dict[str, Any]]:
        rows = self.definitions()
        refs = []
        seen: set[str] = set()
        for token in KEY_TOKEN.findall(text):
            token = token.rstrip(".:-")
            if token in seen or "/" in token or UNIT_ID.fullmatch(token):
                continue
            seen.add(token)
            if token.endswith(".*"):
                keys = sorted(key for key in rows if key.startswith(token[:-1]))[:WILDCARD_KEYS]
            else:
                keys = [token] if token in rows else []
            found = []
            for key in keys:
                docs = {row["doc"] for row in rows[key]}
                if len(docs) > FIELD_KEY_DOCS and own_doc not in docs:
                    continue
                ordered = sorted(rows[key], key=lambda row: (row["doc"] != own_doc, row["kind"] == "row", row["doc"], row["start"]))
                if "." not in key:
                    ordered = [row for row in ordered if row["doc"] == own_doc]
                wholes = [row for row in ordered if row["kind"] != "row"]
                distinct: dict[str, dict[str, Any]] = {}
                for row in ordered:
                    if row["kind"] == "row" and any(whole["doc"] == row["doc"] and whole["start"] <= row["start"] <= whole["end"]
                                                    for whole in wholes):
                        continue
                    distinct.setdefault(" ".join(row["text"].split("\n", 1)[-1].split()), row)
                found.extend(list(distinct.values())[:ROWS_PER_KEY])
            if found:
                refs.append({"kind": "definition", "written": token, "status": "resolved", "units": [],
                             "passages": [dict(row, lineage=[]) for row in found],
                             "target": f"{token} definitions in {', '.join(sorted({row['doc'] for row in found}))}",
                             "key": ("definitions", token)})
        return refs

    def named_section_refs(self, text: str, own_doc: str) -> list[dict[str, Any]]:
        refs = []
        others = self.named_docs(text)
        for written in dict.fromkeys(" ".join(match.group(0).split()) for match in NAMED_SECTION.finditer(text)):
            wanted = re.compile(rf"^{re.escape(written)}(?![\w-])", re.I)
            heading = lambda doc: next((line for line, level, title in self.headings(doc) if level > 1 and wanted.match(title)),
                                       None)
            homes = [(doc, line) for doc in [own_doc] + [doc for doc in others if doc != own_doc]
                     for line in [heading(doc)] if line]
            if not homes:
                anywhere = [(doc, line) for doc in sorted(set(self.docs.values())) for line in [heading(doc)] if line]
                homes = anywhere if len(anywhere) == 1 else []
            if not homes:
                if written.split()[0] == "Case":
                    refs.append({"kind": "section", "written": written, "status": "missing", "units": [], "passages": [],
                                 "target": f"{own_doc} {written}: no such heading", "key": ("missing", own_doc, written)})
                continue
            doc, line = homes[0]
            start, end, title = self.span(doc, line)
            status, units, passage = self.section_passage(doc, start, end, title)
            refs.append({"kind": "section", "written": written, "status": status, "units": units,
                         "passages": [passage] if passage else [], "target": f"{doc} {title} (L{start}-L{end})",
                         "key": ("section", doc, start, end)})
        return refs

    def titled_headings(self, doc: str, phrase: str) -> tuple[str, list[int]]:
        words = phrase.split()
        for size in range(len(words), 0, -1):
            wanted = " ".join(words[:size])
            if size == 1 and not re.search(r"\d|-|[A-Z].*[A-Z]", wanted):
                break
            pattern = re.compile(rf"(?<![\w-]){re.escape(wanted)}(?![\w-])")
            lines = [line for line, level, title in self.headings(doc) if level > 1 and pattern.search(unnumbered_title(title))]
            if lines:
                return wanted, lines if len(lines) <= TITLE_MATCHES else []
        return "", []

    def doc_ref(self, doc: str, text: str, start: int, end: int) -> list[dict[str, Any]]:
        written = " ".join(text[start:end].split())
        phrase = TITLE_PHRASE.match(text, end)
        wanted, lines = self.titled_headings(doc, phrase.group("phrase")) if phrase else ("", [])
        refs = []
        for line in lines:
            first, last, title = self.span(doc, line)
            status, units, passage = self.section_passage(doc, first, last, title)
            refs.append({"kind": "section", "written": f"{written} {wanted}", "status": status, "units": units,
                         "passages": [passage] if passage else [], "target": f"{doc} {title} (L{first}-L{last})",
                         "key": ("section", doc, first, last)})
        return refs or [{"kind": "document", "written": written, "status": "heading_only", "units": [], "passages": [],
                         "target": f"{doc} as a whole: the text names the plan but no section, table, definition or unit in it",
                         "key": ("document", doc)}]

    def doc_refs(self, text: str, own_doc: str) -> list[dict[str, Any]]:
        refs = []
        for match in DOC_BINDING.finditer(text):
            found = [(self.find_doc(match.group("doc")), match.end())]
            position = match.end()
            while found[-1][0] is not None:
                more = DOC_LIST_MORE.match(text, position)
                if not more:
                    break
                found.append((self.find_doc(more.group("doc")), more.end()))
                position = more.end()
            for doc, end in found:
                if doc is not None and doc != own_doc:
                    refs.extend(self.doc_ref(doc, text, match.start(), end))
        return refs

    def unit_refs(self, unit_id: str) -> list[dict[str, Any]]:
        if unit_id in self.cache:
            return self.cache[unit_id]
        unit = self.index.units[unit_id]
        own_doc = unit["owner_doc"]
        text = self.index.text(unit_id) + "\n" + "\n".join(criterion_text(item) for item in unit["acceptance_criteria"])
        refs: list[dict[str, Any]] = []
        for target in sorted(self.index.text_mentions(unit) - {unit_id}, key=self.index.order.__getitem__):
            if self.index.kind(target) == "retired":
                continue
            empty = not self.index.text(target).strip() and not self.index.real_acceptance(target)
            refs.append({"kind": "unit", "written": target, "status": "heading_only" if empty else "resolved",
                         "units": [] if empty else [target], "passages": [], "key": ("unit", target),
                         "target": f"{target} ({self.index.units[target]['owner_doc']})"})
        for match in STRICT_UNIT_ID.finditer(text):
            written = f"{match.group('prefix')}-{match.group('number')}"
            if match.group("prefix") in self.prefixes and written not in self.index.units:
                refs.append(self.id_heading_ref(written))
        for path in dict.fromkeys(PLAN_PATH.findall(text)):
            if not (self.index.root / path).exists():
                refs.append({"kind": "schema", "written": path, "status": "missing", "units": [], "passages": [],
                             "target": f"{path}: no such file", "key": ("missing", path)})
        refs.extend(self.section_refs(text, own_doc))
        refs.extend(self.anchor_refs(text, own_doc))
        refs.extend(self.row_refs(text, own_doc))
        refs.extend(self.named_section_refs(text, own_doc))
        refs.extend(self.doc_refs(text, own_doc))
        self.cache[unit_id] = refs
        return refs

    def for_group(self, group: list[str], with_history: bool = True) -> dict[str, Any]:
        inside = set(group)
        merged: dict[Any, dict[str, Any]] = {}
        for unit_id in group:
            for ref in self.unit_refs(unit_id):
                if ref["key"] in merged:
                    if unit_id not in merged[ref["key"]]["named_by"]:
                        merged[ref["key"]]["named_by"].append(unit_id)
                    continue
                merged[ref["key"]] = {**ref, "named_by": [unit_id]}
        refs: list[dict[str, Any]] = []
        units: list[str] = []
        found: dict[tuple[Any, ...], dict[str, Any]] = {}
        for ref in merged.values():
            kept_units = [unit_id for unit_id in ref["units"] if unit_id not in inside]
            kept_passages = [passage for passage in ref["passages"] if passage.get("owner") not in inside]
            if ref["status"] == "resolved" and not kept_units and not kept_passages:
                continue
            refs.append({**ref, "units": kept_units, "passages": kept_passages})
            units.extend(unit_id for unit_id in kept_units if unit_id not in units)
            for passage in kept_passages:
                row = passage.get("kind") == "row"
                where = (passage["doc"], "table", passage["table"]) if row else (passage["doc"], passage["start"], passage["end"])
                entry = found.setdefault(where, {**passage, "named_by": [], "written": [], "rows": {}})
                if row:
                    entry["rows"][passage["start"]] = passage["text"].split("\n", 1)[1]
                entry["named_by"] = list(dict.fromkeys(entry["named_by"] + ref["named_by"]))
                if ref["written"] not in entry["written"]:
                    entry["written"].append(ref["written"])
        passages = []
        for entry in found.values():
            if entry["rows"]:
                numbers = sorted(entry["rows"])
                entry = {**entry, "start": numbers[0], "end": numbers[-1], "rows": numbers,
                         "text": "\n".join([entry["head"]] + [entry["rows"][number] for number in numbers])}
            else:
                entry = {**entry, "rows": []}
            entry = {**entry, "written": ", ".join(entry["written"])}
            if with_history:
                entry["history"] = self.history_of(entry)
            passages.append(entry)
        return {"refs": refs, "units": units, "passages": passages}


def template_families(index: PlanIndex, unit_ids: list[str], threshold: float) -> list[list[str]]:
    cost = index.text_cost
    families: list[list[str]] = []
    for unit_id in unit_ids:
        unit = index.units[unit_id]
        placed = False
        for family in families:
            head = index.units[family[0]]
            same_shape = (head["owner_doc"], head["context_scope"], head["unit_type"]) == (
                unit["owner_doc"], unit["context_scope"], unit["unit_type"])
            if same_shape and cost.similarity(family[0], unit_id) >= threshold:
                family.append(unit_id)
                placed = True
                break
        if not placed:
            families.append([unit_id])
    return families


def deduped_chars(index: PlanIndex, unit_ids: list[str]) -> int:
    return index.text_cost.deduped(unit_ids)


def unit_items(index: PlanIndex, unit_id: str) -> int:
    return max(len(index.real_acceptance(unit_id)), 1)


def within_items(index: PlanIndex, unit_ids: list[str], limits: dict[str, int]) -> bool:
    cap = limits.get("max_items", 0)
    return not cap or sum(unit_items(index, unit_id) for unit_id in unit_ids) <= cap


def item_chunks(index: PlanIndex, unit_ids: list[str], limits: dict[str, int]) -> list[list[str]]:
    chunks: list[list[str]] = []
    for unit_id in unit_ids:
        if chunks and len(chunks[-1]) < limits["max_units"] and within_items(index, chunks[-1] + [unit_id], limits):
            chunks[-1].append(unit_id)
        else:
            chunks.append([unit_id])
    return chunks


def acceptance_slices(index: PlanIndex, unit_id: str, cap: int) -> list[list[str] | None]:
    ids = [record["acceptance_unit_id"] for record in index.real_acceptance(unit_id)]
    if not cap or len(ids) <= cap:
        return [None]
    size = -(-len(ids) // -(-len(ids) // cap))
    return [ids[start:start + size] for start in range(0, len(ids), size)]


def pack_groups(index: PlanIndex, families: list[list[str]], limits: dict[str, int]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []
    for family in families:
        if len(family) > 1:
            if current:
                groups.append(current)
                current = []
            chunk: list[str] = []
            for unit_id in family:
                if chunk and (len(chunk) >= limits["max_units"] or not within_items(index, chunk + [unit_id], limits)
                              or deduped_chars(index, chunk + [unit_id]) > limits["hard_chars"]):
                    groups.append(chunk)
                    chunk = []
                chunk.append(unit_id)
            groups.append(chunk)
            continue
        candidate = current + family
        same_doc = not current or index.units[current[0]]["owner_doc"] == index.units[family[0]]["owner_doc"]
        fits = len(candidate) <= limits["max_units"] and within_items(index, candidate, limits) and deduped_chars(
            index, candidate) <= limits["max_chars"]
        if same_doc and fits:
            current = candidate
        else:
            if current:
                groups.append(current)
            current = list(family)
    if current:
        groups.append(current)
    merged: list[list[str]] = []
    for group in groups:
        previous = merged[-1] if merged else None
        small = len(group) < limits["min_units"]
        if previous and small and index.units[previous[0]]["owner_doc"] == index.units[group[0]]["owner_doc"] and len(
                previous) + len(group) <= limits["max_units"] and within_items(index, previous + group, limits) and deduped_chars(
                index, previous + group) <= limits["max_chars"] and len(template_families(index, previous, 0.85)) > 1:
            previous.extend(group)
        else:
            merged.append(list(group))
    return merged


def context_units(index: PlanIndex, group: list[str], with_history: bool = True) -> dict[str, Any]:
    inside = set(group)
    binding = index.references.for_group(group, with_history)
    depends_outside: set[str] = set()
    mentioned: set[str] = set(binding["units"])
    named: set[str] = set(binding["units"])
    consumers: set[str] = set()
    for unit_id in group:
        depends_outside |= {target for target in index.units[unit_id]["depends_on"] if target in index.units}
        mentioned |= index.mentions[unit_id]
        named |= index.text_mentions(index.units[unit_id])
        consumers |= index.consumers[unit_id]
        for event_type in index.unit_families(unit_id):
            mentioned |= set(index.families[event_type]["owner_unit_ids"])
    depends_outside -= inside
    mentioned |= {unit_id for unit_id in consumers if index.kind(unit_id) == "product" and index.contract_only(unit_id)}
    mentioned -= inside | depends_outside
    consumers -= inside | depends_outside | mentioned
    live = lambda ids: sorted((unit_id for unit_id in ids if index.kind(unit_id) != "retired"), key=index.order.__getitem__)
    decisions = [unit_id for unit_id in live(depends_outside | mentioned) if index.units[unit_id]["owner_doc"] == DECISION_DOC]
    plan_wide = [unit_id for unit_id in live(depends_outside | mentioned) if index.units[unit_id]["owner_doc"] in PLAN_WIDE_RULE_DOCS]
    owner_contracts = [unit_id for unit_id in live(mentioned) if unit_id not in decisions and unit_id not in plan_wide]
    depends = [unit_id for unit_id in live(depends_outside) if unit_id not in decisions and unit_id not in plan_wide]
    return {"binding": binding, "named": named, "consumers": consumers, "live": live, "decisions": decisions,
            "plan_wide": plan_wide, "owner_contracts": owner_contracts, "depends": depends}


def reached_contract_ids(index: PlanIndex, group: list[str]) -> list[str]:
    known = [unit_id for unit_id in group if unit_id in index.units]
    return [unit_id for unit_id in context_units(index, known, False)["owner_contracts"] if unit_id not in set(group)] if known else []


REACH_SIDES = ("held", "outside", "not_reached")
REACH_RULE_KEY = re.compile(r"^(schema:Plans/([A-Za-z0-9_./~:@$-]|%[0-9A-F]{2})+#(/([A-Za-z0-9_.~:@$-]|%[0-9A-F]{2})*)*"
                            r"|(failure|criterion):([A-Za-z0-9_./~:@$-]|%[0-9A-F]{2})+)(?!\n)$")
NEVER_BUILT_KINDS = {"compat": "compatibility disposition", "governance": "governance document"}


def reach_side(entry: dict[str, Any]) -> str | None:
    return "not_reached" if "not_reached" in entry else entry.get("side")


def reach_entries(document: dict[str, Any]) -> list[dict[str, Any]]:
    return [entry for entry in document.get("reaches") or [] if isinstance(entry, dict)]


def held_contracts(document: dict[str, Any]) -> set[str]:
    return {str(entry.get("contract_unit_id")) for entry in reach_entries(document) if reach_side(entry) == "held"}


def source_units(document: dict[str, Any]) -> list[str]:
    return list((document.get("request") or {}).get("source_plan_unit_ids") or [])


def enforces(document: dict[str, Any], contract: str) -> bool:
    return contract in source_units(document) or contract in held_contracts(document)


REACH_DISPOSITIONS = ("tests", "human_only", "shadowed", "named_gap")
EVIDENCED_DISPOSITIONS = ("human_only", "shadowed", "named_gap")
UNCREDITED_DISPOSITIONS = ("shadowed", "named_gap", "human_only")
NO_COVERAGE_DISPOSITIONS = ("shadowed", "named_gap")


def evidence_only(rule: Any) -> bool:
    return (isinstance(rule, dict) and bool(rule.get("evidence")) and not rule.get("check_ids")
            and not rule.get("test_gaps") and (rule.get("disposition") or "tests") != "shadowed")


def unchecked_rule(rule: Any) -> bool:
    return isinstance(rule, dict) and not rule.get("check_ids") and not rule.get("test_gaps") and not evidence_only(rule)
THROWAWAY_SETS = ("L", "C", "D")


def rule_surface(rule: Any, contract: Any) -> str:
    surface = rule.get("surface") if isinstance(rule, dict) else None
    return str(surface) if surface else str(contract)


def rule_ref(rule: Any) -> str | None:
    ref = rule.get("surface_ref") if isinstance(rule, dict) else None
    return str(ref) if ref else None


def rule_identity(rule: Any, contract: Any) -> tuple[str, str, str | None]:
    return str(rule.get("rule")), rule_surface(rule, contract), rule_ref(rule)


def rule_named(key: Any, surface: str, contract: Any, ref: str | None = None) -> str:
    return (f"rule {key}" + (f" on surface {surface}" if surface != str(contract) else "")
            + (f" at surface_ref {ref!r}" if ref else ""))


def held_claims(document: dict[str, Any], contract: str) -> set[tuple[str, str, str | None]]:
    return {rule_identity(rule, contract) for entry in reach_entries(document)
            if reach_side(entry) == "held" and str(entry.get("contract_unit_id")) == contract
            for rule in entry.get("rules") or [] if isinstance(rule, dict)}


def claim_matches(claim: tuple[str, str, str | None], key: str, surface: str, ref: str | None) -> bool:
    return claim[0] == key and claim[1] == surface and (claim[2] is None or claim[2] == ref)


def claims_rule(claims: set[tuple[str, str, str | None]], key: str, surface: str, ref: str | None) -> bool:
    return any(claim_matches(claim, key, surface, ref) for claim in claims)


def enforces_callable(document: dict[str, Any], contract: str, surface: str, ref: str | None) -> bool:
    refs = [claim[2] for claim in held_claims(document, contract) if claim[1] == surface]
    return ref is None or not refs or None in refs or ref in refs


def has_held_entry(document: dict[str, Any], contract: str) -> bool:
    return any(reach_side(entry) == "held" and str(entry.get("contract_unit_id")) == contract
               for entry in reach_entries(document))


def set_counts(named_set: Any, other_id: Any) -> bool:
    theirs = worknode_set(other_id)
    return theirs not in THROWAWAY_SETS or theirs == named_set


def counts_for(worknode_id: Any, other_id: Any) -> bool:
    theirs = worknode_set(other_id)
    return theirs not in THROWAWAY_SETS or theirs == worknode_set(worknode_id)


def traces_acceptance(document: dict[str, Any], acceptance_id: str) -> bool:
    if any(acceptance_id in (holder.get("source_acceptance_unit_ids") or []) for _, holder in share_holders(document)):
        return True
    return any(share.partition("#")[0] == acceptance_id for share in traced_shares(document))


def holds_whole(document: dict[str, Any], contract: str) -> bool:
    return contract in source_units(document) and any(
        isinstance(row, dict) and row.get("plan_unit_id") == contract and row.get("coverage") == "whole"
        for row in document.get("unit_parts") or [])


def never_built_kind(index: PlanIndex, unit_id: Any) -> str | None:
    if unit_id not in index.units:
        return None
    kind = index.kind(unit_id)
    if kind in NEVER_BUILT_KINDS:
        return NEVER_BUILT_KINDS[kind]
    return "contract only" if kind == "product" and index.context_only(unit_id) else None


def reach_mark(index: PlanIndex, unit_id: str, owner: Any) -> str | None:
    if str(owner or "").startswith("WN-"):
        return f"built by {owner}"
    kind = never_built_kind(index, unit_id)
    if kind:
        return f"never built: {kind}"
    return "buildable: no WorkNode yet" if unit_id in index.units and index.built(unit_id) else None


def marked_unit(index: PlanIndex, unit_id: str, owner: Any) -> str:
    mark = reach_mark(index, unit_id, owner)
    return f"{unit_id} [{mark}]" if mark else unit_id


def reach_key_trouble(key: Any) -> str | None:
    text = str(key)
    if REACH_RULE_KEY.search(text):
        return None
    encoded = ("every other character percent-encoded as %XX with upper-case hex digits, a literal % as %25")
    if text.startswith("schema:"):
        return ("is not schema:Plans/<schema file path>#<JSON pointer>: the path under Plans/ in A-Z a-z 0-9 _ . / ~ : @ "
                "$ -, one raw #, then a pointer of /-led tokens in A-Z a-z 0-9 _ . ~ : @ $ - (a # inside the pointer as "
                f"%23, {encoded})")
    if text.startswith(("failure:", "criterion:")):
        return f"is not failure: or criterion: followed by A-Z a-z 0-9 _ . / ~ : @ $ - (a # as %23, {encoded})"
    return f"is not schema:, failure: or criterion: followed by the key's class ({encoded})"


KEY_UNRESERVED = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_./~:@$-")


def reach_key_spelling(key: Any) -> str | None:
    text = str(key)
    if not REACH_RULE_KEY.search(text):
        return None
    for match in re.finditer(r"%([0-9A-F]{2})", text):
        character = chr(int(match.group(1), 16))
        if character in KEY_UNRESERVED:
            return (f"writes {character!r} as {match.group(0)}; only a character other than a letter, a digit or one of "
                    f"_./~:@$- is written as %XX, so write it as {character!r}")
    prefix, _, rest = text.partition(":")
    parts = rest.split("#", 1) if prefix == "schema" else [rest]
    decoded = [percent_decoded(part) for part in parts]
    if any(part is None for part in decoded):
        return "does not percent-decode to UTF-8 text, so it has no re-encoding to equal"
    if prefix == "schema":
        path, pointer = decoded
        if "" in path.split("/"):
            return (f"has an empty path segment in {path!r}; a schema: key's path under Plans/ has no empty segment (one / "
                    "between names, none at the end)")
        bad = [token for token in pointer.split("/")[1:] if re.search(r"~(?![01])", token)]
        if bad:
            return (f"has the pointer token {bad[0]!r} with a ~ not followed by 0 or 1; a JSON pointer writes ~ as ~0 and / "
                    "as ~1 and uses no other ~")
    again = f"{prefix}:" + "#".join("".join(character if character in KEY_UNRESERVED else "".join(
        f"%{byte:02X}" for byte in character.encode("utf-8")) for character in part) for part in decoded)
    if again != text:
        return (f"does not equal its own re-encoding {again!r} after decoding; a key writes each character other than a "
                "letter, a digit or one of _./~:@$- as %XX of its UTF-8 bytes, and nothing else")
    return None


def reach_form(entry: dict[str, Any]) -> str | None:
    side = reach_side(entry)
    if side == "outside":
        return "outside with base_module" if "base_module" in entry else "outside without base_module"
    return side if side in REACH_SIDES else None


def plan_only(document: dict[str, Any]) -> bool:
    return any(check.get("oracle") == PLAN_TEXT_ORACLE for _, check in worknode_checks(document))


def percent_decoded(text: str) -> str | None:
    try:
        return re.sub(rb"%([0-9A-F]{2})", lambda match: bytes([int(match.group(1), 16)]),
                      text.encode("utf-8")).decode("utf-8")
    except UnicodeDecodeError:
        return None


class SchemaKeys:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.files: dict[str, tuple[Any, str | None]] = {}

    def parsed(self, path: str) -> tuple[Any, str | None]:
        if path not in self.files:
            target = self.root / path
            if not target.is_file():
                self.files[path] = (None, f"names {path}, which is not a file at --root {self.root}")
            else:
                try:
                    self.files[path] = (json.loads(target.read_text(encoding="utf-8")), None)
                except (OSError, UnicodeDecodeError, ValueError) as error:
                    self.files[path] = (None, f"names {path}, which does not parse as JSON ({str(error)[:80]})")
        return self.files[path]

    def trouble(self, key: Any) -> str | None:
        text = str(key)
        if not text.startswith("schema:") or not REACH_RULE_KEY.search(text):
            return None
        written_path, _, written_pointer = text.removeprefix("schema:").partition("#")
        path, pointer = percent_decoded(written_path), percent_decoded(written_pointer)
        if path is None or pointer is None:
            return "does not percent-decode to UTF-8 text"
        if path.split("/")[0] != "Plans" or any(segment in (".", "..") for segment in path.split("/")):
            return f"names {path}, which is not a file under Plans/ without a . or .. segment"
        document, trouble = self.parsed(path)
        if trouble:
            return trouble
        node = document
        for token in (pointer.split("/")[1:] if pointer else []):
            token = token.replace("~1", "/").replace("~0", "~")
            if isinstance(node, dict) and token in node:
                node = node[token]
            elif isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and int(token) < len(node):
                node = node[int(token)]
            else:
                return f"has a pointer {pointer or '(empty)'} that does not resolve in {path} (no {token!r} there)"
        return None


WORKNODE_ID = re.compile(rf"WN-({SET_NAME.pattern})-[0-9]{{3}}")


def worknode_set(worknode_id: Any) -> str | None:
    match = WORKNODE_ID.fullmatch(str(worknode_id))
    return match.group(1) if match else None


class WorkNodeReader:
    def __init__(self, known: dict[str, dict[str, Any]], graph: "WorkGraph | None",
                 paths: dict[str, Path] | None = None) -> None:
        self.known = known
        self.graph = graph
        self.paths = paths or {}
        self.skeletons: set[str] = set()
        self.missing: set[str] = set()

    def read(self, worknode_id: str) -> dict[str, Any] | None:
        if worknode_id in self.known:
            return self.known[worknode_id]
        document = self.graph.document(worknode_id) if self.graph is not None else None
        if document is None:
            self.missing.add(worknode_id)
            return None
        self.skeletons.add(worknode_id)
        return document

    def units(self, worknode_id: str) -> list[str]:
        if worknode_id in self.known:
            return source_units(self.known[worknode_id])
        document = self.graph.document(worknode_id) if self.graph is not None else None
        if document is not None:
            self.skeletons.add(worknode_id)
            return source_units(document)
        return self.graph.units_of(worknode_id) if self.graph is not None else []

    def source(self, worknode_id: str) -> dict[str, Any] | None:
        if worknode_id in self.known:
            path = self.paths.get(worknode_id)
            return {"worknode_id": worknode_id, "path": str(path) if path else None,
                    "sha256": sha256_file(path) if path is not None and path.is_file() else None, "read_as": "file"}
        path = self.graph.skeleton_path(worknode_id) if self.graph is not None else None
        if path is None:
            return None
        return {"worknode_id": worknode_id, "path": str(path), "sha256": sha256_file(path), "read_as": "skeleton"}


def set_documents(worknode: dict[str, Any], known: dict[str, dict[str, Any]],
                  graph: "WorkGraph | None") -> tuple[dict[str, dict[str, Any]], list[str]]:
    own = worknode.get("worknode_id")
    wanted = worknode.get("set") or worknode_set(own)
    documents = {other_id: document for other_id, document in known.items()
                 if (document.get("set") or worknode_set(other_id)) == wanted}
    unread = []
    for node_id in (graph.nodes if graph is not None else {}):
        if node_id in documents or node_id == own or worknode_set(node_id) != wanted:
            continue
        document = graph.document(node_id)
        if document is None:
            unread.append(node_id)
            document = {"worknode_id": node_id, "request": {"source_plan_unit_ids": graph.units_of(node_id)}}
        documents[node_id] = document
    documents[str(own)] = worknode
    return documents, sorted(unread)


class ReachWalks:
    def __init__(self, index: PlanIndex) -> None:
        self.index = index
        self.walks: dict[tuple[str, ...], list[str]] = {}
        self.reached: dict[tuple[tuple[str, tuple[str, ...]], ...], dict[str, set[str]]] = {}

    def walk(self, group: tuple[str, ...]) -> list[str]:
        if group not in self.walks:
            self.walks[group] = reached_contract_ids(self.index, list(group))
        return self.walks[group]

    def reached_from(self, documents: dict[str, dict[str, Any]]) -> dict[str, set[str]]:
        key = tuple(sorted((str(other_id), tuple(source_units(document))) for other_id, document in documents.items()))
        if key not in self.reached:
            found: dict[str, set[str]] = collections.defaultdict(set)
            for _, units in key:
                for unit_id in units:
                    if unit_id in self.index.units:
                        for reached in self.walk((unit_id,)):
                            found[reached].add(unit_id)
            self.reached[key] = found
        return self.reached[key]

    def reached_by(self, document: dict[str, Any]) -> list[str]:
        return self.walk(tuple(unit_id for unit_id in source_units(document) if unit_id in self.index.units))


def grouped_entries(worknode: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for entry in reach_entries(worknode):
        grouped[str(entry.get("contract_unit_id"))].append(entry)
    return grouped


def entry_form_problems(contract: str, entries: list[dict[str, Any]]) -> list[str]:
    if len(entries) < 2:
        return []
    forms = collections.Counter(reach_form(entry) for entry in entries)
    problems = []
    if forms["not_reached"]:
        problems.append(f"reaches {contract}: a not_reached entry beside {len(entries) - 1} other "
                        f"{'entry' if len(entries) == 2 else 'entries'} for the contract; a not_reached entry stands alone")
    for form, named in (("held", "held entries"), ("outside without base_module", "outside entries without base_module"),
                        ("outside with base_module", "outside entries with base_module")):
        if forms[form] > 1:
            problems.append(f"reaches {contract}: {forms[form]} {named}; for one contract a WorkNode writes at most one "
                            "entry of each form: a held entry, an outside entry without base_module and an outside entry "
                            "with base_module")
    counts = collections.Counter(identity for entry in entries for identity in dict.fromkeys(
        rule_identity(rule, contract) for rule in entry.get("rules") or [] if isinstance(rule, dict)))
    problems.extend(f"reaches {contract} {rule_named(key, surface, contract, ref)}: in {count} entries for the contract; a "
                    "rule and surface are in at most one of them (with its surface_ref, when it names one)"
                    for (key, surface, ref), count in sorted(counts.items(), key=str) if count > 1)
    return problems


def check_carriers(worknode: dict[str, Any]) -> list[tuple[str, str]]:
    rows = []
    for item in worknode.get("acceptance_items") or []:
        if not isinstance(item, dict):
            continue
        if isinstance(item.get("check"), dict):
            rows.append((f"{item.get('item_id')}'s check", str(item["check"].get("check_id"))))
        rows += [(f"{item.get('item_id')}'s packed_checks[{position}]", str(check.get("check_id")))
                 for position, check in enumerate(item.get("packed_checks") or [], 1) if isinstance(check, dict)]
    rows += [(f"journey {journey.get('journey_id')}'s check", str(journey["check"].get("check_id")))
             for journey in journeys_of(worknode) if isinstance(journey.get("check"), dict)]
    return rows


def duplicate_check_problems(worknode: dict[str, Any]) -> list[str]:
    carriers: dict[str, list[str]] = collections.defaultdict(list)
    for carrier, check_id in check_carriers(worknode):
        carriers[check_id].append(carrier)
    return [f"check id {check_id} is carried by {' and '.join(named)}; every check id is distinct within a WorkNode, "
            "across items, packed entries and owned journeys, so each check has its own test, broken copy and receipt"
            for check_id, named in carriers.items() if len(named) > 1]


def packed_check_problems(worknode: dict[str, Any]) -> list[str]:
    outside = outside_check_ids(worknode)
    problems = []
    for item in worknode.get("acceptance_items") or []:
        if not isinstance(item, dict) or "packed_checks" not in item:
            continue
        own = str((item.get("check") or {}).get("check_id"))
        if own not in outside:
            problems.append(f"acceptance item {item.get('item_id')}: packed_checks on an item whose check {own} no outside "
                            "rule lists; packed_checks are allowed only on an outside item that packs groups, its check "
                            "carrying the first group and each packed check another, each with its own check id, oracle, "
                            "level, speed budget, rows and receipt")
            continue
        stray = [str(check.get("check_id")) for check in item.get("packed_checks") or []
                 if isinstance(check, dict) and str(check.get("check_id")) not in outside]
        if stray:
            problems.append(f"acceptance item {item.get('item_id')}: packed {'check' if len(stray) == 1 else 'checks'} "
                            f"{', '.join(stray)} no outside rule lists; each packed check carries a group of this "
                            "WorkNode's outside rules")
    return problems


def reaches_form_problems(worknode: dict[str, Any], index: PlanIndex,
                          documents: dict[str, dict[str, Any]] | None = None,
                          keys: SchemaKeys | None = None) -> list[str]:
    own = worknode.get("worknode_id")
    packed = duplicate_check_problems(worknode) + packed_check_problems(worknode)
    if plan_only(worknode):
        return packed + [f"reaches {entry.get('contract_unit_id')}: an entry on a plan-only WorkNode (it holds a plan_text "
                         "check); a plan-only WorkNode builds no code, enforces no rule and writes no reaches entry"
                         for entry in reach_entries(worknode)]
    sources = set(worknode["request"]["source_plan_unit_ids"])
    checks = {str(check.get("check_id")): check for _, check in worknode_checks(worknode)}
    problems = list(packed)
    for contract, entries in grouped_entries(worknode).items():
        problems.extend(entry_form_problems(contract, entries))
    for entry in reach_entries(worknode):
        contract = entry.get("contract_unit_id")
        side = reach_side(entry)
        foreign = [unit_id for unit_id in entry.get("via") or [] if unit_id not in sources]
        if foreign:
            problems.append(f"reaches {contract}: via names {', '.join(map(str, foreign))}, not a source unit of this "
                            "WorkNode")
        if side not in REACH_SIDES:
            problems.append(f"reaches {contract}: the entry has neither side held, side outside nor not_reached")
            continue
        if "base_module" in entry and side != "outside":
            problems.append(f"reaches {contract}: base_module on a {side} entry; only an outside entry names the base "
                            "module that enforces its contract")
        rules = [rule for rule in entry.get("rules") or [] if isinstance(rule, dict)]
        contract_held = contract in sources or never_built_kind(index, contract) is not None
        if side == "held" and not contract_held and not any(rule.get("surface") for rule in rules):
            problems.append(f"reaches {contract}: a held entry, but {contract} is neither a source unit of this "
                            "WorkNode nor a never-built unit (a contract-only unit, a compatibility disposition or a "
                            "governance-document unit); a WorkNode holds a unit it builds, or the rules of a "
                            "never-built unit its code enforces")
        elif side == "held":
            stray = [rule for rule in rules if (rule_surface(rule, contract) == str(contract) and not contract_held) or (
                rule_surface(rule, contract) != str(contract) and rule_surface(rule, contract) not in sources
                and never_built_kind(index, rule_surface(rule, contract)) is None)]
            if stray and not contract_held:
                problems.append(f"reaches {contract}: a held entry whose "
                                + ", ".join(rule_named(rule.get("rule"), rule_surface(rule, contract), contract)
                                            for rule in stray)
                                + f" {'is' if len(stray) == 1 else 'are'} on no source unit of this WorkNode, and "
                                f"{contract} is neither a source unit nor a never-built unit; a held rule names as its "
                                "surface a source unit this WorkNode builds, or sits in the entry of a contract it builds "
                                "or a never-built unit its code enforces")
            elif stray:
                problems.append(f"reaches {contract}: a held entry whose "
                                + ", ".join(rule_named(rule.get("rule"), rule_surface(rule, contract), contract)
                                            for rule in stray)
                                + f" {'names a surface that is' if len(stray) == 1 else 'name surfaces that are'} neither "
                                "a source unit of this WorkNode nor a never-built unit; whatever the contract unit, a held "
                                "rule's surface is a source unit this WorkNode builds or a never-built unit its code "
                                "enforces, never a unit another WorkNode builds")
        if side == "not_reached":
            continue
        pairs = [rule_identity(rule, contract) for rule in rules]
        doubled = sorted({pair for pair in pairs if pairs.count(pair) > 1}, key=str)
        if doubled:
            problems.append(f"reaches {contract}: rule keys "
                            + ", ".join(rule_named(key, surface, contract, ref).removeprefix("rule ")
                                        for key, surface, ref in doubled) + " appear more than once")
        for rule in rules:
            key = rule.get("rule")
            surface = rule_surface(rule, contract)
            named = rule_named(key, surface, contract, rule_ref(rule))
            trouble = reach_key_trouble(key) or reach_key_spelling(key) or (keys.trouble(key) if keys is not None
                                                                           else None)
            if trouble:
                problems.append(f"reaches {contract}: rule key {key!r} {trouble}")
            if rule.get("surface") and rule["surface"] not in index.units:
                problems.append(f"reaches {contract} rule {key}: surface {rule['surface']} is not a plan unit at --root "
                                f"{index.root}; a surface names the plan unit that declares where the rule is tested")
            ref = rule_ref(rule)
            if ref and surface in index.units and ref not in index.text(surface):
                problems.append(f"reaches {contract} {named}: surface_ref {ref!r} does not occur verbatim in surface "
                                f"{surface}'s text at --root {index.root}; a surface_ref quotes the callable surface (an "
                                "interface name, route, command or step) exactly as the surface unit declares it")
            disposition = rule.get("disposition") or "tests"
            if disposition in EVIDENCED_DISPOSITIONS and not rule.get("evidence"):
                problems.append(f"reaches {contract} {named}: disposition {disposition} without evidence; human_only, "
                                "shadowed and named_gap each name their evidence (a managing decision record id, "
                                "Plans/<file>#<anchor>, or a code path at the base commit)")
            if unchecked_rule(rule) and disposition == "shadowed":
                problems.append(f"reaches {contract} {named}: a shadowed rule with no check_ids and no test_gaps; evidence "
                                "alone never stands for a shadowed outcome, which binds its reachable cases (check_ids) or "
                                "records each real missing test (test_gaps); an evidence-only entry is allowed for "
                                "named_gap, human_only and excused tests only")
            elif unchecked_rule(rule):
                problems.append(f"reaches {contract} {named}: no check_ids and no test_gaps, and no evidence; check_ids may "
                                "be empty only when test_gaps lists each missing required test, or when evidence records "
                                "that no required runnable case exists on that surface")
            for check_id in rule.get("check_ids") or []:
                check = checks.get(str(check_id))
                if check is None:
                    problems.append(f"reaches {contract} rule {key}: check {check_id} is not a check of this WorkNode (an "
                                    "item's, or a journey's it owns)")
                elif check.get("reuses_test_id"):
                    problems.append(f"reaches {contract} rule {key}: check {check_id} reuses a test; a check of a reached "
                                    "rule calls the enforcer's surface directly and never reuses its tests")
                elif side == "outside" and check.get("loop_kind") != "stays":
                    problems.append(f"reaches {contract} rule {key}: check {check_id} is a {check.get('loop_kind')} "
                                    "check; an outside rule's checks are stays checks that pass on the enforcers' landed "
                                    "builds")
    if documents is None:
        return problems
    named_set = worknode.get("set") or worknode_set(own)
    for entry in reach_entries(worknode):
        contract = str(entry.get("contract_unit_id"))
        side = reach_side(entry)
        rules = [rule for rule in entry.get("rules") or [] if isinstance(rule, dict)]
        if side == "outside":
            on: dict[str, list[tuple[str, str | None]]] = {}
            for rule in rules:
                on.setdefault(rule_surface(rule, contract), []).append((str(rule.get("rule")), rule_ref(rule)))
            for surface, callables in (on or {contract: []}).items():
                whole = sorted(other for other, document in documents.items() if holds_whole(document, surface))
                enforced = [(key, ref) for key, ref in callables
                            if any(enforces_callable(documents[other], contract, surface, ref) for other in whole)]
                if not whole or (callables and not enforced):
                    continue
                if callables:
                    whole = [other for other in whole
                             if any(enforces_callable(documents[other], contract, surface, ref) for _, ref in enforced)]
                keys_on = [key for key, _ in enforced]
                told = [rule_named(key, surface, contract, ref) for key, ref in enforced if ref]
                holder = f"{', '.join(whole)} of set {named_set} {'holds' if len(whole) == 1 else 'hold'}"
                if surface == contract:
                    problems.append(f"reaches {contract}: an outside entry, but {holder} it whole as a source unit "
                                    "(unit_parts whole)" + (f" and enforces {'; '.join(told)}" if told else "")
                                    + "; a contract a WorkNode of the set builds whole binds to that "
                                    "WorkNode, and the set's other WorkNodes list no entry for it")
                else:
                    problems.append(f"reaches {contract} rule {', '.join(keys_on)} on surface {surface}: an outside rule, "
                                    f"but {holder} {surface} whole as a source unit (unit_parts whole)"
                                    + (f" and enforces {'; '.join(told)}" if told else "")
                                    + "; a surface a WorkNode of the set builds whole binds to that WorkNode, and the "
                                    "set's other WorkNodes list no entry for a rule on it")
        if side != "held":
            continue
        for rule in rules:
            key, surface, ref = rule_identity(rule, contract)
            others = sorted(other for other, document in documents.items()
                            if other != own and any(claim[0] == key and claim[1] == surface and (
                                claim[2] is None or ref is None or claim[2] == ref)
                                for claim in held_claims(document, contract)))
            if others:
                problems.append(f"reaches {contract} {rule_named(key, surface, contract, ref)}: held by both {own} and "
                                f"{', '.join(others)} of set {named_set}; a rule several WorkNodes of the set enforce "
                                "binds to the journey PNC-038's designation gives, and the journey's owner lists it")
    return problems


def test_gap_problems(worknode: dict[str, Any]) -> list[str]:
    records = {str(record.get("decision_id")) for record in worknode.get("decision_records") or []
               if isinstance(record, dict)}
    problems = []
    for entry in reach_entries(worknode):
        contract = entry.get("contract_unit_id")
        for rule in entry.get("rules") or []:
            if not isinstance(rule, dict):
                continue
            for gap in rule.get("test_gaps") or []:
                if not isinstance(gap, dict):
                    continue
                decision = gap.get("decision_id")
                if decision is not None and str(decision) in records:
                    continue
                routed = ("has decision_id null" if decision is None
                          else f"names decision {decision}, which is not in decision_records")
                problems.append(f"reaches {contract} "
                                f"{rule_named(rule.get('rule'), rule_surface(rule, contract), contract, rule_ref(rule))}: "
                                f"test gap {gap.get('case')!r} ({gap.get('reason')}) {routed}; the managing step routes "
                                "each test gap before the gate with a managing decision record (to the test-harness "
                                "repair route, to a WorkNode that brings the missing route, or to a successor plan) and "
                                "lists it in decision_records")
    return problems


def reaches_listed_problems(worknode: dict[str, Any], index: PlanIndex, walks: ReachWalks,
                            documents: dict[str, dict[str, Any]], coverage: dict[str, str] | None = None) -> list[str]:
    if plan_only(worknode):
        return []
    own = worknode.get("worknode_id")
    named_set = worknode.get("set") or worknode_set(own)
    owners = coverage or {}
    listed = {entry.get("contract_unit_id") for entry in reach_entries(worknode)}
    sources = [unit_id for unit_id in worknode["request"]["source_plan_unit_ids"] if unit_id in index.units]
    problems = []
    outside = [unit_id for unit_id in walks.walk(tuple(sources)) if unit_id not in listed
               and not any(enforces(document, unit_id) for document in documents.values())]
    if outside:
        problems.append(f"reaches has no entry for {len(outside)} outside contracts the context packet gives as reached "
                        f"through owner and consumer references (section 6, item 3) that no WorkNode of set {named_set} "
                        f"holds as a source unit or claims with a held entry: "
                        + ", ".join(marked_unit(index, unit_id, owners.get(unit_id)) for unit_id in outside))
    reached_from = walks.reached_from(documents)
    held = [(unit_id, sorted(reached_from[unit_id] - {unit_id}, key=index.order.__getitem__)) for unit_id in sources
            if unit_id not in listed and reached_from.get(unit_id, set()) - {unit_id}]
    if held:
        problems.append(f"reaches has no entry for {len(held)} held source units that the same walk reaches from another "
                        f"source unit of set {named_set} (a held entry, or not_reached): "
                        + ", ".join(f"{marked_unit(index, unit_id, own)} (from {', '.join(origins)})"
                                    for unit_id, origins in held))
    return problems


def unclaimed_notes(index: PlanIndex, walks: ReachWalks, checked: dict[str, dict[str, Any]],
                    sets: dict[str, dict[str, dict[str, Any]]], graph: "WorkGraph | None",
                    known: dict[str, dict[str, Any]]) -> list[str]:
    graph_ids = [worknode_id for worknode_id, document in known.items()
                 if graph is not None and worknode_id in graph.nodes and not plan_only(document)]
    settle = ("; the managing step names its claimant, whose held entry is added by a redraft, or records in a managing "
              "decision record the later set's WorkNode that will claim it")
    notes = []
    for named_set, documents in sorted(sets.items(), key=lambda item: str(item[0])):
        coding = {other: document for other, document in documents.items() if not plan_only(document)}
        claimers = [known[worknode_id] for worknode_id in graph_ids if set_counts(named_set, worknode_id)] + [
            document for other, document in coding.items() if set_counts(named_set, other)]
        reached = {unit_id for worknode_id, document in checked.items()
                   if (document.get("set") or worknode_set(worknode_id)) == named_set and not plan_only(document)
                   for unit_id in walks.reached_by(document)}
        for unit_id in sorted(reached, key=index.order.__getitem__):
            kind = never_built_kind(index, unit_id)
            live = live_requirements(index, unit_id) if kind else []
            if not live:
                continue
            reachers = ", ".join(sorted(other for other, document in coding.items()
                                        if unit_id in walks.reached_by(document)))
            carried = ""
            if kind == "contract only" and graph is None:
                carried = f"; no --workgraph receipt is given, so its context_only.{unit_id}.carried_by is not read"
            elif kind == "contract only":
                entry = graph.context_only.get(unit_id)
                carried = (f"; the WorkGraph receipt's context_only.{unit_id}.carried_by: "
                           f"{', '.join(entry.get('carried_by') or []) or 'none'}" if isinstance(entry, dict)
                           else f"; no WorkGraph receipt has a context_only entry for {unit_id}")
            if not any(unit_id in held_contracts(document) for document in claimers):
                notes.append(f"reaches-listed: never-built unit {unit_id} [never built: {kind}] has {len(live)} live "
                             f"criteria, and no held entry in set {named_set} or the WorkGraph claims it; reached by "
                             f"{reachers}{carried}{settle}")
                continue
            held = {claim for document in claimers for claim in held_claims(document, unit_id)}
            listing: dict[str, list[str]] = collections.defaultdict(list)
            for other, document in sorted(coding.items()):
                for entry in reach_entries(document):
                    if reach_side(entry) == "outside" and str(entry.get("contract_unit_id")) == unit_id:
                        for rule in entry.get("rules") or []:
                            if isinstance(rule, dict) and not claims_rule(held, *rule_identity(rule, unit_id)):
                                key, surface, ref = rule_identity(rule, unit_id)
                                listing[rule_named(key, surface, unit_id, ref).removeprefix("rule ")].append(str(other))
            notes.extend(f"reaches-listed: never-built unit {unit_id} [never built: {kind}] rule {key}, listed by the "
                         f"outside {'entry' if len(set(owners)) == 1 else 'entries'} of {', '.join(sorted(set(owners)))}, "
                         f"is in no held entry in set {named_set} or the WorkGraph, though held entries claim other rules "
                         f"of it; reached by {reachers}{carried}{settle}" for key, owners in sorted(listing.items()))
    return notes


def context_for(index: PlanIndex, group: list[str], consumer_cap: int,
                owner_rules_budget: int = OWNER_RULES_BUDGET) -> dict[str, Any]:
    inside = set(group)
    found = context_units(index, group)
    binding, named, consumers, live = found["binding"], found["named"], found["consumers"], found["live"]
    decisions, plan_wide = found["decisions"], found["plan_wide"]
    owner_contracts, depends = found["owner_contracts"], found["depends"]
    shown = inside | set(depends) | set(owner_contracts)
    whole = list(binding["passages"])
    held: dict[str, set[int]] = collections.defaultdict(set)
    for item in whole:
        held[item["doc"]] |= binding_lines(item)
    chosen, displaced = index.owner_rules.select(group, shown, owner_rules_budget, held)
    owner_rules = [passage["ref"] for passage in chosen]
    return {
        "source_unit_ids": list(group),
        "depends_outside_ids": depends,
        "owner_contract_ids": owner_contracts,
        "consumer_ids": live(consumers)[:consumer_cap],
        "plan_wide_rule_ids": plan_wide + owner_rules,
        "decision_log_ids": decisions,
        "screen": None,
        "binding": {"refs": binding["refs"], "passages": whole,
                    "cut_rules": [passage["ref"] for passage in displaced],
                    "named": sorted(named & set(depends + owner_contracts + plan_wide + decisions), key=index.order.__getitem__),
                    "budget": owner_rules_budget},
    }


RENDERED_UNIT = re.compile(r"^### ([A-Z0-9]+-[0-9]+[a-z]?) \(([^\n]*)$", re.M)


def rendered_unit_ids(text: str) -> set[str]:
    return {match.group(1) for match in RENDERED_UNIT.finditer(text) if "[heading only" not in match.group(2)}


def live_requirements(index: "PlanIndex", unit_id: str) -> list[str]:
    return [record["criterion"] for record in index.real_acceptance(unit_id)]


def carries_unit(text: str, unit_id: str, criteria: list[str]) -> bool:
    if unit_id in rendered_unit_ids(text) and all(f"- {criterion}" in text for criterion in criteria):
        return True
    if CONVERTED_HEADING not in text:
        return False
    held = strip_converted_labels(text)
    return unit_id in rendered_unit_ids(held) and all(f"- {criterion}" in held for criterion in criteria)


def criterion_line(index: "PlanIndex", unit_id: str, criterion: str) -> int | None:
    unit = index.units[unit_id]
    lines = index.references.doc_lines(unit["owner_doc"])
    start = unit["source_location"].get("heading_line") or unit["source_location"]["line"]
    probe = " ".join(criterion.split())[:48]
    for number in range(max(start, 1), len(lines) + 1):
        if probe and probe in " ".join(lines[number - 1].split()):
            return number
    return None


def uncovered_entry(index: "PlanIndex", unit_id: str, entry: dict[str, Any]) -> dict[str, Any]:
    doc = index.units[unit_id]["owner_doc"]
    related = entry["related_build_units_outside_scope"]
    return {
        "unit_id": unit_id,
        "live_requirements": [{"criterion": criterion, "doc": doc, "line": criterion_line(index, unit_id, criterion)}
                              for criterion in entry["live_requirements"]],
        "ways_out": [
            "add a carrier unit to the scope, so its WorkNode renders this unit's live passage"
            + (f" (related build units outside the selection: {', '.join(related)})" if related else ""),
            "or pass the carrier's WorkNode file with --worknodes, its context packet beside it holding this unit's live "
            "passage; the receipt pins it by content_sha256"],
    }


def converted_refused_lines(receipt: dict[str, Any]) -> list[str]:
    return [f"converted refused: {entry['worknode_id']} ({', '.join(entry['unit_ids'])}): {'; '.join(entry['reasons'])}"
            for entry in receipt.get("converted_refused", [])]


def dangling_lines(receipt: dict[str, Any]) -> list[str]:
    return [f"dangling leftover: {entry['worknode_id']} ({entry['file']}) leaves {entry['acceptance_unit_id']} over to "
            f"{entry['names']}, which this regroup moved, and {entry['why']}" for entry in receipt.get("leftover_unresolved", [])]


def uncovered_lines(receipt: dict[str, Any]) -> list[str]:
    lines = []
    for entry in receipt.get("uncovered_detail", []):
        where = ", ".join(f"{item['doc']}:L{item['line']}" if item["line"] else item["doc"]
                          for item in entry["live_requirements"])
        lines.append(f"uncovered: {entry['unit_id']} has live requirements ({where}) that no WorkNode's context carries; "
                     + "; ".join(entry["ways_out"]))
    return lines


def context_open_gap(binding: dict[str, Any]) -> tuple[str | None, str | None]:
    heading_only = [ref for ref in binding["refs"] if ref["status"] == "heading_only"]
    missing = [ref for ref in binding["refs"] if ref["status"] == "missing"]
    parts = []
    counted = lambda refs: f"{len(refs)} binding reference{'s resolve' if len(refs) > 1 else ' resolves'}"
    if heading_only:
        parts.append(f"{counted(heading_only)} only to a heading: " + "; ".join(binding_ref_name(ref) for ref in heading_only))
    if missing:
        parts.append(f"{counted(missing)} to nothing: " + "; ".join(binding_ref_name(ref) for ref in missing))
    if not parts:
        return None, None
    flagged = heading_only + missing
    unit = flagged[0]["named_by"][0]
    return "Context incomplete: owner text the source units bind to is not in this packet. " + ". ".join(parts) + ".", unit


def context_budget_note(binding: dict[str, Any], truncated: list[str], prose_cut: list[str] = (),
                        preceding_cut: list[str] = ()) -> str | None:
    parts = []
    if truncated:
        parts.append(f"{len(truncated)} context unit{'s' if len(truncated) > 1 else ''} shown by heading only: "
                     + ", ".join(truncated))
    if prose_cut:
        parts.append(f"{len(prose_cut)} context unit{'s' if len(prose_cut) > 1 else ''} shown without the text after "
                     "their YAML block: " + ", ".join(prose_cut))
    if preceding_cut:
        parts.append(f"{len(preceding_cut)} context unit{'s' if len(preceding_cut) > 1 else ''} shown without the "
                     "section text before their heading: " + ", ".join(preceding_cut))
    if binding["cut_rules"]:
        parts.append(f"{len(binding['cut_rules'])} owner-rule passage{'s' if len(binding['cut_rules']) > 1 else ''} picked by "
                     f"shared terms and left out by the {binding['budget']:,}-character plan-wide rules budget, shared fairly "
                     "across the source owners: " + ", ".join(binding["cut_rules"]))
    if not parts:
        return None
    return "Context budget, for information only: " + "; ".join(parts) + "."


def lineage_open_gap(index: PlanIndex, unit_id: str, shown: dict[str, set[int]]) -> str | None:
    parts = [f"{span['doc']}:L{span['start']}-L{span['end']} ({span['title']}: its source lineage)"
             for span in index.references.lineage_spans(unit_id) if not set(span["body"]) <= shown.get(span["doc"], set())]
    prose = index.references.unit_prose(unit_id)[1]
    parts += [f"{doc}:L{start}" + (f"-L{end}" if end > start else "") + f" ({LINEAGE_CUT_REASONS[reason]} in its own section)"
              for doc, start, end, reason in prose if reason != "marked"]
    marked = [f"{doc}:L{start}" + (f"-L{end}" if end > start else "") for doc, start, end, reason in prose if reason == "marked"]
    body = [number for number, _ in index.references.body_history(unit_id)]
    marked += [f"{index.units[unit_id]['source_location']['path']}:L{start}" + (f"-L{end}" if end > start else "")
               for start, end in line_spans(body)]
    if not parts and not marked:
        return None
    lost = (f"{unit_id} lost text that this packet leaves out as lineage or retired: " + "; ".join(parts) + ". ") if parts else ""
    held = (f"{unit_id} has text marked in place as history, with nothing cut: " + "; ".join(marked) + ". ") if marked else ""
    return f"Lineage {'cut' if parts else 'mark'}: {lost}{held}{LINEAGE_QUESTION}"


def creative_prefill(index: PlanIndex, group: list[str], kind: str) -> str:
    return "creative" if kind == "screen" or any(index.units[unit_id]["gui_related"] for unit_id in group) else "none"


def context_size_flag(text: str, named_sizes: list[tuple[str, int]], limit: int) -> str | None:
    if len(text) <= limit:
        return None
    largest = sorted(named_sizes, key=lambda entry: -entry[1])
    shown = largest[:SIZE_FLAG_RANGES]
    more = f"; and {len(largest) - len(shown)} smaller" if len(largest) > len(shown) else ""
    return (f"Context packet is {len(text):,} characters, over the {limit:,}-character size flag; the named owner text "
            "stays whole, and the managing AI splits this WorkNode (FORMAT section 1's cap). Largest named sources: "
            + ("; ".join(f"{name} ({size:,} characters)" for name, size in shown) or "none") + more + ".")


def risky(index: PlanIndex, group: list[str]) -> bool:
    return any(RISKY_TEXT.search(index.text(unit_id)) for unit_id in group)


def max_tier(index: PlanIndex, group: list[str]) -> str:
    best = max((index.units[unit_id]["reasoning_tier"] for unit_id in group), key=lambda tier: TIER_RANK.get(tier, 1))
    return {"medium": "standard"}.get(best, best) if best in TIER_RANK else "standard"


def built_acceptance(index: PlanIndex, group: list[str], left: set[str]) -> list[dict[str, Any]]:
    return [record for unit_id in group for record in index.real_acceptance(unit_id)
            if record["acceptance_unit_id"] not in left]


def gui_classified(index: PlanIndex, group: list[str], left: set[str]) -> bool:
    classified = [record for unit_id in group for record in index.acceptance[unit_id]
                  if record["acceptance_unit_id"] not in left and not historical_label(record["criterion"])]
    return any(record.get("gui_related", False) for record in classified) or any(
        index.units[unit_id]["gui_related"] and not index.acceptance[unit_id] for unit_id in group)


def skeleton_commands(index: PlanIndex, group: list[str], check_only: bool) -> list[str]:
    if not check_only:
        return []
    return list(dict.fromkeys(command for unit_id in group if unit_id in index.units
                              for command in index.checker_commands(unit_id)[1]))


def skeleton_test_binding(kind: str, commands: list[str]) -> dict[str, Any]:
    return {
        "required_capability_refs": [],
        "required_harnesses": ["slint_headless_screenshot"] if kind == "screen" else [],
        "generated_test_ids": [],
        "completion_commands": list(commands),
        "browser_session_required": False,
        "emulator_required": False,
        "visual_evidence_required": kind == "screen",
        "expected_artifacts": [],
        "flake_policy": "no_flake_allowed",
        "test_gap_policy": "block_completion",
        "manual_only_acceptance_not_allowed": True,
        "reused_test_ids": [],
    }


def owned_checks(worknode: dict[str, Any]) -> list[dict[str, Any]]:
    return [check for _, check in worknode_checks(worknode)
            if isinstance(check, dict) and check.get("oracle") != PLAN_TEXT_ORACLE]


def round7_test_binding(worknode: dict[str, Any], index: PlanIndex) -> dict[str, Any]:
    request = worknode["request"]
    kind = worknode.get("kind", "")
    checks = owned_checks(worknode)
    commands = skeleton_commands(index, list(request.get("source_plan_unit_ids") or []),
                                 request.get("work_type") == "testing")
    binding = skeleton_test_binding(kind, [])
    binding["generated_test_ids"] = [str(check.get("check_id")) for check in checks]
    binding["completion_commands"] = list(dict.fromkeys(
        [str(check["completion_command"]) for check in checks if check.get("completion_command")] + commands))
    binding["expected_artifacts"] = list(dict.fromkeys(
        str(check["required_artifact"]) for check in checks
        if check.get("required_artifact") and str(check["required_artifact"]).strip().lower() != "none"))
    binding["visual_evidence_required"] = kind == "screen" or any(
        check.get("level") == "visual" or check.get("oracle") == "screenshot" for check in checks)
    return binding


VISUAL_ORACLES = ("screenshot", "visual")


def visual_artifact_problems(worknode: dict[str, Any], index: PlanIndex) -> list[str]:
    expected = set(render_test_binding(worknode, index)["expected_artifacts"])
    problems = []
    for owner, check in worknode_checks(worknode):
        if not isinstance(check, dict) or (check.get("level") != "visual" and check.get("oracle") not in VISUAL_ORACLES):
            continue
        why = (f"level {check.get('level')}" if check.get("level") == "visual" else f"oracle {check.get('oracle')}")
        artifact = check.get("required_artifact")
        if not isinstance(artifact, str) or not artifact.strip() or artifact.strip().lower() == "none":
            problems.append(f"{owner} check {check.get('check_id')} ({why}) has required_artifact {artifact!r}; a visual "
                            "or screenshot check names the artifact its passing receipt keeps (not empty, not none), "
                            "and the rendered binding lists it in expected_artifacts")
        elif artifact not in expected:
            problems.append(f"{owner} check {check.get('check_id')} ({why}): required_artifact {artifact!r} is not in the "
                            "rendered binding's expected_artifacts")
    return problems


def harness_rows(kind: str, checks: list[dict[str, Any]]) -> list[tuple[tuple[str, ...], str, tuple[str, ...], str | None]]:
    oracles = {str(check.get("oracle")) for check in checks}
    return [row for row in HARNESS_TABLE if oracles & set(row[0]) or (kind == "screen" and row[1] == SCREENSHOT_HARNESS)]


def render_test_binding(worknode: dict[str, Any], index: PlanIndex) -> dict[str, Any]:
    kind = worknode.get("kind", "")
    checks = owned_checks(worknode)
    binding = round7_test_binding(worknode, index)
    binding["generated_test_ids"] = [str(check.get("check_id")) for check in checks if not check.get("reuses_test_id")]
    binding["reused_test_ids"] = list(dict.fromkeys(str(check["reuses_test_id"]) for check in checks
                                                    if check.get("reuses_test_id")))
    rows = harness_rows(kind, checks)
    flags = {row[3] for row in rows if row[3]}
    binding["required_harnesses"] = [row[1] for row in rows]
    binding["required_capability_refs"] = list(dict.fromkeys(capability for row in rows for capability in row[2]))
    binding["browser_session_required"] = "browser_session_required" in flags
    binding["emulator_required"] = "emulator_required" in flags
    binding["visual_evidence_required"] = (kind == "screen" or "visual_evidence_required" in flags
                                           or any(check.get("level") == "visual" for check in checks))
    return binding


def binding_problems(worknode: dict[str, Any], fresh: dict[str, Any], handing: bool,
                     stale: dict[str, Any] | None = None) -> tuple[list[str], list[str]]:
    tag = worknode.get("worknode_id", "?")
    saved = worknode["request"].get("test_binding")
    if not isinstance(saved, dict):
        if handing:
            return [f"{tag}: saved request test_binding is missing; the hand-off runs refuse a WorkNode without it, and "
                    "recompile renders it from the checks"], []
        return [], [f"{tag}: saved request test_binding is missing; recompile renders it from the checks, and this check "
                    "validates the request with it rendered"]
    if not saved.get("generated_test_ids") and fresh["generated_test_ids"]:
        if handing:
            return [f"{tag}: saved request test_binding has no generated_test_ids while the WorkNode has checks; the "
                    "hand-off runs refuse it, and recompile renders the test binding from the checks"], []
        return [], [f"{tag}: saved request test_binding has no generated_test_ids while the WorkNode has checks; recompile "
                    "renders the test binding from the checks, and this check validates the request with it rendered"]
    if saved != fresh:
        fields = sorted(key for key in set(saved) | set(fresh) if saved.get(key) != fresh.get(key))
        if stale is not None and saved == stale:
            text = (f"{tag}: saved request test_binding is the 0.10.0 render, stale against 0.11.0's ({', '.join(fields)}): "
                    "0.11.0 renders the harnesses, capability refs and evidence flags from the checks' oracles and lists "
                    "reused tests apart; recompile renders it again")
            return ([f"{text}, and the hand-off runs refuse it stale"], []) if handing else ([], [text])
        text = (f"{tag}: saved request test_binding differs from the test binding as this compiler renders it from the "
                f"checks ({', '.join(fields)}); the managing step's recompile renders it again")
        return [text], []
    return [], []


def build_request(index: PlanIndex, group: list[str], kind: str, layout: dict[str, Any], is_risky: bool,
                  chars: int, blockers: list[str], context: dict[str, Any], write_folder: str | None,
                  left: set[str], check_scripts: list[str] | None = None) -> dict[str, Any]:
    built = built_acceptance(index, group, left)
    gui = gui_classified(index, group, left)
    acceptance_ids = [record["acceptance_unit_id"] for record in built]
    folders = sorted({layout.get(index.units[unit_id]["owner_doc"], FILL) for unit_id in group}) if not write_folder else [
        write_folder]
    if check_scripts:
        folders = list(check_scripts)
    read_set = sorted({index.units[unit_id]["owner_doc"] for unit_id in group + context["depends_outside_ids"] + context[
        "owner_contract_ids"]} | {path for unit_id in group for path in index.plan_paths(unit_id)} | {
        index.families[event_type]["schema_path"] for unit_id in group for event_type in index.unit_families(unit_id)
        if index.families[event_type]["schema_path"]} | surface_files(index, group))
    lane = "gui_frontend_worker" if kind == "screen" else ("high_effort_worker" if is_risky else "worker")
    profile = {"gui_frontend_worker": "gui_frontend_worker_model", "high_effort_worker": "high_effort_worker_model"}.get(
        lane, "worker_model")
    units = len(group)
    return {
        "source_plan_unit_ids": list(group),
        "source_acceptance_unit_ids": acceptance_ids,
        "objective": FILL,
        "implementation_surfaces": folders,
        "read_set": read_set,
        "write_set_candidates": folders,
        "acceptance_criteria": [],
        "validator_candidates": [],
        "dependency_refs": [f"unit:{unit_id}" for unit_id in context["depends_outside_ids"]],
        "work_type": "testing" if check_scripts else ("gui" if kind == "screen" else ("schema" if kind == "core" else "backend")),
        "gui_related": gui,
        "frontend_related": kind == "screen",
        "effort_class": "small" if units <= 10 else ("medium" if units <= 30 else "large"),
        "reasoning_tier": max_tier(index, group),
        "context_size": "small" if chars <= 15000 else ("medium" if chars <= 60000 else "large"),
        "validation_cost": "medium" if kind == "screen" else "low",
        "risk_class": "high" if is_risky else "medium",
        "authority_risk": "low",
        "user_visible_risk": "medium" if kind == "screen" else "low",
        "capability_lane": lane,
        "test_binding": skeleton_test_binding(kind, skeleton_commands(index, group, bool(check_scripts))),
        "model_routing": {
            "source_plan_unit_ids": list(group),
            "requested_lane": lane,
            "requested_model_profile": profile,
            "effective_model_profile": profile,
            "fallback_used": False,
            "fallback_reason": None,
            "capability_checks": [],
        },
        "ordering": {
            "build_phase": KIND_PHASE[kind],
            "dependency_type": "hard",
            "depends_on": [],
            "unblocks": [],
            "parallel_group_id": None,
            "scheduler_lane": "gui_frontend" if kind == "screen" else ("high_effort" if is_risky else "parallel"),
            "ordering_reason": FILL,
            "manual_priority": 0,
            "required_before_start": [],
            "required_after_start": [],
            "required_before_completion": [],
            "required_after_completion": [],
        },
        "authority": {
            "authority_level": "executor_owned",
            "mutation_policy": "mutation_after_executor_intake",
            "escalation_required": False,
            "owner_refs": sorted({index.units[unit_id]["owner_doc"] for unit_id in group}),
        },
        "status": "blocked" if blockers else "request_draft",
        "blocker_refs": blockers,
        "capability_requirements": [],
    }


def plan_text_prefill(rule: dict[str, str]) -> dict[str, Any]:
    return {"check_id": FILL, "loop_kind": "stays", "level": "contract", "surface": FILL, "inputs": [],
            "expected_result": FILL, "completion_command": None, "required_artifact": None,
            "oracle": PLAN_TEXT_ORACLE, "fails_on_base_because": FILL, "broken_copy": FILL, "fixtures": [],
            "plan_text": {"doc": rule["doc"], "anchor": rule["anchor"], "holds": [FILL], "lacks": []}}


def item_skeletons(index: PlanIndex, worknode_id: str, group: list[str], left: set[str],
                   plan_text: bool = False) -> list[dict[str, Any]]:
    items = []
    for unit_id in group:
        state = index.criteria_state(unit_id)
        rule = index.plan_text_rule(unit_id) if plan_text else None
        if state == "real":
            sources = [[record["acceptance_unit_id"]] for record in index.real_acceptance(unit_id)
                       if record["acceptance_unit_id"] not in left]
        else:
            sources = [[record["acceptance_unit_id"] for record in index.real_acceptance(unit_id)
                        if record["acceptance_unit_id"] not in left] or [f"{unit_id}-A000"]]
        for source in sources:
            item = {
                "item_id": f"{worknode_id}-I{len(items) + 1:02d}",
                "source_acceptance_unit_ids": source,
                "action": FILL,
                "result": FILL,
                "second_look": FILL,
                "still_works": FILL,
                "check": plan_text_prefill(rule) if rule else {
                    "check_id": FILL, "loop_kind": "changes", "level": "unit", "surface": FILL, "inputs": [],
                    "expected_result": FILL, "completion_command": FILL, "required_artifact": None,
                    "oracle": "output", "fails_on_base_because": FILL, "broken_copy": FILL, "fixtures": []},
            }
            if state == "deferred":
                item["deferral_item_id"] = index.deferrals[unit_id]["item_id"]
            items.append(item)
    return items


def shared_items(index: PlanIndex, items: list[dict[str, Any]], group: list[str], role: str | None,
                 native_home: dict[str, str], static_home: dict[str, str]) -> list[dict[str, Any]]:
    if role is None:
        return items
    for unit_id in group:
        if unit_id not in native_home or unit_id not in static_home:
            continue
        shares = unit_shares(index, unit_id)
        if not shares:
            continue
        prefix = f"{unit_id}-A"
        for item in items:
            if any(source.startswith(prefix) for source in item["source_acceptance_unit_ids"]):
                item["action"] = (f"{FILL} This WorkNode builds the {role} share of "
                                  f"{', '.join(item['source_acceptance_unit_ids'])}, as {shares['where']} names it: "
                                  f"{shares[role]}")
    return items


def unit_part(unit_id: str, declared: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if unit_id in declared:
        part = {"plan_unit_id": unit_id, "coverage": "part", "covers": declared[unit_id]["covers"],
                "leftover": declared[unit_id]["leftover"],
                "left_acceptance_unit_ids": declared[unit_id].get("left_acceptance_unit_ids", [])}
        if declared[unit_id].get("leftovers"):
            part["leftovers"] = declared[unit_id]["leftovers"]
        return part
    return {"plan_unit_id": unit_id, "coverage": "whole", "covers": "the whole unit", "leftover": None}


def piece_leftovers(carriers: dict[str, str], left: list[str],
                    shares: dict[str, str] | None = None) -> list[dict[str, Any]]:
    by_worknode: dict[str | None, list[str]] = collections.defaultdict(list)
    for acceptance_id in left:
        by_worknode[carriers.get(acceptance_id)].append(acceptance_id)
    entries = []
    for worknode_id, ids in sorted(by_worknode.items(), key=lambda pair: (pair[0] is None, pair[0] or "")):
        entry: dict[str, Any] = {"acceptance_unit_ids": ids, "what": f"acceptance units {', '.join(ids)}",
                                 "worknode_id": worknode_id,
                                 "wake": [{"kind": "dependency_landed", "ref": worknode_id}] if worknode_id else None}
        if shares is not None:
            entry["share_ids"] = [shares[acceptance_id] for acceptance_id in ids]
        entries.append(entry)
    return entries


def piece_shares(index: PlanIndex, planned: list[dict[str, Any]],
                 carriers: dict[str, str]) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, list[str]]]]:
    numbers: dict[str, int] = collections.Counter()
    sent: dict[str, dict[str, str]] = {}
    received: dict[str, dict[str, list[str]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for plan in planned:
        if plan.get("acceptance") is None:
            continue
        left = sorted({record["acceptance_unit_id"] for record in index.real_acceptance(plan["units"][0])}
                      - set(plan["acceptance"]))
        sent[plan["worknode_id"]] = {}
        for acceptance_id in left:
            numbers[acceptance_id] += 1
            share = f"{acceptance_id}#{numbers[acceptance_id]}"
            sent[plan["worknode_id"]][acceptance_id] = share
            if acceptance_id in carriers:
                received[carriers[acceptance_id]][acceptance_id].append(share)
    return sent, received


def deferred_entries(index: PlanIndex, group: list[str], is_risky: bool) -> list[dict[str, Any]]:
    entries = []
    for unit_id in group:
        if unit_id not in index.deferrals:
            continue
        item = index.deferrals[unit_id]
        risk_flag = bool(item.get("risk_sort", {}).get("risky")) or (is_risky and bool(
            RISKY_TEXT.search(index.text(unit_id))))
        entries.append({
            "plan_unit_id": unit_id, "deferral_item_id": item["item_id"], "risky": risk_flag, "criteria": [],
            "completeness_check_ref": None, "referee_check_ref": None, "gate_verdict": "pending",
        })
    return entries


def retirement_label_findings(index: PlanIndex, worknode_id: str, group: list[str]) -> list[dict[str, Any]]:
    findings = []
    for unit_id in group:
        for record, label in index.retired_acceptance(unit_id):
            findings.append({
                "finding_id": f"F-{worknode_id}-retired-{record['acceptance_unit_id']}", "kind": "unsettled_detail",
                "plan_unit_id": unit_id,
                "text": f"Retired acceptance: {record['acceptance_unit_id']} labels itself \"{label}\", so the never-drop "
                        "trace records it as history and it maps to no item. If the label does not retire it, give it an "
                        f"item. Its text: {record['criterion']}",
                "disposition": "open_gap", "severity": "medium"})
        for record, clauses in index.marked_acceptance(unit_id):
            findings.append({
                "finding_id": f"F-{worknode_id}-marked-{record['acceptance_unit_id']}", "kind": "unsettled_detail",
                "plan_unit_id": unit_id,
                "text": f"Marked acceptance: {record['acceptance_unit_id']} stays active, and its clause labelled "
                        + ", ".join(f'"{clause}"' for clause in clauses) + " is history, marked in place and never cut. "
                        f"Settle whether that clause binds. Its text: {record['criterion']}",
                "disposition": "open_gap", "severity": "medium"})
    return findings


def plan_text_split_findings(index: PlanIndex, worknode_id: str, group: list[str]) -> list[dict[str, Any]]:
    findings = []
    for unit_id in group:
        unit = index.units[unit_id]
        kept = PLAN_TEXT_KEPT.search(unit["canonical_text"])
        if not kept or index.plan_text_rule(unit_id):
            continue
        surfaces = ", ".join(str(surface) for surface in unit.get("implementation_surfaces") or []) or "none named"
        findings.append({
            "finding_id": f"F-{worknode_id}-plan-text-{unit_id}", "kind": "split_or_merge", "plan_unit_id": unit_id,
            "text": f"Plan text beside code: {unit_id} states that a heading, anchor or section boundary stays "
                    f"(\"{kept.group(0)}\"), and its implementation surfaces are not all under Plans/ ({surfaces}), so "
                    "the whole unit stays in this WorkNode. No test reads a plan file: its plan part is a plan_text "
                    "check in a plan-only WorkNode, split from this one by shares (FORMAT sections 2 and 3). Settle "
                    "the split.",
            "disposition": "open_gap", "severity": "medium"})
    return findings


def unit_shares(index: PlanIndex, unit_id: str) -> dict[str, Any] | None:
    sentences = [re.sub(r"^\*\*[^*]+\*\*\s*", "", " ".join(sentence.split()))
                 for sentence in re.split(r"(?<=[.])\s+", index.text(unit_id))]
    scripts = index.checker_commands(unit_id)[0]
    static = [sentence for sentence in sentences if re.search(r"\bcovers?\b", sentence) and (
        any(script in sentence for script in scripts) or re.search(r"\bPlans/[\w.-]+fixtures?[\w.-]*\.json\b", sentence))]
    native = index.native_obligations(unit_id)
    if not static or not native:
        return None
    doc = index.units[unit_id]["owner_doc"]
    found = [criterion_line(index, unit_id, sentence) for sentence in static + native]
    lines = [line for line in found if line]
    where = f"{doc}:L{min(lines)}-L{max(lines)}" if lines else doc
    return {"static": " ".join(static), "native": " ".join(native), "where": where}


def share_findings(index: PlanIndex, worknode_id: str, unit_id: str, static_id: str, native_id: str) -> list[dict[str, Any]]:
    return [{
        "finding_id": f"F-{worknode_id}-shares-{unit_id}", "kind": "unsettled_detail", "plan_unit_id": unit_id,
        "text": f"Split without named shares: {unit_id} is built by a static checker WorkNode ({static_id}) and an "
                f"adoption-gated native WorkNode ({native_id}), and its own text names no static share (what its "
                "fixtures and script cover) and native share (what is required and NOT_RUN) to split its criteria by. "
                "Settle which part of each criterion each WorkNode builds; never guess a split.",
        "disposition": "open_gap", "severity": "medium"}]


def findings_for(index: PlanIndex, group: list[str]) -> list[dict[str, Any]]:
    findings = []
    for unit_id in group:
        if index.criteria_state(unit_id) == "placeholder_only" and not index.retired_acceptance(unit_id):
            findings.append({
                "finding_id": f"F-{unit_id}-placeholder",
                "kind": "missing_owner_surface",
                "plan_unit_id": unit_id,
                "text": "Only migration boilerplate as acceptance criteria and no approved deferral item: certification "
                        "fails closed (PNC-039) until its criteria land.",
                "disposition": "blocks",
                "severity": "high",
            })
    return findings


def decision_refs(index: PlanIndex, group: list[str], context: dict[str, Any]) -> list[dict[str, Any]]:
    refs = []
    seen = set()
    for unit_id in group:
        for record in index.decisions.get(unit_id, []):
            if record["ref"] in seen:
                continue
            seen.add(record["ref"])
            refs.append({"decision_id": record["decision_id"], "source": record.get("source_kind", "scout_answer"),
                         "plan_unit_ids": record["plan_unit_ids"], "overrides_text": True, "ref": record["ref"]})
    for unit_id in context["decision_log_ids"]:
        refs.append({"decision_id": unit_id, "source": "decision_log", "plan_unit_ids": [unit_id],
                     "overrides_text": False, "ref": f"{DECISION_DOC}#{unit_id}"})
    return refs


TOKEN_EDGE = "`*\"'“”"
RETIRED_BEFORE = re.compile(
    r"\b(?:retired|superseded|obsolete|deprecated|withdrawn)\s+(?:(?:name|alias|token|term|wording|claim|statement|"
    r"family|field|value|event|label)s?\s+)?[" + TOKEN_EDGE + r"]*$", re.I)
RETIRED_AFTER = re.compile(
    r"^[" + TOKEN_EDGE + r"]*(?P<gap>[^;:,]{0,40}?)\s+(?:is|are|was|were|has been|have been)\s+(?:now\s+|also\s+|hereby\s+)?"
    r"(?:retired|superseded|obsolete|deprecated|withdrawn|removed|replaced)\b", re.I)
KEPT_STALE_AFTER = re.compile(
    r"^[" + TOKEN_EDGE + r"]*\s+(?:is|are)\s+(?:preserved|kept|retained|held)\s+(?:only\s+)?as\s+"
    r"(?:stale|retired|superseded|historical)\b", re.I)
NOT_AUTHORITY_AFTER = re.compile(r"^[" + TOKEN_EDGE + r"]*\s+(?:is|are)\s+not\s+(?:[\w-]+\s+){0,2}authority\b", re.I)
GAP_JOINS = re.compile(r"\b(?:while|but|when|whereas|although|unless|keeps?|uses?|stays?|remains?)\b", re.I)
SCOPED_USE = re.compile(
    r"\b(?:compatibility|legacy|generation-1|gen-1|reader admission|readers? only|source-lineage|lineage only|"
    r"migration-lineage|audit-lineage)\b", re.I)


def token_clauses(text: str) -> list[str]:
    return [clause for clause in re.split(r"(?<=[.;])\s+", text) if clause.strip()]


def token_spots(clause: str, token: str) -> list[tuple[int, int]]:
    flat = clause.replace("*", "")
    needles = [token] + ([token[:-1]] if token.endswith(".") else [])
    spots: list[tuple[int, int]] = []
    for needle in needles:
        at = flat.find(needle)
        while at >= 0:
            if not any(start <= at < stop for start, stop in spots):
                spots.append((at, at + len(needle)))
            at = flat.find(needle, at + 1)
    return spots


def spot_retired(flat: str, start: int, stop: int) -> bool:
    if RETIRED_BEFORE.search(flat[:start]):
        return True
    after = flat[stop:]
    held = RETIRED_AFTER.match(after)
    if held and not GAP_JOINS.search(held.group("gap")):
        return True
    return bool(KEPT_STALE_AFTER.match(after) or NOT_AUTHORITY_AFTER.match(after))


def clause_retires(clause: str, token: str) -> bool:
    flat = clause.replace("*", "")
    spots = token_spots(clause, token)
    return bool(spots) and all(spot_retired(flat, start, stop) for start, stop in spots)


def clause_line(index: PlanIndex, unit_id: str, clause: str) -> int:
    location = index.units[unit_id]["source_location"]
    fallback = location.get("line") or location.get("heading_line") or 0
    words = clause.replace("*", "").replace("`", "").split()[:6]
    if not words or not location.get("path", "").endswith(".md"):
        return fallback
    lines = index.references.doc_lines(location["path"])
    first = location.get("heading_line") or fallback
    owner = index.references.line_owners(location["path"])
    for number in range(max(1, first), min(len(lines), first + 400) + 1):
        if owner[number] not in (None, unit_id):
            break
        flat = " ".join(lines[number - 1].replace("*", "").replace("`", "").split())
        if " ".join(words[:3]) in flat and (len(words) < 4 or " ".join(words[:4]) in flat or flat.endswith(words[2])):
            return number
    return fallback


def token_occurrences(index: PlanIndex, token: str, home: list[str]) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for unit_id in home:
        location = index.units[unit_id]["source_location"]
        for clause in token_clauses(index.units[unit_id]["canonical_text"]):
            if token_spots(clause, token):
                found.append({"doc": location["path"], "line": clause_line(index, unit_id, clause), "text": clause.strip(),
                              "retired": clause_retires(clause, token), "marked": False})
    for doc in dict.fromkeys(index.units[unit_id]["owner_doc"] for unit_id in home):
        found.extend(doc_token_occurrences(index, doc, token))
    return found


def unfenced_doc_text(index: PlanIndex, doc: str) -> tuple[str, list[int], list[int]]:
    cache = index.__dict__.setdefault("unfenced_doc_text_cache", collections.OrderedDict())
    if doc in cache:
        cache.move_to_end(doc)
    else:
        kept: list[str] = []
        numbers: list[int] = []
        starts: list[int] = []
        at = 0
        fenced = False
        for number, line in enumerate(index.references.doc_lines(doc), 1):
            if line.strip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            starts.append(at)
            numbers.append(number)
            kept.append(line)
            at += len(line) + 1
        cache[doc] = ("\n".join(kept), starts, numbers)
        while len(cache) > UNFENCED_DOCS_KEPT:
            cache.popitem(last=False)
    return cache[doc]


UNFENCED_DOCS_KEPT = 12


def doc_token_occurrences(index: PlanIndex, doc: str, token: str) -> list[dict[str, Any]]:
    cache = index.__dict__.setdefault("doc_token_occurrences_cache", {})
    key = (doc, token)
    if key not in cache:
        text, starts, numbers = unfenced_doc_text(index, doc)
        hits: set[int] = set()
        for needle in dict.fromkeys([token, token[:-1]] if token.endswith(".") and len(token) > 1 else [token]):
            at = text.find(needle) if needle else -1
            while at >= 0:
                slot = bisect.bisect_right(starts, at) - 1
                hits.add(slot)
                nxt = starts[slot + 1] if slot + 1 < len(starts) else len(text)
                at = text.find(needle, max(at + 1, nxt))
        history = index.owner_rules.history(doc) if hits else {}
        lines = index.references.doc_lines(doc)
        found: list[dict[str, Any]] = []
        for slot in sorted(hits):
            number = numbers[slot]
            line = lines[number - 1]
            marked = history.get(number, {}).get("out") not in (None, *LIVE_MARKS)
            for clause in token_clauses(line):
                if token_spots(clause, token):
                    found.append({"doc": doc, "line": number, "text": line.strip(),
                                  "retired": clause_retires(clause, token), "marked": marked})
        cache[key] = found
    return [dict(entry) for entry in cache[key]]


def token_status(index: PlanIndex, token: str, home: list[str]) -> dict[str, Any]:
    cache = index.__dict__.setdefault("token_status_cache", {})
    key = (token, tuple(home))
    if key not in cache:
        found = token_occurrences(index, token, home)
        retired = [entry for entry in found if entry["retired"]]
        if found and len(retired) == len(found):
            cache[key] = {"state": "retired", "lines": retired[:1]}
        else:
            old = [entry for entry in found if entry["retired"] or entry["marked"]]
            live = [entry for entry in found if not entry["retired"] and not entry["marked"]]
            scoped = [entry for entry in live if SCOPED_USE.search(entry["text"])]
            shown: list[dict[str, Any]] = []
            for entry in old[:1] + (scoped or live)[:1]:
                if entry not in shown:
                    shown.append(entry)
            cache[key] = {"state": "scoped" if old else "live", "lines": shown if old else []}
    return cache[key]


def token_retiring_line(index: PlanIndex, token: str, home: list[str]) -> tuple[str, int, str] | None:
    status = token_status(index, token, home)
    if status["state"] != "retired":
        return None
    entry = status["lines"][0]
    return entry["doc"], entry["line"], entry["text"]


def token_homes(index: PlanIndex, group: list[str], token: str) -> list[str]:
    return [unit_id for unit_id in group
            if token in [plain_text(raw).replace("`", "").strip()
                         for raw in index.units[unit_id].get("preserved_exact_tokens") or []]]


def scoped_token_entries(index: PlanIndex, group: list[str]) -> list[dict[str, Any]]:
    entries = []
    for token in preserved_tokens(index, group):
        status = token_status(index, token, token_homes(index, group, token))
        if status["state"] == "scoped":
            entries.append({"token": token, "lines": [{"doc": entry["doc"], "line": entry["line"], "text": entry["text"]}
                                                      for entry in status["lines"]]})
    return entries


def preserved_tokens(index: PlanIndex, group: list[str]) -> list[str]:
    tokens: list[str] = []
    for unit_id in group:
        for raw in index.units[unit_id].get("preserved_exact_tokens") or []:
            token = plain_text(raw).replace("`", "").strip()
            if token and token not in tokens:
                tokens.append(token)
    return tokens


def retired_token_entries(index: PlanIndex, group: list[str]) -> list[dict[str, Any]]:
    entries = []
    for token in preserved_tokens(index, group):
        found = token_retiring_line(index, token, token_homes(index, group, token))
        if found is not None:
            entries.append({"token": token, "doc": found[0], "line": found[1], "text": found[2]})
    return entries


def tokens_and_constraints(index: PlanIndex, group: list[str]) -> tuple[list[str], list[dict[str, str]]]:
    retired = {entry["token"] for entry in retired_token_entries(index, group)}
    tokens = [token for token in preserved_tokens(index, group) if token not in retired]
    constraints: list[dict[str, str]] = []
    for unit_id in group:
        for text in index.units[unit_id].get("negative_constraints") or []:
            constraints.append({"plan_unit_id": unit_id, "text": plain_text(text)})
    return tokens, constraints


def batch_edges(index: PlanIndex, batches: list[dict[str, Any]]) -> tuple[
        dict[int, set[int]], dict[tuple[str, bool], int], dict[tuple[str, bool], list[tuple[str, bool]]]]:
    home: dict[str, int] = {}
    where: dict[tuple[str, bool], int] = {}
    for position, batch in enumerate(batches):
        for unit_id in batch["units"]:
            copy = batch["gated"] and unit_id in home
            if not copy:
                home[unit_id] = position
            where[(unit_id, copy)] = position
    needs: dict[tuple[str, bool], list[tuple[str, bool]]] = {}
    edges: dict[int, set[int]] = {position: set() for position in range(len(batches))}
    for node, position in where.items():
        unit_id, copy = node
        needs[node] = ([(unit_id, False)] if copy else []) + [
            (target, False) for target in index.units[unit_id]["depends_on"] if target in home]
        edges[position].update(where[target] for target in needs[node] if where[target] != position)
    return edges, where, needs


def batch_split(batches: list[dict[str, Any]], where: dict[tuple[str, bool], int],
                needs: dict[tuple[str, bool], list[tuple[str, bool]]], left: int, right: int) -> list[str] | None:
    dependents: dict[tuple[str, bool], list[tuple[str, bool]]] = collections.defaultdict(list)
    for node, targets in needs.items():
        for target in targets:
            dependents[target].append(node)
    stack = [node for node, position in where.items()
             if position == left and any(where[target] == right for target in needs[node])]
    reached = set(stack)
    while stack:
        for node in dependents[stack.pop()]:
            if node not in reached:
                reached.add(node)
                stack.append(node)
    moved = [unit_id for unit_id in batches[left]["units"]
             if any(node in reached and where[node] == left for node in ((unit_id, False), (unit_id, True)))]
    return moved if 0 < len(moved) < len(batches[left]["units"]) else None


def without_batch_cycles(index: PlanIndex, batches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    while True:
        edges, where, needs = batch_edges(index, batches)
        cycles = find_cycles(edges)
        if not cycles:
            return batches
        split = next(((left, right, moved) for cycle in cycles for left, right in zip(cycle, cycle[1:])
                      for moved in [batch_split(batches, where, needs, left, right)] if moved), None)
        if split is None:
            return batches
        left, right, moved = split
        batch = batches[left]
        batch["units"] = [unit_id for unit_id in batch["units"] if unit_id not in moved]
        batches.insert(left + 1, {**{key: value for key, value in batch.items() if key not in ("split_from", "split_toward")},
                                  "units": moved, "split_from": batch, "split_toward": batches[right]})


def group_scope(index: PlanIndex, scope: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    limits = {"max_units": 30, "min_units": 5, "max_chars": 60000, "hard_chars": 120000, "max_items": 8} | scope.get(
        "limits", {})
    excluded = set(scope.get("shown_not_built", []))
    coverage: dict[str, str] = {}
    batches: list[dict[str, Any]] = []
    plan_batches: list[dict[str, Any]] = []
    claimed: set[str] = set()
    for part in scope["parts"]:
        product = []
        checks: dict[tuple[str, ...], list[str]] = {}
        native: dict[tuple[str, ...], list[str]] = {}
        for unit_id in select_units(index, part["select"]):
            unit_kind = index.kind(unit_id)
            if unit_id in coverage or unit_id in claimed:
                continue
            if unit_id in excluded:
                coverage[unit_id] = "excluded:shown_not_built"
            elif unit_kind != "product":
                coverage[unit_id] = f"excluded:{unit_kind}"
            elif index.build_role(unit_id) == "build":
                product.append(unit_id)
            else:
                gated = bool(index.native_obligations(unit_id))
                if gated:
                    native.setdefault((index.units[unit_id]["owner_doc"],), []).append(unit_id)
                if index.build_role(unit_id) == "check":
                    checks.setdefault(tuple(index.checker_commands(unit_id)[0]), []).append(unit_id)
                elif not gated:
                    coverage[unit_id] = "excluded:contract_only"
        families = template_families(index, product, scope.get("template_threshold", 0.9))
        packed = [product] if part.get("one_group") and product else pack_groups(index, families, limits)
        plan_units = [unit_id for group in packed for unit_id in group if index.plan_text_rule(unit_id)]
        groups: list[tuple[list[str], list[str] | None, bool]] = [
            (built, None, False)
            for built in ([unit_id for unit_id in group if unit_id not in plan_units] for group in packed) if built]
        for gated, by_scripts in ((False, checks), (True, native)):
            for scripts, units in by_scripts.items():
                groups.extend((chunk, None if gated else list(scripts), gated) for chunk in item_chunks(index, units, limits))
        batches.extend({"units": group, "part": part, "check_scripts": check_scripts, "gated": gated}
                       for group, check_scripts, gated in groups)
        claimed.update(unit_id for group, _, _ in groups for unit_id in group)
        plan_batches.extend({"units": chunk, "part": part, "check_scripts": None, "gated": False, "plan_text": True}
                            for chunk in item_chunks(index, plan_units, limits))
        claimed.update(plan_units)
    batches.extend(plan_batches)
    planned: list[dict[str, Any]] = []
    counter = scope.get("first_number", 1)
    for batch in without_batch_cycles(index, batches):
        group, part, check_scripts, gated = batch["units"], batch["part"], batch["check_scripts"], batch["gated"]
        slices = acceptance_slices(index, group[0], limits["max_items"]) if len(group) == 1 else [None]
        pieces: list[dict[str, Any]] = []
        for acceptance in slices:
            worknode_id = f"WN-{scope['set']}-{counter:03d}"
            counter += 1
            pieces.append({"worknode_id": worknode_id, "part": part, "units": group, "acceptance": acceptance,
                           "after": pieces[-1]["worknode_id"] if pieces else None})
            if check_scripts:
                pieces[-1]["check_scripts"] = check_scripts
            if batch.get("plan_text"):
                pieces[-1]["plan_text"] = True
            if gated:
                pieces[-1]["native_gate"] = True
                pieces[-1]["gated_on"] = sorted({coverage[unit_id] for unit_id in group
                                                 if coverage.get(unit_id, "").startswith("WN-")})
        piece_ids = [piece["worknode_id"] for piece in pieces]
        for piece in pieces:
            piece["pieces"] = piece_ids
        for unit_id in group:
            if not (gated and coverage.get(unit_id, "").startswith("WN-")):
                coverage[unit_id] = piece_ids[-1]
        batch["pieces"] = pieces
        planned.extend(pieces)
    for batch in batches:
        if "split_from" in batch:
            for piece in batch["pieces"]:
                piece["split_from"] = batch["split_from"]["pieces"][-1]["worknode_id"]
                piece["split_toward"] = batch["split_toward"]["pieces"][-1]["worknode_id"]
    return planned, coverage


def workgraph_edges(index: PlanIndex, planned: list[dict[str, Any]], coverage: dict[str, str]) -> dict[str, set[str]]:
    edges: dict[str, set[str]] = {plan["worknode_id"]: set() for plan in planned}
    for plan in planned:
        if plan.get("after"):
            edges[plan["worknode_id"]].add(plan["after"])
        edges[plan["worknode_id"]].update(plan.get("gated_on") or [])
        for unit_id in plan["units"]:
            for target in index.units[unit_id]["depends_on"]:
                owner = coverage.get(target, "")
                if owner.startswith("WN-") and owner != plan["worknode_id"]:
                    edges[plan["worknode_id"]].add(owner)
    return edges


def mention_links(index: PlanIndex, planned: list[dict[str, Any]], coverage: dict[str, str],
                  edges: dict[str, set[str]]) -> list[dict[str, Any]]:
    links: dict[tuple[str, str], set[str]] = collections.defaultdict(set)
    for plan in planned:
        for unit_id in plan["units"]:
            for target in index.mentions[unit_id] - set(index.units[unit_id]["depends_on"]):
                owner = coverage.get(target, "")
                if owner.startswith("WN-") and owner != plan["worknode_id"] and owner not in edges[plan["worknode_id"]]:
                    links[(plan["worknode_id"], owner)].add(f"{unit_id}->{target}")
    return [{"from": left, "to": right, "mentions": sorted(found),
             "both_ways": (right, left) in links} for (left, right), found in sorted(links.items())]


def reachable_from(edges: dict[str, set[str]], node: str) -> set[str]:
    found: set[str] = set()
    stack = list(edges.get(node, ()))
    while stack:
        target = stack.pop()
        if target not in found:
            found.add(target)
            stack.extend(edges.get(target, ()))
    return found


def writer_order(edges: dict[str, set[str]], chain: list[str]) -> list[str]:
    members = list(dict.fromkeys(chain))
    before = {node: reachable_from(edges, node) & set(members) for node in members}
    ordered: list[str] = []
    while len(ordered) < len(members):
        ready = [node for node in members if node not in ordered and not (before[node] - set(ordered) - {node})]
        ordered.append(ready[0] if ready else next(node for node in members if node not in ordered))
    return ordered


def find_cycles(edges: dict[Any, set[Any]]) -> list[list[Any]]:
    state: dict[Any, int] = {}
    cycles: list[list[Any]] = []
    for root in sorted(edges):
        if root in state:
            continue
        state[root] = 1
        path = [root]
        pending = [iter(sorted(edges.get(root, ())))]
        while pending:
            target = next(pending[-1], None)
            if target is None:
                state[path.pop()] = 2
                pending.pop()
            elif state.get(target) == 1:
                cycles.append(path[path.index(target):] + [target])
            elif target not in state:
                state[target] = 1
                path.append(target)
                pending.append(iter(sorted(edges.get(target, ()))))
    return cycles


class ScopeRefused(Exception):
    pass


def held_body(text: str) -> bytes:
    return zlib.compress(text.encode("utf-8"), 1)


def compile_scope(index: PlanIndex, scope: dict[str, Any], out_dir: Path, catalogue: ScreenCatalogue | None = None,
                  graph: WorkGraph | None = None, known_paths: list[Path] | None = None,
                  update_paths: list[Path] | None = None, hosts: HostNames | None = None,
                  skip_registers_in: bool = False, t3_tags: T3Tags | None = None,
                  t3_refs_root: Path = T3_REFS_ROOT, link_folder: Path | None = None,
                  converted: ConvertedPlans | None = None) -> dict[str, Any]:
    if not valid_set(scope.get("set")):
        raise ScopeRefused(f"set {scope.get('set')!r} is not a set name the WorkNode schema accepts (one capital "
                           "letter, or S followed by a number from 1); no file was written")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hosts = hosts or HostNames()
    t3_references = T3Refs(t3_refs_root) if t3_tags is not None else None
    t3_waiting_entries: list[dict[str, str]] = []
    t3_refused_entries: list[dict[str, str]] = []
    known = {}
    known_inputs = []
    external_packets: dict[str, tuple[Path, str]] = {}
    for path in known_paths or []:
        document = json.loads(path.read_text(encoding="utf-8"))
        known[document["worknode_id"]] = document
        known_inputs.append({"path": str(path), "sha256": sha256_file(path)})
        packet = path.parent / f"{path.stem}.context.md"
        if packet.is_file():
            external_packets[document["worknode_id"]] = (path, joined_packet(packet.parent,
                                                                              packet.read_text(encoding="utf-8")))
    layout = scope.get("layout", {})
    head = git_head(index.root)
    compile_id = scope["compile_id"]
    variant = scope.get("variant", "with_scout")
    budget = scope.get("context_budget_chars", CONTEXT_TARGET_BYTES)
    size_flag = scope.get("context_size_flag_chars", CONTEXT_SIZE_FLAG)
    planned, coverage = group_scope(index, scope)
    numbers = [int(plan["worknode_id"].rsplit("-", 1)[1]) for plan in planned]
    if numbers and max(numbers) > SET_NUMBERS:
        raise ScopeRefused(f"set {scope['set']} would get {len(planned)} WorkNodes, numbered up to {max(numbers)}; a set's "
                           f"WorkNode ids hold three digits, so it holds at most {SET_NUMBERS}. Compile the scope as sets "
                           "S1..Sn of fewer than 1,000 WorkNodes each; no file was written")
    refused_reasons: dict[str, list[str]] = {}
    if converted is not None:
        for plan in planned:
            held_problems = [problem for unit_id in plan["units"]
                             for problem in [converted.unit_problem(index, unit_id)] if problem]
            if held_problems:
                refused_reasons[plan["worknode_id"]] = held_problems
    converted_refused: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    edges = workgraph_edges(index, planned, coverage)
    shared_folders: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for plan in planned:
        if plan["part"].get("write_folder") and not plan.get("plan_text"):
            shared_folders[(plan["part"]["part_id"], plan["part"]["write_folder"])].append(plan["worknode_id"])
        for script in plan.get("check_scripts") or []:
            shared_folders[("check", script)].append(plan["worknode_id"])
    for chain in shared_folders.values():
        ordered = writer_order(edges, chain)
        for earlier, later in zip(ordered, ordered[1:]):
            if later not in reachable_from(edges, earlier):
                edges[later].add(earlier)
    cycles = find_cycles(edges)
    order = graph_order(edges)
    holds: dict[str, str] = {}

    def unit_owner(unit_id: str) -> str | None:
        owner = coverage.get(unit_id, "")
        if owner.startswith("WN-"):
            return owner
        return graph.coverage.get(unit_id) if graph is not None else None

    unblocks: dict[str, set[str]] = collections.defaultdict(set)
    for source, targets in edges.items():
        for target in targets:
            unblocks[target].add(source)
    worknodes = []
    pending: list[tuple[Path, bytes]] = []
    built: dict[str, dict[str, Any]] = {}
    carried: dict[str, list[str]] = collections.defaultdict(list)
    context_only_ids = {unit_id for unit_id, value in coverage.items() if value == "excluded:contract_only"}
    native_home = {unit_id: plan["worknode_id"] for plan in planned if plan.get("native_gate") for unit_id in plan["units"]}
    static_home = {unit_id: plan["worknode_id"] for plan in planned if plan.get("check_scripts") for unit_id in plan["units"]}
    carriers = {acceptance_id: plan["worknode_id"] for plan in planned for acceptance_id in plan.get("acceptance") or []}
    shares_sent, shares_received = piece_shares(index, planned, carriers)
    for plan in planned:
        worknode_id = plan["worknode_id"]
        group = plan["units"]
        if worknode_id in refused_reasons:
            converted_refused.append({"worknode_id": worknode_id, "unit_ids": list(group),
                                      "reasons": refused_reasons[worknode_id]})
            continue
        t3_counts = (len(t3_waiting_entries), len(t3_refused_entries))
        part = plan["part"]
        plan_text = bool(plan.get("plan_text"))
        kind = "core" if plan_text and part["kind"] == "screen" else part["kind"]
        gated = bool(plan.get("native_gate"))
        context = context_for(index, group, scope.get("consumer_cap", 40),
                              scope.get("owner_rules_budget_chars", OWNER_RULES_BUDGET))
        is_risky = risky(index, group)
        chars_raw = sum(len(index.text(unit_id)) for unit_id in group)
        chars = deduped_chars(index, group)
        blockers = [index.deferrals[unit_id]["item_id"] for unit_id in group if unit_id in index.deferrals]
        if gated:
            blockers += [f"{ADOPTION_BLOCKER}{unit_id}" for unit_id in group]
        tokens, constraints = tokens_and_constraints(index, group)
        for unit_id in context["depends_outside_ids"] + context["owner_contract_ids"]:
            if index.kind(unit_id) == "product" and index.contract_only(unit_id):
                constraints.extend({"plan_unit_id": unit_id, "text": plain_text(text)}
                                   for text in index.units[unit_id].get("negative_constraints") or [])
        findings = findings_for(index, group)
        declared_parts = dict(part.get("unit_parts", {}))
        for unit_id in group:
            if gated:
                declared_parts[unit_id] = {
                    "covers": "the native criteria its current assignment requires, gated on producer adoption",
                    "leftover": f"its static checks are built by {static_home[unit_id]}" if unit_id in static_home
                    else "its contract is carried as context", "left_acceptance_unit_ids": []}
                findings.append({
                    "finding_id": f"F-{unit_id}-adoption-gate", "kind": "missing_owner_surface", "plan_unit_id": unit_id,
                    "text": "Its current assignment requires producer adoption before native work starts; native criteria: "
                            + " ".join(index.native_obligations(unit_id)),
                    "disposition": "blocks", "severity": "high"})
            elif unit_id in native_home and plan.get("check_scripts"):
                declared_parts[unit_id] = {
                    "covers": f"its static checks in {', '.join(plan['check_scripts'])}",
                    "leftover": f"its native criteria, gated on producer adoption, are built by {native_home[unit_id]}",
                    "left_acceptance_unit_ids": []}
        if plan.get("acceptance") is not None:
            unit_left = sorted({record["acceptance_unit_id"] for record in index.real_acceptance(group[0])}
                               - set(plan["acceptance"]))
            others = [piece_id for piece_id in plan["pieces"] if piece_id != worknode_id]
            declared_parts[group[0]] = {
                "covers": f"acceptance units {', '.join(plan['acceptance'])}",
                "leftover": f"its other acceptance units are built by {', '.join(others)}",
                "left_acceptance_unit_ids": unit_left,
                "leftovers": piece_leftovers(carriers, unit_left, shares_sent.get(worknode_id, {}))}
        left = {source for declared in declared_parts.values() for source in declared.get("left_acceptance_unit_ids", [])}
        request = build_request(index, group, kind, layout, is_risky, chars, blockers, context, part.get("write_folder"),
                                left, plan.get("check_scripts"))
        if plan_text:
            request["implementation_surfaces"] = sorted({index.plan_text_rule(unit_id)["doc"] for unit_id in group})
            request["write_set_candidates"] = []
            request["work_type"] = "governance"
        elif scope.get("write_set_from_drafter") and not part.get("write_folder") and not plan.get("check_scripts"):
            request["write_set_candidates"] = [FILL]
        request["ordering"]["depends_on"] = sorted(edges[worknode_id])
        request["ordering"]["required_before_start"] = sorted(edges[worknode_id])
        request["ordering"]["unblocks"] = sorted(unblocks[worknode_id])
        request["dependency_refs"] = sorted(edges[worknode_id]) + request["dependency_refs"]
        blocking = list(findings)
        design = catalogue.design_source(part.get("screen")) if catalogue is not None and kind == "screen" else None
        prefill = "gui" if design else "none" if plan_text else creative_prefill(index, group, kind)
        worknode = {
            "schema_id": SCHEMA_ID,
            "worknode_id": worknode_id,
            "title": FILL,
            "set": scope["set"],
            "kind": kind,
            "status": "blocked" if blockers or findings else "draft",
            "variant": variant,
            "creative": prefill,
            "creative_prefill": prefill,
            "request": request,
            "acceptance_items": shared_items(index, item_skeletons(index, worknode_id, group, left, plan_text), group,
                                             "native" if gated else "static" if plan.get("check_scripts") else None,
                                             native_home, static_home),
            "unit_parts": [unit_part(unit_id, declared_parts) for unit_id in group],
            "assumptions": [],
            "decision_records": decision_refs(index, group, context),
            "context": {key: value for key, value in context.items() if key not in ("decision_log_ids", "binding")},
            "exact_tokens": tokens,
            "negative_constraints": constraints,
            "deferred": deferred_entries(index, group, is_risky),
            "findings": findings,
            "sizing": {
                "product_units": len(group),
                "all_units": len(group),
                "acceptance_units": len(built_acceptance(index, group, left)),
                "plan_chars_raw": chars_raw,
                "plan_chars_deduped": chars,
                "brief_words": None,
            },
            "provenance": {
                "plan_head": head,
                "plan_index_sha256": index.input_sha256("units_path"),
                "registry_sha256": index.input_sha256("registry_path"),
                "decision_records_sha256": index.decision_records_sha256,
                "compiler_version": COMPILER_VERSION,
                "compile_id": compile_id,
                "runs": [{"stage": "nodeseed_candidate_drafting", "run_id": f"{compile_id}:skeleton", "model": "script",
                          "account": "none", "round": 0, "verdict": None}],
            },
            "contract_gaps": [],
        }
        for item in worknode["acceptance_items"]:
            received = [share for source in item["source_acceptance_unit_ids"]
                        for share in shares_received.get(worknode_id, {}).get(source, [])]
            if received:
                item["share_ids"] = received
        if kind == "screen":
            worknode["context"]["screen"] = part.get("screen")
        if design:
            worknode["design_source"] = design
        if t3_tags is not None and t3_references is not None and t3_prefill(group, t3_tags, t3_references):
            worknode["t3_refs"] = t3_prefill(group, t3_tags, t3_references)
            worknode["t3_refs_prefill"] = t3_prefill_entries(group, t3_tags, t3_references)
            t3_waiting_entries +=[dict(entry, worknode_id=worknode_id)
                                   for entry in t3_waiting(group, t3_tags, t3_references)]
            t3_refused_entries += [dict(entry, worknode_id=worknode_id)
                                   for entry in t3_refused(group, t3_tags, t3_references)]
        worknode["prerequisites"] = [prerequisite_entry(other, known) for other in sorted(
            expected_prerequisites(worknode, unit_owner), key=lambda other: (order.get(other, len(order)), other))]
        for item in worknode["acceptance_items"]:
            for source in item["source_acceptance_unit_ids"]:
                holds.setdefault(source, worknode_id)
        worknode["findings"] += retirement_label_findings(index, worknode_id, group)
        worknode["findings"] += plan_text_split_findings(index, worknode_id, group)
        for unit_id in group:
            if unit_id in native_home and unit_id in static_home and not unit_shares(index, unit_id):
                worknode["findings"] += share_findings(index, worknode_id, unit_id, static_home[unit_id], native_home[unit_id])
        binding = context["binding"]
        plain_report: dict[str, Any] = {}
        text, truncated, named_sizes, prose_cut, preceding_cut = render_context(
            index, worknode, coverage, budget, binding, report=plain_report)
        round13 = bool(plain_report.get("round13"))
        packet_text = text
        packet_stats: ConvertedStats | None = None
        if converted is not None:
            packet_stats = ConvertedStats()
            try:
                packet_text = render_context(index, worknode, coverage, budget, binding, converted, packet_stats,
                                             decisions=plain_report["decisions"] if round13 else None)[0]
            except ConvertedRefused as error:
                del t3_waiting_entries[t3_counts[0]:]
                del t3_refused_entries[t3_counts[1]:]
                for held_id in [key for key, value in holds.items() if value == worknode_id]:
                    del holds[held_id]
                converted_refused.append({"worknode_id": worknode_id, "unit_ids": list(group),
                                          "reasons": [str(error)]})
                continue
        t3_section = (t3_context(group, t3_tags, t3_references) if t3_tags is not None and t3_references is not None
                      else None)
        if t3_section:
            text = "\n".join([text, t3_section])
            packet_text = "\n".join([packet_text, t3_section])
        worknode["findings"] += history_findings(worknode_id, binding)
        worknode["findings"] += marked_rule_findings(index, worknode_id, context["plan_wide_rule_ids"])
        gap, gap_unit = context_open_gap(binding)
        if gap:
            worknode["findings"].append({
                "finding_id": f"F-{worknode_id}-context-incomplete", "kind": "missing_owner_surface",
                "plan_unit_id": gap_unit or group[0], "text": gap, "disposition": "open_gap", "severity": "medium"})
        shown_lines: dict[str, set[int]] = collections.defaultdict(set)
        for passage in binding["passages"]:
            shown_lines[passage["doc"]] |= binding_lines(passage)
        for ref in context["plan_wide_rule_ids"]:
            passage = None if ref in index.units else index.owner_rules.lookup(ref)
            if passage:
                shown_lines[passage["doc"]] |= set(range(passage["start"], passage["end"] + 1))
        lineage_flagged = []
        for unit_id in group:
            cut = lineage_open_gap(index, unit_id, shown_lines)
            if cut:
                lineage_flagged.append(unit_id)
                worknode["findings"].append({
                    "finding_id": f"F-{worknode_id}-lineage-{unit_id}", "kind": "unsettled_detail", "plan_unit_id": unit_id,
                    "text": cut, "disposition": "open_gap", "severity": "medium"})
        note = context_budget_note(binding, truncated, prose_cut, preceding_cut)
        if note:
            worknode["findings"].append({
                "finding_id": f"F-{worknode_id}-context-budget", "kind": "split_or_merge", "plan_unit_id": group[0],
                "text": note, "disposition": "build_time", "severity": "low"})
        oversize = context_size_flag(text, named_sizes, size_flag)
        if oversize:
            worknode["findings"].append({
                "finding_id": f"F-{worknode_id}-context-size", "kind": "split_or_merge", "plan_unit_id": group[0],
                "text": oversize, "disposition": "build_time", "severity": "low"})
        if worknode["status"] == "blocked":
            worknode["state_history"] = [{"state": "blocked", "at": stamp, "generation": 0, "reason": "blocked at compile",
                                          "wake": skeleton_wake(blockers, blocking)}]
        companions: list[tuple[str, str]] = []
        if round13:
            worknode["request"]["read_set"] = carried_read_set(index, worknode, binding, plain_report["printed"])
            packet_text, companions = split_packet(worknode_id, packet_text)
            if companions:
                worknode["request"]["read_set"] = sorted(set(worknode["request"]["read_set"])
                                                         | {name for name, _ in companions})
        pending.append((out_dir / f"{worknode_id}.json", held_body(json.dumps(worknode, indent=1, ensure_ascii=False) + "\n")))
        pending.append((out_dir / f"{worknode_id}.context.md", held_body(packet_text)))
        pending.extend((out_dir / name, held_body(body)) for name, body in companions)
        built[worknode_id] = worknode
        for unit_id in rendered_unit_ids(text) & context_only_ids:
            if carries_unit(text, unit_id, live_requirements(index, unit_id)):
                carried[unit_id].append(worknode_id)
        statuses = collections.Counter(ref["status"] for ref in binding["refs"])
        worknodes.append({"worknode_id": worknode_id, "kind": kind, "creative_prefill": worknode["creative_prefill"],
                          "build_phase": worknode["request"]["ordering"].get("build_phase"),
                          "design_source": worknode.get("design_source"), "unit_ids": list(group),
                          "traced_acceptance_unit_ids": sorted(worknode_trace(worknode)[0]),
                          "traced_share_ids": sorted(traced_shares(worknode)),
                          "retired_acceptance": [{"acceptance_unit_id": record["acceptance_unit_id"], "label": label}
                                                 for unit_id in group for record, label in index.retired_acceptance(unit_id)],
                          "leftovers": leftover_entries(worknode),
                          "prerequisites": [entry["worknode_id"] for entry in worknode["prerequisites"]],
                          "wake": worknode.get("state_history", [{}])[-1].get("wake", []),
                          "units": len(group), "chars_raw": chars_raw,
                          "chars_deduped": chars, "context_chars": len(packet_text),
                          "depends_on": sorted(edges[worknode_id]),
                          "status": worknode["status"], "check_only": bool(plan.get("check_scripts")),
                          "native_gate": gated, "plan_only": plan_text,
                          "binding_references": {
                              "resolved": statuses["resolved"], "heading_only": statuses["heading_only"],
                              "missing": statuses["missing"], "owner_passages": len(binding["passages"]),
                              "owner_passage_chars": sum(passage_cost(passage) for passage in binding["passages"]),
                              "cut_by_budget": len(truncated) + len(binding["cut_rules"]),
                              "flagged": [{"status": ref["status"], "kind": ref["kind"], "written": ref["written"],
                                           "target": ref["target"], "named_by": ref["named_by"]}
                                          for ref in binding["refs"] if ref["status"] != "resolved"],
                              "cut": truncated + binding["cut_rules"], "prose_cut": prose_cut,
                              "preceding_cut": preceding_cut, "lineage_flagged": lineage_flagged,
                              "open_gap": bool(gap), "budget_note": bool(note), "size_flag": bool(oversize)},
                          "cited_units": cited_receipt(index, worknode, binding,
                                                       plain_report["printed"] if round13 else None),
                          "schema_cards": schema_cards_receipt(index, worknode, binding,
                                                               plain_report["card_bytes"] if round13 else None),
                          **({"context_bytes": utf8_len(packet_text),
                              "section_bytes": section_bytes([packet_text] + [body for _, body in companions]),
                              "cuts": plain_report["cuts"],
                              "companions": [{"path": name, "bytes": utf8_len(body)} for name, body in companions]}
                             if round13 else {}),
                          "schema_prose_conflicts": schema_prose_lint(index, worknode, binding)[0],
                          **({"schema_prose_ambiguities": schema_prose_lint(index, worknode, binding)[1]}
                             if round13 else {})})
        if packet_stats is not None:
            worknodes[-1]["converted"] = packet_stats.receipt(len(packet_text))
    joined_documents = dict(known)
    joined_documents.update(built)
    journey_failures = graph_journey_problems(joined_documents, graph, build_phases(index.root), edges)
    if journey_failures:
        raise ScopeRefused("the WorkGraph's journeys fail journey-targets, journey-cycle or journey-phase, so no file is "
                           "written: " + "; ".join(journey_failures))
    for target, body in pending:
        target.write_text(zlib.decompress(body).decode("utf-8"), encoding="utf-8")
    context_only: dict[str, dict[str, Any]] = {}
    for unit_id, value in coverage.items():
        if value != "excluded:contract_only":
            continue
        outside = [other for other in index.context_carriers(unit_id) if not coverage.get(other, "").startswith("WN-")]
        live = live_requirements(index, unit_id)
        not_built = index.not_built_statement(unit_id)
        external = [{"worknode_id": other, "path": str(path), "content_sha256": content_sha256(known[other]),
                     "context_sha256": sha256_bytes(packet.encode("utf-8"))}
                    for other, (path, packet) in sorted(external_packets.items())
                    if carries_unit(packet, unit_id, live)]
        status = ("carried" if carried.get(unit_id) else "carried_by_pinned_worknode" if external
                  else "no_live_requirements" if not live or not_built else "no_carrier")
        context_only[unit_id] = {"status": status, "carried_by": carried.get(unit_id, []),
                                 "carried_by_pinned_worknodes": external, "related_build_units_outside_scope": outside,
                                 "live_requirements": live}
        if not_built:
            context_only[unit_id]["not_built"] = not_built
    uncovered = sorted((unit_id for unit_id, entry in context_only.items() if entry["status"] == "no_carrier"),
                       key=index.order.__getitem__)
    uncovered_detail = [uncovered_entry(index, unit_id, context_only[unit_id]) for unit_id in uncovered]
    retirement_findings = [finding for doc in sorted(index.owner_rules.by_doc)
                           for finding in index.owner_rules.retirement_findings(doc)]
    new_document_notes = index.owner_rules.new_document_notes()
    states = collections.Counter(entry["status"] for entry in context_only.values())
    gaps = {key: sum(entry["binding_references"][key] for entry in worknodes)
            for key in ("resolved", "heading_only", "missing", "cut_by_budget")}
    marked = {key: sum(entry["binding_references"][key] for entry in worknodes) for key in ("open_gap", "budget_note", "size_flag")}
    lineage_units = sum(len(entry["binding_references"]["lineage_flagged"]) for entry in worknodes)
    lineage_worknodes = sum(1 for entry in worknodes if entry["binding_references"]["lineage_flagged"])
    updates, unresolved, leftover_links = regroup_leftovers(list(update_paths or []), holds, regrouped_ids(graph, coverage),
                                                           link_folder)
    host_fields = hosts.receipt()
    t3_waiting_fails = bool(t3_waiting_entries) and bool(BUILT_SET.fullmatch(str(scope["set"])))
    if t3_tags is not None and t3_references is not None:
        for area in t3_scope_areas(scope_unit_ids(index, scope), t3_tags):
            t3_references.digest(area)
    receipt = {
        "receipt_id": f"{compile_id}:workgraph_construction",
        "compile_id": compile_id,
        "stage": "workgraph_construction",
        "set": scope["set"],
        "status": "fail" if cycles or uncovered or unresolved or t3_waiting_fails or t3_refused_entries else "pass",
        "summary": f"{len(worknodes)} WorkNodes from {sum(1 for value in coverage.values() if value.startswith('WN-'))} "
                   f"product units; {sum(1 for value in coverage.values() if value.startswith('excluded'))} excluded; "
                   f"{sum(len(targets) for targets in edges.values())} edges; {len(cycles)} cycles; "
                   f"{len(context_only)} context-only ({states['carried']} carried, "
                   f"{states['carried_by_pinned_worknode']} carried by a pinned WorkNode outside the compile, "
                   f"{states['no_live_requirements']} no live requirements, "
                   f"{states['no_carrier']} with no carrier: the receipt fails on them); {len(retirement_findings)} unresolved retirement notes; "
                   f"{gaps['resolved']} binding references resolved, {gaps['heading_only']} heading only, "
                   f"{gaps['missing']} resolving to nothing, {gaps['cut_by_budget']} cut by budget; "
                   f"{marked['open_gap']} WorkNodes with an open context gap, {marked['budget_note']} with a budget note, "
                   f"{marked['size_flag']} size-flagged; {lineage_units} units in {lineage_worknodes} WorkNodes flagged for "
                   f"lineage cuts; creative_prefill " + ", ".join(f"{value} {count}" for value, count in sorted(
                       collections.Counter(entry["creative_prefill"] for entry in worknodes).items()))
                   + f"; {sum(len(entry['prerequisites']) for entry in worknodes)} prerequisite links in "
                     f"{sum(1 for entry in worknodes if entry['prerequisites'])} WorkNodes; "
                     f"{sum(1 for entry in worknodes if entry['wake'])} blocked WorkNodes with a wake "
                     f"({sum(1 for entry in worknodes for wake in entry['wake'] if wake['kind'] == 'deferred_criteria')} "
                     f"deferred_criteria); {sum(1 for entry in worknodes if entry['design_source'])} with design_source; "
                     f"{len(updates)} leftover entries updated for regrouping, {len(unresolved)} unresolved; host table "
                     f"{host_fields['host_table']}; registers_in "
                     f"{'skipped (--skip-registers-in on)' if skip_registers_in else 'counted (--skip-registers-in off)'}",
        "plan_head": head,
        "cycles": cycles,
        "mention_links": mention_links(index, planned, coverage, edges),
        "worknodes": worknodes,
        "coverage": coverage,
        "context_only": context_only,
        "uncovered_requirements": uncovered,
        "uncovered_detail": uncovered_detail,
        "findings": retirement_findings,
        "retirement_notes_new_documents": {
            "count": len(new_document_notes), "documents": sorted({finding["note"].split(":", 1)[0]
                                                                   for finding in new_document_notes}),
            "finding_ids": [finding["finding_id"] for finding in new_document_notes]},
        "rebatched_to_break_cycles": [{"worknode_id": plan["worknode_id"], "split_from": plan["split_from"],
                                       "would_cycle_with": plan["split_toward"], "units": plan["units"]}
                                      for plan in planned if plan.get("split_from")],
        "native_gated": {unit_id: {"static_worknode": static_home.get(unit_id), "native_worknode": worknode_id,
                                   "native_criteria": index.native_obligations(unit_id)}
                         for unit_id, worknode_id in native_home.items()},
        **host_fields,
        "skip_registers_in": skip_registers_in,
        "t3_tags": {"path": str(t3_tags.path), "sha256": t3_tags.sha256} if t3_tags is not None else None,
        "t3_refs_root": str(t3_refs_root) if t3_tags is not None else None,
        "t3_refs": t3_references.record() if t3_references is not None else None,
        "t3_waiting": t3_waiting_entries,
        "t3_waiting_fails": t3_waiting_fails,
        "t3_refused": t3_refused_entries,
        "screen_catalogue": {"path": str(catalogue.path), "sha256": catalogue.sha256} if catalogue is not None else None,
        "workgraph_inputs": graph.inputs if graph is not None else [],
        "worknode_inputs": known_inputs,
        "leftover_updates": updates,
        **({"leftover_links": leftover_links} if update_paths else {}),
        "leftover_unresolved": unresolved,
        "compiled_at": stamp,
        **({"converted_plans": converted.receipt()} if converted is not None else {}),
    }
    if converted is not None:
        receipt["converted_refused"] = converted_refused
        receipt["planned_coverage"] = coverage
        receipt["coverage"] = {unit: provider for unit, provider in coverage.items()
                               if not provider.startswith("WN-") or provider in built}
        if converted_refused:
            receipt["status"] = "fail"
            receipt["summary"] += f"; {len(converted_refused)} WorkNodes refused for want of a converted copy"
    (out_dir / "compile-receipt.json").write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    return receipt


def converted_unit_spans(index: PlanIndex, unit_id: str) -> tuple[tuple[int, int], ...]:
    spans = index.__dict__.setdefault("converted_owned_spans", {})
    location = index.units[unit_id]["source_location"]
    doc = location["path"]
    if doc not in spans:
        by_unit: dict[str, list[int]] = collections.defaultdict(list)
        for number, owner in enumerate(index.references.line_owners(doc)):
            if owner:
                by_unit[owner].append(number)
        spans[doc] = {owner: tuple(line_spans(numbers)) for owner, numbers in by_unit.items()}
    if unit_id in spans[doc]:
        return spans[doc][unit_id]
    line = location.get("line") or location.get("heading_line")
    return ((line, line),) if line else ()


def converted_unit_hint(index: PlanIndex, unit_id: str) -> tuple[int, int] | None:
    spans = converted_unit_spans(index, unit_id)
    return (spans[0][0], spans[-1][1]) if spans else None


def converted_unit_quote(index: PlanIndex, unit_id: str, converted: ConvertedPlans) -> ConvertedQuote:
    if unit_id in converted.units:
        return converted.units[unit_id]
    unit = index.units[unit_id]
    location = unit["source_location"]
    doc = location["path"]
    body = index.section_bodies.get(unit_id, "")
    canon = unit["canonical_text"]
    spans = converted_unit_spans(index, unit_id)
    quotes = []
    if not body or canon[:80] not in body:
        plan = converted.plans.get(doc)
        canonical = plan.yaml_canonical(unit_id, location.get("line") or 0, canon) if plan is not None else None
        quotes.append(canonical if canonical is not None else converted.quote(doc, canon, spans))
    if body:
        lines = index.references.doc_lines(doc)
        first = index.section_starts[unit_id] + 1
        last = location["line"] - 1
        selected = [(number, lines[number - 1]) for number in range(first, last + 1)
                    if not lines[number - 1].startswith("```")]
        owned = {number for start, end in spans for number in range(max(first, start), min(last, end) + 1)}
        if all(number in owned or not line.strip() for number, line in selected):
            body_quote = converted.quote_lines(doc, selected).strip()
        else:
            body_quote = ConvertedQuote.original(body)
        quotes.append(body_quote if body_quote.text == body else ConvertedQuote.original(body))
    quote = ConvertedQuote.join(quotes, "\n\n")
    converted.units[unit_id] = quote
    return quote


def converted_unit_text(index: PlanIndex, unit_id: str, converted: ConvertedPlans) -> tuple[str, bool]:
    quote = converted_unit_quote(index, unit_id, converted)
    return quote.render(), quote.matched()


def converted_criterion(index: PlanIndex, unit_id: str, criterion: str, converted: ConvertedPlans,
                        stats: ConvertedStats) -> str:
    doc = index.units[unit_id]["source_location"]["path"]
    quote = converted.quote(doc, criterion, converted_unit_spans(index, unit_id))
    if quote.matched():
        stats.record(quote, "criterion", doc, unit_id)
        return quote.render() + criterion_suffix(criterion)
    stats.note_criterion(unit_id, doc, criterion)
    return shown_criterion(criterion)


class ConvertedHistory:
    def __init__(self, converted: ConvertedPlans, stats: ConvertedStats, doc: str, unit: str | None,
                 quote: ConvertedQuote | None = None, own: bool = False) -> None:
        self.converted = converted
        self.stats = stats
        self.doc = doc
        self.unit = unit
        self.quote = quote
        self.own = own

    def row(self, text: str, number: int, historical: bool) -> str:
        quote = self.converted.quote(self.doc, text, ((number, number),))
        if historical:
            quote = ConvertedQuote.join([ConvertedQuote("[history] "), quote], "")
        return self.stats.render(quote, "history" if historical else "owner", self.doc, self.unit, self.own)

    def body(self, marked: set[int]) -> str:
        if self.quote is None:
            raise ValueError("history body needs the quoted passage")
        parts = []
        at = 0
        for number, line in enumerate(self.quote.text.split("\n")):
            piece = self.quote.slice(at, at + len(line))
            if number in marked:
                piece = ConvertedQuote.join([ConvertedQuote("[history] "), piece], "")
            parts.append(piece)
            at += len(line) + 1
        quote = ConvertedQuote.join(parts)
        return self.stats.render(quote, "history", self.doc, self.unit, self.own)

    def current(self, number: int, current: dict[str, Any] | None) -> list[str]:
        lines = current_lines(number, current)
        if current:
            doc = current["doc"]
            quote = self.converted.quote(doc, current["text"], ((current["start"], current["end"]),))
            block = ConvertedQuote.join([ConvertedQuote("```"), quote, ConvertedQuote("```")])
            markers = self.stats.record(block, "current_owner", doc, current["unit"], whole_block=not quote.matched())
            lines[-1] = block.render(markers)
        return lines


SURFACE_FIELDS = ("validation_surfaces", "implementation_surfaces")
FENCE_FIELD = re.compile(re.escape("\u27e6") + r"line in ([a-z_]+):")
SURFACE_FILE = re.compile(r"[\w./~:@$-]+")


def unit_surfaces(index: PlanIndex, unit_id: str) -> list[tuple[str, str]]:
    unit = index.units[unit_id]
    return [(kind, str(entry)) for kind, field in (("validation", "validation_surfaces"),
                                                   ("implementation", "implementation_surfaces"))
            for entry in unit.get(field) or [] if str(entry).strip()]


def surface_files(index: PlanIndex, group: list[str]) -> set[str]:
    files = set()
    for unit_id in group:
        for _, entry in unit_surfaces(index, unit_id):
            value = entry.strip().removeprefix("./")
            if "/" in value and SURFACE_FILE.fullmatch(value):
                files.add(value)
    return files


def command_paths(index: PlanIndex, unit_id: str) -> set[str]:
    found = set()
    for _, entry in unit_surfaces(index, unit_id):
        value = entry.strip()
        if SURFACE_FILE.fullmatch(value.removeprefix("./")):
            continue
        try:
            tokens = shlex.split(value)
        except ValueError:
            tokens = value.split()
        for token in tokens:
            token = token.strip("`'\",;").removeprefix("./")
            if ("/" in token and not token.startswith(("-", "/", "~", "$")) and "://" not in token and "=" not in token
                    and SURFACE_FILE.fullmatch(token) and "." in token.rsplit("/", 1)[-1]):
                found.add(token)
    return found


def carried_read_set(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None,
                     printed: dict[str, str]) -> list[str]:
    held = set(worknode["request"]["read_set"])
    units = list(dict.fromkeys(list(worknode["context"]["source_unit_ids"]) + [
        unit_id for unit_id, state in printed.items() if state in ("full", "binding_sentence")]))
    exists = lambda path: (index.root / path).is_file()
    for unit_id in units:
        held.add(index.units[unit_id]["owner_doc"])
        held |= index.plan_paths(unit_id)
        held |= surface_files(index, [unit_id])
        held |= command_paths(index, unit_id)
        for text in unit_printed_texts(index, unit_id):
            held |= {path for path in PLAN_PATH.findall(text) if exists(path)}
    for passage in list((binding or {}).get("passages", [])) + section4_passages(index, worknode):
        held.add(passage["doc"])
        held |= {path for path in PLAN_PATH.findall(passage["text"]) if exists(path)}
    for entry in schema_citations(index, worknode, binding):
        if entry["path"] and exists(entry["path"]):
            held.add(entry["path"])
    return sorted(path for path in held if path and "://" not in path and not path.startswith("-"))


def split_packet(worknode_id: str, text: str,
                 ceiling: int = CONTEXT_CEILING_BYTES) -> tuple[str, list[tuple[str, str]]]:
    if utf8_len(text) <= ceiling:
        return text, []
    blocks = re.split(PACKET_BLOCK_START, text)
    parts: list[list[str]] = [[]]
    size = 0
    for block in blocks:
        held = utf8_len(block)
        if parts[-1] and size + held > ceiling - 1024:
            parts.append([])
            size = 0
        parts[-1].append(block)
        size += held
    if len(parts) == 1:
        return text, []
    names = [f"{worknode_id}.context-{number}.md" for number in range(2, len(parts) + 1)]
    title, line_end, rest = "".join(parts[0]).partition("\n")
    main = (title + line_end + PACKET_CONTINUED + ", ".join(names) + " (same folder); read them with this file: the "
            f"packet is over the {ceiling:,}-byte ceiling, so it continues there at a block boundary.\n" + rest)
    companions = [(name, f"# Context for {worknode_id}, continued ({name}, after {worknode_id}.context.md)\n\n"
                   + "".join(part)) for name, part in zip(names, parts[1:])]
    return main, companions


def joined_packet(folder: Path, text: str) -> str:
    title, line_end, rest = text.partition("\n")
    if not rest.startswith(PACKET_CONTINUED):
        return text
    names_line, _, body = rest.partition("\n")
    names = re.findall(r"(\S+\.context-\d+\.md)", names_line)
    held = [title + line_end + body]
    for name in names:
        companion = (folder / name).read_text(encoding="utf-8")
        held.append(companion.partition("\n\n")[2])
    return "".join(held)


PACKET_SECTION_START = re.compile(
    r"(?m)^(?=## (?:[1-9]\d*)\. (?:Decision records|Source units|Cross-plan context|Plan-wide rules|Exact tokens|"
    r"Prerequisites|T3 areas)|" + re.escape(CONVERTED_HEADING) + r")")
PACKET_BLOCK_START = re.compile(PACKET_SECTION_START.pattern + r"|^(?=### [A-Z][A-Z0-9]*-\d+[A-Za-z]? \(|"
                                r"### Owner passages |### Rules of |### Schema and registry cards )")


def section_bytes(texts: list[str]) -> dict[str, int]:
    held: dict[str, int] = collections.defaultdict(int)
    current = "title"
    for position, text in enumerate(texts):
        if position:
            header, line_end, text = text.partition("\n")
            held["companion_headers"] += utf8_len(header + line_end)
        for piece in PACKET_SECTION_START.split(text):
            match = re.match(r"## (\d+)\. ", piece)
            if match:
                current = f"section_{match.group(1)}"
            elif piece.startswith(CONVERTED_HEADING):
                current = "converted_legend"
            held[current] += utf8_len(piece)
    return dict(held)


def fence_field(run: str) -> str | None:
    match = FENCE_FIELD.search(run)
    return match.group(1) if match else None


BINDING_CUT_NOTE = " [binding sentence only: context budget]"
FRESH_CITED_HEADING = "Cited units the carried text names as the rule it follows:\n"
CARDS_TAIL_HEADING = "### Schema and registry cards for citations whose citing text has no unit block above\n"


def utf8_len(text: str) -> int:
    return len(text.encode("utf-8"))


RUN_EXCERPT = re.compile("\u201c([^\u201d]+)\u201d")


def run_probe(run: str, least: int = 3) -> str:
    match = RUN_EXCERPT.search(run)
    if match is None:
        return ""
    words = match.group(1).removesuffix("\u2026").split()
    complete = not match.group(1).endswith("\u2026")
    return " ".join(words) if words and (len(words) >= least or complete) else ""


def run_complete(run: str) -> bool:
    match = RUN_EXCERPT.search(run)
    return bool(match) and not match.group(1).endswith("\u2026")


def find_words(tokens: list[str], words: list[str]) -> int | None:
    if not words:
        return None
    size = len(words)
    first = words[0]
    for position, token in enumerate(tokens):
        if token == first and tokens[position:position + size] == words:
            return position
    return None


def binding_sentence(index: PlanIndex, unit_id: str, needles: Iterable[str] = ()) -> tuple[str, int]:
    location = index.units[unit_id]["source_location"]
    text = " ".join(index.text(unit_id).split())
    sentences = [sentence for sentence in re.split(r"(?<=[.;!?])\s+", text) if sentence.strip()] or [text]
    wanted = [needle for needle in needles if needle]
    chosen = next((sentence for sentence in sentences if any(needle in sentence for needle in wanted)), None)
    if chosen is None:
        chosen = next((sentence for sentence in sentences if BINDING_VERB.search(sentence)), sentences[0])
    doc = location["path"]
    lines = index.references.doc_lines(doc) if doc.endswith(".md") else []
    probe = " ".join(chosen.split()[:6])
    line = next((number for start, end in converted_unit_spans(index, unit_id) for number in range(start, end + 1)
                 if 0 < number <= len(lines) and probe and probe in " ".join(lines[number - 1].split())), None)
    return chosen, line or location.get("heading_line") or location.get("line") or 0


class ContextRenderer:
    def __init__(self, index: PlanIndex, budget: int, converted: ConvertedPlans | None = None,
                 stats: ConvertedStats | None = None, round12: bool = True, cards: bool = False,
                 round13: bool = False) -> None:
        self.index = index
        self.budget = budget
        self.converted = converted
        self.round12 = round12
        self.cards = cards
        self.round13 = round13
        self.printed: dict[str, str] = {}
        self.card_bytes: dict[str, int] = {}
        self.cuts: list[dict[str, Any]] = []
        self.decisions: dict[str, str] | None = None
        self.cut_optional = False
        self.pool_left = 0
        self.trials: list[tuple[str, int]] = []
        self.replay_until: int | None = None
        self.replayed = 0
        self.pending_runs: list[tuple[str, str | None, tuple[str, ...], str, str]] = []
        self.stats = stats if stats is not None else ConvertedStats()
        self.used = 0
        self.heads: list[str] = []
        self.truncated: list[str] = []
        self.prose_cut: list[str] = []
        self.preceding_cut: list[str] = []
        self.printed_spans: dict[tuple[str, int, int], str] = {}
        self.surface_fence: dict[str, tuple[str, str | None, tuple[str, ...]]] = {}
        self.card_entries: list[dict[str, Any]] = []
        self.carded_keys: set[str] = set()
        self.card_worknode: dict[str, Any] | None = None
        self.card_binding: dict[str, Any] | None = None

    def snapshot(self) -> tuple[Any, ...]:
        return (self.used, list(self.heads), list(self.truncated), list(self.prose_cut), list(self.preceding_cut),
                dict(self.printed_spans), dict(self.surface_fence), set(self.carded_keys), dict(self.card_bytes),
                dict(self.printed), list(self.cuts), list(self.pending_runs))

    def restore(self, held: tuple[Any, ...]) -> None:
        (self.used, self.heads, self.truncated, self.prose_cut, self.preceding_cut, self.printed_spans,
         self.surface_fence, self.carded_keys, self.card_bytes, self.printed, self.cuts, self.pending_runs) = held

    def record_runs(self, doc: str, legend: str | None, runs: tuple[str, ...], disposition: str, unit_id: str) -> None:
        if self.round13 and self.converted is not None and disposition != "printed" and runs:
            self.pending_runs.append((doc, legend, tuple(runs), disposition, unit_id))
        else:
            self.stats.record_after_fence(doc, legend, runs, disposition)

    def reconcile_runs(self, sections: list[str]) -> list[str]:
        if not self.pending_runs:
            return sections
        stripped = [" ".join(strip_converted_labels(section).split()) for section in sections]
        for doc, legend, runs, disposition, unit_id in self.pending_runs:
            printed: list[str] = []
            dropped: list[str] = []
            duplicate: list[str] = []
            own = next((number for number, section in enumerate(sections) if section.startswith(f"### {unit_id} (")),
                       None)
            for run in runs:
                if RUN_EXCERPT.search(run) and any(run.strip() in section for section in sections):
                    duplicate.append(run)
                    continue
                probe = run_probe(run)
                target = None
                if probe:
                    if own is not None and probe in stripped[own]:
                        target = own
                    else:
                        target = next((number for number, text in enumerate(stripped) if probe in text), None)
                if target is None:
                    dropped.append(run)
                    continue
                sections[target] = sections[target].rstrip("\n") + "\n" + run.lstrip("\n") + "\n"
                printed.append(run)
            if printed:
                self.stats.record_after_fence(doc, legend, tuple(printed), "printed")
            if dropped:
                self.stats.record_after_fence(doc, legend, tuple(dropped), disposition)
            if duplicate:
                self.stats.record_after_fence(doc, legend, tuple(duplicate), "labelled_elsewhere")
        self.pending_runs = []
        return sections

    def card_lines_for(self, unit_id: str | None) -> list[str]:
        if not self.cards or self.card_worknode is None:
            return []
        lines: list[str] = []
        for entry in self.card_entries:
            if entry["key"] in self.carded_keys or (unit_id is not None and unit_id not in entry["citers"]):
                continue
            self.carded_keys.add(entry["key"])
            held = self.card_text(entry)
            if held:
                self.card_bytes[entry["key"]] = utf8_len("\n".join(held) + "\n")
                lines.extend(held)
        return lines

    def card_text(self, entry: dict[str, Any]) -> list[str]:
        held = schema_card_lines(self.index, entry, self.card_worknode, self.card_binding)
        if not held or not self.round13 or entry["kind"] != "inline" or not entry.get("span"):
            return held
        doc, start, end = entry["span"]
        first = self.span_printed(doc, ("x", [start, end], set()))
        source_lines = self.index.references.doc_lines(doc)[start - 1:end]
        if first is not None or self.printed.get(entry["cited_by"]) == "full" or len(source_lines) > 60:
            where = f"printed above in {entry['cited_by']}" if first is None else f"printed above before {first}"
            return held + [f"Exact text of this inline schema: {doc} L{start}-L{end}, {where}."]
        if self.converted is None:
            return held + [f"Exact text ({doc} L{start}-L{end}):", "```json"] + source_lines + ["```"]
        quote = self.converted.quote_lines(doc, list(zip(range(start, end + 1), source_lines)))
        shown = self.stats.render(quote, "schema_card", doc, entry["cited_by"])
        return held + [f"Exact text ({doc} L{start}-L{end}):", "```json", shown, "```"]

    def cut_block(self, unit_id: str, saved: SavedContextHeading | None = None) -> str:
        self.truncated.append(unit_id)
        self.after_fence(unit_id, "dropped_not_printed")
        self.printed[unit_id] = "binding_sentence"
        doc = self.index.units[unit_id]["source_location"]["path"]
        needles = [token for entry in self.card_entries if unit_id in entry["citers"] for token in [entry["key"]]]
        sentence, line = binding_sentence(self.index, unit_id, needles)
        self.cuts.append({"unit": unit_id, "anchor": f"{doc}:L{line}", "disposition": "binding_sentence",
                          "where": LOOKUP_COMMAND.format(unit=unit_id)})
        lines = [self.heading(unit_id, BINDING_CUT_NOTE).rstrip("\n")]
        prefix = f"Binding sentence ({doc}:L{line}): "
        if self.converted is None:
            lines.append(prefix + sentence)
        else:
            spans = ((line, line),) if line else converted_unit_spans(self.index, unit_id)
            quote = ConvertedQuote.join([ConvertedQuote(prefix), self.converted.quote(doc, sentence, spans)], "")
            lines.append(self.stats.render(quote, "binding_sentence", doc, unit_id))
        lines.append(f"Its full text: `{LOOKUP_COMMAND.format(unit=unit_id)}`")
        lines.extend(self.card_lines_for(unit_id))
        block = "\n".join(lines) + "\n"
        return saved.apply(block) if saved else block

    def budgeted_block(self, unit_id: str, role: str) -> str:
        if self.decisions is not None and self.replay_until is not None and self.replayed >= self.replay_until:
            self.decisions = None
        if self.decisions is not None:
            self.replayed += 1
            return self.cut_block(unit_id) if self.decisions.get(unit_id) == "binding_sentence" else self.block(
                unit_id, False, role)
        if self.cut_optional:
            return self.cut_block(unit_id)
        before = self.snapshot()
        full = self.block(unit_id, False, role)
        after_full = self.snapshot()
        self.restore(before)
        cut = self.cut_block(unit_id)
        extra = utf8_len(full) - utf8_len(cut)
        self.trials.append((unit_id, extra))
        if extra <= self.pool_left:
            self.pool_left -= max(extra, 0)
            self.restore(after_full)
            return full
        return cut

    def heading(self, unit_id: str, note: str = "") -> str:
        unit = self.index.units[unit_id]
        return (f"### {unit_id} ({unit['owner_doc'].removeprefix('Plans/')}, {unit['unit_type']}, "
                f"criteria {self.index.criteria_state(unit_id)}){note}\n{unit['source_location']['heading']}\n")

    def consumer_heading(self, unit_id: str, note: str = "") -> str:
        self.after_fence(unit_id, "dropped_not_printed")
        return self.heading(unit_id, note)

    def after_fence(self, unit_id: str, disposition: str) -> tuple[str, ...]:
        if self.converted is None:
            return ()
        legend, runs = self.converted.after_unit_fence(self.index, unit_id)
        doc = self.index.units[unit_id]["source_location"]["path"]
        self.record_runs(doc, legend, runs, disposition, unit_id)
        return runs

    def fence_parts(self, unit_id: str) -> tuple[str, str | None, tuple[str, ...], tuple[str, ...]]:
        doc = self.index.units[unit_id]["source_location"]["path"]
        if self.converted is None:
            return doc, None, (), ()
        legend, runs = self.converted.after_unit_fence(self.index, unit_id)
        if not self.round12:
            return doc, legend, runs, ()
        other = tuple(run for run in runs if fence_field(run) not in SURFACE_FIELDS)
        surface = tuple(run for run in runs if fence_field(run) in SURFACE_FIELDS)
        return doc, legend, other, surface

    def stash_surface_fence(self, unit_id: str, disposition: str) -> tuple[str, ...]:
        doc, legend, other, surface = self.fence_parts(unit_id)
        if self.converted is not None:
            self.record_runs(doc, legend, other, disposition, unit_id)
            self.surface_fence[unit_id] = (doc, legend, surface)
        return other

    def with_after_fence(self, unit_id: str, quote: ConvertedQuote) -> ConvertedQuote:
        canonical = self.index.units[unit_id]["canonical_text"]
        runs = self.stash_surface_fence(
            unit_id, "printed" if canonical.strip() and quote.text.strip() else "dropped_not_printed")
        if not runs or not canonical.strip() or not quote.text.strip():
            return quote
        at = quote.text.find(canonical)
        if at >= 0:
            end = at + len(canonical.rstrip("\n"))
            line_end = quote.text.find("\n", end)
            at = len(quote.text) if line_end < 0 else line_end
        else:
            at = len(quote.text.rstrip("\n"))
        return ConvertedQuote(quote.text, quote.labels + [(at, "".join(runs))], quote.spans)

    def span_printed(self, doc: str, block: tuple[str, list[int], set[int]]) -> str | None:
        return self.printed_spans.get((doc, block[1][0], block[1][-1])) if block[0] else None

    def preceding_lines(self, unit_id: str, doc: str, preceding: tuple[str, list[int], set[int]],
                        shared: bool = False) -> list[str]:
        text, numbers, historical = preceding
        if not text:
            return []
        span = f"{doc} L{numbers[0]}-L{numbers[-1]}"
        first = self.span_printed(doc, preceding)
        if first is not None:
            return [f"{'Shared section text' if shared else 'Text before'} {unit_id}: the same {span} text as "
                    f"printed above before {first}."]
        self.printed_spans[(doc, numbers[0], numbers[-1])] = unit_id
        header = (f"Section text shared by the units under its heading, before {unit_id} ({span}):" if shared
                  else f"Text before {unit_id} in its section ({span}):")
        if self.converted is None:
            return [header, text]
        lines = self.index.references.doc_lines(doc)
        pieces = []
        for number in numbers:
            piece = self.converted.quote(doc, lines[number - 1], ((number, number),))
            if number in historical and lines[number - 1].strip():
                piece = ConvertedQuote.join([ConvertedQuote("[history] "), piece], "")
            pieces.append(piece)
        shown = self.stats.render(ConvertedQuote.join(pieces).strip(), "preceding", doc, unit_id)
        return [header, shown]

    def surfaces_lines(self, unit_id: str, doc: str, surfaces: list[tuple[str, str]]) -> list[str]:
        stashed = self.surface_fence.pop(unit_id, None)
        if not surfaces:
            if stashed is not None:
                held_doc, legend, runs = stashed
                self.record_runs(held_doc, legend, runs, "dropped_not_printed", unit_id)
            return []
        lines = [f"Surfaces of {unit_id}:"]
        if self.converted is None:
            lines.extend(f"- {kind}: {entry}" for kind, entry in surfaces)
            return lines
        pieces = []
        for kind, entry in surfaces:
            quote = self.converted.quote(doc, entry, converted_unit_spans(self.index, unit_id))
            pieces.append(ConvertedQuote.join([ConvertedQuote(f"- {kind}: "), quote], ""))
        lines.append(self.stats.render(ConvertedQuote.join(pieces), "surfaces", doc, unit_id))
        if stashed is not None:
            held_doc, legend, runs = stashed
            self.stats.record_after_fence(held_doc, legend, runs, "printed")
            lines.extend(run.lstrip("\n") for run in runs)
        return lines

    def delta_lines(self, head: str, unit_id: str, own: bool) -> tuple[list[str], list[str]]:
        lines = [f"Same text as {head}, except:"]
        if self.converted is None:
            pairs = (self.index.text_cost.expanded_changes(head, unit_id) if self.round12
                     else self.index.text_cost.changes(head, unit_id))
            lines.extend(f"- `{old}` -> `{new}`" for old, new in pairs)
            return lines, [new for _, new in pairs]
        previous = converted_unit_quote(self.index, head, self.converted)
        current = converted_unit_quote(self.index, unit_id, self.converted)
        previous_doc = self.index.units[head]["source_location"]["path"]
        current_doc = self.index.units[unit_id]["source_location"]["path"]
        if own and not current.matched():
            self.stats.render(current, "unit", current_doc, unit_id, True)
        offsets = lambda quote: [(match.start(), match.end()) for match in re.finditer(r"\S+", quote.text)]
        old_offsets, new_offsets = offsets(previous), offsets(current)
        ranges = (self.index.text_cost.expanded_ranges(head, unit_id) if self.round12
                  else self.index.text_cost.change_ranges(head, unit_id))
        retained = 0
        shown: list[str] = []
        for i1, i2, j1, j2 in ranges:
            old = previous.word_slice(i1, i2, old_offsets)
            new = current.word_slice(j1, j2, new_offsets)
            shown.append(new.text)
            retained += sum(label.count(LABEL_OPEN) for _, label in new.labels)
            old_markers = self.stats.marker_fragments(old, "unit_delta", previous_doc, head)
            new_markers = self.stats.marker_fragments(new, "unit_delta", current_doc, unit_id)
            if old_markers or new_markers:
                fragments = list(itertools.chain.from_iterable((*old_markers.values(), *new_markers.values())))
                self.stats.record_marker(fragments, subject=("unit_delta", current_doc, unit_id))
                lines.append(f"#### {NOT_CONVERTED_HEADING}")
            lines.append(f"- `{old.render()}` -> `{new.render()}`")
        self.stats.dropped_labels += sum(label.count(LABEL_OPEN) for _, label in current.labels) - retained
        return lines, shown

    def shorthand_runs(self, unit_id: str, head: str, criteria: list[str]) -> tuple[list[str], list[str]]:
        doc, legend, other, surface = self.fence_parts(unit_id)
        self.surface_fence[unit_id] = (doc, legend, surface)
        tokens = self.index.text_cost.tokens(unit_id)
        displayed = [(j1, j2) for _, _, j1, j2 in self.index.text_cost.expanded_ranges(head, unit_id) if j2 > j1]
        flat_criteria = [" ".join(strip_converted_labels(text).split()) for text in criteria]
        starts = {}
        for run in other:
            if fence_field(run) == "canonical_text":
                probe = run_probe(run, 1)
                starts[run] = find_words(tokens, probe.split()) if probe else None
        canonical: list[str] = []
        after_criteria: list[str] = []
        dropped: list[str] = []
        for run in other:
            field = fence_field(run)
            probe = run_probe(run, 1)
            if field == "canonical_text":
                start = starts[run]
                if start is None:
                    canonical.append(run)
                    continue
                complete = run_complete(run)
                end = (start + len(probe.split()) if complete else
                       min([held for held in starts.values() if held is not None and held > start] + [len(tokens)]))
                (canonical if any(j1 < end and j2 > start for j1, j2 in displayed) else dropped).append(run)
            elif field == "acceptance_criteria" and probe and any(probe in text for text in flat_criteria):
                after_criteria.append(run)
            else:
                dropped.append(run)
        self.stats.record_after_fence(doc, legend, tuple(canonical + after_criteria), "printed")
        self.record_runs(doc, legend, tuple(dropped), "dropped_shorthand", unit_id)
        return [run.lstrip("\n") for run in canonical], [run.lstrip("\n") for run in after_criteria]

    def shorthand_fence_lines(self, unit_id: str, shown: list[str]) -> list[str]:
        if self.converted is None or not self.round12:
            self.stash_surface_fence(unit_id, "dropped_shorthand")
            return []
        doc, legend, other, surface = self.fence_parts(unit_id)
        self.surface_fence[unit_id] = (doc, legend, surface)
        flat_shown = [" ".join(text.split()) for text in shown]

        def matches(run: str) -> bool:
            excerpt = re.search("\u201c([^\u201d]+)\u201d", run)
            if excerpt is None:
                return False
            words = excerpt.group(1).removesuffix("\u2026").split()[:5]
            return len(words) >= 3 and any(" ".join(words) in text for text in flat_shown)

        printed = tuple(run for run in other if matches(run))
        dropped = tuple(run for run in other if run not in printed)
        self.stats.record_after_fence(doc, legend, printed, "printed")
        self.stats.record_after_fence(doc, legend, dropped, "dropped_shorthand")
        return [run.lstrip("\n") for run in printed]

    def block(self, unit_id: str, enforce_budget: bool, role: str = "cross",
              saved: SavedContextHeading | None = None) -> str:
        unit = self.index.units[unit_id]
        cost, head = self.index.text_cost.incremental(self.heads, unit_id)
        if head is not None and self.round12 and self.index.text_cost.shorthand_whole(head, unit_id):
            head = None
            cost = len(self.index.text(unit_id))
        criteria = [criterion_text(item) for item in unit["acceptance_criteria"]
                    if not is_boilerplate(criterion_text(item))]
        criteria_chars = sum(len(item) for item in criteria)
        if saved is not None and saved.binding_cut:
            return self.cut_block(unit_id, saved)
        if self.round13 and enforce_budget and saved is None:
            return self.budgeted_block(unit_id, role)
        cut = saved.cut if saved else enforce_budget and self.used + cost + criteria_chars > self.budget
        if cut:
            self.truncated.append(unit_id)
            self.printed[unit_id] = "heading"
            self.after_fence(unit_id, "dropped_not_printed")
            heading = self.heading(unit_id, " [heading only: context budget]")
            return saved.apply(heading) if saved else heading
        prose = self.index.references.unit_prose(unit_id)[0]
        doc_of = unit["source_location"]["path"]
        surfaces = unit_surfaces(self.index, unit_id) if self.round12 else []
        surfaces_chars = sum(len(kind) + len(entry) + 4 for kind, entry in surfaces)
        empty: tuple[str, list[int], set[int]] = ("", [], set())
        preceding = self.index.references.preceding_prose(unit_id) if self.round12 else empty
        shared = self.index.references.shared_intro(unit_id) if self.round12 else empty
        preceding_chars = sum(len(block[0]) for block in (shared, preceding) if self.span_printed(doc_of, block) is None)
        note = ""
        prose_cut = saved.prose_cut if saved else (
            enforce_budget and self.used + cost + len(prose) + criteria_chars > self.budget)
        if prose and prose_cut:
            self.prose_cut.append(unit_id)
            prose = ""
            note = " [its text after the YAML block left out: context budget]"
        preceding_cut = saved.preceding_cut if saved else (
            enforce_budget and bool(preceding_chars) and self.used + cost + len(prose) + criteria_chars
            + surfaces_chars + preceding_chars > self.budget)
        if (preceding[0] or shared[0]) and preceding_cut:
            self.preceding_cut.append(unit_id)
            preceding = shared = empty
            preceding_chars = 0
            note += " [its section text before the heading left out: context budget]"
        lines = [self.heading(unit_id, note)]
        criteria_runs: list[str] = []
        doc = unit["source_location"]["path"]
        lines.extend(self.preceding_lines(unit_id, doc, shared, True))
        lines.extend(self.preceding_lines(unit_id, doc, preceding))
        own = role == "source"
        if head is None:
            self.heads.append(unit_id)
            marked = self.index.references.body_history(unit_id)
            quote = converted_unit_quote(self.index, unit_id, self.converted) if self.converted is not None else None
            if quote is not None:
                quote = self.with_after_fence(unit_id, quote)
            if marked:
                history = ConvertedHistory(self.converted, self.stats, doc, unit_id, quote, own) if self.converted else None
                lines.extend(history_text({"doc": doc, "history": marked, "text": self.index.text(unit_id), "rows": []},
                                          history))
                current = history.current if history else current_lines
                for number, entry in marked:
                    if entry["line"].lstrip().startswith("|") and entry["out"] in ("pointed", "column"):
                        lines.extend(current(number, entry.get("current")))
            else:
                lines.append(self.stats.render(quote, "unit", doc, unit_id, own) if quote is not None
                             else self.index.text(unit_id))
        else:
            delta, shown = self.delta_lines(head, unit_id, own)
            lines.extend(delta)
            if self.round13 and self.converted is not None:
                canonical_runs, criteria_runs = self.shorthand_runs(unit_id, head, criteria)
                lines.extend(canonical_runs)
            else:
                lines.extend(self.shorthand_fence_lines(unit_id, shown))
        if prose:
            shown = prose
            if self.converted is not None:
                quotes = [self.converted.quote(doc, text, (span,)) if span is not None else ConvertedQuote(text)
                          for text, span in self.index.references.prose_quotes[unit_id]]
                shown = self.stats.render(ConvertedQuote.join(quotes).strip(), "prose", doc, unit_id, own)
            lines += [f"Text of {unit_id} after its YAML block:", shown]
        if criteria:
            lines.append("Acceptance criteria:")
            if self.converted is not None:
                lines.extend(f"- {converted_criterion(self.index, unit_id, item, self.converted, self.stats)}"
                             for item in criteria)
            else:
                lines.extend(f"- {shown_criterion(item)}" for item in criteria)
        lines.extend(criteria_runs)
        lines.extend(self.surfaces_lines(unit_id, doc, surfaces))
        self.printed[unit_id] = "full"
        lines.extend(self.card_lines_for(unit_id))
        self.used += cost + len(prose) + criteria_chars + surfaces_chars + preceding_chars
        block = "\n".join(lines) + "\n"
        return saved.apply(block) if saved else block


def prioritised_neighbours(index: PlanIndex, context: dict[str, Any], coverage: dict[str, str],
                           named: set[str] | frozenset[str] = frozenset()) -> list[str]:
    sources = context["source_unit_ids"]
    fan_in = collections.Counter()
    for unit_id in sources:
        for target in index.mentions[unit_id]:
            fan_in[target] += 1
    candidates = context["depends_outside_ids"] + context["owner_contract_ids"]
    in_compile = lambda unit_id: coverage.get(unit_id, "").startswith("WN-")
    return sorted(candidates, key=lambda unit_id: (unit_id not in named, in_compile(unit_id), -fan_in[unit_id],
                                                   index.units[unit_id]["gui_related"], index.order[unit_id]))


def converted_bound_passage(converted: ConvertedPlans, passage: dict[str, Any]) -> ConvertedQuote:
    doc, text = passage["doc"], passage["text"]
    if passage.get("rows"):
        return converted.quote_lines(doc, zip([passage["table"]] + passage["rows"], text.split("\n"), strict=True))
    numbers = passage.get("quote_numbers") or passage.get("numbers")
    if numbers and doc in converted.plans:
        plan = converted.plans[doc]
        if len(set(numbers)) == len(numbers) and all(1 <= number <= len(plan.lines) for number in numbers):
            pieces = [(number, plan.lines[number - 1]) for number in numbers]
            quote = converted.quote_lines(doc, pieces).strip()
            if quote.text == text:
                return quote
            pieces = [(number, line.strip()) for number, line in pieces]
            quote = converted.quote_lines(doc, pieces).strip()
            if quote.text == text:
                return quote
    return converted.quote(doc, text, ((passage["start"], passage["end"]),))


def render_owner_passages(index: PlanIndex, binding: dict[str, Any],
                          whole_units: set[str], converted: ConvertedPlans | None = None,
                          stats: ConvertedStats | None = None) -> tuple[list[str], list[tuple[str, int]]]:
    held_stats = stats if stats is not None else ConvertedStats()
    sections = ["### Owner passages the source units name (exact text, kept whole)\n"]
    sizes: list[tuple[str, int]] = []
    criteria_shown: set[str] = set()
    for passage in binding["passages"]:
        owners = [unit_id for unit_id in [passage.get("owner")] + passage.get("lineage", []) if unit_id]
        where = f"{passage['doc'].removeprefix('Plans/')} > {passage['heading']} [{binding_passage_ref(passage)}]"
        header = f"#### {where}" + (f" (owner {', '.join(owners)})" if owners else " (no owning unit)") + "\n"
        named_line = f"Named by {', '.join(passage['named_by'])} as \"{passage['written']}\"."
        if converted is not None:
            doc = passage["doc"]
            owner = owners[0] if owners else None
            if passage.get("history"):
                quote = None if passage.get("rows") else converted_bound_passage(converted, passage)
                history = ConvertedHistory(converted, held_stats, doc, owner, quote)
                lines = [named_line] + history_text(passage, history)
            else:
                quote = converted_bound_passage(converted, passage)
                lines = [named_line, held_stats.render(quote, "owner", doc, owner)]
        else:
            lines = [named_line] + (history_text(passage) if passage.get("history") else [passage["text"]])
        for unit_id in owners:
            if unit_id in whole_units or unit_id in criteria_shown:
                continue
            criteria_shown.add(unit_id)
            if converted is not None:
                criteria = [converted_criterion(index, unit_id, record["criterion"], converted, held_stats)
                            for record in index.acceptance[unit_id] if not is_boilerplate(record["criterion"])]
            else:
                criteria = [shown_criterion(record["criterion"]) for record in index.acceptance[unit_id]
                            if not is_boilerplate(record["criterion"])]
            if criteria:
                lines.append(f"Acceptance criteria of {unit_id} ({index.units[unit_id]['owner_doc']}):")
                lines.extend(f"- {item}" for item in criteria)
        body = "\n".join(lines) + "\n"
        sections += [header, body]
        sizes.append((binding_passage_ref(passage), len(header) + len(body)))
    return sections, sizes


CITE_CUE = re.compile(
    r"\b(under|per|follows?|following|adopt\w*|govern\w*|bound by|registered in|recorded by|as recorded|"
    r"supersed\w*|in full)\b", re.I)
ANCHOR_CITE = re.compile(r"Plans/[\w./-]+\.md#([A-Z][A-Z0-9]{0,7}-\d{2,4}[A-Z]?)")
DOC_CITE = re.compile(r"registered in\s+`?(Plans/[\w./-]+\.md)`?", re.I)


def planned_units(index: PlanIndex, worknode: dict[str, Any]) -> list[str]:
    context = worknode["context"]
    held = (list(context["source_unit_ids"]) + list(context["depends_outside_ids"])
            + list(context["owner_contract_ids"])
            + [ref["decision_id"] for ref in worknode["decision_records"] if ref["source"] == "decision_log"]
            + [unit_id for unit_id in context["plan_wide_rule_ids"] if unit_id in index.units])
    return list(dict.fromkeys(unit_id for unit_id in held if unit_id in index.units))


SCHEMA_CITE = re.compile(r"Plans/[\w./-]+\.schema\.json(?:#[^\s,;)\]`\"']*)?")
REGISTRY_CITE = re.compile(r"Plans/[\w./-]*registry[\w./-]*\.json")
INLINE_JSON = re.compile(r"```json\s*\n(.*?)```", re.S)
DEF_MENTION = re.compile(r"(?:\$defs[./]|#/\$defs/|\bdefinitions/)([A-Za-z_][\w-]*)")
NAMED_IDENT = re.compile(r"`([A-Za-z_][\w.:@/-]*)`|\b([a-z][a-z0-9]*(?:_[a-z0-9]+)+)\b|\b([A-Z][a-z0-9]+(?:[A-Z][a-z0-9]*)+)\b")
JSON_SPACE = re.compile(r"[ \t\n\r]*")
JSON_DECODER = json.JSONDecoder()
STANDARD_PREFIXES = {"SHA", "ISO", "RFC", "UTF", "CRC", "FNV", "IEEE", "ECMA", "BLAKE", "TLS", "HTTP", "UUID", "X"}
RETENTION_CODE = re.compile(r"[A-Z][A-Z0-9]*-\d+[DHMYW]")
ROW_ID = re.compile(r"[A-Z]\d+-\d+")
LOOKUP_COMMAND = "python3 scripts/pm-worknode-compile.py --root <plans> lookup {unit}"
BINDING_VERB = re.compile(
    r"\b(?:must|never|only|shall|requires?|refuses?|rejects?|owns?|binds?|supersedes?|adopts?|uses|is the|are the|"
    r"defines?|registers?|keeps?|carries|records?)\b", re.I)
SCHEMA_SUMMARY_KEYS = {
    "$schema", "$id", "$comment", "title", "description", "examples", "default", "type", "properties", "required",
    "additionalProperties", "$ref", "const", "enum", "minLength", "maxLength", "minimum", "maximum", "exclusiveMinimum",
    "exclusiveMaximum", "minItems", "maxItems", "minProperties", "maxProperties", "pattern", "items", "oneOf", "anyOf",
    "allOf", "if", "then", "else", "not", "format", "uniqueItems", "$defs", "definitions", "propertyNames",
    "patternProperties", "dependentRequired", "contentEncoding", "contentMediaType", "multipleOf", "unevaluatedProperties",
    "prefixItems", "contains", "minContains", "maxContains", "x-pm-notes", "deprecated", "readOnly", "writeOnly"}
SCHEMA_LIMITS = ("minLength", "maxLength", "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "minItems",
                 "maxItems", "minProperties", "maxProperties", "minContains", "maxContains", "multipleOf")


SCHEMA_DOCUMENTS_KEPT = 32


def schema_document(index: PlanIndex, path: str) -> tuple[Any, dict[tuple[Any, ...], tuple[int, int]], str | None]:
    cache = index.__dict__.setdefault("schema_document_cache", collections.OrderedDict())
    digests = index.__dict__.setdefault("schema_document_digests", {})
    if path in cache:
        cache.move_to_end(path)
        return cache[path]
    target = index.root / path
    if not target.is_file():
        held = (None, {}, "not_defined_in_plans")
    else:
        try:
            text = target.read_text(encoding="utf-8")
            digest = sha256_bytes(text.encode("utf-8"))
            if digests.setdefault(path, digest) != digest:
                raise ValueError(f"{path} changed during the compile")
            spans = index.__dict__.setdefault("schema_spans", {})
            if path not in spans:
                spans[path] = LazySpans(target, digest, index.__dict__.setdefault("schema_texts", SchemaTexts()))
            held = (json.loads(text, parse_constant=reject_json_constant), spans[path], None)
        except (OSError, UnicodeDecodeError, ValueError, IndexError, RecursionError):
            held = (None, {}, "unparseable")
    cache[path] = held
    while len(cache) > SCHEMA_DOCUMENTS_KEPT:
        cache.popitem(last=False)
    return held


def reject_json_constant(name: str) -> Any:
    raise ValueError(f"{name} is not JSON")


SCHEMA_TEXT_BYTES_KEPT = 8_000_000


class SchemaTexts:
    def __init__(self) -> None:
        self.held: collections.OrderedDict[Path, tuple[str, array.array]] = collections.OrderedDict()
        self.size = 0

    def load(self, path: Path, digest: str) -> tuple[str, array.array] | None:
        if path in self.held:
            self.held.move_to_end(path)
            return self.held[path]
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        if sha256_bytes(text.encode("utf-8")) != digest:
            return None
        starts = array.array("q", [0])
        starts.extend(itertools.accumulate(len(line) + 1 for line in text.split("\n")[:-1]))
        self.held[path] = (text, starts)
        self.size += sys.getsizeof(text) + sys.getsizeof(starts)
        while self.size > SCHEMA_TEXT_BYTES_KEPT and len(self.held) > 1:
            _, (old_text, old_starts) = self.held.popitem(last=False)
            self.size -= sys.getsizeof(old_text) + sys.getsizeof(old_starts)
        return self.held[path]


class LazySpans:
    def __init__(self, path: Path, digest: str, texts: SchemaTexts) -> None:
        self.path = path
        self.digest = digest
        self.texts = texts
        self.offsets: dict[tuple[Any, ...], tuple[int, int]] = {}
        self.scanned: set[tuple[Any, ...]] = set()
        self.lines: dict[tuple[Any, ...], tuple[int, int] | None] = {}

    def __bool__(self) -> bool:
        return True

    def get(self, path: tuple[Any, ...], default: Any = None) -> Any:
        if path not in self.lines:
            loaded = self.texts.load(self.path, self.digest)
            place = self.locate(loaded[0], path) if loaded is not None else None
            self.lines[path] = None if place is None else (bisect.bisect_right(loaded[1], place[0]),
                                                            bisect.bisect_right(loaded[1], place[1] - 1))
        held = self.lines[path]
        return default if held is None else held

    def locate(self, text: str, path: tuple[Any, ...]) -> tuple[int, int] | None:
        if () not in self.offsets:
            try:
                begin = JSON_SPACE.match(text, 0).end()
                self.offsets[()] = (begin, JSON_DECODER.raw_decode(text, begin)[1])
            except (ValueError, IndexError, RecursionError):
                return None
        depth = len(path)
        while path[:depth] not in self.offsets:
            depth -= 1
        for step in range(depth, len(path)):
            parent = path[:step]
            if parent in self.scanned:
                return None
            try:
                self.scan(text, parent)
            except (ValueError, IndexError, RecursionError):
                return None
            if path[:step + 1] not in self.offsets:
                return None
        return self.offsets[path]

    def scan(self, text: str, parent: tuple[Any, ...]) -> None:
        self.scanned.add(parent)
        position = self.offsets[parent][0]
        char = text[position]
        if char not in "{[":
            return
        close = "}" if char == "{" else "]"
        position = JSON_SPACE.match(text, position + 1).end()
        number = 0
        while text[position] != close:
            if char == "{":
                key, position = json.decoder.scanstring(text, position + 1)
                position = JSON_SPACE.match(text, JSON_SPACE.match(text, position).end() + 1).end()
                child: Any = key
            else:
                child, number = number, number + 1
            after = JSON_DECODER.raw_decode(text, position)[1]
            self.offsets[parent + (child,)] = (position, after)
            position = JSON_SPACE.match(text, after).end()
            if text[position] == ",":
                position = JSON_SPACE.match(text, position + 1).end()


def schema_trouble(index: PlanIndex, path: str) -> str | None:
    cache = index.__dict__.setdefault("schema_trouble_cache", {})
    if path not in cache:
        cache[path] = schema_document(index, path)[2]
    return cache[path]


def schema_file(index: PlanIndex, path: str) -> tuple[Any, str | None]:
    document, _, trouble = schema_document(index, path)
    return document, trouble


def pointer_path(pointer: str | None) -> tuple[Any, ...] | None:
    held: list[Any] = []
    for token in (pointer.split("/")[1:] if pointer else []):
        held.append(token.replace("~1", "/").replace("~0", "~"))
    return tuple(held)


def pointer_node(document: Any, pointer: str | None) -> Any:
    node = document
    for token in pointer_path(pointer) or ():
        if isinstance(node, dict) and token in node:
            node = node[token]
        elif isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and int(token) < len(node):
            node = node[int(token)]
        else:
            return None
    return node


def spans_path(document: Any, pointer: str | None) -> tuple[Any, ...]:
    node = document
    held: list[Any] = []
    for token in pointer_path(pointer) or ():
        if isinstance(node, list):
            held.append(int(token))
            node = node[int(token)]
        else:
            held.append(token)
            node = node[token]
    return tuple(held)


def parse_schema_cite(raw: str) -> tuple[str, str | None]:
    path, _, pointer = raw.partition("#")
    pointer = pointer.rstrip(".,;") or None
    if pointer and not pointer.startswith("/"):
        pointer = "/" + pointer.replace(".", "/") if pointer.startswith("$defs") else pointer
    return path, pointer


def span_text(spans: dict[tuple[Any, ...], tuple[int, int]], path: tuple[Any, ...]) -> str:
    held = spans.get(path)
    if held is None:
        return ""
    return f"L{held[0]}" if held[0] == held[1] else f"L{held[0]}-L{held[1]}"


def compact_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(", ", ": "))


def boolean_schema_summary(node: bool) -> str:
    return "true: any value allowed" if node else "false: no value allowed"


def condition_summary(node: Any) -> str:
    if not isinstance(node, dict):
        return compact_json(node)
    parts = []
    for prop, held in (node.get("properties") or {}).items():
        if isinstance(held, dict) and "const" in held:
            parts.append(f"{prop} = {compact_json(held['const'])}")
        elif isinstance(held, dict) and "enum" in held:
            parts.append(f"{prop} in {compact_json(held['enum'])}")
        else:
            parts.append(f"{prop} matches {property_summary(held)}")
    if node.get("required"):
        parts.append("present: " + ", ".join(map(str, node["required"])))
    rest = {key: held for key, held in node.items() if key not in ("properties", "required")}
    if rest:
        parts.append(compact_json(rest))
    return "; ".join(parts) or "always"


def property_summary(node: Any, spans: dict[tuple[Any, ...], tuple[int, int]] | None = None,
                     path: tuple[Any, ...] = ()) -> str:
    if isinstance(node, bool):
        return boolean_schema_summary(node)
    if not isinstance(node, dict):
        return compact_json(node)
    if not node:
        return "any value (empty schema)"
    parts = []
    if "$ref" in node:
        parts.append(f"ref {node['$ref']}")
    if "const" in node:
        parts.append(f"const {compact_json(node['const'])}")
    if "enum" in node:
        parts.append("enum [" + ", ".join(compact_json(value) if not isinstance(value, str) else value
                                          for value in node["enum"]) + "]")
    if "type" in node:
        parts.append("type " + ("/".join(map(str, node["type"])) if isinstance(node["type"], list) else str(node["type"])))
    for field in SCHEMA_LIMITS:
        if field in node:
            unit = " characters, not UTF-8 bytes" if field in ("minLength", "maxLength") else ""
            where = span_text(spans, path + (field,)) if spans else ""
            parts.append(f"{field} {node[field]}{unit}" + (f" ({where})" if where else ""))
    for field in ("pattern", "format", "contentEncoding", "contentMediaType"):
        if field in node:
            parts.append(f"{field} {node[field]}")
    if node.get("uniqueItems"):
        parts.append("uniqueItems")
    if "items" in node:
        parts.append(f"items ({property_summary(node['items'])})")
    if "prefixItems" in node:
        parts.append("prefixItems [" + " | ".join(property_summary(item) for item in node["prefixItems"]) + "]")
    if "contains" in node:
        parts.append(f"contains ({property_summary(node['contains'])})")
    for field in ("oneOf", "anyOf"):
        if isinstance(node.get(field), list):
            parts.append(f"{field} [" + " | ".join(property_summary(item) for item in node[field]) + "]")
    if isinstance(node.get("allOf"), list):
        parts.append("allOf [" + " & ".join(property_summary(item) for item in node["allOf"]) + "]")
    if "if" in node:
        parts.append(f"if ({condition_summary(node['if'])}) then ({property_summary(node.get('then', True))})"
                     + (f" else ({property_summary(node['else'])})" if "else" in node else ""))
    if "not" in node:
        parts.append(f"not ({property_summary(node['not'])})")
    if "properties" in node or "required" in node:
        parts.append("object with required [" + ", ".join(map(str, node.get("required") or [])) + "] and properties ["
                     + ", ".join(f"{prop}: {property_summary(held)}" for prop, held in (node.get("properties") or {}).items())
                     + "]")
    if "additionalProperties" in node:
        parts.append(f"additionalProperties {property_summary(node['additionalProperties']) if isinstance(node['additionalProperties'], dict) else node['additionalProperties']}")
    for field in ("propertyNames", "patternProperties", "dependentRequired", "unevaluatedProperties"):
        if field in node:
            parts.append(f"{field} {compact_json(node[field])}")
    unhandled = sorted(key for key in node if key not in SCHEMA_SUMMARY_KEYS)
    if unhandled:
        parts.append("also " + compact_json({key: node[key] for key in unhandled}))
    return ", ".join(parts) or "only annotations: " + compact_json(node)


def object_lines(name: str, node: Any, depth: int = 0, spans: dict[tuple[Any, ...], tuple[int, int]] | None = None,
                 path: tuple[Any, ...] = ()) -> list[str]:
    indent = "  " * depth
    where = span_text(spans or {}, path)
    label = f"{name} ({where})" if where else name
    if not isinstance(node, dict):
        return [f"{indent}- {label}: {property_summary(node)}"]
    shaped = "properties" in node or "required" in node or node.get("type") == "object"
    if not shaped:
        return [f"{indent}- {label}: {property_summary(node, spans, path)}"]
    head = (f"{indent}- {label}: required [{', '.join(map(str, node.get('required') or []))}]; "
            f"additionalProperties {node.get('additionalProperties', 'not stated') if not isinstance(node.get('additionalProperties'), dict) else property_summary(node['additionalProperties'])}")
    lines = [head]
    for prop, held in (node.get("properties") or {}).items():
        child = path + ("properties", prop)
        held_where = span_text(spans or {}, child)
        if depth < 3 and isinstance(held, dict) and ("properties" in held or "required" in held):
            lines.extend(object_lines(prop, held, depth + 1, spans, child))
        else:
            lines.append(f"{indent}  - {prop}{f' ({held_where})' if held_where else ''}: "
                         f"{property_summary(held, spans, child)}")
    for field in ("oneOf", "anyOf"):
        if isinstance(node.get(field), list):
            for number, branch in enumerate(node[field]):
                lines.extend(object_lines(f"{field} branch {number + 1}", branch, depth + 1, spans, path + (field, number)))
    for number, branch in enumerate(node.get("allOf") or []):
        if isinstance(branch, dict) and "if" in branch:
            lines.extend(conditional_lines(branch, depth + 1, spans, path + ("allOf", number)))
        else:
            lines.extend(object_lines(f"allOf part {number + 1}", branch, depth + 1, spans, path + ("allOf", number)))
    if "if" in node:
        lines.extend(conditional_lines(node, depth + 1, spans, path))
    if "not" in node:
        lines.append(f"{indent}  - not ({span_text(spans or {}, path + ('not',))}): {property_summary(node['not'])}")
    for field in ("propertyNames", "patternProperties", "dependentRequired", "unevaluatedProperties"):
        if field in node:
            lines.append(f"{indent}  - {field} ({span_text(spans or {}, path + (field,))}): {compact_json(node[field])}")
    unhandled = sorted(key for key in node if key not in SCHEMA_SUMMARY_KEYS)
    if unhandled:
        lines.append(f"{indent}  - exact fragment: {compact_json({key: node[key] for key in unhandled})}")
    return lines


def conditional_lines(node: dict[str, Any], depth: int, spans: dict[tuple[Any, ...], tuple[int, int]] | None,
                      path: tuple[Any, ...]) -> list[str]:
    indent = "  " * depth
    where = span_text(spans or {}, path)
    lines = [f"{indent}- if {condition_summary(node.get('if'))}{f' ({where})' if where else ''}:"]
    lines.extend(object_lines("then", node.get("then", True), depth + 1, spans, path + ("then",)))
    if "else" in node:
        lines.extend(object_lines("else", node["else"], depth + 1, spans, path + ("else",)))
    return lines


def schema_refs(node: Any) -> list[str]:
    found: list[str] = []
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, dict):
            if isinstance(current.get("$ref"), str):
                found.append(current["$ref"])
            stack.extend(current.values())
        elif isinstance(current, list):
            stack.extend(current)
    return found


def named_idents(text: str) -> set[str]:
    return {next(group for group in match.groups() if group) for match in NAMED_IDENT.finditer(text)}


def def_names_for(document: Any, texts: list[str]) -> tuple[list[str], dict[str, str]]:
    defs_key = "$defs" if isinstance(document, dict) and isinstance(document.get("$defs"), dict) else (
        "definitions" if isinstance(document, dict) and isinstance(document.get("definitions"), dict) else None)
    if defs_key is None:
        return [], {}
    joined = "\n".join(texts)
    named = named_idents(joined) | set(DEF_MENTION.findall(joined))
    chosen = [name for name in document[defs_key] if name in named]
    reasons = {name: "named by the citing text" for name in chosen}
    queue = list(chosen)
    while queue:
        name = queue.pop(0)
        for ref in schema_refs(document[defs_key][name]):
            target = ref.rsplit("/", 1)[-1] if ref.startswith(f"#/{defs_key}/") else None
            if target and target in document[defs_key] and target not in reasons:
                reasons[target] = f"referenced by {name}"
                chosen.append(target)
                queue.append(target)
    return chosen, reasons


def branch_matches(document: Any, names: set[str]) -> list[tuple[tuple[Any, ...], dict[str, Any], str]]:
    found: list[tuple[tuple[Any, ...], dict[str, Any], str]] = []

    def visit(node: Any, path: tuple[Any, ...]) -> None:
        if isinstance(node, dict):
            condition = node.get("if")
            if isinstance(condition, dict):
                values = [held.get("const") for held in (condition.get("properties") or {}).values() if isinstance(held, dict)]
                values += [value for held in (condition.get("properties") or {}).values() if isinstance(held, dict)
                           for value in held.get("enum") or []]
                hit = next((value for value in values if isinstance(value, str) and value in names), None)
                if hit is not None:
                    found.append((path, node, hit))
            for key, held in node.items():
                visit(held, path + (key,))
        elif isinstance(node, list):
            for position, held in enumerate(node):
                visit(held, path + (position,))

    visit(document, ())
    return found


def registry_rows(document: Any) -> tuple[tuple[Any, ...], list[Any]]:
    if isinstance(document, list):
        return (), document
    if not isinstance(document, dict):
        return (), []
    lists = [(key, held) for key, held in document.items() if isinstance(held, list) and held and all(
        isinstance(item, dict) for item in held)]
    if not lists:
        return (), []
    key, held = max(lists, key=lambda pair: len(pair[1]))
    return (key,), held


REGISTRY_IDENTITY = re.compile(r"(?:^|_)(?:id|type|name)$")
REGISTRY_REVISION = re.compile(r"(?:^|_)(?:revision|version)$")


def registry_identity(row: dict[str, Any]) -> list[str]:
    return [value for key, value in row.items() if isinstance(value, str) and REGISTRY_IDENTITY.search(key)]


def registry_revision(row: dict[str, Any]) -> str | None:
    return next((value for key, value in row.items() if isinstance(value, str) and REGISTRY_REVISION.search(key)
                 and not key.startswith("schema")), None)


def registry_selection(index: PlanIndex, entry: dict[str, Any], texts: list[str]) -> tuple[list[int], list[str]]:
    cache = index.__dict__.setdefault("registry_selection_cache", {})
    key = (entry["path"], tuple(entry["citers"]), tuple(texts))
    if key not in cache:
        cache[key] = registry_selection_uncached(index, entry, texts)
    return cache[key]


def registry_selection_uncached(index: PlanIndex, entry: dict[str, Any],
                                texts: list[str]) -> tuple[list[int], list[str]]:
    document, _, _ = schema_document(index, entry["path"])
    _, rows = registry_rows(document)
    joined = "\n".join(texts)
    wanted: dict[str, str | None] = {}
    for citer in entry["citers"]:
        for event_type in index.unit_families(citer):
            wanted.setdefault(event_type, None)
    for ident in named_idents(joined):
        base, _, revision = ident.partition("@")
        wanted.setdefault(base, revision or None)
        if revision:
            wanted[base] = revision
    anchors = {f"{index.units[citer]['owner_doc']}#{citer}" for citer in entry["citers"] if citer in index.units}
    chosen: list[int] = []
    resolved: set[str] = set()
    for position, row in enumerate(rows):
        identity = registry_identity(row)
        revision = registry_revision(row)
        hit = [value for value in identity if value in wanted and (wanted[value] is None or wanted[value] == revision)]
        owned = any(isinstance(value, str) and value in anchors for value in row.values())
        if hit or owned:
            chosen.append(position)
            resolved.update(hit)
    family_names = {event_type for citer in entry["citers"] for event_type in index.unit_families(citer)}
    unresolved = sorted(name for name in family_names if name not in resolved)
    return chosen, unresolved


TOOL_ROW = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?`([A-Za-z_][\w.-]*)`(?:\*\*)?\s*(?:[\u2014\u2013:(-])"
                      r"|^\|\s*`([A-Za-z_][\w.-]*)`\s*\|")


def tool_row_index(index: PlanIndex, doc: str) -> dict[str, tuple[int, str]]:
    cache = index.__dict__.setdefault("tool_row_cache", {})
    if doc not in cache:
        rows: dict[str, tuple[int, str]] = {}
        for number, line in enumerate(index.references.doc_lines(doc), 1):
            match = TOOL_ROW.match(line)
            if match:
                rows.setdefault(match.group(1) or match.group(2), (number, line.strip()))
        cache[doc] = rows
    return cache[doc]


def tool_rows(index: PlanIndex, doc: str, names: list[str]) -> list[tuple[str, int, str]]:
    rows = tool_row_index(index, doc)
    return [(name, *rows[name]) for name in names if name in rows]


SHORT_JSON_TOKEN = re.compile(r'[^"\s\\]{1,128}')


def plan_schema_files(index: PlanIndex) -> list[Path]:
    plans = index.root / "Plans"
    return sorted(plans.rglob("*.schema.json")) if plans.exists() else []


def schema_token_index(index: PlanIndex) -> dict[str, list[str]]:
    held = index.__dict__.get("schema_token_index")
    if held is None:
        held = {}
        for path in plan_schema_files(index):
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            relative = sys.intern(str(path.relative_to(index.root)))
            for token in set(text.split('"')[1:-1]):
                if SHORT_JSON_TOKEN.fullmatch(token):
                    held.setdefault(token, []).append(relative)
        index.__dict__["schema_token_index"] = held
    return held


def schema_files_naming(index: PlanIndex, name: str) -> list[str]:
    needle = json.dumps(name)
    if needle == f'"{name}"' and SHORT_JSON_TOKEN.fullmatch(name):
        return list(schema_token_index(index).get(name, ()))
    cache = index.__dict__.setdefault("schema_naming_cache", {})
    if name not in cache:
        found = []
        for path in plan_schema_files(index):
            try:
                if needle in path.read_text(encoding="utf-8"):
                    found.append(str(path.relative_to(index.root)))
            except (OSError, UnicodeDecodeError):
                continue
        cache[name] = found
    return list(cache[name])


def binding_key(binding: dict[str, Any] | None) -> tuple[Any, ...]:
    return tuple((passage.get("doc"), passage.get("start"), passage.get("end"), len(passage.get("text", "")))
                 for passage in (binding or {}).get("passages", []))


def section4_passages(index: PlanIndex, worknode: dict[str, Any]) -> list[dict[str, Any]]:
    return [passage for ref in worknode["context"]["plan_wide_rule_ids"] if ref not in index.units
            for passage in [index.owner_rules.lookup(ref)] if passage]


def unit_printed_texts(index: PlanIndex, unit_id: str) -> list[str]:
    references = index.references
    texts = [index.text(unit_id), references.unit_prose(unit_id)[0], references.preceding_prose(unit_id)[0],
             references.shared_intro(unit_id)[0]]
    texts += [criterion_text(item) for item in index.units[unit_id]["acceptance_criteria"]
              if not is_boilerplate(criterion_text(item))]
    texts += [entry for _, entry in unit_surfaces(index, unit_id)]
    return [text for text in texts if text]


def citation_sources(index: PlanIndex, worknode: dict[str, Any],
                     binding: dict[str, Any] | None) -> list[tuple[str, str, str]]:
    cache = index.__dict__.setdefault("citation_source_cache", {})
    planned = planned_units(index, worknode)
    key = (worknode["worknode_id"], tuple(planned), binding_key(binding))
    if key in cache:
        return cache[key]
    first = worknode["context"]["source_unit_ids"][0] if worknode["context"]["source_unit_ids"] else (planned or [""])[0]
    sources = [(unit_id, "unit", text) for unit_id in planned for text in unit_printed_texts(index, unit_id)]
    for passage in (binding or {}).get("passages", []):
        citer = next((unit_id for unit_id in passage.get("named_by") or [] if unit_id in index.units), first)
        sources.append((citer, "owner_passage", passage["text"]))
    for passage in section4_passages(index, worknode):
        citer = passage.get("unit") if passage.get("unit") in index.units else first
        sources.append((citer, "rule_passage", passage["text"]))
    cache[key] = sources
    return sources


def classify_cited_id(index: PlanIndex, raw: str) -> str:
    if raw in index.units:
        return "unit"
    prefix = raw.rsplit("-", 1)[0]
    if prefix in STANDARD_PREFIXES:
        return "standard"
    if RETENTION_CODE.fullmatch(raw):
        return "retention_code"
    if ROW_ID.fullmatch(raw):
        return "row_id"
    if prefix in index.references.prefixes:
        return "not_in_index"
    return "row_id"


def cue_ids(sentence: str) -> list[str]:
    found = list(ANCHOR_CITE.findall(sentence))
    for match in CITE_CUE.finditer(sentence):
        window = sentence[match.end():match.end() + 90]
        stop = re.search(r"[.;:]\s", window)
        found.extend(UNIT_ID.findall(window[:stop.start()] if stop else window))
    return found


def tool_names_in(index: PlanIndex, doc: str, text: str, at: int) -> list[str]:
    line_start = text.rfind("\n", 0, at) + 1
    line_end = text.find("\n", at)
    line = text[line_start:line_end if line_end >= 0 else len(text)]
    rows = tool_row_index(index, doc)
    return [name for name in dict.fromkeys(re.findall(r"`([A-Za-z_][\w.-]*)`", line)) if name in rows]


def cited_entries(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None) -> list[dict[str, Any]]:
    cache = index.__dict__.setdefault("cited_cache", {})
    planned = planned_units(index, worknode)
    key = (worknode["worknode_id"], tuple(planned), binding_key(binding))
    if key in cache:
        return cache[key]
    planned_set = set(planned)
    found: dict[str, dict[str, Any]] = {}

    def note(raw: str, citer: str, via: str) -> None:
        if raw not in found:
            found[raw] = {"unit": raw, "citer": citer, "via": via}

    tools: dict[str, dict[str, Any]] = {}
    for citer, via, text in citation_sources(index, worknode, binding):
        for sentence in re.split(r"(?<=[.;])\s+|\n", text):
            for raw in cue_ids(sentence):
                note(raw, citer, via)
        for cite in DOC_CITE.finditer(text):
            doc = cite.group(1)
            scored = []
            for other_id, other in index.units.items():
                if other["owner_doc"] != doc:
                    continue
                held = [plain_text(raw).replace("`", "").strip() for raw in other.get("preserved_exact_tokens") or []]
                score = sum(1 for token in held if token and token in text)
                if score:
                    scored.append((score, other_id))
            if scored:
                best = max(score for score, _ in scored)
                if best >= 2:
                    for score, other_id in sorted(scored, key=lambda held: index.order[held[1]]):
                        if score == best:
                            note(other_id, citer, via)
            names = tool_names_in(index, doc, text, cite.start())
            if names:
                held_tools = tools.setdefault(doc, {"doc": doc, "citer": citer, "names": []})
                held_tools["names"].extend(name for name in names if name not in held_tools["names"])
    entries = []
    for raw, entry in found.items():
        kind = classify_cited_id(index, raw)
        if kind != "unit":
            entries.append(dict(entry, carried=False, reason=kind))
        elif index.kind(raw) == "retired":
            entries.append(dict(entry, carried=False, reason="retired"))
        elif raw in planned_set:
            entries.append(dict(entry, carried=True, reason="already_in_packet"))
        else:
            entries.append(dict(entry, carried=True, reason="cited_section"))
    entries.sort(key=lambda entry: (entry["unit"] not in index.units, index.order.get(entry["unit"], 0), entry["unit"]))
    index.__dict__.setdefault("cited_tools_cache", {})[key] = list(tools.values())
    cache[key] = entries
    return entries


def cited_tools(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None) -> list[dict[str, Any]]:
    cited_entries(index, worknode, binding)
    planned = planned_units(index, worknode)
    return index.__dict__["cited_tools_cache"][(worknode["worknode_id"], tuple(planned), binding_key(binding))]


def fresh_cited_units(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None) -> list[str]:
    return [entry["unit"] for entry in cited_entries(index, worknode, binding) if entry["reason"] == "cited_section"]


def inline_span(index: PlanIndex, citer: str, block: str) -> tuple[str, int, int] | None:
    location = index.units[citer]["source_location"]
    doc = location.get("path", "")
    if not doc.endswith(".md"):
        return None
    lines = index.references.doc_lines(doc)
    owners = index.references.line_owners(doc)
    body = [line.strip() for line in block.strip().split("\n")]
    for number, line in enumerate(lines, 1):
        if owners[number] != citer or not line.strip().startswith("```json"):
            continue
        close = next((later for later in range(number + 1, len(lines) + 1) if lines[later - 1].strip().startswith("```")),
                     None)
        if close is not None and [held.strip() for held in lines[number:close - 1]] == body:
            return doc, number + 1, close - 1
    return None


def schema_citations(index: PlanIndex, worknode: dict[str, Any],
                     binding: dict[str, Any] | None) -> list[dict[str, Any]]:
    cache = index.__dict__.setdefault("schema_citation_cache", {})
    planned = planned_units(index, worknode)
    key = (worknode["worknode_id"], tuple(planned), binding_key(binding))
    if key in cache:
        return cache[key]
    found: dict[str, dict[str, Any]] = {}

    def add(kind: str, held_key: str, citer: str, text: str, path: str | None = None, pointer: str | None = None,
            inline: Any = None, span: tuple[str, int, int] | None = None) -> None:
        if held_key not in found:
            found[held_key] = {"key": held_key, "kind": kind, "path": path, "pointers": [], "cited_by": citer,
                               "citers": [], "inline": inline, "span": span, "texts": [], "citer_pointers": {}}
        held = found[held_key]
        if pointer is not None and pointer not in held["pointers"]:
            held["pointers"].append(pointer)
        cited = held["citer_pointers"].setdefault(citer, [])
        if pointer not in cited:
            cited.append(pointer)
        if citer not in held["citers"]:
            held["citers"].append(citer)
        if text and text not in held["texts"]:
            held["texts"].append(text)

    def scan(text: str, citer: str) -> None:
        for raw in SCHEMA_CITE.findall(text):
            path, pointer = parse_schema_cite(raw)
            add("schema", path, citer, text, path, pointer)
        for path in REGISTRY_CITE.findall(text):
            add("registry", path, citer, text, path)
        for block in INLINE_JSON.findall(text):
            try:
                parsed = json.loads(block)
            except ValueError:
                continue
            if isinstance(parsed, dict) and ("properties" in parsed or "$defs" in parsed):
                span = inline_span(index, citer, block)
                where = f"{span[0]}:L{span[1]}" if span else f"{citer}:{hashlib.sha256(block.encode()).hexdigest()[:12]}"
                add("inline", f"inline:{where}", citer, "", None, None, parsed, span)

    for unit_id in planned:
        for event_type in index.unit_families(unit_id):
            held_path = index.families[event_type]["schema_path"]
            if held_path:
                path, pointer = parse_schema_cite(held_path)
                add("schema", path, unit_id, index.text(unit_id), path, pointer)
    for citer, _, text in citation_sources(index, worknode, binding):
        scan(text, citer)
    for unit_id in fresh_cited_units(index, worknode, binding):
        for text in unit_printed_texts(index, unit_id):
            scan(text, unit_id)
    for tools in cited_tools(index, worknode, binding):
        rows = tool_rows(index, tools["doc"], tools["names"])
        if rows:
            add("tools", f"{tools['doc']}#tools", tools["citer"], "", tools["doc"], None,
                {"names": [name for name, _, _ in rows], "rows": rows})
            for name, _, _ in rows:
                for path in schema_files_naming(index, name):
                    add("tool_schema", f"{path}#tool:{name}", tools["citer"], "", path, None, {"tool": name})
    entries = sorted(found.values(), key=lambda entry: entry["key"])
    cache[key] = entries
    return entries


def missing_pointers(index: PlanIndex, entry: dict[str, Any]) -> list[str]:
    if not entry["path"] or entry["kind"] != "schema":
        return []
    cache = index.__dict__.setdefault("missing_pointer_cache", {})
    key = (entry["path"], tuple(entry["pointers"]))
    if key not in cache:
        document, _, trouble = schema_document(index, entry["path"])
        cache[key] = [] if trouble else [pointer for pointer in entry["pointers"] if pointer_node(document, pointer) is None]
    return list(cache[key])


def schema_card_status(index: PlanIndex, entry: dict[str, Any],
                       worknode: dict[str, Any], binding: dict[str, Any] | None) -> tuple[bool, str]:
    if entry["kind"] in ("inline", "tools"):
        return True, "carded"
    trouble = schema_trouble(index, entry["path"])
    if trouble:
        return False, trouble
    if entry["kind"] == "registry":
        chosen, _ = registry_selection(index, entry, entry["texts"])
        return (True, "carded") if chosen else (False, "no_matching_entry")
    if entry["kind"] == "tool_schema":
        cache = index.__dict__.setdefault("tool_branch_cache", {})
        key = (entry["path"], entry["inline"]["tool"])
        if key not in cache:
            cache[key] = bool(branch_matches(schema_document(index, entry["path"])[0], {entry["inline"]["tool"]}))
        return (True, "carded") if cache[key] else (False, "no_matching_entry")
    if entry["pointers"] and len(missing_pointers(index, entry)) == len(entry["pointers"]):
        return False, "pointer_missing"
    return True, "carded"


def card_anchor(index: PlanIndex, entry: dict[str, Any]) -> str:
    citer = entry["cited_by"]
    location = index.units[citer]["source_location"] if citer in index.units else {}
    return (f"cited by {citer}, {location.get('path', '')}:L{location.get('heading_line') or location.get('line') or 0}"
            if location else f"cited by {citer}")


def schema_card_body(index: PlanIndex, entry: dict[str, Any]) -> list[str]:
    anchor = card_anchor(index, entry)
    fixtures = sorted({held for unit_id in entry["citers"] if unit_id in index.units
                       for _, held in unit_surfaces(index, unit_id) if "fixture" in held})
    tail = [f"Fixtures named by citing units: {', '.join(fixtures)}"] if fixtures else []
    if entry["kind"] == "inline":
        span = entry.get("span")
        where = f"{span[0]} L{span[1]}-L{span[2]}" if span else "inline block"
        return [f"Schema card: inline schema in {entry['cited_by']} ({where}; {anchor}):"] + object_lines(
            "inline schema", entry["inline"]) + tail
    if entry["kind"] == "tools":
        lines = [f"Registry card: {entry['path']} tool rows ({anchor}; tools {', '.join(entry['inline']['names'])}):"]
        lines += [f"- {name} ({entry['path']}:L{number}): {text}" for name, number, text in entry["inline"]["rows"]]
        return lines
    document, spans, _ = schema_document(index, entry["path"])
    title = "Registry card" if entry["kind"] == "registry" else "Schema card"
    header = f"{title}: {entry['key']} ({anchor}"
    if isinstance(document, dict) and document.get("$id"):
        header += f"; $id {document['$id']}"
    header += "):"
    if entry["kind"] == "registry":
        prefix, rows = registry_rows(document)
        chosen, unresolved = registry_selection(index, entry, entry["texts"])
        lines = [header]
        for position in chosen:
            row = rows[position]
            where = span_text(spans, prefix + (position,))
            ident = ", ".join(registry_identity(row)[:3])
            revision = registry_revision(row)
            lines.append(f"- {ident}{f' revision {revision}' if revision else ''} ({entry['path']}:{where}): "
                         + compact_json(row))
        if unresolved:
            lines.append(f"Not in this registry (named by the citing units): {', '.join(unresolved)}")
        return lines + tail
    if entry["kind"] == "tool_schema":
        tool = entry["inline"]["tool"]
        lines = [f"Schema card: {entry['path']} branches for tool {tool} ({anchor}"
                 + (f"; $id {document['$id']}" if isinstance(document, dict) and document.get("$id") else "") + "):"]
        for path, node, _ in branch_matches(document, {tool}):
            owner = "/".join(str(part) for part in path)
            lines.append(f"- in #/{owner}:")
            lines.extend(conditional_lines(node, 1, spans, path))
        return lines + tail
    defs_key = "$defs" if isinstance(document, dict) and isinstance(document.get("$defs"), dict) else "definitions"
    whole = (index.root / entry["path"]).read_text(encoding="utf-8").strip()
    if not entry["pointers"] and len(whole.split("\n")) <= 30:
        return [header, f"Whole file (L1-L{len(whole.splitlines())}):", "```json", whole, "```"] + tail
    lines = [header]
    seen: set[str] = set()
    queue: list[str] = []
    for pointer in entry["pointers"]:
        node = pointer_node(document, pointer)
        if node is None:
            lines.append(f"- {pointer}: no such location in this file")
            continue
        path = spans_path(document, pointer)
        lines.extend(object_lines(pointer, node, 0, spans, path))
        if len(path) == 2 and path[0] == defs_key:
            seen.add(path[1])
        queue.extend(ref.rsplit("/", 1)[-1] for ref in schema_refs(node) if ref.startswith(f"#/{defs_key}/"))
    if entry["pointers"]:
        while queue:
            name = queue.pop(0)
            if name in seen or not isinstance(document, dict) or name not in (document.get(defs_key) or {}):
                continue
            seen.add(name)
            lines.extend(object_lines(f"{name} (referenced)", document[defs_key][name], 0, spans, (defs_key, name)))
            queue.extend(ref.rsplit("/", 1)[-1] for ref in schema_refs(document[defs_key][name])
                         if ref.startswith(f"#/{defs_key}/"))
    if not entry["pointers"] and isinstance(document, dict) and (document.get("properties") or document.get("required")):
        lines.extend(object_lines("root", {key: held for key, held in document.items() if key not in ("$defs", "definitions")},
                                  0, spans, ()))
    chosen, reasons = def_names_for(document, entry["texts"])
    defs = document.get(defs_key) if isinstance(document, dict) else None
    if isinstance(defs, dict):
        for name in chosen:
            if name in seen:
                continue
            seen.add(name)
            lines.extend(object_lines(f"{name} [{reasons[name]}]", defs[name], 0, spans, (defs_key, name)))
        rest = [name for name in defs if name not in seen]
        if rest:
            lines.append(f"Other definitions in this file, not named by the citing text (lookup the file for them): "
                         f"{', '.join(rest)}")
    return lines + tail


def schema_card_lines(index: PlanIndex, entry: dict[str, Any],
                      worknode: dict[str, Any], binding: dict[str, Any] | None) -> list[str]:
    carded, _ = schema_card_status(index, entry, worknode, binding)
    if not carded:
        return []
    cache = index.__dict__.setdefault("schema_card_cache", {})
    held_key = (entry["key"], entry["cited_by"], tuple(entry["citers"]), tuple(entry["texts"]))
    if held_key not in cache:
        cache[held_key] = schema_card_body(index, entry)
    return cache[held_key]


def schema_cards_receipt(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None,
                         emitted: dict[str, int] | None = None) -> dict[str, Any]:
    entries = schema_citations(index, worknode, binding)
    carded = []
    missing = []
    unresolved = []
    for entry in entries:
        held, reason = schema_card_status(index, entry, worknode, binding)
        if held and (emitted is None or entry["key"] in emitted):
            carded.append(entry["key"])
        elif held:
            missing.append({"schema": entry["key"], "reason": "not_printed"})
        else:
            missing.append({"schema": entry["key"], "reason": reason})
        if held:
            missing.extend({"schema": f"{entry['key']}#{pointer}", "reason": "pointer_missing"}
                           for pointer in missing_pointers(index, entry))
        if entry["kind"] == "registry" and held:
            unresolved.extend({"registry": entry["key"], "name": name}
                              for name in registry_selection(index, entry, entry["texts"])[1])
    receipt = {"cited": [entry["key"] for entry in entries], "carded": carded, "not_carded": missing,
               "unresolved_registry_entries": unresolved}
    if emitted is not None:
        receipt["card_bytes"] = sum(emitted.values())
    return receipt

def cited_receipt(index: PlanIndex, worknode: dict[str, Any], binding: dict[str, Any] | None,
                  printed: dict[str, str] | None = None) -> dict[str, Any]:
    entries = cited_entries(index, worknode, binding)
    held = {"cited": [entry["unit"] for entry in entries],
            "carried": [entry["unit"] for entry in entries if entry["carried"]],
            "not_carried": [{"unit": entry["unit"], "reason": entry["reason"]}
                            for entry in entries if not entry["carried"]],
            "categories": dict(sorted(collections.Counter(entry["reason"] for entry in entries).items()))}
    if printed is not None:
        held["printed"] = {entry["unit"]: printed.get(entry["unit"], "not_printed") for entry in entries
                           if entry["carried"]}
    return held


LINT_NEGATION = re.compile(r"\b(?:never|not|no|without|refus\w*|reject\w*|forbid\w*|omit\w*|absent|excludes?|"
                           r"cannot|must not|may not|nor)\b", re.I)
LINT_OPTIONAL_FAMILY = re.compile(r"\b([A-Za-z]+(?:/[A-Za-z]+)*)\s+optional\s+(?:fields|ids)\b|"
                                  r"\boptional\s+([A-Za-z]+(?:/[A-Za-z]+)*)\s+(?:fields|ids)\b", re.I)
LINT_QUANTIFIED = re.compile(r"\b(?:applicable|any|such)\s+$", re.I)
LINT_PAYLOAD_FIELD = re.compile(r"(?<![\w$/.])payload\.([a-z][a-z0-9_]*)(?![\w.])")
LINT_FIELD_OPTIONAL = re.compile(r"`([a-z][a-z0-9_]*)`\s*(?:\([^)]*\)\s*)?(?:is|are|stays?|remains?)\s+optional\b|"
                                 r"\boptional\s+`([a-z][a-z0-9_]*)`|`([a-z][a-z0-9_]*)`\s+may be omitted\b")
LINT_FIELD_VALUE = re.compile(r"`([a-z][a-z0-9_]*)`\s*(?:=|==|is set to|is always|must be|equals)\s*`([^`\s]+)`")
LINT_SIZE = re.compile(r"(\d[\d,]*)\s*(KiB|MiB|KB|MB|bytes?)\b")
SIZE_SCALE = {"KiB": 1024, "MiB": 1024 * 1024, "KB": 1000, "MB": 1000 * 1000, "byte": 1, "bytes": 1}


def claim_negated(text: str, start: int, end: int) -> bool:
    before = re.split(r"[,;:]", text[:start])[-1]
    after = re.split(r"[,;:]", text[end:])[0]
    return bool(LINT_NEGATION.search(before) or re.match(r"\s*(?:are|is|stays?|remains?)\s+(?:not|never|no longer)\b",
                                                         after) or re.match(r"\s*(?:must|may)\s+not\b", after))


def unit_sentence_spans(index: PlanIndex, unit_id: str) -> list[tuple[str, int, int]]:
    doc = index.units[unit_id]["source_location"]["path"]
    lines = index.references.doc_lines(doc) if doc.endswith(".md") else []
    pieces: list[str] = []
    starts: list[int] = []
    numbers: list[int] = []
    at = 0
    for first, last in converted_unit_spans(index, unit_id):
        for number in range(first, last + 1):
            if not 0 < number <= len(lines):
                continue
            text = lines[number - 1].strip()
            if not text or text.startswith("```") or text.startswith("#"):
                continue
            pieces.append(text)
            starts.append(at)
            numbers.append(number)
            at += len(text) + 1
    joined = " ".join(pieces)
    found = []
    for match in re.finditer(r"(?:[^.;!?]|[.;!?]+(?=\S))+[.;!?]*", joined):
        sentence = match.group(0).strip()
        if len(sentence) < 12:
            continue
        first = numbers[bisect.bisect_right(starts, match.start() + (len(match.group(0)) - len(match.group(0).lstrip())))
                        - 1]
        last = numbers[bisect.bisect_right(starts, max(match.end() - 1, match.start())) - 1]
        found.append((sentence, first, last))
    return found


def lint_objects(index: PlanIndex, entry: dict[str, Any]) -> list[dict[str, Any]]:
    if entry["kind"] == "inline":
        span = entry.get("span")
        where = f"inline in {entry['cited_by']}" + (f" ({span[0]} L{span[1]}-L{span[2]})" if span else "")
        node = entry["inline"]
        return [{"key": where, "node": node, "path": (), "spans": {}, "payload": True}] if isinstance(node, dict) else []
    document, spans, trouble = schema_document(index, entry["path"])
    if trouble or not isinstance(document, dict):
        return []
    held = []
    defs_key = "$defs" if isinstance(document.get("$defs"), dict) else "definitions"

    def add(path: tuple[Any, ...], node: Any, payload: bool, named: str | None = None,
            pointer: str | None = None) -> None:
        seen = 0
        while isinstance(node, dict) and set(node) <= {"$ref", "description", "title", "$comment"} and isinstance(
                node.get("$ref"), str) and node["$ref"].startswith(f"#/{defs_key}/") and seen < 8:
            name = node["$ref"].rsplit("/", 1)[-1]
            node, path, seen = (document.get(defs_key) or {}).get(name), (defs_key, name), seen + 1
        if isinstance(node, dict) and ("properties" in node or node.get("additionalProperties") is False):
            key_pointer = "".join(f"/{str(part).replace('~', '~0').replace('/', '~1')}" for part in path)
            held.append({"key": entry["path"] + (f"#{key_pointer}" if key_pointer else ""), "node": node, "path": path,
                         "spans": spans, "payload": payload, "named": named, "pointer": pointer,
                         "document": document})

    for pointer in entry["pointers"]:
        node = pointer_node(document, pointer)
        if node is not None:
            add(spans_path(document, pointer), node, True, None, pointer)
    if not entry["pointers"]:
        add((), document, True)
    chosen, reasons = def_names_for(document, entry["texts"])
    for name in chosen:
        if reasons[name] == "named by the citing text":
            add((defs_key, name), document[defs_key][name], False, name)
    return held


def keyword_anchor(held: dict[str, Any], *parts: Any) -> str:
    path = held["path"] + tuple(parts)
    pointer = "".join(f"/{str(part).replace('~', '~0').replace('/', '~1')}" for part in path)
    base = held["key"].split("#", 1)[0]
    where = span_text(held["spans"], path)
    return f"{base}#{pointer}" + (f" ({where})" if where else "")


def payload_shape(held: dict[str, Any], closure: str) -> tuple[set[str], bool, str]:
    node = held["node"]
    props = node.get("properties") or {}
    if "payload" not in props:
        closed = node.get("additionalProperties") is False or node.get("unevaluatedProperties") is False
        return set(props), closed, keyword_anchor(held, closure)
    names: set[str] = set()
    closed = True
    queue = [props["payload"]]
    visited = 0
    while queue and visited < 64:
        part = queue.pop()
        visited += 1
        if not isinstance(part, dict):
            closed = closed and part is False
            continue
        ref = part.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/"):
            queue.append(pointer_node(held["document"], ref[1:]))
        branches = [branch for word in ("anyOf", "oneOf", "allOf") for branch in part.get(word) or []]
        queue.extend(branches)
        if "properties" in part:
            names.update(part["properties"])
            if part.get("additionalProperties") is not False and part.get("unevaluatedProperties") is not False:
                closed = False
        elif not branches and not isinstance(ref, str):
            closed = False
    return names, closed, keyword_anchor(held, "properties", "payload")


def payload_citation(index: PlanIndex, unit_id: str, path: str | None) -> bool:
    return bool(path) and any(path in text for text in lint_unit_facts(index, unit_id)[1])


def schema_prose_conflicts(index: PlanIndex, worknode: dict[str, Any],
                           binding: dict[str, Any] | None) -> list[dict[str, Any]]:
    return schema_prose_lint(index, worknode, binding)[0]


def lint_sentence_facts(index: PlanIndex, unit_id: str) -> list[dict[str, Any]]:
    return lint_unit_facts(index, unit_id)[0]


def lint_unit_facts(index: PlanIndex, unit_id: str) -> tuple[list[dict[str, Any]], list[str]]:
    cache = index.__dict__.setdefault("lint_sentence_facts_cache", {})
    if unit_id not in cache:
        held: list[dict[str, Any]] = []
        payload_sentences: list[str] = []
        for sentence in unit_sentence_spans(index, unit_id):
            text = sentence[0]
            if "payload" in text.lower():
                payload_sentences.append(text)
            live = lambda match: not claim_negated(text, match.start(), match.end())
            facts = {
                "sentence": sentence,
                "families": [(match.group(1) or match.group(2)).split("/")
                             for match in LINT_OPTIONAL_FAMILY.finditer(text)
                             if live(match) and not LINT_QUANTIFIED.search(text[:match.start()])],
                "payload_fields": [match.group(1) for match in LINT_PAYLOAD_FIELD.finditer(text) if live(match)],
                "optional_fields": [next(group for group in match.groups() if group)
                                    for match in LINT_FIELD_OPTIONAL.finditer(text) if live(match)],
                "field_values": ([match.groups() for match in LINT_FIELD_VALUE.finditer(text) if live(match)]
                                 if len(re.findall(r"`[^`]+`", text)) <= 4 else []),
                "sizes": LINT_SIZE.findall(text),
            }
            if any(facts[name] for name in ("families", "payload_fields", "optional_fields", "field_values", "sizes")):
                held.append(facts)
        cache[unit_id] = (held, payload_sentences)
    return cache[unit_id]


def schema_prose_lint(index: PlanIndex, worknode: dict[str, Any],
                      binding: dict[str, Any] | None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cache = index.__dict__.setdefault("lint_cache", {})
    key = (worknode["worknode_id"], tuple(planned_units(index, worknode)), binding_key(binding))
    if key in cache:
        return cache[key]
    flags: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    ambiguities: dict[tuple[str, str, str], dict[str, Any]] = {}

    def record(into: dict[Any, dict[str, Any]], held_key: Any, held: dict[str, Any], kind: str, field: str,
               unit_id: str, sentence: tuple[str, int, int], schema_anchor: str, extra: dict[str, Any]) -> None:
        doc = index.units[unit_id]["source_location"]["path"]
        text, first, last = sentence
        if held_key in into:
            occurrence = f"{doc}:L{first}"
            if occurrence not in into[held_key]["prose_occurrences"]:
                into[held_key]["prose_occurrences"].append(occurrence)
            return
        into[held_key] = {"schema": held["key"], "schema_anchor": schema_anchor, "prose_unit": unit_id,
                          "prose_anchor": f"{doc}:L{first}", "prose_span": f"{doc}:L{first}-L{last}",
                          "prose_occurrences": [f"{doc}:L{first}"], "kind": kind, "field": field,
                          "detail": " ".join(text.split())[:240], **extra}

    for entry in schema_citations(index, worknode, binding):
        if entry["kind"] not in ("schema", "inline") or not schema_card_status(index, entry, worknode, binding)[0]:
            continue
        for held in lint_objects(index, entry):
            node = held["node"]
            props = node.get("properties") or {}
            required = [field for field in node.get("required") or [] if isinstance(field, str)]
            closed = node.get("additionalProperties") is False or node.get("unevaluatedProperties") is False
            closure = "additionalProperties" if node.get("additionalProperties") is False else "unevaluatedProperties"
            parts = {part for prop in props for part in prop.lower().split("_")}
            bounded = [(field, spec, re.compile(rf"(?<![\w.]){re.escape(field)}(?!\w)")) for field, spec in props.items()
                       if isinstance(spec, dict) and "maxLength" in spec]
            payload_names, payload_closed, payload_anchor = payload_shape(held, closure)
            for unit_id in entry["citers"]:
                if unit_id not in index.units:
                    continue
                if held.get("pointer") is not None and held["pointer"] not in entry["citer_pointers"].get(unit_id, ()):
                    continue
                adopted = held["payload"] and (entry["kind"] == "inline" or payload_citation(index, unit_id, entry["path"]))
                for facts in lint_sentence_facts(index, unit_id):
                    sentence = facts["sentence"]
                    text = sentence[0]
                    named = held.get("named")
                    if named is not None and named not in text:
                        continue
                    if closed and (adopted or named is not None):
                        for words in facts["families"]:
                            for word in words:
                                if word.lower() not in parts:
                                    record(flags, (held["key"], unit_id, "undefined_field", word.lower()), held,
                                           "undefined_field", word, unit_id, sentence,
                                           keyword_anchor(held, closure), {"claim": "optional fields the prose names"})
                    if payload_closed and (adopted or named is not None):
                        for field in facts["payload_fields"]:
                            if field in payload_names:
                                continue
                            record(flags, (held["key"], unit_id, "undefined_field", field), held, "undefined_field",
                                   field, unit_id, sentence, payload_anchor, {"claim": "payload field the prose names"})
                    for field in facts["optional_fields"]:
                        if field in required and field in props:
                            record(flags, (held["key"], unit_id, "required_optional", field), held, "required_optional",
                                   field, unit_id, sentence, keyword_anchor(held, "required"),
                                   {"claim": "the prose calls a required field optional"})
                    for field, value in facts["field_values"]:
                        spec = props.get(field)
                        if not isinstance(spec, dict):
                            continue
                        allowed = ([str(item) for item in spec["enum"]] if isinstance(spec.get("enum"), list)
                                   else [str(spec["const"])] if "const" in spec else None)
                        if allowed is not None and value not in allowed:
                            word = "enum" if "enum" in spec else "const"
                            record(flags, (held["key"], unit_id, "enum_value", field), held, "enum_value", field,
                                   unit_id, sentence, keyword_anchor(held, "properties", field, word),
                                   {"claim": f"the prose sets {field} to {value}, outside {allowed}"})
                    if not facts["sizes"]:
                        continue
                    for field, spec, pattern in bounded:
                        if not pattern.search(text):
                            continue
                        for amount, scale in facts["sizes"]:
                            size = int(amount.replace(",", "")) * SIZE_SCALE[scale]
                            note = ("the schema bounds characters and the prose bounds UTF-8 bytes; a string within "
                                    f"maxLength {spec['maxLength']} can exceed {amount} {scale} in bytes"
                                    if size < 4 * spec["maxLength"] else
                                    f"the schema bounds {spec['maxLength']} characters and the prose names {amount} "
                                    f"{scale}; the two units differ")
                            record(ambiguities, (held["key"], unit_id, field), held, "string_length_vs_bytes", field,
                                   unit_id, sentence, keyword_anchor(held, "properties", field, "maxLength"),
                                   {"claim": note})
    held_flags = sorted(flags.values(), key=lambda flag: (flag["schema"], flag["prose_unit"], flag["kind"], flag["field"]))
    held_ambiguities = sorted(ambiguities.values(), key=lambda flag: (flag["schema"], flag["prose_unit"], flag["field"]))
    cache[key] = (held_flags, held_ambiguities)
    return cache[key]


def shared_trial_prefix(trials: list[tuple[str, int]], first_pool: int, pool: int) -> tuple[dict[str, str], int, int]:
    first_left, left = first_pool, pool
    decided: dict[str, str] = {}
    for count, (unit_id, extra) in enumerate(trials):
        full = extra <= left
        if full != (extra <= first_left) or unit_id in decided:
            return decided, count, left
        if full:
            first_left -= max(extra, 0)
            left -= max(extra, 0)
        decided[unit_id] = "full" if full else "binding_sentence"
    return decided, len(trials), left


def render_context(index: PlanIndex, worknode: dict[str, Any], coverage: dict[str, str], budget: int,
                   binding: dict[str, Any] | None = None, converted: ConvertedPlans | None = None,
                   stats: ConvertedStats | None = None, selection: SavedContextSelection | None = None,
                   decisions: dict[str, str] | None = None,
                   report: dict[str, Any] | None = None) -> tuple[str, list[str], list[tuple[str, int]], list[str], list[str]]:
    if compiled_from(worknode, ROUND13_PACKET_FROM) and selection is None and decisions is None:
        first_pool = max(0, min(OPTIONAL_POOL_BYTES, budget))
        plain = assemble_context(index, worknode, coverage, budget, binding, None, None, None, None, False, first_pool)
        spent = first_pool - plain[5].pool_left
        required = utf8_len(plain[0]) - spent
        pool = max(0, min(OPTIONAL_POOL_BYTES, budget - required))
        if spent > pool:
            shared, count, left = shared_trial_prefix(plain[5].trials, first_pool, pool)
            plain = assemble_context(index, worknode, coverage, budget, binding, None, None, None, shared, False, left,
                                     count)
        if converted is None:
            held = plain
        else:
            held = assemble_context(index, worknode, coverage, budget, binding, converted, stats, None,
                                    dict(plain[5].printed), False, 0)
    else:
        held = assemble_context(index, worknode, coverage, budget, binding, converted, stats, selection, decisions,
                                False, 0)
    text, truncated, named_sizes, prose_cut, preceding_cut, renderer = held
    if report is not None:
        report.update({"decisions": dict(renderer.printed), "printed": dict(renderer.printed),
                       "cuts": list(renderer.cuts), "card_bytes": dict(renderer.card_bytes),
                       "round13": renderer.round13})
    return text, truncated, named_sizes, prose_cut, preceding_cut


def assemble_context(index: PlanIndex, worknode: dict[str, Any], coverage: dict[str, str], budget: int,
                     binding: dict[str, Any] | None, converted: ConvertedPlans | None, stats: ConvertedStats | None,
                     selection: SavedContextSelection | None, decisions: dict[str, str] | None, cut_optional: bool,
                     pool: int, replay_until: int | None = None
                     ) -> tuple[str, list[str], list[tuple[str, int]], list[str], list[str], ContextRenderer]:
    held_stats = stats if stats is not None else ConvertedStats()
    context = worknode["context"]
    named = set(binding["named"]) if binding else set()
    named_sizes: list[tuple[str, int]] = []

    def unit_block(unit_id: str, enforce_budget: bool, saved: SavedContextHeading | None = None) -> str:
        rendered = renderer.block(unit_id, enforce_budget, "cross", saved)
        if unit_id in named:
            named_sizes.append((f"{unit_id} in {index.units[unit_id]['owner_doc'].removeprefix('Plans/')}", len(rendered)))
        return rendered

    renderer = ContextRenderer(index, budget, converted, held_stats,
                               compiled_from(worknode, ROUND12_PACKET_FROM),
                               compiled_from(worknode, ROUND12_CARDS_FROM),
                               compiled_from(worknode, ROUND13_PACKET_FROM))
    renderer.decisions = decisions
    renderer.replay_until = replay_until
    renderer.cut_optional = cut_optional
    renderer.pool_left = pool
    if renderer.cards:
        renderer.card_entries = schema_citations(index, worknode, binding)
        renderer.card_worknode = worknode
        renderer.card_binding = binding
    sections = [f"# Context for {worknode['worknode_id']}\n"]
    overriding = [ref for ref in worknode["decision_records"] if ref["overrides_text"]]
    if overriding:
        sections.append("## 1. Decision records: where one differs from the plan text below, the decision record wins\n")
        for ref in overriding:
            records = [record for unit_id in ref["plan_unit_ids"] for record in index.decisions.get(unit_id, [])
                       if record["decision_id"] == ref["decision_id"]]
            if records:
                sections.append(f"- {ref['decision_id']} ({', '.join(ref['plan_unit_ids'])}): {records[0]['answer_text']}\n")
    sections.append("## 2. Source units\n")
    for unit_id in context["source_unit_ids"]:
        sections.append(renderer.block(unit_id, False, "source"))
    sections.append(PACKET_CROSS_HEADING)
    neighbours = (prioritised_neighbours(index, context, coverage, named) if selection is None else
                  context["depends_outside_ids"] + context["owner_contract_ids"])
    if binding and binding["passages"]:
        passages_shown, passage_sizes = render_owner_passages(
            index, binding, set(neighbours) | set(context["plan_wide_rule_ids"]), converted, held_stats)
        sections.extend(passages_shown)
        named_sizes.extend(passage_sizes)
    marked = compiled_from(worknode, ROUND10_CHECKS_FROM)

    def mark_of(unit_id: str) -> str:
        owner = coverage.get(unit_id, "")
        if not marked:
            return f" [built by {owner}]" if owner.startswith("WN-") else ""
        mark = reach_mark(index, unit_id, owner)
        return f" [{mark}]" if mark else ""

    if selection is None:
        for unit_id in neighbours:
            note = mark_of(unit_id)
            rendered = unit_block(unit_id, not index.context_only(unit_id) and unit_id not in named)
            sections.append(rendered.replace("\n", f"{note}\n", 1) if note else rendered)
        for ref in worknode["decision_records"]:
            if ref["source"] == "decision_log":
                sections.append(unit_block(ref["decision_id"], ref["decision_id"] not in named))
        if renderer.round12:
            fresh = fresh_cited_units(index, worknode, binding)
            if fresh:
                sections.append(FRESH_CITED_HEADING)
                sections.extend(unit_block(unit_id, renderer.round13) for unit_id in fresh)
        if context["consumer_ids"]:
            sections.append(PACKET_CONSUMERS_HEADING)
            sections.extend(renderer.consumer_heading(unit_id, mark_of(unit_id) if marked else "")
                            for unit_id in context["consumer_ids"])
    else:
        sections.extend(unit_block(heading.unit, False, heading) for heading in selection.cross)
        if renderer.round13 and selection.fresh:
            sections.append(FRESH_CITED_HEADING)
            sections.extend(unit_block(heading.unit, False, heading) for heading in selection.fresh)
        elif renderer.round12 and not renderer.round13:
            fresh = fresh_cited_units(index, worknode, binding)
            if fresh:
                sections.append(FRESH_CITED_HEADING)
                sections.extend(unit_block(unit_id, False) for unit_id in fresh)
        if selection.consumers:
            sections.append(PACKET_CONSUMERS_HEADING)
            sections.extend(heading.apply(renderer.consumer_heading(heading.unit)) for heading in selection.consumers)
    sections.append(PACKET_RULES_HEADING)
    if selection is None:
        for unit_id in context["plan_wide_rule_ids"]:
            if unit_id in index.units:
                sections.append(unit_block(unit_id, not index.context_only(unit_id) and unit_id not in named))
    else:
        sections.extend(unit_block(heading.unit, False, heading) for heading in selection.rules)
    passages = [passage for ref in context["plan_wide_rule_ids"] if ref not in index.units
                for passage in [index.owner_rules.lookup(ref)] if passage]
    heading = None
    for passage in passages:
        if passage["doc"] != (heading or ("",))[0]:
            sections.append(f"### Rules of {passage['doc'].removeprefix('Plans/')} outside these units: front matter, "
                            "rule tables and other sections that bind across the document (chosen by shared terms, "
                            "bounded by the owner-rules budget)\n")
        where = (passage["doc"], passage["heading"], passage["unit"])
        if where != heading:
            owner = f" (in {passage['unit']})" if passage["unit"] else ""
            sections.append(f"#### {passage['heading'] or passage['doc']}{owner}\n")
            heading = where
        shown_text = passage["text"]
        if converted is not None:
            quote = converted_bound_passage(converted, passage)
            shown_text = held_stats.render(quote, "rule", passage["doc"], passage["unit"])
        sections.append("\n".join([f"{shown_text} [L{passage['start']}]"] + [
            f"> {line}" for line in retirement_lines(passage)]) + "\n")
    if renderer.round13:
        remaining = renderer.card_lines_for(None)
        if remaining:
            sections.append(CARDS_TAIL_HEADING)
            sections.append("\n".join(remaining) + "\n")
    sections.append("- No comments in code except the kept kinds; no unasked documents; no silenced or skipped checks.\n")
    sections.append(PACKET_EXACT_HEADING)
    sections.append("Exact tokens: " + ", ".join(f"`{token}`" for token in worknode["exact_tokens"]) + "\n")
    sections.extend(f"- {item['plan_unit_id']}: {item['text']}\n" for item in worknode["negative_constraints"])
    if renderer.round12:
        retired = retired_token_entries(index, context["source_unit_ids"])
        if retired:
            sections.append("Retired exact tokens (not live; do not use):\n")
            for entry in retired:
                prefix = f"- `{entry['token']}` retired at {entry['doc']}:L{entry['line']}: "
                if converted is None:
                    sections.append(prefix + entry["text"] + "\n")
                else:
                    quote = converted.quote(entry["doc"], entry["text"], ((entry["line"], entry["line"]),))
                    joined = ConvertedQuote.join([ConvertedQuote(prefix), quote], "")
                    sections.append(held_stats.render(joined, "retired_token", entry["doc"],
                                                     context["source_unit_ids"][0]) + "\n")
        scoped = scoped_token_entries(index, context["source_unit_ids"])
        if scoped:
            sections.append("Exact tokens with a scoped or retired use (live only as these lines say):\n")
            printed_lines: dict[tuple[str, int], str] = {}
            for entry in scoped:
                for held in entry["lines"]:
                    where = (held["doc"], held["line"])
                    prefix = f"- `{entry['token']}` at {held['doc']}:L{held['line']}: "
                    if where in printed_lines:
                        sections.append(prefix + f"the same line as for `{printed_lines[where]}` above\n")
                        continue
                    printed_lines[where] = entry["token"]
                    if converted is None:
                        sections.append(prefix + held["text"] + "\n")
                    else:
                        quote = converted.quote(held["doc"], held["text"], ((held["line"], held["line"]),))
                        joined = ConvertedQuote.join([ConvertedQuote(prefix), quote], "")
                        sections.append(held_stats.render(joined, "scoped_token", held["doc"],
                                                         context["source_unit_ids"][0]) + "\n")
    sections += prerequisites_section(worknode)
    if renderer.round13 and converted is not None:
        sections = renderer.reconcile_runs(sections)
    if converted is not None and held_stats.parts:
        held = [CONVERTED_HEADING + "\n"]
        for legend, docs in converted.legend_groups(held_stats.parts):
            held.append(f"{', '.join(docs)}:\n{legend}\n")
        sections.insert(1, "\n".join(held))
    return ("\n".join(sections), renderer.truncated, named_sizes, renderer.prose_cut, renderer.preceding_cut,
            renderer)


PACKET_CROSS_HEADING = "## 3. Cross-plan context\n"
PACKET_CONTINUED = "Continued in "
PACKET_CONSUMERS_HEADING = "Units that consume these (headings only):\n"
PACKET_RULES_HEADING = "## 4. Plan-wide rules\n"
PACKET_EXACT_HEADING = "## 5. Exact tokens and negative constraints\n"
PACKET_PREREQUISITES_HEADING = ("## 6. Prerequisites: what earlier WorkNodes provide (reuse it through uses; build none "
                                "of it)\n")


class SavedContextHeading:
    def __init__(self, unit: str, text: str) -> None:
        self.unit = unit
        self.text = text
        self.cut = " [heading only: context budget]" in text
        self.prose_cut = " [its text after the YAML block left out: context budget]" in text
        self.preceding_cut = " [its section text before the heading left out: context budget]" in text
        self.binding_cut = BINDING_CUT_NOTE in text

    def apply(self, block: str) -> str:
        return self.text + "\n" + block.partition("\n")[2]


class SavedContextSelection:
    def __init__(self, index: PlanIndex, worknode: dict[str, Any], front: str) -> None:
        self.worknode = worknode["worknode_id"]
        renderer = ContextRenderer(index, 0)
        context = worknode["context"]

        def headings(text: str, units: list[str]) -> list[SavedContextHeading]:
            base = {unit: renderer.heading(unit).split("\n", 1)[0] for unit in units}
            selected = [SavedContextHeading(match[1], match[0]) for match in RENDERED_UNIT.finditer(text)
                        if match[1] in base and match[0].startswith(base[match[1]])]
            if collections.Counter(row.unit for row in selected) != collections.Counter(units):
                raise ConvertedRefused(f"{self.worknode}: the saved context headings disagree with its source index "
                                       "or WorkNode; restore the compile's pinned plans and packet")
            return selected

        cross, cross_heading, rules = front.partition(PACKET_RULES_HEADING)
        _, source_end, cross = cross.partition(PACKET_CROSS_HEADING)
        if not source_end or not cross_heading:
            raise ConvertedRefused(f"{self.worknode}: the saved context is missing its cross-plan or plan-wide section")
        cross, _, consumers = cross.partition(PACKET_CONSUMERS_HEADING)
        self.fresh: list[SavedContextHeading] = []
        if compiled_from(worknode, ROUND13_PACKET_FROM):
            cross, _, fresh = cross.partition(FRESH_CITED_HEADING)
            self.fresh = [SavedContextHeading(match[1], match[0]) for match in RENDERED_UNIT.finditer(fresh)
                          if match[1] in index.units]
        self.cross = headings(cross, context["depends_outside_ids"] + context["owner_contract_ids"] +
                              [ref["decision_id"] for ref in worknode["decision_records"] if ref["source"] == "decision_log"])
        self.consumers = headings(consumers, context["consumer_ids"])
        self.rules = headings(rules, [unit for unit in context["plan_wide_rule_ids"] if unit in index.units])


def undecorated_context_packet(packet: str) -> str:
    title, line_end, tail = packet.partition("\n\n")
    if not tail.startswith(CONVERTED_HEADING + "\n"):
        return packet
    next_section = re.search(r"(?m)^## [12]\. ", tail)
    if next_section is None:
        return packet
    without_legend = title + line_end + tail[next_section.start():]
    marker = re.escape(f"#### {NOT_CONVERTED_HEADING}\n")
    return strip_converted_labels(re.sub(r"(?m)^" + marker, "", without_legend))


def render_saved_converted_context(index: PlanIndex, worknode: dict[str, Any], packet: str,
                                   converted: ConvertedPlans, stats: ConvertedStats) -> str:
    if compiled_from(worknode, ROUND12_PACKET_FROM) and not compiled_from(worknode, ROUND13_PACKET_FROM):
        raise ConvertedRefused(f"{worknode['worknode_id']}: its context packet was compiled by "
                               f"{worknode['provenance'].get('compiler_version')}, whose section text and cards compiler "
                               f"{COMPILER_VERSION} renders differently; recompile it with {COMPILER_VERSION} before "
                               "converting its saved packet")
    original = undecorated_context_packet(packet)
    front, split, tail = original.rpartition(PACKET_EXACT_HEADING)
    if not split:
        raise ConvertedRefused(f"{worknode['worknode_id']}: no complete saved context packet accompanies the WorkNode; "
                               "restore its compiled context file")
    selection = SavedContextSelection(index, worknode, front)
    binding = dict(index.references.for_group(worknode["context"]["source_unit_ids"]), named=[])
    plain = render_context(index, worknode, {}, 0, binding, selection=selection)[0]
    plain_front = plain.rpartition(PACKET_EXACT_HEADING)[0]
    if plain_front != front:
        raise ConvertedRefused(f"{worknode['worknode_id']}: the saved context cannot be reproduced from these plans; "
                               "restore the compile's pinned plans and packet")
    annotated = render_context(index, worknode, {}, 0, binding, converted, stats, selection=selection)[0]
    annotated_front, _, annotated_tail = annotated.rpartition(PACKET_EXACT_HEADING)
    return annotated_front + split + replace_generated_tokens(tail, annotated_tail)


GENERATED_TOKENS_START = re.compile(r"(?m)^(?:Retired exact tokens \(not live; do not use\):|Exact tokens with a scoped or "
                                    r"retired use \(live only as these lines say\):)$")


def generated_tokens_span(text: str) -> tuple[int, int] | None:
    match = GENERATED_TOKENS_START.search(text)
    if match is None:
        return None
    later = re.search(r"(?m)^## ", text[match.start():])
    return match.start(), match.start() + later.start() if later else len(text)


def replace_generated_tokens(saved: str, annotated: str) -> str:
    fresh = generated_tokens_span(annotated)
    generated = annotated[fresh[0]:fresh[1]] if fresh else ""
    held = generated_tokens_span(saved)
    if held is not None:
        return saved[:held[0]] + generated + saved[held[1]:]
    if not generated:
        return saved
    later = re.search(r"(?m)^## ", saved)
    at = later.start() if later else len(saved)
    return saved[:at] + generated + saved[at:]


def prerequisites_section(worknode: dict[str, Any]) -> list[str]:
    if not worknode.get("prerequisites"):
        return []
    sections = [PACKET_PREREQUISITES_HEADING]
    for entry in worknode["prerequisites"]:
        if entry["state"] == "landed":
            provided = ("landed; its paths: " + ", ".join(entry["provides"])) if entry["provides"] else "landed"
        else:
            provided = (("planned; its interface: " + "; ".join(entry["provides"])) if entry["provides"]
                        else "planned; its interface is not drafted yet")
        sections.append(f"- {entry['worknode_id']} ({provided})\n")
    return sections


def brief_context(context_text: str, worknode: dict[str, Any]) -> str:
    cut = context_text.rfind(PACKET_EXACT_HEADING)
    head, tail = context_text, ""
    if cut >= 0:
        head, tail = context_text[:cut], context_text[cut + len(PACKET_EXACT_HEADING):]
        later = re.search(r"(?m)^## (?:[6-9]|[1-9][0-9]+)\. ", tail)
        tail = tail[later.start():] if later else ""
        if tail.startswith(PACKET_PREREQUISITES_HEADING):
            after = re.search(r"(?m)^## (?:[7-9]|[1-9][0-9]+)\. ", tail)
            tail = tail[after.start():] if after else ""
    parts = [head.rstrip(), "\n".join(prerequisites_section(worknode)).rstrip(), tail.rstrip()]
    return "\n\n".join(part for part in parts if part)


def canonical_request_validator(root: Path) -> jsonschema.Draft202012Validator:
    handoff = json.loads((root / "Plans/plans_to_code_handoff.schema.json").read_text(encoding="utf-8"))
    schema = {"$schema": handoff.get("$schema", "https://json-schema.org/draft/2020-12/schema"),
              "$defs": handoff["$defs"], "$ref": "#/$defs/worknode_request"}
    return jsonschema.Draft202012Validator(schema)


def envelope_validator(schema_path: Path) -> jsonschema.Draft202012Validator:
    return jsonschema.Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))


def contains_fill(value: Any) -> bool:
    if isinstance(value, str):
        return FILL in value
    if isinstance(value, dict):
        return any(contains_fill(item) for item in value.values())
    if isinstance(value, list):
        return any(contains_fill(item) for item in value)
    return False


def render_criteria(worknode: dict[str, Any]) -> list[str]:
    rendered = []
    for item in worknode["acceptance_items"]:
        rendered.append(
            f"{item['item_id']} Action: {item['action']} Result: {item['result']} Second look: {item['second_look']} "
            f"Still works: {item['still_works']} Check: "
            + "; ".join(f"{check['check_id']} ({check['completion_command']})" for check in item_checks(item)))
    return rendered


def with_placeholders(value: Any) -> Any:
    if isinstance(value, str):
        return value.replace(FILL, "unfilled_placeholder_text") if FILL in value else value
    if isinstance(value, dict):
        return {key: with_placeholders(item) for key, item in value.items()}
    if isinstance(value, list):
        return [with_placeholders(item) for item in value]
    return value


def compiled_from(worknode: dict[str, Any], version: tuple[int, ...]) -> bool:
    written = re.findall(r"\d+", str(worknode.get("provenance", {}).get("compiler_version", "")))[:len(version)]
    return tuple(int(part) for part in written) >= version


def string_leaves(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in string_leaves(item)]
    if isinstance(value, list):
        return [text for item in value for text in string_leaves(item)]
    return []


def item_text(item: dict[str, Any]) -> str:
    check_values = [{key: value for key, value in check.items() if key != "fixtures"}
                    for check in [item.get("check", {})] + list(item.get("packed_checks") or []) if isinstance(check, dict)]
    return " ".join(string_leaves({key: value for key, value in item.items() if key not in ("check", "packed_checks")})
                    + string_leaves(check_values))


def criterion_numbers(text: str) -> set[str]:
    return {match.group(0).replace(",", "") for match in CRITERION_NUMBER.finditer(text)}


def weakened_terms(criterion: str, carried: str) -> list[str]:
    flat = " ".join(carried.replace("`", "").lower().split())
    lost = sorted(criterion_numbers(criterion) - criterion_numbers(carried), key=lambda number: (len(number), number))
    lost += sorted({word.lower() for word in CRITERION_MODAL.findall(criterion)}
                   - {word.lower() for word in CRITERION_MODAL.findall(carried)})
    cases = {" ".join((quoted or written).lower().split()) for quoted, written in CRITERION_CASE.findall(criterion)}
    lost += [f"`{case}`" for case in sorted(cases) if case not in flat]
    return lost


def never_drop_trace(index: PlanIndex, worknode: dict[str, Any], sources: list[str],
                     parts: dict[str, dict[str, Any]]) -> tuple[list[str], list[str], list[str], list[str]]:
    traced: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for item in worknode["acceptance_items"]:
        for source in item["source_acceptance_unit_ids"]:
            traced[source].append(item)
    entries = [entry for part in parts.values() for entry in part.get("leftovers", [])] + [
        entry for finding in worknode["findings"] for entry in finding.get("leftovers", [])]
    named = {source for entry in entries if entry.get("worknode_id") and entry["worknode_id"] != worknode["worknode_id"]
             for source in entry.get("acceptance_unit_ids", [])}
    listed = {source for part in parts.values() for source in part.get("left_acceptance_unit_ids", [])} | {
        source for entry in entries for source in entry.get("acceptance_unit_ids", [])}
    missing: list[str] = []
    unnamed: list[str] = []
    unrecorded: list[str] = []
    weakened: list[str] = []
    for unit_id in sources:
        if unit_id not in index.units:
            continue
        for record in index.real_acceptance(unit_id):
            acceptance_id = record["acceptance_unit_id"]
            if acceptance_id in traced:
                lost = weakened_terms(record["criterion"], " ".join(item_text(item) for item in traced[acceptance_id]))
                if lost:
                    weakened.append(f"never-drop trace: {acceptance_id}'s criterion states {', '.join(lost)}, which no item "
                                    f"tracing it carries")
            elif acceptance_id in listed and acceptance_id not in named:
                unnamed.append(f"never-drop trace: acceptance unit {acceptance_id} is left over without naming a later "
                               "WorkNode id")
            elif acceptance_id not in named:
                missing.append(acceptance_id)
        for record, label in index.retired_acceptance(unit_id):
            acceptance_id = record["acceptance_unit_id"]
            if acceptance_id in traced:
                continue
            if any(acceptance_id in finding.get("text", "") or acceptance_id in finding.get("finding_id", "")
                   for finding in worknode["findings"]):
                weakened.append(f"never-drop trace: {acceptance_id} is retired, labelled \"{label}\"")
            else:
                unrecorded.append(f"never-drop trace: {acceptance_id} labels itself \"{label}\" and maps to no item, and no "
                                  "finding names it, so its retirement is not recorded")
    return missing, unnamed, unrecorded, weakened


def carrier_lines(worknode: dict[str, Any], parts: dict[str, dict[str, Any]]) -> tuple[list[str], list[str]]:
    entries = leftover_entries(worknode)
    held = {source for entry in entries for source in entry.get("acceptance_unit_ids") or []}
    entryless = [f"never-drop trace: acceptance unit {acceptance_id} is in left_acceptance_unit_ids with no leftovers entry; "
                 "from 0.11.0 each one has an entry with its share_ids and what, its worknode_id and wake null while no "
                 "later WorkNode exists" for acceptance_id in sorted(
                     {source for part in parts.values() for source in part.get("left_acceptance_unit_ids") or []} - held)]
    unnamed = [f"never-drop trace: the leftover entry for {', '.join(share or acceptance_id for acceptance_id, share in entry_shares(entry))} "
               "names no later WorkNode yet (worknode_id and wake null)" for entry in entries if entry.get("worknode_id") is None]
    return entryless, unnamed


def format_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    if worknode["status"] in GAP_REFUSED_STATUSES:
        problems += [f"finding {finding['finding_id']} is {finding['disposition']} on a {worknode['status']} WorkNode; gaps "
                     "are settled before the gate" for finding in worknode["findings"]
                     if finding["disposition"] in MANAGING_GAP_DISPOSITIONS]
    problems += [f"finding {finding['finding_id']} is a managing_decision without a decision_id"
                 for finding in worknode["findings"] if finding["disposition"] == "managing_decision" and not finding.get("decision_id")]
    if "creative" not in worknode:
        problems.append("creative is missing")
    elif worknode["creative"] != worknode.get("creative_prefill", worknode["creative"]) and not worknode.get("creative_reason"):
        problems.append(f"creative is {worknode['creative']} where creative_prefill is {worknode['creative_prefill']}, "
                        "with no creative_reason")
    if worknode["kind"] == "screen" and worknode.get("creative") not in CREATIVE_SHOWN:
        problems.append(f"kind screen needs creative gui or creative, not {worknode.get('creative')}")
    return problems


class HostNames:
    def __init__(self, table: Path | None = None, field: str = "hosts") -> None:
        self.table = table
        self.field = field
        self.error: str | None = None
        self.sha256 = "builtin"
        names: list[str] = list(BUILTIN_HOSTS)
        if table is not None:
            try:
                names = self.read_names(table, field)
                self.sha256 = sha256_file(table)
            except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
                self.error = f"host table {table} cannot be read: {type(error).__name__}: {error}"
                self.sha256 = None
                names = []
        self.names = names
        self.pattern = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True))
                                  + r")(?!\w)", re.I) if names else None

    @staticmethod
    def read_names(table: Path, field: str) -> list[str]:
        if table.suffix == ".toml":
            import tomllib
            value: Any = tomllib.loads(table.read_text(encoding="utf-8"))
        elif table.suffix == ".json":
            value = json.loads(table.read_text(encoding="utf-8"))
        else:
            raise ValueError("only a .json or .toml host table is read")
        for key in field.split("."):
            value = value[key]
        if isinstance(value, dict):
            names = list(value)
        elif isinstance(value, list):
            names = [entry if isinstance(entry, str) else entry["name"] for entry in value]
        else:
            raise TypeError(f"field {field} holds neither a list nor a table of hosts")
        names = [name.strip() for name in names if isinstance(name, str) and name.strip()]
        if not names:
            raise ValueError(f"field {field} names no host")
        return names

    def receipt(self) -> dict[str, Any]:
        return {"host_table": self.sha256 if self.table is not None else "builtin",
                "host_table_path": str(self.table) if self.table is not None else None, "host_table_field": self.field
                if self.table is not None else None, "host_names": self.names}


class WorkGraph:
    def __init__(self, paths: list[Path]) -> None:
        self.paths = list(paths)
        self.nodes: dict[str, dict[str, Any]] = {}
        self.coverage: dict[str, str] = {}
        self.inputs: list[dict[str, str]] = []
        self.skip_registers_in: dict[str, bool] = {}
        self.folders: dict[str, Path] = {}
        self.documents: dict[str, dict[str, Any] | None] = {}
        self.context_only: dict[str, Any] = {}
        for path in self.paths:
            receipt = json.loads(path.read_text(encoding="utf-8"))
            if receipt.get("stage") != "workgraph_construction":
                raise ValueError(f"{path} is not a workgraph_construction compile receipt")
            self.inputs.append({"path": str(path), "sha256": sha256_file(path)})
            if isinstance(receipt.get("skip_registers_in"), bool):
                self.skip_registers_in[str(path)] = receipt["skip_registers_in"]
            for entry in receipt["worknodes"]:
                self.nodes[entry["worknode_id"]] = entry
                self.folders[entry["worknode_id"]] = path.parent
            refused = {entry["worknode_id"] for entry in receipt.get("converted_refused", [])}
            self.coverage.update({unit_id: value for unit_id, value in receipt.get("coverage", {}).items()
                                  if value.startswith("WN-") and value not in refused})
            self.context_only.update(receipt.get("context_only") or {})

    def trace(self, worknode_id: str) -> tuple[set[str], list[dict[str, Any]]] | None:
        node = self.nodes.get(worknode_id)
        if node is None or "traced_acceptance_unit_ids" not in node:
            return None
        return set(node["traced_acceptance_unit_ids"]), node.get("leftovers", [])

    def shares(self, worknode_id: str) -> set[str] | None:
        node = self.nodes.get(worknode_id)
        if node is None or "traced_share_ids" not in node:
            return None
        return set(node["traced_share_ids"])

    def skeleton_path(self, worknode_id: str) -> Path | None:
        return self.folders[worknode_id] / f"{worknode_id}.json" if self.document(worknode_id) is not None else None

    def document(self, worknode_id: str) -> dict[str, Any] | None:
        if worknode_id not in self.documents:
            folder = self.folders.get(worknode_id)
            target = folder / f"{worknode_id}.json" if folder is not None else None
            try:
                found = json.loads(target.read_text(encoding="utf-8")) if target is not None and target.is_file() else None
            except (OSError, ValueError):
                found = None
            self.documents[worknode_id] = {key: value for key, value in found.items() if key not in ("reaches", "interface")} \
                if isinstance(found, dict) and found.get("worknode_id") == worknode_id else None
        return self.documents[worknode_id]

    def units_of(self, worknode_id: str) -> list[str]:
        document = self.document(worknode_id)
        if document is not None:
            return source_units(document)
        node = self.nodes.get(worknode_id) or {}
        if node.get("unit_ids"):
            return list(node["unit_ids"])
        return [unit_id for unit_id, value in self.coverage.items() if value == worknode_id]


class ScreenCatalogue:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.folder = path.parent
        self.sha256 = sha256_file(path)
        document = json.loads(path.read_text(encoding="utf-8"))
        self.shots: dict[str, dict[tuple[str, str], dict[str, str]]] = {}
        self.listed: dict[str, list[tuple[str, str]]] = {}
        self.parents: dict[str, str] = {str(screen["screen_id"]): str(screen["parent"])
                                        for screen in document.get("screens", [])
                                        if screen.get("kind") == "state" and screen.get("parent")}
        for screen in document.get("screens", []):
            self.shots[screen["screen_id"]] = {(look_key(shot["look"]), shot["size"]): shot for shot in screen.get("shots", [])
                                               if shot.get("png") and shot.get("png_sha256")}
            self.listed[screen["screen_id"]] = list(dict.fromkeys(
                (look_key(str(shot.get("look", ""))), str(shot.get("size", ""))) for shot in screen.get("shots", [])))

    def looks(self, screen_id: str) -> list[str]:
        return list(dict.fromkeys(look for look, _ in self.listed.get(screen_id, [])))

    def manifest(self, screen_id: str) -> dict[str, str] | None:
        relative = f"manifests/{screen_id}.json"
        target = self.folder / relative
        if not target.is_file():
            return None
        return {"path": relative, "sha256": sha256_file(target)}

    def maps(self, screen: dict[str, Any] | None) -> bool:
        return self.design_source(screen) is not None

    def design_source(self, screen: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(screen, dict) or not screen.get("look"):
            return None
        shot = self.shots.get(str(screen.get("pm7_screen", "")), {}).get(
            (look_key(str(screen["look"])), str(screen.get("window", ""))))
        if not shot:
            return None
        source: dict[str, Any] = {"catalogue_screen": screen["pm7_screen"], "path": shot["png"], "sha256": shot["png_sha256"]}
        manifest = self.manifest(screen["pm7_screen"])
        if manifest:
            source["manifest"] = manifest
        return source

    def resolve(self, relative: str) -> Path:
        target = Path(relative)
        return target if target.is_absolute() else self.folder / target

    def covered_screens(self, worknode: dict[str, Any]) -> dict[str, list[str]]:
        seen: dict[str, list[str]] = collections.defaultdict(list)
        screen = (worknode.get("context") or {}).get("screen")
        source = worknode.get("design_source")
        named = [("context.screen", screen.get("pm7_screen") if isinstance(screen, dict) else None)]
        if isinstance(source, dict):
            manifest = source.get("manifest")
            named.append(("design_source", source.get("catalogue_screen")))
            if isinstance(manifest, dict) and isinstance(manifest.get("path"), str):
                named.append(("design_source.manifest", Path(manifest["path"]).stem))
        named += [(f"{owner}'s visual check {check.get('check_id')}", found)
                  for owner, check in worknode_checks(worknode) if check.get("level") == "visual"
                  for found in re.findall(r"scr-[a-z0-9-]+", str(check.get("surface") or ""))]
        for where, screen_id in named:
            if isinstance(screen_id, str) and screen_id in self.listed:
                seen[self.parents.get(screen_id, screen_id)].append(where)
        return dict(seen)


def look_key(text: str) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", text.lower()))


def leftover_entries(worknode: dict[str, Any]) -> list[dict[str, Any]]:
    return [entry for part in worknode.get("unit_parts", []) for entry in part.get("leftovers") or []] + [
        entry for finding in worknode.get("findings", []) for entry in finding.get("leftovers") or []]


def worknode_trace(worknode: dict[str, Any]) -> tuple[set[str], list[dict[str, Any]]]:
    carried = {str(source) for _, holder in share_holders(worknode)
               for source in holder.get("source_acceptance_unit_ids") or []}
    return carried | {share.partition("#")[0] for share in traced_shares(worknode)}, leftover_entries(worknode)


def share_holders(worknode: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return [(item.get("item_id", "?"), item) for item in worknode.get("acceptance_items", [])] + [
        (str(journey.get("journey_id", "journey")), journey) for journey in journeys_of(worknode)]


def traced_shares(worknode: dict[str, Any]) -> set[str]:
    return {str(share) for _, holder in share_holders(worknode) for share in holder.get("share_ids") or []}


def entry_shares(entry: dict[str, Any]) -> list[tuple[str, str | None]]:
    ids = list(entry.get("acceptance_unit_ids") or [])
    shares = entry.get("share_ids")
    if isinstance(shares, list) and len(shares) == len(ids):
        return [(acceptance_id, str(share)) for acceptance_id, share in zip(ids, shares)]
    return [(acceptance_id, None) for acceptance_id in ids]


def follow_leftover(acceptance_id: str, own: str, target: str, files: dict[str, dict[str, Any]],
                    graph: WorkGraph | None, share: str | None = None) -> str | None:
    chain = [own]
    node = target
    named = share or acceptance_id
    while node not in chain:
        chain.append(node)
        route = " -> ".join(chain)
        held: set[str] | None = None
        if node in files:
            carried, entries = worknode_trace(files[node])
            held = traced_shares(files[node])
        elif graph is not None and node in graph.nodes:
            found = graph.trace(node)
            if found is None:
                return f"leftover {named} goes {route}, and the WorkGraph records no trace for {node}"
            carried, entries = found
            held = graph.shares(node)
            if share is not None and held is None:
                return (f"leftover {named} goes {route}, and {node} is known only from a WorkGraph receipt that records "
                        "no traced shares: give the carrier's file or a current WorkGraph receipt")
        else:
            return f"leftover {named} goes {route}, and {node} is in neither the checked set nor the WorkGraph"
        if share is not None and held is not None:
            if share in held:
                return None
            onward = [entry["worknode_id"] for entry in entries for _, sent in entry_shares(entry)
                      if sent == share and entry.get("worknode_id") and entry["worknode_id"] != node]
        else:
            if acceptance_id in carried:
                return None
            onward = [entry["worknode_id"] for entry in entries if acceptance_id in entry.get("acceptance_unit_ids", [])
                      and entry.get("worknode_id") and entry["worknode_id"] != node]
        if not onward:
            if share is not None and held is not None:
                return (f"leftover {named} goes {route}, and {node} lists it in no item's or journey's share_ids and "
                        "forwards it in no leftover entry of its own")
            return (f"leftover {named} goes {route}, and {node} holds it neither in an item nor in a leftover entry "
                    "of its own")
        node = onward[0]
    return f"leftover {named} goes {' -> '.join(chain + [node])}, a cycle that never reaches a check"


def leftover_target_problems(worknode: dict[str, Any], files: dict[str, dict[str, Any]], graph: WorkGraph | None) -> list[str]:
    own = worknode["worknode_id"]
    problems = []
    for entry in leftover_entries(worknode):
        target = entry.get("worknode_id")
        if not target:
            continue
        if target == own:
            problems.append(f"leftover entry for {', '.join(entry.get('acceptance_unit_ids', []))} names the WorkNode itself")
            continue
        for acceptance_id, share in entry_shares(entry):
            problem = follow_leftover(acceptance_id, own, target, files, graph, share)
            if problem:
                problems.append(problem)
    return problems


def share_form_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for entry in leftover_entries(worknode):
        ids = list(entry.get("acceptance_unit_ids") or [])
        shares = entry.get("share_ids")
        named = f"leftover entry for {', '.join(ids) or 'no id'}"
        if not isinstance(shares, list) or not shares:
            problems.append(f"{named} has no share_ids; from 0.11.0 each entry names one share per acceptance id, "
                            "<id>#<n>, in order")
        elif len(shares) != len(ids) or any(not SHARE_ID.fullmatch(str(share)) or str(share).split("#")[0] != acceptance_id
                                            for acceptance_id, share in zip(ids, shares)):
            problems.append(f"{named} has share_ids {shares}, which are not one <id>#<n> per acceptance id, in order")
        elif len(set(shares)) != len(shares):
            problems.append(f"{named} names a share twice in share_ids {shares}")
        if not named_text(entry.get("what")):
            problems.append(f"{named} has no what saying what the parts it leaves over are")
    for owner, holder in share_holders(worknode):
        sources = set(holder.get("source_acceptance_unit_ids") or [])
        for share in holder.get("share_ids") or []:
            match = SHARE_ID.fullmatch(str(share))
            if not match or match["id"] not in sources:
                problems.append(f"{owner} lists share {share}, which is not <id>#<n> for one of its "
                                f"source_acceptance_unit_ids ({', '.join(sorted(sources)) or 'none'})")
    return problems


def share_chain_problems(known: dict[str, dict[str, Any]], graph: WorkGraph | None) -> list[tuple[list[str], str]]:
    holders: dict[str, list[tuple[str, str | None]]] = collections.defaultdict(list)
    lists: dict[str, set[str] | None] = {}
    nodes: dict[str, list[dict[str, Any]]] = {}
    for node_id, node in (graph.nodes.items() if graph is not None else []):
        nodes[node_id] = list(node.get("leftovers") or [])
        lists[node_id] = graph.shares(node_id)
    for worknode_id, document in known.items():
        nodes[worknode_id] = leftover_entries(document)
        lists[worknode_id] = traced_shares(document)
    for node_id, entries in nodes.items():
        for entry in entries:
            for _, share in entry_shares(entry):
                if share is not None:
                    holders[share].append((node_id, entry.get("worknode_id")))
    problems = []
    for share, held in sorted(holders.items()):
        places = sorted({node for node, _ in held})
        doubled = sorted(node for node, count in collections.Counter(node for node, _ in held).items() if count > 1)
        if doubled:
            problems.append((places, f"share {share} is left over by more than one entry in {', '.join(doubled)}; a share "
                                     "has one entry in each WorkNode of its chain"))
            continue
        targets = {node: target for node, target in held}
        origins = sorted(node for node in targets if node not in set(targets.values()))
        if len(origins) != 1:
            problems.append((places, f"share {share} has {len(origins)} origins ({', '.join(origins) or 'none'}) among "
                                     f"the WorkNodes leaving it over ({', '.join(places)}); one WorkNode first leaves a "
                                     "share over and each later entry is in the WorkNode the one before names"))
            continue
        chain, node = [origins[0]], targets[origins[0]]
        while node in targets and node not in chain:
            chain.append(node)
            node = targets[node]
        if node in chain or len(chain) != len(targets):
            problems.append((places, f"share {share} is left over by {', '.join(places)}, which do not form one chain from "
                                     f"{origins[0]}: it runs {' -> '.join(chain + ([node] if node else []))}"))
            continue
        if node and node in lists and lists[node] is None:
            problems.append((places + [node], f"share {share} goes {' -> '.join(chain + [node])}, and {node} is known only "
                                              "from a WorkGraph receipt that records no traced shares: give the carrier's "
                                              "file or a current WorkGraph receipt"))
        elif node and lists.get(node) is not None and share not in lists[node]:
            problems.append((places + [node], f"share {share} goes {' -> '.join(chain + [node])}, and {node} lists it in no "
                                              "item's or journey's share_ids and forwards it in no entry of its own"))
    for node_id, listed in sorted(lists.items()):
        for share in sorted(listed or ()):
            sent_here = [holder for holder, target in holders.get(share, []) if target == node_id]
            if not sent_here:
                problems.append(([node_id], f"{node_id} lists share {share} in share_ids, but no leftover entry in the set "
                                            "or the WorkGraph sends that share to it"))
    return problems


def landed_paths(worknode: dict[str, Any]) -> list[str]:
    return sorted(set(worknode["request"]["write_set_candidates"]) - {FILL})


def prerequisite_entry(worknode_id: str, known: dict[str, dict[str, Any]]) -> dict[str, Any]:
    other = known.get(worknode_id)
    if other is not None and other.get("status") in LANDED_STATES:
        return {"worknode_id": worknode_id, "state": "landed", "provides": landed_paths(other)}
    return {"worknode_id": worknode_id, "state": "planned", "provides": list(other.get("interface") or []) if other else []}


def expected_prerequisites(worknode: dict[str, Any], unit_owner: Any) -> set[str]:
    expected = set(worknode["request"]["ordering"]["depends_on"])
    for unit_id in worknode["context"]["depends_outside_ids"]:
        owner = unit_owner(unit_id)
        if owner:
            expected.add(owner)
    expected.discard(worknode["worknode_id"])
    return expected


def graph_order(edges: dict[str, set[str]]) -> dict[str, int]:
    remaining = {node: set(targets) & set(edges) for node, targets in edges.items()}
    order: list[str] = []
    placed: set[str] = set()
    while remaining:
        ready = sorted(node for node, targets in remaining.items() if targets <= placed)
        node = ready[0] if ready else sorted(remaining)[0]
        order.append(node)
        placed.add(node)
        del remaining[node]
    return {node: position for position, node in enumerate(order)}


def known_order(graph: "WorkGraph | None", known: dict[str, dict[str, Any]]) -> dict[str, int]:
    edges: dict[str, set[str]] = collections.defaultdict(set)
    for node_id, node in (graph.nodes.items() if graph is not None else []):
        edges[node_id] |= set(node.get("depends_on") or [])
    for worknode_id, document in known.items():
        edges[worknode_id] |= set(document.get("request", {}).get("ordering", {}).get("depends_on") or [])
    for targets in list(edges.values()):
        for target in targets:
            edges.setdefault(target, set())
    return graph_order(edges)


def prerequisite_problems(worknode: dict[str, Any], files: dict[str, dict[str, Any]], unit_owner: Any,
                          order: dict[str, int] | None = None) -> list[str]:
    if "prerequisites" not in worknode:
        return ["prerequisites is missing"]
    actual = [entry["worknode_id"] for entry in worknode["prerequisites"]]
    expected = expected_prerequisites(worknode, unit_owner)
    order = order or {}
    wanted = sorted(expected, key=lambda other: (order.get(other, len(order)), other))
    problems = []
    if actual != wanted:
        problems.append(f"prerequisites {actual} differ from the WorkGraph's order and context.depends_outside_ids, "
                        f"which give {wanted}")
    for entry in worknode["prerequisites"]:
        if entry["worknode_id"] not in files:
            continue
        wanted = prerequisite_entry(entry["worknode_id"], files)
        if (entry.get("state"), entry.get("provides")) != (wanted["state"], wanted["provides"]):
            problems.append(f"prerequisite {entry['worknode_id']} is recorded {entry.get('state')} providing "
                            f"{entry.get('provides')}, but its file gives {wanted['state']} providing {wanted['provides']}")
    return problems


def held_checked(worknode: dict[str, Any]) -> bool:
    return any(isinstance(entry, dict) and entry.get("state") == "checked" for entry in worknode.get("state_history") or [])


def feature_problems(worknode: dict[str, Any]) -> list[str]:
    if worknode.get("set") not in FEATURE_SETS or worknode.get("features"):
        return []
    if worknode["status"] in FEATURE_STATES + LATER_FEATURE_STATES:
        return [f"features is missing on a {worknode['status']} set {worknode['set']} WorkNode"]
    if held_checked(worknode):
        return [f"features is missing on a {worknode['status']} set {worknode['set']} WorkNode that has held checked "
                "(state_history); features is required once a WorkNode has held checked, whatever its state now"]
    return []


def status_state_problems(worknode: dict[str, Any]) -> list[str]:
    history = worknode.get("state_history")
    status = worknode.get("status")
    if not history or status not in COORDINATOR_STATES:
        return []
    last = history[-1].get("state") if isinstance(history[-1], dict) else None
    if status != last:
        return [f"status is {status}, a coordinator state, but the last state_history entry's state is {last}; after "
                "hand-off status is the coordinator's latest state, the same as that entry's"]
    return []


def named_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


NO_SINGLE_RULE_CREDIT = "no single-rule credit"


def check_dispositions(worknode: dict[str, Any]) -> dict[str, list[str]]:
    listing: dict[str, list[str]] = collections.defaultdict(list)
    for entry in reach_entries(worknode):
        for rule in entry.get("rules") or []:
            if isinstance(rule, dict):
                for check_id in rule.get("check_ids") or []:
                    listing[str(check_id)].append(rule.get("disposition") or "tests")
    return listing


def uncredited_checks(worknode: dict[str, Any]) -> set[str]:
    return {check_id for check_id, kinds in check_dispositions(worknode).items()
            if all(kind in UNCREDITED_DISPOSITIONS for kind in kinds)}


UNCREDITED_BREAKS = {
    "named_gap": "for a named gap's passing payload, the copy refuses that valid payload",
    "shadowed": "for a shadowed rule's passing neighbour, the copy refuses that valid payload, and for its reachable "
                "outcome, the copy breaks the earlier outcome the check expects, so its input reaches a later outcome",
    "human_only": "for a human_only observation, the copy breaks the permitted boundary or lifecycle step the check "
                  "observes",
}


def patch_lines(worknode: dict[str, Any], checks: list[dict[str, Any]]) -> list[str]:
    marked, kinds = uncredited_checks(worknode), check_dispositions(worknode)
    lines = []
    for check in checks:
        check_id = str(check.get("check_id"))
        lines.append(f"- `.pmb/broken/{check_id}.patch`: the broken copy of `{check_id}` "
                     f"({check.get('broken_copy') or 'not stated'}); the check must fail on it.")
        if check_id in marked:
            lines.append(f"  `{check_id}` carries {NO_SINGLE_RULE_CREDIT} (only "
                         + ", ".join(sorted(set(kinds[check_id]))) + " rules list it): its broken copy breaks the "
                         "outcome the check detects and is never a rule deletion; "
                         + "; ".join(UNCREDITED_BREAKS[kind] for kind in sorted(set(kinds[check_id]))) + ".")
    return lines


def broken_copy_problems(worknode: dict[str, Any], earlier: bool) -> list[str]:
    return [f"{owner} check {check.get('check_id')} names no broken_copy: the plausible wrong build it must fail, in words"
            for owner, check in worknode_checks(worknode)
            if not named_text(check.get("broken_copy")) and not (
                earlier and check.get("loop_kind") == "stays" and named_text(check.get("fails_on_base_because")))]


def wiring_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for position, row in enumerate(worknode.get("wiring") or []):
        if not isinstance(row, dict):
            continue
        named = f"wiring row {position + 1} ({row.get('ui_element_id')})"
        if "side" in row and "sides" in row:
            problems.append(f"{named} holds both side and sides; a row holds one of them")
        if row.get("kind") == "local_action":
            if not str(row.get("contract_ref") or "").strip():
                problems.append(f"{named} is a local_action with no contract_ref naming the file and key that define the "
                                "typed action")
            if str(row.get("ui_command_id", "")).startswith("cmd."):
                problems.append(f"{named} is a local_action whose ui_command_id {row.get('ui_command_id')} is a cmd. "
                                "domain command; a typed local action never names a domain command")
        if "handler_location" in row and row["handler_location"] is None:
            if row.get("kind") != "local_action":
                problems.append(f"{named} is a {row.get('kind') or 'command'} row with handler_location null; only a "
                                "local_action row may name no handler, and a command row keeps a string handler_location")
                continue
            sides = row.get("sides") if isinstance(row.get("sides"), list) else None
            if (sides is not None and "handler" in sides) or row.get("side") in ("handler", "all"):
                problems.append(f"{named} is a local_action with handler_location null that still names a handler side "
                                f"({'sides holds handler' if sides is not None else 'side ' + str(row.get('side'))}); with "
                                "no handler, sides holds element and command only, and side is neither handler nor all")
            if sides is not None and not {"element", "command"} <= set(sides) and not row.get("other_side_worknodes"):
                problems.append(f"{named} is a local_action with handler_location null whose sides lack "
                                f"{', '.join(side for side in ('element', 'command') if side not in sides)}, with no "
                                "other_side_worknodes supplying them")
    return problems


TOUCH_CLOSURE = "Plans/touch_closure.json"


PRODUCTION_MATRIX = "Plans/Wiring_Matrix.production.json"


class ContractLists:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.loaded: dict[str, tuple[Any, str | None]] = {}
        self.earlier: dict[tuple[str, str], tuple[Any, str | None]] = {}

    def at(self, commit: str, relative: str) -> tuple[Any, str | None]:
        if (commit, relative) not in self.earlier:
            try:
                shown = subprocess.run(["git", "-C", str(self.root), "show", f"{commit}:{relative}"], capture_output=True,
                                       check=False)
            except OSError as error:
                self.earlier[(commit, relative)] = (None, f"git cannot run ({type(error).__name__})")
                return self.earlier[(commit, relative)]
            if shown.returncode != 0:
                reason = " ".join(shown.stderr.decode("utf-8", "replace").split())[:160]
                self.earlier[(commit, relative)] = (None, f"git show {commit}:{relative} at --root {self.root} fails "
                                                          f"({reason or f'exit {shown.returncode}'})")
            else:
                try:
                    self.earlier[(commit, relative)] = (json.loads(shown.stdout.decode("utf-8")), None)
                except (UnicodeDecodeError, ValueError) as error:
                    self.earlier[(commit, relative)] = (None, f"{relative} at {commit} cannot be read as JSON "
                                                              f"({type(error).__name__})")
        return self.earlier[(commit, relative)]

    def document(self, relative: str) -> tuple[Any, str | None]:
        if relative not in self.loaded:
            target = self.root / relative
            try:
                self.loaded[relative] = (json.loads(target.read_text(encoding="utf-8")), None)
            except FileNotFoundError:
                self.loaded[relative] = (None, f"{relative} is not under --root {self.root}")
            except (OSError, ValueError) as error:
                self.loaded[relative] = (None, f"{relative} cannot be read as JSON ({type(error).__name__})")
        return self.loaded[relative]


def touch_row_problems(named: str, row: dict[str, Any], reference: str, document: Any, action_id: str) -> list[str]:
    columns = document.get("row_columns") if isinstance(document, dict) else None
    rows = document.get("rows") if isinstance(document, dict) else None
    if not isinstance(columns, list) or not isinstance(rows, list) or not {
            "action_id", "action_kind", "profile_id"} <= set(columns):
        return [f"{named}: contract_ref {reference}: {TOUCH_CLOSURE} has no rows read by row_columns naming "
                "action_id, action_kind and profile_id"]
    read = [dict(zip(columns, entry)) for entry in rows if isinstance(entry, list) and len(entry) == len(columns)]
    matched = [entry for entry in read if entry.get("action_id") == action_id]
    typed = [entry for entry in matched if entry.get("action_kind") == "ui_action"]
    if not matched:
        return [f"{named}: contract_ref {reference}: {TOUCH_CLOSURE}'s rows hold no row with action_id {action_id}"]
    if len(typed) != 1:
        kinds = sorted({str(entry.get("action_kind")) for entry in matched})
        return [f"{named}: contract_ref {reference}: {TOUCH_CLOSURE} holds {len(typed)} rows with action_id "
                f"{action_id} and action_kind ui_action (kinds there: {', '.join(kinds)}); the row form needs exactly one"]
    profile_id = typed[0].get("profile_id")
    profile = next((entry for entry in document.get("profiles") or []
                    if isinstance(entry, dict) and entry.get("profile_id") == profile_id), None)
    problems = []
    if row.get("ui_command_id") != action_id:
        problems.append(f"{named}: ui_command_id {row.get('ui_command_id')} is not the typed action's action_id "
                        f"{action_id} that contract_ref names")
    if profile is None:
        problems.append(f"{named}: contract_ref {reference}: the row's profile {profile_id} is not in "
                        f"{TOUCH_CLOSURE}'s profiles")
        return problems
    triggers = [trigger for trigger in profile.get("gui_triggers") or [] if isinstance(trigger, str)]
    if row.get("ui_element_id") not in triggers:
        problems.append(f"{named}: ui_element_id {row.get('ui_element_id')!r} is not one of profile {profile_id}'s "
                        f"gui_triggers quoted exactly ({len(triggers)} there) for {reference}")
    declared = list(dict.fromkeys(LOCAL_ROUTE.findall(str(profile.get("handler_owner") or ""))))
    problems.extend(local_route_problems(named, row, f"{reference} (profile {profile_id}'s handler_owner)", declared, False))
    return problems


def action_container_absent(document: Any, file: str, list_name: str) -> bool:
    if not isinstance(document, dict):
        return False
    if file == TOUCH_CLOSURE and list_name == "rows":
        return "rows" not in document and "row_columns" not in document
    return list_name not in document


def holds_action(document: Any, file: str, list_name: str, action_id: str) -> bool:
    if action_container_absent(document, file, list_name):
        return False
    if not isinstance(document, dict):
        return True
    if file == TOUCH_CLOSURE and list_name == "rows":
        columns, rows = document.get("row_columns"), document.get("rows")
        if not isinstance(columns, list) or not isinstance(rows, list) or "action_id" not in columns:
            return True
        at = columns.index("action_id")
        return any(isinstance(entry, list) and len(entry) == len(columns) and entry[at] == action_id for entry in rows)
    entries = document.get(list_name)
    if not isinstance(entries, list):
        return True
    return any(isinstance(item, dict) and item.get("action_id") == action_id for item in entries)


LOCAL_ROUTE = re.compile(r"handlers::[A-Za-z0-9_]+(?:::[A-Za-z0-9_]+)*")


def local_route_problems(named: str, row: dict[str, Any], reference: str, declared: list[str], whole: bool) -> list[str]:
    given = row.get("handler_location")
    if given is None and (not whole or not declared):
        return []
    if given is not None and given in declared:
        return []
    route = ("names no local route, so handler_location is null" if not declared else
             f"names the local route{'s' if len(declared) > 1 else ''} {', '.join(declared)}")
    return [f"{named}: handler_location {given!r} is not the local route {reference} declares: it {route}; a "
            "local_action row's handler_location is the route its owner names at the same plans pin, and null when "
            "the owner names none"]


REMOVAL_REMEDY = ("; a row whose action the plan at the WorkNode's head no longer holds resolves against the action's "
                  "complete retired entry when the plan keeps one, and otherwise names prior_plan_head, a plans commit at "
                  "which its contract_ref (or production-matrix key) still resolves; a tombstone or retired list that "
                  "holds only the action's id needs prior_plan_head too")
ID_ONLY_REMEDY = ("which confirms the retirement but cannot check the row's other columns, so a removal row resolved "
                  "through an id-only tombstone or retired list also names prior_plan_head, and its command, handler and "
                  "consumer are checked against the complete prior row there")


RETIRED_ROWS_FILE = "Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json"
COMMAND_COLUMNS = ("ui_command_id", "handler_location")


def retired_production_rows(contracts: ContractLists) -> tuple[set[str], list[re.Pattern[str]]]:
    document, _ = contracts.document(RETIRED_ROWS_FILE)
    census = document.get("control_census") if isinstance(document, dict) else None
    rows: set[str] = set()
    families: list[re.Pattern[str]] = []
    for key, value in (census.items() if isinstance(census, dict) else []):
        if not str(key).startswith("retired_rows") or not isinstance(value, dict):
            continue
        rows |= {str(row) for row in value.get("rows") or [] if isinstance(row, str)}
        families += [re.compile("".join("[^.]+" if part.startswith("<") else re.escape(part)
                                        for part in re.split(r"(<[^>]+>)", family) if part))
                     for family in value.get("families") or [] if isinstance(family, str)]
    return rows, families


def command_column_problems(named: str, row: dict[str, Any], entry: Any, where: str) -> list[str]:
    if not isinstance(entry, dict):
        return [f"{named}: {where}'s entry {row.get('ui_element_id')!r} is not an object"]
    return [f"{named}: {column} {row.get(column)!r} is not {where}'s {entry.get(column)!r} for "
            f"{row.get('ui_element_id')}; every column a wiring row names is the entry's own"
            for column in COMMAND_COLUMNS if row.get(column) is not None and entry.get(column) != row.get(column)]


def command_row_problems(named: str, row: dict[str, Any], contracts: ContractLists) -> list[str]:
    element = row.get("ui_element_id")
    prior = row.get("prior_plan_head")
    matrix, trouble = contracts.document(PRODUCTION_MATRIX)
    entries = matrix.get("entries") if isinstance(matrix, dict) else None
    if isinstance(entries, dict) and element in entries:
        return command_column_problems(named, row, entries[element], f"the production matrix {PRODUCTION_MATRIX}")
    if prior:
        earlier, trouble_then = contracts.at(str(prior), PRODUCTION_MATRIX)
        before = earlier.get("entries") if isinstance(earlier, dict) else None
        if trouble_then:
            return [f"{named}: prior_plan_head {prior}: {trouble_then}"]
        if not isinstance(before, dict) or element not in before:
            return [f"{named}: the production matrix {PRODUCTION_MATRIX} at prior_plan_head {prior} holds no entry "
                    f"{element!r}; prior_plan_head names a plans commit at which the removed row's whole entry still "
                    "resolves"]
        return command_column_problems(named, row, before[element],
                                       f"the production matrix {PRODUCTION_MATRIX} at prior_plan_head {prior}")
    rows, families = retired_production_rows(contracts)
    where = (f"the production matrix {PRODUCTION_MATRIX} holds no entry {element!r}" if trouble is None
             else f"{trouble}, so the production matrix holds no entry {element!r}")
    if element in rows or any(family.fullmatch(str(element)) for family in families):
        return [f"{named}: {where} at --root {contracts.root}, and the retired-row list ({RETIRED_ROWS_FILE} "
                f"control_census.retired_rows_*) names it only by its id ({'a row' if element in rows else 'a family'}), "
                f"{ID_ONLY_REMEDY}; the row has no prior_plan_head"]
    return [f"{named}: {where} at --root {contracts.root}, the retired-row list ({RETIRED_ROWS_FILE} "
            "control_census.retired_rows_*) does not name it, and the row has no prior_plan_head; a command row resolves "
            "in the live production matrix, and a removed one against its whole prior entry at prior_plan_head, every "
            "column checked (the retired-row list holds ids only, so it confirms a retirement but never stands in for "
            "the prior row)"]


def wiring_resolve_problems(worknode: dict[str, Any], contracts: ContractLists) -> list[str]:
    problems = []
    for position, row in enumerate(worknode.get("wiring") or []):
        if not isinstance(row, dict):
            continue
        named = f"wiring row {position + 1} ({row.get('ui_element_id')})"
        prior = row.get("prior_plan_head")
        if row.get("kind", "command") == "command":
            problems.extend(command_row_problems(named, row, contracts))
            continue
        if row.get("kind") != "local_action" or not named_text(row.get("contract_ref")):
            continue
        reference = str(row["contract_ref"])
        file, _, fragment = reference.partition("#")
        list_name, _, action_id = fragment.partition("/")
        if not file or not list_name or not action_id:
            problems.append(f"{named}: contract_ref {reference} is not <file>#<list>/<action_id>")
            continue
        document, trouble = contracts.document(file)
        if trouble and not prior:
            problems.append(f"{named}: contract_ref {reference} names {trouble}" + REMOVAL_REMEDY)
            continue
        id_only = not trouble and id_only_entry(document, file, list_name, action_id)
        if trouble or id_only or not holds_action(document, file, list_name, action_id):
            if not prior:
                if id_only:
                    problems.append(f"{named}: contract_ref {reference}: {file}'s {list_name} entry for {action_id} holds "
                                    f"only its id (no gui_consumer), {ID_ONLY_REMEDY}; the row has no prior_plan_head")
                    continue
                problems.extend(problem + REMOVAL_REMEDY
                                for problem in local_action_problems(named, row, reference, file, list_name, action_id,
                                                                     document))
                continue
            document, trouble = contracts.at(str(prior), file)
            if trouble:
                problems.append(f"{named}: prior_plan_head {prior}: {trouble}")
                continue
            if not holds_action(document, file, list_name, action_id):
                problems.append(f"{named}: contract_ref {reference} does not resolve at prior_plan_head {prior}: {file} "
                                f"there holds no {'row' if list_name == 'rows' else 'entry'} with action_id {action_id}; "
                                "prior_plan_head names a plans commit at which the removed action's entry still resolves")
                continue
            if id_only_entry(document, file, list_name, action_id):
                problems.append(f"{named}: contract_ref {reference}: at prior_plan_head {prior} {file}'s {list_name} "
                                f"entry for {action_id} holds only its id too; prior_plan_head names a plans commit at "
                                "which the removed action's complete entry still resolves")
                continue
            reference = f"{reference} at prior_plan_head {prior}"
        problems.extend(local_action_problems(named, row, reference, file, list_name, action_id, document))
    return problems


def id_only_entry(document: Any, file: str, list_name: str, action_id: str) -> bool:
    if file == TOUCH_CLOSURE and list_name == "rows":
        return False
    entries = document.get(list_name) if isinstance(document, dict) else None
    entry = next((item for item in entries if isinstance(item, dict) and item.get("action_id") == action_id), None) \
        if isinstance(entries, list) else None
    return entry is not None and not named_text(entry.get("gui_consumer"))


def local_action_problems(named: str, row: dict[str, Any], reference: str, file: str, list_name: str, action_id: str,
                          document: Any) -> list[str]:
    if file == TOUCH_CLOSURE and list_name == "rows":
        return touch_row_problems(named, row, reference, document, action_id)
    problems: list[str] = []
    entries = document.get(list_name) if isinstance(document, dict) else None
    entry = next((item for item in entries or [] if isinstance(item, dict) and item.get("action_id") == action_id), None)
    if not isinstance(entries, list):
        problems.append(f"{named}: contract_ref {reference}: {file} holds no list {list_name}")
    elif entry is None:
        problems.append(f"{named}: contract_ref {reference}: {file}'s {list_name} holds no entry with action_id "
                        f"{action_id}")
    else:
        if row.get("ui_command_id") != action_id:
            problems.append(f"{named}: ui_command_id {row.get('ui_command_id')} is not the typed action's action_id "
                            f"{action_id} that contract_ref names")
        if row.get("ui_element_id") != entry.get("gui_consumer"):
            problems.append(f"{named}: ui_element_id {row.get('ui_element_id')} is not the typed action's gui_consumer "
                            f"{entry.get('gui_consumer')!r} in {reference}")
        declared = [entry["handler"]] if isinstance(entry.get("handler"), str) else []
        problems.extend(local_route_problems(named, row, reference, declared, True))
    return problems


def ui_scoped(worknode: dict[str, Any]) -> list[str]:
    request = worknode.get("request") or {}
    reasons = []
    if worknode.get("kind") == "screen":
        reasons.append("kind screen")
    if worknode.get("creative") in CREATIVE_SHOWN:
        reasons.append(f"creative {worknode.get('creative')}")
    if request.get("capability_lane") == SCREEN_ROUTE:
        reasons.append(f"request.capability_lane {SCREEN_ROUTE}")
    slint = [path for path in request.get("write_set_candidates") or [] if str(path).endswith(".slint")]
    if slint:
        reasons.append(f"the .slint file {slint[0]} in its write set")
    return reasons


def ui_wiring_problems(worknode: dict[str, Any]) -> list[str]:
    reasons = ui_scoped(worknode)
    if not reasons or "wiring" in worknode:
        return []
    return [f"is UI-scoped ({', '.join(reasons)}) with no wiring field; an empty list says its build adds no interactive "
            "element, which the tier check at landing confirms"]


def draft_route_problems(worknode: dict[str, Any]) -> list[str]:
    if worknode.get("creative") not in CREATIVE_SHOWN:
        return []
    problems = []
    for run in (worknode.get("provenance") or {}).get("runs") or []:
        if not isinstance(run, dict) or run.get("stage") != DRAFTING_STAGE or run.get("model") == "script":
            continue
        model = str(run.get("model"))
        if model.startswith(DESIGN_DRAFTERS):
            continue
        if model == NEON_DRAFTER and worknode.get("design_brief"):
            continue
        why = ("with no design_brief" if model == NEON_DRAFTER else
               "which is neither Opus, Fable nor gemini-4-neon-xhigh with a design brief")
        problems.append(f"drafting run {run.get('run_id')} of a {worknode.get('creative')} WorkNode names model {model}, "
                        f"{why}; a gui or creative WorkNode is drafted by claude-opus-* or claude-fable-*, or by "
                        f"{NEON_DRAFTER} with an Opus or Fable design_brief")
    return problems


def exported_state_problems(worknode: dict[str, Any]) -> list[str]:
    history = worknode.get("state_history")
    if not history or not isinstance(history[-1], dict):
        return []
    last = history[-1].get("state")
    status = worknode.get("status")
    if last in EXPORTED_STATES and status != last:
        return [f"status is {status}, but the last state_history entry's state is {last}, which the hand-off or the "
                "coordinator exported; status equals it"]
    return []


def speed_relative_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        speed = check.get("speed")
        if not isinstance(speed, dict) or speed.get("relative") is not True:
            continue
        wrong = [f"{field} {speed.get(field)!r}" for field, wanted in (("bound", "at_most"), ("unit", "%"), ("value", 5))
                 if speed.get(field) != wanted or (field == "value" and isinstance(speed.get(field), bool))]
        if wrong:
            problems.append(f"{owner} speed check {check.get('check_id')} is relative with {', '.join(wrong)}; a relative "
                            "check has bound at_most, unit % and value 5, the floor of its regression limit")
    return problems


def check_id_rust_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        check_id = str(check.get("check_id"))
        if FILL in check_id:
            continue
        if not RUST_CHECK_ID.fullmatch(check_id):
            problems.append(f"{owner} check_id {check_id} is not a Rust test function name (^[a-z][a-z0-9_]*$)")
        elif check_id in RUST_KEYWORDS:
            problems.append(f"{owner} check_id {check_id} is a Rust keyword, which no test function may be named")
    return problems


def base_wording_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        text = str(check.get("fails_on_base_because") or "")
        if FILL in text:
            continue
        if check.get("loop_kind") == "stays" and not text.startswith(STAYS_WORDING):
            problems.append(f"{owner} check {check.get('check_id')} is a stays check whose fails_on_base_because does not "
                            f"start with \"{STAYS_WORDING}\" and the existing behavior it pins")
        elif check.get("loop_kind") == "changes" and text.startswith(STAYS_WORDING):
            problems.append(f"{owner} check {check.get('check_id')} is a changes check whose fails_on_base_because starts "
                            f"with \"{STAYS_WORDING}\"; a changes check names the assertion that fails on the base")
    return problems


def build_phases(root: Path) -> list[str] | None:
    try:
        schema = json.loads((root / BUILD_PHASE_SCHEMA).read_text(encoding="utf-8"))
        phases = schema["$defs"]["build_phase"]["enum"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return [str(phase) for phase in phases] if isinstance(phases, list) else None


def journey_phase_problems(worknode: dict[str, Any], known: dict[str, dict[str, Any]], phases: list[str] | None,
                           graph: "WorkGraph | None" = None) -> list[str]:
    if not journeys_of(worknode):
        return []
    if phases is None:
        return [f"the canonical build_phase enum ({BUILD_PHASE_SCHEMA}#/$defs/build_phase) cannot be read under --root, so "
                "the journey phase order could not be checked"]
    rank = {phase: position for position, phase in enumerate(phases)}
    own = ((worknode.get("request") or {}).get("ordering") or {}).get("build_phase")
    problems = []
    for journey in journeys_of(worknode):
        for listed in journey.get("worknode_ids") or []:
            if listed in known:
                other = ((known[listed].get("request") or {}).get("ordering") or {}).get("build_phase")
            elif graph is not None and "build_phase" in graph.nodes.get(listed, {}):
                other = graph.nodes[listed]["build_phase"]
            else:
                problems.append(f"journey {journey.get('journey_id', '?')}: phase of {listed} unknown: give its file or a "
                                "receipt from 0.13.0")
                continue
            if own in rank and other in rank and rank[own] < rank[other]:
                problems.append(f"journey {journey.get('journey_id', '?')}'s owner is in build_phase {own}, earlier than "
                                f"{listed}'s {other}; no journey orders its owner after a WorkNode of a later phase")
    return problems


def graph_journey_problems(documents: dict[str, dict[str, Any]], graph: "WorkGraph | None", phases: list[str] | None,
                           start_edges: dict[str, set[str]] | None = None) -> list[str]:
    problems = []
    for owner_id, document in sorted(documents.items()):
        if not journeys_of(document):
            continue
        problems += [f"{owner_id}: {problem}" for problem in journey_target_problems(document, set(documents), graph)]
        problems += [f"{owner_id}: {problem}" for problem in journey_phase_problems(document, documents, phases, graph)]
    edges: dict[str, set[str]] = collections.defaultdict(set)
    for node_id, node in (graph.nodes.items() if graph is not None else []):
        edges[node_id] |= set(node.get("depends_on", []))
    for worknode_id, document in documents.items():
        ordering = (document.get("request") or {}).get("ordering") or {}
        edges[worknode_id] |= set(ordering.get("depends_on") or []) | set(ordering.get("required_before_start") or [])
    for worknode_id, targets in (start_edges or {}).items():
        edges[worknode_id] |= set(targets)
    journeys = journey_edges(documents)
    completion = completion_edges(documents)
    for owner, listed in journeys.items():
        completion[owner] |= set(listed)
    together: dict[str, set[str]] = collections.defaultdict(set)
    for node, targets in list(edges.items()) + list(completion.items()):
        together[node] |= set(targets)
    problems += [text for _, text in journey_cycles(find_cycles(together), journeys, completion)]
    return problems


def screen_route_problems(worknode: dict[str, Any]) -> list[str]:
    if worknode.get("kind") == "screen":
        return []
    if worknode["request"].get("capability_lane") == SCREEN_ROUTE and worknode.get("creative") not in CREATIVE_SHOWN:
        return [f"request.capability_lane is {SCREEN_ROUTE}, the screen route, which needs creative gui or creative, not "
                f"{worknode.get('creative')}"]
    return []


def design_problems(worknode: dict[str, Any], catalogue: "ScreenCatalogue | None" = None,
                    handing: bool = False, gated_round8: bool = False,
                    for_dispatch: bool = False) -> tuple[list[str], list[str], list[str]]:
    bound: list[str] = []
    notes: list[str] = []
    refused: list[str] = []
    source = worknode.get("design_source")
    screen = (worknode.get("context") or {}).get("screen") or {}
    if (worknode.get("creative") in ("gui", "creative") and isinstance(source, dict) and not source.get("manifest")
            and catalogue is not None and catalogue.manifest(str(source.get("catalogue_screen", ""))) is not None):
        text = (f"design_source has no manifest, and the catalogue has manifests/{source.get('catalogue_screen')}.json for "
                "its screen; recompile --screen-catalogue writes it")
        (refused if (gated_round8 and handing) or for_dispatch else notes).append(
            text + ("; the hand-off runs refuse a gui or creative WorkNode without it" if gated_round8
                    else "; check --for-dispatch refuses a gui or creative WorkNode without it"))
    covered = catalogue.covered_screens(worknode) if catalogue is not None else {}
    if len(covered) > 1:
        (refused if handing or compiled_from(worknode, ROUND10_CHECKS_FROM) else notes).append(
            f"it builds {len(covered)} catalogue-covered screens ("
            + "; ".join(f"{screen_id}: {', '.join(where)}" for screen_id, where in sorted(covered.items()))
            + "); a WorkNode builds at most one catalogue-covered screen, with its states, and the managing step splits "
            "work that covers two into one WorkNode per covered screen, each with its own context.screen and "
            "design_source")
    if (for_dispatch and worknode.get("creative") == "creative" and not source and catalogue is not None
            and not compiled_from(worknode, ROUND10_CHECKS_FROM) and isinstance(screen, dict)
            and str(screen.get("pm7_screen", "")) in catalogue.listed):
        refused.append(f"context.screen names the catalogue-covered screen {screen.get('pm7_screen')}, and this creative "
                       "WorkNode, compiled before 0.13.0, has no design_source; with the catalogue, check --for-dispatch "
                       "refuses it at any version: a creative WorkNode that builds a covered screen pins its design like "
                       "a gui one, so the drafter adds the catalogue's look to context.screen when it has none, and "
                       "recompile --screen-catalogue writes design_source")
    if source and source.get("catalogue_screen") != screen.get("pm7_screen"):
        bound.append(f"design_source.catalogue_screen {source.get('catalogue_screen')} differs from context.screen.pm7_screen "
                     f"{screen.get('pm7_screen')}")
    catalogued = str(screen.get("pm7_screen", "")) if isinstance(screen, dict) else ""
    inherited = (catalogue is not None and compiled_from(worknode, ROUND10_CHECKS_FROM) and isinstance(screen, dict)
                 and not screen.get("look") and catalogued in catalogue.listed)
    look_fill = (f"context.screen names the catalogued screen {catalogued} with no look, and there is no "
                 "design_source: the drafter adds the catalogue's look for that screen to context.screen when its "
                 "context names it (otherwise an open_gap), and then recompile --screen-catalogue writes design_source")
    if worknode.get("creative") == "creative" and not source and catalogue is not None and compiled_from(
            worknode, ROUND10_CHECKS_FROM) and isinstance(screen, dict) and not contains_fill(screen):
        covered = ("; a creative WorkNode that builds a catalogue-covered screen or state pins that screen's design like "
                   "a gui one, and the hand-off runs refuse it without design_source")
        if inherited:
            (refused if handing else notes).append(f"{look_fill}{covered}")
        elif catalogue.maps(screen):
            (refused if handing else notes).append(
                f"context.screen names the catalogue-covered screen {catalogued}, and there is no design_source: "
                f"recompile --screen-catalogue writes it{covered}")
    if worknode.get("creative") == "gui" and not source:
        unmapped = ("creative is gui without design_source; only a faithful copy of a pinned design is gui, so this "
                    "WorkNode is creative")
        if handing and inherited:
            refused.append(f"{look_fill}; the hand-off runs refuse a gui WorkNode without it")
        elif handing:
            refused.append("creative is gui without design_source; the hand-off runs refuse it: recompile "
                           "--screen-catalogue writes design_source when the catalogue maps context.screen at its window "
                           "size and look, and otherwise the WorkNode is creative")
        elif inherited:
            notes.append(f"{look_fill}; the hand-off runs refuse a gui WorkNode without it")
        elif catalogue is not None and not catalogue.maps(screen):
            bound.append(unmapped)
        else:
            notes.append("creative is gui without design_source; recompile --screen-catalogue writes it when the catalogue "
                         "maps context.screen at its window size and look, and the hand-off runs refuse a gui WorkNode "
                         "without it")
    return bound, notes, refused


def design_manifest_problems(worknode: dict[str, Any], catalogue: "ScreenCatalogue | None") -> list[str]:
    source = worknode.get("design_source") or {}
    manifest = source.get("manifest") if isinstance(source, dict) else None
    if catalogue is None and (worknode.get("creative") == "gui" or (
            worknode.get("creative") == "creative" and bool(source))):
        listed = manifest.get("path") if isinstance(manifest, dict) else None
        return [f"design_source.manifest {listed or '(none)'} cannot be checked: --for-dispatch has no --screen-catalogue, "
                "and a gui WorkNode's manifest, or a creative one's with design_source, is checked against the "
                "catalogue's shots before dispatch"]
    if not isinstance(manifest, dict):
        return []
    listed = str(manifest.get("path", ""))
    target = Path(listed) if Path(listed).is_absolute() else catalogue.resolve(listed) if catalogue is not None else None
    if target is None:
        return [f"design_source.manifest {listed} cannot be checked: --for-dispatch has no --screen-catalogue to find it"]
    if not target.is_file():
        return [f"design_source.manifest {listed} is missing at {target}"]
    if sha256_file(target) != manifest.get("sha256"):
        return [f"design_source.manifest {listed} no longer matches its sha256 {str(manifest.get('sha256'))[:12]}: the "
                "catalogue's manifest changed since recompile wrote it; recompile --screen-catalogue writes it again"]
    if catalogue is None:
        return []
    try:
        document = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"design_source.manifest {listed} cannot be read as JSON ({type(error).__name__})"]
    shots = [shot for shot in document.get("shots") or [] if isinstance(shot, dict)] if isinstance(document, dict) else []
    screen_id = str(source.get("catalogue_screen", ""))
    have = {(look_key(str(shot.get("look", ""))), str(shot.get("size", ""))) for shot in shots}
    problems = [f"design_source.manifest {listed} lists no shot for look {look} at {size}, which the catalogue lists for "
                f"{screen_id}" for look, size in catalogue.listed.get(screen_id, []) if (look, size) not in have]
    problems += manifest_owner_problems(listed, target, document, screen_id, shots, catalogue)
    pins = [(f"design_source.manifest {listed}: shot {shot.get('look')} {shot.get('size')} {field}", shot.get(field),
             shot.get(f"{field}_sha256")) for shot in shots for field in ("png", "anchors", "test_data")]
    for named, relative, sha in pins:
        if not named_text(relative):
            problems.append(f"{named} is not listed")
            continue
        pinned = catalogue.resolve(str(relative))
        if not pinned.is_file():
            problems.append(f"{named} {relative} is missing at {pinned}")
        elif sha256_file(pinned) != sha:
            problems.append(f"{named} {relative} no longer matches its sha256 {str(sha)[:12]}")
    return problems


def manifest_owner_problems(listed: str, target: Path, document: Any, screen_id: str, shots: list[dict[str, Any]],
                            catalogue: "ScreenCatalogue") -> list[str]:
    problems = []
    named = f"design_source.manifest {listed}"
    stated = document.get("screen_id") if isinstance(document, dict) else None
    if stated != screen_id:
        problems.append(f"{named} has screen_id {stated!r}, not design_source.catalogue_screen {screen_id}")
    own = catalogue.folder / "manifests" / f"{screen_id}.json"
    if target.resolve() != own.resolve():
        problems.append(f"{named} is not the catalogue's own manifest for {screen_id} (manifests/{screen_id}.json in "
                        f"{catalogue.folder})")
    held = catalogue.shots.get(screen_id, {})
    for shot in shots:
        look, size = str(shot.get("look", "")), str(shot.get("size", ""))
        theirs = held.get((look_key(look), size))
        if theirs is None:
            problems.append(f"{named}: shot {look} {size} is not a shot the catalogue lists for {screen_id}")
            continue
        differing = [field for field in MANIFEST_SHOT_FIELDS if shot.get(field) != theirs.get(field)]
        if differing:
            problems.append(f"{named}: shot {look} {size} differs from the catalogue's shot for {screen_id} at that look "
                            f"and size in {', '.join(differing)}")
    return problems


MANIFEST_SHOT_FIELDS = ("png", "png_sha256", "anchors", "anchors_sha256")


def host_problems(worknode: dict[str, Any], hosts: HostNames) -> list[str]:
    if hosts.pattern is None:
        return []
    hits: list[str] = []

    def walk(value: Any, path: list[str]) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                where = path + [str(key)]
                if where not in (["state_history"], ["provenance", "runs"]):
                    walk(item, where)
        elif isinstance(value, list):
            for position, item in enumerate(value):
                walk(item, path + [str(position)])
        elif isinstance(value, str):
            hits.extend(f"names host {match.group(0)} in {'/'.join(path)}" for match in hosts.pattern.finditer(value))

    walk(worknode, [])
    return hits


def journeys_of(worknode: dict[str, Any]) -> list[dict[str, Any]]:
    return list(worknode.get("journeys") or []) + ([worknode["journey"]] if worknode.get("journey") else [])


def item_checks(item: dict[str, Any]) -> list[dict[str, Any]]:
    return [item["check"]] + [check for check in item.get("packed_checks") or [] if isinstance(check, dict)]


def worknode_checks(worknode: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return [(item["item_id"], check) for item in worknode.get("acceptance_items", []) for check in item_checks(item)] + [
        (journey.get("journey_id", "journey"), journey["check"]) for journey in journeys_of(worknode) if journey.get("check")]


PLANS_NAMED = re.compile(r"(?<![A-Za-z0-9_-])Plans/")
FENCE = re.compile(r"^\s*```")


def plan_text_checks(worknode: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return [(owner, check) for owner, check in worknode_checks(worknode) if check.get("oracle") == PLAN_TEXT_ORACLE]


def collapse_space(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def under_plans(path: Any) -> bool:
    text = str(path).removeprefix("./")
    return text.startswith("Plans/") and ".." not in PurePosixPath(text).parts


def heading_section(lines: list[str], anchor: str) -> tuple[str | None, str | None]:
    headings: list[tuple[int, int, str, str]] = []
    fenced = False
    for number, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        match = None if fenced else HEADING.match(line)
        if match:
            headings.append((number, len(match[1]), match[2].strip(), line.strip()))
    hits = [heading for heading in headings if anchor.strip() in (heading[2], heading[3])]
    if not hits:
        return None, f"no heading reads {anchor!r}"
    if len(hits) > 1:
        return None, f"{len(hits)} headings read {anchor!r}; the anchor names one"
    number, level = hits[0][0], hits[0][1]
    end = next((heading_top(lines, heading[0] + 1) - 1 for heading in headings if heading[0] > number and heading[1] <= level),
               len(lines))
    return "\n".join(lines[number:end]), None


def unit_section(index: "PlanIndex", unit_id: str) -> str:
    unit = index.units[unit_id]
    parts = [str(unit["source_location"].get("heading", "")), index.text(unit_id),
             index.references.unit_prose(unit_id)[0]]
    parts += [criterion_text(item) for item in unit.get("acceptance_criteria") or []]
    return "\n".join(part for part in parts if part)


def plan_text_section(spec: dict[str, Any], root: Path, index: "PlanIndex | None") -> tuple[str | None, str | None]:
    doc, anchor = spec.get("doc"), spec.get("anchor")
    if not isinstance(doc, str) or not under_plans(doc):
        return None, f"doc {doc!r} is not a file under Plans/ without a .. part"
    if not named_text(anchor):
        return None, "plan_text has no anchor"
    if index is not None and anchor in index.units:
        located = index.units[anchor]["source_location"].get("path")
        if located != doc.removeprefix("./"):
            return None, f"anchor {anchor} is a unit of {located}, not of {doc}"
        return unit_section(index, anchor), None
    target = root / doc
    if not target.is_file():
        return None, f"doc {doc} is not at --root {root}"
    return heading_section(target.read_text(encoding="utf-8").split("\n"), str(anchor))


def plan_text_result(owner: str, check: dict[str, Any], root: Path, index: "PlanIndex | None") -> dict[str, Any]:
    spec = check.get("plan_text") if isinstance(check.get("plan_text"), dict) else {}
    result: dict[str, Any] = {"owner": owner, "check_id": check.get("check_id"), "loop_kind": check.get("loop_kind"),
                              "doc": spec.get("doc"), "anchor": spec.get("anchor")}
    section, trouble = plan_text_section(spec, root, index) if spec else (None, "has no plan_text")
    if trouble:
        return dict(result, passed=False, trouble=trouble, missing_holds=[], present_lacks=[])
    text = collapse_space(section or "")
    missing = [str(entry) for entry in spec.get("holds") or [] if collapse_space(str(entry)) not in text]
    present = [str(entry) for entry in spec.get("lacks") or [] if collapse_space(str(entry)) in text]
    return dict(result, passed=not missing and not present, trouble=None, missing_holds=missing, present_lacks=present)


def plan_text_failure(result: dict[str, Any]) -> str:
    parts = [f"the section lacks {entry!r}" for entry in result["missing_holds"]]
    parts += [f"the section holds {entry!r}" for entry in result["present_lacks"]]
    return "; ".join(parts) or str(result.get("trouble"))


def plan_text_findings(worknode: dict[str, Any], root: Path, index: "PlanIndex | None") -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    for owner, check in plan_text_checks(worknode):
        result = plan_text_result(owner, check, root, index)
        if result["trouble"] or contains_fill(check.get("plan_text")):
            continue
        named = f"{owner} plan_text check {check.get('check_id')} ({result['doc']} at {result['anchor']})"
        if check.get("loop_kind") == "stays" and not result["passed"]:
            problems.append(f"{named} is a stays check failing at --root: {plan_text_failure(result)}; it passes at the "
                            "pinned head and must keep passing")
        elif check.get("loop_kind") == "changes" and result["passed"]:
            problems.append(f"{named} is a changes check passing at --root: the plan already holds what it requires, so "
                            "it shows no plan defect")
        elif check.get("loop_kind") == "changes":
            notes.append(f"{named} is a changes check failing at --root ({plan_text_failure(result)}): a plan defect; the "
                         "managing AI sends it to the plan step, and the WorkNode waits blocked with a plan_change wake "
                         "naming it")
    return problems, notes


def plan_text_form_problems(worknode: dict[str, Any], root: Path, index: "PlanIndex | None") -> list[str]:
    problems = []
    for owner, check in plan_text_checks(worknode):
        named = f"{owner} plan_text check {check.get('check_id')}"
        spec = check.get("plan_text")
        if not isinstance(spec, dict):
            problems.append(f"{named} has oracle plan_text but no plan_text")
            continue
        if not spec.get("holds") and not spec.get("lacks"):
            problems.append(f"{named} has neither holds nor lacks")
        _, trouble = plan_text_section(spec, root, index)
        if trouble:
            problems.append(f"{named}: {trouble}")
    return problems


def plan_only_problems(worknode: dict[str, Any]) -> list[str]:
    checks = worknode_checks(worknode)
    if not any(check.get("oracle") == PLAN_TEXT_ORACLE for _, check in checks):
        return []
    problems = []
    others = [f"{owner} {check.get('check_id')}" for owner, check in checks if check.get("oracle") != PLAN_TEXT_ORACLE]
    if others:
        problems.append(f"has plan_text checks and checks of other oracles ({', '.join(others)}): a plan_text check sits "
                        "only in a WorkNode whose every check is plan_text; the unit's plan part splits into its own "
                        "WorkNode (section 2's shares)")
    writes = [path for path in worknode["request"].get("write_set_candidates") or [] if path != FILL]
    if writes:
        problems.append(f"has a plan_text check and a write set ({', '.join(map(str, writes))}): a plan-only WorkNode's "
                        "write set is empty")
    return problems


def plan_dispatch_problems(worknode: dict[str, Any]) -> list[str]:
    named = [f"{owner} {check.get('check_id')}" for owner, check in plan_text_checks(worknode)]
    if not named:
        return []
    return [f"has plan_text checks ({', '.join(named)}): a plan-only WorkNode is never dispatched: the managing step "
            "keeps it"]


def plan_write_problems(worknode: dict[str, Any]) -> list[str]:
    writes = [str(path) for path in worknode["request"].get("write_set_candidates") or []
              if path != FILL and str(path).removeprefix("./").startswith("Plans/")]
    if not writes:
        return []
    return [f"request.write_set_candidates names {', '.join(writes)} under Plans/: the code repository has no Plans/ "
            "folder, so no build writes a plan file"]


def plan_paths_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        if check.get("oracle") == PLAN_TEXT_ORACLE:
            continue
        fields = [("surface", check.get("surface")), ("completion_command", check.get("completion_command"))]
        fields += [("inputs", entry) for entry in check.get("inputs") or []]
        fields += [("fixture path", fixture["path"]) for fixture in valid_fixtures(check)]
        named = sorted({field for field, value in fields if isinstance(value, str) and PLANS_NAMED.search(value)})
        if named:
            problems.append(f"{owner} check {check.get('check_id')} names a Plans/ path in {', '.join(named)}: no test "
                            "reads a plan file; a value it needs from a plan goes into a fixture with source, and a rule "
                            "about the plan text itself is a plan_text check")
    return problems


def fixture_source_problems(worknode: dict[str, Any], root: Path) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        for fixture in valid_fixtures(check):
            source = fixture.get("source")
            if not isinstance(source, dict):
                continue
            named = f"{owner} check {check.get('check_id')} fixture {fixture.get('path')}: source {source.get('path')}"
            if not under_plans(source.get("path", "")):
                problems.append(f"{named} is not a file under Plans/ without a .. part")
                continue
            target = root / str(source["path"])
            if not target.is_file():
                problems.append(f"{named} is not at --root {root}")
                continue
            actual = sha256_file(target)
            if actual != source.get("sha256"):
                problems.append(f"{named} has sha256 {actual} at --root, not its source.sha256 {source.get('sha256')}: "
                                "the plan file changed, so a fix run refreshes the fixture and its source")
    return problems


class PlanCheckRefused(Exception):
    pass


def plan_check(paths: list[Path], root: Path, receipt_dir: Path, index: "PlanIndex") -> list[tuple[Path, dict[str, Any]]]:
    if not paths:
        raise PlanCheckRefused("no WorkNode file given")
    head = git_head(root)
    if not head.strip("0"):
        raise PlanCheckRefused(f"--root {root} is not a git checkout with a HEAD")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    planned: list[tuple[Path, dict[str, Any]]] = []
    for path in paths:
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise PlanCheckRefused(f"{path} cannot be read as JSON ({type(error).__name__})") from error
        if not isinstance(document, dict) or not named_text(document.get("worknode_id")):
            raise PlanCheckRefused(f"{path} is not a WorkNode")
        checks = plan_text_checks(document)
        if not checks:
            raise PlanCheckRefused(f"{path}: {document['worknode_id']} has no plan_text check")
        sha = content_sha256(document)
        results = [plan_text_result(owner, check, root, index) for owner, check in checks]
        receipt = {"command": "plan-check", "compiler_version": COMPILER_VERSION, "worknode_id": document["worknode_id"],
                   "path": str(path), "content_sha256": sha, "plans_head": head,
                   "plan_head": (document.get("provenance") or {}).get("plan_head"), "root": str(root), "at": stamp,
                   "checks": results, "passed": all(result["passed"] for result in results)}
        planned.append((receipt_dir / "plan-check" / document["worknode_id"] / f"{sha}@{head}.json", receipt))
    for target, receipt in planned:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return planned


def speed_minimum(method: str) -> int | None:
    statistic = method.removesuffix("_of_repeated_runs")
    if statistic in ("median", "mean"):
        return 5
    if statistic == "max":
        return 20
    match = re.fullmatch(r"p(\d+(?:\.\d+)?)", statistic)
    if match and 0 < float(match.group(1)) < 100:
        return math.ceil(round(100 / (100 - float(match.group(1))), 6))
    return None


def speed_floor(method: str, bound: Any = None) -> int | None:
    statistic = method.removesuffix("_of_repeated_runs")
    if statistic in ("median", "mean"):
        return 5
    if statistic in ("max", "min"):
        return 20
    match = re.fullmatch(r"p(\d+(?:\.\d+)?)", statistic)
    if not match:
        return None
    share = float(match.group(1))
    tail = share if bound == "at_least" else 100 - share
    if tail <= 0:
        return 20 if bound == "at_least" else None
    return max(math.ceil(round(100 / tail, 6)), 5)


def source_gives(number: int, text: str) -> bool:
    return any(int(found.replace(",", "")) == number for found in SOURCE_NUMBER.findall(text))


def speed_rule_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        speed = check.get("speed")
        if not speed:
            continue
        named = f"{owner} speed check {check.get('check_id')}"
        method = str(speed.get("method", ""))
        statistic = method.removesuffix("_of_repeated_runs")
        bound = speed.get("bound")
        if bound not in SPEED_BOUNDS:
            problems.append(f"{named} has no bound (at_most or at_least)")
        percentile = re.fullmatch(r"p(\d+(?:\.\d+)?)", statistic)
        if bound == "at_least" and statistic == "max":
            problems.append(f"{named} is at_least with {method}, its best run; an at-least budget takes min, or a pN with N "
                            "at most 50, mirrored (p05 for 95% of runs)")
        elif bound == "at_least" and percentile and float(percentile.group(1)) > 50:
            problems.append(f"{named} is at_least with {method}; an at-least percentile is mirrored, N at most 50 (p05 for "
                            "95% of runs)")
        floor = speed_floor(method, bound)
        runs = speed.get("runs")
        if not isinstance(runs, int):
            problems.append(f"{named} has no runs")
        elif floor and runs < floor and not source_gives(runs, str((speed.get("source") or {}).get("text", ""))):
            problems.append(f"{named} has {runs} runs, under the {floor} that {method} needs, and its quoted source does "
                            f"not give {runs}")
    return problems


def speed_problems(worknode: dict[str, Any]) -> list[str]:
    checks = worknode_checks(worknode)
    problems = []
    for owner, check in checks:
        speed = check.get("speed")
        if not speed or SPEED_COUNT.search((speed.get("source") or {}).get("text", "")):
            continue
        minimum = speed_minimum(speed.get("method", ""))
        if "runs" not in speed:
            problems.append(f"{owner} speed check {check.get('check_id')} has no runs, and its quoted source gives no count")
        elif minimum and speed["runs"] < minimum:
            problems.append(f"{owner} speed check {check.get('check_id')} has {speed['runs']} runs, under the {minimum} that "
                            f"{speed['method']} needs")
    return problems


def wake_problems(worknode: dict[str, Any]) -> list[str]:
    if worknode["status"] != "blocked":
        return []
    history = worknode.get("state_history") or []
    last = history[-1] if history else {}
    if last.get("state") != "blocked" or not last.get("wake"):
        return ["is blocked, but its last state_history entry is not that blocked entry with its wake"]
    met = {wake.get("ref") for wake in last["wake"] if wake.get("kind") == "deferred_criteria"}
    return [f"is blocked on {ref} with no deferred_criteria wake naming it"
            for ref in worknode["request"].get("blocker_refs", []) if ref.startswith("dac-") and ref not in met]


def journey_problems(worknode: dict[str, Any]) -> list[str]:
    own = worknode["worknode_id"]
    return [f"journey {journey.get('journey_id', '?')} lists its owner {own} in worknode_ids"
            for journey in journeys_of(worknode) if own in journey.get("worknode_ids", [])]


def journey_target_problems(worknode: dict[str, Any], known_ids: set[str], graph: "WorkGraph | None") -> list[str]:
    problems = []
    for journey in journeys_of(worknode):
        named = journey.get("journey_id", "?")
        missing = [other for other in journey.get("worknode_ids") or []
                   if other not in known_ids and not (graph is not None and other in graph.nodes)]
        if missing:
            problems.append(f"journey {named} lists {', '.join(missing)}, in neither the checked set (with --worknodes) nor "
                            "the WorkGraph")
        if not journey.get("source_acceptance_unit_ids") and not journey.get("plan_unit_ids"):
            problems.append(f"journey {named} names neither source_acceptance_unit_ids nor plan_unit_ids, so it traces to "
                            "no plan text")
    return problems


def journey_edges(documents: dict[str, dict[str, Any]]) -> dict[str, dict[str, list[str]]]:
    found: dict[str, dict[str, list[str]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for owner, document in documents.items():
        for journey in journeys_of(document):
            for listed in journey.get("worknode_ids") or []:
                if listed != owner:
                    found[owner][listed].append(str(journey.get("journey_id", "?")))
    return found


def completion_edges(documents: dict[str, dict[str, Any]]) -> dict[str, set[str]]:
    found: dict[str, set[str]] = collections.defaultdict(set)
    for owner, document in documents.items():
        ordering = (document.get("request") or {}).get("ordering") or {}
        found[owner] |= {str(target) for target in ordering.get("required_before_completion") or [] if target != owner}
    return found


def journey_cycles(cycles: list[list[str]], journeys: dict[str, dict[str, list[str]]],
                   completion: dict[str, set[str]] | None = None) -> list[tuple[list[str], str]]:
    named = []
    completion = completion or {}
    for cycle in cycles:
        through = [f"{left} owns journey {', '.join(journeys[left][right])} listing {right}"
                   if right in journeys.get(left, {}) else f"{left} completes after {right} (required_before_completion)"
                   for left, right in zip(cycle, cycle[1:])
                   if right in journeys.get(left, {}) or right in completion.get(left, set())]
        if through:
            named.append((cycle, f"the ordering cycles through journey edges, {' -> '.join(cycle)}: {'; '.join(through)}; a "
                                 "journey's owner comes after each WorkNode it lists, so the managing step names another "
                                 "owner or regroups"))
    return named


def registrations(worknode: dict[str, Any]) -> list[tuple[str, str | None]]:
    return [(entry, None) if isinstance(entry, str) else (entry.get("file", ""), entry.get("line"))
            for entry in worknode.get("registers_in") or []]


def registration_problems(worknode: dict[str, Any]) -> list[str]:
    writes = set(worknode["request"]["write_set_candidates"])
    problems = []
    for file, line in registrations(worknode):
        if not isinstance(line, str) or not REGISTRATION_LINE.fullmatch(line):
            problems.append(f"registers_in {file}: {line!r} is not a registration line (mod x;, pub mod x; or "
                            "pub(crate) mod x;, optionally after one #[cfg(test)] line)")
    return problems + both_lists_problems(worknode)


class DecisionStore:
    def __init__(self, path: Path, schema_path: Path) -> None:
        self.path = path
        self.present = path.is_file()
        self.records: dict[str, dict[str, Any]] = {}
        self.problems: list[str] = []
        if not self.present:
            return
        try:
            defs = json.loads(schema_path.read_text(encoding="utf-8")).get("$defs", {})
            lines = jsonl_records(path)
        except (OSError, ValueError) as error:
            self.problems.append(f"managing decision store {path} cannot be read: {type(error).__name__}: {error}")
            return
        validator = jsonschema.Draft202012Validator({"$defs": defs, "$ref": "#/$defs/managing_decision_record"}) if (
            "managing_decision_record" in defs) else None
        if validator is None:
            self.problems.append(f"managing decision store {path}: the schema {schema_path} has no "
                                 "$defs/managing_decision_record to validate it against")
        keys: dict[str, list[str]] = collections.defaultdict(list)
        for number, line in lines:
            try:
                record = json.loads(line)
            except ValueError as error:
                self.problems.append(f"managing decision store {path} line {number} is not JSON: {error}")
                continue
            for error in validator.iter_errors(record) if validator is not None else []:
                self.problems.append(f"managing decision store {path} line {number}: "
                                     f"{'/'.join(map(str, error.path))}: {error.message[:160]}")
            if not isinstance(record, dict):
                continue
            if isinstance(record.get("decision_id"), str):
                self.records.setdefault(record["decision_id"], record)
            if record.get("status") == "decided" and isinstance(record.get("gap_key"), str):
                keys[record["gap_key"]].append(str(record.get("decision_id")))
        self.problems += [f"managing decision store {path}: gap_key {key!r} is held by {len(ids)} decided records "
                          f"({', '.join(ids)}); gap keys are unique among decided records"
                          for key, ids in keys.items() if len(ids) > 1]

    def where(self) -> str:
        return f"the store {self.path}" + ("" if self.present else ", which does not exist")


def names_decision(text: str, decision_ids: set[str]) -> bool:
    return any(re.search(r"(?<![\w-])" + re.escape(decision_id) + r"(?![\w-])", text) for decision_id in decision_ids)


def managing_listed(worknode: dict[str, Any]) -> set[str]:
    return {record["decision_id"] for record in worknode.get("decision_records", []) if record.get("source") == "managing_decision"}


def decision_problems(worknode: dict[str, Any], store: DecisionStore, decided: bool = False) -> list[str]:
    listed = managing_listed(worknode)
    problems = []
    for finding in worknode.get("findings", []):
        decision_id = finding.get("decision_id")
        if finding["disposition"] != "managing_decision" or not decision_id:
            continue
        if decision_id not in store.records:
            problems.append(f"finding {finding['finding_id']} names managing decision {decision_id}, which is not in "
                            f"{store.where()}")
        elif decided and store.records[decision_id].get("status") != "decided":
            problems.append(f"finding {finding['finding_id']} names managing decision {decision_id}, whose status in "
                            f"{store.where()} is {store.records[decision_id].get('status')}, not decided")
        if decision_id not in listed:
            problems.append(f"finding {finding['finding_id']} names managing decision {decision_id}, which decision_records "
                            "does not list with source managing_decision")
    return problems


def hand_off_problems(worknode: dict[str, Any], store: DecisionStore) -> list[str]:
    listed = managing_listed(worknode)
    problems = []
    for assumption in worknode.get("assumptions", []):
        if not assumption["key"].startswith("reading:"):
            continue
        source_ref = str(assumption.get("source_ref", ""))
        named = sorted(decision_id for decision_id in listed if names_decision(source_ref, {decision_id}))
        if not named:
            problems.append(f"assumption {assumption['key']} names no managing decision listed in decision_records in its "
                            f"source_ref ({source_ref[:80]!r})")
        elif not any(store.records.get(decision_id, {}).get("status") == "decided" for decision_id in named):
            problems.append(f"assumption {assumption['key']} names managing decision {', '.join(named)}, which is not in "
                            f"{store.where()} with status decided")
    settled_already = compiled_from(worknode, FORMAT_CHECKS_FROM) and worknode["status"] in GAP_REFUSED_STATUSES
    problems += [f"finding {finding['finding_id']} is {finding['disposition']} on a {worknode['status']} WorkNode handed "
                 "to the gate; gaps are settled before the gate, whatever its status"
                 for finding in worknode.get("findings", [])
                 if finding["disposition"] in MANAGING_GAP_DISPOSITIONS and not settled_already]
    return problems


def assumption_key_problems(worknode: dict[str, Any]) -> list[str]:
    counts = collections.Counter(assumption["key"] for assumption in worknode.get("assumptions", []))
    return [f"assumption key {key} appears {count} times; keys are unique in a WorkNode"
            for key, count in sorted(counts.items()) if count > 1]


GENERATED_LIMIT_MAX_SECONDS = 2 ** 53


def generated_limit_problem(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return "no number"
    if isinstance(value, int):
        if value > GENERATED_LIMIT_MAX_SECONDS:
            return f"a number above {GENERATED_LIMIT_MAX_SECONDS}, which no limit can represent"
        return None if value > 0 else "a number that is not positive"
    if not math.isfinite(value):
        return "a number that is not finite"
    if value > GENERATED_LIMIT_MAX_SECONDS:
        return f"a number above {GENERATED_LIMIT_MAX_SECONDS}, which no limit can represent"
    return None if value > 0 else "a number that is not positive"


def bare_generated_rows(rows: list[Any]) -> list[str]:
    bare = []
    for number, row in enumerate(rows):
        if not isinstance(row, dict):
            bare.append(f"#{number}")
            continue
        trouble = generated_limit_problem(row.get("max_seconds"))
        if trouble is not None:
            named = str(row.get("id", f"#{number}"))
            bare.append(f"{named}: max_seconds is {trouble}" if trouble.startswith("a number above") else named)
    return bare


FIXTURE_SHA256 = re.compile(r"[0-9a-f]{64}")


def fixture_row_problem(fixture: Any) -> str | None:
    if not isinstance(fixture, dict):
        return "is not an object with path and sha256"
    path = fixture.get("path")
    if not isinstance(path, str) or not path.strip():
        return "has no path string"
    sha = fixture.get("sha256")
    if not isinstance(sha, str) or not FIXTURE_SHA256.fullmatch(sha):
        return "has no sha256 of 64 lowercase hex digits"
    return None


def check_fixture_rows(check: Any) -> list[Any]:
    held = check.get("fixtures") if isinstance(check, dict) else None
    return held if isinstance(held, list) else []


def valid_fixtures(check: Any) -> list[dict[str, Any]]:
    return [fixture for fixture in check_fixture_rows(check) if fixture_row_problem(fixture) is None]


def fixture_shape_problems(worknode: dict[str, Any]) -> list[str]:
    return [f"{owner} fixture {fixture!r} {trouble}" for owner, check in worknode_checks(worknode)
            for fixture in check_fixture_rows(check)
            for trouble in [fixture_row_problem(fixture)] if trouble is not None]


def row_limit_problems(worknode: dict[str, Any], folder: Path) -> list[str]:
    problems = []
    held = worknode.get("generated_inputs")
    if isinstance(held, list) and held:
        bare = bare_generated_rows(held)
        if bare:
            problems.append(f"generated_inputs: {len(bare)} of {len(held)} generated_inputs rows carry no finite, "
                            f"positive max_seconds ({', '.join(bare)})")
    seen: set[str] = set()
    for owner, check in worknode_checks(worknode):
        for fixture in valid_fixtures(check):
            listed = fixture["path"]
            if listed in seen:
                continue
            seen.add(listed)
            target = (folder / listed).resolve()
            if not target.is_file():
                continue
            if target.suffix != ".json":
                continue
            try:
                data = json.loads(target.read_text(encoding="utf-8"))
            except (ValueError, UnicodeDecodeError) as error:
                problems.append(f"fixture {listed} cannot be read as JSON, so its generated_inputs rows cannot be checked: "
                                f"{type(error).__name__}")
                continue
            rows = data.get("generated_inputs") if isinstance(data, dict) else None
            if not isinstance(rows, list):
                continue
            bare = bare_generated_rows(rows)
            if bare:
                problems.append(f"fixture {listed}: {len(bare)} of {len(rows)} generated_inputs rows carry no finite, positive max_seconds "
                                f"({', '.join(bare)})")
    return problems


MOD_RS_STYLE = ("the workspace names a folder's module file <dir>.rs beside the folder and denies mod.rs files (clippy's "
                "mod_module_files), and shared test code is a sibling module of tests/<program>/main.rs, registered there")


def is_mod_rs(path: str) -> bool:
    return path.rsplit("/", 1)[-1] == "mod.rs"


def mod_rs_problems(worknode: dict[str, Any]) -> list[str]:
    writes = sorted(set(worknode["request"]["write_set_candidates"]) - {FILL})
    return ([f"{path} is a mod.rs file in the write set; {MOD_RS_STYLE}" for path in writes if is_mod_rs(path)]
            + [f"registers_in {file} is a mod.rs file; {MOD_RS_STYLE}"
               for file in sorted({file for file, _ in registrations(worknode)}) if is_mod_rs(file)])


class BaseView:
    def __init__(self, root: Path, extra: set[str] | None = None) -> None:
        self.root = root
        self.extra = set(extra or ())

    def has(self, path: str) -> bool:
        return path in self.extra or (self.root / path).is_file()

    def text(self, path: str) -> str | None:
        target = self.root / path
        return target.read_text(encoding="utf-8", errors="replace") if target.is_file() else None

    def exact(self, path: str) -> str | None:
        target = self.root / path
        return target.read_bytes().decode("utf-8") if target.is_file() else None

    def commit(self) -> str | None:
        return git_head(self.root) if (self.root / ".git").exists() else None


def rust_layout(path: str, base: BaseView, writes: set[str]) -> tuple[str, str, list[str]] | None:
    parts = path.split("/")
    areas = [position for position in range(len(parts) - 1) if parts[position] in RUST_AREAS]
    for position in reversed(areas):
        manifest = "/".join(parts[:position] + ["Cargo.toml"])
        if base.has(manifest) or manifest in writes:
            return "/".join(parts[:position]), parts[position], parts[position + 1:]
    if not areas:
        return None
    return "/".join(parts[:areas[0]]), parts[areas[0]], parts[areas[0] + 1:]


def joined(*parts: str) -> str:
    return "/".join(part for part in parts if part)


MOD_ITEM = re.compile(r"^(?P<body>(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*;)\s*(?://.*)?$")
RAW_STRING = re.compile(r'r(#*)"')


def rust_line_states(text: str) -> list[tuple[int, bool]]:
    states: list[tuple[int, bool]] = [(0, False)]
    depth = block = 0
    closing: str | None = None
    position = 0
    while position < len(text):
        char = text[position]
        if char == "\n":
            states.append((depth, bool(block or closing)))
            position += 1
            continue
        if block:
            if text.startswith("/*", position):
                block += 1
                position += 2
            elif text.startswith("*/", position):
                block -= 1
                position += 2
            else:
                position += 1
            continue
        if closing is not None:
            if closing == '"' and char == "\\":
                position += 2
            elif text.startswith(closing, position):
                position += len(closing)
                closing = None
            else:
                position += 1
            continue
        if text.startswith("//", position):
            end = text.find("\n", position)
            position = len(text) if end < 0 else end
            continue
        if text.startswith("/*", position):
            block = 1
            position += 2
            continue
        raw = RAW_STRING.match(text, position) if char == "r" and (position == 0 or not (
            text[position - 1].isalnum() or text[position - 1] == "_")) else None
        if raw:
            closing = '"' + raw.group(1)
            position = raw.end()
            continue
        if char == '"':
            closing = '"'
            position += 1
            continue
        if char == "'":
            literal = re.match(r"'(?:\\.[^']*|[^\\'\n])'", text[position:position + 12])
            position += literal.end() if literal else 1
            continue
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        position += 1
    return states


def attribute_end(lines: list[str], start: int) -> tuple[int, str]:
    balance = 0
    for number in range(start, len(lines)):
        line = lines[number]
        for offset, char in enumerate(line):
            if char == "[":
                balance += 1
            elif char == "]":
                balance -= 1
                if balance == 0:
                    return number, line[offset + 1:].strip()
    return len(lines) - 1, ""


def top_declarations(text: str) -> list[dict[str, Any]]:
    lines = [line.rstrip("\r") for line in text.split("\n")]
    states = rust_line_states(text)
    found: list[dict[str, Any]] = []
    pending: list[tuple[int, str]] = []
    number = 0
    while number < len(lines):
        depth, inside = states[number] if number < len(states) else (0, False)
        stripped = lines[number].strip()
        if inside or depth != 0:
            pending = []
            number += 1
            continue
        if not stripped or (stripped.startswith("//") and not stripped.startswith(("///", "//!"))):
            number += 1
            continue
        if stripped.startswith("///"):
            pending.append((number, stripped))
            number += 1
            continue
        if stripped.startswith("#[") or stripped.startswith("#!["):
            end, rest = attribute_end(lines, number)
            whole = " ".join(" ".join(line.strip() for line in lines[number:end + 1]).split())
            attribute = whole[:len(whole) - len(rest)].strip() if rest else whole
            if not stripped.startswith("#!["):
                pending.append((number, attribute))
            if not rest:
                number = end + 1
                continue
            stripped = rest
        item = MOD_ITEM.match(stripped)
        if item:
            found.append({"start": pending[0][0] if pending else number, "line": number, "name": item.group("name"),
                          "attributes": tuple(attribute for _, attribute in pending),
                          "body": " ".join(item.group("body").split())})
        pending = []
        number += 1
    return found


def entry_declaration(line: str) -> tuple[tuple[str, ...], str]:
    parts = [" ".join(part.split()) for part in line.split("\n") if part.strip()]
    return tuple(parts[:-1]), (parts[-1] if parts else "")


def module_declared(text: str, name: str) -> bool:
    return any(declaration["name"] == name for declaration in top_declarations(text))


def registration_module(line: str) -> str | None:
    match = re.search(r"\bmod ([A-Za-z_][A-Za-z0-9_]*);", line or "")
    return match.group(1) if match else None


class ParentRule:
    def __init__(self, base: BaseView, writes: set[str]) -> None:
        self.base = base
        self.writes = writes

    def present(self, path: str) -> bool:
        return self.base.has(path) or path in self.writes

    def place(self, path: str) -> dict[str, Any]:
        parts = path.split("/")
        if parts[-1] == "build.rs" and not any(part in RUST_AREAS for part in parts[:-1]):
            return {"root": True}
        layout = rust_layout(path, self.base, self.writes)
        if layout is None:
            return {"reason": "it sits under no src, tests, benches or examples folder, so Rust's module rule names no parent"}
        crate, area, rest = layout
        top = joined(crate, area)
        if area == "src":
            if rest in (["lib.rs"], ["main.rs"]):
                return {"root": True}
            if rest[0] == "bin":
                if len(rest) == 2 or (len(rest) == 3 and rest[2] == "main.rs"):
                    return {"root": True}
                return {"program": f"{top}/bin/{rest[1]}", "roots": ["main.rs"], "inside": rest[2:]}
            return {"program": top, "roots": ["lib.rs", "main.rs"], "inside": rest}
        if len(rest) == 1 or (len(rest) == 2 and rest[1] == "main.rs"):
            return {"root": True}
        return {"program": f"{top}/{rest[0]}", "roots": ["main.rs"], "inside": rest[1:], "made_by_setup": True}

    def folder_file(self, program: str, roots: list[str], folder: list[str],
                    made_by_setup: bool = False) -> tuple[list[str], str | None]:
        if not folder:
            found = [f"{program}/{root}" for root in roots if self.present(f"{program}/{root}")]
            if found:
                return found, None
            if made_by_setup:
                return [f"{program}/{roots[0]}"], None
            return [], (f"its program root {' or '.join(f'{program}/{root}' for root in roots)} is in neither the base nor "
                        "the write set")
        inner = "/".join([program] + folder) + "/mod.rs"
        if self.base.has(inner):
            return [], f"the base holds {inner}; {MOD_RS_STYLE}"
        return ["/".join([program] + folder) + ".rs"], None

    def parent(self, path: str) -> dict[str, Any]:
        place = self.place(path)
        if "program" not in place:
            return place
        candidates, reason = self.folder_file(place["program"], place["roots"], place["inside"][:-1],
                                              place.get("made_by_setup", False))
        if reason:
            return {"reason": reason}
        return {"candidates": candidates}

    def chain(self, parent: str) -> str | None:
        seen: set[str] = set()
        current = parent
        while not self.present(current):
            if is_test_program_root(current):
                return None
            if not current.endswith(".rs") or current.endswith("/mod.rs") or current.endswith(("/lib.rs", "/main.rs")):
                return f"its parent module {current} is not in the base, and only a new folder's <dir>.rs may be"
            if current in seen:
                return f"its parent chain loops at {current}"
            seen.add(current)
            above = self.parent(current)
            if above.get("reason"):
                return f"its parent module {parent} is a new folder's module file, and {above['reason']}"
            if above.get("root"):
                return None
            current = above["candidates"][0]
        return None



def parent_module_problems(worknode: dict[str, Any], base: BaseView) -> list[str]:
    writes = set(worknode["request"]["write_set_candidates"]) - {FILL}
    entries = registrations(worknode)
    registered = {file for file, _ in entries}
    rule = ParentRule(base, writes)
    problems = []
    for file, line in entries:
        name = registration_module(line or "")
        if name is None or is_mod_rs(file):
            continue
        declared = declared_module_file(file, name, rule)[0]
        if declared not in writes:
            problems.append(f"registers_in {file}: {line!r} declares {declared}, which is not in the write set; each entry "
                            "declares a file this WorkNode adds, by the file's name")
        elif base.has(declared) and not on_base(file, line or "", base):
            problems.append(f"registers_in {file}: {line!r} declares {declared}, which the base already has, so the entry "
                            "adds no file")
    for path in sorted(writes):
        if not path.endswith(".rs") or is_mod_rs(path) or base.has(path):
            continue
        found = rule.parent(path)
        if found.get("reason"):
            problems.append(f"{path} is not in the base, and {found['reason']}")
        elif found.get("candidates"):
            candidates = found["candidates"]
            if not any(candidate in registered or candidate in writes for candidate in candidates):
                problems.append(f"{path} is not in the base, and its parent module {' or '.join(candidates)} is in neither "
                                "registers_in nor the write set")
                continue
            chosen = next(candidate for candidate in candidates if candidate in registered or candidate in writes)
            if chosen not in writes:
                trouble = rule.chain(chosen)
                if trouble:
                    problems.append(f"{path} is not in the base, and {trouble}")
            if not any(candidate in writes for candidate in candidates):
                stem = path.rsplit("/", 1)[-1][:-3]
                count = sum(1 for file, line in entries if file in candidates and registration_module(line or "") == stem)
                if count != 1:
                    problems.append(f"{path} is not in the base, and {'no' if not count else count} registers_in "
                                    f"{'entry' if count < 2 else 'entries'} in {' or '.join(candidates)} "
                                    f"{'declares' if count < 2 else 'declare'} it (mod {stem};); an added file has "
                                    "exactly one entry in its parent")
    return problems


def on_base(file: str, line: str, base: BaseView) -> bool:
    text = base.text(file)
    if text is None:
        return False
    attributes, body = entry_declaration(line)
    return any((declaration["attributes"], declaration["body"]) == (attributes, body)
               for declaration in top_declarations(text))


def registers_base_problems(worknode: dict[str, Any], base: BaseView, landing_live: bool = False) -> list[str]:
    if landing_live:
        return [f"registers_in {file} is not on the base; while the landing tool is live (--skip-registers-in on) an "
                "entry's line may wait for landing, but its file must be on the base, so a setup commit makes it first"
                for file in sorted({file for file, _ in registrations(worknode)}) if not base.has(file)]
    return [f"registers_in {file}: {line!r} is not on the base; the set's setup commit puts every entry there before "
            "dispatch while the landing tool is not live (--skip-registers-in off)"
            for file, line in registrations(worknode) if not on_base(file, line or "", base)]


def is_test_program_root(path: str) -> bool:
    parts = path.split("/")
    return (len(parts) >= 3 and parts[-1] == "main.rs" and parts[-3] == "tests"
            and not any(part in RUST_AREAS for part in parts[:-3]))


def test_root_problems(worknode: dict[str, Any]) -> list[str]:
    return [f"{path} is a test program's root, which is never in a write set: it takes the registers_in entries of the "
            "modules under it, and setup makes it when the base lacks it"
            for path in sorted(set(worknode["request"]["write_set_candidates"]) - {FILL}) if is_test_program_root(path)]


def both_lists_problems(worknode: dict[str, Any]) -> list[str]:
    writes = set(worknode["request"]["write_set_candidates"])
    return [f"registers_in {file} is also in write_set_candidates" for file, _ in registrations(worknode) if file in writes]


def handoff_path_problems(worknode: dict[str, Any], base_root: Path, known: dict[str, dict[str, Any]]) -> list[str]:
    return (both_lists_problems(worknode) + test_root_problems(worknode) + mod_rs_problems(worknode)
            + parent_module_problems(worknode, BaseView(base_root, prerequisite_writes(worknode, known))))


def prerequisite_writes(worknode: dict[str, Any], known: dict[str, dict[str, Any]]) -> set[str]:
    added: set[str] = set()
    for entry in worknode.get("prerequisites") or []:
        other = known.get(entry.get("worknode_id"))
        if other is not None:
            added |= set(other.get("request", {}).get("write_set_candidates", [])) - {FILL}
        if entry.get("state") == "landed":
            added |= {path for path in entry.get("provides", []) if isinstance(path, str)}
    return added


class T3Tags:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.error: str | None = None
        self.sha256: str | None = None
        self.units: dict[str, dict[str, Any]] = {}
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            self.units = dict(document["units"])
            self.sha256 = sha256_file(path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.error = f"T3 tags {path} cannot be read: {type(error).__name__}: {error}"


def reference_files(folder: Path) -> tuple[list[tuple[str, Path]], str | None]:
    if folder.is_symlink():
        return [], f"{folder.name} is a symbolic link"
    if not folder.exists():
        return [], None
    if not folder.is_dir():
        return [], f"{folder.name} exists but is not a folder"
    found: list[tuple[str, Path]] = []
    pending = [(folder, False)]
    while pending:
        current, hidden = pending.pop()
        try:
            entries = sorted(os.scandir(current), key=lambda entry: entry.name)
        except OSError as error:
            where = current.relative_to(folder).as_posix() if current != folder else folder.name
            return [], f"{where} cannot be read ({type(error).__name__})"
        for entry in entries:
            path = Path(entry.path)
            relative = path.relative_to(folder).as_posix()
            dotted = hidden or entry.name.startswith(".")
            if entry.is_symlink():
                return [], f"{relative} is a symbolic link"
            if entry.is_dir(follow_symlinks=False):
                pending.append((path, dotted))
            elif not entry.is_file(follow_symlinks=False):
                return [], f"{relative} is not a regular file"
            elif dotted:
                try:
                    with path.open("rb"):
                        pass
                except OSError as error:
                    return [], f"{relative} cannot be read ({type(error).__name__})"
            else:
                found.append((relative, path))
    return sorted(found, key=lambda pair: pair[0].encode("utf-8")), None


class T3Refs:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.folder = root / "t3refs"
        self.digests: dict[str, str | None] = {}
        self.troubles: dict[str, str] = {}
        self.names: dict[str, list[str]] = {}

    def path(self, area: str) -> Path:
        return self.folder / area

    def digest(self, area: str) -> str | None:
        if area not in self.digests:
            if not T3_KEY.fullmatch(f"t3:{area}"):
                files, trouble = [], None
            elif self.folder.is_symlink():
                files, trouble = [], f"{self.folder.name} is a symbolic link"
            else:
                files, trouble = reference_files(self.path(area))
            lines = []
            for name, item in files:
                try:
                    lines.append(f"{name}\t{sha256_file(item)}\n")
                except OSError as error:
                    trouble = f"{name} cannot be read ({type(error).__name__})"
                    break
            if trouble:
                self.troubles[area] = trouble
            self.names[area] = [] if trouble else [name for name, _ in files]
            self.digests[area] = hashlib.sha256("".join(lines).encode("utf-8")).hexdigest() if lines and not trouble else None
        return self.digests[area]

    def trouble(self, area: str) -> str | None:
        self.digest(area)
        return self.troubles.get(area)

    def files(self, area: str) -> list[str]:
        self.digest(area)
        return self.names.get(area, [])

    def key(self, area: str) -> str:
        digest = self.digest(area)
        return f"t3:{area}@{digest[:16]}" if digest else f"t3:{area}"

    def refusal(self, area: str) -> str | None:
        if self.digest(area) is not None:
            return None
        if area in self.troubles:
            return self.troubles[area]
        if not T3_KEY.fullmatch(f"t3:{area}"):
            return f"{area!r} is not a T3 area name"
        return f"no reference: {self.path(area).as_posix()}/ holds no file"

    def record(self) -> dict[str, Any]:
        return {"root": str(self.root), "resolved_root": str(self.root.resolve()), "areas": {
            area: {"path": self.path(area).as_posix(), "digest": digest,
                   **({"refused": self.refusal(area)} if digest is None else {})}
            for area, digest in sorted(self.digests.items())}}


def scope_unit_ids(index: PlanIndex, scope: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys(unit_id for part in scope["parts"]
                              for unit_id in [*(part["select"].get("units") or []), *select_units(index, part["select"])]))


def t3_scope_areas(unit_ids: list[str], tags: T3Tags) -> list[str]:
    return sorted({area for unit_id in unit_ids for area in (tags.units.get(unit_id) or {}).get("areas") or []})


def t3_tagged(unit_ids: list[str], tags: T3Tags) -> dict[str, dict[str, Any]]:
    return {unit_id: tags.units[unit_id] for unit_id in unit_ids if unit_id in tags.units}


def t3_areas(tagged: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
    areas: dict[str, list[str]] = collections.defaultdict(list)
    for unit_id, entry in sorted(tagged.items()):
        if entry.get("state") != T3_SETTLED_STATE:
            for area in entry.get("areas") or []:
                areas[area].append(f"{unit_id} {entry['state']}")
    return dict(sorted(areas.items()))


def t3_contract_only(tagged: dict[str, dict[str, Any]]) -> bool:
    return bool(tagged) and all(entry.get("state") == "contract-only" for entry in tagged.values())


def t3_prefill(unit_ids: list[str], tags: T3Tags, refs: T3Refs | None = None) -> list[str]:
    tagged = t3_tagged(unit_ids, tags)
    if t3_contract_only(tagged):
        return [T3_CONTRACT_ONLY]
    return [refs.key(area) if refs is not None else f"t3:{area}" for area in t3_areas(tagged)]


def t3_prefill_entries(unit_ids: list[str], tags: T3Tags, refs: T3Refs | None = None) -> list[dict[str, Any]]:
    tagged = t3_tagged(unit_ids, tags)
    if t3_contract_only(tagged):
        return [{"key": T3_CONTRACT_ONLY, "unit_ids": sorted(tagged)}]
    areas: dict[str, set[str]] = collections.defaultdict(set)
    for unit_id, entry in tagged.items():
        if entry.get("state") != T3_SETTLED_STATE:
            for area in entry.get("areas") or []:
                areas[area].add(unit_id)
    return [{"key": refs.key(area) if refs is not None else f"t3:{area}", "unit_ids": sorted(units)}
            for area, units in sorted(areas.items())]


def prefill_keys(prefill: Any) -> list[str]:
    return [str(entry.get("key")) if isinstance(entry, dict) else str(entry) for entry in prefill or []]


def t3_waiting(unit_ids: list[str], tags: T3Tags, refs: T3Refs) -> list[dict[str, str]]:
    tagged = t3_tagged(unit_ids, tags)
    if t3_contract_only(tagged):
        return []
    return [{"unit_id": unit_id, "state": entry.get("state"), "area": area, "reference": refs.path(area).as_posix()}
            for unit_id, entry in sorted(tagged.items()) if entry.get("state") != T3_SETTLED_STATE
            for area in entry.get("areas") or [] if refs.digest(area) is None and refs.trouble(area) is None]


def t3_refused(unit_ids: list[str], tags: T3Tags, refs: T3Refs) -> list[dict[str, str]]:
    tagged = t3_tagged(unit_ids, tags)
    if t3_contract_only(tagged):
        return []
    return [{"unit_id": unit_id, "state": entry.get("state"), "area": area, "reference": refs.path(area).as_posix(),
             "why": refs.trouble(area)}
            for unit_id, entry in sorted(tagged.items()) if entry.get("state") != T3_SETTLED_STATE
            for area in entry.get("areas") or [] if refs.trouble(area)]


def t3_refused_lines(receipt: dict[str, Any]) -> list[str]:
    return [f"{entry['worknode_id']}: {entry['unit_id']} is {entry['state']} in T3 area {entry['area']}, whose reference "
            f"at {entry['reference']}/ is refused: {entry['why']}; a reference holds regular files only, with no symbolic "
            "link and nothing unreadable" for entry in receipt.get("t3_refused") or []]


def t3_waiting_lines(receipt: dict[str, Any]) -> list[str]:
    fails = receipt.get("t3_waiting_fails")
    return [f"{'' if fails else 'note: '}{entry['worknode_id']}: {entry['unit_id']} is {entry['state']} in T3 area "
            f"{entry['area']}, which has no reference at {entry['reference']}/; "
            + ("a built set's WorkNode holding a waiting unit fails the compile; pm-build-coord's scopes leave the unit "
               "out until its reference exists" if fails
               else f"its key is t3:{entry['area']} with no digest until the reference exists")
            for entry in receipt.get("t3_waiting") or []]


def t3_context(unit_ids: list[str], tags: T3Tags, refs: T3Refs) -> str | None:
    tagged = t3_tagged(unit_ids, tags)
    if not tagged:
        return None
    lines = [f"## 7. T3 areas (pm-build-coord's T3 tags, sha256 {tags.sha256}; references under "
             f"{refs.folder.as_posix()}/)", "",
             "This WorkNode's units that the T3 tags name, with their state and areas:", ""]
    lines += [f"- {unit_id}: {entry.get('state')}, {', '.join(entry.get('areas') or []) or 'no area'}"
              for unit_id, entry in sorted(tagged.items())]
    lines += ["", "Each area's T3 reference, by its t3_refs key, its folder and its digest:", ""]
    for area in sorted({area for entry in tagged.values() for area in entry.get("areas") or []}):
        folder = refs.path(area)
        digest = refs.digest(area)
        if digest:
            lines.append(f"- `{refs.key(area)}`: {folder.as_posix()}/, digest {digest}; files: {', '.join(refs.files(area))}")
        elif refs.trouble(area):
            lines.append(f"- `{refs.key(area)}`: refused; {folder.as_posix()}/: {refs.trouble(area)}")
        else:
            lines.append(f"- `{refs.key(area)}`: no reference yet; {folder.as_posix()}/ holds no file")
    prefill = t3_prefill(unit_ids, tags, refs)
    if prefill == [T3_CONTRACT_ONLY]:
        lines += ["", f"t3_refs as the compiler wrote it: {json.dumps(prefill, ensure_ascii=False)}. Every T3-tagged unit "
                  "here is contract-only, so the field holds those words, not a key. Keep it as it is. When you follow a "
                  "reference named above, add its key exactly as written above. Never remove an entry."]
    else:
        lines += ["", f"t3_refs as the compiler wrote it: {json.dumps(prefill, ensure_ascii=False)}. Keep it as it is. "
                  "When you follow a reference named above whose key is not in the field, add its key exactly as written "
                  "above. Never remove an entry."]
    lines.append("Cover each failure case a reference lists for these units with a check, unless the reference says "
                 "PuppetMaster does it differently. T3's tests are scenarios to translate, not answers. Code translated "
                 "from T3 keeps T3's license notice.")
    return "\n".join(lines) + "\n"


def t3_keys(worknode: dict[str, Any]) -> tuple[dict[str, list[str | None]], list[str]]:
    keys: dict[str, list[str | None]] = collections.defaultdict(list)
    other: list[str] = []
    for ref in worknode.get("t3_refs") or []:
        match = T3_KEY.fullmatch(str(ref))
        if match:
            keys[match["area"]].append(match["digest"])
        elif ref != T3_CONTRACT_ONLY:
            other.append(str(ref))
    return dict(keys), other


def t3_problems(worknode: dict[str, Any], tags: T3Tags | None, refs: T3Refs | None = None) -> list[str]:
    held = [str(ref) for ref in worknode.get("t3_refs") or []]
    keys, other = t3_keys(worknode)
    problems = []
    tagged = t3_tagged(worknode["request"]["source_plan_unit_ids"], tags) if tags is not None else {}
    for area, units in t3_areas(tagged).items():
        if area not in keys and not (refs is not None and refs.trouble(area)):
            wanted = refs.key(area) if refs is not None else f"t3:{area}"
            problems.append(f"t3_refs holds no key {wanted}, for {', '.join(units)} in pm-build-coord's T3 tags")
    if t3_contract_only(tagged) and T3_CONTRACT_ONLY not in held:
        problems.append(f"its T3-tagged units ({', '.join(sorted(tagged))}) are all contract-only, and t3_refs does not "
                        f"say \"{T3_CONTRACT_ONLY}\", the T3 tags' own wording")
    if refs is None:
        return problems
    problems += [f"t3_refs entry {entry!r} is neither a t3:<AREA>@<digest> key nor \"{T3_CONTRACT_ONLY}\""
                 for entry in other]
    for area, digests in sorted(keys.items()):
        live = refs.digest(area)
        if refs.trouble(area):
            continue
        for digest in digests:
            key = f"t3:{area}@{digest}" if digest else f"t3:{area}"
            if live is None:
                problems.append(f"t3_refs key {key} names T3 area {area}, which has no reference at "
                                f"{refs.path(area).as_posix()}/; the WorkNode waits for it, and recompile refreshes the "
                                "key once it exists")
            elif digest is None:
                problems.append(f"t3_refs key {key} carries no digest; its reference's is {live[:16]}, and recompile "
                                "refreshes the key")
            elif digest != live[:16]:
                problems.append(f"t3_refs key {key} no longer matches its reference {refs.path(area).as_posix()}/, whose "
                                f"digest is now {live[:16]}: the reference changed, and recompile refreshes the key")
    return problems


def t3_refused_problems(worknode: dict[str, Any], tags: T3Tags | None, refs: T3Refs | None) -> list[str]:
    if refs is None:
        return []
    keys, _ = t3_keys(worknode)
    tagged = t3_tagged(worknode["request"]["source_plan_unit_ids"], tags) if tags is not None else {}
    areas = sorted(set(keys) | set(t3_areas(tagged)))
    return [f"t3_refs: T3 area {area}'s reference at {refs.path(area).as_posix()}/ is refused: {refs.trouble(area)}; a "
            "reference holds regular files only, with no symbolic link and nothing unreadable"
            for area in areas if refs.trouble(area)]


def speed_at_most_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        speed = check.get("speed")
        if not speed or speed.get("bound") != "at_most":
            continue
        method = str(speed.get("method", ""))
        statistic = method.removesuffix("_of_repeated_runs")
        percentile = re.fullmatch(r"p(\d+(?:\.\d+)?)", statistic)
        named = f"{owner} speed check {check.get('check_id')}"
        if statistic == "min":
            problems.append(f"{named} is at_most with {method}, its best run; an at-most budget takes max, or a pN with N "
                            "at least 50")
        elif percentile and float(percentile.group(1)) < 50:
            problems.append(f"{named} is at_most with {method}; an at-most percentile has N at least 50 (p95 for 95% of "
                            "runs)")
    return problems


def deferred_evidence_missing(entry: dict[str, Any] | None) -> list[str]:
    if not isinstance(entry, dict):
        return ["no deferred entry"]
    missing = [] if entry.get("gate_verdict") == "pass" else [f"gate_verdict {entry.get('gate_verdict')}, not pass"]
    missing += [field for field in ("completeness_check_ref", "test_binding_receipt_ref")
                if not str(entry.get(field) or "").strip()]
    if entry.get("risky") and not str(entry.get("referee_check_ref") or "").strip():
        missing.append("referee_check_ref (the unit is risky)")
    return missing


def deferred_evidence_problems(worknode: dict[str, Any], index: PlanIndex, folder: Path | None = None) -> list[str]:
    blockers = set(worknode["request"].get("blocker_refs") or [])
    entries = {entry.get("plan_unit_id"): entry for entry in worknode.get("deferred") or [] if isinstance(entry, dict)}
    problems = []
    for unit_id in worknode["request"]["source_plan_unit_ids"]:
        if unit_id not in index.deferrals or index.deferrals[unit_id]["item_id"] in blockers:
            continue
        missing = deferred_evidence_missing(entries.get(unit_id))
        if missing:
            problems.append(f"deferred unit {unit_id}'s {index.deferrals[unit_id]['item_id']} is gone from blocker_refs, but "
                            f"its deferred entry lacks the evidence unblock needs: {', '.join(missing)}")
            continue
        for field in ("completeness_check_ref", "referee_check_ref", "test_binding_receipt_ref"):
            written = entries[unit_id].get(field)
            if not named_text(written):
                continue
            trouble = evidence_ref_trouble(str(written), folder)
            if trouble is not None:
                problems.append(f"deferred unit {unit_id}'s {field} {trouble}")
    return problems


def evidence_ref_trouble(written: str, folder: Path | None) -> str | None:
    match = EVIDENCE_REF.fullmatch(written)
    if match is None:
        return f"{written} is not <path>@<sha256>, as unblock writes it"
    target = Path(match["path"])
    if not target.is_absolute() and folder is not None:
        target = folder / target
    if not target.is_file():
        return f"names {match['path']}, which is missing"
    if sha256_file(target) != match["sha"]:
        return f"names {match['path']}, which no longer matches its sha256 {match['sha'][:12]}"
    return None


def cleared_unit(document: dict[str, Any], unit_id: str, item_id: str, folder: Path) -> tuple[bool, list[str]]:
    if item_id in ((document.get("request") or {}).get("blocker_refs") or []):
        return False, []
    entry = next((entry for entry in document.get("deferred") or []
                  if isinstance(entry, dict) and entry.get("plan_unit_id") == unit_id), None)
    if entry is None or entry.get("gate_verdict") != "pass":
        return False, []
    trouble = [f"lacks {field}" for field in deferred_evidence_missing(entry)]
    for field in ("completeness_check_ref", "referee_check_ref", "test_binding_receipt_ref"):
        written = entry.get(field)
        if (field == "referee_check_ref" and not entry.get("risky")) or not named_text(written):
            continue
        found = evidence_ref_trouble(str(written), folder)
        if found is not None:
            trouble.append(f"its {field} {found}")
    return True, trouble


def stub_problems(worknode: dict[str, Any]) -> list[str]:
    return [f"holds a {CLOCK_SEAM_STUB} assumption; the seam's uses entry replaces it before dispatch"
            for assumption in worknode.get("assumptions", []) if assumption["key"] == CLOCK_SEAM_STUB]


def skeleton_wake(blockers: list[str], findings: list[dict[str, Any]]) -> list[dict[str, str]]:
    wake = [{"kind": "deferred_criteria", "ref": ref} for ref in blockers if ref.startswith("dac-")]
    wake += [{"kind": "plan_change", "ref": ref} for ref in blockers if ref.startswith(ADOPTION_BLOCKER)]
    wake += [{"kind": "decision_record", "ref": ref} for ref in blockers
             if not ref.startswith(("dac-", ADOPTION_BLOCKER))]
    wake += [{"kind": "decision_record", "ref": finding["finding_id"]} for finding in findings
             if finding["disposition"] != "build_time"]
    return wake or [{"kind": "decision_record", "ref": "managing step"}]


def regrouped_ids(graph: "WorkGraph | None", coverage: dict[str, str]) -> set[str]:
    compiled = {unit_id for unit_id, value in coverage.items() if value.startswith("WN-")}
    return {node_id for node_id, node in (graph.nodes.items() if graph is not None else [])
            if set(node.get("unit_ids") or []) & compiled}


def regroup_leftovers(paths: list[Path], holds: dict[str, str], regrouped: set[str],
                      links: Path | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    updates: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    written_links: list[dict[str, Any]] = []
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        original = copy.deepcopy(document)
        own = document.get("worknode_id", path.stem)
        changed = False
        containers = [part for part in document.get("unit_parts", [])] + [finding for finding in document.get("findings", [])]
        for container in containers:
            if not container.get("leftovers"):
                continue
            rewritten: list[dict[str, Any]] = []
            for entry in container["leftovers"]:
                target = entry.get("worknode_id", "")
                moved: dict[str, list[tuple[str, str | None]]] = collections.defaultdict(list)
                for acceptance_id, share in entry_shares(entry):
                    now = holds.get(acceptance_id)
                    if target not in regrouped or now == target:
                        moved[target].append((acceptance_id, share))
                    elif now is None or now == own:
                        moved[target].append((acceptance_id, share))
                        unresolved.append({"file": str(path), "worknode_id": own, "acceptance_unit_id": acceptance_id,
                                           "names": target, "why": "no WorkNode of this compile carries it" if now is None
                                           else "this compile builds it in the WorkNode that leaves it over"})
                    else:
                        moved[now].append((acceptance_id, share))
                for new_target, pairs in moved.items():
                    ids = [acceptance_id for acceptance_id, _ in pairs]
                    fresh = dict(entry, acceptance_unit_ids=ids, worknode_id=new_target)
                    if all(share is not None for _, share in pairs) and "share_ids" in entry:
                        fresh["share_ids"] = [share for _, share in pairs]
                    if new_target != target:
                        fresh["wake"] = [dict(wake, ref=new_target) if wake.get("ref") == target else wake
                                         for wake in entry.get("wake", [])]
                        updates.append({"file": str(path), "worknode_id": own, "acceptance_unit_ids": ids, "from": target,
                                        "to": new_target})
                        changed = True
                    rewritten.append(fresh)
            container["leftovers"] = rewritten
        if changed:
            if handed_off_now(document):
                document["generation"] = document.get("generation", 0) + 1
            outside = link_differences(original, document, "leftovers")
            if outside or links is None:
                written_links.append({"worknode_id": own, "link": None, "why": (
                    "it changes " + ", ".join(outside) + ", beyond the leftover entries' worknode_id and wake" if outside
                    else "no --bind and no --workgraph receipt beside which links/ sits")})
            else:
                try:
                    target, made = write_link(links, own, original, document, "leftovers")
                    written_links.append({"worknode_id": own, "link": str(target), "written": made})
                except LinkRefused as error:
                    written_links.append({"worknode_id": own, "link": None, "why": str(error)})
            path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return updates, unresolved, written_links


CLOCK_CALL = re.compile(r"(?<![\w:.])((?:::\s*)?[A-Za-z_]\w*(?:\s*::\s*[A-Za-z_]\w*)*)\s*\(")
CLOCK_USE = re.compile(r"\buse\s+([^;]+);")
CFG_TEST_MOD = re.compile(r"#\s*\[\s*cfg\s*\(\s*test\s*\)\s*\]\s*(?:#\s*\[[^\]]*\]\s*)*(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+\w+\s*\{")


def rust_code_only(text: str) -> str:
    out = list(text)
    position, length = 0, len(text)

    def blank(start: int, end: int) -> None:
        for index in range(start, min(end, length)):
            if out[index] != "\n":
                out[index] = " "

    while position < length:
        char = text[position]
        if text.startswith("//", position):
            end = text.find("\n", position)
            end = length if end < 0 else end
            blank(position, end)
            position = end
        elif text.startswith("/*", position):
            depth, cursor = 1, position + 2
            while cursor < length and depth:
                if text.startswith("/*", cursor):
                    depth, cursor = depth + 1, cursor + 2
                elif text.startswith("*/", cursor):
                    depth, cursor = depth - 1, cursor + 2
                else:
                    cursor += 1
            blank(position, cursor)
            position = cursor
        elif (match := re.match(r"b?r(#*)\"", text[position:position + 300])) and (
                position == 0 or not (text[position - 1].isalnum() or text[position - 1] == "_")):
            closing = "\"" + match.group(1)
            end = text.find(closing, position + match.end())
            end = length if end < 0 else end + len(closing)
            blank(position + match.end(), end - len(closing))
            position = end
        elif char == "\"":
            cursor = position + 1
            while cursor < length and text[cursor] != "\"":
                cursor += 2 if text[cursor] == "\\" else 1
            blank(position + 1, cursor)
            position = cursor + 1
        elif char == "'" and (match := re.match(r"'(?:\\.|\\u\{[0-9a-fA-F]+\}|[^\\'\n])'", text[position:position + 16])):
            blank(position + 1, position + match.end() - 1)
            position += match.end()
        else:
            position += 1
    return "".join(out)


def brace_end(code: str, opening: int) -> int:
    depth = 0
    for position in range(opening, len(code)):
        if code[position] == "{":
            depth += 1
        elif code[position] == "}":
            depth -= 1
            if depth == 0:
                return position
    raise ValueError(f"unbalanced braces after offset {opening}")


def use_bindings(code: str) -> dict[str, list[list[str]]]:
    bindings: dict[str, list[list[str]]] = collections.defaultdict(list)

    def expand(prefix: list[str], tree: str) -> None:
        tree = tree.strip()
        if not tree:
            return
        if tree.endswith("}") and "{" in tree:
            head, body = tree.split("{", 1)
            base = prefix + [part for part in re.split(r"\s*::\s*", head.strip().rstrip(":").strip()) if part]
            depth, start = 0, 0
            body = body[:-1]
            for position, char in enumerate(body + ","):
                if char == "{":
                    depth += 1
                elif char == "}":
                    depth -= 1
                elif char == "," and depth == 0:
                    expand(base, body[start:position])
                    start = position + 1
            return
        alias = None
        if re.search(r"\s+as\s+", tree):
            tree, alias = re.split(r"\s+as\s+", tree, maxsplit=1)
        path = prefix + [part for part in re.split(r"\s*::\s*", tree.strip()) if part]
        if path and path[-1] == "self":
            path = path[:-1]
        if path and path[-1] == "*":
            bindings["*"].append(path[:-1])
            return
        if not path:
            return
        bindings[(alias or path[-1]).strip()].append(path)

    for match in CLOCK_USE.finditer(code):
        expand([], re.sub(r"^\s*::", "", match.group(1)))
    return bindings


TOKIO_TIMERS = (["sleep"], ["sleep_until"], ["interval"], ["interval_at"], ["timeout"], ["timeout_at"], ["Instant", "now"])


def clock_hit(segments: list[str], bindings: dict[str, list[list[str]]], local: set[str] | None = None,
              paused: bool = False) -> str | None:
    candidates = [path + segments[1:] for path in bindings.get(segments[0], [])]
    if not candidates:
        candidates = [segments]
        if not (local and segments[0] in local and len(segments) == 1):
            candidates += [prefix + segments for prefix in bindings.get("*", [])]
    hits = []
    for path in candidates:
        if path[:2] == ["tokio", "time"]:
            if not paused and path[2:] in TOKIO_TIMERS:
                hits.append("::".join(path) + " without paused time")
            continue
        if path[0] == "tokio":
            continue
        if path[:3] == ["async_std", "task", "sleep"]:
            hits.append("async_std::task::sleep")
        elif path[-2:] in (["Instant", "now"], ["SystemTime", "now"], ["thread", "sleep"]):
            hits.append("::".join(path[-2:]))
    return hits[0] if hits else None


CARGO_VALUE_OPTIONS = ("-p", "--package", "--test", "--bench", "--bin", "--example", "--features", "-F", "--target",
                       "--manifest-path", "-j", "--jobs", "--profile", "--target-dir", "--color", "--config", "-Z")


def named_test(command: str) -> dict[str, Any] | None:
    try:
        words = shlex.split(command)
    except ValueError:
        return None
    if "test" not in words:
        return None
    named: dict[str, Any] = {"package": None, "target": None, "filter": None}
    position = words.index("test") + 1
    while position < len(words):
        word = words[position]
        if word == "--":
            break
        if word in CARGO_VALUE_OPTIONS:
            value = words[position + 1] if position + 1 < len(words) else None
            if word in ("-p", "--package"):
                named["package"] = value
            elif word == "--test":
                named["target"] = value
            position += 2
            continue
        if word.startswith(("--package=", "--test=")):
            named["package" if word.startswith("--package=") else "target"] = word.split("=", 1)[1]
        elif not word.startswith("-") and named["filter"] is None:
            named["filter"] = word
        position += 1
    return named if named["filter"] else None


def rust_file_module(relative: str) -> tuple[str, str | None, list[str]] | None:
    parts = relative.split("/")
    for position, part in enumerate(parts[:-1]):
        if part in ("src", "tests"):
            crate, area, inner = "/".join(parts[:position]), part, parts[position + 1:]
            break
    else:
        return None
    stem, folders = inner[-1].removesuffix(".rs"), inner[:-1]
    if area == "tests":
        if not folders:
            return crate, stem, []
        return crate, folders[0], folders[1:] + ([] if stem in ("main", "mod") else [stem])
    if not folders and stem in ("lib", "main"):
        return crate, None, []
    return crate, None, folders + ([] if stem == "mod" else [stem])


def crate_package(checkout: Path, crate: str) -> str:
    manifest = checkout / crate / "Cargo.toml"
    if manifest.is_file():
        found = re.search(r'(?ms)^\s*\[package\][^\[]*?^\s*name\s*=\s*"([^"]+)"', manifest.read_text(encoding="utf-8"))
        if found:
            return found.group(1)
    return crate.rsplit("/", 1)[-1]


def test_functions(code: str, relative: str) -> list[tuple[str, int, int, str]]:
    where = rust_file_module(relative)
    modules = where[2] if where else []
    inline = [(match.group(1), match.end() - 1, brace_end(code, match.end() - 1))
              for match in re.finditer(r"\bmod\s+(\w+)\s*\{", code)]
    found = []
    for match in re.finditer(r"\bfn\s+(\w+)\b[^{;]*\{", code):
        start = match.end() - 1
        nesting = [name for name, low, high in sorted(inline, key=lambda entry: entry[1]) if low < match.start() < high]
        lead = code[max(code.rfind("}", 0, match.start()), code.rfind(";", 0, match.start()), 0):match.start()]
        found.append(("::".join(modules + nesting + [match.group(1)]), start, brace_end(code, start), lead))
    return found


def excused_tests(code: str, relative: str, checkout: Path, named: list[dict[str, Any]]) -> list[tuple[int, int]]:
    where = rust_file_module(relative)
    if where is None or not named:
        return []
    crate, program, _ = where
    package = crate_package(checkout, crate)
    ranges = []
    for path, start, end, _ in test_functions(code, relative):
        for entry in named:
            if entry["package"] not in (None, package) or entry["filter"] != path:
                continue
            if (program is None and entry["target"] is not None) or (
                    program is not None and entry["target"] not in (None, program)):
                continue
            ranges.append((start, end))
    return ranges


def module_children(relative: str, name: str) -> list[str]:
    folder, _, stem = relative.rpartition("/")
    where = rust_file_module(relative)
    under = folder if (where is not None and not where[2]) or stem == "mod.rs" else f"{folder}/{stem[:-3]}"
    under = under.strip("/")
    return [f"{under}/{name}.rs" if under else f"{name}.rs", f"{under}/{name}/mod.rs" if under else f"{name}/mod.rs"]


def test_declared_files(worknode: dict[str, Any], codes: dict[str, str]) -> set[str]:
    declared: set[str] = set()
    for file, line in registrations(worknode):
        parsed = parse_registration(line) if isinstance(line, str) else None
        if parsed and parsed[0]:
            declared.update(module_children(file, parsed[2]))
    for relative, code in codes.items():
        for match in CFG_TEST_DECLARATION.finditer(code):
            declared.update(module_children(relative, match.group(1)))
    tested = declared & set(codes)
    while True:
        grown = {child for relative in tested for match in MODULE_DECLARATION.finditer(codes[relative])
                 for child in module_children(relative, match.group(1)) if child in codes} - tested
        if not grown:
            return tested
        tested |= grown


def clock_scan(worknode: dict[str, Any], checkout: Path) -> tuple[list[str], list[str]]:
    named = [entry for entry in (named_test(str(check.get("completion_command", "")))
                                 for _, check in worknode_checks(worknode) if check.get("speed")) if entry]
    files: list[Path] = []
    absent: list[str] = []
    for entry in worknode["request"]["write_set_candidates"]:
        if entry == FILL:
            continue
        target = checkout / entry
        if target.is_dir():
            files.extend(sorted(target.rglob("*.rs")))
        elif target.is_file():
            if target.suffix == ".rs":
                files.append(target)
        else:
            absent.append(entry)
    codes = {path.relative_to(checkout).as_posix(): rust_code_only(path.read_text(encoding="utf-8"))
             for path in dict.fromkeys(files)}
    declared_tests = test_declared_files(worknode, codes)
    hits: list[str] = []
    for path in dict.fromkeys(files):
        relative = path.relative_to(checkout).as_posix()
        code = codes[relative]
        if "tests" in Path(relative).parts[:-1] or relative in declared_tests:
            regions = [(0, len(code))]
        else:
            regions = [(match.end() - 1, brace_end(code, match.end() - 1)) for match in CFG_TEST_MOD.finditer(code)]
        if not regions:
            continue
        excused = excused_tests(code, relative, checkout, named)
        functions = test_functions(code, relative)
        local = {path.rsplit("::", 1)[-1] for path, _, _, _ in functions}
        bindings = use_bindings(code)
        for match in CLOCK_CALL.finditer(code):
            start = match.start()
            if not any(low <= start <= high for low, high in regions) or any(low <= start <= high for low, high in excused):
                continue
            segments = [part for part in re.split(r"\s*::\s*", match.group(1).strip()) if part]
            enclosing = [entry for entry in functions if entry[1] <= start <= entry[2]]
            paused = any(re.search(r"start_paused\s*=\s*true", lead) or re.search(r"\bpause\s*\(", code[low:high])
                         for _, low, high, lead in enclosing)
            called = clock_hit(segments, bindings, local, paused)
            if called:
                hits.append(f"{relative}:{code.count(chr(10), 0, start) + 1}: {called} outside a speed check's test")
    return hits, absent


def check_worknodes(index: PlanIndex, paths: list[Path], schema_path: Path, require_filled: bool,
                   max_items: int = 8, notes: list[str] | None = None, graph: WorkGraph | None = None,
                   for_dispatch: bool = False, hosts: HostNames | None = None,
                   skip_registers_in: bool = False, base_root: Path | None = None,
                   decision_store: Path | None = None, for_gate: bool = False, t3_tags: T3Tags | None = None,
                   prerequisite_paths: list[Path] | None = None, receipt: dict[str, Any] | None = None,
                   t3_refs: T3Refs | None = None, catalogue: ScreenCatalogue | None = None,
                   bind_folder: Path | None = None) -> list[str]:
    notes = [] if notes is None else notes
    require_filled = require_filled or for_dispatch or for_gate
    handing = for_gate or for_dispatch
    run = "--for-dispatch" if for_dispatch else "--for-gate"
    hosts = hosts or HostNames()
    canonical = canonical_request_validator(index.root)
    envelope = envelope_validator(schema_path)
    store = DecisionStore(decision_store or schema_path.parent / DECISION_STORE_NAME, schema_path)
    problems: list[str] = ([hosts.error] if hosts.error else []) + store.problems
    contracts = ContractLists(index.root)
    phases = build_phases(index.root)
    walks = ReachWalks(index)
    keys = SchemaKeys(index.root)
    set_files: dict[str, dict[str, dict[str, Any]]] = {}
    reach_checked: dict[str, dict[str, Any]] = {}
    if bind_folder is None and graph is not None and graph.paths:
        bind_folder = graph.paths[0].parent / "bind"
    if handing and bind_folder is None:
        problems.append(f"{run} has no --bind folder and no --workgraph receipt beside which bind/ sits, so no binding "
                        "receipt could be found")
    if handing and base_root is not None and not base_root.is_dir():
        problems.append(f"base root {base_root} is not a folder, so the parent-module check could not run")
        base_root = None
    if t3_tags is not None and t3_tags.error:
        problems.append(t3_tags.error)
    elif handing and t3_tags is None:
        problems.append(f"{run} has no --t3-tags, so the t3_refs check could not run")
    if handing and t3_refs is None:
        problems.append(f"{run} has no --t3-refs-root, so the t3_refs digests could not be checked")
    elif handing and t3_refs is not None and not t3_refs.folder.is_dir():
        problems.append(f"{run}: --t3-refs-root {t3_refs.root} holds no t3refs folder, so no T3 reference can be read")
    known: dict[str, dict[str, Any]] = {}
    for known_path in list(prerequisite_paths or []) + list(paths):
        document = json.loads(known_path.read_text(encoding="utf-8"))
        known[document.get("worknode_id", known_path.stem)] = document
    if receipt is not None:
        receipt.update({"run": run if handing else "check", "compiler_version": COMPILER_VERSION,
                        "host_table": hosts.sha256 if hosts.table is not None else "builtin",
                        "skip_registers_in": skip_registers_in,
                        "t3_tags": t3_tags.sha256 if t3_tags is not None else None,
                        "base_root": str(base_root) if base_root is not None else None,
                        "base_commit": BaseView(base_root).commit() if base_root is not None else None,
                        "decision_store": {"path": str(store.path), "sha256": sha256_file(store.path) if store.present
                                           else None},
                        "worknodes": [{"path": str(path), "sha256": sha256_file(path)} for path in paths]})
    consumed: dict[str, list[dict[str, Any]]] | None = None
    if receipt is not None and handing:
        consumed = {"binding_receipts": [], "links": []}
        receipt.update(consumed)
    if graph is not None:
        notes.extend(f"compile receipt {receipt} was made with --skip-registers-in {'on' if state else 'off'}, and this check "
                     f"runs with it {'on' if skip_registers_in else 'off'}"
                     for receipt, state in graph.skip_registers_in.items() if state != skip_registers_in)
    unbased: list[str] = []
    files: dict[str, dict[str, Any]] = {}
    amended: set[str] = set()
    registered: dict[str, set[str]] = {}
    owners: dict[str, list[tuple[str, str]]] = {}
    write_sets: dict[str, set[str]] = {}
    texts: dict[str, list[str]] = collections.defaultdict(list)
    gated_holders: dict[str, list[str]] = collections.defaultdict(list)
    native_tickets: dict[str, list[str]] = collections.defaultdict(list)
    native_mapped: dict[str, set[str]] = collections.defaultdict(set)
    native_left: dict[str, set[str]] = collections.defaultdict(set)
    built_anywhere: dict[str, set[str]] = collections.defaultdict(set)
    for path in paths:
        worknode = json.loads(path.read_text(encoding="utf-8"))
        worknode_id = worknode.get("worknode_id", path.stem)
        tag = worknode_id
        for error in envelope.iter_errors(worknode if require_filled else with_placeholders(worknode)):
            problems.append(f"{tag}: envelope {'/'.join(map(str, error.path))}: {error.message[:160]}")
        saved_request = worknode["request"]
        gated_round7 = compiled_from(worknode, ROUND7_CHECKS_FROM)
        gated_round8 = compiled_from(worknode, ROUND8_CHECKS_FROM)
        fresh_binding = render_test_binding(worknode, index)
        request = dict(saved_request, acceptance_criteria=render_criteria(worknode), test_binding=fresh_binding)
        for error in canonical.iter_errors(request if require_filled else with_placeholders(request)):
            problems.append(f"{tag}: worknode_request {'/'.join(map(str, error.path))}: {error.message[:160]}")
        if not saved_request.get("acceptance_criteria"):
            if handing:
                problems.append(f"{tag}: saved request acceptance_criteria are empty; the hand-off runs refuse a WorkNode "
                                "without them, and recompile writes them from the items")
            else:
                notes.append(f"{tag}: saved request acceptance_criteria are empty; recompile writes them from the items, "
                             "and this check validates the request with them rendered")
        elif saved_request["acceptance_criteria"] != request["acceptance_criteria"]:
            problems.append(f"{tag}: saved request acceptance_criteria differ from the acceptance items as this compiler "
                            "renders them; the managing step's recompile renders them again")
        bound_binding, noted_binding = binding_problems(worknode, fresh_binding, handing,
                                                        round7_test_binding(worknode, index))
        problems.extend(bound_binding)
        notes.extend(noted_binding)
        if require_filled and contains_fill(worknode):
            problems.append(f"{tag}: unfilled gaps remain")
        sources = request["source_plan_unit_ids"]
        parts = {part["plan_unit_id"]: part for part in worknode.get("unit_parts", [])}
        if set(parts) != set(sources):
            problems.append(f"{tag}: unit_parts {sorted(set(parts) ^ set(sources))} differ from source units")
        for unit_id in sources:
            coverage = parts.get(unit_id, {}).get("coverage", "whole")
            for other_id, other_coverage in owners.get(unit_id, []):
                if coverage == "whole" or other_coverage == "whole":
                    problems.append(f"{tag}: {unit_id} also in {other_id}")
            owners.setdefault(unit_id, []).append((worknode_id, coverage))
            if unit_id not in index.units:
                problems.append(f"{tag}: unknown unit {unit_id}")
                continue
            if index.kind(unit_id) != "product":
                problems.append(f"{tag}: {unit_id} is not a product unit")
                continue
            if index.native_obligations(unit_id):
                gated_holders[unit_id].append(worknode_id)
            if f"{ADOPTION_BLOCKER}{unit_id}" in worknode["request"].get("blocker_refs", []) and index.native_obligations(
                    unit_id):
                native_tickets[unit_id].append(worknode_id)
                native_mapped[unit_id] |= {source for item in worknode["acceptance_items"]
                                           for source in item["source_acceptance_unit_ids"]}
                native_left[unit_id] |= set(parts.get(unit_id, {}).get("left_acceptance_unit_ids", []))
                if worknode["status"] != "blocked":
                    problems.append(f"{tag}: {unit_id} native criteria wait on producer adoption but status {worknode['status']}")
                writes_script = sorted(set(worknode["request"]["write_set_candidates"]) & set(index.checker_commands(unit_id)[0]))
                if writes_script:
                    problems.append(f"{tag}: {unit_id} native piece writes its static checker {writes_script}")
            elif index.build_role(unit_id) == "contract":
                problems.append(f"{tag}: {unit_id} defines a contract only; carry it as context, not as a source unit")
            elif index.build_role(unit_id) == "check":
                scripts = index.checker_commands(unit_id)[0]
                outside = sorted(set(worknode["request"]["write_set_candidates"]) - set(scripts) - {FILL})
                if outside:
                    problems.append(f"{tag}: {unit_id} is check-only ({', '.join(scripts)}) but the write set adds {outside}")
        if max_items and len(worknode["acceptance_items"]) > max_items:
            problems.append(f"{tag}: {len(worknode['acceptance_items'])} acceptance items, over the cap of {max_items}")
        mapped = {source for item in worknode["acceptance_items"] for source in item["source_acceptance_unit_ids"]}
        journeyed = {source for journey in journeys_of(worknode)
                     for source in journey.get("source_acceptance_unit_ids") or []}
        journeyed |= {share.partition("#")[0] for share in traced_shares(worknode)}
        carried = mapped | journeyed
        for unit_id in sources:
            built_anywhere[unit_id] |= carried
        plain_left = {source for part in parts.values() for source in part.get("left_acceptance_unit_ids", [])}
        entries = [entry for part in parts.values() for entry in part.get("leftovers", [])] + [
            entry for finding in worknode["findings"] for entry in finding.get("leftovers", [])]
        unexplained = {source for entry in entries if not str(entry.get("what") or "").strip()
                       for source in entry.get("acceptance_unit_ids", [])}
        left = plain_left | {source for entry in entries for source in entry.get("acceptance_unit_ids", [])}
        for source in sorted(carried & plain_left):
            problems.append(f"{tag}: acceptance unit {source} is both built here and left over")
        for source in sorted((carried & unexplained) - plain_left):
            problems.append(f"{tag}: acceptance unit {source} is both built here and left over in an entry with no what "
                            "naming the part left")
        for unit_id in sources:
            if unit_id in index.units and index.criteria_state(unit_id) == "real":
                for record in index.real_acceptance(unit_id):
                    if record["acceptance_unit_id"] not in mapped | left | journeyed:
                        problems.append(f"{tag}: acceptance unit {record['acceptance_unit_id']} has no item or journey")
        allowed = {ref["decision_id"] for ref in worknode["decision_records"]}
        citable = {record["acceptance_unit_id"] for unit_id in sources for record in index.acceptance.get(unit_id, [])}
        synthetic = {f"{unit_id}-A000" for unit_id in sources if unit_id in index.units
                     and index.criteria_state(unit_id) != "real" and not index.real_acceptance(unit_id)}
        for item in worknode["acceptance_items"]:
            if not item["source_acceptance_unit_ids"]:
                problems.append(f"{tag}: {item['item_id']} has no source acceptance unit")
            foreign = [cited for cited in item["source_acceptance_unit_ids"] if cited not in citable | synthetic]
            if foreign:
                problems.append(f"{tag}: {item['item_id']} cites {', '.join(foreign)}, which is neither an indexed acceptance "
                                f"id of its source units nor the synthetic <unit>-A000 id of a source unit with none")
            for line in ("action", "result", "second_look"):
                text = item[line]
                if is_boilerplate(text):
                    problems.append(f"{tag}: {item['item_id']} {line} is migration boilerplate")
                if require_filled and text != FILL:
                    texts[text.strip().lower()].append(f"{worknode_id}/{item['item_id']}/{line}")
            if require_filled and item["action"] == item["second_look"]:
                problems.append(f"{tag}: {item['item_id']} second look repeats the action")
            for cited in re.findall(r"\bdecision:([^\s,;)]+)", json.dumps(item)):
                if cited not in allowed:
                    problems.append(f"{tag}: {item['item_id']} cites decision {cited} outside its list")
        joined = json.dumps(worknode["acceptance_items"])
        for token in worknode["exact_tokens"]:
            if require_filled and token.startswith(("chat.", "bundle.", "pm.")) and token not in joined and token not in worknode[
                    "request"]["objective"]:
                problems.append(f"{tag}: exact token {token} appears in no item or objective")
        verdicts = {entry.get("plan_unit_id"): entry.get("gate_verdict") for entry in worknode.get("deferred") or []}
        waiting = [unit_id for unit_id in sources if unit_id in index.deferrals and verdicts.get(unit_id) != "pass"]
        if waiting and worknode["status"] not in ("blocked", "leftover"):
            problems.append(f"{tag}: deferred units {waiting} without passing criteria but status {worknode['status']}")
        unblocked = [f"{unit_id} ({index.deferrals[unit_id]['item_id']})" for unit_id in waiting
                     if index.deferrals[unit_id]["item_id"] not in saved_request.get("blocker_refs", [])]
        if unblocked:
            problems.append(f"{tag}: deferred units without their dac- blocker refs from the pinned deferral registry: "
                            f"{', '.join(unblocked)}")
        problems.extend(f"{tag}: {problem}" for problem in fixture_shape_problems(worknode))
        for owner, check in worknode_checks(worknode):
            for fixture in valid_fixtures(check):
                fixture_path = (path.parent / fixture["path"]).resolve()
                if not fixture_path.exists():
                    problems.append(f"{tag}: {owner} fixture {fixture['path']} is missing")
                elif sha256_file(fixture_path) != fixture["sha256"]:
                    problems.append(f"{tag}: {owner} fixture {fixture['path']} changed since the WorkNode was made")
        for assumption in worknode["assumptions"]:
            if not assumption["key"].split(":", 1)[1]:
                problems.append(f"{tag}: assumption without a key")
        gated_format = compiled_from(worknode, FORMAT_CHECKS_FROM)
        if gated_format:
            problems.extend(f"{tag}: {problem}" for problem in format_problems(worknode))
        gated_amendment = compiled_from(worknode, AMENDMENT_CHECKS_FROM)
        gated_round4 = compiled_from(worknode, ROUND4_CHECKS_FROM)
        files[worknode_id] = worknode
        if gated_amendment:
            amended.add(worknode_id)
        gated_round5 = compiled_from(worknode, ROUND5_CHECKS_FROM)
        designed, design_notes, design_refused = design_problems(worknode, catalogue, handing, gated_round8,
                                                                 for_dispatch)
        (problems if gated_amendment else notes).extend(f"{tag}: {problem}" for problem in (
            designed + (speed_problems(worknode) if gated_amendment and not gated_round4 else [])
            + journey_problems(worknode) + registration_problems(worknode)))
        notes.extend(f"{tag}: {note}" for note in design_notes)
        problems.extend(f"{tag}: {problem}" for problem in design_refused)
        (problems if gated_amendment and (worknode["status"] in FEATURE_STATES or held_checked(worknode) or gated_round7)
         else notes).extend(f"{tag}: {problem}" for problem in feature_problems(worknode))
        if for_dispatch:
            problems.extend(f"{tag}: {problem}" for problem in design_manifest_problems(worknode, catalogue))
        (problems if gated_amendment or for_dispatch else notes).extend(
            f"{tag}: {problem}" for problem in host_problems(worknode, hosts) + wake_problems(worknode))
        (problems if gated_round4 or handing else notes).extend(f"{tag}: {problem}" for problem in decision_problems(
            worknode, store, decided=gated_round7 or handing))
        (problems if gated_round4 else notes).extend(f"{tag}: {problem}" for problem in speed_rule_problems(worknode))
        (problems if gated_round7 else notes).extend(f"{tag}: {problem}" for problem in (
            wiring_problems(worknode) + screen_route_problems(worknode)))
        if gated_round8 or for_dispatch:
            problems.extend(f"{tag}: {problem}" for problem in exported_state_problems(worknode))
        else:
            (problems if gated_round7 else notes).extend(f"{tag}: {problem}" for problem in status_state_problems(worknode))
        if gated_round8:
            problems.extend(f"{tag}: {problem}" for problem in share_form_problems(worknode))
        (problems if gated_round8 else notes).extend(f"{tag}: {problem}" for problem in (
            wiring_resolve_problems(worknode, contracts) + speed_relative_problems(worknode)))
        (problems if handing else notes).extend(f"{tag}: {problem}" for problem in ui_wiring_problems(worknode))
        gated_round10 = compiled_from(worknode, ROUND10_CHECKS_FROM)
        if require_filled:
            (problems if gated_round10 or handing else notes).extend(
                f"{tag}: {problem}" for problem in reuse_command_problems(worknode))
        documents, _ = set_documents(worknode, known, graph)
        set_files.setdefault(str(worknode.get("set") or worknode_set(worknode_id)), {}).update(documents)
        reach_checked[worknode_id] = worknode
        (problems if gated_round10 or handing else notes).extend(f"{tag}: {problem}" for problem in reaches_form_problems(
            worknode, index, documents, keys))
        (problems if handing else notes).extend(f"{tag}: {problem}" for problem in test_gap_problems(worknode))
        (problems if handing else notes).extend(f"{tag}: {problem}" for problem in reaches_listed_problems(
            worknode, index, walks, documents, graph.coverage if graph is not None else None))
        (problems if gated_round10 or handing else notes).extend(
            f"{tag}: {problem}" for problem in interface_form_problems(worknode))
        (problems if gated_round10 or handing else notes).extend(
            f"{tag}: {problem}" for problem in visual_artifact_problems(worknode, index))
        (problems if gated_round10 or handing else notes).extend(
            f"{tag}: {problem}" for problem in deferral_criteria_problems(worknode, documents))
        if for_dispatch:
            problems.extend(f"{tag}: {problem}" for problem in split_dispatch_problems(worknode, index, known, graph))
            problems.extend(f"{tag}: {problem}" for problem in plan_dispatch_problems(worknode))
        plan_bound, plan_notes = plan_text_findings(worknode, index.root, index)
        problems.extend(f"{tag}: {problem}" for problem in plan_bound + plan_write_problems(worknode))
        notes.extend(f"{tag}: {note}" for note in plan_notes)
        (problems if gated_round10 or handing else notes).extend(
            f"{tag}: {problem}" for problem in plan_paths_problems(worknode))
        (problems if gated_round10 else notes).extend(f"{tag}: {problem}" for problem in (
            plan_only_problems(worknode) + plan_text_form_problems(worknode, index.root, index)
            + fixture_source_problems(worknode, index.root)))
        (problems if gated_round8 and handing else notes).extend(f"{tag}: {problem}"
                                                                 for problem in draft_route_problems(worknode))
        if require_filled:
            (problems if gated_round8 or handing else notes).extend(
                f"{tag}: {problem}" for problem in check_id_rust_problems(worknode))
            if gated_round7:
                (problems if gated_round8 else notes).extend(f"{tag}: {problem}"
                                                             for problem in base_wording_problems(worknode))
        if handing:
            problems.extend(f"{tag}: {problem}" for problem in bind_receipt_problems(
                worknode, bind_folder, for_dispatch, base_root, run, consumed))
        (problems if gated_round7 or for_dispatch else notes).extend(
            f"{tag}: {problem}" for problem in broken_copy_problems(worknode, not gated_round7))
        if for_dispatch:
            problems.extend(f"{tag}: {problem}" for problem in deferred_evidence_problems(worknode, index, path.parent))
        (problems if handing else notes).extend(f"{tag}: {problem}" for problem in hand_off_problems(worknode, store))
        (problems if gated_round5 else notes).extend(f"{tag}: {problem}" for problem in (
            speed_at_most_problems(worknode) + assumption_key_problems(worknode) + test_root_problems(worknode)))
        (problems if gated_round4 or for_dispatch else notes).extend(
            f"{tag}: {problem}" for problem in row_limit_problems(worknode, path.parent))
        readable_tags = t3_tags if t3_tags is not None and not t3_tags.error else None
        if readable_tags is not None or t3_refs is not None:
            (problems if handing else notes).extend(f"{tag}: {problem}" for problem in t3_problems(
                worknode, readable_tags, t3_refs))
            problems.extend(f"{tag}: {problem}" for problem in t3_refused_problems(worknode, readable_tags, t3_refs))
        if for_dispatch:
            problems.extend(f"{tag}: {problem}" for problem in stub_problems(worknode))
        if handing and not gated_amendment:
            problems.extend(f"{tag}: {problem}" for problem in both_lists_problems(worknode))
        if for_dispatch and base_root is not None:
            problems.extend(f"{tag}: {problem}" for problem in registers_base_problems(
                worknode, BaseView(base_root), skip_registers_in))
        (problems if handing or gated_round5 else notes).extend(f"{tag}: {problem}" for problem in mod_rs_problems(worknode))
        if handing:
            if base_root is not None:
                extra = prerequisite_writes(worknode, known) if for_gate and not for_dispatch else set()
                problems.extend(f"{tag}: {problem}" for problem in parent_module_problems(worknode, BaseView(base_root, extra)))
            elif any(entry.endswith(".rs") for entry in worknode["request"]["write_set_candidates"]):
                unbased.append(worknode_id)
        if require_filled:
            missing, unnamed, unrecorded, weakened = never_drop_trace(index, worknode, sources, parts)
            reported = {record["acceptance_unit_id"] for unit_id in sources if unit_id in index.units
                        and index.criteria_state(unit_id) == "real" for record in index.real_acceptance(unit_id)}
            trace = [f"{tag}: never-drop trace: acceptance unit {acceptance_id} is neither traced to an item nor left over"
                     for acceptance_id in missing if acceptance_id not in reported] + [f"{tag}: {text}" for text in unrecorded]
            (problems if gated_format or for_dispatch else notes).extend(trace)
            if gated_round8:
                entryless, null_carried = carrier_lines(worknode, parts)
                problems.extend(f"{tag}: {text}" for text in entryless)
                (problems if handing else notes).extend(f"{tag}: {text}; {UNNAMED_LEFTOVER_STEP}" for text in null_carried)
            elif gated_round7:
                (problems if handing else notes).extend(f"{tag}: {text}; {UNNAMED_LEFTOVER_STEP}" for text in unnamed)
            else:
                (problems if gated_format or for_dispatch else notes).extend(f"{tag}: {text}" for text in unnamed)
            notes.extend(f"{tag}: {text}" for text in weakened)
        write_sets[worknode_id] = set(worknode["request"]["write_set_candidates"]) - {FILL}
        registered[worknode_id] = set() if gated_round5 else {file for file, _ in registrations(worknode)}
    notes.extend(unclaimed_notes(index, walks, reach_checked, set_files, graph, known))
    unread_nodes = sorted(node_id for node_id in (graph.nodes if graph is not None else {})
                          if node_id not in known and graph.document(node_id) is None)
    if unread_nodes:
        (problems if handing else notes).append(
            f"{', '.join(unread_nodes)} {'has' if len(unread_nodes) == 1 else 'have'} neither a --worknodes file nor a "
            "skeleton beside a WorkGraph receipt, so their held entries and interface are unknown; the managing step keeps "
            "every WorkNode's current file in its WorkNodes folder and passes it with --worknodes")
    holders: dict[str, list[str]] = collections.defaultdict(list)
    for worknode_id, worknode in files.items():
        for unit_id in worknode["request"]["source_plan_unit_ids"]:
            holders[unit_id].append(worknode_id)

    def unit_owner(unit_id: str) -> str | None:
        if graph is not None and unit_id in graph.coverage:
            return graph.coverage[unit_id]
        return max(holders[unit_id]) if holders.get(unit_id) else None

    order = known_order(graph, known)
    journeys = journey_edges(known)
    for worknode_id, worknode in files.items():
        gated_amendment = worknode_id in amended
        (problems if compiled_from(worknode, ROUND7_CHECKS_FROM) or handing else notes).extend(
            f"{worknode_id}: {problem}" for problem in journey_target_problems(worknode, set(known), graph))
        (problems if compiled_from(worknode, ROUND8_CHECKS_FROM) or handing else notes).extend(
            f"{worknode_id}: {problem}" for problem in journey_phase_problems(worknode, known, phases, graph))
        (problems if gated_amendment else notes).extend(
            f"{worknode_id}: {problem}" for problem in prerequisite_problems(worknode, known, unit_owner, order))
        (problems if gated_amendment or for_dispatch else notes).extend(
            f"{worknode_id}: {problem}" for problem in leftover_target_problems(worknode, files, graph))
    if require_filled:
        for text, places in texts.items():
            if len(places) > 2 and len(text) > 40:
                problems.append(f"stamped text in {len(places)} places: {places[:4]}")
    def declared_left(unit_id: str, ids: list[str]) -> str:
        named = sorted(set(ids) & native_left[unit_id])
        return f" (declared left over: {', '.join(named)})" if named else ""

    for unit_id, holders in gated_holders.items():
        if unit_id not in native_tickets:
            problems.append(f"{', '.join(holders)}: {unit_id} has {len(index.native_obligations(unit_id))} native criteria "
                            f"that wait on producer adoption, but no submitted WorkNode carries them blocked on "
                            f"{ADOPTION_BLOCKER}{unit_id}")
            continue
        records = index.real_acceptance(unit_id) if index.criteria_state(unit_id) == "real" else index.acceptance[unit_id]
        tickets = ", ".join(native_tickets[unit_id])
        wanted = {record["acceptance_unit_id"] for record in records}
        if wanted and not wanted & native_mapped[unit_id]:
            problems.append(f"{tickets}: {unit_id}'s native ticket maps no item to any of its acceptance units, so its "
                            f"native criteria have nothing to check them")
        native = sorted({record["acceptance_unit_id"] for record in records if NATIVE_OBLIGATION.search(record["criterion"])}
                        - native_mapped[unit_id])
        if native:
            problems.append(f"{tickets}: {unit_id}'s native ticket maps no item to {', '.join(native)}"
                            f"{declared_left(unit_id, native)}; a native acceptance unit belongs on a WorkNode blocked on "
                            f"{ADOPTION_BLOCKER}{unit_id}")
        unbuilt = sorted(wanted - built_anywhere[unit_id] - set(native))
        if unbuilt:
            problems.append(f"{tickets}: {unit_id}'s acceptance units {', '.join(unbuilt)}{declared_left(unit_id, unbuilt)} "
                            f"are built by no submitted WorkNode; a static acceptance unit the native ticket leaves over "
                            f"must be mapped by the script ticket submitted with it")
    if graph is not None:
        for places, text in share_chain_problems(known, graph):
            bound = handing or any(compiled_from(known[place], ROUND8_CHECKS_FROM) for place in places if place in known)
            (problems if bound else notes).append(f"{', '.join(places)}: {text}")
    ordered = collections.defaultdict(set)
    for path in paths:
        worknode = json.loads(path.read_text(encoding="utf-8"))
        for target in worknode["request"]["ordering"]["depends_on"] + worknode["request"]["ordering"]["required_before_start"]:
            ordered[worknode["worknode_id"]].add(target)
    for owner, listed in journeys.items():
        if owner in known and not compiled_from(known[owner], ROUND8_CHECKS_FROM):
            ordered[owner] |= set(listed)
    order_edges: dict[str, set[str]] = collections.defaultdict(set)
    for node_id, node in (graph.nodes.items() if graph is not None else []):
        order_edges[node_id] |= set(node.get("depends_on") or [])
    for worknode_id, document in known.items():
        ordering = document.get("request", {}).get("ordering", {})
        order_edges[worknode_id] |= (set(ordering.get("depends_on") or []) | set(ordering.get("required_before_start") or [])
                                     | set(ordering.get("required_before_completion") or []))
    for owner, listed in journeys.items():
        order_edges[owner] |= set(listed)
    completion = completion_edges(known)
    for cycle, text in journey_cycles(find_cycles(order_edges), journeys, completion):
        owners = sorted({left for left, right in zip(cycle, cycle[1:])
                         if right in journeys.get(left, {}) or right in completion.get(left, set())})
        bound = handing or any(compiled_from(known[owner], ROUND7_CHECKS_FROM) for owner in owners if owner in known)
        (problems if bound else notes).append(f"{', '.join(owners)}: {text}")
    reach: dict[str, set[str]] = {}

    def reachable(node: str) -> set[str]:
        if node not in reach:
            found: set[str] = set()
            stack = list(ordered[node])
            while stack:
                target = stack.pop()
                if target not in found:
                    found.add(target)
                    stack.extend(ordered[target])
            reach[node] = found
        return reach[node]

    if unbased:
        problems.append(f"{', '.join(unbased)}: {run} has no --base-root, so the parent-module check of the .rs "
                        "files in their write sets could not run")
    ids = sorted(write_sets)
    for position, left in enumerate(ids):
        for right in ids[position + 1:]:
            shared = overlapping_paths(write_sets[left], write_sets[right])
            through = set() if skip_registers_in else set(overlapping_paths(
                write_sets[left] | registered[left], write_sets[right] | registered[right])) - set(shared)
            if not (shared or through) or right in reachable(left) or left in reachable(right):
                continue
            if shared:
                problems.append(f"{left} and {right} write {shared} with no order between them")
            if through:
                (problems if left in amended or right in amended else notes).append(
                    f"{left} and {right} write or register in {sorted(through)} with no order between them; registers_in "
                    "counts as the write set until the landing tool writes registration lines")
    if receipt is not None:
        receipt["t3_refs"] = t3_refs.record() if t3_refs is not None else None
    return problems


def path_parts(path: str) -> tuple[str, ...]:
    return tuple(part for part in path.strip().split("/") if part and part != ".")


def overlapping_paths(left: set[str], right: set[str]) -> list[str]:
    found: set[str] = set()
    for one in left:
        first = path_parts(one)
        for other in right:
            second = path_parts(other)
            if first == second:
                found.add(one)
            elif first[:len(second)] == second or second[:len(first)] == first:
                outer, inner = (one, other) if len(first) < len(second) else (other, one)
                found.add(f"{outer} (holding {inner})")
    return sorted(found)


def fixture_guide(folder: Path, worknode: dict[str, Any], paths: list[str] | None = None) -> list[str]:
    lines: list[str] = []
    if paths is None:
        paths = sorted({fixture["path"] for _, check in worknode_checks(worknode) for fixture in valid_fixtures(check)})
    for path in paths:
        source = folder / path
        if not source.exists():
            continue
        document = json.loads(source.read_text(encoding="utf-8"))
        lines += [f"### {path}", f"{document.get('case_count', len(document.get('cases', [])))} rows; "
                  f"{len(document.get('excluded', []))} excluded rows that are never run."]
        guide = document.get("guide")
        if isinstance(guide, dict):
            lines += [f"- `{key}`: {value}" for key, value in guide.items()]
        elif guide:
            lines.append(guide)
        forms = document.get("value_forms")
        if forms:
            lines.append("Value forms in 'returns': " + "; ".join(f"`{key}` {value}" for key, value in forms.items()))
        refusal_order = document.get("refusal_order")
        if refusal_order:
            lines.append("Refusal codes, in the order they are checked: " + ", ".join(refusal_order))
        generated = document.get("generated_inputs")
        if generated:
            lines.append("Generated inputs; build each byte for byte as its kind's guide entry above states:")
            lines += ["- `" + row["id"] + "`: `" + json.dumps(row, sort_keys=True, ensure_ascii=False) + "`"
                      for row in generated]
    return lines


def clock_seam_use(worknode: dict[str, Any]) -> dict[str, Any] | None:
    for entry in worknode.get("uses") or []:
        if re.search(r"clock[ -]seam", str(entry.get("why", "")), re.IGNORECASE) or re.fullmatch(
                r"\w*Clock", str(entry.get("name", ""))):
            return entry
    return None


def fixture_copy_lines(fixtures: list[str]) -> list[str]:
    if not fixtures:
        return []
    return ["Copy each fixture byte for byte from the WorkNode's folder into the matching tests/fixtures path of the write "
            "set, and never edit one: " + ", ".join(fixtures) + "."]


def token_lines(worknode: dict[str, Any]) -> list[str]:
    if not worknode.get("exact_tokens") and not worknode.get("negative_constraints"):
        return []
    lines = ["", "## Names and codes to use exactly, and what never to do"]
    if worknode.get("exact_tokens"):
        lines.append("Exact: " + ", ".join(f"`{token}`" for token in worknode["exact_tokens"]))
    lines += [f"- Never: {item['text']} ({item['plan_unit_id']})" for item in worknode.get("negative_constraints") or []]
    return lines


def time_lines(worknode: dict[str, Any], checks: list[dict[str, Any]]) -> list[str]:
    seam = clock_seam_use(worknode)
    seam_name = (f"the clock seam `{seam['from']}::{seam['name']}`" if seam and seam.get("from")
                 else f"the clock seam `{seam['name']}`" if seam else "the injectable clock, a clock seam or virtual time")
    speed_tests = sorted({check.get("check_id") for check in checks if check.get("speed")})
    return ["", "## Time in tests",
            f"A test takes time through {seam_name}, never a wall-clock budget. Outside a speed check's test, no test "
            "reads a real clock: no `Instant::now`, `SystemTime::now`, real sleep or unpaused async timer."
            + (f" The speed checks' own tests: {', '.join(f'`{name}`' for name in speed_tests)}." if speed_tests else "")]


def small_files(root: Path, worknode: dict[str, Any]) -> list[str]:
    return [path for path in worknode["request"]["read_set"] if path.endswith(".schema.json")
            and (root / path).exists() and (root / path).stat().st_size <= 12000]


def small_file_lines(root: Path, paths: list[str]) -> list[str]:
    if not paths:
        return []
    lines = ["", "## Files to read"]
    for path in paths:
        lines += [f"### {path}", "```json", (root / path).read_text(encoding="utf-8").strip(), "```"]
    return lines


def speed_line(speed: dict[str, Any]) -> str:
    bound = {"at_most": "at most", "at_least": "at least"}.get(str(speed.get("bound")), "bound not stated")
    if speed.get("strict") is True:
        bound += " (strict: the number itself fails)"
    statistic = str(speed.get("method", "")).removesuffix("_of_repeated_runs") or "statistic not stated"
    runs = f"{speed['runs']} runs" if speed.get("runs") else "repeated runs (count not stated)"
    source = speed.get("source") or {}
    return (f"Speed budget: {speed.get('value')} {speed.get('unit')}, {bound}, by the {statistic} of {runs} on a "
            f"{speed.get('host_class')} host; source {source.get('ref')}: \"{source.get('text')}\"")


def check_lines(check: dict[str, Any]) -> list[str]:
    lines = [
        f"Check `{check['check_id']}` ({check['level']}, {check['loop_kind']}, oracle {check['oracle']}) on "
        f"{check['surface']}: `{check['completion_command']}`",
        "One-test rule: this command must run exactly one test. The test is a root-level function (not inside "
        "`mod tests`) or is run by its fully qualified name.",
        f"Expected result: {check['expected_result']}",
        f"Fails on the base because: {check['fails_on_base_because']}",
    ]
    if check.get("broken_copy"):
        lines.append(f"Broken copy it must fail: {check['broken_copy']}")
    if check.get("speed"):
        lines.append(speed_line(check["speed"]))
    if check["inputs"]:
        lines.append("Inputs: " + "; ".join(check["inputs"]))
    if valid_fixtures(check):
        lines.append("Fixtures: " + ", ".join(f"{fixture['path']} (sha256 {fixture['sha256'][:12]})"
                                              for fixture in valid_fixtures(check)))
    if check["required_artifact"]:
        lines.append(f"Required artifact: {check['required_artifact']}")
    return lines


def wiring_lines(worknode: dict[str, Any]) -> list[str]:
    rows = [row for row in worknode.get("wiring") or [] if isinstance(row, dict)]
    if not rows:
        return []
    lines = ["", "## Wiring (each row this WorkNode wires; the other sides come from the WorkNodes named)"]
    for row in rows:
        kind = row.get("kind", "command")
        built = row.get("sides") or ([row["side"]] if row.get("side") else [])
        others = list(row.get("other_side_worknodes") or ([row["other_side_worknode"]] if row.get("other_side_worknode")
                                                           else []))
        lines.append(f"- `{row.get('ui_element_id')}` -> `{row.get('ui_command_id')}` -> `{row.get('handler_location')}` "
                     f"({kind}" + (f", contract {row['contract_ref']}" if row.get("contract_ref") else "") + "); "
                     f"this WorkNode builds: {', '.join(built) or 'not stated'}; the other sides come from: "
                     f"{', '.join(others) or 'this WorkNode alone'}")
    if any(row.get("kind") == "local_action" for row in rows):
        lines.append("A local_action row is a typed local UI action: it resolves through its contract to the local route, "
                     "never to a cmd. domain command or a domain handler.")
    return lines


def readable_beside(listed: str, folder: Path | None, catalogue: "ScreenCatalogue | None" = None) -> Path | None:
    target = Path(listed)
    candidates = [target] if target.is_absolute() else (
        ([catalogue.resolve(listed)] if catalogue is not None else []) + ([folder / target] if folder is not None else []))
    return next((candidate for candidate in candidates if candidate.is_file()), None)


def design_lines(worknode: dict[str, Any], folder: Path | None, catalogue: "ScreenCatalogue | None") -> list[str]:
    source = worknode.get("design_source")
    if not isinstance(source, dict):
        return []
    lines = ["", "## Design source (a faithful copy of a pinned design; the gate measures the build against these shots)",
             f"- Screen: {source.get('catalogue_screen')}; reference shot at this WorkNode's size and look: "
             f"{source.get('path')} (sha256 {str(source.get('sha256'))[:12]})"]
    manifest = source.get("manifest")
    if not isinstance(manifest, dict):
        lines.append("- Manifest: none written; the catalogue has no manifest for this screen yet")
        return lines
    lines.append(f"- Manifest: {manifest.get('path')} (sha256 {str(manifest.get('sha256'))[:12]})")
    target = readable_beside(str(manifest.get("path", "")), folder, catalogue)
    if target is None:
        lines.append("  The manifest file is not beside this brief; read its shots and anchors from the catalogue.")
        return lines
    if sha256_file(target) != manifest.get("sha256"):
        lines.append(f"  The manifest at {target} no longer matches its sha256; stop and report.")
        return lines
    document = json.loads(target.read_text(encoding="utf-8"))
    for shot in document.get("shots") or []:
        anchors = shot.get("anchors")
        anchor_path = anchors.get("path") if isinstance(anchors, dict) else anchors
        anchor_sha = anchors.get("sha256") if isinstance(anchors, dict) else shot.get("anchors_sha256")
        lines.append(f"  - shot {shot.get('look')} {shot.get('size')}: {shot.get('png') or shot.get('path')} (sha256 "
                     f"{str(shot.get('png_sha256') or shot.get('sha256'))[:12]}); anchors {anchor_path} (sha256 "
                     f"{str(anchor_sha)[:12]})" + (f"; test data {shot.get('test_data')} (sha256 "
                                                  f"{str(shot.get('test_data_sha256'))[:12]})" if shot.get("test_data") else ""))
    data = document.get("test_data")
    if data:
        entries = data if isinstance(data, list) else [data]
        lines += [f"  - test data: {entry.get('path')} (sha256 {str(entry.get('sha256'))[:12]})" if isinstance(entry, dict)
                  else f"  - test data: {entry}" for entry in entries]
    return lines


def design_brief_lines(worknode: dict[str, Any], folder: Path | None) -> list[str]:
    design = worknode.get("design_brief")
    if not isinstance(design, dict):
        return []
    lines = ["", f"## Design brief (by {design.get('author_model')}, run {design.get('run_id')})",
             f"- Path: {design.get('path')} (sha256 {str(design.get('sha256'))[:12]})"]
    target = readable_beside(str(design.get("path", "")), folder)
    if target is None:
        lines.append("The design brief file is not readable from here; stop and report.")
    elif sha256_file(target) != design.get("sha256"):
        lines.append(f"The design brief at {target} no longer matches its sha256; stop and report.")
    else:
        lines += ["", target.read_text(encoding="utf-8").strip()]
    return lines


NOT_IN_BUILD = "not in this build: written in a checks attempt"


def waiting_text(row: Any) -> str:
    if isinstance(row, dict) and row.get("contract_unit_id"):
        missing = row.get("missing_build")
        return (f"the owner build of {row['contract_unit_id']}: "
                + (missing if isinstance(missing, str) else f"{', '.join(map(str, missing or []))} not landed"))
    if isinstance(row, dict) and row.get("journey_id"):
        return f"journey {row['journey_id']}: {', '.join(map(str, row.get('unlanded') or []))} not landed"
    return json.dumps(row, sort_keys=True)


def deferred_check_lines(check: dict[str, Any], entry: dict[str, Any]) -> list[str]:
    if entry.get("omitted"):
        reasons = sorted({str(row.get("reason")) for row in entry.get("missing") or [] if isinstance(row, dict)})
        return [f"Check `{check['check_id']}` ({check['level']}, {check['loop_kind']}, oracle {check['oracle']}) on "
                f"{check['surface']}: not in this build: {'; '.join(reasons) or 'an input is missing from this base'}",
                f"Left out because: {entry.get('reason')}",
                "A gap the coordinator records, not a deferral: no checks attempt writes it at this base."]
    return [f"Check `{check['check_id']}` ({check['level']}, {check['loop_kind']}, oracle {check['oracle']}) on "
            f"{check['surface']}: {NOT_IN_BUILD}",
            f"Deferred because: {entry.get('reason')}",
            "Waiting on: " + "; ".join(waiting_text(row) for row in entry.get("waiting_on") or [])]


def kept_commands(worknode: dict[str, Any], deferred: dict[str, dict[str, Any]]) -> list[str]:
    commands = list(worknode["request"]["test_binding"]["completion_commands"])
    if not deferred:
        return commands
    checks = [check for _, check in worknode_checks(worknode)]
    dropped = {str(check.get("completion_command")) for check in checks if str(check.get("check_id")) in deferred} - {
        str(check.get("completion_command")) for check in checks if str(check.get("check_id")) not in deferred}
    return [command for command in commands if command not in dropped]


def render_brief(index: PlanIndex, worknode: dict[str, Any], context_text: str, folder: Path | None = None,
                 fleet_build: str | None = None, catalogue: "ScreenCatalogue | None" = None,
                 deferred: dict[str, dict[str, Any]] | None = None, rebuild_of: str | None = None) -> str:
    deferred = deferred or {}
    skip = "; write no test for a check marked not in this build" if deferred else ""

    def lines_of(check: dict[str, Any]) -> list[str]:
        entry = deferred.get(str(check.get("check_id")))
        return deferred_check_lines(check, entry) if entry is not None else check_lines(check)

    lines = [
        f"# Build {worknode['worknode_id']}: {worknode['title']}",
        "",
        "Do not register on pm-mail or read the Inbox folder, do not look up your thread id, and never print environment "
        "variables, tokens or credentials: this task needs none of them.",
        "",
        "Write no comment or unprinted docstring in any program, script, or test, in any language, except a license "
        "header, a comment that carries a link to the outside source of a constraint we cannot change, or a doc comment "
        "inside what the project declares as its published API; put what any other comment would say into a name, "
        "type, test, or check instead. Create no document file unless this work order asks for it.",
        "",
        f"## Objective\n{worknode['request']['objective']}",
        "",
    ]
    if rebuild_of:
        lines += ["## Rebuild",
                  f"Your base already holds this WorkNode's earlier landing ({rebuild_of}): your first commit puts this "
                  "WorkNode's own items back as its first build's checks commit had them, stubs that compile for the "
                  "items it added and the bodies they had before its first landing for the items it changed, so each "
                  "`changes` check fails there for its stated reason and each `stays` check passes.", ""]
    lines += [
        "## Acceptance items (write each check first as a test function named exactly as its check id, in your first "
        "commit" + skip + ")",
        "Red first: your first commit (the checks commit) adds the checks and a neutral stub that compiles for each item "
        "this WorkNode adds; an item that already exists on the base keeps its base body there, and your change to it "
        "comes in later commits. On that commit each `changes` check fails for its stated reason (Fails on the base "
        "because), and each `stays` check passes, as on the base.",
    ]
    for item in worknode["acceptance_items"]:
        lines += [
            f"### {item['item_id']} (from {', '.join(item['source_acceptance_unit_ids'])})",
            f"Action: {item['action']}",
            f"Result: {item['result']}",
            f"Second look: {item['second_look']}",
            f"Still works: {item['still_works']}",
        ] + [line for check in item_checks(item) for line in lines_of(check)]
    journeys = journeys_of(worknode)
    if journeys:
        lines += ["", "## Journeys (whole flows across WorkNodes; write each check first, as for an item" + skip + ")"]
        for journey in journeys:
            lines += [f"### {journey.get('journey_id')} (WorkNodes {', '.join(journey.get('worknode_ids') or [])})",
                      f"Action: {journey.get('action')}",
                      f"Result: {journey.get('result')}",
                      f"Second look: {journey.get('second_look')}"]
            if journey.get("check"):
                lines += lines_of(journey["check"])
    request = worknode["request"]
    lines += [
        "",
        "## Where you write",
        "Write only inside: " + ", ".join(request["write_set_candidates"]),
        "Completion commands: " + "; ".join(kept_commands(worknode, deferred)),
        (f"Fleet build: run every build and test command, these completion commands included, through the fleet build "
         f"command `{fleet_build}`, and name no host." if fleet_build else
         "Fleet build: every build and test command, these completion commands included, runs through the fleet build "
         "command, never on a host you pick; name no host."),
        "Build with this WorkNode's own CARGO_TARGET_DIR: a target folder shared with another worktree reuses another "
        "WorkNode's library and gives false results both ways.",
    ]
    entries = registrations(worknode)
    if entries:
        lines += ["", "## Registration lines (registers_in)",
                  "The coordinator's commits (the set's setup commit, or the dispatch commit) put these exact lines on the "
                  "base before you start. You change nothing in these files; the gate fails any change to one."]
        for file, line in entries:
            lines += [f"- `{file}`:", "```rust", str(line), "```"]
    lines += fixture_copy_lines(sorted({fixture["path"] for _, check in worknode_checks(worknode)
                                        for fixture in valid_fixtures(check)}))
    if worknode.get("interface"):
        lines += ["", "## Interface (exact names and signatures; other WorkNodes call them)"]
        lines += [f"- `{entry}`" for entry in worknode["interface"]]
    if worknode.get("uses"):
        lines += ["", "## Uses (call these; never write them again)",
                  "Import each name by its name or an alias, never by a glob (`use path::*`)."]
        lines += [f"- `{entry['name']}`" + (f" from `{entry['from']}`" if entry.get("from") else "") + f": {entry['why']}"
                  for entry in worknode["uses"]]
    if worknode.get("t3_refs"):
        lines += ["", "## T3 references (t3_refs)"]
        lines += [f"- `{ref}`" for ref in worknode["t3_refs"]]
        if worknode["t3_refs"] == [T3_CONTRACT_ONLY]:
            lines.append("Every T3-tagged unit here is contract-only: this WorkNode writes contract code only, so no T3 "
                         "reference applies.")
        else:
            lines.append("Each key names a T3 reference by its area and digest; the context's T3 areas section gives its "
                         "folder. Cover each failure case a reference lists for your units with a check, unless the "
                         "reference says PuppetMaster does it differently. T3's tests are scenarios to translate, not "
                         "answers. Code translated from T3 keeps T3's license notice.")
    screen = (worknode.get("context") or {}).get("screen")
    if isinstance(screen, dict):
        lines += ["", "## Screen (pmconcept7)",
                  f"- Screen: {screen.get('pm7_screen')}, concept revision {screen.get('pm7_revision')}",
                  f"- Source page: {screen.get('source_page')}",
                  "- Screenshots: " + (", ".join(screen.get("screenshots") or []) or "none"),
                  f"- Theme: {screen.get('theme')}; window {screen.get('window')}",
                  f"- Look: {screen.get('look') or 'not stated (the catalogue matches a shot by its look id)'}",
                  f"- Test data: {screen.get('test_data')}"]
    lines += design_lines(worknode, folder, catalogue) + design_brief_lines(worknode, folder) + wiring_lines(worknode)
    guide = fixture_guide(folder, worknode) if folder else []
    if guide:
        lines += ["", "## Fixture guide"] + guide
    lines += token_lines(worknode)
    lines += time_lines(worknode, [check for _, check in worknode_checks(worknode)])
    built = [check for _, check in worknode_checks(worknode) if str(check.get("check_id")) not in deferred]
    if built:
        lines += ["", "## Patches (under `.pmb/`; they never land)"] + patch_lines(worknode, built)
    lines += [
        "",
        "## Assumptions",
    ]
    lines += [f"- {item['key']}: {item['value']}" for item in worknode["assumptions"]] or ["- none"]
    left = [part for part in worknode.get("unit_parts", []) if part["coverage"] == "part"]
    split_findings = [finding for finding in worknode["findings"] if finding["kind"] == "split_or_merge"]
    if left or split_findings:
        lines += ["", "## Not built here (other WorkNodes build it; do not start it)"]
        lines += [f"- {part['plan_unit_id']}: {part['leftover']}" for part in left]
        lines += [f"- {finding['plan_unit_id']}: {finding['text']}" for finding in split_findings]
    lines += small_file_lines(index.root, small_files(index.root, worknode))
    open_findings = [finding for finding in worknode["findings"]
                     if finding["disposition"] == "build_time" and finding["kind"] != "split_or_merge"]
    if open_findings:
        lines += ["", "## Open points the plan does not settle (stop and report; never guess)"]
        lines += [f"- {finding['plan_unit_id']}: {finding['text']}" for finding in open_findings]
    gaps = [finding for finding in worknode["findings"] if finding["disposition"] in MANAGING_GAP_DISPOSITIONS]
    if gaps:
        lines += ["", "## Open gaps for the managing AI (settled before the gate; not an instruction to the builder)"]
        lines += [f"- {finding['plan_unit_id']}: {finding['text']}" for finding in gaps]
    lines += ["", brief_context(context_text, worknode)]
    return "\n".join(lines)


def given_receipt(path: Path, worknode: dict[str, Any], flag: str,
                  base_commit: str | None = None) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return None, [f"{flag} {path} cannot be read as JSON ({type(error).__name__})"]
    if not isinstance(receipt, dict):
        return None, [f"{flag} {path} is not a binding receipt (a JSON object)"]
    problems = []
    if receipt.get("worknode_id") != worknode["worknode_id"]:
        problems.append(f"{flag} {path} names WorkNode {receipt.get('worknode_id')}, not {worknode['worknode_id']}")
    sha, generation = content_sha256(worknode), worknode.get("generation", 0)
    folder = path.parent.parent
    lineage = content_lineage(lineage_folders(folder), worknode["worknode_id"], sha, generation, folder)
    if receipt.get("content_sha256") not in lineage:
        problems.append(f"{flag} {path} names content_sha256 {receipt.get('content_sha256')}, not this WorkNode's "
                        f"{sha} or a content its links lead back from")
    elif not lineage.holds(receipt.get("content_sha256"), receipt.get("generation", 0)):
        problems.append(f"{flag} {path} names content_sha256 {str(receipt.get('content_sha256'))[:12]} at generation "
                        f"{receipt.get('generation', 0)}, which is not a (content, generation) node on this WorkNode's "
                        f"lineage from {sha[:12]} at generation {generation}; the lineage walks exact nodes")
    if receipt.get("dispatch") is not True:
        problems.append(f"{flag} {path} is not a dispatch binding receipt (its dispatch is not true): the gate's bind lists "
                        "no deferred checks; the coordinator's bind --landed at dispatch writes the receipt a brief reads")
    match = RECEIPT_NAME.fullmatch(path.name)
    if match is None:
        problems.append(f"{flag} {path}: a binding receipt given by path keeps its canonical name "
                        "<content_sha256>.g<generation>.<base commit>.<n>.json, and the reader checks its payload against "
                        f"that name; {path.name} is not one")
    else:
        if match["sha"] != receipt.get("content_sha256"):
            problems.append(f"{flag} binding receipt {path} is named for content_sha256 {match['sha'][:12]}, but its "
                            f"payload records {str(receipt.get('content_sha256'))[:12]}")
        trouble = receipt_name_trouble(path, receipt) if receipt.get("dispatch") is True else None
        if trouble:
            problems.append(f"{flag} {trouble}")
    if base_commit is not None and receipt.get("dispatch") is True and receipt.get("base_commit") != base_commit:
        problems.append(f"{flag} {path} records base_commit {receipt.get('base_commit')}, not the attempt's exact base "
                        f"{base_commit} (the HEAD of --base-root); the current dispatch receipt is the one bind --landed "
                        "wrote at that base, and an earlier one is read only as a predecessor")
    return receipt, problems


def landed_attempt(path: Path, worknode: dict[str, Any], lineage: Lineage) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return None, [f"--landed-attempt {path} cannot be read as JSON ({type(error).__name__})"]
    attempt = receipt.get("checks_attempt") if isinstance(receipt, dict) else None
    if not isinstance(attempt, dict) or receipt.get("command") != "brief" or not isinstance(attempt.get("credits"), list):
        return None, [f"--landed-attempt {path} is not a checks attempt's brief receipt (command brief whose checks_attempt "
                      "holds credits), which names each check that attempt wrote and the inputs it ran against"]
    problems = []
    if receipt.get("worknode_id") != worknode["worknode_id"]:
        problems.append(f"--landed-attempt {path} names WorkNode {receipt.get('worknode_id')}, not "
                        f"{worknode['worknode_id']}")
    if not lineage.holds(receipt.get("content_sha256"), receipt.get("generation", 0)):
        problems.append(f"--landed-attempt {path} names content_sha256 {str(receipt.get('content_sha256'))[:12]} at "
                        f"generation {receipt.get('generation', 0)}, which is not a (content, generation) node on this "
                        "WorkNode's lineage")
    return receipt, problems


def check_inputs(receipt: dict[str, Any], check_id: str) -> list[dict[str, Any]]:
    found: dict[str, Any] = {}
    for row in receipt.get("surfaces") or []:
        if not isinstance(row, dict):
            continue
        if row.get("surface") == "reached_rule" and check_id in map(str, row.get("check_ids") or []):
            found.update({str(enforcer.get("worknode_id")): enforcer.get("commit")
                          for enforcer in row.get("enforcers") or [] if isinstance(enforcer, dict)})
            if row.get("route") in ("base", "base_and_enforcer_builds"):
                found[f"base {row.get('base_module')}"] = row.get("commit")
        elif row.get("surface") == "journey" and str(row.get("check_id")) == check_id:
            found.update({str(entry.get("worknode_id")): entry.get("commit")
                          for entry in row.get("commits") or [] if isinstance(entry, dict)})
    return [{"input": key, "commit": found[key]} for key in sorted(found)]


def credited_checks(current: dict[str, Any], landed: list[tuple[Path, dict[str, Any]]]) -> dict[str, str]:
    skip: dict[str, str] = {}
    for path, receipt in landed:
        for credit in receipt["checks_attempt"]["credits"]:
            if not isinstance(credit, dict):
                continue
            check_id = str(credit.get("check_id"))
            now, then = check_inputs(current, check_id), credit.get("inputs") or []
            if now == then:
                skip[check_id] = f"credited by the landed checks attempt {path.name} for the same final inputs"
            elif [row.get("input") for row in now] == [row.get("input") for row in then if isinstance(row, dict)]:
                skip.setdefault(check_id, f"credited by the landed checks attempt {path.name}; a landed input changed "
                                          "since, which is a fresh run the coordinator makes, not a new test")
    return skip


def check_owners(worknode: dict[str, Any]) -> dict[str, tuple[dict[str, Any], dict[str, Any] | None]]:
    owners: dict[str, tuple[dict[str, Any], dict[str, Any] | None]] = {}
    for item in worknode.get("acceptance_items", []):
        for check in item_checks(item):
            owners.setdefault(str(check.get("check_id")), (check, item))
    for journey in journeys_of(worknode):
        if journey.get("check"):
            owners.setdefault(str(journey["check"].get("check_id")), (journey["check"], dict(journey, journey=True)))
    return owners


def landed_interface(worknode_id: str, commit: Any, files: dict[str, dict[str, Any]]) -> tuple[list[str], list[str]]:
    source = files.get(worknode_id)
    head = f"  - {worknode_id} at {commit}"
    if source is None or not source.get("path"):
        return [head], [f"the current binding receipt's read_files names no file for {worknode_id}, so its interface "
                        "lines cannot be read; bind again with its file in --worknodes"]
    path = Path(str(source["path"]))
    found = sha256_file(path) if path.is_file() else None
    if found != source.get("sha256"):
        return [head], [f"{worknode_id}'s file {path} has sha256 {found or '(no file)'} now, not the "
                        f"{source.get('sha256')} the current binding receipt names; bind again on the current files"]
    if source.get("read_as") == "skeleton":
        return [head + f", read from its skeleton {path}, which carries no interface lines"], []
    interface = json.loads(path.read_text(encoding="utf-8")).get("interface") or []
    return [head + f", interface from {path}:"] + [f"    - `{line}`" for line in interface] + (
        [] if interface else ["    - (its file has no interface lines)"]), []


def attempt_run_lines(check_id: str, current: dict[str, Any]) -> tuple[list[str], list[str]]:
    files = {str(row.get("worknode_id")): row for row in current.get("read_files") or [] if isinstance(row, dict)}
    lines: list[str] = []
    problems: list[str] = []
    shown: set[str] = set()
    for surface in current.get("surfaces") or []:
        if surface.get("surface") == "reached_rule" and surface.get("side") == "outside" and check_id in (
                surface.get("check_ids") or []):
            label = (f"- {surface.get('contract_unit_id')} "
                     + rule_named(surface.get("rule"), str(surface.get("rule_surface") or surface.get("contract_unit_id")),
                                  surface.get("contract_unit_id"), surface.get("surface_ref")))
            if surface.get("route") == "base":
                lines.append(f"{label}: the base at {surface.get('commit')}, base_module `{surface.get('base_module')}`")
                continue
            if surface.get("route") == "base_and_enforcer_builds":
                lines.append(f"{label}: both routes; the test calls each directly, and keeps the base route")
                lines.append(f"  - the base at {surface.get('commit')}, base_module `{surface.get('base_module')}`, "
                             f"certified surface {surface.get('rule_surface') or surface.get('contract_unit_id')}")
            else:
                lines.append(f"{label}: its enforcers' landed builds")
            rows = [(str(row.get("worknode_id")), row.get("commit")) for row in surface.get("enforcers") or []]
        elif surface.get("surface") == "journey" and surface.get("check_id") == check_id:
            lines.append(f"- journey {surface.get('journey_id')}: the listed WorkNodes' landed builds")
            rows = [(str(row.get("worknode_id")), row.get("commit")) for row in surface.get("commits") or []]
        else:
            continue
        for other, commit in rows:
            if other in shown:
                lines.append(f"  - {other} at {commit} (interface above)")
                continue
            shown.add(other)
            found, trouble = landed_interface(other, commit, files)
            lines += found
            problems += trouble
    return lines or ["- (the current binding receipt names no build this check runs against)"], problems


def outside_check_ids(worknode: dict[str, Any]) -> set[str]:
    return {str(check_id) for entry in reach_entries(worknode) if reach_side(entry) == "outside"
            for rule in entry.get("rules") or [] if isinstance(rule, dict) for check_id in rule.get("check_ids") or []}


BASE_ROUTE_LINE = ("While a rule's base route stands (base_module), its check also calls the base module's surface "
                   "directly, as the base commit holds it, beside each enforcer's.")
HUMAN_ONLY_LINE = ("A check of a human_only rule applies its disposition first: it observes only the boundary and lifecycle "
                   "the plan permits for the protected action, with that narrower credit, and never calls inside it.")
OUTSIDE_ATTEMPT_LINES = [
    "An outside check calls each enforcer's surface directly, never through this WorkNode's code, and never reuses the "
    "enforcer's tests.",
    "It sits in this WorkNode's integration test file (`crates/<crate>/tests/<target>.rs`, or its module under "
    "`crates/<crate>/tests/<program>/`), never in a `#[cfg(test)]` module under `src/`.",
    "Change no `Cargo.toml`: when this WorkNode's crate does not depend on an enforcer's crate, the coordinator's "
    "dispatch commit adds it to `[dev-dependencies]`."]


def attempt_due(first: dict[str, Any], current: dict[str, Any], skip: dict[str, str]) -> list[str]:
    left = set(deferred_ids(current, "waiting")) | set(skip)
    return [check_id for check_id in dict.fromkeys(deferred_ids(first) + deferred_ids(current, "ready") + [
        str(entry.get("check_id")) for entry in current.get("recheck") or [] if isinstance(entry, dict)])
        if check_id not in left]


def render_checks_attempt(worknode: dict[str, Any], first: dict[str, Any], current: dict[str, Any],
                          fleet_build: str | None = None, folder: Path | None = None,
                          root: Path | None = None, skip: dict[str, str] | None = None) -> tuple[str, list[str]]:
    owners = check_owners(worknode)
    skip = skip or {}
    waiting = deferred_ids(current, "waiting")
    listed = [entry for entry in first.get("deferred_checks") or []
              if isinstance(entry, dict) and str(entry.get("check_id")) not in waiting + list(skip)]
    listed += [entry for entry in current.get("deferred_checks") or [] if isinstance(entry, dict)
               and entry.get("state") == "ready" and str(entry.get("check_id")) not in skip
               and str(entry.get("check_id")) not in deferred_ids({"deferred_checks": listed})]
    rechecks = [entry for entry in current.get("recheck") or []
                if isinstance(entry, dict) and str(entry.get("check_id")) not in waiting + list(skip)]
    problems = [f"--checks-attempt lists deferred check {entry.get('check_id')}, which is no check of "
                f"{worknode['worknode_id']}" for entry in listed if str(entry.get("check_id")) not in owners]
    problems += [f"--bind-receipt lists recheck {entry.get('check_id')}, which is no check of {worknode['worknode_id']}"
                 for entry in rechecks if str(entry.get("check_id")) not in owners]
    reasons: dict[str, list[str]] = {}
    for entry in listed:
        if str(entry.get("check_id")) in owners and entry.get("omitted_before"):
            reasons.setdefault(str(entry.get("check_id")), []).append(
                f"Left out of an earlier build because: {entry['omitted_before']}; ready now because: "
                f"{entry.get('reason')}")
        elif str(entry.get("check_id")) in owners:
            reasons.setdefault(str(entry.get("check_id")), []).append(f"Deferred at dispatch because: {entry.get('reason')}")
    for entry in rechecks:
        if str(entry.get("check_id")) in owners:
            reasons.setdefault(str(entry.get("check_id")), []).append(
                f"Rewritten because: {entry.get('rule')} on surface {entry.get('surface')}"
                + (f" at surface_ref {entry['surface_ref']!r}" if entry.get("surface_ref") else "")
                + f" has new enforcers {', '.join(map(str, entry.get('new_enforcers') or []))}, which the check's test was "
                "not written against")
    ids = list(reasons)
    deferred = [{"check_id": check_id} for check_id in ids]
    lines = [f"# Checks attempt for {worknode['worknode_id']}: {worknode['title']}", "",
             "Do not register on pm-mail or read the Inbox folder, do not look up your thread id, and never print "
             "environment variables, tokens or credentials: this task needs none of them.", "",
             "Write no comment or unprinted docstring in any program, script, or test, in any language, except a license "
             "header, a comment that carries a link to the outside source of a constraint we cannot change, or a doc "
             "comment inside what the project declares as its published API; put what any other comment would say into "
             "a name, type, test, or check instead. Create no document file unless this work order asks for it.", "",
             "## Objective",
             f"Write the tests of the checks deferred from this WorkNode's build or due a rewrite ({', '.join(ids)}), "
             "against the landed builds named under each. This WorkNode has landed; its content and generation do not "
             "change." + (f" Still waiting, for a later checks attempt, and not written now: {', '.join(waiting)}."
                          if waiting else "")
             + "".join(f" Not written again: {check_id}, {why}." for check_id, why in sorted(skip.items())
                       if check_id in owners), "",
             "## Deferred checks (write each as a test function named exactly as its check id; each passes on the base, "
             "which holds every needed landed commit)"]
    for entry in deferred:
        check, owner = owners[str(entry.get("check_id"))]
        if owner and owner.get("journey"):
            lines += [f"### {owner.get('journey_id')} (WorkNodes {', '.join(owner.get('worknode_ids') or [])})",
                      f"Action: {owner.get('action')}", f"Result: {owner.get('result')}",
                      f"Second look: {owner.get('second_look')}"]
        elif owner:
            lines += [f"### {owner['item_id']} (from {', '.join(owner['source_acceptance_unit_ids'])})",
                      f"Action: {owner['action']}", f"Result: {owner['result']}", f"Second look: {owner['second_look']}",
                      f"Still works: {owner['still_works']}"]
        lines += check_lines(check)
        lines += reasons[str(entry.get("check_id"))]
        found, trouble = attempt_run_lines(str(entry.get("check_id")), current)
        lines += ["Runs against:"] + found
        problems += trouble
    request = worknode["request"]
    tests = [str(path) for path in request.get("write_set_candidates") or [] if "tests" in Path(str(path)).parts]
    changes = [str(entry.get("check_id")) for entry in deferred
               if owners[str(entry.get("check_id"))][0].get("loop_kind") == "changes"]
    listed_checks = [owners[check_id][0] for check_id in ids]
    if outside_check_ids(worknode) & set(ids):
        lines += ["", "## Outside checks (" + ", ".join(check_id for check_id in ids
                                                       if check_id in outside_check_ids(worknode)) + ")"]
        lines += OUTSIDE_ATTEMPT_LINES
        if any(surface.get("surface") == "reached_rule" and surface.get("route") in ("base", "base_and_enforcer_builds")
               and set(map(str, surface.get("check_ids") or [])) & set(ids) for surface in current.get("surfaces") or []
               if isinstance(surface, dict)):
            lines.append(BASE_ROUTE_LINE)
        if any(rule.get("disposition") == "human_only" and set(map(str, rule.get("check_ids") or [])) & set(ids)
               for entry in reach_entries(worknode) if reach_side(entry) == "outside"
               for rule in entry.get("rules") or [] if isinstance(rule, dict)):
            lines.append(HUMAN_ONLY_LINE)
    lines += ["", "## Where you write",
              "Write only inside: " + (", ".join(tests) or "(the write set names no file under a tests/ folder)"),
              "No product code changes in this attempt: write only these test files and the patches under `.pmb/`, "
              "which never land."]
    fixtures = sorted({fixture["path"] for check in listed_checks for fixture in valid_fixtures(check)})
    lines += fixture_copy_lines(fixtures)
    if registrations(worknode):
        lines.append("This WorkNode's registers_in lines are already on the base; you change nothing in those files.")
    lines += ["Completion commands: " + "; ".join(dict.fromkeys(
                  str(owners[check_id][0].get("completion_command")) for check_id in ids)),
              (f"Fleet build: run every build and test command, these completion commands included, through the fleet "
               f"build command `{fleet_build}`, and name no host." if fleet_build else
               "Fleet build: every build and test command, these completion commands included, runs through the fleet "
               "build command, never on a host you pick; name no host."),
              "Build with this WorkNode's own CARGO_TARGET_DIR: a target folder shared with another worktree reuses "
              "another WorkNode's library and gives false results both ways."]
    guide = fixture_guide(folder, worknode, fixtures) if folder and fixtures else []
    if guide:
        lines += ["", "## Fixture guide"] + guide
    lines += token_lines(worknode)
    lines += time_lines(worknode, listed_checks)
    if root is not None:
        lines += small_file_lines(root, small_files(root, worknode))
    lines += ["", "## Patches (under `.pmb/`; they never land)"]
    lines += patch_lines(worknode, [owners[check_id][0] for check_id in ids])
    if changes:
        lines.append(f"- `.pmb/stub.patch`: puts this WorkNode's own items back as its first build's checks commit had "
                     "them (neutral stubs that compile for the items it added, the bodies they had before its first "
                     "landing for the items it changed) and changes nothing else; each `changes` check "
                     f"({', '.join(changes)}) must fail on a copy of the base with it applied, for its stated reason (Fails "
                     "on the base because). A failure by compile error or stub panic counts as not red.")
    lines += ["", "## Runs the coordinator makes",
              "- On the base, which holds every needed landed commit: each check passes.",
              "- On each check's broken copy (the base with `.pmb/broken/<check id>.patch` applied): that check fails."]
    if changes:
        lines.append(f"- On a throwaway copy of the base with `.pmb/stub.patch` applied: each `changes` check "
                     f"({', '.join(changes)}) fails for its stated reason; the receipt keeps the patch's sha256, the "
                     "command, the exit code and the failing assertion, and the coordinator's reviewer confirms the patch "
                     "only puts back this WorkNode's own items.")
    lines.append("The adversary does not apply, since no product code changes.")
    return "\n".join(lines), problems


def scout_diff(left_dir: Path, right_dir: Path) -> dict[str, Any]:
    report: dict[str, Any] = {"changed": [], "same": []}
    for left_path in sorted(left_dir.glob("WN-*.json")):
        right_path = right_dir / left_path.name
        if not right_path.exists():
            report["changed"].append({"worknode_id": left_path.stem, "why": ["missing in second set"]})
            continue
        left = json.loads(left_path.read_text(encoding="utf-8"))
        right = json.loads(right_path.read_text(encoding="utf-8"))
        reasons = []
        left_items = {tuple(item["source_acceptance_unit_ids"]): item for item in left["acceptance_items"]}
        right_items = {tuple(item["source_acceptance_unit_ids"]): item for item in right["acceptance_items"]}
        if set(left_items) != set(right_items):
            reasons.append("different acceptance sources")
        for key in set(left_items) & set(right_items):
            for line in ("action", "result", "second_look"):
                ratio = difflib.SequenceMatcher(None, left_items[key][line], right_items[key][line]).ratio()
                if ratio < 0.8:
                    reasons.append(f"{left_items[key]['item_id']} {line} differs ({ratio:.2f})")
        if set(left["request"]["write_set_candidates"]) != set(right["request"]["write_set_candidates"]):
            reasons.append("write set differs")
        if {item["key"] for item in left["assumptions"]} != {item["key"] for item in right["assumptions"]}:
            reasons.append("assumptions differ")
        (report["changed"] if reasons else report["same"]).append(
            {"worknode_id": left["worknode_id"], "why": reasons} if reasons else left["worknode_id"])
    return report


def assumption_index(paths: list[Path]) -> dict[str, list[str]]:
    keys: dict[str, list[str]] = collections.defaultdict(list)
    for path in paths:
        worknode = json.loads(path.read_text(encoding="utf-8"))
        for assumption in worknode["assumptions"]:
            keys[assumption["key"]].append(worknode["worknode_id"])
        for ref in worknode["decision_records"]:
            keys[f"decision:{ref['decision_id']}"].append(worknode["worknode_id"])
    return {key: sorted(set(value)) for key, value in sorted(keys.items())}


def percentile(values: list[int], share: float) -> int:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))] if ordered else 0


def plan_items(index: PlanIndex, plan: dict[str, Any]) -> int:
    if plan.get("acceptance") is not None:
        return len(plan["acceptance"])
    return sum(unit_items(index, unit_id) for unit_id in plan["units"])


def product_parts(index: PlanIndex, by: str, docs: list[str] | None) -> dict[tuple[str, ...], list[str]]:
    parts: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
    for unit_id in sorted(index.units, key=index.order.__getitem__):
        unit = index.units[unit_id]
        if index.kind(unit_id) != "product" or index.build_role(unit_id) == "contract" or (
                docs and unit["owner_doc"] not in docs):
            continue
        key = (unit["owner_doc"],) if by == "doc" else (unit["owner_doc"], unit["context_scope"] or "")
        parts[key].append(unit_id)
    return parts


def count_worknodes(index: PlanIndex, by: str, limits: dict[str, int], threshold: float,
                    docs: list[str] | None) -> dict[str, Any]:
    parts = product_parts(index, by, docs)
    product = [unit_id for units in parts.values() for unit_id in units]
    scope = {"set": "S1", "parts": [{"part_id": "/".join(key), "kind": "core", "select": {"units": units}}
                                    for key, units in parts.items()],
             "limits": limits, "template_threshold": threshold}
    planned, _ = group_scope(index, scope)
    sizes = [len(plan["units"]) for plan in planned]
    chars = [index.text_cost.deduped(plan["units"]) for plan in planned]
    items = [plan_items(index, plan) for plan in planned]
    per_doc: dict[str, int] = collections.Counter(index.units[plan["units"][0]]["owner_doc"] for plan in planned)
    criteria = collections.Counter(index.criteria_state(unit_id) for unit_id in product)
    return {
        "by": by, "limits": limits, "template_threshold": threshold, "product_units": len(product),
        "criteria_states": dict(criteria), "parts": len(parts), "worknodes": len(planned),
        "units_split_by_items": len({plan["units"][0] for plan in planned if plan.get("acceptance") is not None}),
        "native_gated_worknodes": sum(bool(plan.get("native_gate")) for plan in planned),
        "worknodes_split_out_to_break_cycles": sum(bool(plan.get("split_from")) for plan in planned),
        "items_per_worknode": {"median": percentile(items, 0.5), "p90": percentile(items, 0.9), "max": max(items or [0]),
                               "total": sum(items)},
        "units_per_worknode": {"median": percentile(sizes, 0.5), "p10": percentile(sizes, 0.1),
                               "p90": percentile(sizes, 0.9), "mean": round(sum(sizes) / max(len(sizes), 1), 1)},
        "worknodes_under_5_units": sum(size < 5 for size in sizes),
        "units_in_worknodes_under_5": sum(size for size in sizes if size < 5),
        "deduped_chars": {"median": percentile(chars, 0.5), "p90": percentile(chars, 0.9), "max": max(chars or [0])},
        "worknodes_over_soft_cap": sum(value > limits["max_chars"] for value in chars),
        "worknodes_with_deferred_units": sum(any(unit_id in index.deferrals for unit_id in plan["units"])
                                             for plan in planned),
        "worknodes_with_gui_units": sum(any(index.units[unit_id]["gui_related"] for unit_id in plan["units"])
                                        for plan in planned),
        "per_doc": dict(per_doc.most_common()),
    }


DEPTH_BANDS = ((0, "0"), (1, "1-5"), (6, "6-15"), (16, "16-30"), (31, "31+"))


def depth_band(depth: int | None) -> str:
    if depth is None:
        return "none"
    return [label for low, label in DEPTH_BANDS if depth >= low][-1]


def items_band(count: int) -> str:
    return "1" if count <= 1 else ("2-3" if count <= 3 else ("4-8" if count <= 8 else "9+"))


def doc_slug(owner_doc: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", Path(owner_doc).stem.lower()).strip("_")


def sample_kind(index: PlanIndex, units: list[str]) -> str:
    if any(unit_id in index.deferrals for unit_id in units):
        return "deferred"
    if sum(bool(index.units[unit_id]["gui_related"]) for unit_id in units) * 2 > len(units):
        return "screen"
    if all(index.units[unit_id]["owner_doc"] == "Plans/storage-plan.md" for unit_id in units):
        return "storage"
    return "core"


def draw_sample(index: PlanIndex, size: int, seed: int, map_path: Path | None, by: str, limits: dict[str, int],
                threshold: float) -> tuple[dict[str, Any], dict[str, Any]]:
    mapped: dict[str, dict[str, Any]] = {}
    if map_path:
        for _, line in jsonl_records(map_path):
            row = json.loads(line)
            mapped[row["unit"]] = row
    parts = product_parts(index, by, None)
    planned, _ = group_scope(index, {"set": "ALL", "parts": [
        {"part_id": "/".join(key), "kind": "core", "select": {"units": units}} for key, units in parts.items()],
        "limits": limits, "template_threshold": threshold})
    homes: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for plan in planned:
        if plan.get("native_gate"):
            continue
        for unit_id in plan["units"]:
            homes[unit_id].append(plan)
    product = [unit_id for units in parts.values() for unit_id in units]
    pending = {unit_id for unit_id in product if mapped.get(unit_id, {}).get("changes")}
    eligible = [unit_id for unit_id in product if unit_id not in pending]

    def traits(unit_id: str) -> dict[str, Any]:
        unit = index.units[unit_id]
        return {"gui": bool(unit["gui_related"]), "criteria": index.criteria_state(unit_id),
                "risky": bool(RISKY_TEXT.search(index.text(unit_id))),
                "depth": depth_band(mapped.get(unit_id, {}).get("depth")), "items": items_band(unit_items(index, unit_id))}

    described = {unit_id: traits(unit_id) for unit_id in eligible}
    ordered = sorted(eligible, key=lambda unit_id: (
        described[unit_id]["gui"], described[unit_id]["criteria"], described[unit_id]["risky"],
        described[unit_id]["depth"], described[unit_id]["items"], index.units[unit_id]["owner_doc"], index.order[unit_id]))
    chooser = random.Random(seed)
    step = len(ordered) / size
    start = chooser.random() * step
    picks = [ordered[int(start + position * step)] for position in range(size)]
    chosen: dict[tuple[str, ...], dict[str, Any]] = {}
    rows = []
    for unit_id in picks:
        home = chooser.choice(homes[unit_id])
        key = tuple(home["units"])
        group = chosen.setdefault(key, {"units": list(home["units"]), "sampled": [], "pieces": len(home["pieces"]),
                                        "items": sum(plan_items(index, plan) for plan in homes[unit_id]
                                                     if plan["units"] == home["units"])})
        group["sampled"].append(unit_id)
        rows.append({"plan_unit_id": unit_id, "owner_doc": index.units[unit_id]["owner_doc"], **described[unit_id],
                     "depth_value": mapped.get(unit_id, {}).get("depth"), "acceptance_items": unit_items(index, unit_id),
                     "worknode_units": len(home["units"]), "worknode_pieces": len(home["pieces"])})

    def spread(unit_ids: list[str]) -> dict[str, dict[str, int]]:
        return {trait: dict(sorted(collections.Counter(str(described[unit_id][trait]) for unit_id in unit_ids).items()))
                for trait in ("gui", "criteria", "risky", "depth", "items")}

    head = git_head(index.root)
    groups = sorted(chosen.values(), key=lambda group: index.order[group["units"][0]])
    sample = {
        "plan_head": head, "seed": seed, "size": size, "by": by, "limits": limits, "template_threshold": threshold,
        "map": str(map_path) if map_path else None, "product_units": len(product),
        "excluded_pending_plan_changes": len(pending), "eligible_units": len(eligible),
        "method": "systematic draw with a seeded random start over eligible product units sorted by gui, criteria "
                  "state, risky text, map depth band, acceptance item band, owner doc and plan order; each drawn unit brings the small "
                  "WorkNode it belongs to under the item cap",
        "population": spread(eligible), "drawn": spread(picks), "units": rows,
        "worknode_groups": [{"units": group["units"], "sampled_units": group["sampled"], "pieces": group["pieces"],
                             "acceptance_items": group["items"]} for group in groups],
    }
    scope = {
        "compile_id": f"sample-{head[:10]}-{seed}", "set": "D", "variant": "with_scout", "limits": limits,
        "write_set_from_drafter": True,
        "template_threshold": threshold,
        "layout": {doc: f"crates/puppet-master-core/src/{doc_slug(doc)}" for doc in sorted(
            {index.units[unit_id]["owner_doc"] for group in groups for unit_id in group["units"]})},
        "parts": [{"part_id": f"sample-{position + 1:03d}", "kind": sample_kind(index, group["units"]), "one_group": True,
                   "select": {"units": group["units"]}} for position, group in enumerate(groups)],
    }
    return sample, scope


def lookup_text(index: PlanIndex, ids: list[str], pattern: str | None, doc: str | None, limit: int) -> str:
    out: list[str] = []
    by_acceptance = {record["acceptance_unit_id"]: record for records in index.acceptance.values() for record in records}
    for wanted in ids:
        if wanted in by_acceptance:
            record = by_acceptance[wanted]
            out.append(f"{wanted} (of {record['plan_unit_id']}): {record['criterion']}")
            continue
        if wanted not in index.units:
            out.append(f"{wanted}: unknown id")
            continue
        unit = index.units[wanted]
        out.append(f"### {wanted} ({unit['owner_doc']}, {unit['unit_type']}, status {unit['status']}, kind "
                   f"{index.kind(wanted)}, criteria {index.criteria_state(wanted)})")
        out.append(index.text(wanted).strip())
        out.append("Acceptance units:")
        out.extend(f"- {record['acceptance_unit_id']}{' (boilerplate)' if is_boilerplate(record['criterion']) else ''}"
                   f"{' (retired)' if historical_label(record['criterion']) else ''}: "
                   f"{record['criterion']}" for record in index.acceptance[wanted])
        if wanted in index.deferrals:
            out.append(f"Deferral item: {index.deferrals[wanted]['item_id']}")
        out.append(f"depends_on: {', '.join(unit['depends_on']) or 'none'}")
        out.append(f"named in its text: {', '.join(sorted(index.mentions[wanted] - set(unit['depends_on']))) or 'none'}")
        out.append("")
    if pattern:
        expression = re.compile(pattern)
        found = 0
        for unit_id in sorted(index.units, key=index.order.__getitem__):
            if doc and Path(index.units[unit_id]["owner_doc"]).name != Path(doc).name:
                continue
            for line in index.text(unit_id).splitlines():
                if expression.search(line):
                    out.append(f"{unit_id} ({index.units[unit_id]['owner_doc']}, {index.kind(unit_id)}): {line.strip()[:240]}")
                    found += 1
                    break
            if found >= limit:
                out.append(f"stopped at {limit} units; narrow the pattern or pass --doc")
                break
    return "\n".join(out)


REGISTRATION_BODY = re.compile(r"(pub(?:\(crate\))? )?mod ([A-Za-z_][A-Za-z0-9_]*);")
VISIBILITY_RANK = {"": 0, "pub(crate)": 1, "pub": 2}
CLOCK_SEAM_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)+")


def parse_registration(line: str) -> tuple[bool, str, str] | None:
    if not isinstance(line, str) or not REGISTRATION_LINE.fullmatch(line):
        return None
    tested = line.startswith("#[cfg(test)]\n")
    match = REGISTRATION_BODY.fullmatch(line.split("\n")[-1])
    return (tested, (match.group(1) or "").strip(), match.group(2)) if match else None


def registration_text(tested: bool, visibility: str, name: str) -> str:
    return ("#[cfg(test)]\n" if tested else "") + (f"{visibility} " if visibility else "") + f"mod {name};"


def declared_module_file(entry_file: str, name: str, rule: ParentRule) -> list[str]:
    folder = str(Path(entry_file).parent.as_posix())
    stem = Path(entry_file).name
    if rule.place(entry_file).get("root"):
        under = folder
    else:
        under = f"{folder}/{stem[:-3]}"
    return [f"{under}/{name}.rs", f"{under}/{name}/mod.rs"]


def registration_blocks(lines: list[str]) -> list[tuple[int, int, str]]:
    return [(declaration["start"], declaration["line"], declaration["name"])
            for declaration in top_declarations("\n".join(lines))]


def insert_registrations(original: str, entries: list[tuple[str, str]]) -> str:
    newline = "\r\n" if "\r\n" in original else "\n"
    kept = re.findall(r"[^\n]*\n|[^\n]+\Z", original)
    lines = [line.rstrip("\r\n") for line in kept]
    for name, line in sorted(entries):
        blocks = registration_blocks(lines)
        later = [start for start, _, other in blocks if other > name]
        if later:
            position = later[0]
        elif blocks:
            position = blocks[-1][1] + 1
        else:
            position = 0
            while position < len(lines) and (lines[position].startswith(("#![", "//!")) or (
                    position and not lines[position].strip() and lines[position - 1].startswith(("#![", "//!")))):
                position += 1
        if position == len(kept) and kept and not kept[-1].endswith("\n"):
            kept[-1] += newline
        lines[position:position] = line.split("\n")
        kept[position:position] = [part + newline for part in line.split("\n")]
    return "".join(kept)


def setup_checkout(base_root: Path, paths: list[Path]) -> tuple[list[str], dict[str, Any]]:
    base = BaseView(base_root)
    documents = [(path, json.loads(path.read_text(encoding="utf-8"))) for path in paths]
    known = {worknode.get("worknode_id", path.stem): worknode for path, worknode in documents}
    problems: list[str] = []
    wanted: dict[str, dict[str, tuple[str, list[str]]]] = collections.defaultdict(dict)
    for path, worknode in documents:
        worknode_id = worknode.get("worknode_id", path.stem)
        problems += [f"{worknode_id}: {problem}" for problem in handoff_path_problems(worknode, base_root, known)]
        writes = set(worknode["request"]["write_set_candidates"]) - {FILL}
        rule = ParentRule(base, writes)
        for file, line in registrations(worknode):
            parsed = parse_registration(line or "")
            if parsed is None:
                problems.append(f"{worknode_id}: registers_in {file}: {line!r} is not a registration line")
                continue
            if not base.has(file) and file not in writes:
                trouble = rule.chain(file)
                if trouble:
                    problems.append(f"{worknode_id}: registers_in {file}: {trouble.removeprefix('its parent module ')}")
                    continue
            name = parsed[2]
            held = wanted[file].get(name)
            if held is None:
                wanted[file][name] = (line, [worknode_id])
            elif held[0] != line:
                problems.append(f"registers_in {file}: two lines for module {name}: {held[0]!r} from {', '.join(held[1])} "
                                f"and {line!r} from {worknode_id}")
            else:
                held[1].append(worknode_id)
    rule = ParentRule(base, set())
    for file, modules in wanted.items():
        text = base.text(file)
        for name, (line, owners) in modules.items():
            if text is not None and module_declared(text, name) and not on_base(file, line, base):
                problems.append(f"registers_in {file}: {', '.join(owners)} {'want' if len(owners) > 1 else 'wants'} "
                                f"{line!r}, but the base declares module {name} in another form")
    if problems:
        return problems, {}
    derived: dict[str, dict[str, str]] = collections.defaultdict(dict)

    def depth_first(item: str) -> tuple[int, str]:
        return -item.count("/"), item

    pending = sorted({file for file in wanted if not base.has(file)}, key=depth_first)
    while pending:
        file = pending.pop(0)
        lines = [line for line, _ in wanted[file].values()] + list(derived[file].values())
        parsed = [parse_registration(line) for line in lines]
        found = rule.parent(file)
        if found.get("root") and is_test_program_root(file):
            continue
        parent = (found.get("candidates") or [None])[0]
        if parent is None:
            return [f"setup: the new module file {file} has no parent on the base ({found.get('reason', 'a target root')}); "
                    "a new crate's root comes from its WorkNode, not from setup"], {}
        name = Path(file).stem
        if name in wanted.get(parent, {}) or (base.text(parent) is not None and module_declared(base.text(parent) or "", name)):
            continue
        widest = max((item[1] for item in parsed if item), key=VISIBILITY_RANK.__getitem__, default="")
        tested = bool(parsed) and all(item and item[0] for item in parsed)
        derived[parent][name] = registration_text(tested, widest, name)
        if not base.has(parent) and parent not in wanted:
            wanted[parent] = {}
            pending = sorted(set(pending) | {parent}, key=depth_first)
    written: list[dict[str, Any]] = []
    contents: dict[str, str] = {}
    for file in sorted(set(wanted) | set(derived)):
        entries = {name: line for name, (line, _) in wanted.get(file, {}).items()}
        entries.update({name: line for name, line in derived.get(file, {}).items() if name not in entries})
        try:
            original = base.exact(file)
        except UnicodeDecodeError:
            return [f"setup: {file} on the base is not UTF-8, so setup cannot add its lines byte for byte"], {}
        missing = [(name, line) for name, line in entries.items() if original is None or not on_base(file, line, base)]
        if original is None or missing:
            contents[file] = insert_registrations(original or "", missing)
        for name in entries:
            options = declared_module_file(file, name, rule)
            if not any(base.has(option) or option in wanted or option in derived for option in options):
                contents.setdefault(options[0], "")
    for file, content in sorted(contents.items()):
        target = base_root / file
        created = not target.exists()
        if created or target.read_bytes() != content.encode("utf-8"):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
            written.append({"path": file, "sha256": sha256_file(target), "created": created})
    receipt = {"command": "setup", "compiler_version": COMPILER_VERSION, "base_root": str(base_root),
               "base_commit": base.commit(), "worknodes": [{"path": str(path), "sha256": sha256_file(path)}
                                                           for path in sorted({path for path, _ in documents})],
               "written": written}
    return [], receipt


def content_sha256(document: dict[str, Any]) -> str:
    pinned = {key: value for key, value in document.items() if key not in ("status", "generation", "state_history")}
    text = json.dumps(pinned, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


UNIT_YAML = re.compile(r"(?ms)^```ya?ml[ \t]*\n(.*?)^```")


def plan_text_criteria(root: Path, unit: dict[str, Any] | None, unit_id: str) -> tuple[list[str] | None, str]:
    location = (unit or {}).get("source_location") or {}
    docs = [location.get("path") or (unit or {}).get("owner_doc")] if unit else sorted(
        path.relative_to(root).as_posix() for path in (root / "Plans").rglob("*.md"))
    claim = re.compile(rf"(?m)^plan_unit_id:\s*['\"]?{re.escape(unit_id)}['\"]?\s*$")
    for doc in docs:
        if not doc or not (root / doc).is_file():
            continue
        text = (root / doc).read_text(encoding="utf-8")
        for block in UNIT_YAML.finditer(text):
            if not claim.search(block.group(1)):
                continue
            where = f"{doc}:L{text.count(chr(10), 0, block.start()) + 1}"
            try:
                data = yaml.safe_load(block.group(1))
            except yaml.YAMLError as error:
                return None, f"{where}: its YAML block cannot be read ({type(error).__name__})"
            criteria = data.get("acceptance_criteria") if isinstance(data, dict) else None
            return [str(text) for text in criteria or []], where
    return None, f"no YAML block for {unit_id} in {', '.join(doc for doc in docs if doc) or 'Plans/'} at {root}"


def backport_check(root: Path, specs: list[str], pins: dict[str, str]) -> tuple[list[str], list[dict[str, Any]]]:
    index = PlanIndex(root, None)
    problems: list[str] = []
    report: list[dict[str, Any]] = []
    for spec in specs:
        file, _, inline = spec.partition("@")
        document = json.loads(Path(file).read_text(encoding="utf-8"))
        worknode_id = document.get("worknode_id", Path(file).stem)
        actual = content_sha256(document)
        pin = inline or pins.get(worknode_id)
        entry = {"worknode_id": worknode_id, "path": file, "content_sha256": actual, "pin": pin or None, "units": []}
        report.append(entry)
        if not pin:
            problems.append(f"{worknode_id}: no pin given (path@content_sha256 or --pins); its content_sha256 is {actual}")
            continue
        if pin != actual:
            problems.append(f"{worknode_id}: content_sha256 {actual} differs from the pin {pin}; this is not the pinned file")
            continue
        for deferred in document.get("deferred", []):
            written = [" ".join(str(text).split()) for text in deferred.get("criteria") or []]
            if not written:
                continue
            unit_id = deferred["plan_unit_id"]
            entry["units"].append(unit_id)
            unit = index.units.get(unit_id)
            text_criteria, where = plan_text_criteria(root, unit, unit_id)
            if text_criteria is None:
                problems.append(f"{worknode_id}: {unit_id}: {where}, so its criteria cannot be read from the plan text")
                continue
            plan = [" ".join(text.split()) for text in text_criteria]
            if unit is None:
                problems.append(f"{worknode_id}: {unit_id} is in the plan text at {where} but not in the plan index at {root}")
            elif [" ".join(str(text).split()) for text in unit.get("acceptance_criteria") or []] != plan:
                problems.append(f"{worknode_id}: {unit_id}: the plan index disagrees with the plan text at {where}; the "
                                "plan text is the source, so the index is stale")
            for number in range(max(len(plan), len(written))):
                left = plan[number] if number < len(plan) else None
                right = written[number] if number < len(written) else None
                if left != right:
                    problems.append(f"{worknode_id}: {unit_id} criterion {number + 1}: the plan has {left!r}, the WorkNode "
                                    f"wrote {right!r}")
    return problems, report


GAP_POLICY = "block_completion"


def canonical_bytes(document: Any) -> bytes:
    return (json.dumps(document, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def lineage_folders(bind_folder: Path | None) -> list[Path]:
    return [] if bind_folder is None else [bind_folder.parent / "links", bind_folder.parent / "unblock"]


LINK_NAME = re.compile(r"(?P<sha>[0-9a-f]{64})\.g(?P<generation>0|[1-9][0-9]*)\.json")


def link_name(sha: str, generation: Any) -> str:
    return f"{sha}.g{int(generation or 0)}.json"


class Lineage(list):
    def __init__(self, nodes: list[tuple[str, int, Path | None]]) -> None:
        super().__init__(dict.fromkeys(value for value, _, _ in nodes))
        self.nodes = nodes

    def holds(self, sha: Any, generation: Any) -> bool:
        return any(value == sha and step == generation for value, step, _ in self.nodes)


def content_lineage(folders: list[Path] | Path | None, worknode_id: str, sha: str, generation: Any = 0,
                    receipts: Path | None = None) -> Lineage:
    return Lineage(lineage_nodes(folders, worknode_id, sha, generation, receipts))


def link_step(record: Any, generation: int) -> tuple[str, int, bool] | None:
    if not isinstance(record, dict):
        return None
    before = record.get("before")
    if isinstance(before, dict):
        value, step = before.get("content_sha256"), before.get("generation")
        return (value, step, True) if isinstance(value, str) and isinstance(step, int) else None
    if isinstance(before, str):
        step = record.get("generation_before")
        return (before, step, True) if isinstance(step, int) else (before, generation, False)
    return None


def link_at(places: list[Path], worknode_id: str, sha: str, generation: int) -> tuple[dict[str, Any], Path] | None:
    for place in places:
        path = place / worknode_id / link_name(sha, generation)
        try:
            record = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
        except (OSError, ValueError):
            record = None
        if link_step(record, generation) is not None:
            return record, path
    return None


def evidenced_generation(places: list[Path], receipts: Path | None, worknode_id: str, sha: str,
                         upper: int) -> int | None:
    found = [int(match["generation"]) for place in places for path in (place / worknode_id).glob(f"{sha}.g*.json")
             for match in [LINK_NAME.fullmatch(path.name)] if match is not None] if places else []
    if receipts is not None:
        found += [generation for generation, _, _ in numbered_receipts(receipts / worknode_id, sha)]
    lower = [generation for generation in found if generation <= upper]
    return max(lower) if lower else None


def lineage_nodes(folders: list[Path] | Path | None, worknode_id: str, sha: str, generation: Any = 0,
                  receipts: Path | None = None) -> list[tuple[str, int, Path | None]]:
    places = [folders] if isinstance(folders, Path) else list(folders or [])
    nodes: list[tuple[str, int, Path | None]] = [(sha, int(generation or 0), None)]
    seen = {(sha, int(generation or 0))}
    while True:
        current, step, _ = nodes[-1]
        found = link_at(places, worknode_id, current, step)
        if found is None:
            earlier = evidenced_generation(places, receipts, worknode_id, current, step - 1)
            if earlier is None or (current, earlier) in seen:
                return nodes
            seen.add((current, earlier))
            nodes.append((current, earlier, None))
            continue
        before, before_generation, exact = link_step(found[0], step)
        if not exact:
            settled = evidenced_generation(places, receipts, worknode_id, before, before_generation)
            before_generation = before_generation if settled is None else settled
        if (before, before_generation) in seen:
            return nodes
        seen.add((before, before_generation))
        nodes.append((before, before_generation, found[1]))


def link_record(before: dict[str, Any], after: dict[str, Any], kind: str) -> dict[str, Any]:
    return {"before": {"content_sha256": content_sha256(before), "generation": int(before.get("generation", 0) or 0)},
            "after": {"content_sha256": content_sha256(after), "generation": int(after.get("generation", 0) or 0)},
            "kind": kind}


RECEIPT_NAME = re.compile(r"(?P<sha>[0-9a-f]{64})\.g(?P<generation>0|[1-9][0-9]*)\.(?P<base>gate|[0-9a-f]{40}|[0-9a-f]{64})"
                          r"\.(?P<n>[1-9][0-9]*)\.json")


def receipt_stem(sha: str, generation: Any, commit: str | None) -> str:
    return f"{sha}.g{generation}.{commit or 'gate'}"


def numbered_receipts(folder: Path, sha: str, generation: Any = None,
                      base: str | None = None) -> list[tuple[int, int, Path]]:
    found = []
    for path in (folder.glob(f"{sha}.g*.json") if folder.is_dir() else []):
        match = RECEIPT_NAME.fullmatch(path.name)
        if match is None or match["sha"] != sha:
            continue
        if generation is not None and int(match["generation"]) != int(generation):
            continue
        if base is not None and match["base"] != base:
            continue
        found.append((int(match["generation"]), int(match["n"]), path))
    return sorted(found)


def write_numbered(folder: Path, stem: str, data: bytes) -> tuple[Path, bool]:
    folder.mkdir(parents=True, exist_ok=True)
    sha, generation, base = stem.split(".")
    while True:
        rows = numbered_receipts(folder, sha, generation.removeprefix("g"), base)
        if rows and rows[-1][2].read_bytes() == data:
            return rows[-1][2], False
        target = folder / f"{stem}.{rows[-1][1] + 1 if rows else 1}.json"
        try:
            with open(target, "xb") as handle:
                handle.write(data)
        except FileExistsError:
            continue
        return target, True


LINK_KINDS = ("refresh", "unblock", "leftovers", "duplicate_allowed")
ABSENT = object()


class LinkRefused(Exception):
    pass


def content_view(document: dict[str, Any]) -> dict[str, Any]:
    return copy.deepcopy({key: value for key, value in document.items()
                          if key not in ("status", "generation", "state_history")})


def differing_paths(before: Any, after: Any, prefix: str = "") -> list[str]:
    if isinstance(before, dict) and isinstance(after, dict):
        return [found for key in sorted(set(before) | set(after), key=str)
                for found in differing_paths(before.get(key, ABSENT), after.get(key, ABSENT),
                                             f"{prefix}.{key}" if prefix else str(key))]
    if isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        return [found for position, (left, right) in enumerate(zip(before, after))
                for found in differing_paths(left, right, f"{prefix}[{position}]")]
    return [] if before == after else [prefix or "(the whole file)"]


def masked_for(kind: str, before: dict[str, Any], after: dict[str, Any]) -> None:
    if kind == "refresh":
        before.pop("prerequisites", None)
        after.pop("prerequisites", None)
        old, new = before.get("uses"), after.get("uses")
        if isinstance(old, list) and isinstance(new, list) and len(old) == len(new) and all(
                isinstance(left, dict) and isinstance(right, dict) and left.get("name") == right.get("name")
                for left, right in zip(old, new)):
            for left, right in zip(old, new):
                left.pop("from", None)
                right.pop("from", None)
    elif kind == "leftovers":
        for side in (before, after):
            containers = [part for part in side.get("unit_parts") or [] if isinstance(part, dict)]
            containers += [finding for finding in side.get("findings") or []
                           if isinstance(finding, dict) and finding.get("kind") == "split_or_merge"]
            for container in containers:
                if not isinstance(container.get("leftovers"), list):
                    continue
                shares = []
                for entry in container["leftovers"]:
                    if not isinstance(entry, dict):
                        shares.append(entry)
                        continue
                    kept = {key: value for key, value in entry.items()
                            if key not in ("worknode_id", "wake", "acceptance_unit_ids", "share_ids")}
                    shares += [dict(kept, share=share or acceptance_id) for acceptance_id, share in entry_shares(entry)]
                container["leftovers"] = sorted(shares, key=lambda row: json.dumps(row, sort_keys=True))
    elif kind == "duplicate_allowed":
        old, new = before.get("duplicate_allowed") or [], after.get("duplicate_allowed") or []
        if isinstance(old, list) and isinstance(new, list) and len(new) == len(old) + 1 and any(
                new[:position] + new[position + 1:] == old for position in range(len(new))):
            after["duplicate_allowed"] = before.get("duplicate_allowed", [])
            if "duplicate_allowed" not in before:
                after.pop("duplicate_allowed")
    elif kind == "unblock":
        for side in (before, after):
            request = side.get("request")
            if isinstance(request, dict):
                request.pop("blocker_refs", None)
                request.pop("status", None)
            for entry in side.get("deferred") or []:
                if isinstance(entry, dict):
                    for key in [key for key in entry if key == "gate_verdict" or key.endswith("_ref")]:
                        entry.pop(key)
            for finding in side.get("findings") or []:
                if isinstance(finding, dict) and str(finding.get("finding_id", "")).endswith("-adoption-gate"):
                    finding.pop("disposition", None)
                    finding.pop("text", None)


def link_differences(before: dict[str, Any], after: dict[str, Any], kind: str) -> list[str]:
    old, new = content_view(before), content_view(after)
    masked_for(kind, old, new)
    return differing_paths(old, new)


def write_link(links: Path, worknode_id: str, before: dict[str, Any], after: dict[str, Any], kind: str) -> tuple[Path, bool]:
    record = link_record(before, after, kind)
    target = links / worknode_id / link_name(content_sha256(after), after.get("generation", 0))
    data = canonical_bytes(record)
    if target.is_file():
        if target.read_bytes() == data:
            return target, False
        raise LinkRefused(f"{target} already holds another link; a link is never rewritten")
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(target, "xb") as handle:
            handle.write(data)
    except FileExistsError as error:
        raise LinkRefused(f"{target} was written by another run meanwhile; run link again to compare") from error
    return target, True


def link_command(worknode_path: Path, before_path: Path, kind: str, links: Path) -> tuple[Path, bool]:
    after = json.loads(worknode_path.read_text(encoding="utf-8"))
    before = json.loads(before_path.read_text(encoding="utf-8"))
    if not isinstance(after, dict) or not isinstance(before, dict):
        raise LinkRefused("both files must be WorkNode objects")
    if before.get("worknode_id") != after.get("worknode_id"):
        raise LinkRefused(f"--before {before_path} is WorkNode {before.get('worknode_id')}, not "
                          f"{after.get('worknode_id')}")
    if content_sha256(before) == content_sha256(after):
        raise LinkRefused(f"{worknode_path} and --before {before_path} have the same content_sha256 "
                          f"{content_sha256(after)[:12]}; no link is needed")
    outside = link_differences(before, after, kind)
    if outside:
        raise LinkRefused(f"{len(outside)} {'difference lies' if len(outside) == 1 else 'differences lie'} outside a "
                          f"{kind} link: " + ", ".join(outside) + "; a WorkNode the gate accepted that changes anything "
                          "else goes back through checked and the gate")
    return write_link(links, str(after["worknode_id"]), before, after, kind)


def refresh_links(originals: dict[Path, dict[str, Any]], documents: dict[Path, dict[str, Any]],
                  bind_folder: Path | None) -> dict[Path, tuple[str, str]]:
    planned: dict[Path, tuple[str, str]] = {}
    for path, document in documents.items():
        before = originals[path]
        if content_sha256(before) == content_sha256(document):
            continue
        outside = link_differences(before, document, "refresh")
        if outside:
            planned[path] = ("none", "it changes " + ", ".join(outside) + ", outside prerequisites and uses[].from, so "
                             "it goes back through checked and the gate")
            continue
        if bind_folder is None:
            planned[path] = ("none", "only prerequisites and uses[].from change, but there is no --bind and no "
                             "--workgraph receipt beside which links/ sits")
            continue
        target = lineage_folders(bind_folder)[0] / document["worknode_id"] / link_name(content_sha256(document),
                                                                                     document.get("generation", 0))
        record = canonical_bytes(link_record(before, document, "refresh"))
        if target.is_file() and target.read_bytes() != record:
            raise LinkRefused(f"{target} already holds another link; a link is never rewritten")
        planned[path] = ("write", str(target))
    return planned


def handed_off_now(document: dict[str, Any]) -> bool:
    return document.get("status") in HANDED_OFF_STATES or (document.get("status") == "blocked" and any(
        isinstance(entry, dict) and entry.get("state") == "intake_pending" for entry in document.get("state_history") or []))


def past_gate(document: dict[str, Any]) -> bool:
    status = document.get("status")
    if status == "blocked":
        return any(isinstance(entry, dict) and entry.get("state") == "intake_pending"
                   for entry in document.get("state_history") or [])
    return status == "accepted" or status in HANDED_OFF_STATES


def receipt_name_trouble(path: Path, receipt: dict[str, Any], checkout: str | None = None) -> str | None:
    match = RECEIPT_NAME.fullmatch(path.name)
    if match is None:
        return None
    gate = match["base"] == "gate"
    if receipt.get("dispatch") is not (not gate):
        return (f"binding receipt {path} is named as a {'gate' if gate else 'dispatch'} receipt, but its payload's dispatch "
                f"is {receipt.get('dispatch')!r}: a file named for one role holding the other is refused")
    if receipt.get("generation", 0) != int(match["generation"]):
        return (f"binding receipt {path} is named for generation {match['generation']}, but its payload records "
                f"generation {receipt.get('generation')}")
    if not gate and receipt.get("base_commit") != match["base"]:
        return (f"binding receipt {path} is named for base commit {match['base']}, but its payload records base_commit "
                f"{receipt.get('base_commit')}")
    if not gate and checkout is not None and match["base"] != checkout:
        return f"binding receipt {path} is named for base commit {match['base']}, not the checkout's HEAD {checkout}"
    return None


def read_bind_receipt(path: Path, worknode_id: str, sha: str,
                      checkout: str | None = None) -> tuple[dict[str, Any] | None, str | None]:
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return None, f"binding receipt {path} cannot be read ({type(error).__name__})"
    if not isinstance(receipt, dict) or receipt.get("worknode_id") != worknode_id or receipt.get("content_sha256") != sha:
        return None, f"binding receipt {path} does not name {worknode_id} at content_sha256 {sha[:12]}"
    trouble = receipt_name_trouble(path, receipt, checkout)
    return (None, trouble) if trouble else (receipt, None)


def newest_gate_receipt(bind_folder: Path, worknode_id: str,
                        lineage: Lineage) -> tuple[Path | None, dict[str, Any] | None, str | None, int]:
    for position, (value, generation, _) in enumerate(lineage.nodes):
        rows = numbered_receipts(bind_folder / worknode_id, value, generation, base="gate")
        if rows:
            path = rows[-1][2]
            receipt, trouble = read_bind_receipt(path, worknode_id, value)
            return path, receipt, trouble, position
    return None, None, None, len(lineage.nodes) - 1


def stale_reads(receipt: dict[str, Any]) -> list[str]:
    stale = []
    for row in receipt.get("read_files") or []:
        if not isinstance(row, dict) or not row.get("path"):
            continue
        path = Path(str(row["path"]))
        found = sha256_file(path) if path.is_file() else None
        if found != row.get("sha256"):
            stale.append(f"{row.get('worknode_id')} ({path}: sha256 {(found or 'no file')[:12]}, recorded "
                         f"{str(row.get('sha256'))[:12]})")
    return stale


def consumed_row(worknode_id: str, path: Path, role: str | None = None) -> dict[str, Any]:
    return {"worknode_id": worknode_id, **({"role": role} if role else {}), "path": str(path),
            "sha256": sha256_file(path) if path.is_file() else None}


def fresh_receipt_problems(bind_folder: Path, worknode: dict[str, Any], commit: str | None, run: str,
                           kind: str, consumed: dict[str, list[dict[str, Any]]] | None = None) -> list[str]:
    worknode_id = worknode["worknode_id"]
    sha, generation = content_sha256(worknode), worknode.get("generation", 0)
    folder = bind_folder / worknode_id
    stem = receipt_stem(sha, generation, commit)
    rows = numbered_receipts(folder, sha, generation, commit or "gate")
    remedy = ("the managing step runs bind before the gate" if commit is None
              else "the coordinator runs bind --landed --base-root at dispatch")
    if not rows:
        return [f"{run}: no {kind} binding receipt {stem}.<n>.json for content_sha256 {sha[:12]} at generation "
                f"{generation} at {folder}/; {remedy}"]
    path = rows[-1][2]
    if consumed is not None:
        consumed["binding_receipts"].append(consumed_row(worknode_id, path, kind))
    receipt, trouble = read_bind_receipt(path, worknode_id, sha, commit)
    if trouble:
        return [f"{run}: {trouble}; {remedy}"]
    problems = []
    if receipt.get("generation", 0) != generation:
        problems.append(f"{run}: its {kind} binding receipt {path.name} records generation {receipt.get('generation')}, "
                        f"not {generation}; {remedy}")
    stale = stale_reads(receipt)
    if stale:
        problems.append(f"{run}: its {kind} binding receipt {path.name} is stale: read_files changed since bind ("
                        + "; ".join(stale) + f"); {remedy} again")
    if receipt.get("verdict") != "bound":
        problems.append(f"{run}: its {kind} binding receipt {path.name} has verdict {receipt.get('verdict')}, with "
                        f"{len(receipt.get('gaps') or [])} test gaps (test_gap_policy {GAP_POLICY}); the managing step "
                        "closes them, then runs bind again")
    if kind == "dispatch" and receipt.get("not_runnable"):
        problems.append(f"{run}: its dispatch binding receipt {path.name} records the WorkNode not runnable at its pin ("
                        + not_runnable_text(receipt["not_runnable"]) + "); it is never built against missing inputs")
    return problems


def not_runnable_text(rows: Any) -> str:
    return "; ".join(f"{row.get('surface')}: provider {row.get('provider')}, landed at "
                     f"{row.get('landed') or 'no landed commit'}, {row.get('reason')}"
                     for row in rows if isinstance(row, dict))


def bind_receipt_problems(worknode: dict[str, Any], bind_folder: Path | None, for_dispatch: bool, base_root: Path | None,
                          run: str, consumed: dict[str, list[dict[str, Any]]] | None = None) -> list[str]:
    if bind_folder is None:
        return []
    worknode_id = worknode["worknode_id"]
    sha = content_sha256(worknode)
    if not for_dispatch:
        return fresh_receipt_problems(bind_folder, worknode, None, run, "gate", consumed)
    problems: list[str] = []
    lineage = content_lineage(lineage_folders(bind_folder), worknode_id, sha, worknode.get("generation", 0), bind_folder)
    path, receipt, trouble, reached = newest_gate_receipt(bind_folder, worknode_id, lineage)
    if consumed is not None:
        consumed["links"].extend(consumed_row(worknode_id, link) for _, _, link in lineage.nodes[1:reached + 1]
                                 if link is not None)
        if path is not None:
            consumed["binding_receipts"].append(consumed_row(worknode_id, path, "gate"))
    if path is None:
        problems.append(f"{run}: no gate binding receipt (<content_sha256>.g<generation>.gate.<n>.json) for content_sha256 "
                        f"{sha[:12]} or a content its links lead back from, at {bind_folder}/{worknode_id}/; a dispatch "
                        "binding receipt never stands in for it; the managing step runs bind before the gate")
    elif trouble:
        problems.append(f"{run}: {trouble}")
    elif receipt.get("verdict") != "bound":
        problems.append(f"{run}: its gate binding receipt {path.name} has verdict {receipt.get('verdict')}; the gate's "
                        "binding is bound before dispatch, and the managing step runs bind again before the gate")
    if base_root is None:
        return problems + ["--for-dispatch has no --base-root, so its dispatch binding receipt "
                           "(<content_sha256>.g<generation>.<base commit>.<n>.json) cannot be named; run bind with it"]
    commit = BaseView(base_root).commit()
    if commit is None:
        return problems + [f"--for-dispatch's base {base_root} has no git HEAD, so its dispatch binding receipt "
                           "(<content_sha256>.g<generation>.<base commit>.<n>.json) cannot be named; run bind on a "
                           "checkout with one"]
    return problems + fresh_receipt_problems(bind_folder, worknode, commit, run, "dispatch", consumed)


def receipt_sha(path: Path) -> str | None:
    match = RECEIPT_NAME.fullmatch(path.name)
    return match["sha"] if match else None


REUSED_ROOT = re.compile(r"crates/(?P<crate>[A-Za-z0-9_.-]+)/tests/(?:(?P<target>[A-Za-z0-9_-]+)\.rs|"
                         r"(?P<program>[A-Za-z0-9_-]+)/main\.rs)")
RUST_MOD_ITEM = re.compile(r"(?<![A-Za-z0-9_])(?P<attrs>(?:#\s*\[[^\]]*\]\s*)*)(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+"
                           r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*(?P<end>[;{])")
RUST_ITEM_KINDS = r"(?:fn|struct|enum|trait|type|const|static|mod|union)"


def reused_test_parts(test_id: str) -> tuple[str, str, str, list[str], str] | None:
    root, _, rest = test_id.partition("::")
    match = REUSED_ROOT.fullmatch(root)
    if match is None or not rest:
        return None
    segments = rest.split("::")
    return root, match["crate"], match["target"] or match["program"], segments[:-1], segments[-1]


def reuse_command(parts: tuple[str, str, str, list[str], str]) -> str:
    _, crate, target, modules, function = parts
    return f"cargo test -p {crate} --test {target} {'::'.join(modules + [function])} -- --exact"


def reuse_command_problems(worknode: dict[str, Any]) -> list[str]:
    problems = []
    for owner, check in worknode_checks(worknode):
        test_id = check.get("reuses_test_id")
        if not test_id:
            continue
        parts = reused_test_parts(str(test_id))
        if parts is None:
            problems.append(f"{owner} reuses_test_id {test_id} does not start with a test target root under "
                            "crates/<crate>/tests/ (<target>.rs or <program>/main.rs) followed by ::<module path>::<function>")
        elif check.get("completion_command") != reuse_command(parts):
            problems.append(f"{owner} reuses {test_id}, so its completion_command is `{reuse_command(parts)}`, not "
                            f"`{check.get('completion_command')}`")
    return problems


def rust_top_level(code: str) -> str:
    out = []
    depth = 0
    for char in code:
        if char == "{":
            out.append(char if depth == 0 else " ")
            depth += 1
        elif char == "}":
            depth = max(depth - 1, 0)
            out.append(char if depth == 0 else " ")
        else:
            out.append(char if depth == 0 or char == "\n" else " ")
    return "".join(out)


def matching_brace(code: str, opening: int) -> int:
    depth = 0
    for position in range(opening, len(code)):
        if code[position] == "{":
            depth += 1
        elif code[position] == "}":
            depth -= 1
            if depth == 0:
                return position
    return len(code)


def rust_child_module(code: str, name: str) -> tuple[str, str | None]:
    for match in RUST_MOD_ITEM.finditer(rust_top_level(code)):
        if match["name"] != name:
            continue
        if re.search(r"#\s*\[\s*path\b", match["attrs"]):
            return "path", None
        if match["end"] == ";":
            return "file", None
        opening = match.end() - 1
        return "inline", code[opening + 1:matching_brace(code, opening)]
    return "missing", None


def reused_test_trouble(test_id: str, base: BaseView) -> str | None:
    parts = reused_test_parts(test_id)
    if parts is None:
        return f"{test_id} is not <test target root>::<module path>::<function>"
    root, _, _, modules, function = parts
    text = base.text(root)
    if text is None:
        return f"its target root {root} is not on the base"
    code, folder, where = rust_code_only(text), root.rsplit("/", 1)[0], root
    for name in modules:
        kind, inner = rust_child_module(code, name)
        if kind == "missing":
            return f"{where} declares no module {name}"
        if kind == "path":
            return f"{where} declares module {name} with #[path], which bind cannot resolve"
        if kind == "inline":
            code, folder, where = inner or "", f"{folder}/{name}", f"{where} (inline mod {name})"
            continue
        found = next(((candidate, body) for candidate in (f"{folder}/{name}.rs", f"{folder}/{name}/mod.rs")
                      for body in [base.text(candidate)] if body is not None), None)
        if found is None:
            return f"module {name} of {where} has neither {folder}/{name}.rs nor {folder}/{name}/mod.rs"
        code, folder, where = rust_code_only(found[1]), f"{folder}/{name}", found[0]
    pattern = (r"#\s*\[\s*test\s*\]\s*(?:#\s*!?\[[^\]]*\]\s*)*(?:pub(?:\s*\([^)]*\))?\s+)?(?:async\s+)?"
               r"(?:unsafe\s+)?fn\s+" + re.escape(function) + r"\b")
    if not re.search(pattern, rust_top_level(code)):
        return f"module {'::'.join(modules) or 'at the target root'} ({where}) holds no #[test] function {function}"
    return None


def crate_folders(base: BaseView) -> dict[str, str]:
    folders: dict[str, str] = {}
    for manifest in sorted([base.root / "Cargo.toml"] + list((base.root / "crates").glob("*/Cargo.toml"))):
        if not manifest.is_file():
            continue
        section = None
        for line in manifest.read_text(encoding="utf-8", errors="replace").splitlines():
            header = re.match(r"\s*\[([^\]]+)\]", line)
            if header:
                section = header.group(1).strip()
                continue
            name = re.match(r'\s*name\s*=\s*"([^"]+)"', line)
            if section == "package" and name:
                folders.setdefault(name.group(1).replace("-", "_"), manifest.parent.relative_to(base.root).as_posix())
                break
    return folders


def declares_pub(code: str, name: str, restricted: bool = False) -> bool:
    top = rust_top_level(code)
    visibility = r"(?<![A-Za-z0-9_(])pub" + (r"(?:\s*\([^)]*\))?" if restricted else "")
    if re.search(visibility + r"\s+(?:(?:async|unsafe|const|extern(?:\s+\"[^\"]*\")?)\s+)*" + RUST_ITEM_KINDS
                 + r"\s+" + re.escape(name) + r"\b", top):
        return True
    for found in re.finditer(visibility + r"\s+use\s+([^;]*);", top):
        for leaf in re.split(r"[{},]", code[found.start(1):found.end(1)]):
            leaf = " ".join(leaf.split())
            if not leaf or leaf.endswith("::"):
                continue
            alias = re.fullmatch(r".* as ([A-Za-z_][A-Za-z0-9_]*)", leaf)
            if (alias.group(1) if alias else leaf.split("::")[-1]) == name:
                return True
    return False


def module_files(source: str, folders: dict[str, str]) -> list[str] | None:
    segments = source.split("::") if source else []
    folder = folders.get(segments[0]) if segments else None
    if folder is None:
        return None
    rest = segments[1:]
    return [f"{folder}/src/lib.rs", f"{folder}/src/main.rs"] if not rest else [
        f"{folder}/src/{'/'.join(rest)}.rs", f"{folder}/src/{'/'.join(rest)}/mod.rs"]


def base_provides(source: str, name: str, base: BaseView) -> bool:
    candidates = module_files(source, crate_folders(base))
    return candidates is not None and any(text is not None and declares_pub(rust_code_only(text), name)
                                          for text in (base.text(candidate) for candidate in candidates))


def base_module_trouble(module: str, base: BaseView) -> str | None:
    if not re.fullmatch(r"[a-z_][a-z0-9_]*(?:::[a-z_][a-z0-9_]*)*", module):
        return f"base_module {module} is not a Rust module path"
    candidates = module_files(module, crate_folders(base))
    if candidates is None:
        return f"base_module {module}: no crate on the base has the package name {module.split('::')[0]} (- read as _)"
    if not any(base.text(candidate) is not None for candidate in candidates):
        return f"base_module {module}: the base has neither {' nor '.join(candidates)}"
    return None


PUBLIC_ITEM = re.compile(r"(?<![A-Za-z0-9_(])pub(?:\s*\([^)]*\))?\s+(?:(?:async|unsafe|const|extern(?:\s+\"[^\"]*\")?)\s+)*"
                         + RUST_ITEM_KINDS + r"\s+([A-Za-z_][A-Za-z0-9_]*)\b")
PUBLIC_USE = re.compile(r"(?<![A-Za-z0-9_(])pub(?:\s*\([^)]*\))?\s+use\s+([^;]*);")


def public_names(code: str) -> set[str]:
    top = rust_top_level(code)
    names = {match.group(1) for match in PUBLIC_ITEM.finditer(top)}
    for found in PUBLIC_USE.finditer(top):
        for leaf in re.split(r"[{},]", code[found.start(1):found.end(1)]):
            leaf = " ".join(leaf.split())
            if not leaf or leaf.endswith("::"):
                continue
            alias = re.fullmatch(r".* as ([A-Za-z_][A-Za-z0-9_]*)", leaf)
            last = alias.group(1) if alias else leaf.split("::")[-1]
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", last):
                names.add(last)
    for match in re.finditer(r"(?<![A-Za-z0-9_])impl\b", top):
        opening = top.find("{", match.end())
        if opening < 0:
            continue
        depth = 0
        for position in range(opening, len(code)):
            depth += {"{": 1, "}": -1}.get(code[position], 0)
            if depth == 0:
                names |= {found.group(1) for found in PUBLIC_ITEM.finditer(rust_top_level(code[opening + 1:position]))}
                break
    return names


def interface_names(line: Any) -> set[str]:
    text = str(line).strip()
    return public_names(text if text.endswith(";") else f"{text};")


def interface_declares(lines: list[Any], name: str) -> bool:
    return any(name in interface_names(line) for line in lines)


def interface_form_problems(worknode: dict[str, Any]) -> list[str]:
    return [f"interface line {number} ({' '.join(str(line).split())[:100]!r}) holds no public declaration as bind reads "
            "it: pub or pub(<restriction>) before fn (with const, async, unsafe or extern \"<abi>\" allowed between), "
            "struct, enum, union, trait, type, const, static or mod and its name, a pub use read through its last "
            "segment, braced member or as alias, or an impl block with its pub methods inside, optionally after the "
            "item's module path and ': '; reword it as the declaration it will be written as"
            for number, line in enumerate(worknode.get("interface") or [], 1) if not interface_names(line)]


def written_modules(document: dict[str, Any], folders: dict[str, str]) -> set[str]:
    crates = {folder: crate for crate, folder in folders.items()}
    found = set()
    for path in (document.get("request") or {}).get("write_set_candidates") or []:
        match = re.fullmatch(r"(?:(?P<folder>.+)/)?src/(?P<rest>[^.]+?)(?:/mod)?\.rs", str(path))
        if match is None:
            continue
        folder = match["folder"] or ""
        crate = crates.get(folder) or (PurePosixPath(folder).name.replace("-", "_") if folder else None)
        if crate is None:
            continue
        rest = match["rest"]
        found.add(crate if rest in ("lib", "main") else f"{crate}::{rest.replace('/', '::')}")
    return found


USES_REMEDY = ("; the managing step adds the providing WorkNode to prerequisites and orders it, the drafter drops the entry, "
               "or the drafter rewords the provider's interface line (reword the provider's interface line as the "
               "declaration bind reads)")


def uses_provider(entry: dict[str, Any], worknode: dict[str, Any], known: dict[str, dict[str, Any]],
                  base: BaseView | None, graph: "WorkGraph | None" = None,
                  reader: "WorkNodeReader | None" = None) -> tuple[str | None, str | None]:
    reader = reader or WorkNodeReader(known, graph)
    name, source = str(entry.get("name") or ""), str(entry.get("from") or "")
    declaring: list[tuple[str, dict[str, Any]]] = []
    unread: list[str] = []
    for prerequisite in worknode.get("prerequisites") or []:
        other_id = str(prerequisite.get("worknode_id"))
        if not counts_for(worknode.get("worknode_id"), other_id):
            continue
        document = reader.read(other_id)
        if document is None:
            unread.append(other_id)
        elif interface_declares(list(document.get("interface") or []), name):
            declaring.append((other_id, document))
    if unread:
        return None, (f"uses {name}: prerequisites {', '.join(unread)} have neither a --worknodes file nor a skeleton "
                      "beside a WorkGraph receipt, so their interface is unknown; bind reads each prerequisite from its "
                      "file")
    if len(declaring) == 1:
        return declaring[0][0], None
    if len(declaring) > 1:
        folders = crate_folders(base) if base is not None else {}
        holding = [other_id for other_id, document in declaring if source in written_modules(document, folders)]
        if len(holding) == 1:
            return holding[0], None
        return None, (f"uses {name}: prerequisites {', '.join(other_id for other_id, _ in declaring)} each declare it "
                      f"public in their interface, and {', '.join(holding) if holding else 'none'} of them "
                      f"{'hold' if len(holding) != 1 else 'holds'} the module file of {source or '(no from)'} in the write "
                      "set; exactly one must")
    if base is None:
        return None, (f"uses {name}: no prerequisite provides it, and bind has no --base-root to find it on the base"
                      + USES_REMEDY)
    if base_provides(source, name, base):
        return "base", None
    return None, f"uses {name}: no prerequisite provides it and the base does not have it" + USES_REMEDY


def deferral_positions(item: dict[str, Any], count: int) -> set[int]:
    listed = item.get("deferral_criteria")
    if listed is None:
        return {1} if count == 1 else set()
    return {position for position in listed if isinstance(position, int) and 1 <= position <= count}


def split_dispatch_problems(worknode: dict[str, Any], index: PlanIndex, known: dict[str, dict[str, Any]],
                            graph: "WorkGraph | None") -> list[str]:
    own = worknode.get("worknode_id")
    problems = []
    for entry in worknode.get("deferred") or []:
        unit_id = entry.get("plan_unit_id") if isinstance(entry, dict) else None
        deferral = index.deferrals.get(unit_id) if unit_id else None
        if not deferral:
            continue
        item_id = deferral["item_id"]
        group = {node_id for node_id, node in (graph.nodes.items() if graph is not None else [])
                 if unit_id in (node.get("unit_ids") or [])}
        group |= {worknode_id for worknode_id, document in known.items()
                  if unit_id in ((document.get("request") or {}).get("source_plan_unit_ids") or [])}
        group.discard(own)
        holding = sorted(member for member in group if member in known
                         and item_id in ((known[member].get("request") or {}).get("blocker_refs") or []))
        unread = sorted(member for member in group if member not in known)
        if holding:
            problems.append(f"has a deferred entry for {unit_id}, while {', '.join(holding)} of its split group still "
                            f"hold {item_id}: a part-cleared group is not dispatched until unblock's rerun writes the "
                            "other members")
        if unread:
            problems.append(f"has a deferred entry for {unit_id}, and {', '.join(unread)} of its split group cannot be "
                            "read: give each member's file with --worknodes")
    return problems


def deferral_criteria_problems(worknode: dict[str, Any], documents: dict[str, dict[str, Any]] | None = None) -> list[str]:
    entries = {entry.get("deferral_item_id"): entry for entry in worknode.get("deferred") or [] if isinstance(entry, dict)}
    problems = []
    own = worknode.get("worknode_id")
    for entry in entries.values():
        unit_id = entry.get("plan_unit_id")
        mine = criteria_sha256(entry.get("criteria"))
        differing = sorted(f"{other_id} ({theirs[:12]})" for other_id, document in (documents or {}).items()
                           if other_id != own for theirs in (criteria_sha256(their.get("criteria"))
                                                             for their in document.get("deferred") or []
                                                             if isinstance(their, dict)
                                                             and their.get("plan_unit_id") == unit_id) if theirs != mine)
        if differing:
            problems.append(f"deferred {unit_id}: its criteria (criteria_sha256 {mine[:12]}) differ from the entries of "
                            f"split members {', '.join(differing)}; every member's entry holds the unit's whole criteria")
    for item in worknode.get("acceptance_items") or []:
        item_id = item.get("deferral_item_id")
        listed = item.get("deferral_criteria")
        if not item_id:
            if listed is not None:
                problems.append(f"{item['item_id']} has deferral_criteria without a deferral_item_id")
            continue
        entry = entries.get(item_id)
        if entry is None:
            continue
        count = len(entry.get("criteria") or [])
        if listed is None:
            if count > 1:
                problems.append(f"{item['item_id']} carries {item_id}, whose deferred entry has {count} criteria, without "
                                "deferral_criteria naming the ones it checks (1-based positions)")
            continue
        outside = [position for position in listed if not isinstance(position, int) or not 1 <= position <= count]
        if outside:
            problems.append(f"{item['item_id']}'s deferral_criteria {outside} are not positions 1 to {count} of "
                            f"{item_id}'s criteria")
    return problems


def bind_worknode(worknode: dict[str, Any], index: PlanIndex, known: dict[str, dict[str, Any]], graph: WorkGraph | None,
                  base: BaseView | None, landed: dict[str, str] | None, paths: dict[str, Path] | None = None,
                  since: dict[str, Any] | None = None,
                  since_ref: dict[str, Any] | None = None) -> tuple[list[str], dict[str, Any]]:
    dispatch = landed is not None
    landed = landed or {}
    worknode_id = worknode["worknode_id"]
    pinned = dispatch and worknode_set(worknode_id) == "L"
    base_commit = base.commit() if base is not None else None
    uncredited = uncredited_checks(worknode)
    on_pin: dict[str, bool] = {}

    def off_base(other: Any) -> bool:
        if not pinned or worknode_set(other) == "L":
            return False
        commit = landed.get(str(other))
        if str(other) not in on_pin:
            on_pin[str(other)] = bool(commit) and base is not None and is_ancestor(base.root, str(commit), base_commit)
        return not on_pin[str(other)]

    reader = WorkNodeReader(known, graph, paths)
    read_roles: dict[str, set[str]] = collections.defaultdict(set)
    deferred: dict[str, list[tuple[str, dict[str, Any]]]] = collections.defaultdict(list)
    problems: list[str] = []
    fresh = render_test_binding(worknode, index)
    saved = worknode["request"].get("test_binding")
    if saved != fresh:
        fields = sorted(key for key in set(saved or {}) | set(fresh) if (saved or {}).get(key) != fresh.get(key))
        problems.append(f"{worknode_id}: saved request test_binding differs from a fresh render ({', '.join(fields)}); "
                        "recompile renders it again before bind")
    surfaces: list[dict[str, Any]] = []
    gaps: list[dict[str, Any]] = []
    entries = leftover_entries(worknode)
    owned = journeys_of(worknode)
    for unit_id in worknode["request"]["source_plan_unit_ids"]:
        if unit_id not in index.units:
            continue
        for record in index.real_acceptance(unit_id):
            acceptance_id = record["acceptance_unit_id"]
            checks = [{"carrier": item["item_id"], "check_id": check.get("check_id"), "route": "this_worknode"}
                      for item in worknode.get("acceptance_items", []) if acceptance_id in item["source_acceptance_unit_ids"]
                      for check in item_checks(item)]
            checks += [{"carrier": journey.get("journey_id"), "check_id": (journey.get("check") or {}).get("check_id"),
                        "route": "joined_final_builds"} for journey in owned
                       if acceptance_id in (journey.get("source_acceptance_unit_ids") or [])]
            shares = [{"share_id": share, "worknode_id": entry.get("worknode_id"), "what": entry.get("what"),
                       "route": "leftover_carrier"} for entry in entries for left, share in entry_shares(entry)
                      if left == acceptance_id]
            surfaces.append({"surface": "acceptance", "acceptance_unit_id": acceptance_id, "checks": checks, "shares": shares})
            if not checks and not shares:
                gaps.append({"surface": f"acceptance {acceptance_id}", "missing": "no item or journey check traces it and "
                             "no leftover share carries it", "test_gap_policy": GAP_POLICY})
            gaps += [{"surface": f"acceptance {acceptance_id} share {share['share_id'] or acceptance_id}",
                      "missing": "its leftover entry names no later WorkNode yet", "test_gap_policy": GAP_POLICY}
                     for share in shares if not share["worknode_id"]]
    for entry in worknode.get("deferred") or []:
        if not isinstance(entry, dict):
            continue
        item_id = entry.get("deferral_item_id")
        pairs = [({"carrier": item["item_id"], "check_id": check.get("check_id"), "route": "this_worknode"}, item)
                 for item in worknode.get("acceptance_items", []) if item_id and item.get("deferral_item_id") == item_id
                 for check in item_checks(item)]
        carriers = [carrier for carrier, _ in pairs]
        count = len(entry.get("criteria") or [])
        criteria_checks = [{"criterion": position, "checks": [
            carrier for carrier, item in pairs if position in deferral_positions(item, count)]}
            for position in range(1, count + 1)]
        group = split_group(str(entry.get("plan_unit_id")), worknode_id, index, known, graph, reader)
        surfaces.append({"surface": "deferred", "plan_unit_id": entry.get("plan_unit_id"), "deferral_item_id": item_id,
                         "criteria_sha256": criteria_sha256(entry.get("criteria")),
                         "criteria": count, "checks": carriers, "criteria_checks": criteria_checks,
                         "named_criteria": [row["criterion"] for row in criteria_checks if row["checks"]],
                         "split_group": group if len(group) > 1 else None})
        if not carriers:
            gaps.append({"surface": f"deferred {entry.get('plan_unit_id')} ({item_id})",
                         "missing": "no item check carries its deferral_item_id", "test_gap_policy": GAP_POLICY})
        elif len(group) <= 1:
            gaps += [{"surface": f"deferred {entry.get('plan_unit_id')} ({item_id}) criterion {row['criterion']}",
                      "missing": "no item that carries its deferral_item_id checks it (deferral_criteria)",
                      "test_gap_policy": GAP_POLICY} for row in criteria_checks if not row["checks"]]
    for journey in owned:
        surface = {"surface": "journey", "journey_id": journey.get("journey_id"),
                   "check_id": (journey.get("check") or {}).get("check_id"),
                   "worknode_ids": list(journey.get("worknode_ids") or []), "route": "joined_final_builds"}
        if dispatch:
            surface["commits"] = [{"worknode_id": other, "commit": landed.get(str(other))}
                                  for other in surface["worknode_ids"] if other != worknode_id]
        surfaces.append(surface)
    listing = {node_id: list(node.get("journeys") or []) for node_id, node in (graph.nodes.items() if graph else [])}
    listing.update({other_id: journeys_of(other) for other_id, other in known.items()})
    for owner_id, journeys in sorted(listing.items()):
        if owner_id == worknode_id or not counts_for(worknode_id, owner_id):
            continue
        surfaces += [{"surface": "journey_listing", "journey_id": journey.get("journey_id"), "owner": owner_id,
                      "route": "journey_owner"} for journey in journeys if worknode_id in (journey.get("worknode_ids") or [])]
    providers: dict[str, str | None] = {}
    owner_gaps: list[dict[str, Any]] = []
    uses: list[dict[str, Any]] = []
    omitted: dict[str, list[tuple[str, dict[str, Any]]]] = collections.defaultdict(list)
    not_runnable: list[dict[str, Any]] = []
    for entry in worknode.get("uses") or []:
        if not isinstance(entry, dict):
            continue
        provider, trouble = uses_provider(entry, worknode, known, base, graph, reader)
        uses.append({"name": entry.get("name"), "from": entry.get("from"), "provider": provider})
        if trouble:
            problems.append(f"{worknode_id}: {trouble}")
            continue
        if provider != "base":
            read_roles[str(provider)].add("provider")
        off = dispatch and provider != "base" and off_base(provider)
        commit = None if off else (base_commit if provider == "base" else landed.get(str(provider))) if dispatch else None
        if provider != "base":
            providers[str(provider)] = commit
        surfaces.append({"surface": "uses", "name": entry.get("name"), "from": entry.get("from"), "provider": provider,
                         "route": "base" if provider == "base" else "provider_build", "commit": commit})
        if off:
            owner_gaps.append({"surface": f"uses {entry.get('name')} from {entry.get('from')}", "missing_build": [provider],
                               "reason": PINNED_BASE, "gap_policy": "block_completion",
                               "missing": f"the provider build of {entry.get('name')}: {provider} {PINNED_BASE}"})
            not_runnable.append({"surface": f"uses {entry.get('name')} from {entry.get('from')}", "provider": provider,
                                 "landed": landed.get(str(provider)), "reason": PINNED_BASE})
        elif dispatch and not commit:
            problems.append(f"{worknode_id}: uses {entry.get('name')} from {provider}, which has not landed (no commit for "
                            "it in --landed); dispatch waits for the provider's exact build")
    for owner, check in worknode_checks(worknode):
        test_id = check.get("reuses_test_id")
        if not test_id:
            continue
        trouble = (reused_test_trouble(str(test_id), base) if base is not None
                   else "bind has no --base-root (the set's base checkout before the gate, the exact base at dispatch)")
        surfaces.append({"surface": "reused_test", "test_id": test_id, "check_id": check.get("check_id"), "carrier": owner,
                         "route": "reused_test", "found": trouble is None})
        if trouble:
            problems.append(f"{worknode_id}: {owner} reuses test {test_id}, but {trouble}")
    routed_gaps: list[dict[str, Any]] = []
    recheck: list[dict[str, Any]] = []
    records = {str(record.get("decision_id")) for record in worknode.get("decision_records") or []
               if isinstance(record, dict)}
    earlier = {(str(row.get("contract_unit_id")), str(row.get("rule")),
                str(row.get("rule_surface") or row.get("contract_unit_id")), row.get("surface_ref")):
               {str(enforcer.get("worknode_id")) for enforcer in row.get("enforcers") or [] if isinstance(enforcer, dict)}
               for row in (since or {}).get("surfaces") or []
               if isinstance(row, dict) and row.get("surface") == "reached_rule"}
    for entry in reach_entries(worknode):
        contract = str(entry.get("contract_unit_id"))
        side = reach_side(entry)
        if side == "not_reached":
            surfaces.append({"surface": "not_reached", "contract_unit_id": contract, "reason": entry.get("not_reached"),
                             "route": "none"})
            continue
        module = entry.get("base_module") if side == "outside" else None
        rules = [rule for rule in entry.get("rules") or [] if isinstance(rule, dict)]
        missing_before = set(reader.missing)
        rule_enforcers = {id(rule): reach_enforcers(contract, rule.get("rule"), rule_surface(rule, contract), worknode_id,
                                                    known, graph, reader, rule_ref(rule))
                          if side == "outside" else [] for rule in rules}
        unreadable = sorted(reader.missing - missing_before)
        if unreadable:
            problems.append(f"{worknode_id}: reaches {contract}: {', '.join(unreadable)} "
                            f"{'has' if len(unreadable) == 1 else 'have'} neither a --worknodes file nor a skeleton beside "
                            "a WorkGraph receipt, so whether they enforce the contract's rules is unknown; bind reads each "
                            "WorkGraph WorkNode from its file")
        for enforcer in {enforcer for found in rule_enforcers.values() for enforcer in found}:
            read_roles[enforcer].add("enforcer")
        lost: str | None = None
        if module:
            trouble = (f"base_module {module} needs --base-root (the base checkout) to be resolved" if base is None
                       else base_module_trouble(str(module), base))
            enforced = [f"{rule_named(rule.get('rule'), rule_surface(rule, contract), contract, rule_ref(rule))} by "
                        f"{', '.join(rule_enforcers[id(rule)])}" for rule in rules if rule_enforcers[id(rule)]]
            moved = moved_module(str(module), base) if trouble and dispatch and base is not None else None
            if moved:
                problems.append(f"{worknode_id}: reaches {contract}: {trouble}; the base module moved: the base holds "
                                f"the same surface at {moved}, so bind --landed refuses: the managing step rewrites "
                                f"base_module to {moved}, a content change that goes back through checked and the gate, "
                                "where gate binding binds the moved base route with any new enforcer; a path loss or a "
                                "late claim never retires a base route")
            elif trouble and dispatch and base is not None:
                lost = trouble
            elif trouble and enforced:
                problems.append(f"{worknode_id}: reaches {contract}: base_module {module}, while WorkNodes enforce "
                                f"{'; '.join(enforced)} (in the WorkGraph or the files given), and {trouble}; a "
                                "base_module beside an enforcer binds at the gate while the base holds its surface, and "
                                "is refused only when the base no longer holds it")
            elif trouble:
                problems.append(f"{worknode_id}: reaches {contract}: {trouble}")
        for rule in rules:
            key = rule.get("rule")
            on = rule_surface(rule, contract)
            ref = rule_ref(rule)
            named = rule_named(key, on, contract, ref)
            outside_base = [enforcer for enforcer in rule_enforcers[id(rule)] if off_base(enforcer)]
            enforcers = [enforcer for enforcer in rule_enforcers[id(rule)] if enforcer not in outside_base]
            disposition = rule.get("disposition") or "tests"
            surface = {"surface": "reached_rule", "contract_unit_id": contract, "side": side, "rule": key,
                       "rule_surface": on, "disposition": disposition, "check_ids": list(rule.get("check_ids") or [])}
            if ref:
                surface["surface_ref"] = ref
            if rule.get("evidence"):
                surface["evidence"] = list(rule["evidence"])
            if evidence_only(rule):
                surface["evidence_only"] = True
            if disposition in NO_COVERAGE_DISPOSITIONS:
                surface["coverage_credit"] = False
            marked = [str(check_id) for check_id in rule.get("check_ids") or [] if str(check_id) in uncredited]
            if marked:
                surface["no_single_rule_credit"] = marked
                if len(marked) == len(rule.get("check_ids") or []):
                    surface["credit"] = NO_SINGLE_RULE_CREDIT
            if side == "held":
                surface.update(route="this_worknode")
            elif module and not enforcers:
                surface.update(route="base", base_module=module, commit=base_commit)
            else:
                commits = [{"worknode_id": enforcer, "commit": landed.get(enforcer) if dispatch else None}
                           for enforcer in enforcers]
                if module:
                    surface.update(route="base_and_enforcer_builds", base_module=module, commit=base_commit,
                                   enforcers=commits)
                else:
                    surface.update(route="enforcer_builds", enforcers=commits)
                missing = ([row["worknode_id"] for row in commits if not row["commit"]] if dispatch else []) \
                    if enforcers or outside_base else "no enforcer in the WorkGraph or the files given"
                if outside_base:
                    surface["not_on_pinned_base"] = outside_base
                    owner_gaps.append({"surface": f"reaches {contract} {named}", "contract_unit_id": contract,
                                       "missing_build": outside_base, "reason": PINNED_BASE,
                                       "gap_policy": "block_completion",
                                       "missing": f"the owner build of {on}: {', '.join(outside_base)} {PINNED_BASE}"})
                    for check_id in rule.get("check_ids") or []:
                        omitted[str(check_id)].append((f"an outside check of {contract} {named}: "
                                                       f"{', '.join(outside_base)} {PINNED_BASE}",
                                                       {"contract_unit_id": contract, "missing_build": outside_base,
                                                        "reason": PINNED_BASE}))
                if missing:
                    text = f"the owner build of {on}: " + (missing if isinstance(missing, str)
                                                           else f"{', '.join(missing)} not landed")
                    owner_gaps.append({"surface": f"reaches {contract} {named}", "contract_unit_id": contract,
                                       "missing_build": missing, "gap_policy": "block_completion", "missing": text})
                    for check_id in rule.get("check_ids") or []:
                        deferred[str(check_id)].append((f"an outside check of {contract} {named}: {text}",
                                                        {"contract_unit_id": contract, "missing_build": missing}))
                if since is not None:
                    new = sorted(set(enforcers) - earlier.get((contract, str(key), on, ref), set()))
                    recheck += [dict({"check_id": check_id, "rule": key, "surface": on, "new_enforcers": new},
                                     **({"surface_ref": ref} if ref else {}))
                                for check_id in rule.get("check_ids") or [] if new]
            if lost and side == "outside":
                surface["base_module_missing"] = lost
                reason = PINNED_BASE if pinned else BASE_MODULE_MISSING
                text = f"{lost}, so the base route is {PINNED_BASE}" if pinned else lost
                gap = {"surface": f"reaches {contract} {named}", "contract_unit_id": contract, "missing_module": module,
                       "reason": reason, "gap_policy": "block_completion", "missing": f"the base route of {on}: {text}"}
                owner_gaps.append(gap if pinned else dict(gap, repair=BASE_MODULE_REPAIR))
                for check_id in rule.get("check_ids") or []:
                    omitted[str(check_id)].append((f"an outside check of {contract} {named}: {text}",
                                                   {"contract_unit_id": contract, "missing_module": module,
                                                    "reason": reason}))
            surfaces.append(surface)
            for gap in rule.get("test_gaps") or []:
                if not isinstance(gap, dict):
                    continue
                row = {"surface": f"reaches {contract} {named}", "contract_unit_id": contract, "rule": key,
                       "rule_surface": on, "case": gap.get("case"), "reason": gap.get("reason"),
                       "decision_id": gap.get("decision_id"), "test_gap_policy": GAP_POLICY}
                if ref:
                    row["surface_ref"] = ref
                if gap.get("decision_id") is not None and str(gap["decision_id"]) in records:
                    routed_gaps.append(row)
                else:
                    gaps.append(dict(row, missing=f"test gap {gap.get('case')!r} ({gap.get('reason')}) has no managing "
                                                  "decision record in decision_records routing it"))
            if unchecked_rule(rule):
                gaps.append({"surface": f"reaches {contract} {named}",
                             "missing": ("a shadowed rule binds its reachable cases or records each real missing test; "
                                         "evidence alone never stands for it" if disposition == "shadowed"
                                         else "no check of this WorkNode tests the rule"),
                             "test_gap_policy": GAP_POLICY})
    plans_head = (worknode.get("provenance") or {}).get("plan_head")
    for owner, check in worknode_checks(worknode):
        if check.get("oracle") == PLAN_TEXT_ORACLE:
            surfaces.append({"surface": "plan_text", "check_id": check.get("check_id"), "carrier": owner,
                             "route": "plan_check_receipt",
                             "receipt": f"plan-check/{worknode_id}/{content_sha256(worknode)}@{plans_head}.json"})
    for journey in owned:
        listed = [other for other in journey.get("worknode_ids") or [] if other != worknode_id]
        throwaway = [str(other) for other in listed if not counts_for(worknode_id, other)]
        if throwaway:
            problems.append(f"{worknode_id}: journey {journey.get('journey_id')} lists {', '.join(throwaway)} of set "
                            f"{', '.join(sorted({str(worknode_set(other)) for other in throwaway}))}; a WorkNode of set L, "
                            "C or D never joins a journey for a WorkNode of another set, and bind ignores its files for it")
            listed = [other for other in listed if counts_for(worknode_id, other)]
        if dispatch:
            for other in listed:
                if reader.read(str(other)) is not None:
                    read_roles[str(other)].add("listed")
        off = [other for other in listed if off_base(other)]
        check_id = (journey.get("check") or {}).get("check_id")
        if off:
            owner_gaps.append({"surface": f"journey {journey.get('journey_id')}", "missing_build": off,
                               "reason": PINNED_BASE, "gap_policy": "block_completion",
                               "missing": f"the builds of {', '.join(off)} {PINNED_BASE}"})
            if check_id:
                omitted[str(check_id)].append((f"the check of journey {journey.get('journey_id')}: {', '.join(off)} "
                                               f"{PINNED_BASE}", {"journey_id": journey.get("journey_id"),
                                                                  "missing_build": off, "reason": PINNED_BASE}))
        unlanded = [other for other in listed if not landed.get(other) and other not in off]
        if dispatch and unlanded and check_id:
            deferred[str(check_id)].append((f"the check of journey {journey.get('journey_id')}: {', '.join(unlanded)} not "
                                            "landed", {"journey_id": journey.get("journey_id"), "unlanded": unlanded}))
    read_files = [dict(source, roles=sorted(read_roles[other_id])) for other_id in sorted(read_roles)
                  for source in [reader.source(other_id)] if source is not None]
    receipt = {"command": "bind", "compiler_version": COMPILER_VERSION, "worknode_id": worknode_id,
               "content_sha256": content_sha256(worknode), "generation": worknode.get("generation", 0),
               "test_binding": fresh, "surfaces": surfaces, "gaps": gaps, "base_commit": base_commit,
               "dispatch": dispatch, "providers": providers, "uses": uses, "owner_build_gaps": owner_gaps,
               "read_files": read_files, "skeletons": sorted(reader.skeletons), "test_gaps": routed_gaps,
               "verdict": "gap" if gaps else "bound"}
    if dispatch and landed.get(worknode_id):
        receipt["rebuild_of"] = landed[worknode_id]
    if dispatch:
        receipt["deferred_checks"] = [{"check_id": check_id, "state": "waiting",
                                       "reason": "; ".join(dict.fromkeys(text for text, _ in rows)),
                                       "waiting_on": [row for _, row in rows]} for check_id, rows in sorted(deferred.items())
                                      if check_id not in omitted]
        if omitted:
            receipt["omitted_checks"] = [{"check_id": check_id, "reason": "; ".join(dict.fromkeys(text for text, _ in rows)),
                                          "missing": [row for _, row in rows]} for check_id, rows in sorted(omitted.items())]
        if not_runnable:
            receipt["not_runnable"] = not_runnable
    if since is not None:
        receipt["since"] = since_ref
        receipt["recheck"] = recheck
    return problems, receipt


def provider_problems(worknode_id: str, uses: list[dict[str, Any]], gate_receipt: dict[str, Any],
                      gate_path: Path) -> list[str]:
    gated = [use for use in gate_receipt.get("uses") or [] if isinstance(use, dict)]
    names, gated_names = [use.get("name") for use in uses], [use.get("name") for use in gated]
    if names != gated_names:
        return [f"{worknode_id}: uses names {names} in this order, but the gate's binding receipt {gate_path.name} names "
                f"{gated_names}; a different count or order of uses is a content change, which goes back through checked "
                "and the gate"]
    return [f"{worknode_id}: uses {use['name']} from {use['from']} (entry {position + 1}): the provider is "
            f"{use['provider']} at dispatch, but the gate's binding receipt {gate_path.name} names {gate.get('provider')} "
            "for that entry; the provider is the same WorkNode at the gate and at dispatch"
            for position, (use, gate) in enumerate(zip(uses, gated)) if gate.get("provider") != use["provider"]]


PINNED_BASE = "not on L's pinned base"
BASE_MODULE_MISSING = "base module missing"
BASE_MODULE_REPAIR = ("the managing step names the repair: a WorkNode that brings the surface back to the base, or an "
                      "approved successor plan that retires the callable, after which the entry is rewritten without it; "
                      "a path loss or a late claim never retires it")


def is_ancestor(root: Path, commit: str, pin: str | None) -> bool:
    if not pin or not re.fullmatch(r"[0-9a-f]{7,64}", commit):
        return False
    return subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", commit, pin],
                          capture_output=True).returncode == 0


def module_history_text(base: BaseView, candidates: list[str]) -> str | None:
    for candidate in candidates:
        found = subprocess.run(["git", "-C", str(base.root), "log", "-n", "1", "--format=%H", "--diff-filter=D", "--",
                                candidate], capture_output=True, text=True)
        commit = found.stdout.strip()
        if found.returncode != 0 or not commit:
            continue
        shown = subprocess.run(["git", "-C", str(base.root), "show", f"{commit}^:{candidate}"], capture_output=True,
                               text=True)
        if shown.returncode == 0:
            return shown.stdout
    return None


def moved_module(module: str, base: BaseView) -> str | None:
    folders = crate_folders(base)
    candidates = module_files(module, folders)
    before = module_history_text(base, candidates) if candidates else None
    names = public_names(rust_code_only(before)) if before else set()
    if not names:
        return None
    for crate, folder in sorted(folders.items()):
        source = base.root / folder / "src"
        for path in sorted(source.rglob("*.rs")) if source.is_dir() else []:
            parts = list(path.relative_to(source).with_suffix("").parts)
            parts = parts[:-1] if parts[-1] == "mod" else [] if parts in (["lib"], ["main"]) else parts
            text = base.text(path.relative_to(base.root).as_posix())
            if text is not None and names <= public_names(rust_code_only(text)) and "::".join([crate] + parts) != module:
                return "::".join([crate] + parts)
    return None
READY_REASON = "every WorkNode in its waiting_on has landed"
RETURNED_REASON = "the base holds the module again, or its enforcer has landed"


def deferred_ids(receipt: Any, state: str | None = None) -> list[str]:
    return [str(row.get("check_id")) for row in (receipt or {}).get("deferred_checks") or []
            if isinstance(row, dict) and (state is None or row.get("state", "waiting") == state)]


def omitted_reasons(receipt: Any) -> dict[str, str]:
    return {str(row.get("check_id")): str(row.get("reason")) for row in (receipt or {}).get("omitted_checks") or []
            if isinstance(row, dict)}


def mark_ready(receipt: dict[str, Any], worknode: dict[str, Any], folder: Path, lineage: Lineage,
               since: dict[str, Any] | None) -> None:
    earlier = set(deferred_ids(since))
    omitted = omitted_reasons(since)
    for value, generation, _ in lineage.nodes:
        for _, _, path in numbered_receipts(folder, value, generation):
            if RECEIPT_NAME.fullmatch(path.name)["base"] != "gate":
                try:
                    loaded = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                earlier |= set(deferred_ids(loaded))
                for check_id, reason in omitted_reasons(loaded).items():
                    omitted.setdefault(check_id, reason)
    waiting = set(deferred_ids(receipt)) | set(omitted_reasons(receipt))
    owned = set(check_owners(worknode))
    if worknode_set(worknode.get("worknode_id")) == "L":
        earlier, omitted = earlier - set(omitted), {}
    receipt["deferred_checks"] = sorted(receipt["deferred_checks"] + [
        dict({"check_id": check_id, "state": "ready", "reason": READY_REASON if check_id in earlier else RETURNED_REASON,
              "waiting_on": []}, **({"omitted_before": omitted[check_id]} if check_id in omitted else {}))
        for check_id in sorted((earlier | set(omitted)) - waiting) if check_id in owned],
        key=lambda row: str(row.get("check_id")))


def split_group(unit_id: str, worknode_id: str, index: PlanIndex, known: dict[str, dict[str, Any]],
                graph: "WorkGraph | None", reader: "WorkNodeReader | None" = None) -> list[str]:
    if unit_id not in index.deferrals:
        return [worknode_id]
    reader = reader or WorkNodeReader(known, graph)
    group = {node_id for node_id in (graph.nodes if graph is not None else []) if unit_id in reader.units(node_id)}
    group |= {other_id for other_id, document in known.items()
              if unit_id in ((document.get("request") or {}).get("source_plan_unit_ids") or [])}
    return sorted(group | {worknode_id})


def undrafted(document: dict[str, Any], other_id: str, reader: "WorkNodeReader") -> bool:
    return other_id in reader.skeletons or contains_fill(document.get("title"))


def reach_enforcers(contract: str, key: Any, surface: str, worknode_id: str, known: dict[str, dict[str, Any]],
                    graph: "WorkGraph | None", reader: "WorkNodeReader | None" = None,
                    ref: str | None = None) -> list[str]:
    reader = reader or WorkNodeReader(known, graph)
    text = str(key)
    acceptance = percent_decoded(text.removeprefix("criterion:")) if text.startswith("criterion:") else None
    claimers: set[str] = set()
    carriers: set[str] = set()
    holders: set[str] = set()
    for other_id in sorted(set(known) | set(graph.nodes if graph is not None else [])):
        if other_id == worknode_id or not counts_for(worknode_id, other_id):
            continue
        document = reader.read(other_id)
        if document is None:
            if graph is not None and surface in graph.units_of(other_id):
                holders.add(other_id)
            continue
        if other_id in known and plan_only(document):
            continue
        if claims_rule(held_claims(document, contract), text, surface, ref):
            claimers.add(other_id)
        if acceptance and traces_acceptance(document, acceptance):
            carriers.add(other_id)
        if surface in source_units(document) and (undrafted(document, other_id, reader) or (
                not acceptance and not has_held_entry(document, contract))):
            holders.add(other_id)
    if acceptance:
        return sorted(claimers | carriers | holders)
    return sorted(claimers) if claimers else sorted(holders)


def bind(paths: list[Path], index: PlanIndex, graph: WorkGraph | None, known_paths: list[Path], out: Path,
         base_root: Path | None, landed: dict[str, str] | None,
         since_path: Path | None = None) -> tuple[list[str], list[tuple[Path, dict[str, Any], str]]]:
    known: dict[str, dict[str, Any]] = {}
    files: dict[str, Path] = {}
    for path in list(known_paths) + list(paths):
        document = json.loads(path.read_text(encoding="utf-8"))
        known[document.get("worknode_id", path.stem)] = document
        files[document.get("worknode_id", path.stem)] = path
    base = BaseView(base_root) if base_root is not None else None
    problems: list[str] = []
    if base is not None and base.commit() is None:
        return [f"--base-root {base_root} has no git HEAD, so the base commit cannot be named"], []
    if landed is not None and base is None:
        return ["--landed marks a dispatch bind, which needs --base-root (the exact base)"], []
    since: dict[str, Any] | None = None
    since_ref: dict[str, Any] | None = None
    if since_path is not None:
        if landed is None:
            return ["--since names the binding receipt a check was written against, and lists rechecks only in a "
                    "dispatch bind: it needs --landed"], []
        since_ref = {"path": str(since_path), "sha256": sha256_file(since_path) if since_path.is_file() else None}
    written: list[tuple[Path, dict[str, Any], str]] = []
    for path in paths:
        worknode = json.loads(path.read_text(encoding="utf-8"))
        worknode_id = worknode["worknode_id"]
        if since_path is not None:
            since, trouble = given_receipt(since_path, worknode, "--since")
            if trouble:
                problems.extend(f"{worknode_id}: {problem}" for problem in trouble)
                continue
        found, receipt = bind_worknode(worknode, index, known, graph, base, landed, files, since, since_ref)
        sha = receipt["content_sha256"]
        lineage = content_lineage(lineage_folders(out), worknode_id, sha, receipt["generation"], out)
        gate_path, gate_receipt, trouble, _ = newest_gate_receipt(out, worknode_id, lineage)
        if receipt["dispatch"]:
            if gate_path is None:
                found.append(f"{worknode_id}: bind --landed compares each uses provider with the gate's binding receipt, "
                             f"and {out}/{worknode_id}/ holds no gate binding receipt "
                             "(<content_sha256>.g<generation>.gate.<n>.json) for content_sha256 "
                             f"{sha[:12]} or a content its links lead back from; the managing step's bind before the "
                             "gate writes it")
            elif trouble:
                found.append(f"{worknode_id}: {trouble}")
            else:
                found += provider_problems(worknode_id, receipt["uses"], gate_receipt, gate_path)
        if found:
            problems.extend(found)
            continue
        if not receipt["dispatch"] and past_gate(worknode):
            if gate_path is None:
                problems.append(f"{worknode_id}: is past the gate (status {worknode.get('status')}), and {out}/"
                                f"{worknode_id}/ holds no gate binding receipt (<content_sha256>.g<generation>.gate.<n>"
                                f".json) for content_sha256 {sha[:12]} or a content its links lead back from; bind writes "
                                "no gate receipt past the gate, for any content: a WorkNode that returns to the gate "
                                "moves back to checked first, and dispatch binds the others")
            elif trouble:
                problems.append(f"{worknode_id}: is past the gate (status {worknode.get('status')}), and the gate binding "
                                f"receipt its lineage leads to is refused: {trouble}")
            else:
                written.append((gate_path, receipt, "past_gate"))
            continue
        if receipt["dispatch"]:
            mark_ready(receipt, worknode, out / worknode_id, lineage, since)
        stem = receipt_stem(sha, receipt["generation"], receipt["base_commit"] if receipt["dispatch"] else None)
        target, made = write_numbered(out / worknode_id, stem, canonical_bytes(receipt))
        written.append((target, receipt, "written" if made else "matched"))
    return problems, written


class RecompileRefused(Exception):
    pass


def screen_look_gap(document: dict[str, Any], screen: Any, catalogue: ScreenCatalogue) -> dict[str, Any] | None:
    if not isinstance(screen, dict) or screen.get("look") or not screen.get("pm7_screen") or contains_fill(document):
        return None
    screen_id = str(screen["pm7_screen"])
    units = sorted(document["request"]["source_plan_unit_ids"])
    gap_key = "|".join(units + ["unsettled_detail", f"screen look {screen_id}"])
    finding_id = f"F-{document['worknode_id']}-screen-look"
    if any(finding.get("finding_id") == finding_id or gap_key in str(finding.get("text", ""))
           for finding in document.get("findings") or []):
        return None
    looks = catalogue.looks(screen_id)
    return {"finding_id": finding_id, "kind": "unsettled_detail", "plan_unit_id": units[0], "disposition": "open_gap",
            "severity": "medium",
            "text": f"context.screen {screen_id} has no look, and nobody infers look from theme. The catalogue has "
                    f"{', '.join(looks) if looks else 'no look'} for this screen. The managing step settles it with a "
                    f"decision record and writes look; gap key {gap_key}."}


def recompile_gap(document: dict[str, Any]) -> str | None:
    try:
        lists = {"request.ordering.depends_on": document["request"]["ordering"]["depends_on"],
                 "request.write_set_candidates": document["request"]["write_set_candidates"],
                 "context.depends_outside_ids": document["context"]["depends_outside_ids"],
                 "assumptions": document["assumptions"]}
        render_criteria(document)
    except (KeyError, TypeError) as error:
        return f"{type(error).__name__} {error}"
    wrong = [name for name, value in lists.items() if not isinstance(value, list)]
    return f"{', '.join(wrong)} not a list" if wrong else None


def key_areas(entries: list[Any]) -> set[str]:
    return {match["area"] for match in (T3_KEY.fullmatch(str(entry)) for entry in entries) if match}


def t3_refresh(document: dict[str, Any], tags: T3Tags,
               refs: T3Refs) -> tuple[list[str], list[dict[str, Any]], list[str], list[dict[str, str]]]:
    units = document["request"]["source_plan_unit_ids"]
    entries = t3_prefill_entries(units, tags, refs)
    prefill = prefill_keys(entries)
    prefill_areas = key_areas(prefill)
    keys, other = t3_keys(document)
    old_prefill = document.get("t3_refs_prefill")
    if isinstance(old_prefill, list):
        old_keys = prefill_keys(old_prefill)
        old_areas = key_areas(old_keys)
        drafter_areas = [area for area in keys if area not in old_areas]
        drafter_other = [entry for entry in other if entry not in old_keys]
        dropped = sorted(old_areas - prefill_areas - set(drafter_areas))
    else:
        drafter_areas, drafter_other, dropped = list(keys), list(other), []
    for area in sorted(prefill_areas | set(drafter_areas)):
        if refs.trouble(area):
            raise RecompileRefused(f"{document['worknode_id']}: T3 area {area}'s reference at {refs.path(area).as_posix()}/ "
                                   f"is refused: {refs.trouble(area)}")
    fresh = list(prefill)
    written = set(prefill_areas)
    for area in drafter_areas:
        if area in written:
            continue
        if refs.digest(area) is None:
            raise RecompileRefused(f"{document['worknode_id']}: t3_refs key t3:{area} names T3 area {area}, which has no "
                                   f"reference at {refs.path(area).as_posix()}/")
        fresh.append(refs.key(area))
        written.add(area)
    fresh += [entry for entry in drafter_other if entry not in fresh]
    waiting = [dict(entry, worknode_id=document["worknode_id"]) for entry in t3_waiting(units, tags, refs)]
    return fresh, entries, dropped, waiting


def t3_unit_state(unit_id: str, tags: T3Tags) -> str:
    entry = tags.units.get(unit_id)
    if entry is None:
        return "untagged"
    if entry.get("state") == T3_SETTLED_STATE:
        return T3_SETTLED_STATE
    return f"{entry.get('state')} in {'+'.join(entry.get('areas') or []) or 'no area'}"


def t3_membership_gaps(document: dict[str, Any], old_prefill: Any, entries: list[dict[str, Any]],
                       tags: T3Tags) -> list[tuple[dict[str, Any], str]]:
    if contains_fill(document) or not isinstance(old_prefill, list):
        return []
    now = {area: set(entry["unit_ids"]) for entry in entries for area in key_areas([entry["key"]])}
    gaps = []
    for old in old_prefill:
        if not isinstance(old, dict):
            continue
        for area in sorted(key_areas([old.get("key")])):
            if not now.get(area):
                continue
            for unit_id in sorted(set(old.get("unit_ids") or []) - now[area]):
                state = t3_unit_state(unit_id, tags)
                gap_key = "|".join([unit_id, "unsettled_detail", f"t3 membership {area} tagged -> {state}"])
                if any(finding.get("finding_id") == gap_key or f"gap key {gap_key}." in str(finding.get("text", ""))
                       for finding in document.get("findings") or []):
                    continue
                gaps.append(({"finding_id": gap_key,
                              "kind": "unsettled_detail", "plan_unit_id": unit_id, "disposition": "open_gap",
                              "severity": "medium",
                              "text": f"{unit_id} gave this WorkNode's pre-fill key for T3 area {area}, and pm-build-coord's "
                                      f"T3 tags now give it {state}, while {', '.join(sorted(now[area]))} keep the key. The "
                                      f"managing AI confirms whether the checks drawn from that area for {unit_id} still "
                                      f"belong, with a decide record; gap key {gap_key}."},
                             f"open_gap added: {unit_id} left T3 area {area} ({state})"))
    return gaps


def t3_confirm_gaps(document: dict[str, Any], old_prefill: Any, tags: T3Tags) -> list[tuple[dict[str, Any], str]]:
    if contains_fill(document) or not isinstance(old_prefill, list) or not any(isinstance(entry, str)
                                                                               for entry in old_prefill):
        return []
    units = document["request"]["source_plan_unit_ids"]
    tagged = t3_tagged(units, tags)
    gaps = []
    for key in prefill_keys(old_prefill):
        areas = sorted(key_areas([key]))
        area = areas[0] if areas else key
        in_area = sorted(unit_id for unit_id, entry in tagged.items()
                         if (area in (entry.get("areas") or []) and entry.get("state") != T3_SETTLED_STATE)
                         or (not areas and entry.get("state") == T3_SETTLED_STATE))
        if not in_area:
            continue
        gap_key = "|".join(in_area + ["unsettled_detail", f"t3 pre-fill key {area} confirm"])
        gaps.append(({"finding_id": f"F-{document['worknode_id']}-t3-confirm-{look_key(area) or 'key'}",
                      "kind": "unsettled_detail", "plan_unit_id": in_area[0], "disposition": "open_gap", "severity": "medium",
                      "text": f"The compiler's pre-fill key {key} was written by 0.10.0 without the units that gave it; the "
                              f"T3 tags now put {', '.join(in_area)} there. The managing AI "
                              f"confirms the key once, with a decide record; gap key {gap_key}."},
                     f"open_gap added to confirm the 0.10.0 pre-fill key {key}"))
    return gaps


def t3_dropped_gaps(document: dict[str, Any], dropped: list[str], tags: T3Tags) -> list[tuple[dict[str, Any], str]]:
    if contains_fill(document) or not dropped:
        return []
    units = document["request"]["source_plan_unit_ids"]
    tagged = t3_tagged(units, tags)
    gaps = []
    for area in dropped:
        in_area = [unit_id for unit_id, entry in sorted(tagged.items()) if area in (entry.get("areas") or [])]
        holders = in_area or units[:1]
        states = ", ".join(f"{unit_id} {tagged[unit_id].get('state')}" for unit_id in in_area) or "none"
        gap_key = "|".join(sorted(holders) + ["unsettled_detail", f"t3 pre-fill key {area} dropped"])
        gaps.append(({"finding_id": f"F-{document['worknode_id']}-t3-dropped-{area}", "kind": "unsettled_detail",
                      "plan_unit_id": holders[0], "disposition": "open_gap", "severity": "medium",
                      "text": f"The compiler's pre-fill key t3:{area} dropped out of t3_refs: no unit of this WorkNode is now "
                              f"tagged in T3 area {area} in a state but contract-only (units tagged there now: {states}). "
                              "The managing AI confirms whether that area's checks still belong, with a decide record; "
                              f"gap key {gap_key}."},
                     f"open_gap added for the dropped pre-fill key t3:{area}"))
    return gaps


def t3_digest_gaps(document: dict[str, Any], before: list[str], after: list[str],
                   tags: T3Tags) -> list[tuple[dict[str, Any], str]]:
    if contains_fill(document):
        return []
    old: dict[str, set[str | None]] = collections.defaultdict(set)
    for ref in before:
        match = T3_KEY.fullmatch(str(ref))
        if match:
            old[match["area"]].add(match["digest"])
    units = document["request"]["source_plan_unit_ids"]
    tagged = t3_tagged(units, tags)
    gaps = []
    for ref in after:
        match = T3_KEY.fullmatch(ref)
        if not match or not match["digest"] or old.get(match["area"]) == {match["digest"]}:
            continue
        area, digest = match["area"], match["digest"]
        in_area = [unit_id for unit_id, entry in sorted(tagged.items()) if area in (entry.get("areas") or [])]
        holders = in_area or units[:1]
        previous = ", ".join(sorted(value for value in old.get(area, set()) if value)) or "none"
        earlier = sorted(value for value in old.get(area, set()) if value)
        gap_key = "|".join(sorted(holders) + ["unsettled_detail",
                                              f"t3 reference {area}@{earlier[0] if earlier else 'none'} -> {digest}"])
        finding = {"finding_id": f"F-{document['worknode_id']}-t3-{area}-{earlier[0] if earlier else 'none'}-{digest}",
                   "kind": "unsettled_detail",
                   "plan_unit_id": holders[0], "disposition": "open_gap", "severity": "medium",
                   "text": f"T3 area {area}'s reference now has digest {digest} (before: {previous}); this WorkNode's units "
                           f"tagged in the area: {', '.join(in_area) or 'none (the key was added by hand)'}. Read the "
                           "reference against the checks: each failure case it lists for these units has a check, or "
                           "the reference sets it aside, or the WorkNode goes back to its drafter for the missing check "
                           "or finding. The managing AI settles this with a decide record that quotes the reference; "
                           f"gap key {gap_key}."}
        gaps.append((finding, f"open_gap added for T3 area {area}: digest {previous} -> {digest}"))
    return gaps


def recompile(paths: list[Path], graph: WorkGraph | None, known_paths: list[Path], clock_seam: str | None,
              clock_seam_worknode: str | None, index: PlanIndex | None = None, tags: T3Tags | None = None,
              refs: T3Refs | None = None,
              catalogue: ScreenCatalogue | None = None) -> tuple[dict[Path, dict[str, Any]], dict[str, Any]]:
    if tags is not None and tags.error:
        raise RecompileRefused(tags.error)
    if tags is not None and refs is None:
        raise RecompileRefused("--t3-tags needs --t3-refs-root, so each t3_refs key carries its reference's digest")
    if clock_seam_worknode and not clock_seam:
        raise RecompileRefused("--clock-seam-worknode needs --clock-seam")
    if clock_seam and not CLOCK_SEAM_NAME.fullmatch(clock_seam):
        raise RecompileRefused(f"--clock-seam {clock_seam!r} is not <crate path>::<Type>")
    documents: dict[Path, dict[str, Any]] = {}
    pins: dict[Path, str] = {}
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        gap = recompile_gap(document)
        if gap:
            raise RecompileRefused(f"{path} cannot be recompiled: {gap}")
        documents[path] = document
        pins[path] = content_sha256(document)
    by_id = {document["worknode_id"]: document for document in documents.values()}
    known = {}
    for path in known_paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        known[document["worknode_id"]] = document
    known.update(by_id)
    if clock_seam_worknode and clock_seam_worknode not in known and (graph is None or clock_seam_worknode not in graph.nodes):
        raise RecompileRefused(f"--clock-seam-worknode {clock_seam_worknode} is in neither the files, --worknodes nor the "
                               "WorkGraph")
    edges: dict[str, set[str]] = collections.defaultdict(set)
    if graph is not None:
        for node_id, node in graph.nodes.items():
            edges[node_id] |= set(node.get("depends_on", []))
    for worknode_id, document in by_id.items():
        ordering = document["request"]["ordering"]
        edges[worknode_id] = set(ordering["depends_on"]) | set(ordering.get("required_before_start", []))
    if index is not None:
        failures = [text for text in graph_journey_problems(known, graph, build_phases(index.root))
                    if "cycles through journey edges" not in text]
        if failures:
            raise RecompileRefused("the WorkGraph's journeys fail journey-targets or journey-phase, so no file is "
                                   "written: " + "; ".join(failures))
    journeys = journey_edges(known)
    completion = completion_edges(known)
    for owner, listed in journeys.items():
        completion[owner] |= set(listed)

    def joined() -> dict[str, set[str]]:
        together: dict[str, set[str]] = collections.defaultdict(set)
        for node, targets in list(edges.items()) + list(completion.items()):
            together[node] |= set(targets)
        return together

    cycles = find_cycles(joined())
    if cycles:
        named = journey_cycles(cycles, journeys, completion)
        raise RecompileRefused("; ".join(text for _, text in named) if named else
                               "the ordering already cycles: " + "; ".join(" -> ".join(cycle) for cycle in cycles))
    changes: dict[str, list[str]] = collections.defaultdict(list)
    stubs: list[dict[str, Any]] = []
    t3_waiting_entries: list[dict[str, str]] = []
    bindings: dict[str, dict[str, Any]] = {}
    if clock_seam:
        seam_from, seam_type = clock_seam.rsplit("::", 1)
        for worknode_id, document in by_id.items():
            held = [assumption for assumption in document["assumptions"] if assumption["key"] == CLOCK_SEAM_STUB]
            if not held:
                continue
            document["assumptions"] = [assumption for assumption in document["assumptions"]
                                       if assumption["key"] != CLOCK_SEAM_STUB]
            uses = document.setdefault("uses", [])
            if not any(entry.get("name") == seam_type and entry.get("from") == seam_from for entry in uses):
                uses.append({"name": seam_type, "from": seam_from, "why": "time through the clock seam, never a real "
                                                                          "clock (replaces stub:clock-seam)"})
            changes[worknode_id].append(f"stub:clock-seam replaced by uses {seam_from}::{seam_type}")
            stubs.append({"worknode_id": worknode_id, "uses": clock_seam, "worknode": clock_seam_worknode})
            if clock_seam_worknode and clock_seam_worknode != worknode_id:
                ordering = document["request"]["ordering"]
                if clock_seam_worknode not in ordering["depends_on"]:
                    ordering["depends_on"] = sorted(set(ordering["depends_on"]) | {clock_seam_worknode})
                    edges[worknode_id].add(clock_seam_worknode)
                    if clock_seam_worknode in by_id:
                        seam_ordering = by_id[clock_seam_worknode]["request"]["ordering"]
                        seam_ordering["unblocks"] = sorted(set(seam_ordering.get("unblocks", [])) | {worknode_id})
                    changes[worknode_id].append(f"depends on the clock seam's WorkNode {clock_seam_worknode}")
    order = graph_order(joined())

    def reaches(start: str, goal: str) -> bool:
        stack, seen = [start], set()
        while stack:
            node = stack.pop()
            if node == goal:
                return True
            if node not in seen:
                seen.add(node)
                stack.extend(edges.get(node, ()))
        return False

    added: list[dict[str, Any]] = []
    ids = sorted(by_id, key=lambda item: (order.get(item, len(order)), item))
    for position, earlier in enumerate(ids):
        for later in ids[position + 1:]:
            shared = overlapping_paths(set(by_id[earlier]["request"]["write_set_candidates"]) - {FILL},
                                       set(by_id[later]["request"]["write_set_candidates"]) - {FILL})
            if not shared or reaches(later, earlier) or reaches(earlier, later):
                continue
            ordering = by_id[later]["request"]["ordering"]
            ordering["depends_on"] = sorted(set(ordering["depends_on"]) | {earlier})
            reason = f"ordered after {earlier}: both write {', '.join(shared)}"
            ordering["ordering_reason"] = f"{ordering['ordering_reason']}; {reason}" if ordering.get("ordering_reason") else reason
            earlier_ordering = by_id[earlier]["request"]["ordering"]
            earlier_ordering["unblocks"] = sorted(set(earlier_ordering.get("unblocks", [])) | {later})
            edges[later].add(earlier)
            added.append({"worknode_id": later, "depends_on": earlier, "paths": shared})
            changes[later].append(reason)
    cycles = find_cycles(joined())
    if cycles:
        named = journey_cycles(cycles, journeys, completion)
        raise RecompileRefused("ordering the write sets would cycle: " + "; ".join(
            [text for _, text in named] or [" -> ".join(cycle) for cycle in cycles]))
    order = graph_order(joined())
    for owner, listed in sorted(journeys.items()):
        if owner not in by_id:
            continue
        ordering = by_id[owner]["request"]["ordering"]
        before = list(ordering.get("required_before_completion") or [])
        after = sorted(set(before) | set(listed))
        if after != before:
            ordering["required_before_completion"] = after
            changes[owner].append(f"required_before_completion holds the journeys' WorkNodes {', '.join(sorted(listed))}")
    holders: dict[str, list[str]] = collections.defaultdict(list)
    for worknode_id, document in known.items():
        for unit_id in document.get("request", {}).get("source_plan_unit_ids", []):
            holders[unit_id].append(worknode_id)

    def unit_owner(unit_id: str) -> str | None:
        if graph is not None and unit_id in graph.coverage:
            return graph.coverage[unit_id]
        return max(holders[unit_id]) if holders.get(unit_id) else None

    for worknode_id, document in by_id.items():
        fresh = [prerequisite_entry(other, known) for other in sorted(
            expected_prerequisites(document, unit_owner), key=lambda other: (order.get(other, len(order)), other))]
        if document.get("prerequisites") != fresh:
            changes[worknode_id].append("prerequisites refreshed")
            document["prerequisites"] = fresh
        rendered = render_criteria(document)
        if document["request"].get("acceptance_criteria") != rendered:
            changes[worknode_id].append("saved criteria rendered again")
            document["request"]["acceptance_criteria"] = rendered
        if index is not None:
            binding = render_test_binding(document, index)
            if document["request"].get("test_binding") != binding:
                changes[worknode_id].append("test binding rendered again")
                document["request"]["test_binding"] = binding
            bindings[worknode_id] = binding
        if catalogue is not None:
            screen = (document.get("context") or {}).get("screen")
            design = catalogue.design_source(screen) if isinstance(screen, dict) and not contains_fill(screen) else None
            if design and document.get("design_source") != design:
                changes[worknode_id].append(f"design_source written from the screen catalogue ({design['path']}"
                                            + (f", manifest {design['manifest']['path']}" if design.get("manifest") else "")
                                            + ")")
                document["design_source"] = design
            look_gap = screen_look_gap(document, screen, catalogue)
            if look_gap is not None:
                document.setdefault("findings", []).append(look_gap)
                changes[worknode_id].append(f"open_gap added: context.screen {screen.get('pm7_screen')} has no look")
        if tags is not None and refs is not None:
            old_prefill = copy.deepcopy(document.get("t3_refs_prefill"))
            fresh, prefill, dropped, waiting = t3_refresh(document, tags, refs)
            t3_waiting_entries.extend(waiting)
            gaps = (t3_dropped_gaps(document, dropped, tags) + t3_membership_gaps(document, old_prefill, prefill, tags)
                    + t3_confirm_gaps(document, old_prefill, tags))
            if fresh and document.get("t3_refs") != fresh:
                gaps = t3_digest_gaps(document, list(document.get("t3_refs") or []), fresh, tags) + gaps
                changes[worknode_id].append("t3_refs refreshed")
                document["t3_refs"] = fresh
            elif not fresh and "t3_refs" in document:
                changes[worknode_id].append("t3_refs removed: no T3-tagged unit and no key")
                del document["t3_refs"]
            if prefill and document.get("t3_refs_prefill") != prefill:
                changes[worknode_id].append("t3_refs_prefill written")
                document["t3_refs_prefill"] = prefill
            elif not prefill and "t3_refs_prefill" in document:
                changes[worknode_id].append("t3_refs_prefill removed: the compiler writes no key")
                del document["t3_refs_prefill"]
            held = {finding.get("finding_id") for finding in document.get("findings", [])}
            for finding, note in gaps:
                if finding["finding_id"] not in held:
                    document.setdefault("findings", []).append(finding)
                    changes[worknode_id].append(note)
    generations = []
    for path, document in documents.items():
        after = content_sha256(document)
        if handed_off_now(document) and after != pins[path]:
            before = document.get("generation", 0)
            document["generation"] = before + 1
            generations.append({"worknode_id": document["worknode_id"], "status": document["status"], "from": before,
                                "to": before + 1, "content_sha256_before": pins[path], "content_sha256_after": after})
            changes[document["worknode_id"]].append(f"generation {before} -> {before + 1}: handed-off content changed")
    receipt = {"command": "recompile", "compiler_version": COMPILER_VERSION,
               "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "workgraph_inputs": graph.inputs if graph is not None else [],
               "worknode_inputs": [{"path": str(path), "sha256": sha256_file(path)} for path in known_paths],
               "clock_seam": clock_seam, "clock_seam_worknode": clock_seam_worknode, "edges_added": added,
               "stubs_replaced": stubs,
               "plan_root": str(index.root) if index is not None else None,
               "t3_tags": {"path": str(tags.path), "sha256": tags.sha256} if tags is not None else None,
               "t3_refs": refs.record() if refs is not None and tags is not None else None,
               "screen_catalogue": {"path": str(catalogue.path), "sha256": catalogue.sha256} if catalogue is not None else None,
               "t3_waiting": t3_waiting_entries, "generations": generations,
               "files": [{"path": str(path), "worknode_id": document["worknode_id"], "sha256_before": sha256_file(path),
                          "build_phase": document["request"]["ordering"].get("build_phase"),
                          "changes": changes.get(document["worknode_id"], []),
                          "test_binding": bindings.get(document["worknode_id"])}
                         for path, document in documents.items()]}
    return documents, receipt



class UnblockRefused(Exception):
    pass


def criteria_sha256(criteria: Any) -> str:
    text = json.dumps(criteria, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def gate_lines(paths: list[Path]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    lines: list[dict[str, Any]] = []
    inputs = []
    for path in paths:
        inputs.append({"path": str(path), "sha256": sha256_file(path)})
        for number, text in jsonl_records(path):
            try:
                record = json.loads(text)
            except ValueError as error:
                raise UnblockRefused(f"gate output {path} line {number} is not JSON ({error})") from error
            if isinstance(record, dict):
                lines.append(record)
    return lines, inputs


def evidence_receipts(paths: list[Path]) -> list[tuple[str, dict[str, Any]]]:
    found = []
    for path in paths:
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise UnblockRefused(f"evidence {path} is not one JSON object ({error})") from error
        if not isinstance(receipt, dict) or receipt.get("kind") not in UNBLOCK_KINDS:
            raise UnblockRefused(f"evidence {path} is not a completeness or referee receipt")
        found.append((f"{path.resolve()}@{sha256_file(path)}", receipt))
    return found


def lineage_receipts(bind_folder: Path, worknode_id: str, lineage: list[str]) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    nodes = lineage.nodes if isinstance(lineage, Lineage) else [(value, None, None) for value in lineage]
    for value, generation, _ in nodes:
        rows = numbered_receipts(bind_folder / worknode_id, value, generation)
        gate = [row for row in rows if row[2].name.split(".")[2] == "gate"]
        dispatch = [row for row in rows if row[2].name.split(".")[2] != "gate"]
        found += [(path, value) for _, _, path in sorted(gate, reverse=True) + sorted(dispatch, reverse=True)]
    return found


def bound_receipt_ref(bind_folder: Path, worknode_id: str, lineage: list[str]) -> str | None:
    for candidate, value in lineage_receipts(bind_folder, worknode_id, lineage):
        receipt, trouble = read_bind_receipt(candidate, worknode_id, value)
        if receipt is not None and receipt.get("verdict") == "bound":
            return f"{candidate.resolve()}@{sha256_file(candidate)}"
    return None


def binding_gaps_for(bind_folder: Path, worknode_id: str, lineage: list[str], unit_id: str) -> list[str]:
    for candidate, value in lineage_receipts(bind_folder, worknode_id, lineage):
        receipt, trouble = read_bind_receipt(candidate, worknode_id, value)
        if receipt is not None and receipt.get("verdict") == "gap":
            return [f"{gap.get('surface')}: {gap.get('missing')}" for gap in receipt.get("gaps") or []
                    if f"deferred {unit_id} " in f"{gap.get('surface')} "]
    return []


def unit_evidence(worknode_id: str, unit_id: str, entry: dict[str, Any] | None, lineage: list[str],
                  gate: list[dict[str, Any]], evidence: list[tuple[str, dict[str, Any]]],
                  bind_folder: Path) -> tuple[dict[str, str] | None, list[str]]:
    if not isinstance(entry, dict):
        return None, ["no deferred entry"]
    missing = []
    if not any(line.get("worknode_id") == worknode_id and line.get("verdict") == "pass"
               and line.get("content_sha256") in lineage for line in gate):
        missing.append(f"a gate line passing {worknode_id} at content_sha256 {lineage[0][:12]} (or content an unblock "
                       "link leads from)")
    wanted = criteria_sha256(entry.get("criteria"))
    refs: dict[str, str] = {}
    for kind in UNBLOCK_KINDS:
        if kind == "referee" and not entry.get("risky"):
            continue
        match = next((ref for ref, receipt in evidence if receipt.get("kind") == kind
                      and receipt.get("plan_unit_id") == unit_id and receipt.get("verdict") == "pass"
                      and receipt.get("criteria_sha256") == wanted and receipt.get("content_sha256") in lineage), None)
        if match is None:
            missing.append(f"a passing {kind} receipt for {unit_id} naming criteria_sha256 {wanted[:12]} and this content")
        else:
            refs[f"{kind}_check_ref"] = match
    binding = bound_receipt_ref(bind_folder, worknode_id, lineage)
    if binding is None:
        gaps = binding_gaps_for(bind_folder, worknode_id, lineage, unit_id)
        missing.append(f"a bound binding receipt in {bind_folder}/{worknode_id}/ for this content"
                       + (f" (its receipt has test gaps for this unit: {'; '.join(gaps)})" if gaps else ""))
    else:
        refs["test_binding_receipt_ref"] = binding
    return (None, missing) if missing else (refs, [])


def write_together(documents: dict[Path, bytes]) -> None:
    staged: list[tuple[Path, Path]] = []
    try:
        for path, data in documents.items():
            temporary = path.with_name(f".{path.name}.unblock-{os.getpid()}.tmp")
            temporary.write_bytes(data)
            staged.append((temporary, path))
    except OSError:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)
        raise
    for temporary, path in staged:
        os.replace(temporary, path)


def from_generation_pairs(values: list[str]) -> dict[str, int]:
    pairs: dict[str, int] = {}
    for value in values:
        worknode_id, separator, number = value.partition("=")
        if not separator or not worknode_id or not re.fullmatch(r"[0-9]+", number):
            raise UnblockRefused(f"--from-generation {value!r} is not <worknode_id>=<generation>")
        if pairs.setdefault(worknode_id, int(number)) != int(number):
            raise UnblockRefused(f"--from-generation gives {worknode_id} two generations ({pairs[worknode_id]} and {number})")
    return pairs


def read_unblock_link(path: Path) -> dict[str, Any] | None:
    try:
        link = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return link if isinstance(link, dict) else None


def unblock(paths: list[Path], index: PlanIndex, gate_paths: list[Path], evidence_paths: list[Path], graph: WorkGraph,
            known_paths: list[Path], handed_off: bool, from_generations: dict[str, int],
            bind_folder: Path | None = None) -> tuple[dict[Path, dict[str, Any]], dict[Path, bytes], dict[str, Any]]:
    if handed_off and not from_generations:
        raise UnblockRefused("--handed-off needs --from-generation <worknode_id>=<generation> for each WorkNode of the "
                             "intent, the generation the coordinator journalled before it ran unblock")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    registry_sha = sha256_file(index.registry_path)
    bind_folder = bind_folder or graph.paths[0].parent / "bind"
    link_folder = lineage_folders(bind_folder)[1]
    gate, gate_inputs = gate_lines(gate_paths)
    evidence = evidence_receipts(evidence_paths)
    documents: dict[Path, dict[str, Any]] = {}
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        pinned = (document.get("provenance") or {}).get("registry_sha256")
        if pinned != registry_sha:
            raise UnblockRefused(f"{path}: its compile pinned the deferral registry at sha256 {pinned}, and --root's "
                                 f"registry {index.registry_path} has {registry_sha}; unblock reads the compile's pinned "
                                 "plans")
        documents[path] = document
    by_id = {document["worknode_id"]: (path, document) for path, document in documents.items()}
    if from_generations:
        unnamed = sorted(set(by_id) - set(from_generations))
        if unnamed:
            raise UnblockRefused(f"{', '.join(unnamed)} given with no --from-generation while "
                                 f"{', '.join(sorted(from_generations))} have one; an intent names each WorkNode's "
                                 "generation before")
        stray = sorted(set(from_generations) - set(by_id))
        if stray:
            raise UnblockRefused(f"--from-generation names {', '.join(stray)}, not given as a file")
    holders: dict[str, set[str]] = collections.defaultdict(set)
    for node_id, node in graph.nodes.items():
        for unit_id in node.get("unit_ids") or []:
            holders[unit_id].add(node_id)
    others: dict[str, tuple[Path, dict[str, Any]]] = {}
    for known_path in known_paths:
        other = json.loads(known_path.read_text(encoding="utf-8"))
        others.setdefault(other.get("worknode_id", known_path.stem), (known_path, other))
        for unit_id in (other.get("request") or {}).get("source_plan_unit_ids") or []:
            holders[unit_id].add(other.get("worknode_id", known_path.stem))
    for worknode_id, (_, document) in by_id.items():
        for unit_id in document["request"]["source_plan_unit_ids"]:
            holders[unit_id].add(worknode_id)
    before = {worknode_id: content_sha256(document) for worknode_id, (_, document) in by_id.items()}
    held_units = sorted({unit_id for _, document in by_id.values() for unit_id in document["request"]["source_plan_unit_ids"]
                         if unit_id in index.deferrals
                         and index.deferrals[unit_id]["item_id"] in document["request"].get("blocker_refs", [])})
    for unit_id in held_units:
        criteria_of: dict[str, str] = {}
        for member in sorted(holders[unit_id]):
            source = by_id.get(member) or others.get(member)
            entry = next((entry for entry in (source[1].get("deferred") or [] if source else [])
                          if isinstance(entry, dict) and entry.get("plan_unit_id") == unit_id), None)
            if entry is not None:
                criteria_of[member] = criteria_sha256(entry.get("criteria"))
        if len(set(criteria_of.values())) > 1:
            raise UnblockRefused(f"split group {', '.join(sorted(holders[unit_id]))} of {unit_id}: the members' deferred "
                                 "entries hold different criteria ("
                                 + ", ".join(f"{member} {value[:12]}" for member, value in sorted(criteria_of.items()))
                                 + "); every member's entry holds the unit's whole criteria")
    written_earlier: dict[str, Path] = {}
    for worknode_id, given in sorted(from_generations.items()):
        path, document = by_id[worknode_id]
        generation = document.get("generation", 0)
        if generation == given:
            continue
        link_path = link_folder / worknode_id / link_name(before[worknode_id], generation)
        link = read_unblock_link(link_path) if link_path.is_file() else None
        if link is not None and link.get("generation_before") == given and link.get("after") == before[worknode_id]:
            written_earlier[worknode_id] = link_path
            continue
        raise UnblockRefused(f"{path}: {worknode_id} is at generation {generation} with content_sha256 "
                             f"{before[worknode_id]}, and --from-generation gives {given}; it is not at that generation, "
                             "and no unblock link leads from that generation to this content")
    lineages = {worknode_id: content_lineage(lineage_folders(bind_folder), worknode_id, sha,
                                             by_id[worknode_id][1].get("generation", 0), bind_folder)
                for worknode_id, sha in before.items()}
    ready: dict[tuple[str, str], dict[str, str]] = {}
    waits: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for worknode_id, (_, document) in by_id.items():
        if worknode_id in written_earlier:
            continue
        deferred = {entry.get("plan_unit_id"): entry for entry in document.get("deferred") or [] if isinstance(entry, dict)}
        for unit_id in document["request"]["source_plan_unit_ids"]:
            if unit_id not in index.deferrals or index.deferrals[unit_id]["item_id"] not in document["request"].get(
                    "blocker_refs", []):
                continue
            refs, missing = unit_evidence(worknode_id, unit_id, deferred.get(unit_id), lineages[worknode_id], gate,
                                          evidence, bind_folder)
            if refs is None:
                waits[worknode_id].append({"plan_unit_id": unit_id, "deferral_item_id": index.deferrals[unit_id]["item_id"],
                                           "missing": missing,
                                           "members": [{"member": worknode_id, "reason": "; ".join(missing)}]})
            else:
                ready[(worknode_id, unit_id)] = refs
    for unit_id in sorted({unit_id for _, unit_id in ready}):
        group = sorted(holders[unit_id])
        sources = [by_id.get(member) or others.get(member) for member in group]
        if len(group) < 2 or any(source is None for source in sources):
            continue
        item_id = index.deferrals[unit_id]["item_id"]
        owner = next(member for member, unit in ready if unit == unit_id)
        criteria = next((list(entry.get("criteria") or []) for entry in by_id[owner][1].get("deferred") or []
                         if isinstance(entry, dict) and entry.get("plan_unit_id") == unit_id), [])
        named = {position for source in sources for item in source[1].get("acceptance_items") or []
                 if item.get("deferral_item_id") == item_id for position in deferral_positions(item, len(criteria))}
        unnamed = [position for position in range(1, len(criteria) + 1) if position not in named]
        if not unnamed:
            continue
        reasons = [{"member": ", ".join(group), "criterion": position,
                    "reason": f"criterion {position} ({' '.join(str(criteria[position - 1]).split())[:120]}) is named by no "
                              "member's deferral_criteria"} for position in unnamed]
        for member, unit in list(ready):
            if unit != unit_id:
                continue
            del ready[(member, unit)]
            waits[member].append({"plan_unit_id": unit_id, "deferral_item_id": item_id,
                                  "missing": [f"split group {', '.join(group)}: criteria "
                                              f"{', '.join(map(str, unnamed))} named by no member's deferral_criteria"],
                                  "members": reasons})
    for (worknode_id, unit_id) in list(ready):
        group = sorted(holders[unit_id])
        item_id = index.deferrals[unit_id]["item_id"]
        absent, unready, alone, stale = [], [], [], []
        reasons: list[dict[str, str]] = []
        for member in group:
            if (member, unit_id) in ready:
                continue
            source = by_id.get(member) or others.get(member)
            done, trouble = cleared_unit(source[1], unit_id, item_id, source[0].parent) if source else (False, [])
            if done and not trouble:
                continue
            if done:
                stale.append(f"{member} cleared earlier, but {'; '.join(trouble)}")
                reasons.append({"member": member, "reason": f"cleared earlier, but {'; '.join(trouble)}"})
            elif member not in by_id:
                absent.append(member)
                reasons.append({"member": member, "reason": "not given as a file"})
            elif member in written_earlier:
                alone.append(member)
                reasons.append({"member": member, "reason": "left alone, already written by this intent"})
            else:
                unready.append(member)
                reasons.append({"member": member, "reason": "without its evidence"})
        if absent or unready or alone or stale:
            del ready[(worknode_id, unit_id)]
            waits[worknode_id].append({"plan_unit_id": unit_id, "deferral_item_id": item_id,
                                       "missing": [f"split group {', '.join(group)}: "
                                                   + "; ".join(([f"{', '.join(absent)} not given as files"] if absent else [])
                                                               + ([f"{', '.join(unready)} without its evidence"]
                                                                  if unready else [])
                                                               + ([f"{', '.join(alone)} left alone, already written by "
                                                                   "this intent"] if alone else [])
                                                               + stale)], "members": reasons})
    def unit_rows(worknode_id: str, document: dict[str, Any], blockers: list[str], cleared_now: list[str],
                  left_alone: bool) -> list[dict[str, Any]]:
        rows = []
        for entry in document.get("deferred") or []:
            if not isinstance(entry, dict):
                continue
            unit_id, item_id = entry.get("plan_unit_id"), entry.get("deferral_item_id")
            row: dict[str, Any] = {"plan_unit_id": unit_id, "deferral_item_id": item_id}
            if unit_id in cleared_now:
                row.update(state="cleared", when="now")
            elif item_id not in blockers:
                row.update(state="cleared", when="before")
            else:
                reasons = [reason for item in waits.get(worknode_id, []) if item["plan_unit_id"] == unit_id
                           for reason in item["members"]]
                row.update(state="waiting", waiting=reasons or [{
                    "member": worknode_id,
                    "reason": "left alone, already written by this intent; the next intent clears it" if left_alone
                    else "its dac- item is held, and the pinned registry defers no such unit"}])
            rows.append(row)
        return rows

    entries = []
    changed: dict[Path, bytes] = {}
    for worknode_id, (path, document) in by_id.items():
        request = document["request"]
        generation_before = document.get("generation", 0)
        blockers_before = list(request.get("blocker_refs", []))
        if worknode_id in written_earlier:
            entries.append({"path": str(path), "worknode_id": worknode_id, "sha256_before": sha256_file(path),
                            "content_sha256_before": before[worknode_id], "content_sha256_after": before[worknode_id],
                            "generation_before": generation_before, "generation_after": generation_before,
                            "removed": [], "still_waiting": [], "blocker_refs": list(request.get("blocker_refs", [])),
                            "fields": [], "status_change": None, "already_written": str(written_earlier[worknode_id]),
                            "outcome": "already_written", "waiting": [],
                            "units": unit_rows(worknode_id, document, blockers_before, [], True)})
            continue
        cleared = sorted(unit_id for owner, unit_id in ready if owner == worknode_id)
        handed = any(isinstance(entry, dict) and entry.get("state") == "intake_pending"
                     for entry in document.get("state_history") or [])
        fields: list[str] = []
        removed = []
        status_change = None
        if cleared and handed and not handed_off:
            raise UnblockRefused(f"{path}: {worknode_id} is handed off (its state_history holds intake_pending); unblock "
                                 "writes it only with --handed-off, under the coordinator's state lock")
        for unit_id in cleared:
            refs = ready[(worknode_id, unit_id)]
            entry = next(entry for entry in document["deferred"] if entry.get("plan_unit_id") == unit_id)
            entry["gate_verdict"] = "pass"
            entry.update(refs)
            item_id = index.deferrals[unit_id]["item_id"]
            request["blocker_refs"] = [ref for ref in request.get("blocker_refs", []) if ref != item_id]
            fields += [f"deferred[{unit_id}].{name}" for name in ["gate_verdict"] + sorted(refs)] + ["request.blocker_refs"]
            removed.append({"plan_unit_id": unit_id, "deferral_item_id": item_id, **refs})
        if cleared and not request.get("blocker_refs"):
            old_status, old_request = document.get("status"), request.get("status")
            reason = ("unblock: every deferred unit's evidence checked ("
                      + ", ".join(entry["deferral_item_id"] for entry in removed) + ")")
            if handed:
                document["status"], request["status"] = "ready", "intake_pending"
                document["generation"] = generation_before + 1
                document.setdefault("state_history", []).append({"state": "ready", "at": stamp,
                                                                 "generation": document["generation"], "reason": reason})
            else:
                document["status"], request["status"] = "accepted", "request_draft"
                document.setdefault("state_history", []).append({"state": "accepted", "at": stamp,
                                                                 "generation": generation_before, "reason": reason})
            fields += ["status", "request.status", "state_history"]
            status_change = {"status": [old_status, document["status"]], "request_status": [old_request, request["status"]]}
        elif cleared and handed:
            document["generation"] = generation_before + 1
        if handed and cleared:
            fields.append("generation")
        after = content_sha256(document)
        if cleared:
            link = {"before": before[worknode_id], "after": after, "generation_before": generation_before,
                    "generation_after": document.get("generation", 0), "fields": list(dict.fromkeys(fields))}
            link_path = link_folder / worknode_id / link_name(after, document.get("generation", 0))
            if link_path.is_file() and link_path.read_bytes() != canonical_bytes(link):
                raise UnblockRefused(f"{link_path} already holds another link; an unblock link is never rewritten")
            changed[link_path] = canonical_bytes(link)
            changed[path] = (json.dumps(document, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
        waiting = [{"plan_unit_id": item["plan_unit_id"], **reason} for item in waits.get(worknode_id, [])
                   for reason in item["members"]]
        outcome = "waiting" if waiting else "written" if cleared else "already_written"
        entries.append({"path": str(path), "worknode_id": worknode_id, "sha256_before": sha256_file(path),
                        "content_sha256_before": before[worknode_id], "content_sha256_after": after,
                        "generation_before": generation_before, "generation_after": document.get("generation", 0),
                        "removed": removed, "still_waiting": waits.get(worknode_id, []),
                        "blocker_refs": list(request.get("blocker_refs", [])), "fields": list(dict.fromkeys(fields)),
                        "status_change": status_change, "already_written": None, "outcome": outcome,
                        "waiting": waiting, "units": unit_rows(worknode_id, document, blockers_before, cleared, False)})
    receipt = {"command": "unblock", "compiler_version": COMPILER_VERSION, "at": stamp, "plan_root": str(index.root),
               "registry": {"path": str(index.registry_path), "sha256": registry_sha}, "gate": gate_inputs,
               "evidence": [ref for ref, _ in evidence], "workgraph_inputs": graph.inputs, "handed_off": handed_off,
               "from_generation": dict(sorted(from_generations.items())),
               "already_written": sorted(written_earlier),
               "all_already_written": bool(by_id) and set(written_earlier) == set(by_id),
               "outcomes": [{"worknode_id": entry["worknode_id"], "outcome": entry["outcome"],
                             "link": entry["already_written"], "waiting": entry["waiting"], "units": entry["units"]}
                            for entry in entries],
               "exit": 3 if any(row["state"] == "waiting" for entry in entries for row in entry["units"]) else 0,
               "files": entries}
    return documents, changed, receipt


def state_before_block(document: dict[str, Any]) -> str:
    states = [str(entry.get("state")) for entry in document.get("state_history") or [] if isinstance(entry, dict)]
    while states and states[-1] == "blocked":
        states.pop()
    return states[-1] if states else "draft"


def adoption_target(document: dict[str, Any], unit_id: str, handed: bool, lineage: list[str], gate: list[dict[str, Any]],
                    bind_folder: Path) -> tuple[str, str, list[str], dict[str, str]]:
    worknode_id = document["worknode_id"]
    finding_id = f"F-{unit_id}-adoption-gate"
    unfilled = contains_fill(document)
    open_gaps = sorted(str(entry.get("finding_id")) for entry in document.get("findings") or []
                       if isinstance(entry, dict) and entry.get("disposition") == "open_gap"
                       and entry.get("finding_id") != finding_id)
    trouble = (["it is unfilled (it holds " + FILL + ")"] if unfilled else []) + (
        [f"it holds open_gap {', '.join(open_gaps)}"] if open_gaps else [])
    missing: list[str] = []
    if not any(line.get("worknode_id") == worknode_id and line.get("verdict") == "pass"
               and line.get("content_sha256") in lineage for line in gate):
        missing.append(f"no --gate line passes {worknode_id} at content_sha256 {lineage[0][:12]} or a content its links "
                       "lead back from")
    binding = bound_receipt_ref(bind_folder, worknode_id, lineage)
    if binding is None:
        missing.append(f"no bound binding receipt in {bind_folder}/{worknode_id}/ for this content or its lineage")
    if not trouble and not missing:
        refs = {"test_binding_receipt_ref": str(binding)}
        return ("ready", "intake_pending", [], refs) if handed else ("accepted", "request_draft", [], refs)
    if handed:
        raise UnblockRefused(f"{worknode_id} is handed off, and " + "; ".join(trouble + missing) + ": a handed-off "
                             "WorkNode goes back to ready only with a --gate line passing its content or a content its "
                             "links lead back from and a bound binding receipt for it, and is never moved back to draft; "
                             "nothing written")
    if not trouble:
        return "checked", "request_draft", missing, {}
    return "draft", "request_draft", trouble + missing, {}


def adoption_unblock(paths: list[Path], index: PlanIndex, unit_id: str, graph: WorkGraph, handed_off: bool,
                     from_generations: dict[str, int], gate_paths: list[Path] | None = None,
                     bind_folder: Path | None = None) -> tuple[dict[Path, bytes], dict[str, Any]]:
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    blocker = f"{ADOPTION_BLOCKER}{unit_id}"
    finding_id = f"F-{unit_id}-adoption-gate"
    if unit_id not in index.units:
        raise UnblockRefused(f"--adoption {unit_id} is not a plan unit at --root {index.root}")
    head = git_head(index.root)
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise UnblockRefused(f"--root {index.root} has no git HEAD, so the plans head the adoption is read at cannot be "
                             "named")
    bind_folder = bind_folder or graph.paths[0].parent / "bind"
    link_folder = lineage_folders(bind_folder)[1]
    gate, gate_inputs = gate_lines(list(gate_paths or []))
    documents = {path: json.loads(path.read_text(encoding="utf-8")) for path in paths}
    tickets = {path: document for path, document in documents.items()
               if blocker in ((document.get("request") or {}).get("blocker_refs") or [])}
    earlier: dict[Path, tuple[str, Path]] = {}
    for path, document in documents.items():
        if path in tickets:
            continue
        worknode_id = str(document.get("worknode_id"))
        link_path = link_folder / worknode_id / f"{content_sha256(document)}.g{document.get('generation', 0)}.json"
        link = read_unblock_link(link_path) if link_path.is_file() else None
        given = from_generations.get(worknode_id)
        if link is not None and link.get("adoption") == unit_id and link.get("after") == content_sha256(document) and (
                given is None or link.get("generation_before") == given):
            earlier[path] = (worknode_id, link_path)
    if not tickets and not earlier:
        raise UnblockRefused(f"{unit_id} has no native ticket among the files given: none holds {blocker} in "
                             "request.blocker_refs (the native ticket the skeleton writes for an adoption-gated unit), "
                             "and no unblock link records an earlier adoption write for one")
    gated = index.adoption_pending(unit_id)
    families = index.current_dispositions(unit_id)
    receipt: dict[str, Any] = {"command": "unblock", "compiler_version": COMPILER_VERSION, "at": stamp,
                               "adoption": unit_id, "plan_root": str(index.root), "plans_head": head, "gated": gated,
                               "assignments": len(families),
                               "assignments_gated": sum(1 for line in families if not family_adopted(line)),
                               "build_role": index.build_role(unit_id), "gate": gate_inputs, "bind": str(bind_folder),
                               "workgraph_inputs": graph.inputs, "handed_off": handed_off,
                               "from_generation": dict(sorted(from_generations.items())), "files": []}
    receipt["files"] += [{"path": str(path), "worknode_id": worknode_id, "outcome": "already_written",
                          "link": str(link_path)} for path, (worknode_id, link_path) in earlier.items()]
    if gated and tickets:
        receipt["exit"] = 3
        receipt["files"] += [{"path": str(path), "worknode_id": document.get("worknode_id"), "outcome": "still_gated"}
                             for path, document in tickets.items()]
        return {}, receipt
    if tickets and index.build_role(unit_id) != "build":
        raise UnblockRefused(f"{unit_id} is no longer adoption-gated at plans head {head}, but its build role there is "
                             f"{index.build_role(unit_id)}, not build: its native ticket would write code for a unit the "
                             "plans still keep contract-only, so the plan change that records producer adoption also "
                             "makes the unit buildable (section 7)")
    changed: dict[Path, bytes] = {}
    for path, document in tickets.items():
        worknode_id = document["worknode_id"]
        request = document["request"]
        before = content_sha256(document)
        generation_before = document.get("generation", 0)
        handed = any(isinstance(entry, dict) and entry.get("state") == "intake_pending"
                     for entry in document.get("state_history") or [])
        if handed and not handed_off:
            raise UnblockRefused(f"{path}: {worknode_id} is handed off (its state_history holds intake_pending); unblock "
                                 "writes it only with --handed-off, under the coordinator's state lock")
        if handed_off and from_generations.get(worknode_id) != generation_before:
            raise UnblockRefused(f"{path}: {worknode_id} is at generation {generation_before}, and --from-generation gives "
                                 f"{from_generations.get(worknode_id)}; the intent names the generation it journalled")
        lineage = content_lineage(lineage_folders(bind_folder), worknode_id, before, generation_before, bind_folder)
        request["blocker_refs"] = [ref for ref in request.get("blocker_refs") or [] if ref != blocker]
        fields = ["request.blocker_refs"]
        finding = next((entry for entry in document.get("findings") or []
                        if isinstance(entry, dict) and entry.get("finding_id") == finding_id), None)
        if finding is not None:
            finding["disposition"] = "resolved"
            finding["text"] = f"{str(finding.get('text') or '').rstrip()} Resolved at plans head {head}: {unit_id}'s " \
                              "current assignments no longer gate its native work on producer adoption."
            fields += [f"findings[{finding_id}].disposition", f"findings[{finding_id}].text"]
        status_change = None
        restored: dict[str, Any] = {"before_block": state_before_block(document)}
        reason = f"unblock --adoption {unit_id}: no longer adoption-gated at plans head {head}"
        if not request["blocker_refs"]:
            old_status, old_request = document.get("status"), request.get("status")
            status, request_status, short, refs = adoption_target(document, unit_id, handed, lineage, gate, bind_folder)
            restored.update(status=status, short_of_the_gate=short, **refs)
            document["status"], request["status"] = status, request_status
            if handed:
                document["generation"] = generation_before + 1
            document.setdefault("state_history", []).append({
                "state": status, "at": stamp, "generation": document.get("generation", 0),
                "reason": reason + (f"; back to {status}: {'; '.join(short)}" if short else "")})
            fields += ["status", "request.status", "state_history"]
            status_change = {"status": [old_status, status], "request_status": [old_request, request_status]}
        elif handed:
            document["generation"] = generation_before + 1
        if handed:
            fields.append("generation")
        after = content_sha256(document)
        link = {"before": before, "after": after, "generation_before": generation_before,
                "generation_after": document.get("generation", 0), "fields": fields, "adoption": unit_id}
        link_path = link_folder / worknode_id / f"{after}.g{document.get('generation', 0)}.json"
        if link_path.is_file() and link_path.read_bytes() != canonical_bytes(link):
            raise UnblockRefused(f"{link_path} already holds another link; an unblock link is never rewritten")
        changed[link_path] = canonical_bytes(link)
        changed[path] = (json.dumps(document, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
        receipt["files"].append({"path": str(path), "worknode_id": worknode_id, "outcome": "written",
                                 "content_sha256_before": before, "content_sha256_after": after,
                                 "generation_before": generation_before, "generation_after": document.get("generation", 0),
                                 "blocker_refs": list(request["blocker_refs"]), "fields": fields,
                                 "status_change": status_change, "restored": restored, "link": str(link_path)})
    receipt["exit"] = 0
    return changed, receipt


def brief_receipt(worknode: dict[str, Any], brief_path: Path, text: str, context_path: Path,
                  bound: dict[str, Any] | None = None, rendered_context: str | None = None,
                  source_context: bytes | None = None) -> dict[str, Any]:
    data = (text + "\n").encode("utf-8")
    saved = {"path": str(context_path), "bytes": context_path.stat().st_size if context_path.is_file() else None}
    context = saved
    extra: dict[str, Any] = {}
    if rendered_context is not None:
        rendered = rendered_context.encode("utf-8")
        offset = data.rfind(rendered)
        if offset < 0:
            raise ValueError("the rendered context must be a byte range in the brief")
        context = {"path": str(brief_path), "byte_offset": offset, "bytes": len(rendered),
                   "sha256": sha256_bytes(rendered)}
        extra["source_context"] = {"path": str(context_path), "bytes": len(source_context) if source_context is not None
                                   else None, "sha256": sha256_bytes(source_context) if source_context is not None else None}
    return extra | (bound or {}) | {"command": "brief", "compiler_version": COMPILER_VERSION, "worknode_id": worknode["worknode_id"],
            "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "brief": {"path": str(brief_path), "words": len(text.split()), "bytes": len(data), "sha256": sha256_bytes(data)},
            "context": context,
            "content_sha256": content_sha256(worknode), "generation": worknode.get("generation", 0)}


ANY_VERSION: tuple[int, ...] = ()
EVERY_RUN, FILLED, GATE, DISPATCH, HANDING = "every run", "--filled", "--for-gate", "--for-dispatch", "--for-gate, --for-dispatch"
KNOWN_RUNS = (EVERY_RUN, FILLED, GATE, DISPATCH, HANDING, "note", "skeleton", "setup", "recompile", "backport-check",
              "clock-scan", "unblock", "brief", "bind", "plan-check", "link")
CHECK_LIST: tuple[tuple[str, tuple[int, ...] | str, str, str, str], ...] = (
    ("envelope", ANY_VERSION, EVERY_RUN, "", "the WorkNode validates against the WorkNode schema (gaps may stay unfilled "
                                             "without --filled)"),
    ("canonical-request", ANY_VERSION, EVERY_RUN, "", "request, with its acceptance_criteria rendered fresh from the items "
                                                      "and its test_binding rendered fresh from the checks, validates against "
                                                      "the canonical worknode_request"),
    ("saved-criteria", ANY_VERSION, EVERY_RUN, HANDING, "saved acceptance_criteria that are there equal the acceptance items as "
                                                        "this compiler renders them, on every run; empty ones print one note "
                                                        "naming recompile, and the hand-off runs refuse them missing or "
                                                        "different"),
    ("saved-binding", ANY_VERSION, EVERY_RUN, HANDING, "the saved request test_binding equals the one this compiler "
                                                        "renders: generated_test_ids the check ids of the items and owned "
                                                        "journeys in order, completion_commands each check's command "
                                                        "(first appearance kept) then the skeleton's own, "
                                                        "expected_artifacts each required_artifact that is not none, "
                                                        "visual_evidence_required true for a screen or a visual or "
                                                        "screenshot check, the rest as the skeleton writes it; no "
                                                        "generated_test_ids while the WorkNode has checks prints one note "
                                                        "naming recompile, and the hand-off runs refuse it missing or "
                                                        "different; from 0.11.0 required_harnesses, "
                                                        "required_capability_refs and the browser, emulator and visual "
                                                        "flags come from the checks' oracles by the harness table, each "
                                                        "once in table order (a screen adds the screenshot row; a visual "
                                                        "level sets the visual flag), a check's reuses_test_id goes to "
                                                        "reused_test_ids (first appearance kept) and its check id leaves "
                                                        "generated_test_ids, and a saved binding equal to 0.10.0's render "
                                                        "is stale: a note naming recompile, refused on the hand-off runs"),
    ("bind-receipt", ANY_VERSION, HANDING, HANDING, "with --bind (default bind/ beside the first --workgraph "
                                                    "receipt): --for-gate refuses a WorkNode without a fresh gate "
                                                    "binding receipt with verdict bound for its exact content, "
                                                    "<content_sha256>.g<generation>.gate.<n>.json, the "
                                                    "highest-numbered one, fresh when its generation is the "
                                                    "WorkNode's and every read_files sha256 is unchanged, with no "
                                                    "links read; --for-dispatch refuses one without a gate receipt "
                                                    "with verdict bound for its content or a content its links "
                                                    "(links/ and unblock/ beside the bind folder) lead back from, a "
                                                    "dispatch receipt never counting, and without a fresh bound "
                                                    "dispatch receipt <content_sha256>.g<generation>.<base "
                                                    "commit>.<n>.json for --base-root's HEAD; each refusal names "
                                                    "bind, and the names before amendment 16 are not read; from "
                                                    "0.13.0 owner-build gaps, listed apart, and the deferred_checks a "
                                                    "dispatch receipt lists never refuse either run, nor do routed "
                                                    "test gaps (test_gaps); brief --bind-receipt and --checks-attempt "
                                                    "read only a dispatch receipt of this WorkNode's worknode_id, for "
                                                    "its content_sha256 or a content its links lead back from"
                                                    "; amendment 17: every reader checks a receipt's payload "
                                                    "against its name and the exact checkout: its role (gate or "
                                                    "dispatch), generation and, for a dispatch receipt, its base "
                                                    "commit, and a mismatch is refused; the two hand-off runs name, "
                                                    "in their run receipt (binding_receipts and links), the path and "
                                                    "sha256 of each binding receipt and link they consumed"
                                                    "; amendment 18: the lineage walks exact (content, generation) "
                                                    "nodes to the newest gate receipt on the walk, and the run "
                                                    "receipt lists every link consumed through it; a receipt given by "
                                                    "path keeps its canonical name; brief --bind-receipt needs "
                                                    "--base-root and reads the current dispatch receipt at that exact "
                                                    "base, earlier ones only as predecessors; --for-dispatch refuses "
                                                    "a dispatch receipt that lists not_runnable (exit 2), naming each "
                                                    "provider and its landed commit; the coordinator re-binds every "
                                                    "WorkNode with deferred or omitted checks after each landing"),
    ("unfilled", ANY_VERSION, FILLED, "", "no __fill__ gap remains"),
    ("unit-parts", ANY_VERSION, EVERY_RUN, "", "unit_parts name exactly the source units"),
    ("unit-held-once", ANY_VERSION, EVERY_RUN, "", "no source unit is held whole by two WorkNodes"),
    ("product-unit", ANY_VERSION, EVERY_RUN, "", "every source unit exists and is a product unit"),
    ("native-adoption", ANY_VERSION, EVERY_RUN, "", "native criteria wait blocked on producer adoption in a ticket that "
                                                    "maps them and writes no static checker; a script ticket builds the rest"),
    ("contract-only", ANY_VERSION, EVERY_RUN, "", "a contract-only unit is carried as context, never as a source unit"),
    ("check-only", ANY_VERSION, EVERY_RUN, "", "a check-only unit writes only its static checker"),
    ("item-cap", ANY_VERSION, EVERY_RUN, "", "acceptance items stay within --max-items"),
    ("built-and-left-over", ANY_VERSION, EVERY_RUN, "", "an acceptance unit is not built here and left over in "
                                                        "left_acceptance_unit_ids or in an entry with no what"
                                                        "; amendment 17: built means carried by the one carrier "
                                                        "trace: an item, an owned journey or a keyed received "
                                                        "share"),
    ("acceptance-unit-item", ANY_VERSION, EVERY_RUN, "", "every live acceptance unit has an item, an owned journey "
                                                         "whose source_acceptance_unit_ids hold it, a received share "
                                                         "in an item's or owned journey's share_ids, or a leftover; "
                                                         "otherwise it has no item or journey"),
    ("item-fields", ANY_VERSION, EVERY_RUN, "", "each item has a source acceptance unit and no migration boilerplate, "
                                                "its second look differs from its action (--filled), it cites only "
                                                "listed decisions, and each cited acceptance id is an indexed "
                                                "acceptance id of a source unit or the synthetic <unit>-A000 id of a "
                                                "source unit with none"),
    ("exact-tokens", ANY_VERSION, FILLED, "", "chat., bundle. and pm. exact tokens appear in an item or the objective"),
    ("deferred-blocked", ANY_VERSION, EVERY_RUN, "", "a source unit the pinned deferral registry defers, with no passing "
                                                     "deferred entry for it, keeps the WorkNode blocked with that unit's "
                                                     "dac- id in blocker_refs; clearing deferred does not clear it"),
    ("fixtures", ANY_VERSION, EVERY_RUN, "", "every fixture an item's or a journey's check lists exists with its "
                                             "recorded sha256"),
    ("plan-text", ANY_VERSION, EVERY_RUN, "", "each plan_text check is evaluated at --root: the anchor's section (a "
                                              "unit id's section as the context packet reads it, or a heading to the "
                                              "next heading of the same or a higher level) holds each holds string "
                                              "and none of the lacks strings after whitespace runs collapse to one "
                                              "space; a stays check failing or a changes check passing is a problem, "
                                              "and a changes check failing is a note naming the plan defect; a "
                                              "plan_text block that still holds the skeleton's fill marker is not "
                                              "evaluated here (--filled refuses the marker, and plan-check fails it)"),
    ("plan-write", ANY_VERSION, EVERY_RUN, "", "no request.write_set_candidates entry is under Plans/"),
    ("plan-paths", ROUND10_CHECKS_FROM, EVERY_RUN, HANDING, "no check other than a plan_text check names a Plans/ "
                                                            "path in surface, inputs, completion_command or a fixture"
                                                            " path"),
    ("plan-only", ROUND10_CHECKS_FROM, EVERY_RUN, "", "a WorkNode with a plan_text check has every check plan_text "
                                                      "and an empty write set"),
    ("plan-dispatch", ANY_VERSION, DISPATCH, DISPATCH, "from compiler 0.13.0: a WorkNode with any plan_text check is "
                                                       "refused; a plan-only WorkNode is never dispatched: the "
                                                       "managing step keeps it"),
    ("plan-text-form", ROUND10_CHECKS_FROM, EVERY_RUN, "", "a plan_text check's doc is under Plans/ with no .. part, "
                                                           "it has holds or lacks, and its anchor is found at --root"),
    ("plan-text-prefill", ROUND10_CHECKS_FROM, "skeleton", "", "skeleton compiles a unit whose implementation surfaces "
                                                               "are all under Plans/ and whose own text says a heading, "
                                                               "an anchor or a section boundary remains, is preserved, "
                                                               "is retained or is kept into a plan-only WorkNode, "
                                                               "numbered after the scope's other WorkNodes: an empty "
                                                               "write set, work type governance, creative none, kind "
                                                               "core when its part is a screen, and each item's check "
                                                               "pre-filled as oracle plan_text, level contract, "
                                                               "loop_kind stays, completion_command and "
                                                               "required_artifact null, no fixture, and plan_text with "
                                                               "doc and anchor: the unit's preserved token that is "
                                                               "exactly one heading of a surface file, or else the "
                                                               "unit's own id in its plan file; holds carries the fill "
                                                               "marker and lacks is empty, both for the drafter; a "
                                                               "unit with that wording and a surface outside Plans/ "
                                                               "stays in its code WorkNode, with an open gap naming "
                                                               "the split its plan part needs"),
    ("fixture-source", ROUND10_CHECKS_FROM, EVERY_RUN, "", "a fixture with source names a file under Plans/ at --root "
                                                           "whose sha256 equals source.sha256, whatever "
                                                           "source.plan_head and provenance.plan_head say; a changed "
                                                           "file is refused, naming the fixture and both hashes"),
    ("assumption-key", ANY_VERSION, EVERY_RUN, "", "every assumption key has a name"),
    ("stamped-text", ANY_VERSION, FILLED, "", "no item text is stamped in more than two places"),
    ("write-set-order", ANY_VERSION, EVERY_RUN, "", "WorkNodes that write one path, or a folder and a path inside it, are "
                                                    "ordered"),
    ("weakened-terms", "note", "note", "", "a criterion's numbers, must, shall, never and quoted cases are carried by its "
                                          "items (always a note)"),
    ("host-table", ANY_VERSION, EVERY_RUN, "", "the host table given with --host-table can be read"),
    ("decision-store", ANY_VERSION, EVERY_RUN, "", "the managing decision store, when present, can be read and every line "
                                                   "validates"),
    ("gap-at-checked", FORMAT_CHECKS_FROM, EVERY_RUN, DISPATCH, "open_gap, owner_question and card_for_jared are refused at "
                                                                "checked and accepted"),
    ("managing-decision-id", FORMAT_CHECKS_FROM, EVERY_RUN, "", "a managing_decision finding names a decision_id"),
    ("creative", FORMAT_CHECKS_FROM, EVERY_RUN, "", "creative is present, with creative_reason when it differs from "
                                                    "creative_prefill"),
    ("screen-creative", FORMAT_CHECKS_FROM, EVERY_RUN, "", "kind screen is creative gui or creative"),
    ("screen-route", ROUND7_CHECKS_FROM, EVERY_RUN, "", "request.capability_lane gui_frontend_worker, the screen route, is "
                                                       "creative gui or creative"),
    ("trace-missing", FORMAT_CHECKS_FROM, FILLED, DISPATCH, "every acceptance unit is traced to an item or left over"),
    ("trace-unnamed", FORMAT_CHECKS_FROM, FILLED, DISPATCH, "a leftover names a later WorkNode id, and a criterion labelled "
                                                            "historical that maps to no item has a finding recording its "
                                                            "retirement; from 0.10.0 a leftover naming no later WorkNode is "
                                                            "a note naming the managing step on --filled runs and binds on "
                                                            "--for-gate and --for-dispatch; from 0.11.0 each id in "
                                                            "left_acceptance_unit_ids has a leftovers entry (a problem on "
                                                            "--filled runs), and an entry whose worknode_id and wake are null "
                                                            "is a note naming the managing step on --filled runs and binds on "
                                                            "--for-gate and --for-dispatch"),
    ("leftover-target", AMENDMENT_CHECKS_FROM, EVERY_RUN, DISPATCH, "a leftover's WorkNode is in the set or the "
                                                                    "WorkGraph, is not itself, holds the id, and its "
                                                                    "chain ends at a check; from 0.11.0 an entry with"
                                                                    " share_ids is followed by share to an item or "
                                                                    "journey listing it in share_ids, and an entry "
                                                                    "whose worknode_id is null is passed over; from "
                                                                    "0.13.0 an entry with share_ids never falls back "
                                                                    "to its acceptance id: a carrier known only from "
                                                                    "a WorkGraph receipt that records no traced "
                                                                    "shares is refused"
                                                                    "; amendment 18: the legacy bare-id branch "
                                                                    "follows the one carrier trace (items, owned "
                                                                    "journeys and keyed shares)"),
    ("share-form", ROUND8_CHECKS_FROM, EVERY_RUN, "", "every leftovers entry, in unit_parts or a finding, has share_ids, "
                                                     "one <id>#<n> per id of its acceptance_unit_ids in order, and a what; "
                                                     "each share in an item's or journey's share_ids is <id>#<n> for one of "
                                                     "its source_acceptance_unit_ids"),
    ("share-chain", (0, 11, 0), EVERY_RUN, HANDING, "with --workgraph: across the set and the WorkGraph, the entries "
                                                    "holding one share form one chain, one origin and each later "
                                                    "entry in the WorkNode the one before names, one entry per "
                                                    "WorkNode; the last WorkNode lists the share in an item's or "
                                                    "journey's share_ids, and a share listed there was sent by an "
                                                    "entry naming that WorkNode; from 0.13.0 a keyed entry never "
                                                    "falls back to its bare id: a carrier known only from a WorkGraph"
                                                    " receipt that records no traced shares is refused (give the "
                                                    "carrier's file or a current WorkGraph receipt); the hand-off "
                                                    "runs bind it whatever version compiled the WorkNode"),
    ("regrouping", AMENDMENT_CHECKS_FROM, "skeleton", "", "skeleton --update-leftovers (needs --workgraph) moves an entry naming "
                                                          "a WorkNode the old WorkGraph regrouped, and the receipt fails on an "
                                                          "entry left dangling; from 0.11.0 a moved entry keeps its what and "
                                                          "the share_ids of the ids it carries"),
    ("piece-shares", ROUND8_CHECKS_FROM, "skeleton", "", "skeleton gives each acceptance id a piece leaves over the next free "
                                                        "share <id>#<n> across the compile, writes it in the entry's "
                                                        "share_ids, and lists it in the carrier piece's item share_ids; the "
                                                        "compile receipt records each WorkNode's traced_share_ids"),
    ("prerequisites", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "prerequisites list the WorkGraph's order and depends_outside_ids, in "
                                                            "that order, and record what each provides as its file (in the set or "
                                                            "given with --worknodes) does"),
    ("features", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "a set P or L WorkNode has features at checked and accepted; "
                                                       "from 0.10.0 at every later state too (leftover, "
                                                       "intake_pending and the coordinator's states); from 0.13.0 "
                                                       "also a WorkNode that has held checked (state_history), "
                                                       "whatever its state now, blocked included"),
    ("design-source", AMENDMENT_CHECKS_FROM, EVERY_RUN, HANDING, "design_source's screen is context.screen's; gui "
                                                                 "without design_source prints a note naming "
                                                                 "recompile on an ordinary run (a problem when "
                                                                 "--screen-catalogue maps no shot for "
                                                                 "context.screen), and the hand-off runs refuse it; "
                                                                 "from 0.10.0 the catalogue matches a shot by "
                                                                 "context.screen.look and window, never by theme; "
                                                                 "from 0.11.0, with --screen-catalogue, a gui "
                                                                 "WorkNode whose design_source lacks manifest while "
                                                                 "the catalogue has one for its screen is a note "
                                                                 "naming recompile, refused on the hand-off runs; "
                                                                 "from 0.13.0, with --screen-catalogue, a gui "
                                                                 "WorkNode whose context.screen names a catalogued "
                                                                 "screen with no look and no design_source prints a "
                                                                 "note naming the drafter's look fill or recompile "
                                                                 "--screen-catalogue instead of the unmapped-screen "
                                                                 "problem, and the hand-off runs refuse it; amendment "
                                                                 "16: that missing-manifest refusal binds on "
                                                                 "--for-dispatch whatever version compiled the "
                                                                 "WorkNode, and an earlier file's ordinary-run note "
                                                                 "says so; amendment 17: the same holds for a "
                                                                 "creative WorkNode that builds a catalogue-covered "
                                                                 "screen or state: its design_source without "
                                                                 "manifest is that note and refusal, and from 0.13.0, "
                                                                 "with --screen-catalogue and no design_source, a "
                                                                 "context.screen naming a catalogued screen with no "
                                                                 "look gets the look-fill note and one the catalogue "
                                                                 "maps a note naming recompile, each refused on the "
                                                                 "hand-off runs"
                                                                 "; amendment 18: with --screen-catalogue, a second "
                                                                 "covered screen (named by context.screen, "
                                                                 "design_source, its manifest or a visual check's "
                                                                 "scr- surface, a state counted with its screen) is "
                                                                 "refused, a note on an earlier file off the hand-off "
                                                                 "runs, and --for-dispatch refuses a creative "
                                                                 "WorkNode compiled before 0.13.0 with no "
                                                                 "design_source whose context.screen the catalogue "
                                                                 "covers"),
    ("design-manifest", ANY_VERSION, DISPATCH, DISPATCH, "with --screen-catalogue: design_source.manifest's file "
                                                         "still matches its sha256, lists a shot for each look and "
                                                         "size the catalogue lists for the screen, and each shot's "
                                                         "png, anchors and test_data file exists and matches its "
                                                         "sha256; without --screen-catalogue a gui WorkNode's "
                                                         "manifest, and a creative one's with design_source, "
                                                         "cannot be checked and is refused; from 0.13.0 "
                                                         "also: the manifest's screen_id is "
                                                         "design_source.catalogue_screen, the manifest is the "
                                                         "catalogue's own manifests/<screen_id>.json, and each shot's"
                                                         " png, png_sha256, anchors and anchors_sha256 equal the "
                                                         "catalogue's shot for that screen, look and size"),
    ("host-names", AMENDMENT_CHECKS_FROM, EVERY_RUN, DISPATCH, "no fleet host name in a field the drafter writes"),
    ("speed-runs-0.6", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "0.6.x only (round 3's reading): runs is present and at its "
                                                            "floor unless the quoted source gives a count"),
    ("wake", AMENDMENT_CHECKS_FROM, EVERY_RUN, DISPATCH, "a blocked WorkNode's last state_history entry is that blocked "
                                                         "entry with its wake, with a deferred_criteria wake for each dac- "
                                                         "blocker"),
    ("journey-owner", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "a journey does not list its owner in worknode_ids"),
    ("journey-targets", ROUND7_CHECKS_FROM, EVERY_RUN, HANDING, "every id in a journey's worknode_ids is in the checked set "
                                                                "(with --worknodes) or the WorkGraph, and the journey names "
                                                                "source_acceptance_unit_ids or plan_unit_ids"),
    ("journey-cycle", ROUND7_CHECKS_FROM, EVERY_RUN, HANDING, "with each journey's owner ordered after every WorkNode it "
                                                              "lists, the WorkGraph and the set's ordering hold no cycle; a "
                                                              "cycle through a journey edge is refused and named; from "
                                                              "0.11.0 start edges (depends_on, required_before_start) and "
                                                              "completion edges (required_before_completion and journey "
                                                              "edges) count together"),
    ("journey-phase", ROUND8_CHECKS_FROM, EVERY_RUN, HANDING, "no journey's owner has a request.ordering.build_phase "
                                                              "earlier than a listed WorkNode's, in the order of the "
                                                              "canonical enum (Plans/plans_to_code_handoff.schema.jso"
                                                              "n#/$defs/build_phase under --root); refused naming the"
                                                              " journey; from 0.13.0 a peer's phase comes from its "
                                                              "file when given, else from a WorkGraph receipt's "
                                                              "build_phase, and a peer with neither is refused"),
    ("wiring-form", ROUND7_CHECKS_FROM, EVERY_RUN, "", "a local_action wiring row has contract_ref and a ui_command_id that "
                                                       "does not start with cmd.; no row holds both side and sides; a "
                                                       "local_action row may have handler_location null, and then sides "
                                                       "holds no handler, side is neither handler nor all, and "
                                                       "other_side_worknodes is "
                                                       "needed only when sides lacks element or command; a command row, or "
                                                       "one with no kind, keeps a string handler_location"),
    ("wiring-resolve", ROUND8_CHECKS_FROM, EVERY_RUN, "", "a local_action row's contract_ref "
                                                          "<file>#<list>/<action_id> names a JSON file under --root "
                                                          "whose <list> holds an entry with that action_id; "
                                                          "ui_command_id equals it, and ui_element_id equals the "
                                                          "entry's gui_consumer; from 0.13.0 also the row form "
                                                          "Plans/touch_closure.json#rows/<action_id>: the one row of "
                                                          "rows (read by row_columns) with that action_id and "
                                                          "action_kind ui_action, ui_command_id equal to it, and "
                                                          "ui_element_id one of its profile's gui_triggers quoted "
                                                          "exactly; amendment 16: a row whose action the plan at "
                                                          "--root no longer holds resolves against the action's "
                                                          "retired entry when the plan keeps one, and otherwise "
                                                          "through prior_plan_head: the contract_ref file, or for a "
                                                          "command row the production matrix's key, read with git "
                                                          "show <commit>:<path> from --root's history; a row with "
                                                          "neither, or whose entry does not resolve at "
                                                          "prior_plan_head, is refused, naming the row"
                                                          "; amendment 17: every command row is looked up in the "
                                                          "live production matrix "
                                                          "(Plans/Wiring_Matrix.production.json entries), each "
                                                          "column it names (ui_command_id, handler_location) "
                                                          "checked against the entry; a command row absent there "
                                                          "resolves through its whole prior entry at "
                                                          "prior_plan_head, every column checked; the retired-row list "
                                                          "(Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json "
                                                          "control_census.retired_rows_*: rows, and families with "
                                                          "<part> matching one dotted part) holds ids only, so it "
                                                          "confirms the retirement but cannot check the other "
                                                          "columns, and a row it names also names prior_plan_head; "
                                                          "likewise a local_action entry that holds only its "
                                                          "action_id (no gui_consumer) resolves only through "
                                                          "prior_plan_head, where the complete entry is checked; a "
                                                          "local_action row whose file is gone resolves through "
                                                          "prior_plan_head; any other absent row, and a row named "
                                                          "only by an id-only tombstone or retired list without "
                                                          "prior_plan_head, is refused, naming it"
                                                          "; amendment 18: a local list missing from a surviving file "
                                                          "falls back to prior_plan_head as a missing file does; a "
                                                          "local_action row's handler_location is the local route its "
                                                          "owner declares at the same pin (null when it names none), "
                                                          "live or historical; a live row adds or changes a side, and "
                                                          "a removal row resolves through a tombstone or "
                                                          "prior_plan_head and never has to resolve live"),
    ("ui-wiring", (0, 11, 0), HANDING, HANDING, "a UI-scoped WorkNode (kind screen, creative gui or creative, "
                                                "request.capability_lane gui_frontend_worker, or a .slint file in "
                                                "request.write_set_candidates) has the wiring field, an empty list "
                                                "allowed; a note on other runs; from 0.13.0 the hand-off runs bind it"
                                                " whatever version compiled the WorkNode"),
    ("status-state", ROUND7_CHECKS_FROM, EVERY_RUN, DISPATCH, "when state_history exists and status is a coordinator state "
                                                              "(ready, started, landed, done, reopened, revoked, blocked), it "
                                                              "equals the last state_history entry's state; from 0.11.0, and "
                                                              "on --for-dispatch whatever the version, when the last entry's "
                                                              "state is intake_pending or a coordinator state, status equals "
                                                              "it, whatever status holds"),
    ("draft-route", ROUND8_CHECKS_FROM, HANDING, "", "each provenance.runs entry of a gui or creative WorkNode with stage "
                                                     "nodeseed_candidate_drafting and a model other than script names a "
                                                     "model starting claude-opus- or claude-fable-, or exactly "
                                                     "gemini-4-neon-xhigh with design_brief set; a note on other runs"),
    ("check-id-rust", ROUND8_CHECKS_FROM, FILLED, HANDING, "a filled check's check_id matches ^[a-z][a-z0-9_]*$ and is not a "
                                                           "Rust keyword (strict or reserved, 2021 edition)"),
    ("base-wording", ROUND8_CHECKS_FROM, FILLED, "", "a stays check's fails_on_base_because starts with \"passes on base:\", "
                                                     "and a changes check's does not; a 0.10.0 file gets notes, and an "
                                                     "earlier one none, since its stays check's fails_on_base_because is "
                                                     "its broken copy"),
    ("broken-copy", ROUND7_CHECKS_FROM, EVERY_RUN, DISPATCH, "every check, items' and journeys' alike, has a non-empty "
                                                             "broken_copy; on a WorkNode compiled before 0.10.0 a stays "
                                                             "check's fails_on_base_because is read as its broken copy"
                                                             "; amendment 18: no check is exempt: a check that only "
                                                             "shadowed, named_gap or human_only rules list keeps its "
                                                             "broken_copy, which breaks the outcome the check detects "
                                                             "(for a passing payload, the build that refuses that "
                                                             "valid payload) and is never a rule deletion"),
    ("deferred-evidence", ANY_VERSION, DISPATCH, DISPATCH, "a registry-deferred source unit whose dac- id is gone from "
                                                           "blocker_refs has a deferred entry with gate_verdict pass, a "
                                                           "completeness_check_ref, a referee_check_ref when risky, and a "
                                                           "test_binding_receipt_ref; each written reference is "
                                                           "<path>@<sha256> naming a file that exists and still matches"),
    ("split-dispatch", ANY_VERSION, DISPATCH, DISPATCH, "from compiler 0.13.0: a WorkNode with a deferred entry for a"
                                                        " registry-deferred unit is refused while another member of "
                                                        "that unit's split group (the WorkGraph and the files in the "
                                                        "set or given with --worknodes) still holds the unit's dac- "
                                                        "id or cannot be read"),
    ("reuse-command", ROUND10_CHECKS_FROM, FILLED, HANDING, "a reuses_test_id starts with a test target root under "
                                                            "crates/<crate>/tests/ (<target>.rs or <program>/main.rs)"
                                                            " followed by ::<module path>::<function>, and the "
                                                            "check's completion_command is cargo test -p <crate> "
                                                            "--test <target> <module path>::<function> -- --exact"),
    ("reaches-form", ROUND10_CHECKS_FROM, EVERY_RUN, HANDING, "a plan-only WorkNode (one whose file holds a plan_text "
                                                              "check; a skeleton is one only when the compiler "
                                                              "pre-filled it plan-only) has no reaches entry, each "
                                                              "one refused, naming its contract unit; each reaches "
                                                              "entry is side held (its rules may be empty) or side "
                                                              "outside with rules, or not_reached with a reason; its "
                                                              "via names source units of the WorkNode; its rule keys "
                                                              "are unique per surface and match the schema's key "
                                                              "pattern character for character: "
                                                              "schema:Plans/<path>#<JSON pointer> with # raw only "
                                                              "after the path and %23 anywhere else, failure:<code> "
                                                              "or criterion:<id>, every other character "
                                                              "percent-encoded as %XX with upper-case hex digits (a "
                                                              "literal % as %25), and only such a character: a %XX "
                                                              "whose byte is a letter, a digit or one of _./~:@$- is "
                                                              "refused, naming the key and the character to write; a "
                                                              "schema: key resolves at --root: its path, "
                                                              "percent-decoded, is a file under Plans/ with no . or "
                                                              ".. segment that parses as JSON, and its pointer, "
                                                              "percent-decoded with ~1 and ~0 read, resolves in it; "
                                                              "each check is a check of the WorkNode (an item's or an "
                                                              "owned journey's) that reuses no test; a held entry "
                                                              "names a source unit of the WorkNode or a never-built "
                                                              "unit (a live unit no WorkNode builds: a contract-only "
                                                              "unit, a compatibility disposition or a "
                                                              "governance-document unit); an outside rule's checks "
                                                              "are stays checks; base_module sits only on an outside "
                                                              "entry; with the set's files an outside entry for a "
                                                              "contract unit a WorkNode of the set holds whole as a "
                                                              "source unit (unit_parts whole, read from its file) is "
                                                              "refused, held and outside entries for one contract "
                                                              "stand side by side, and one rule held by two WorkNodes "
                                                              "of the set is refused, naming both; for one contract a "
                                                              "WorkNode writes at most one held entry, one outside "
                                                              "entry without base_module and one with it, a "
                                                              "not_reached entry stands alone, and a rule and surface "
                                                              "are in at most one of its entries; amendment 16: a "
                                                              "rule may name surface, a plan unit at --root (refused "
                                                              "otherwise), its surface the contract unit without one, "
                                                              "so one rule key may sit in a held entry and an outside "
                                                              "entry on two surfaces; a held rule whose surface is a "
                                                              "source unit of the WorkNode passes whatever the "
                                                              "contract unit is; with the set's files an outside rule "
                                                              "whose surface (the contract unit without one) a "
                                                              "WorkNode of the set holds whole is refused, and so is "
                                                              "a rule held on one surface by two WorkNodes of the "
                                                              "set; a rule's disposition (tests when absent) "
                                                              "human_only, shadowed or named_gap needs evidence, and "
                                                              "its check_ids may be empty only with test_gaps; a test "
                                                              "gap whose decision_id is null or not in "
                                                              "decision_records is a note naming the managing step on "
                                                              "ordinary runs and refused on --for-gate and "
                                                              "--for-dispatch whatever version compiled the WorkNode; "
                                                              "a schema: key's path has no empty segment, its "
                                                              "pointer's tokens use ~ only as ~0 or ~1, and a key "
                                                              "equals its own re-encoding after decoding"
                                                              "; amendment 17: a rule may name surface_ref, which "
                                                              "occurs verbatim in its surface unit's text (refused "
                                                              "otherwise), and a rule, surface and surface_ref are "
                                                              "in at most one entry of the contract; a held rule's "
                                                              "surface is a source unit of the WorkNode or a "
                                                              "never-built unit whatever the contract unit is; "
                                                              "check_ids may be empty with no test_gaps when "
                                                              "evidence records that no required runnable case "
                                                              "exists on that surface; packed_checks is allowed "
                                                              "only on an outside item (one whose check an outside "
                                                              "rule lists), each packed check one an outside rule "
                                                              "lists, and is refused on any other item, naming it"
                                                              "; amendment 18: in the set or outside is decided per "
                                                              "callable (contract, rule, surface, surface_ref): a "
                                                              "set-mate holding the unit whole decides only the "
                                                              "callables it enforces; every check id is distinct "
                                                              "across items, packed entries and owned journeys, a "
                                                              "duplicate refused naming both carriers; a shadowed "
                                                              "rule with no check_ids and no test_gaps is refused, "
                                                              "since evidence alone never stands for it"),
    ("reaches-listed", ANY_VERSION, HANDING, HANDING, "a plan-only WorkNode is asked for no entry; otherwise reaches "
                                                      "has an entry, of any form, for each unit the context packet "
                                                      "gives as reached through owner and consumer references (section "
                                                      "6, item 3) that is neither a source unit of a WorkNode of the "
                                                      "set nor claimed by a held entry in the set (outside), and for "
                                                      "each source unit of the WorkNode that the same walk, run from "
                                                      "another source unit of a WorkNode of the set, reaches (held), "
                                                      "naming each unit's kind as the packet marks it (built by "
                                                      "WN-..., buildable: no WorkNode yet, or never built: contract "
                                                      "only, compatibility disposition or governance document); the "
                                                      "walks are cached once per run; a note on other runs; set and "
                                                      "WorkGraph WorkNodes are read from the --worknodes files first, "
                                                      "else from the skeleton beside their WorkGraph receipt, which "
                                                      "claims nothing (no held entries, no interface), and their "
                                                      "source units from that file, else the receipt row's unit_ids, "
                                                      "else the receipt's coverage map; a WorkGraph WorkNode with "
                                                      "neither file is refused on the hand-off runs, naming it, and a "
                                                      "note on other runs; every run notes, with the set's files, each "
                                                      "reached never-built unit with live criteria that no held entry "
                                                      "in the set or the WorkGraph claims, and, for one some held "
                                                      "entries claim, each rule an outside entry of the set lists that "
                                                      "no held entry in the set or the WorkGraph lists, each naming "
                                                      "the WorkNodes that reach it and, for a contract-only unit, the "
                                                      "WorkGraph receipt's context_only.<unit>.carried_by, and saying "
                                                      "the claimant's held entry is added by a redraft"
                                                      "; amendment 17: the claimants counted for a set are its own "
                                                      "WorkNodes and the WorkGraph's, never a WorkNode of set L, C "
                                                      "or D for another set, and a claim covers a rule on the same "
                                                      "surface (and surface_ref, when the claim names one)"),
    ("interface-form", ROUND10_CHECKS_FROM, EVERY_RUN, HANDING, "each interface line holds a public declaration as bind"
                                                                " reads it, for any name: pub or pub(<restriction>) "
                                                                "before fn (with const, async, unsafe or extern \"<abi>\""
                                                                " allowed between), struct, enum, union, trait, type, "
                                                                "const, static or mod and its name, a pub use read "
                                                                "through its last segment, braced member or as alias, "
                                                                "or an impl block with its pub methods inside, "
                                                                "optionally after the item's module path and ': '; a "
                                                                "module path alone or a sentence is refused, and the "
                                                                "line is reworded as the declaration it will be written"
                                                                " as"),
    ("visual-artifact", ROUND10_CHECKS_FROM, EVERY_RUN, HANDING, "a check whose level is visual, or whose oracle is "
                                                                 "screenshot or visual, names a required_artifact "
                                                                 "(not empty, not none), and the rendered binding "
                                                                 "lists it in expected_artifacts; a note on ordinary "
                                                                 "runs for earlier files"),
    ("deferral-criteria", ROUND10_CHECKS_FROM, EVERY_RUN, HANDING, "deferral_criteria sits only on an item with "
                                                                   "deferral_item_id, names positions 1 to the count "
                                                                   "of that deferred entry's criteria, and is given "
                                                                   "whenever the entry has more than one criterion; "
                                                                   "with the set's files, split members whose "
                                                                   "deferred entries for one unit hold different "
                                                                   "criteria are refused"),
    ("registers-in-form", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "each registers_in line is mod x;, pub mod x; or "
                                                                "pub(crate) mod x;, optionally after one #[cfg(test)] line"),
    ("registers-in-both", AMENDMENT_CHECKS_FROM, EVERY_RUN, HANDING, "a registers_in file is not also in "
                                                                     "write_set_candidates; setup refuses it too"),
    ("registers-in-order", AMENDMENT_CHECKS_FROM, EVERY_RUN, "", "0.6.x and 0.7.x only: registers_in counts as the write "
                                                                 "set in the order check, unless --skip-registers-in; "
                                                                 "from 0.8.0 it never counts"),
    ("clock-scan", ANY_VERSION, "clock-scan", "", "no Instant::now, SystemTime::now, thread::sleep, async_std sleep or "
                                                  "unpaused tokio timer in test code, glob imports and aliases resolved, "
                                                  "outside the one test a speed check's completion command names by its "
                                                  "full path; test code is a write-set file under tests/, a #[cfg(test)] "
                                                  "module, and from 0.10.0 every write-set file a #[cfg(test)] "
                                                  "registration line declares (in registers_in or a parent write-set file) "
                                                  "and the modules it declares"),
    ("gap-reading", ANY_VERSION, HANDING, HANDING, "a reading: assumption names in its source_ref a managing decision listed "
                                                   "in decision_records and decided in the store; a note on other runs"),
    ("gap-any-status", ANY_VERSION, HANDING, HANDING, "open_gap, owner_question and card_for_jared are refused whatever "
                                                      "the status; a note on other runs"),
    ("gap-decision-store", ROUND4_CHECKS_FROM, EVERY_RUN, HANDING, "a managing_decision finding's decision_id is in the "
                                                                   "store and is listed in decision_records with source "
                                                                   "managing_decision; from 0.10.0, and on the hand-off "
                                                                   "runs whatever the version, the record's status is "
                                                                   "decided"),
    ("jsonl-lines", ANY_VERSION, EVERY_RUN, "", "every JSONL file the compiler reads (plan index, decision records, span "
                                                "maps, the managing decision store, the build map) is split on \\n only, so "
                                                "a raw U+2028 inside a value stays in its record"),
    ("gap-key-unique", ANY_VERSION, EVERY_RUN, "", "the store: gap keys are unique among decided records"),
    ("row-max-seconds", ROUND4_CHECKS_FROM, EVERY_RUN, DISPATCH, "every generated_inputs row of a fixture a check lists carries a "
                                                                 "finite, positive max_seconds no larger than 2^53"),
    ("parent-module", ANY_VERSION, HANDING, HANDING, "with --base-root: every .rs file of the write set the base lacks, "
                                                     "except a target root, has its parent module file in registers_in or "
                                                     "the write set; a parent the base lacks is a new folder's <dir>.rs, or a "
                                                     "test program's root, which setup makes; on --for-gate a prerequisite's "
                                                     "write set counts as on the base"),
    ("mod-rs", ROUND5_CHECKS_FROM, EVERY_RUN, HANDING, "no mod.rs file in the write set or registers_in (clippy's "
                                                       "mod_module_files is denied; shared test code is a sibling of "
                                                       "tests/<program>/main.rs); a note on an earlier-compiled file's "
                                                       "ordinary run; setup refuses it too"),
    ("registers-in-base", ANY_VERSION, DISPATCH, DISPATCH, "with --base-root: every registers_in entry is already on the base as "
                                                           "the whole top-level declaration, its attributes included; with "
                                                           "--skip-registers-in (the landing tool is live) its line may wait for "
                                                           "landing, but its file must be on the base"),
    ("entry-tied", ANY_VERSION, HANDING, HANDING, "with --base-root, and in setup: an added non-root .rs file whose parent "
                                                  "is not in the write set has exactly one registers_in entry there, and "
                                                  "each entry declares a file of the write set by its name, not one the "
                                                  "base already has"),
    ("test-root-write", ROUND5_CHECKS_FROM, EVERY_RUN, "", "a test program's root, tests/<program>/main.rs, is never in a "
                                                           "write set; setup makes a missing one with its entries"),
    ("speed-bound", ROUND4_CHECKS_FROM, EVERY_RUN, "", "a speed check has bound at_most or at_least; at_least refuses max "
                                                       "and a pN with N over 50, N read with its decimals (p99.9, p00.1); "
                                                       "speed.strict is read and shown, and the gate judges it"),
    ("speed-runs", ROUND4_CHECKS_FROM, EVERY_RUN, "", "runs is present and at its floor (median, mean 5; max, min 20; pN "
                                                      "the larger of 100/(100-N) and 5, at_least pN of 100/N and 5; N keeps "
                                                      "its decimals, so p99.9 needs 1,000 and p99.99 10,000), unless "
                                                      "source.text gives that number"),
    ("speed-relative", ROUND8_CHECKS_FROM, EVERY_RUN, "", "a speed check with relative true has bound at_most, unit % and "
                                                         "value 5; the runs floor applies as to any speed check"),
    ("clock-seam-stub", ANY_VERSION, DISPATCH, DISPATCH, f"no {CLOCK_SEAM_STUB} assumption"),
    ("speed-at-most", ROUND5_CHECKS_FROM, EVERY_RUN, "", "at_most refuses min and a pN with N under 50, N read with its "
                                                         "decimals"),
    ("assumption-key-unique", ROUND5_CHECKS_FROM, EVERY_RUN, "", "assumption keys are unique within a WorkNode"),
    ("t3-refs", ANY_VERSION, HANDING, HANDING, "with --t3-tags and --t3-refs-root (both required there): t3_refs holds "
                                               "t3:<AREA>@<digest> with its reference's live digest for each area of "
                                               "its units in any state but contract-only, or \"no T3 overlap: contract "
                                               "code only\" when all are contract-only, and every key in the field "
                                               "names an existing reference with its live digest; a missing or changed "
                                               "reference is refused, and recompile refreshes the key; a note on other "
                                               "runs"),
    ("t3-reference-refused", ROUND6_CHECKS_FROM, EVERY_RUN, "", "with --t3-refs-root, a reference folder holding a symbolic link or an "
                                                                "unreadable file or folder is refused on every run, and the compile "
                                                                "receipt fails on it in any set; from 0.10.0 a reference root that "
                                                                "exists but is not a folder is refused, and so is a link or an "
                                                                "unreadable file or folder under a dot-name (dot-names stay out of "
                                                                "the digest); a t3refs folder that is itself a symbolic link is "
                                                                "refused for every area"),
    ("t3-prefill", ROUND5_CHECKS_FROM, "skeleton", "", "skeleton --t3-tags writes t3_refs from the T3 tags, and a T3 areas "
                                                       "section in the context packet with each area's key, folder and digest; "
                                                       "from 0.9.0 each key carries its reference's digest: the sha256 of one "
                                                       "line per regular file under t3refs/<AREA>/ (path with /, a tab, its "
                                                       "lower-case sha256, a newline), sorted by the path's UTF-8 bytes, "
                                                       "dot-names left out; from 0.10.0 it also writes the keys it wrote to "
                                                       "t3_refs_prefill; from 0.11.0 t3_refs_prefill is a list of {key, "
                                                       "unit_ids}, the source units whose areas gave each key, sorted; "
                                                       "from 0.13.0 the compile receipt's t3_refs lists every area tagged "
                                                       "on a unit of the scope's parts, emitted, held, excluded or omitted, "
                                                       "with its digest, or null and the reason, beside root and its "
                                                       "resolved_root, and every receipt names its set"),
    ("t3-waiting", ROUND6_CHECKS_FROM, "skeleton", "", "in a built set (H, P, L, W, S<n>), a WorkNode holding a unit in any "
                                                       "state but contract-only whose area has no reference fails the compile "
                                                       "receipt, naming the WorkNode, unit and area; sets C and D get the key "
                                                       "without a digest and a note"),
    ("set-numbers", ROUND6_CHECKS_FROM, "skeleton", "", "a scope that would give a set more than 999 WorkNodes is refused "
                                                        "before any file is written"),
    ("context-only-carried", ROUND6_CHECKS_FROM, "skeleton", "", "a context-only unit with live requirements is carried by a WorkNode of "
                                                                 "the scope or a pinned one (--worknodes); otherwise the receipt fails "
                                                                 "and skeleton exits 2"),
    ("historical-criteria", ROUND6_CHECKS_FROM, "skeleton", "", "a criterion the plan labels historical becomes no item; each one is "
                                                                "listed with an open_gap for the managing AI to confirm the label"),
    ("setup-lines", ANY_VERSION, "setup", "", "setup runs the gate's both-lists, test-root and prerequisite-aware "
                                              "parent checks before it writes, refuses two different lines for one "
                                              "module, matches an entry only by the whole top-level declaration with "
                                              "its attributes, never inserts between an attribute and its item, and "
                                              "writes only registers_in lines, missing declared module files, new "
                                              "folders' <dir>.rs files and a missing test program root, the same "
                                              "bytes on every run"),
    ("recompile-order", ANY_VERSION, "recompile", "", "recompile orders write sets that share a path, or hold a "
                                                      "folder and a path inside it, and refuses a cycle; from 0.10.0 "
                                                      "each journey edge counts (the owner after each WorkNode it "
                                                      "lists), and a cycle through one is named; from 0.11.0 the "
                                                      "cycle check counts start edges and completion edges "
                                                      "(required_before_completion and journey edges) together, and "
                                                      "two WorkNodes sharing a path are ordered by a start edge, "
                                                      "since a completion edge lets the owner start first; reaches "
                                                      "adds no edge and no cycle check counts it"),
    ("recompile-journeys", ROUND8_CHECKS_FROM, "recompile", "", "recompile writes each WorkNode a journey lists into the "
                                                               "owner's request.ordering.required_before_completion, sorted "
                                                               "and kept with what is there, never into depends_on or "
                                                               "required_before_start; the receipt lists it, and a handed-off "
                                                               "owner's generation goes up by one"),
    ("recompile-screen-look", ROUND8_CHECKS_FROM, "recompile", "", "with --screen-catalogue, recompile adds one open_gap "
                                                                  "(unsettled_detail, gap key <units>|unsettled_detail|screen "
                                                                  "look <screen_id>) to each filled WorkNode whose "
                                                                  "context.screen has no look, naming the catalogue's looks "
                                                                  "for that screen, and not again while it is open or "
                                                                  "settled"),
    ("recompile-generation", ROUND6_CHECKS_FROM, "recompile", "", "recompile writes the saved criteria and the test binding "
                                                                  "only, never status or blocker_refs, and adds one to "
                                                                  "generation on a handed-off WorkNode whose pinned content it "
                                                                  "changed, listed in its receipt; from 0.10.0 the receipt lists "
                                                                  "each WorkNode's rendered test binding"),
    ("recompile-design", ROUND7_CHECKS_FROM, "recompile", "", "with --screen-catalogue, recompile writes design_source for a "
                                                              "filled context.screen the catalogue maps at its window size and "
                                                              "look, with manifest (path and sha256) when the catalogue has "
                                                              "manifests/<screen_id>.json"),
    ("compile-journeys", ROUND10_CHECKS_FROM, "recompile", "", "skeleton and recompile run journey-targets, "
                                                               "journey-cycle and journey-phase on the WorkGraph they"
                                                               " build and write no file when one fails; their "
                                                               "receipts record each WorkNode's build_phase"),
    ("recompile-t3", ROUND6_CHECKS_FROM, "recompile", "", "with --t3-tags, recompile rewrites t3_refs as skeleton "
                                                          "writes it, keeps each key the drafter added with its "
                                                          "digest refreshed, refuses one whose area has no reference "
                                                          "and a reference holding a symbolic link or an unreadable "
                                                          "file, records the tags' sha256 and each reference's "
                                                          "digest, and on a filled WorkNode adds one open_gap "
                                                          "(unsettled_detail) per area whose digest is new or "
                                                          "changed, its gap key stable; from 0.10.0 it writes t3_refs"
                                                          " as the new pre-fill plus each key not in the old "
                                                          "t3_refs_prefill (every key when the field is missing), "
                                                          "digests refreshed, then the new t3_refs_prefill, and on a "
                                                          "filled WorkNode adds one open_gap per pre-fill key that "
                                                          "dropped out; from 0.11.0 it reads t3_refs_prefill in both "
                                                          "forms and writes {key, unit_ids}; on a filled WorkNode a "
                                                          "unit that gave a key and left its area while another unit "
                                                          "keeps the key adds one open_gap "
                                                          "(<unit>|unsettled_detail|t3 membership <area> tagged -> "
                                                          "<new state>), a 0.10.0 list of strings adds one open_gap "
                                                          "per key (<units>|unsettled_detail|t3 pre-fill key <area> "
                                                          "confirm), and a digest gap's key is "
                                                          "<units>|unsettled_detail|t3 reference <area>@<old digest "
                                                          "or none> -> <new digest>; from 0.13.0 a membership gap's "
                                                          "finding id is its gap key, transition included, so a settled "
                                                          "finding for one transition never settles another (an older "
                                                          "finding holding the same gap key still settles it)"),
    ("unblock", ROUND7_CHECKS_FROM, "unblock", "", "unblock reads the compile's pinned registry (refused when "
                                                   "--root's differs from provenance.registry_sha256); from 0.11.0 it "
                                                   "checks each deferred unit's evidence itself: a --gate line "
                                                   "passing the WorkNode, a passing completeness receipt and, when "
                                                   "risky, a referee receipt (--evidence) naming the unit and the "
                                                   "sha256 of the entry's current criteria, and a bound binding "
                                                   "receipt in bind/, each naming the current content_sha256 or "
                                                   "content an unblock link leads from; it clears a unit in every "
                                                   "WorkNode of its split group (the set and the WorkGraph) or in "
                                                   "none; it writes gate_verdict pass and each reference as "
                                                   "<path>@<sha256>, removes the dac- id, and when no blocker is left "
                                                   "writes status accepted and request status request_draft before "
                                                   "hand-off, or with --handed-off status ready, request status "
                                                   "intake_pending and generation plus one after it; all files or "
                                                   "none, a link unblock/<worknode_id>/<content after>.g<generation>.json per WorkNode "
                                                   "changed, and a receipt; from 0.12.0 --handed-off needs "
                                                   "--from-generation for each WorkNode, a WorkNode whose link "
                                                   "already leads from that generation to its current content is left "
                                                   "alone, any other state is refused, and a split-group member "
                                                   "already cleared with matching references counts as cleared; from "
                                                   "0.13.0 it writes each WorkNode's link before the WorkNode, so a "
                                                   "rerun finds a written link and writes the WorkNode once more at "
                                                   "generation plus one, while a WorkNode past its generation with no "
                                                   "link is refused; a split-group member counts as cleared only with "
                                                   "its dac- id gone, its deferred entry passed and each written "
                                                   "reference matching its file's sha256; a WorkNode none of whose "
                                                   "units cleared is not written, and one that cleared a unit is "
                                                   "written even while another waits; it exits 0 only when every "
                                                   "deferred unit of the intent's WorkNodes is cleared (now or "
                                                   "before), 3 when any unit waits, even when every WorkNode that "
                                                   "cleared a unit was written, and 2 when refused, with no WorkNode "
                                                   "or link written and the run receipt recording the refusal and its "
                                                   "reason; the run receipt lists each deferred unit of each WorkNode "
                                                   "of the intent as cleared (now or before) or waiting, with member "
                                                   "and reason; split members whose deferred entries hold different "
                                                   "criteria are refused, naming them; a unit waits while a member's "
                                                   "binding receipt has a deferral_criteria gap for its entry, and in "
                                                   "a split group while a criterion is named by no member's "
                                                   "deferral_criteria, naming it; amendment 16: --adoption <unit> at "
                                                   "--root's plans head, when the unit is no longer adoption-gated "
                                                   "there, removes producer_adoption:<unit> from each native ticket's "
                                                   "blocker_refs, sets F-<unit>-adoption-gate's disposition to "
                                                   "resolved with the plans head in its text, writes the unblock link "
                                                   "and, with no blocker left, the states a cleared deferral gets "
                                                   "(accepted before hand-off, ready with generation plus one after "
                                                   "it); while the unit is still gated it exits 3 and changes "
                                                   "nothing, and a unit with no native ticket among the files is "
                                                   "refused; the lineage reader reads links/ beside unblock/"
                                                   "; amendment 17: unblock --bind names the bind folder (default "
                                                   "bind/ beside the first --workgraph receipt), and its links are "
                                                   "unblock/<worknode_id>/<content after>.g<generation>.json in "
                                                   "the one unblock/ folder beside it; --adoption reads every "
                                                   "current-assignment line of the unit, exits 2 for a unit with "
                                                   "no native ticket, 3 while any line still requires producer "
                                                   "adoption, and 2 while the unit's build role at the head is not "
                                                   "build (a unit contract-only only through its adoption-gated "
                                                   "preparation, mode prepared_without_admission or contract_only "
                                                   "with the preparation's no-code sentence, is build once a "
                                                   "current assignment records adoption); it restores the status "
                                                   "before the block: accepted (ready after hand-off) only with a "
                                                   "--gate line passing and a bound binding receipt for the "
                                                   "content or a content its links lead back from, checked when it "
                                                   "was checked, filled and with no other open_gap, and otherwise "
                                                   "draft with request_draft; a retry after the write finds its "
                                                   "link, exits 0 and writes nothing"
                                                   "; amendment 18: --adoption reads every current-assignment and "
                                                   "Current registration line, family by family, and a family counts "
                                                   "as adopted only when its own line records producer adoption "
                                                   "(pending, missing or contradictory stays gated); the status comes "
                                                   "from the evidence, never a remembered one, and a WorkNode past "
                                                   "hand-off without a passing --gate line and a bound receipt is "
                                                   "refused (exit 2), its file unchanged"),
    ("bind", ROUND8_CHECKS_FROM, "bind", "", "bind refuses a WorkNode whose saved test_binding differs from a fresh "
                                             "render; it writes "
                                             "bind/<id>/<content_sha256>.g<generation>.gate.<n>.json (with --landed, "
                                             "<content_sha256>.g<generation>.<base commit>.<n>.json, <n> from 1) with "
                                             "the binding, every surface (each live acceptance unit's checks and "
                                             "leftover shares with their carriers, each deferred entry's criteria "
                                             "with the items carrying its deferral_item_id, owned and listing "
                                             "journeys, uses providers with their landed commits, reused tests found "
                                             "on the base) and its gaps, keys sorted and no clock, never rewriting a "
                                             "receipt: bytes equal to the highest-numbered receipt of the name write "
                                             "nothing, other bytes the next number, created exclusively, and bind "
                                             "prints each path written or matched; at dispatch a provider that has "
                                             "not landed and a reused test not on the base are refused; from 0.13.0 a "
                                             "reused test resolves by its full name on --base-root by Rust's module "
                                             "file rules (mod m; is m.rs or m/mod.rs beside a crate root, in the "
                                             "folder named after a non-root module, inline mod read in place, a "
                                             "#[path] module refused) to a #[test] function in that exact module, "
                                             "before the gate (--base-root alone, a gate receipt) and at dispatch "
                                             "(--landed with --base-root); set and WorkGraph WorkNodes are read from "
                                             "the --worknodes files first, else from the skeleton beside their "
                                             "WorkGraph receipt, which claims nothing (no held entries, no "
                                             "interface), their source units from that file, else the receipt row's "
                                             "unit_ids, else the receipt's coverage map, and a prerequisite or "
                                             "WorkGraph WorkNode bind needs with neither file is refused, naming it; "
                                             "each uses entry records {name, from, provider}: the prerequisite whose "
                                             "file has an interface line declaring the name public as interface-form "
                                             "reads it, several told apart by the one whose write set holds the "
                                             "module file from names, else base when the crate named by from's first "
                                             "segment has that module file and declares the name pub, else refused, "
                                             "the problem naming the remedies (add the provider to prerequisites, "
                                             "drop the entry, or reword the provider's interface line), and provides "
                                             "is never read as names; at dispatch (--landed) the gate's binding "
                                             "receipt for this content or a content its links (links/ and unblock/ "
                                             "beside the bind folder) lead back from is required, and a provider that "
                                             "differs from the gate's receipt (the newest: highest generation, then "
                                             "highest number) is refused, naming both; each reaches rule is a surface "
                                             "with its checks, a rule with neither a check nor test_gaps a test gap: "
                                             "a held rule has no owner build, an outside rule names its own "
                                             "enforcers, found per rule and surface (the WorkNodes in the WorkGraph "
                                             "or the files given whose held entry for the contract lists that rule on "
                                             "that surface; when none, those whose source units hold the surface and "
                                             "that claim no rule of the contract in a held entry, skeletons included; "
                                             "for a criterion: key also those whose items or journeys trace its "
                                             "acceptance unit, their own or a received share; never a plan-only "
                                             "WorkNode, one whose file holds a plan_text check, and never a WorkNode "
                                             "of set L, C or D for a WorkNode of another set) and at dispatch their "
                                             "landed commits, or with base_module the base commit once the module "
                                             "file resolves on --base-root (refused in gate binding while a WorkNode "
                                             "enforces any rule of the entry, or when the file is missing; in a "
                                             "dispatch binding such a WorkNode is the rule's enforcer beside the base "
                                             "module); a rule whose enforcer has not landed at dispatch, or with no "
                                             "enforcer and no base_module, has an owner-build gap (block_completion, "
                                             "naming the contract unit, the rule and the missing build), listed apart "
                                             "from the test gaps and never making the verdict gap; the receipt names "
                                             "each file a provider or enforcer was read from with its sha256 "
                                             "(read_files) and lists the WorkNodes read as skeletons (skeletons); "
                                             "with --landed it lists deferred_checks, each {check_id, reason, "
                                             "waiting_on}: each outside check with an owner-build gap (the contract "
                                             "unit and the missing build) and each check of an owned journey whose "
                                             "listed WorkNodes have not all landed (the journey and its unlanded "
                                             "WorkNodes), an empty list meaning the checks attempt can be dispatched, "
                                             "and without --landed no deferred_checks is written; with --landed "
                                             "naming this WorkNode itself the receipt has rebuild_of, that landed "
                                             "commit, and otherwise none; at dispatch each owned journey's surface "
                                             "names its listed WorkNodes' landed commits and read_files names their "
                                             "files (role listed); a not_reached entry is recorded with its reason "
                                             "and binds nothing; each deferred criterion is a surface with the items "
                                             "naming it in deferral_criteria, a criterion with none a test gap unless "
                                             "the entry's unit is in a split group (the registry item and "
                                             "--workgraph), where unblock checks the group; each plan_text check is a "
                                             "plan-side surface routed to its plan-check receipt; amendment 16: each "
                                             "reaches rule and surface is a required surface recorded with its "
                                             "disposition and evidence, shadowed and named_gap marked coverage_credit "
                                             "false; each test gap whose decision_id is in decision_records is listed "
                                             "in test_gaps (test_gap_policy block_completion, naming the rule, "
                                             "surface and case) apart from the gaps, never making the verdict gap, "
                                             "and any other test gap is a gap; a uses prerequisite of set L, C or D "
                                             "is ignored for a WorkNode of another set, and such a journey member is "
                                             "refused; a WorkNode past the gate (status accepted, intake_pending or a "
                                             "coordinator state, or blocked after intake_pending) whose content has a "
                                             "gate receipt gets no new one, and bind says dispatch binds it; --since "
                                             "<receipt> with --landed lists in recheck each outside check whose rule "
                                             "and surface has an enforcer that receipt did not list, {check_id, rule, "
                                             "surface, new_enforcers}, and records the receipt's path and sha256 in "
                                             "since; one whose new enforcer has not landed is also in deferred_checks"
                                             "; amendment 17: held claims match on rule, surface and surface_ref "
                                             "(on rule and surface when the claim names none), and reached_rule "
                                             "rows, recheck rows and test gaps carry surface_ref; an evidence-only "
                                             "rule (no check_ids, no test_gaps, evidence) is recorded "
                                             "evidence_only and is no test gap; for a criterion: key the enforcers "
                                             "are the claimers, the WorkNodes whose items, owned journeys or keyed "
                                             "received shares trace it, and the undrafted holders of the surface "
                                             "(a skeleton, a file whose title is unfilled, a WorkGraph WorkNode "
                                             "with no file), never a drafted holder that neither claims nor "
                                             "carries it; for schema: and failure: keys the claimers, else the "
                                             "holders with no held entry for the contract; for a set L WorkNode at "
                                             "dispatch an enforcer, provider or journey member of another set "
                                             "counts only when --landed names it, and otherwise is an owner-build "
                                             "gap with reason not on L's pinned base, never a deferred check; a "
                                             "base module gone at dispatch is refused, naming the managing step's "
                                             "rewrite without base_module (a content change, back through checked "
                                             "and the gate; a late claim never retires it); each deferred_checks "
                                             "row has state waiting, or ready for a check the --since receipt or "
                                             "an earlier dispatch receipt of this content's lineage deferred that "
                                             "waits no longer; uses providers are compared with the gate receipt "
                                             "per occurrence, a different count or order of names refused as a "
                                             "content change; a WorkNode past the gate gets no gate receipt for "
                                             "any content, refused when neither its content nor a content its "
                                             "links lead back from has one; links are followed by transition, "
                                             "<content>.g<generation>.json, along the exact chain for the current "
                                             "generation"
                                             "; amendment 18: \"no single-rule credit\" in the reached_rule row "
                                             "(no_single_rule_credit lists the checks) of a check that only shadowed, "
                                             "named_gap or human_only rules list; one evidence-only predicate, never "
                                             "met by a shadowed rule; ready carried across a link that bumps the "
                                             "generation; gate bind past the gate refuses receipt trouble; set L "
                                             "counts a cross-set input only when its landed commit is an ancestor of "
                                             "L's pin, leaves the checks of a pinned-base gap out of the build "
                                             "(omitted_checks, never deferred) and lists a uses provider off the pin "
                                             "in not_runnable with its landed commit; at dispatch a moved base module "
                                             "is refused naming its new path, and a missing one is an owner-build gap "
                                             "with a named repair (in set L a pinned-base gap); the gate binds a "
                                             "base_module beside an enforcer while the base holds its surface; "
                                             "--since takes a dispatch receipt only; amendment 18 (R135 addendum): "
                                             "an earlier dispatch receipt's omitted_checks along the lineage are "
                                             "read as its deferred_checks are: outside set L, one the current bind "
                                             "neither defers nor omits is marked ready (the base holds the module "
                                             "again, or its enforcer has landed) with omitted_before, the reason it "
                                             "was left out, and in set L an omitted check never returns, since set P "
                                             "carries those units; until it is credited it blocks done, part done and "
                                             "build done: while it stays omitted each receipt keeps its owner-build "
                                             "gap (block_completion), and once ready its row waits for the landing "
                                             "receipt of the checks attempt that writes it; the coordinator re-binds "
                                             "every WorkNode with deferred or omitted checks after each landing"),
    ("link", ROUND10_CHECKS_FROM, "link", "", "link <WorkNode> --before <earlier file> --kind <kind> writes "
                                              "links/<worknode_id>/<new content_sha256>.g<generation>.json beside the bind folder, "
                                              "{before, kind, generation}, when every content difference belongs to "
                                              "the kind (refresh: prerequisites, and uses[].from with names "
                                              "unchanged; unblock: what unblock writes; leftovers: a leftover entry's "
                                              "worknode_id and wake in unit_parts or a split_or_merge finding; "
                                              "duplicate_allowed: one added entry), and otherwise refuses, naming "
                                              "each field outside it; recompile writes a refresh link and skeleton "
                                              "--update-leftovers a leftovers link when they change only those "
                                              "fields, and none otherwise"
                                              "; amendment 17: links are named by transition, "
                                              "links/<worknode_id>/<new content_sha256>.g<generation>.json, so a "
                                              "return to an earlier content at a new generation is a new link; an "
                                              "identical retry writes nothing; leftovers compares leftovers per "
                                              "share (share id, or acceptance id, with its what), so a split or "
                                              "merge only by carrier is a leftovers link"
                                              "; amendment 18: a link records both ends with their generations "
                                              "(before and after, each content_sha256 and generation) and its kind, "
                                              "and stays named by its after end"),
    ("brief-receipt", ROUND7_CHECKS_FROM, "brief", "", "brief renders the owned journeys with their checks and listed "
                                                       "WorkNodes, the wiring rows with the WorkNodes that supply the "
                                                       "other sides, design_source with its manifest's shots and "
                                                       "anchors, and design_brief's path and text; with --out it "
                                                       "writes the brief and a receipt beside it (words, bytes, the "
                                                       "context packet's bytes, the WorkNode's content_sha256, the "
                                                       "compiler version); with --bind-receipt (the dispatch binding "
                                                       "receipt, refused when it names another worknode_id, a "
                                                       "content_sha256 that is neither this WorkNode's nor one its "
                                                       "links lead back from, or is not a dispatch receipt) each "
                                                       "check its deferred_checks lists stays under its item or "
                                                       "journey marked not in this build: written in a checks "
                                                       "attempt, with its reason and what it waits on, its completion "
                                                       "command left out, and with rebuild_of the rebuild line, while "
                                                       "a receipt with neither renders the plain brief byte for byte; "
                                                       "with --checks-attempt (the dispatch receipt that deferred "
                                                       "checks) and --bind-receipt (the current one, refused while it "
                                                       "lists a deferred check) it renders only the deferred checks "
                                                       "with their item's or journey's lines, rows, broken_copy and "
                                                       "fails_on_base_because, the landed commits and interface lines "
                                                       "of their enforcers or listed WorkNodes read from the files "
                                                       "the current receipt names (refused when one's sha256 "
                                                       "changed), or the base commit and base_module, the write set's "
                                                       "tests/ files, no product code change, the .pmb/broken/<check "
                                                       "id>.patch patches, .pmb/stub.patch for a changes check and "
                                                       "the coordinator's runs; the brief receipt records each "
                                                       "binding receipt's path and sha256; amendment 16: "
                                                       "--checks-attempt (the receipt the checks were written "
                                                       "against) with --bind-receipt also renders each check the "
                                                       "current receipt lists in recheck, with every enforcer's "
                                                       "interface lines and landed commit, and for the checks it "
                                                       "lists renders as the build brief does the time rule with the "
                                                       "clock seam from uses, their fixtures with the copy rule and "
                                                       "fixture guide, exact_tokens and negative_constraints, and the "
                                                       "small files they read, and for an outside check the "
                                                       "direct-call, test-file and no-Cargo.toml lines; the build "
                                                       "brief's red-first line, its rebuild line and the stub-patch "
                                                       "line say the checks commit stubs only the items the WorkNode "
                                                       "adds while items on the base keep their base bodies, and a "
                                                       "rebuild and .pmb/stub.patch put the WorkNode's own items back "
                                                       "as its first build's checks commit had them"
                                                       "; amendment 17: --checks-attempt renders the ready subset, "
                                                       "the deferred checks the current receipt does not mark "
                                                       "waiting, and lists the waiting ones as left for a later "
                                                       "checks attempt, refusing only a current receipt that marks "
                                                       "every deferred check waiting, naming each and what it "
                                                       "waits on; a check of a base_and_enforcer_builds rule "
                                                       "renders both routes, the base commit, base_module and "
                                                       "certified surface beside the enforcers; each rule line "
                                                       "shows on surface <surface> and its surface_ref; every "
                                                       "small read_set schema file of the WorkNode is rendered"
                                                       "; amendment 18: --checks-attempt takes --landed-attempt "
                                                       "<brief receipt> for each landed checks attempt and renders "
                                                       "the pending subset: a check credited for the same final "
                                                       "inputs, or whose inputs changed (a fresh run), is not written "
                                                       "again; the receipt records checks_attempt.credits (each check "
                                                       "rendered with its final inputs), not_written_again and "
                                                       "landed_attempts (path and sha256), and with nothing pending "
                                                       "the brief is refused (exit 2); both briefs list every check's "
                                                       ".pmb/broken/<check id>.patch line, and the build brief is "
                                                       "refused when its dispatch receipt records not_runnable"
                                                       "; amendment 18 (R135 addendum): the coordinator re-binds "
                                                       "every WorkNode with deferred or omitted checks after each "
                                                       "landing, and a check left out of an earlier build that "
                                                       "comes back ready is rendered in the checks attempt with the "
                                                       "reason it was left out"),
    ("backport-criteria", ANY_VERSION, "backport-check", "", "the pinned content_sha256 matches, and each deferred unit's written "
                                                             "criteria equal the plan text's (its owner document's YAML block at "
                                                             "--root), item for item; a plan index that disagrees with the plan text "
                                                             "is a mismatch"),
    ("plan-check", ROUND10_CHECKS_FROM, "plan-check", "", "plan-check --root <plans checkout> --receipt-dir <dir> "
                                                          "evaluates each WorkNode's plan_text checks and writes "
                                                          "plan-check/<worknode_id>/<content_sha256>@<plans "
                                                          "head>.json with each check's result; exit 0 when all pass,"
                                                          " 3 when any fails, 2 refused with no receipt written"),

)


def list_checks(registry: tuple[tuple[str, tuple[int, ...] | str, str, str, str], ...] = CHECK_LIST) -> str:
    def cut(version: tuple[int, ...] | str) -> str:
        return version if isinstance(version, str) else ".".join(map(str, version)) if version else "any"

    unknown = [name for name, _, runs, anyway, _ in registry if runs not in KNOWN_RUNS or anyway not in ("",) + KNOWN_RUNS]
    if unknown:
        raise ValueError(f"checks {', '.join(unknown)} name a run that is none of {', '.join(KNOWN_RUNS)}")
    rows = [("binds from", "binds on", "any version on", "check", "what it holds")] + [
        (cut(version), runs, anyway or "-", name, holds) for name, version, runs, anyway, holds in registry]
    widths = [max(len(row[column]) for row in rows) for column in range(4)]
    return "\n".join("  ".join(f"{row[column]:<{widths[column]}}" for column in range(4)) + f"  {row[4]}"
                     for row in rows) + f"\ncompiler {COMPILER_VERSION}; {len(registry)} checks"


WORKNODE_FILE = re.compile(WORKNODE_ID.pattern + r"\.json")


def worknode_files(paths: list[Path]) -> tuple[list[Path], str | None]:
    files: list[Path] = []
    for path in paths:
        if not path.is_dir():
            files.append(path)
            continue
        found = sorted(child for child in path.iterdir() if child.is_file() and WORKNODE_FILE.fullmatch(child.name))
        if not found:
            return [], (f"--worknodes {path} is a folder with no WorkNode file in it (a file named WN-<id>.json, read "
                        "from the folder itself, not its subfolders)")
        files.extend(found)
    return list(dict.fromkeys(files)), None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile WorkNode skeletons from the plan index, check them, and render builder briefs.")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root holding Plans/")
    parser.add_argument("--decisions", type=Path, default=None, help="folder of per-plan decision record JSONL files")
    parser.add_argument("--host-table", type=Path, default=None,
                        help="the fleet build command's host table (.json or .toml); without it the built-in names "
                             + ", ".join(BUILTIN_HOSTS) + " are refused")
    parser.add_argument("--host-field", default="hosts", help="dotted field of the host table that holds the host names")
    commands = parser.add_subparsers(dest="command", required=True)
    skeleton = commands.add_parser("skeleton", help="build skeleton WorkNodes and context packs for a scope file")
    skeleton.add_argument("scope", type=Path)
    skeleton.add_argument("--out", type=Path, required=True)
    skeleton.add_argument("--screen-catalogue", type=Path, default=None,
                          help="screen catalogue.json; a screen part whose context.screen maps to one of its shots gets "
                               "design_source and the gui pre-fill")
    skeleton.add_argument("--workgraph", type=Path, action="append", default=[],
                          help="compile receipt of another compile (workgraph_construction), read for prerequisites outside "
                               "this scope (repeatable)")
    skeleton.add_argument("--worknodes", type=Path, nargs="+", action="extend", default=[],
                          help="WorkNode files already drafted or landed; prerequisites read their interface, state and paths")
    skeleton.add_argument("--update-leftovers", type=Path, nargs="+", default=[],
                          help="WorkNode files whose leftover entries naming a regrouped WorkNode of this set are updated in "
                               "place")
    skeleton.add_argument("--bind", type=Path, default=None,
                          help="the binding folder (default bind/ beside the first --workgraph receipt); an "
                               "--update-leftovers change to leftover entries' worknode_id and wake alone writes a "
                               "leftovers link in links/ beside it")
    skeleton.add_argument("--skip-registers-in", action="store_true",
                          help="the landing tool is live (it re-applies registration lines at landing); recorded in the "
                               "compile receipt")
    skeleton.add_argument("--t3-tags", type=Path, default=None,
                          help="pm-build-coord's T3 tags file (map/out/t3-tags.json), read only: fills t3_refs and the "
                               "context packet's T3 areas; its sha256 goes in the compile receipt")
    skeleton.add_argument("--t3-refs-root", type=Path, default=T3_REFS_ROOT,
                          help=f"pm-build-coord's folder; an area's T3 reference is its t3refs/<AREA>/ folder, and each "
                               f"t3_refs key carries that folder's digest (default {T3_REFS_ROOT})")
    skeleton.add_argument("--converted-plans", type=Path, default=None,
                          help="JSON manifest mapping Plans/<name>.md to its converted copy ({file, sha256}) or its "
                               "converted parts ([{file, sha256, lines}]); context packets then quote the converted "
                               "words, a source unit without a converted copy refuses the compile, and the receipt "
                               "records the manifest and file sha256 values")
    check = commands.add_parser("check", help="run the free checks on WorkNode files")
    check.add_argument("paths", type=Path, nargs="*")
    check.add_argument("--schema", type=Path, default=None)
    check.add_argument("--list-checks", action="store_true", help="print every check with its cut-off version and exit")
    check.add_argument("--base-root", type=Path, default=None,
                       help="with --for-gate or --for-dispatch: the set's base checkout; every .rs file of a write set that "
                            "it lacks needs its parent module file in registers_in or in the write set, and under "
                            "--for-dispatch every registers_in entry must already be on it (with --skip-registers-in, "
                            "its file); required with --for-gate")
    check.add_argument("--decision-store", type=Path, default=None,
                       help=f"managing decision records (JSONL); default {DECISION_STORE_NAME} beside the schema")
    check.add_argument("--filled", action="store_true", help="also require every gap to be filled")
    check.add_argument("--max-items", type=int, default=8, help="acceptance items one WorkNode may carry (0: no cap)")
    check.add_argument("--workgraph", type=Path, action="append", default=[],
                       help="compile receipt (workgraph_construction) read as the WorkGraph; without it, leftover targets "
                            "and prerequisites are checked against the checked set alone (repeatable)")
    check.add_argument("--for-dispatch", action="store_true",
                       help="before a build: the trace, leftover-target, wake, host-name, gap, row, parent and stub checks "
                            "bind every WorkNode whatever its compiler version, as problems; needs --t3-tags; implies "
                            "--filled")
    check.add_argument("--for-gate", action="store_true",
                       help="the managing step's hand-off run: the gap, reading, t3_refs and parent checks bind whatever "
                            "the compiler version; needs --t3-tags and --base-root; implies --filled")
    check.add_argument("--t3-tags", type=Path, default=None,
                       help="pm-build-coord's T3 tags file (map/out/t3-tags.json), read only; required with --for-gate and "
                            "--for-dispatch")
    check.add_argument("--t3-refs-root", type=Path, default=None,
                       help=f"pm-build-coord's folder, whose t3refs/<AREA>/ folders are the T3 references (such as "
                            f"{T3_REFS_ROOT}); every t3_refs key must carry its reference's live digest; required with "
                            "--for-gate and --for-dispatch")
    check.add_argument("--worknodes", type=Path, nargs="+", action="extend", default=[],
                       help="prerequisite WorkNode files; on --for-gate a file in a prerequisite's write set counts as on "
                            "the base")
    check.add_argument("--screen-catalogue", type=Path, default=None,
                       help="screen catalogue.json: a gui WorkNode without design_source is a problem only when the "
                            "catalogue maps no shot for its context.screen, and --for-dispatch checks design_source.manifest "
                            "against its sha256")
    check.add_argument("--bind", type=Path, default=None,
                       help="the bind folder (default bind/ beside the first --workgraph receipt), read on --for-gate "
                            "and --for-dispatch: <worknode_id>/<content_sha256>.g<generation>.gate.<n>.json gate "
                            "receipts and <worknode_id>/<content_sha256>.g<generation>.<base commit>.<n>.json dispatch "
                            "receipts, each payload's role, generation and base commit matching its name; links/ and "
                            "unblock/ beside it hold <worknode_id>/<content_sha256>.g<generation>.json links; the "
                            "run receipt names the path and sha256 of each binding receipt and link it consumed")
    check.add_argument("--skip-registers-in", action="store_true",
                       help="the landing tool is live: under --for-dispatch an entry's line may wait for landing, but "
                            "its file must be on the base; 0.6.x and 0.7.x registers_in leave the disjoint write-set "
                            "check; recorded in the receipt")
    setup = commands.add_parser("setup", help="write the set's registration lines, empty module files and new folders' "
                                              "module files into a base checkout; never commits")
    setup.add_argument("paths", type=Path, nargs="+", help="gated WorkNode files")
    setup.add_argument("--base-root", type=Path, required=True, help="the checkout the set's setup commit is made in")
    recompile_command = commands.add_parser("recompile", help="the managing step's recompile: order overlapping write "
                                                              "sets, replace the clock-seam stub, refresh prerequisites, "
                                                              "refresh t3_refs (with --t3-tags), render the canonical "
                                                              "request and its saved criteria; edits the files in place")
    recompile_command.add_argument("paths", type=Path, nargs="+")
    recompile_command.add_argument("--workgraph", type=Path, action="append", default=[],
                                   help="compile receipt (workgraph_construction) giving the WorkGraph order (repeatable)")
    recompile_command.add_argument("--worknodes", type=Path, nargs="+", action="extend", default=[],
                                   help="other WorkNode files, read for what each prerequisite provides")
    recompile_command.add_argument("--clock-seam", default=None, help="the seam as <crate path>::<Type>")
    recompile_command.add_argument("--clock-seam-worknode", default=None,
                                   help="the planned WorkNode that builds the seam; adds the prerequisite and the edge")
    recompile_command.add_argument("--t3-tags", type=Path, default=None,
                                   help="pm-build-coord's T3 tags file (map/out/t3-tags.json), read only: rewrites t3_refs "
                                        "as skeleton writes it, keeping each key the drafter added with its digest "
                                        "refreshed")
    recompile_command.add_argument("--t3-refs-root", type=Path, default=T3_REFS_ROOT,
                                   help=f"pm-build-coord's folder holding t3refs/<AREA>/ (default {T3_REFS_ROOT})")
    recompile_command.add_argument("--receipt", type=Path, default=None,
                                   help="where to write the receipt (default recompile-receipt.json beside the first file)")
    recompile_command.add_argument("--bind", type=Path, default=None,
                                   help="the binding folder (default bind/ beside the first --workgraph receipt); a "
                                        "change to prerequisites and uses[].from alone writes a refresh link in links/ "
                                        "beside it")
    recompile_command.add_argument("--screen-catalogue", type=Path, default=None,
                                   help="screen catalogue.json: writes design_source, with its manifest, for a filled "
                                        "context.screen the catalogue maps at its window size and look")
    unblock_command = commands.add_parser("unblock", help="check each deferred unit's evidence (the gate's pass, the "
                                                          "completeness and referee receipts, the binding receipt), write it "
                                                          "into the deferred entry, remove the dac- blocker, and write the "
                                                          "states when no blocker is left; a split group is cleared together "
                                                          "or not at all; edits the files in place")
    unblock_command.add_argument("paths", type=Path, nargs="+")
    unblock_command.add_argument("--gate", type=Path, action="append", default=[],
                                 help="the gate's output (JSONL: the run, then one line per WorkNode with worknode_id, "
                                      "verdict and content_sha256); repeatable")
    unblock_command.add_argument("--evidence", type=Path, action="append", default=[],
                                 help="a completeness or referee receipt {kind, plan_unit_id, criteria_sha256, "
                                      "content_sha256, verdict, run_id}; repeatable")
    unblock_command.add_argument("--workgraph", type=Path, action="append", default=[],
                                 help="compile receipt (workgraph_construction): the split groups, and bind/ and unblock/ "
                                      "beside the first one; repeatable, required")
    unblock_command.add_argument("--worknodes", type=Path, nargs="+", action="extend", default=[],
                                 help="the set's other WorkNode files, read for the split groups")
    unblock_command.add_argument("--handed-off", action="store_true",
                                 help="the coordinator's orchestrator runs it after hand-off, under its state lock; needs "
                                      "--from-generation for each WorkNode")
    unblock_command.add_argument("--from-generation", action="append", default=[], metavar="WORKNODE_ID=GENERATION",
                                 help="the generation the intent journalled for one WorkNode, repeatable, one per WorkNode "
                                      "(required with --handed-off): a WorkNode at it is written, one whose unblock link "
                                      "leads from it to its current content is left alone, and any other is refused")
    unblock_command.add_argument("--receipt", type=Path, default=None,
                                 help="where to write the receipt (default unblock-receipt.json beside the first file)")
    unblock_command.add_argument("--bind", type=Path, default=None,
                                 help="the bind folder (default bind/ beside the first --workgraph receipt); links/ and "
                                      "unblock/ sit beside it")
    unblock_command.add_argument("--adoption", default=None, metavar="UNIT",
                                 help="producer adoption: at --root's plans head, when no current assignment of UNIT "
                                      "still requires producer adoption and UNIT's build role is build, remove "
                                      "producer_adoption:UNIT from each native ticket given, resolve its "
                                      "F-UNIT-adoption-gate finding, write the unblock link and, with no blocker left, "
                                      "restore the status it had before it was blocked (accepted or ready only with a "
                                      "--gate line passing its content and a bound binding receipt, otherwise draft); "
                                      "exit 3 and no change while any assignment still gates it, exit 2 while its build "
                                      "role is not build; a retry after the write finds its link, exits 0 and writes "
                                      "nothing")
    bind_command = commands.add_parser("bind", help="write each WorkNode's binding receipt: its content_sha256 and "
                                                    "generation, the rendered test binding, every required surface with "
                                                    "the check or carrier that tests it and its route, and its test gaps")
    bind_command.add_argument("paths", type=Path, nargs="+")
    bind_command.add_argument("--workgraph", type=Path, action="append", default=[],
                              help="compile receipt (workgraph_construction); repeatable")
    bind_command.add_argument("--worknodes", type=Path, nargs="+", action="extend", default=[], help="the set's other WorkNode files")
    bind_command.add_argument("--out", type=Path, default=None,
                              help="the bind folder (default bind/ beside the first --workgraph receipt): "
                                   "<worknode_id>/<content_sha256>.g<generation>.gate.<n>.json for a gate binding, "
                                   "<worknode_id>/<content_sha256>.g<generation>.<base commit>.<n>.json for a dispatch "
                                   "binding; equal bytes write nothing, other bytes the next number")
    bind_command.add_argument("--base-root", type=Path, default=None,
                              help="the base checkout, where reused tests and base-provided names are found: the set's "
                                   "base before the gate, the exact base at dispatch; its git HEAD is the base commit")
    bind_command.add_argument("--landed", default=None,
                              help="marks a dispatch bind (needs --base-root and the gate's binding receipt for this "
                                   "content or a content its links lead back from): a JSON object (a file, or the text) "
                                   "from WorkNode id to landed commit; the receipt is then named for the base commit and "
                                   "lists deferred_checks and omitted_checks; the coordinator re-binds every WorkNode with "
                                   "deferred or omitted checks after each landing, and outside set L an earlier omitted check "
                                   "that this bind neither defers nor omits comes back ready")
    bind_command.add_argument("--since", type=Path, default=None,
                              help="with --landed: the dispatch binding receipt a check was written against, under its "
                                   "canonical name, for a (content, generation) on this WorkNode's lineage; each outside "
                                   "check whose rule and surface now has an enforcer that receipt did not list goes in "
                                   "recheck")
    link_parser = commands.add_parser("link", help="write a link from an earlier content of a WorkNode the gate accepted "
                                                   "to its current content, when every difference belongs to the kind; "
                                                   "refuses and names each field outside it")
    link_parser.add_argument("worknode", type=Path, help="the WorkNode file as it is now")
    link_parser.add_argument("--before", type=Path, required=True, help="the earlier file (the content the link leads from)")
    link_parser.add_argument("--kind", choices=LINK_KINDS, required=True,
                             help="refresh: prerequisites and uses[].from with names unchanged; unblock: what unblock "
                                  "writes; leftovers: a leftover entry's worknode_id and wake; duplicate_allowed: one "
                                  "added entry")
    link_parser.add_argument("--bind", type=Path, default=None,
                             help="the binding folder; links/<worknode_id>/<new content_sha256>.g<generation>.json is "
                                  "written beside it (default bind/ beside the first --workgraph receipt)")
    link_parser.add_argument("--workgraph", type=Path, action="append", default=[],
                             help="compile receipt (workgraph_construction), beside which bind/ sits")
    plan_check_command = commands.add_parser("plan-check", help="evaluate each WorkNode's plan_text checks at a plans "
                                                                "checkout and write its plan-check receipt; exit 0 when "
                                                                "all pass, 3 when any fails, 2 refused")
    plan_check_command.add_argument("paths", type=Path, nargs="+")
    plan_check_command.add_argument("--root", dest="plans_root", type=Path, required=True,
                                    help="the plans checkout; its git HEAD is the plans head in each receipt's name")
    plan_check_command.add_argument("--receipt-dir", type=Path, required=True,
                                    help="folder under which plan-check/<worknode_id>/<content_sha256>@<plans head>.json "
                                         "is written")
    backport = commands.add_parser("backport-check", help="check that a back-port wrote each pinned WorkNode's deferred "
                                                          "criteria into the plan; exit 2 on a mismatch")
    backport.add_argument("specs", nargs="+", help="WorkNode files, each as path or path@content_sha256")
    backport.add_argument("--root", dest="plans_root", type=Path, required=True,
                          help="the plans checkout after the back-port")
    backport.add_argument("--pins", type=Path, default=None, help="JSON object mapping worknode_id to its pinned "
                                                                  "content_sha256")
    scan = commands.add_parser("clock-scan", help="report real-clock calls in a built WorkNode's test code; exit 0 when "
                                                  "clean, 2 on hits, 1 when the scan itself fails")
    scan.add_argument("worknode", type=Path)
    scan.add_argument("--checkout", type=Path, required=True, help="the build's checkout root")
    brief = commands.add_parser("brief", help="render the builder's brief for one WorkNode")
    brief.add_argument("worknode", type=Path)
    brief.add_argument("--fleet-build", default=None, help="the fleet build command; the brief names it")
    brief.add_argument("--out", type=Path, default=None,
                       help="write the brief here, and its receipt beside it as <name>.receipt.json")
    brief.add_argument("--screen-catalogue", type=Path, default=None,
                       help="screen catalogue.json, to read design_source.manifest's shots and anchors")
    brief.add_argument("--bind-receipt", type=Path, default=None,
                       help="the WorkNode's current dispatch binding receipt (bind --landed) under its canonical name, "
                            "which must name the --base-root HEAD: the build attempt's brief marks each check it lists in "
                            "deferred_checks or omitted_checks not in this build and drops its completion command, adds "
                            "the rebuild line when it has rebuild_of, and is refused when it records the WorkNode not "
                            "runnable at its pin; with --checks-attempt, the receipt that marks each deferred check ready "
                            "or waiting, and the attempt renders the pending subset (ready, and not credited by a "
                            "--landed-attempt for the same final inputs), refused when nothing is pending; the "
                            "coordinator re-binds every WorkNode with deferred or omitted checks after each landing")
    brief.add_argument("--base-root", type=Path, default=None,
                       help="the attempt's exact base checkout; needed with --bind-receipt, whose base commit must be "
                            "its HEAD")
    brief.add_argument("--checks-attempt", type=Path, default=None,
                       help="the dispatch binding receipt that deferred checks, or the --since receipt of a recheck, "
                            "read as a predecessor under its canonical name: renders the checks attempt's brief (the "
                            "pending subset of the checks it deferred and the checks --bind-receipt lists in recheck, the "
                            "landed builds and interface lines they run against, their fixtures, time rule, exact names "
                            "and small files, the test files, the patches and the coordinator's runs); needs "
                            "--bind-receipt; the coordinator re-binds every WorkNode with deferred or omitted checks "
                            "after each landing, and a check an earlier build left out that comes back ready is "
                            "rendered too")
    brief.add_argument("--landed-attempt", type=Path, action="append", default=[],
                       help="with --checks-attempt: the brief receipt of an earlier checks attempt of this WorkNode that "
                            "landed; its checks are never rendered again (a changed input is a fresh run instead); "
                            "repeatable")
    brief.add_argument("--converted-plans", type=Path, default=None,
                       help="JSON manifest mapping Plans/<name>.md to its converted copy ({file, sha256}) or its "
                            "converted parts ([{file, sha256, lines}]); the brief's context is rendered from the "
                            "converted words and the brief receipt records the manifest and file sha256 values")
    diff = commands.add_parser("scout-diff", help="count WorkNodes that differ between two compiles")
    diff.add_argument("left", type=Path)
    diff.add_argument("right", type=Path)
    keys = commands.add_parser("assumptions", help="index assumption and decision keys to WorkNodes")
    keys.add_argument("paths", type=Path, nargs="+")
    count = commands.add_parser("count", help="count WorkNodes over all product units by the grouping rules alone")
    count.add_argument("--by", choices=("scope", "doc"), default="scope", help="part = owner doc and context scope, or owner doc")
    count.add_argument("--max-units", type=int, default=30)
    count.add_argument("--min-units", type=int, default=5)
    count.add_argument("--max-chars", type=int, default=60000)
    count.add_argument("--hard-chars", type=int, default=120000)
    count.add_argument("--threshold", type=float, default=0.9)
    count.add_argument("--doc", action="append", default=None, help="limit to these owner docs (repeatable)")
    count.add_argument("--max-items", type=int, default=8, help="acceptance items one WorkNode may carry; a unit with more is split into chained pieces (0: no cap)")
    sample = commands.add_parser("sample", help="draw product units at random and write the scope of the small WorkNodes they belong to")
    sample.add_argument("--size", type=int, default=200)
    sample.add_argument("--seed", type=int, required=True)
    sample.add_argument("--map", type=Path, default=None, help="build map units.jsonl giving depth and pending plan changes per unit")
    sample.add_argument("--by", choices=("scope", "doc"), default="doc", help="group within owner doc and context scope, or owner doc")
    sample.add_argument("--max-items", type=int, default=8)
    sample.add_argument("--threshold", type=float, default=0.9)
    sample.add_argument("--out", type=Path, required=True)
    lookup = commands.add_parser("lookup", help="print plan units or acceptance units by id, or units whose text matches a pattern")
    lookup.add_argument("ids", nargs="*")
    lookup.add_argument("--search", default=None, help="regular expression over each unit's text")
    lookup.add_argument("--doc", default=None, help="limit the search to one owner doc")
    lookup.add_argument("--limit", type=int, default=40)
    args = parser.parse_args(argv)
    if getattr(args, "worknodes", None):
        args.worknodes, trouble = worknode_files(args.worknodes)
        if trouble:
            print(f"{args.command} refused: {trouble}", file=sys.stderr)
            return 2
    if args.command == "check" and args.list_checks:
        print(list_checks())
        return 0
    if args.command == "check" and (not args.paths or args.schema is None):
        check.error("check needs WorkNode paths and --schema, unless --list-checks is given")
    if args.command == "check" and (args.for_gate or args.for_dispatch) and args.t3_tags is None:
        check.error("--for-gate and --for-dispatch need --t3-tags (pm-build-coord's map/out/t3-tags.json)")
    if args.command == "check" and (args.for_gate or args.for_dispatch) and args.t3_refs_root is None:
        check.error("--for-gate and --for-dispatch need --t3-refs-root (pm-build-coord's folder holding t3refs/<AREA>/)")
    if args.command == "check" and args.for_gate and args.base_root is None:
        check.error("--for-gate needs --base-root (the set's base checkout), so the parent-module check runs")
    if args.command == "setup":
        try:
            problems, receipt = setup_checkout(args.base_root, args.paths)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"setup failed: {type(error).__name__}: {error}", file=sys.stderr)
            return 1
        for problem in problems:
            print(problem)
        if problems:
            print(f"{len(problems)} problems; nothing written")
            return 2
        print(f"setup receipt: {json.dumps(receipt, ensure_ascii=False)}")
        print(f"{len(receipt['written'])} files written")
        return 0
    if args.command == "recompile":
        try:
            originals = {path: json.loads(path.read_text(encoding="utf-8")) for path in args.paths}
            documents, receipt = recompile(args.paths, WorkGraph(args.workgraph) if args.workgraph else None,
                                           args.worknodes, args.clock_seam, args.clock_seam_worknode,
                                           index=PlanIndex(args.root, args.decisions),
                                           tags=T3Tags(args.t3_tags) if args.t3_tags else None,
                                           refs=T3Refs(args.t3_refs_root) if args.t3_tags else None,
                                           catalogue=ScreenCatalogue(args.screen_catalogue) if args.screen_catalogue else None)
            bind_folder = args.bind or (args.workgraph[0].parent / "bind" if args.workgraph else None)
            planned_links = refresh_links(originals, documents, bind_folder)
        except (RecompileRefused, LinkRefused, ValueError, OSError) as error:
            print(f"recompile refused: {error}; no file changed")
            return 2
        for path, document in documents.items():
            path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        link_lines = []
        for path, (kind, detail) in planned_links.items():
            worknode_id = documents[path]["worknode_id"]
            if kind == "write":
                target, made = write_link(lineage_folders(bind_folder)[0], worknode_id,
                                          originals[path], documents[path], "refresh")
                link_lines.append(f"{worknode_id}: refresh link {'written' if made else 'matched'}: {target}")
                detail = str(target)
            else:
                link_lines.append(f"{worknode_id}: no refresh link: {detail}")
            for entry in receipt["files"]:
                if entry["worknode_id"] == worknode_id:
                    entry["link"] = {"kind": "refresh", "path": detail} if kind == "write" else {"none": detail}
        for entry in receipt["files"]:
            entry["sha256_after"] = sha256_file(Path(entry["path"]))
        target = args.receipt or args.paths[0].parent / "recompile-receipt.json"
        target.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for entry in receipt["files"]:
            print(f"{entry['worknode_id']}: {'; '.join(entry['changes']) or 'unchanged'}")
        for line in link_lines:
            print(line)
        for line in t3_waiting_lines({"t3_waiting": receipt["t3_waiting"], "t3_waiting_fails": False}):
            print(line)
        print(f"recompile receipt: {target}")
        return 0
    if args.command == "unblock" and args.adoption:
        if not args.workgraph:
            unblock_command.error("unblock needs --workgraph: the unblock/ folder beside it holds the links")
        target = args.receipt or args.paths[0].parent / "unblock-receipt.json"
        try:
            changed, receipt = adoption_unblock(args.paths, PlanIndex(args.root, args.decisions), args.adoption,
                                                WorkGraph(args.workgraph), args.handed_off,
                                                from_generation_pairs(args.from_generation), args.gate, args.bind)
            for path in changed:
                path.parent.mkdir(parents=True, exist_ok=True)
            write_together(changed)
        except (UnblockRefused, ValueError, OSError, KeyError) as error:
            print(f"unblock refused: {error}; no file changed")
            return 2
        target.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        if receipt["exit"] == 3:
            print(f"{args.adoption} is still adoption-gated at plans head {receipt['plans_head']}: "
                  + ", ".join(entry["worknode_id"] for entry in receipt["files"])
                  + " stay blocked on producer adoption; no file changed (exit 3)")
        for entry in receipt["files"] if receipt["exit"] == 0 else []:
            if entry["outcome"] == "already_written":
                print(f"{entry['worknode_id']}: already written by this intent (link {entry['link']}); left alone")
                continue
            print(f"{entry['worknode_id']}: {ADOPTION_BLOCKER}{args.adoption} removed, F-{args.adoption}-adoption-gate "
                  f"resolved at plans head {receipt['plans_head']}"
                  + (f"; status {' -> '.join(map(str, entry['status_change']['status']))}, request status "
                     f"{' -> '.join(map(str, entry['status_change']['request_status']))}" if entry["status_change"]
                     else f"; blockers left: {', '.join(entry['blocker_refs'])}") + f"; link {entry['link']}")
        print(f"unblock receipt: {target}")
        return receipt["exit"]
    if args.command == "unblock":
        if not args.workgraph:
            unblock_command.error("unblock needs --workgraph: the split groups, and the bind/ and unblock/ folders beside it")
        try:
            documents, changed, receipt = unblock(args.paths, PlanIndex(args.root, args.decisions), args.gate,
                                                  args.evidence, WorkGraph(args.workgraph), args.worknodes,
                                                  args.handed_off, from_generation_pairs(args.from_generation),
                                                  args.bind)
            for target in changed:
                target.parent.mkdir(parents=True, exist_ok=True)
            write_together(changed)
        except (UnblockRefused, ValueError, OSError, KeyError) as error:
            print(f"unblock refused: {error}; no file changed")
            refusal = {"command": "unblock", "compiler_version": COMPILER_VERSION, "exit": 2, "refused": str(error),
                       "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "paths": [str(path) for path in args.paths], "handed_off": args.handed_off,
                       "from_generation": list(args.from_generation)}
            target = args.receipt or args.paths[0].parent / "unblock-receipt.json"
            try:
                target.write_text(json.dumps(refusal, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
                print(f"unblock receipt: {target}")
            except OSError:
                pass
            return 2
        for entry in receipt["files"]:
            entry["sha256_after"] = sha256_file(Path(entry["path"]))
        target = args.receipt or args.paths[0].parent / "unblock-receipt.json"
        target.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for entry in receipt["files"]:
            if entry["already_written"]:
                print(f"{entry['worknode_id']}: already written by this intent (link {entry['already_written']}); left alone")
                continue
            done = ", ".join(item["deferral_item_id"] for item in entry["removed"]) or "nothing removed"
            waits = "; ".join(f"{item['deferral_item_id']} waits: {', '.join(item['missing'])}"
                              for item in entry["still_waiting"])
            print(f"{entry['worknode_id']}: {done}" + (f"; {waits}" if waits else "")
                  + (f"; status {' -> '.join(map(str, entry['status_change']['status']))}, request status "
                     f"{' -> '.join(map(str, entry['status_change']['request_status']))}" if entry["status_change"] else ""))
        if receipt["all_already_written"]:
            print("every WorkNode is already written by this intent; no file changed")
        if receipt["exit"] == 3:
            print("unblock is complete, but a deferred unit still waits: "
                  + "; ".join(f"{entry['worknode_id']} {row['plan_unit_id']}" for entry in receipt["outcomes"]
                              for row in entry["units"] if row["state"] == "waiting")
                  + " (exit 3)")
        print(f"unblock receipt: {target}")
        return receipt["exit"]
    if args.command == "bind":
        out = args.out or (args.workgraph[0].parent / "bind" if args.workgraph else None)
        if out is None:
            bind_command.error("bind needs --out or a --workgraph receipt, beside which bind/ sits")
        try:
            landed: Any = None if args.landed is None else {}
            if args.landed:
                landed_path = Path(args.landed)
                landed = json.loads(landed_path.read_text(encoding="utf-8") if landed_path.is_file() else args.landed)
            if landed is not None and not isinstance(landed, dict):
                raise ValueError("--landed is not a JSON object from WorkNode id to commit")
            problems, written = bind(args.paths, PlanIndex(args.root, args.decisions),
                                     WorkGraph(args.workgraph) if args.workgraph else None, args.worknodes, out,
                                     args.base_root, None if landed is None else {
                                         str(key): str(value) for key, value in landed.items()}, args.since)
        except (ValueError, OSError, KeyError, TypeError) as error:
            print(f"bind failed: {type(error).__name__}: {error}", file=sys.stderr)
            return 1
        for target, receipt, state in written:
            if state == "past_gate":
                print(f"{receipt['worknode_id']}: past the gate, and the gate binding receipt {target} covers its content "
                      "or a content its links lead back from; no gate receipt written: dispatch binds it (bind --landed)")
                continue
            owner_gaps = receipt.get("owner_build_gaps") or []
            test_gaps = receipt.get("test_gaps") or []
            print(f"{receipt['worknode_id']}: {receipt['verdict']}, {len(receipt['surfaces'])} surfaces, "
                  f"{len(receipt['gaps'])} gaps" + (f", {len(owner_gaps)} owner-build gaps (block_completion: "
                                                    + "; ".join(gap["missing"] for gap in owner_gaps) + ")"
                                                    if owner_gaps else "")
                  + (f", {len(test_gaps)} routed test gaps (block_completion: "
                     + "; ".join(f"{gap['surface']} case {gap['case']!r} by {gap['decision_id']}" for gap in test_gaps)
                     + ")" if test_gaps else "")
                  + f"; receipt {'written' if state == 'written' else 'matched, nothing written'}: {target}")
        for problem in problems:
            print(problem)
        print(f"{sum(state == 'written' for _, _, state in written)} binding receipts written, "
              f"{sum(state == 'matched' for _, _, state in written)} matched; {len(problems)} problems")
        return 2 if problems else 0
    if args.command == "link":
        bind_folder = args.bind or (args.workgraph[0].parent / "bind" if args.workgraph else None)
        if bind_folder is None:
            link_parser.error("link needs --bind or a --workgraph receipt, beside which bind/ and links/ sit")
        try:
            target, made = link_command(args.worknode, args.before, args.kind, lineage_folders(bind_folder)[0])
        except (LinkRefused, OSError, ValueError, KeyError) as error:
            print(f"link refused: {error}; no link written")
            return 2
        print(f"{args.kind} link {'written' if made else 'matched, nothing written'}: {target}")
        return 0
    if args.command == "plan-check":
        try:
            written = plan_check(args.paths, args.plans_root, args.receipt_dir, PlanIndex(args.plans_root, args.decisions))
        except PlanCheckRefused as refusal:
            print(f"plan-check refused: {refusal}; no receipt written")
            return 2
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"plan-check refused: {type(error).__name__}: {error}; no receipt written")
            return 2
        for target, receipt in written:
            for result in receipt["checks"]:
                verdict = "passes" if result["passed"] else f"fails: {plan_text_failure(result)}"
                print(f"{receipt['worknode_id']}: {result['owner']} {result['check_id']} ({result['loop_kind']}) {verdict}")
            print(f"plan-check receipt: {target}")
        failing = [receipt["worknode_id"] for _, receipt in written if not receipt["passed"]]
        print(f"{len(written)} plan-check receipts; {len(failing)} WorkNodes with a failing check")
        return 3 if failing else 0
    if args.command == "backport-check":
        try:
            pins = json.loads(args.pins.read_text(encoding="utf-8")) if args.pins else {}
            problems, report = backport_check(args.plans_root, args.specs, pins)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"backport-check failed: {type(error).__name__}: {error}", file=sys.stderr)
            return 1
        for problem in problems:
            print(problem)
        print(f"backport receipt: {json.dumps(report, ensure_ascii=False)}")
        print(f"{len(problems)} problems in {len(report)} WorkNodes")
        return 2 if problems else 0
    if args.command == "scout-diff":
        print(json.dumps(scout_diff(args.left, args.right), indent=1))
        return 0
    if args.command == "assumptions":
        print(json.dumps(assumption_index(args.paths), indent=1))
        return 0
    if args.command == "clock-scan":
        try:
            hits, absent = clock_scan(json.loads(args.worknode.read_text(encoding="utf-8")), args.checkout)
        except (OSError, ValueError, KeyError, TypeError, UnicodeDecodeError) as error:
            print(f"clock scan failed: {type(error).__name__}: {error}", file=sys.stderr)
            return 1
        for entry in absent:
            print(f"not in the checkout: {entry}")
        for hit in hits:
            print(hit)
        print(f"{len(hits)} real-clock calls outside speed checks")
        return 2 if hits else 0
    hosts = HostNames(args.host_table, args.host_field)
    index = PlanIndex(args.root, args.decisions)
    if args.command == "skeleton":
        if hosts.error:
            print(hosts.error, file=sys.stderr)
            return 1
        scope = json.loads(args.scope.read_text(encoding="utf-8"))
        tags = T3Tags(args.t3_tags) if args.t3_tags else None
        if tags is not None and tags.error:
            print(tags.error, file=sys.stderr)
            return 1
        if args.update_leftovers and not args.workgraph:
            print("skeleton --update-leftovers needs --workgraph: the old WorkGraph names the regrouped WorkNode ids",
                  file=sys.stderr)
            return 1
        try:
            held_converted = ConvertedPlans(args.converted_plans, args.root) if args.converted_plans else None
            receipt = compile_scope(index, scope, args.out,
                                    catalogue=ScreenCatalogue(args.screen_catalogue) if args.screen_catalogue else None,
                                    graph=WorkGraph(args.workgraph) if args.workgraph else None, known_paths=args.worknodes,
                                    update_paths=args.update_leftovers, hosts=hosts,
                                    skip_registers_in=args.skip_registers_in, t3_tags=tags, t3_refs_root=args.t3_refs_root,
                                    link_folder=lineage_folders(args.bind or (args.workgraph[0].parent / "bind"
                                                                              if args.workgraph else None))[0]
                                    if args.bind or args.workgraph else None, converted=held_converted)
        except (ScopeRefused, ConvertedRefused) as error:
            print(f"skeleton refused: {error}", file=sys.stderr)
            return 2
        print(receipt["summary"])
        for entry in receipt.get("leftover_links") or []:
            print(f"{entry['worknode_id']}: leftovers link {'written' if entry.get('written') else 'matched'}: "
                  f"{entry['link']}" if entry["link"] else f"{entry['worknode_id']}: no leftovers link: {entry['why']}")
        for line in (uncovered_lines(receipt) + dangling_lines(receipt) + converted_refused_lines(receipt)
                     + t3_waiting_lines(receipt) + t3_refused_lines(receipt)):
            print(line)
        if receipt["status"] == "fail":
            print(f"compile receipt {args.out / 'compile-receipt.json'} says fail; its outputs are written", file=sys.stderr)
            return 2
        return 0
    if args.command == "check":
        notes: list[str] = []
        receipt: dict[str, Any] = {}
        problems = check_worknodes(index, args.paths, args.schema, args.filled, args.max_items, notes, bind_folder=args.bind,
                                   graph=WorkGraph(args.workgraph) if args.workgraph else None,
                                   for_dispatch=args.for_dispatch, hosts=hosts, skip_registers_in=args.skip_registers_in,
                                   base_root=args.base_root, decision_store=args.decision_store, for_gate=args.for_gate,
                                   t3_tags=T3Tags(args.t3_tags) if args.t3_tags else None,
                                   prerequisite_paths=args.worknodes, receipt=receipt,
                                   t3_refs=T3Refs(args.t3_refs_root) if args.t3_refs_root else None,
                                   catalogue=ScreenCatalogue(args.screen_catalogue) if args.screen_catalogue else None)
        for note in notes:
            print(f"note: {note}")
        for problem in problems:
            print(problem)
        label = "dispatch" if args.for_dispatch else "gate" if args.for_gate else "check"
        print(f"{label} receipt: {json.dumps(receipt, ensure_ascii=False)}")
        print(f"registers_in {'skipped (--skip-registers-in on)' if args.skip_registers_in else 'counted (--skip-registers-in off)'}")
        print(f"{len(notes)} notes")
        print(f"{len(problems)} problems in {len(args.paths)} WorkNodes")
        return 2 if problems else 0
    if args.command == "count":
        limits = {"max_units": args.max_units, "min_units": args.min_units, "max_chars": args.max_chars,
                  "hard_chars": args.hard_chars, "max_items": args.max_items}
        print(json.dumps(count_worknodes(index, args.by, limits, args.threshold, args.doc), indent=1))
        return 0
    if args.command == "lookup":
        print(lookup_text(index, args.ids, args.search, args.doc, args.limit))
        return 0
    if args.command == "sample":
        limits = {"max_units": 30, "min_units": 5, "max_chars": 60000, "hard_chars": 120000, "max_items": args.max_items}
        drawn, scope = draw_sample(index, args.size, args.seed, args.map, args.by, limits, args.threshold)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "sample.json").write_text(json.dumps(drawn, indent=1) + "\n", encoding="utf-8")
        (args.out / "scope.json").write_text(json.dumps(scope, indent=1) + "\n", encoding="utf-8")
        print(f"{len(drawn['units'])} units drawn into {len(drawn['worknode_groups'])} WorkNode groups "
              f"({sum(group['pieces'] for group in drawn['worknode_groups'])} WorkNodes)")
        return 0
    if args.command == "brief":
        worknode = json.loads(args.worknode.read_text(encoding="utf-8"))
        context_path = args.worknode.with_name(f"{worknode['worknode_id']}.context.md")
        source_context = context_path.read_bytes() if args.converted_plans and context_path.exists() else None
        context_text = joined_packet(context_path.parent, (
            converted_normalize_newlines(source_context.decode("utf-8")) if source_context is not None
            else context_path.read_text(encoding="utf-8") if context_path.exists() else ""))
        catalogue = ScreenCatalogue(args.screen_catalogue) if args.screen_catalogue else None
        refusals: list[str] = []
        read: dict[str, Any] = {}
        bound: dict[str, Any] = {}
        landed: list[tuple[Path, dict[str, Any]]] = []
        skip: dict[str, str] = {}
        held_converted: ConvertedPlans | None = None
        held_stats: ConvertedStats | None = None
        if args.converted_plans is not None:
            try:
                held_converted = ConvertedPlans(args.converted_plans, args.root)
                bound["converted_plans"] = held_converted.receipt()
            except ConvertedRefused as error:
                refusals.append(str(error))
        if args.checks_attempt is not None and args.bind_receipt is None:
            refusals.append("--checks-attempt needs --bind-receipt: the current dispatch binding receipt, which marks "
                            "each deferred check ready or waiting")
        if args.landed_attempt and args.checks_attempt is None:
            refusals.append("--landed-attempt names the brief receipts of landed checks attempts, whose checks a checks "
                            "attempt's brief leaves out; it needs --checks-attempt")
        base_commit: str | None = None
        if args.bind_receipt is not None and args.base_root is None:
            refusals.append("--bind-receipt needs --base-root: the attempt's exact base checkout, whose HEAD the current "
                            "dispatch receipt must name")
        elif args.bind_receipt is not None:
            base_commit = BaseView(args.base_root).commit()
            if base_commit is None:
                refusals.append(f"--base-root {args.base_root} has no git HEAD, so the attempt's exact base cannot be named")
        for flag, path in (("--bind-receipt", args.bind_receipt), ("--checks-attempt", args.checks_attempt)):
            if path is None:
                continue
            receipt, trouble = given_receipt(path, worknode, flag, base_commit if flag == "--bind-receipt" else None)
            refusals += trouble
            if receipt is not None:
                read[flag] = receipt
                bound[flag.removeprefix("--").replace("-", "_")] = {"path": str(path), "sha256": sha256_file(path)}
        if args.landed_attempt and args.bind_receipt is not None:
            folder = args.bind_receipt.parent.parent
            lineage = content_lineage(lineage_folders(folder), worknode["worknode_id"], content_sha256(worknode),
                                      worknode.get("generation", 0), folder)
            for path in args.landed_attempt:
                receipt, trouble = landed_attempt(path, worknode, lineage)
                refusals += trouble
                if receipt is not None and not trouble:
                    landed.append((path, receipt))
            bound["landed_attempts"] = [{"path": str(path), "sha256": sha256_file(path) if path.is_file() else None}
                                        for path in args.landed_attempt]
        if not refusals and args.checks_attempt is not None:
            skip = credited_checks(read["--bind-receipt"], landed)
            left = deferred_ids(read["--bind-receipt"], "waiting")
            due = attempt_due(read["--checks-attempt"], read["--bind-receipt"], skip)
            reasons = {str(row.get("check_id")): row.get("reason") for row in
                       read["--bind-receipt"].get("deferred_checks") or [] if isinstance(row, dict)}
            if not due and skip:
                refusals.append("nothing is pending: every ready deferred check and recheck is "
                                + "; ".join(f"{check_id} {why}" for check_id, why in sorted(skip.items()))
                                + "; a landed attempt's checks are never rendered again"
                                + ("; still waiting for a later checks attempt: " + "; ".join(
                                    f"{check_id} ({reasons.get(check_id)})" for check_id in left) if left else ""))
            elif not due and left:
                refusals.append(f"--bind-receipt {args.bind_receipt} still lists every deferred check as waiting, none "
                                "ready: " + "; ".join(f"{check_id} ({reasons.get(check_id)})" for check_id in left)
                                + "; a checks attempt covers the deferred checks ready at its dispatch bind, each with "
                                "every WorkNode in its waiting_on landed, and the rest stay deferred for a later one")
            elif not due:
                refusals.append(f"--checks-attempt {args.checks_attempt} lists no deferred check and --bind-receipt "
                                f"{args.bind_receipt} lists no recheck, so no checks attempt is due")
        if not refusals and args.checks_attempt is None and args.bind_receipt is not None and read[
                "--bind-receipt"].get("not_runnable"):
            refusals.append(f"--bind-receipt {args.bind_receipt} records {worknode['worknode_id']} not runnable at its pin: "
                            + not_runnable_text(read["--bind-receipt"]["not_runnable"])
                            + "; it is never built against missing inputs")
        if not refusals and held_converted is not None and args.checks_attempt is None:
            group = (worknode.get("context") or {}).get("source_unit_ids") or worknode["request"][
                "source_plan_unit_ids"]
            held_problems = [problem for unit_id in group
                             for problem in [held_converted.unit_problem(index, unit_id)] if problem]
            if held_problems:
                refusals.extend(held_problems)
            else:
                held_stats = ConvertedStats()
                try:
                    context_text = render_saved_converted_context(index, worknode, context_text, held_converted, held_stats)
                    bound["converted"] = held_stats.receipt(len(brief_context(context_text, worknode)))
                except ConvertedRefused as error:
                    refusals.append(str(error))
        if not refusals and args.checks_attempt is not None:
            text, refusals = render_checks_attempt(worknode, read["--checks-attempt"], read["--bind-receipt"],
                                                   args.fleet_build, args.worknode.parent, index.root, skip)
            bound["checks_attempt"].update(
                credits=[{"check_id": check_id, "inputs": check_inputs(read["--bind-receipt"], check_id)}
                         for check_id in attempt_due(read["--checks-attempt"], read["--bind-receipt"], skip)
                         if check_id in check_owners(worknode)],
                not_written_again=[{"check_id": check_id, "why": why} for check_id, why in sorted(skip.items())])
        elif not refusals and args.bind_receipt is not None:
            deferred = {str(entry.get("check_id")): entry for entry in read["--bind-receipt"].get("deferred_checks") or []
                        if isinstance(entry, dict) and entry.get("state", "waiting") == "waiting"}
            deferred.update({str(entry.get("check_id")): dict(entry, omitted=True)
                             for entry in read["--bind-receipt"].get("omitted_checks") or [] if isinstance(entry, dict)})
            text = render_brief(index, worknode, context_text, args.worknode.parent, args.fleet_build, catalogue,
                                deferred, read["--bind-receipt"].get("rebuild_of"))
        elif not refusals:
            text = render_brief(index, worknode, context_text, args.worknode.parent, args.fleet_build, catalogue)
        if refusals:
            for refusal in refusals:
                print(f"brief refused: {refusal}")
            print("nothing written")
            return 2
        if args.out is None:
            print(text)
            print(f"words: {len(text.split())}", file=sys.stderr)
            return 0
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
        rendered_context = (brief_context(context_text, worknode) if held_stats is not None else ""
                            if held_converted is not None else None)
        receipt = brief_receipt(worknode, args.out, text, context_path, bound, rendered_context, source_context)
        receipt_path = args.out.with_name(f"{args.out.stem}.receipt.json")
        receipt_path.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"brief {args.out}: {receipt['brief']['words']} words, {receipt['brief']['bytes']} bytes; context "
              f"{receipt['context']['bytes']} bytes; receipt {receipt_path}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
