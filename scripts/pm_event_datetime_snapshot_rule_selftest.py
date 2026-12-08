"""Standing cases for the migration-snapshot rule in pm_event_datetime_inventory.

Each case builds a miniature tree and drives inv.scan() or inv.check_inventory()
itself. A mentioning line of a plan-migration snapshot run is adjudicated only
when Plans/.plan_migration/current_run.json names its run. It is a fresh copy
when it is a row of its run's own span_map.jsonl for an owner-document span
whose exact bytes the working-tree owner still carries and whose mentioning code
containers the scan has itself covered there. Otherwise, when only the owner's
bytes differ, it is a history copy if those bytes are the owner's bytes in the
commit that last changed the run's span_map.jsonl and that file is unchanged
since. Every other line refuses with a named code; a line that declares either
field surfaces as its own unclassified schema node; and an exclusion that cites
or pins a run path refuses before the scan even starts.

A refusal is reported as (error, fresh_check). fresh_check names the fresh
check's own refusal when the history check ran after it, as it does for the
three original refusal cases about owner bytes: their trees have no git
repository, so the history check refuses them as unverifiable.

CASES maps each case name to its function, in order; run_case() runs one case
and removes its trees. pm_event_datetime_selfcheck registers every case as the
check datetime_unit_snapshot_<name>, the witness the committed mutation set
(pm_event_datetime_mutations.json) names for the snapshot rule's mutation points.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pm_event_datetime_inventory as inv

RUN = "pds-990101-selftest-snapshot"
PRED = "pds-990100-selftest-predecessor"
REASON = ("Existing instance, report, lineage or governance data; "
          "no schema declaration was found in this exact content.")
MARKER = "observed_at_utc is recorded by the owner"
FENCE = '{"note": "observed_at_utc is set by the producer"}'
DECLARING = '{"properties": {"observed_at_utc": {"type": "string"}}}'
CASES = {}
_ROOTS = []


def standing(name):
    def register(function):
        if name in CASES:
            raise ValueError("duplicate snapshot rule case: " + name)
        CASES[name] = function
        return function
    return register


def run_case(name):
    """One case's record; every tree it made is removed, whatever happens."""
    try:
        return CASES[name]()
    finally:
        while _ROOTS:
            shutil.rmtree(_ROOTS.pop(), ignore_errors=True)


def new_root():
    root = Path(tempfile.mkdtemp(prefix="pm-dt-snapshot-selftest."))
    _ROOTS.append(root)
    (root / "Plans").mkdir()
    (root / "scripts").mkdir()
    return root


def owner_doc(fence_body, heading="## Records"):
    return ("# Owner\n\n" + heading + "\n\n```json\n" + fence_body + "\n```\n").encode()


def span_row(run, doc, source_path="Plans/Owner.md", span_sha256=None, byte_end=None, marker=MARKER,
             byte_start=None):
    start = doc.index(b"## Records") if byte_start is None else byte_start
    end = len(doc) if byte_end is None else byte_end
    return {"schema_id": "pm.plan_migration.span.v1", "run_id": run, "span_id": "Owner-S0002",
            "source_path": source_path, "byte_start": start, "byte_end": end,
            "sha256": span_sha256 or hashlib.sha256(doc[start:end]).hexdigest(),
            "preservation_markers": {"owner_consumer": [marker]}}


def write_run(root, run, rows):
    run_dir = root / "Plans" / ".plan_migration" / run
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "span_map.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))


def write_pointer(root, run_id, supersedes=()):
    pointer = {"schema_id": "pm.plan_migration.current_run_pointer.v1", "run_id": run_id,
               "supersedes_run_ids": list(supersedes)}
    (root / "Plans" / ".plan_migration" / "current_run.json").write_text(json.dumps(pointer, indent=2) + "\n")


def build_tree(fence_body, span_sha256=None, source_path="Plans/Owner.md", byte_end=None, listed=True,
               byte_start=None):
    """One owner document with a mentioning fence, and one run with a span row."""
    root = new_root()
    doc = owner_doc(fence_body)
    (root / "Plans" / "Owner.md").write_bytes(doc)
    row = span_row(RUN, doc, source_path, span_sha256, byte_end, byte_start=byte_start)
    write_run(root, RUN, [row])
    if listed:
        write_pointer(root, RUN)
    return root, doc, row


def write_exclusions(root, rows):
    (root / "scripts" / "pm_event_datetime_exclusions.json").write_text(json.dumps(rows, indent=2) + "\n")


def fence_exclusion(root, doc):
    """A committed exclusion pinning the owner fence, derived through the tool's own blocks."""
    text = inv.decode_text(doc)
    origin, body = next((o, b) for o, b in inv._markdown_blocks(text)
                        if inv.mentions_field(b))
    return {"path": "Plans/Owner.md", "origin": origin,
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
            "reason": REASON, "citation": "Plans/Owner.md"}


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "-C", str(root), "-c", "user.name=snapshot-selftest",
                    "-c", "user.email=snapshot-selftest@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "core.hooksPath=/dev/null", "-c", "init.defaultBranch=main", *args],
                   env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def commit(root, message, paths=("Plans", "scripts")):
    if not (root / ".git").exists():
        git(root, "init", "-q")
    git(root, "add", "--", *paths)
    git(root, "commit", "-q", "-m", message)


def snapshot_errors(root):
    rows, errors = inv.scan(root)
    return [e for e in errors if ".plan_migration/" in str(e.get("path", ""))], errors


def snapshot_result(root):
    """(snapshot refusals as sorted (error, fresh_check) pairs, every error, per-run counts)."""
    report = {}
    rows, errors = inv.scan(root, report)
    refusals = sorted((e.get("error"), e.get("fresh_check")) for e in errors
                      if ".plan_migration/" in str(e.get("path", "")))
    return refusals, errors, report.get("snapshot_copies", {})


def tally(fresh=0, history=0, refused=0):
    return {"fresh": fresh, "history": history, "refused": refused}


def case(name, expected, observed, ok):
    return {"case": name, "expected": expected, "observed": observed, "ok": ok}


def refusal_case(name, root, expected, counts):
    """A case expecting exactly these snapshot refusals and exactly these per-run counts."""
    refusals, _, copies = snapshot_result(root)
    expected = sorted(expected)
    observed = {"refusals": refusals, "snapshot_copies": copies}
    return case(name, {"refusals": expected, "snapshot_copies": counts}, observed,
                refusals == expected and copies == counts)


def acceptance_case(name, root, counts):
    """A case expecting no snapshot refusal, no owner failure and exactly these per-run counts."""
    refusals, errors, copies = snapshot_result(root)
    owner = [e for e in errors if e.get("path") == "Plans/Owner.md"]
    observed = {"refusals": refusals, "owner_failures": owner, "snapshot_copies": copies}
    return case(name, {"refusals": [], "owner_failures": [], "snapshot_copies": counts}, observed,
                not refusals and not owner and copies == counts)


def exclusion_refusal_case(name, root, code):
    """A case expecting the scan to stop before scanning, on exactly this exclusion refusal."""
    rows, errors = inv.scan(root)
    observed = errors[:1]
    return case(name, code, observed, len(errors) == 1 and errors[0].get("error") == "scan_exclusions_invalid"
                and str(errors[0].get("detail", "")).startswith(code + ":"))


def history_tree(fence_body=FENCE, extra_rows=lambda row: []):
    """A run made from the owner, committed, then the owner's span edited in a later commit.

    The heading edit keeps every line in place, so the fence's origin and pin are unchanged.
    """
    root, doc, row = build_tree(fence_body)
    write_run(root, RUN, [row, *extra_rows(row)])
    write_exclusions(root, [fence_exclusion(root, doc)])
    commit(root, "owner and its run")
    edited = owner_doc(fence_body, heading="## Records, revised")
    (root / "Plans" / "Owner.md").write_bytes(edited)
    commit(root, "edit the owner span")
    return root, doc, edited, row


def predecessor_tree(pred_row=None, edit_span_map=False):
    """A predecessor run made from owner v1, then owner v2 and a current run made from it."""
    root = new_root()
    v1 = owner_doc(FENCE)
    (root / "Plans" / "Owner.md").write_bytes(v1)
    write_run(root, PRED, [pred_row or span_row(PRED, v1)])
    write_pointer(root, PRED)
    write_exclusions(root, [fence_exclusion(root, v1)])
    commit(root, "owner v1 and its run")
    v2 = owner_doc(FENCE, heading="## Records, revised")
    (root / "Plans" / "Owner.md").write_bytes(v2)
    write_run(root, RUN, [span_row(RUN, v2)])
    write_pointer(root, RUN, [PRED])
    commit(root, "owner v2 and the current run")
    if edit_span_map:
        # Still faithful to v1's bytes: only the edit itself can refuse it.
        write_run(root, PRED, [span_row(PRED, v1, marker=MARKER + ", edited later")])
    return root


# ---- The original cases (574a6a14ac) ----

@standing("accept_span_over_excluded_owner_fence")
def _accept_excluded_fence():
    # The span runs to the owner's last byte.
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc)])
    return acceptance_case("accept_span_over_excluded_owner_fence", root, {RUN: tally(fresh=1)})


@standing("accept_span_over_classified_owner_fence")
def _accept_classified_fence():
    root, doc, _ = build_tree(DECLARING)
    write_exclusions(root, [])
    return acceptance_case("accept_span_over_classified_owner_fence", root, {RUN: tally(fresh=1)})


@standing("refuse_uncovered_owner_span")
def _refuse_uncovered():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [])
    return refusal_case("refuse_uncovered_owner_span", root,
                        [("snapshot_owner_span_uncovered", None)], {RUN: tally(refused=1)})


@standing("refuse_unmapped_snapshot_line")
def _refuse_unmapped():
    # Two snapshot lines, the refused one first (batch_report.jsonl sorts before span_map.jsonl).
    root, doc, _ = build_tree(FENCE)
    (root / "Plans" / ".plan_migration" / RUN / "batch_report.jsonl").write_text(
        '{"note": "observed_at_utc appears here too"}\n')
    write_exclusions(root, [fence_exclusion(root, doc)])
    return refusal_case("refuse_unmapped_snapshot_line", root,
                        [("snapshot_line_unmapped", None)], {RUN: tally(fresh=1, refused=1)})


@standing("refuse_changed_owner_text")
def _refuse_changed_text():
    root, doc, _ = build_tree(FENCE, span_sha256=hashlib.sha256(b"different bytes").hexdigest())
    write_exclusions(root, [fence_exclusion(root, doc)])
    return refusal_case("refuse_changed_owner_text", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_text_changed")], {RUN: tally(refused=1)})


@standing("refuse_missing_owner_file")
def _refuse_missing_owner():
    root, doc, _ = build_tree(FENCE, source_path="Plans/Absent.md")
    write_exclusions(root, [])
    return refusal_case("refuse_missing_owner_file", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_range_missing")], {RUN: tally(refused=1)})


@standing("refuse_owner_range_past_eof")
def _refuse_past_eof():
    root, doc, _ = build_tree(FENCE, byte_end=10 ** 9)
    write_exclusions(root, [])
    return refusal_case("refuse_owner_range_past_eof", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_range_missing")], {RUN: tally(refused=1)})


@standing("refuse_ephemeral_exclusion_citation")
def _refuse_ephemeral_citation():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [dict(fence_exclusion(root, doc),
                                 citation=f"Plans/.plan_migration/{RUN}/span_map.jsonl#jsonl:1")])
    return exclusion_refusal_case("refuse_ephemeral_exclusion_citation", root, "exclusion_purpose_citation_ephemeral")


# ---- Review fixes (147057a528) ----

@standing("refuse_span_row_outside_span_map")
def _refuse_row_outside_span_map():
    root, doc, row = build_tree(FENCE)
    (root / "Plans" / ".plan_migration" / RUN / "coverage_map.jsonl").write_text(json.dumps(row) + "\n")
    write_exclusions(root, [fence_exclusion(root, doc)])
    snap, _ = snapshot_errors(root)
    observed = sorted({(e.get("path").rsplit("/", 1)[1], e.get("error")) for e in snap})
    return case("refuse_span_row_outside_span_map", [["coverage_map.jsonl", "snapshot_line_unmapped"]],
                observed, observed == [("coverage_map.jsonl", "snapshot_line_unmapped")])


@standing("refuse_noncanonical_owner_path")
def _refuse_noncanonical_owner():
    root, doc, _ = build_tree(FENCE, source_path="Plans/./Owner.md")
    write_exclusions(root, [])
    return refusal_case("refuse_noncanonical_owner_path", root,
                        [("snapshot_line_unmapped", None)], {RUN: tally(refused=1)})


@standing("refuse_unreadable_uncovered_owner_container")
def _refuse_unreadable_owner_container():
    root, doc, _ = build_tree("observed_at_utc: set by the producer")
    write_exclusions(root, [])
    return refusal_case("refuse_unreadable_uncovered_owner_container", root,
                        [("snapshot_owner_span_uncovered", None)], {RUN: tally(refused=1)})


@standing("refuse_exclusion_on_snapshot_path")
def _refuse_exclusion_on_snapshot_path():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc),
                            {"path": f"Plans/.plan_migration/{RUN}/span_map.jsonl", "origin": "jsonl:1",
                             "sha256": "0" * 64, "reason": REASON, "citation": "Plans/Owner.md"}])
    return exclusion_refusal_case("refuse_exclusion_on_snapshot_path", root, "exclusion_path_ephemeral")


# ---- The history rule (d5209a2a26) ----

@standing("accept_history_stale_current_run")
def _accept_history_stale_current():
    # The span runs to the last byte of the owner as committed.
    root, _, _, _ = history_tree()
    return acceptance_case("accept_history_stale_current_run", root, {RUN: tally(history=1)})


@standing("accept_history_retained_predecessor")
def _accept_history_predecessor():
    return acceptance_case("accept_history_retained_predecessor", predecessor_tree(),
                           {PRED: tally(history=1), RUN: tally(fresh=1)})


@standing("refuse_unlisted_run")
def _refuse_unlisted():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc)])
    write_pointer(root, "pds-990101-another-run")
    commit(root, "a run outside the published lineage")
    return refusal_case("refuse_unlisted_run", root, [("snapshot_run_unlisted", None)], {RUN: tally(refused=1)})


@standing("refuse_history_text_changed")
def _refuse_history_text():
    bad = span_row(PRED, owner_doc(FENCE), span_sha256=hashlib.sha256(b"bytes the owner never held").hexdigest())
    return refusal_case("refuse_history_text_changed", predecessor_tree(pred_row=bad),
                        [("snapshot_history_text_changed", "snapshot_owner_text_changed")],
                        {PRED: tally(refused=1), RUN: tally(fresh=1)})


@standing("refuse_history_span_map_edited")
def _refuse_history_span_map_edited():
    return refusal_case("refuse_history_span_map_edited", predecessor_tree(edit_span_map=True),
                        [("snapshot_history_span_map_edited", "snapshot_owner_text_changed")],
                        {PRED: tally(refused=1), RUN: tally(fresh=1)})


@standing("refuse_history_no_git_repository")
def _refuse_history_no_git():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc)])
    (root / "Plans" / "Owner.md").write_bytes(owner_doc(FENCE, heading="## Records, revised"))
    return refusal_case("refuse_history_no_git_repository", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_text_changed")], {RUN: tally(refused=1)})


@standing("refuse_history_uncommitted_run")
def _refuse_history_uncommitted():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc)])
    commit(root, "the owner without its run", paths=("Plans/Owner.md", "scripts"))
    (root / "Plans" / "Owner.md").write_bytes(owner_doc(FENCE, heading="## Records, revised"))
    return refusal_case("refuse_history_uncommitted_run", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_text_changed")], {RUN: tally(refused=1)})


@standing("refuse_history_owner_blob_missing")
def _refuse_history_owner_blob_missing():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [fence_exclusion(root, doc)])
    commit(root, "the run without its owner", paths=("Plans/.plan_migration", "scripts"))
    (root / "Plans" / "Owner.md").write_bytes(owner_doc(FENCE, heading="## Records, revised"))
    return refusal_case("refuse_history_owner_blob_missing", root,
                        [("snapshot_history_unverifiable", "snapshot_owner_text_changed")], {RUN: tally(refused=1)})


@standing("refuse_fresh_uncovered_with_history_available")
def _refuse_fresh_uncovered_with_history():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [])
    commit(root, "a committed run over an uncovered owner span")
    return refusal_case("refuse_fresh_uncovered_with_history_available", root,
                        [("snapshot_owner_span_uncovered", None)], {RUN: tally(refused=1)})


@standing("declaring_snapshot_line_is_unclassified_node")
def _declaration():
    """A declaring line of a listed, history-faithful span map is an unclassified schema node.

    check_inventory runs over an inventory with no nodes; its schema validation is bypassed here
    because the inventory schema needs at least one reviewed node, and nothing else is changed.
    """
    root, doc, edited, row = history_tree(extra_rows=lambda row: [dict(
        row, span_id="Owner-S0003", schema={"properties": {"observed_at_utc": {"type": "string"}}})])
    (root / inv.INVENTORY).write_text(json.dumps({"nodes": []}) + "\n")
    validate = inv.validate_inventory
    inv.validate_inventory = lambda inventory, root=inv.ROOT: []
    try:
        result = inv.check_inventory(root)
    finally:
        inv.validate_inventory = validate
    span_map = inv.snapshot_span_map(RUN)
    nodes = [(f["node"]["path"], f["node"]["origin"], f["node"]["pointer"], f["node"]["fields"])
             for f in result["failures"] if f.get("error") == "unclassified_schema_node"]
    others = [f for f in result["failures"] if f.get("error") != "unclassified_schema_node"]
    expected = {"unclassified_nodes": [[span_map, "jsonl:2", "/schema", ["observed_at_utc"]]],
                "other_failures": [], "snapshot_copies": {RUN: tally(history=1)}}
    observed = {"unclassified_nodes": [list(n) for n in nodes], "other_failures": others,
                "snapshot_copies": result.get("snapshot_copies")}
    return case("declaring_snapshot_line_is_unclassified_node", expected, observed,
                result["status"] == "fail" and observed == expected)


# ---- Boundaries the mutation set names (each is the witness of one generated point) ----

@standing("accept_span_at_byte_zero")
def _accept_span_at_byte_zero():
    root, doc, _ = build_tree(FENCE, byte_start=0)
    write_exclusions(root, [fence_exclusion(root, doc)])
    return acceptance_case("accept_span_at_byte_zero", root, {RUN: tally(fresh=1)})


@standing("refuse_empty_span")
def _refuse_empty_span():
    # byte_start == byte_end; the recorded sha256 is that of the empty slice, so only (a) refuses it.
    root, doc, _ = build_tree(FENCE, byte_end=FENCE_SPAN_START, span_sha256=hashlib.sha256(b"").hexdigest())
    write_exclusions(root, [fence_exclusion(root, doc)])
    return refusal_case("refuse_empty_span", root, [("snapshot_line_unmapped", None)], {RUN: tally(refused=1)})


@standing("refuse_span_ending_on_uncovered_fence_line")
def _refuse_span_ending_on_fence_line():
    # The span ends inside the line that opens the uncovered fence: its last line is the fence's first.
    doc = owner_doc(FENCE)
    root, _, _ = build_tree(FENCE, byte_end=doc.index(b"```json") + 3)
    write_exclusions(root, [])
    return refusal_case("refuse_span_ending_on_uncovered_fence_line", root,
                        [("snapshot_owner_span_uncovered", None)], {RUN: tally(refused=1)})


@standing("refuse_span_starting_on_uncovered_fence_close")
def _refuse_span_starting_on_fence_close():
    # The span starts on the line that closes the uncovered fence: its first line is the fence's last.
    doc = owner_doc(FENCE)
    root, _, _ = build_tree(FENCE, byte_start=doc.rindex(b"```"))
    write_exclusions(root, [])
    return refusal_case("refuse_span_starting_on_uncovered_fence_close", root,
                        [("snapshot_owner_span_uncovered", None)], {RUN: tally(refused=1)})


@standing("refuse_ephemeral_citation_of_migration_directory")
def _refuse_ephemeral_directory_citation():
    root, doc, _ = build_tree(FENCE)
    write_exclusions(root, [dict(fence_exclusion(root, doc), citation="Plans/.plan_migration")])
    return exclusion_refusal_case("refuse_ephemeral_citation_of_migration_directory", root,
                                  "exclusion_purpose_citation_ephemeral")


@standing("accept_history_under_git_hook_environment")
def _accept_history_under_hook_environment():
    # A calling git hook can export these; the history reader must still read the tree under --root.
    root, _, _, _ = history_tree()
    bogus = str(root / "no-such-git-dir")
    names = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR")
    saved = {name: os.environ.get(name) for name in names}
    os.environ.update({name: bogus for name in names})
    try:
        return acceptance_case("accept_history_under_git_hook_environment", root, {RUN: tally(history=1)})
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


@standing("gate_reports_inventory_and_scan_failures")
def _gate_reports_inventory_and_scan_failures():
    root = new_root()
    schema = Path(inv.__file__).with_name("pm_event_datetime_inventory.schema.json")
    (root / "scripts" / schema.name).write_bytes(schema.read_bytes())
    inventory = {"schema_id": "pm.event_datetime_inventory.v1", "authority": "observed_at_utc",
                 "reviewed_base": "selftest", "fingerprint_scope": "selftest", "nodes": []}
    (root / inv.INVENTORY).write_text(json.dumps(inventory) + "\n")
    rows = [
        {"path": inv.INVENTORY, "origin": "json", "sha256": "0" * 64,
         "reason": "Inventory evidence data", "citation": inv.INVENTORY_SCHEMA},
        {"path": "Plans/stale.txt", "origin": "file", "sha256": "0" * 64,
         "reason": "Stale example data", "citation": inv.INVENTORY_SCHEMA},
    ]
    (root / inv.EXCLUSIONS).write_text(json.dumps(rows, indent=2) + "\n")
    result = inv.check_inventory(root)
    expected = {"errors": ["inventory_schema", "stale_scan_exclusion"], "inventory_failures": 1,
                "scan_failures": 1, "node_comparison": "run"}
    observed = {"errors": [failure.get("error") for failure in result["failures"]],
                "inventory_failures": result.get("inventory_failures"),
                "scan_failures": result.get("scan_failures"),
                "node_comparison": result.get("node_comparison")}
    return case("gate_reports_inventory_and_scan_failures", expected, observed,
                result["status"] == "fail" and observed == expected)


def write_gate_inventory(root, nodes):
    inventory = {"schema_id": "pm.event_datetime_inventory.v1", "authority": "observed_at_utc",
                 "reviewed_base": "selftest", "fingerprint_scope": "selftest", "nodes": nodes}
    (root / inv.INVENTORY).write_text(json.dumps(inventory) + "\n")


def inventory_gate_tree(node=None):
    root = new_root()
    schema = Path(inv.__file__).with_name("pm_event_datetime_inventory.schema.json")
    (root / "scripts" / schema.name).write_bytes(schema.read_bytes())
    (root / "Plans" / "s.json").write_text(json.dumps(
        {"title": "selftest schema", "properties": {"observed_at_utc": {"type": "string"}}}) + "\n")
    rows = [
        {"path": inv.INVENTORY, "origin": "json", "sha256": "0" * 64,
         "reason": "Inventory evidence data", "citation": inv.INVENTORY_SCHEMA},
        {"path": "Plans/stale.txt", "origin": "file", "sha256": "0" * 64,
         "reason": "Stale example data", "citation": inv.INVENTORY_SCHEMA},
    ]
    (root / inv.EXCLUSIONS).write_text(json.dumps(rows, indent=2) + "\n")
    write_gate_inventory(root, [] if node is None else [node])
    return root


def inventory_gate_row(**overrides):
    row = {"path": "Plans/s.json", "origin": "json", "pointer": "", "resource_pointer": "",
           "resource_id": None, "fields": ["observed_at_utc"], "resource_sha256": "0" * 64,
           "node_sha256": "0" * 64, "profile": "owner_schema", "classification": "other_owner_observation",
           "owner": "Plans/s.json",
           "citation": [{"path": "Plans/s.json", "quote": "observed_at_utc is a string"}],
           "role_evidence": {"resource_title": "selftest schema", "schema_identity": None, "required": []}}
    return dict(row, **overrides)


def inventory_gate_observation(root, counts=False):
    try:
        result = inv.check_inventory(root)
    except Exception as error:
        return {"crashed": f"{type(error).__name__}: {error}"}
    errors = [failure.get("error") for failure in result["failures"]]
    observation = {"crashed": False, "status": result["status"],
                   "node_comparison": result.get("node_comparison"),
                   "errors": sorted({name for name in errors if name != "stale_scan_exclusion"}),
                   "schema_errors": errors.count("inventory_schema"),
                   "unreadable": errors.count("inventory_unreadable"),
                   "scan_errors": errors.count("stale_scan_exclusion")}
    if counts:
        observation.update({"storage_nodes": result["storage_nodes"],
                            "other_owner_nodes": result["other_owner_nodes"]})
    return observation


@standing("gate_refuses_inventory_row_without_a_classification")
def _gate_refuses_row_without_classification():
    root = inventory_gate_tree({"path": "Plans/s.json", "origin": "json",
                                "pointer": "", "resource_pointer": ""})
    expected = {"crashed": False, "status": "fail", "node_comparison": "run",
                "errors": ["inventory_node_changed", "inventory_schema"], "schema_errors": 9,
                "unreadable": 0, "scan_errors": 1}
    observed = inventory_gate_observation(root)
    return case("gate_refuses_inventory_row_without_a_classification", expected, observed,
                observed == expected)


@standing("gate_refuses_inventory_row_with_a_non_string_pointer")
def _gate_refuses_row_with_non_string_pointer():
    root = inventory_gate_tree(inventory_gate_row(pointer=[]))
    expected = {"crashed": False, "status": "fail", "node_comparison": "not_run_inventory_rows_unbound",
                "errors": ["inventory_schema", "inventory_unreadable"], "schema_errors": 1,
                "unreadable": 1, "scan_errors": 1}
    observed = inventory_gate_observation(root)
    return case("gate_refuses_inventory_row_with_a_non_string_pointer", expected, observed,
                observed == expected)


@standing("gate_refuses_a_malformed_row_after_the_first")
def _gate_refuses_malformed_row_after_first():
    root = inventory_gate_tree()
    write_gate_inventory(root, [inventory_gate_row(), inventory_gate_row(pointer=[])])
    expected = {"crashed": False, "status": "fail", "node_comparison": "not_run_inventory_rows_unbound",
                "errors": ["inventory_schema", "inventory_unreadable"], "schema_errors": 1,
                "unreadable": 1, "scan_errors": 1}
    observed = inventory_gate_observation(root)
    return case("gate_refuses_a_malformed_row_after_the_first", expected, observed,
                observed == expected)


@standing("gate_binds_inventory_row_with_a_string_pointer")
def _gate_binds_row_with_string_pointer():
    root = inventory_gate_tree()
    row = inventory_gate_row()
    document = inv._source_document(root, row, {})
    resource = inv.at(document, row["resource_pointer"])
    node = inv.at(document, row["pointer"])
    classification, citations = inv.source_owner_evidence(row, document, root, {})
    row.update(classification=classification, citation=citations,
               resource_sha256=inv.digest(resource), node_sha256=inv.digest(node),
               role_evidence={"resource_title": resource.get("title"),
                              "schema_identity": node.get("properties", {}).get("schema_id"),
                              "required": node.get("required", [])})
    write_gate_inventory(root, [row])
    inventory = json.loads((root / inv.INVENTORY).read_text())
    write_exclusions(root, [{"path": inv.INVENTORY, "origin": "json",
                             "sha256": inv.derived_inventory_pin(inventory, root),
                             "reason": "Inventory evidence data", "citation": inv.INVENTORY_SCHEMA}])
    expected = {"crashed": False, "status": "pass", "node_comparison": "run",
                "errors": [], "schema_errors": 0, "unreadable": 0, "scan_errors": 0}
    observed = inventory_gate_observation(root)
    return case("gate_binds_inventory_row_with_a_string_pointer", expected, observed,
                observed == expected)


@standing("gate_counts_a_row_with_a_non_string_profile_as_unclassified")
def _gate_counts_row_with_non_string_profile():
    shapes = (("list", []), ("dict", {}), ("number", 7), ("null", None))
    expected = {"crashed": False, "status": "fail", "node_comparison": "run",
                "errors": ["inventory_node_changed", "inventory_schema"], "schema_errors": 1,
                "unreadable": 0, "scan_errors": 1, "storage_nodes": 0, "other_owner_nodes": 0}
    observed = {}
    for label, profile in shapes:
        root = inventory_gate_tree(inventory_gate_row(profile=profile))
        observed[label] = inventory_gate_observation(root, counts=True)
    return case("gate_counts_a_row_with_a_non_string_profile_as_unclassified",
                {label: expected for label, _ in shapes}, observed,
                all(observation == expected for observation in observed.values()))


FENCE_SPAN_START = owner_doc(FENCE).index(b"## Records")

PLAN_UNIT_A = ("plan_unit_id: PU-0001\nowner_doc: Plans/Owner.md\n"
               "canonical_text: The service records observed_at_utc on every issued receipt.\n"
               "acceptance_criteria:\n"
               "- Given a receipt, observed_at_utc is present.\n")
PLAN_UNIT_B = ("plan_unit_id: PU-0002\nowner_doc: Plans/Owner.md\n"
               "canonical_text: Every audit trail row names persisted_at_utc.\n"
               "acceptance_criteria:\n"
               "- Given an audit row, persisted_at_utc is present.\n")
PLAN_UNIT_DECLARING = ("plan_unit_id: PU-0003\ncontract:\n  properties:\n    observed_at_utc:\n      type: string\n"
                       "required:\n    - persisted_at_utc\n")
PLAN_UNIT_EMBEDDING = "plan_unit_id: PU-0004\ncontract: '{\"properties\": {\"observed_at_utc\": {\"type\": \"string\"}}}'\n"
SHARD_FIRST_AND_LAST = "## A\n\n```json\n" + FENCE + "\n```\n"
SHARD_SINGLE_LINE = '    {"observed_at_utc": 1\nplain\nplain\n'
DECLARING_NODES = [("Plans/Owner.md", "fence:3", "", ["persisted_at_utc"]),
                   ("Plans/Owner.md", "fence:3", "/contract", ["observed_at_utc"])]
AUDIT_ROW = '{"context": "observed_at_utc is quoted in this evidence row"}\n'
AUDIT_IGNORE = "Plans/.audits/ignored*\n"
SECRET_SHARD_DOC = "# Secret\n\n```json\n" + DECLARING + "\n```\n"
SECRET_SHARD_PATH = "Plans/_shards/secret/001-lines-1-5.md"
CLEAN_SHARD_DOC = "# Clean\n\nJust prose that names persisted_at_utc without declaring it.\n"
EVIL_SPAN_DOC = "# Evil\n\n```json\n" + FENCE + "\n```\n"
INDEX_UNITS = "Plans/.plan_index/plan_units.jsonl"
INDEX_ACCEPTANCE = "Plans/.plan_index/acceptance_units.jsonl"


def generator(name):
    path = Path(inv.__file__).with_name(name.replace("_", "-") + ".py")
    module = sys.modules.get(name)
    if module is None or Path(module.__file__) != path:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return module


def plan_unit_fence(*units):
    return "".join("```yaml\n" + unit + "```\n" for unit in units)


def block_exclusions(path, text):
    text = inv.decode_text(text) if isinstance(text, bytes) else text
    return [{"path": path, "origin": origin, "sha256": hashlib.sha256(body.encode()).hexdigest(),
             "reason": REASON, "citation": path}
            for origin, body in inv._markdown_blocks(text) if inv.schema_candidate(body)]


def failure_sites(errors):
    return sorted((e["path"], e["origin"], e["error"]) for e in errors)


@standing("accept_plan_unit_fence_mentioning_fields")
def _accept_plan_unit_fence():
    root = new_root()
    write_exclusions(root, [])
    (root / "Plans" / "Owner.md").write_text("# Owner\n\n" + plan_unit_fence(PLAN_UNIT_A, PLAN_UNIT_B))
    rows, errors = inv.scan(root)
    return case("accept_plan_unit_fence_mentioning_fields", {"rows": [], "errors": []},
                {"rows": rows, "errors": errors}, not rows and not errors)


@standing("plan_unit_declaration_is_a_node")
def _plan_unit_declaration():
    root = new_root()
    write_exclusions(root, [])
    (root / "Plans" / "Owner.md").write_text("# Owner\n\n" + plan_unit_fence(PLAN_UNIT_DECLARING))
    rows, errors = inv.scan(root)
    found = sorted((r["path"], r["origin"], r["pointer"], r["fields"]) for r in rows)
    return case("plan_unit_declaration_is_a_node", {"nodes": DECLARING_NODES, "errors": []},
                {"nodes": found, "errors": errors}, found == DECLARING_NODES and not errors)


@standing("plan_unit_embedded_schema_is_a_node")
def _plan_unit_embedded_schema():
    root = new_root()
    write_exclusions(root, [])
    (root / "Plans" / "Owner.md").write_text("# Owner\n\n" + plan_unit_fence(PLAN_UNIT_EMBEDDING))
    rows, errors = inv.scan(root)
    found = [(r["path"], r["origin"], r["pointer"], r["fields"]) for r in rows]
    expected = [("Plans/Owner.md", "fence:3:string:/contract", "", ["observed_at_utc"])]
    return case("plan_unit_embedded_schema_is_a_node", {"nodes": expected, "errors": []},
                {"nodes": found, "errors": errors}, found == expected and not errors)


@standing("plan_unit_declaration_is_not_excludable")
def _plan_unit_not_excludable():
    root = new_root()
    (root / "Plans" / "Owner.md").write_text("# Owner\n\n" + plan_unit_fence(PLAN_UNIT_DECLARING))
    index = generator("pm_plan_index")
    parsed = index.yaml.load(PLAN_UNIT_DECLARING, Loader=index.UniqueKeySafeLoader)
    write_exclusions(root, [{"path": "Plans/Owner.md", "origin": "fence:3",
                             "sha256": hashlib.sha256(json.dumps(parsed).encode()).hexdigest(),
                             "reason": REASON, "citation": "Plans/Owner.md"}])
    rows, errors = inv.scan(root)
    found = sorted((r["origin"], r["pointer"], r["fields"]) for r in rows)
    expected = sorted((origin, pointer, fields) for _, origin, pointer, fields in DECLARING_NODES)
    stale = [{"error": "stale_scan_exclusion", "path": "Plans/Owner.md", "origin": "fence:3"}]
    return case("plan_unit_declaration_is_not_excludable", {"nodes": expected, "errors": stale},
                {"nodes": found, "errors": errors}, found == expected and errors == stale)


@standing("only_builder_plan_unit_fences_are_readable")
def _only_builder_plan_units():
    root = new_root()
    write_exclusions(root, [])
    (root / "Plans" / "nested").mkdir()
    (root / "Plans" / "nested" / "Nested.md").write_text("# Nested\n\n" + plan_unit_fence(PLAN_UNIT_A))
    (root / "Plans" / "Owner.md").write_text(
        "# Owner\n\n```yaml\nnote: observed_at_utc is quoted here\n```\n\n```json\n" + PLAN_UNIT_B
        + "```\n\n" + plan_unit_fence("plan_unit_id: [unterminated\nnote: observed_at_utc is quoted here\n"))
    rows, errors = inv.scan(root)
    expected = sorted([("Plans/Owner.md", origin, "unreadable_mentioning_container")
                       for origin in ("fence:3", "fence:7", "fence:15")]
                      + [("Plans/nested/Nested.md", "fence:3", "unreadable_mentioning_container")])
    return case("only_builder_plan_unit_fences_are_readable", {"nodes": [], "errors": expected},
                {"nodes": rows, "errors": failure_sites(errors)},
                not rows and failure_sites(errors) == expected)


@standing("only_direct_plans_children_are_plan_docs")
def _only_direct_plans_children():
    root = new_root()
    write_exclusions(root, [])
    (root / "Plans" / "nested" / "Plans").mkdir(parents=True)
    for name in ("Plans/nested/Plans/Evil.md", "Plans/Owner.md"):
        (root / name).write_text("# Doc\n\n" + plan_unit_fence(PLAN_UNIT_EMBEDDING))
    rows, errors = inv.scan(root)
    found = [(row["path"], row["origin"], row["pointer"], row["fields"]) for row in rows]
    expected_nodes = [("Plans/Owner.md", "fence:3:string:/contract", "", ["observed_at_utc"])]
    expected_errors = [("Plans/nested/Plans/Evil.md", "fence:3", "unreadable_mentioning_container")]
    return case("only_direct_plans_children_are_plan_docs",
                {"nodes": expected_nodes, "errors": expected_errors},
                {"nodes": found, "errors": failure_sites(errors)},
                found == expected_nodes and failure_sites(errors) == expected_errors)


def sharded_tree(root, owners, pins=None):
    shard = generator("pm_shard_plans")
    saved, shard.ROOT = shard.ROOT, root
    try:
        for name, text in owners.items():
            (root / "Plans" / name).write_bytes(text if isinstance(text, bytes) else text.encode())
            shard.shard_source(root / "Plans" / name, root / "Plans" / "_shards", "2026-12-07T00:00:00Z",
                               line_chunk_end_pins=(pins or {}).get(name))
    finally:
        shard.ROOT = saved
    config = {"output_root": "Plans/_shards", "sources": ["Plans/" + name for name in owners],
              "line_chunk_end_pins": {"Plans/" + name: ends for name, ends in (pins or {}).items()}}
    (root / "Plans" / "sharding_config.json").write_text(json.dumps(config, indent=2, sort_keys=True) + "\n")


@standing("accept_shards_proven_from_their_owners")
def _accept_proven_shards():
    root = new_root()
    write_exclusions(root, [])
    sharded_tree(root, {"Owner.md": SHARD_FIRST_AND_LAST, "Pinned.md": SHARD_SINGLE_LINE},
                 pins={"Pinned.md": [1]})
    write_exclusions(root, block_exclusions("Plans/Owner.md", SHARD_FIRST_AND_LAST)
                     + block_exclusions("Plans/Pinned.md", SHARD_SINGLE_LINE))
    report = {}
    rows, errors = inv.scan(root, report)
    return case("accept_shards_proven_from_their_owners", {"errors": [], "owner_judged": {"shard_files": 2}},
                {"errors": failure_sites(errors), "owner_judged": report.get("owner_judged")},
                not rows and not errors and report.get("owner_judged") == {"shard_files": 2})


@standing("refuse_shards_without_proof")
def _refuse_unproven_shards():
    root = new_root()
    owners = {name + ".md": owner_doc(FENCE, heading="## Records") for name in "ABCDEFGH"}
    sharded_tree(root, owners)
    write_exclusions(root, [entry for name, text in owners.items()
                            for entry in block_exclusions("Plans/" + name, text)])
    unproven = "Plans/_shards/{}/002-records.md"
    (root / unproven.format("b")).write_bytes((root / unproven.format("b")).read_bytes().replace(
        FENCE.encode(), b'{"note": "observed_at_utc was edited by hand"}'))
    edited_shard = (root / unproven.format("c")).read_bytes().replace(
        b"# Shard 002: Records", b"# Shard 002: Records, edited by hand")
    (root / unproven.format("c")).write_bytes(edited_shard)
    manifest_path = root / "Plans" / "_shards" / "c" / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["shards"][1]["sha256"] = hashlib.sha256(edited_shard).hexdigest()
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (root / "Plans" / "_shards" / "d" / "manifest.json").unlink()
    (root / "Plans" / "E.md").write_bytes((root / "Plans" / "E.md").read_bytes() + b"\nAppended later.\n")
    manifest_path = root / "Plans" / "_shards" / "f" / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["source"]["path"] = "Plans/Missing.md"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (root / "Plans" / "_shards" / "g" / "manifest.json").write_text("[\n  \"not a manifest\"\n]\n")
    (root / "Plans" / "_shards" / "h" / "manifest.json").write_text('{"schema_id": "pm.plan_shards.manifest.v1"\n')
    rows, errors = inv.scan(root)
    expected = sorted([(unproven.format(name), "fence:13", "unclassified_mentioning_container") for name in "bcdefgh"])
    return case("refuse_shards_without_proof", {"nodes": [], "errors": expected},
                {"nodes": rows, "errors": failure_sites(errors)}, not rows and failure_sites(errors) == expected)


def retitle_shard(root, directory, heading=None, shard_id=None):
    manifest_path = root / "Plans" / "_shards" / directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    entry = next(shard for shard in manifest["shards"] if shard.get("path", "").endswith("001-a.md"))
    if heading is not None:
        entry["heading"] = heading
    if shard_id is not None:
        entry["shard_id"] = shard_id
    shard_path = root / entry["path"]
    body = generator("pm_shard_plans").extract_shard_body_bytes(shard_path.read_bytes())
    shard_path.write_bytes(inv.shard_header(entry, manifest["source"], entry["source_line_start"],
                                            entry["source_line_end"]) + body)
    entry["sha256"] = hashlib.sha256(shard_path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


@standing("refuse_shards_whose_header_is_not_read_from_the_owner")
def _refuse_unverified_shard_headers():
    root = new_root()
    owners = {name + ".md": SHARD_FIRST_AND_LAST
              for name in ("Genuine", "Fenced", "Inline", "Unnumbered")}
    sharded_tree(root, owners)
    write_exclusions(root, [entry for name, text in owners.items()
                            for entry in block_exclusions("Plans/" + name, text)])
    retitle_shard(root, "fenced", heading='Records\n\n```json\n{"propertyNames": true}\n```')
    retitle_shard(root, "inline",
                  heading='Records `{"patternProperties": {"^observed_": {"type": "string"}}}`')
    retitle_shard(root, "unnumbered", shard_id="x1")
    report = {}
    rows, errors = inv.scan(root, report)
    expected_nodes = [("Plans/_shards/fenced/001-a.md", "fence:3", ["observed_at_utc", "persisted_at_utc"]),
                      ("Plans/_shards/inline/001-a.md", "code_inline:1:1", ["observed_at_utc"])]
    expected_errors = [("Plans/_shards/fenced/001-a.md", "fence:17", "unclassified_mentioning_container"),
                       ("Plans/_shards/inline/001-a.md", "fence:13", "unclassified_mentioning_container"),
                       ("Plans/_shards/unnumbered/001-a.md", "fence:13", "unclassified_mentioning_container")]
    found = sorted((row["path"], row["origin"], row["fields"]) for row in rows)
    return case("refuse_shards_whose_header_is_not_read_from_the_owner",
                {"nodes": expected_nodes, "errors": expected_errors,
                 "owner_judged": {"shard_files": 1}},
                {"nodes": found, "errors": failure_sites(errors),
                 "owner_judged": report.get("owner_judged")},
                found == expected_nodes and failure_sites(errors) == expected_errors
                and report.get("owner_judged") == {"shard_files": 1})


@standing("refuse_shard_owners_under_skipped_paths")
def _refuse_shard_owners_under_skipped_paths():
    root = new_root()
    (root / "Plans" / ".audits" / "ignored").mkdir(parents=True)
    sharded_tree(root, {".audits/ignored/secret.md": SECRET_SHARD_DOC, "Clean.md": CLEAN_SHARD_DOC})
    write_exclusions(root, [])
    (root / ".gitignore").write_text(AUDIT_IGNORE)
    commit(root, "tracked shards, one derived from an ignored audit file", paths=(".gitignore", "Plans", "scripts"))
    report = {}
    rows, errors = inv.scan(root, report)
    expected_nodes = [(SECRET_SHARD_PATH, "fence:13", ["observed_at_utc"])]
    found = sorted((row["path"], row["origin"], row["fields"]) for row in rows)
    return case("refuse_shard_owners_under_skipped_paths",
                {"nodes": expected_nodes, "errors": [],
                 "owner_judged": {"ignored_audit_files": 1, "shard_files": 1}},
                {"nodes": found, "errors": failure_sites(errors), "owner_judged": report.get("owner_judged")},
                found == expected_nodes and not errors
                and report.get("owner_judged") == {"ignored_audit_files": 1, "shard_files": 1})


def indexed_tree(root, units):
    index = generator("pm_plan_index")
    (root / "Plans" / "Owner.md").write_text("# Owner\n\n" + plan_unit_fence(*units))
    saved = index.ROOT, index.PLANS
    index.ROOT, index.PLANS = root, root / "Plans"
    try:
        extracted, _, _ = index.extract_plan_units()
        accepts = index.acceptance_units(extracted)
    finally:
        index.ROOT, index.PLANS = saved
    index.write_jsonl(root / INDEX_UNITS, extracted)
    index.write_jsonl(root / INDEX_ACCEPTANCE, accepts)
    return extracted, accepts


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows))


@standing("accept_index_rows_derived_from_their_owner")
def _accept_derived_index_rows():
    root = new_root()
    write_exclusions(root, [])
    units, accepts = indexed_tree(root, [PLAN_UNIT_A, PLAN_UNIT_B])
    mentioning = sum(inv.mentions_field(json.dumps(row)) for row in units + accepts)
    report = {}
    rows, errors = inv.scan(root, report)
    return case("accept_index_rows_derived_from_their_owner",
                {"errors": [], "owner_judged": {"index_rows": mentioning}},
                {"errors": failure_sites(errors), "owner_judged": report.get("owner_judged")},
                not rows and not errors and report.get("owner_judged") == {"index_rows": mentioning})


@standing("refuse_index_rows_that_differ_from_their_owner")
def _refuse_differing_index_rows():
    root = new_root()
    write_exclusions(root, [])
    units, accepts = indexed_tree(root, [PLAN_UNIT_A, PLAN_UNIT_B])
    plan_rows, accept_rows = read_jsonl(root / INDEX_UNITS), read_jsonl(root / INDEX_ACCEPTANCE)
    stale_unit = next(row for row in plan_rows if row["plan_unit_id"] == "PU-0002")
    stale_unit["canonical_text"] += " Edited after the index was generated."
    stale_criterion = next(row for row in accept_rows if row["plan_unit_id"] == "PU-0002")
    stale_criterion["criterion"] += " Edited after the index was generated."
    missing_owner = dict(next(row for row in plan_rows if row["plan_unit_id"] == "PU-0001"),
                         owner_doc="Plans/Missing.md")
    write_jsonl(root / INDEX_UNITS, plan_rows + [missing_owner])
    write_jsonl(root / INDEX_ACCEPTANCE, accept_rows)
    write_jsonl(root / "Plans" / "other.jsonl", accept_rows[:1] + plan_rows[:1])
    rows, errors = inv.scan(root)
    expected = sorted([(INDEX_ACCEPTANCE, "jsonl:" + str(accept_rows.index(stale_criterion) + 1),
                        "unclassified_mentioning_container"),
                       (INDEX_UNITS, "jsonl:" + str(plan_rows.index(stale_unit) + 1),
                        "unclassified_mentioning_container"),
                       (INDEX_UNITS, "jsonl:" + str(len(plan_rows) + 1), "unclassified_mentioning_container"),
                       ("Plans/other.jsonl", "jsonl:1", "unclassified_mentioning_container"),
                       ("Plans/other.jsonl", "jsonl:2", "unclassified_mentioning_container")])
    return case("refuse_index_rows_that_differ_from_their_owner", {"nodes": [], "errors": expected},
                {"nodes": rows, "errors": failure_sites(errors)}, not rows and failure_sites(errors) == expected)


def audit_tree(root):
    (root / ".gitignore").write_text("Plans/.audits/ignored*\nPlans/.audits/link\n")
    audits = root / "Plans" / ".audits"
    audits.mkdir()
    for name in ("ignored.jsonl", "kept.jsonl", "tracked.jsonl"):
        (audits / name).write_text(AUDIT_ROW)
    evidence = root / "evidence"
    evidence.mkdir()
    (evidence / "EVENTS.jsonl").write_text(AUDIT_ROW)
    (audits / "link").symlink_to(evidence, target_is_directory=True)
    write_exclusions(root, [])


@standing("skip_gitignored_untracked_audit_files")
def _skip_ignored_audits():
    root = new_root()
    audit_tree(root)
    commit(root, "tracked audit evidence", paths=(".gitignore", "Plans/.audits/tracked.jsonl"))
    report = {}
    rows, errors = inv.scan(root, report)
    expected = sorted([("Plans/.audits/" + name, "json", "unclassified_mentioning_container")
                       for name in ("kept.jsonl", "tracked.jsonl")])
    return case("skip_gitignored_untracked_audit_files", {"errors": expected, "owner_judged": {"ignored_audit_files": 2}},
                {"errors": failure_sites(errors), "owner_judged": report.get("owner_judged")},
                not rows and failure_sites(errors) == expected
                and report.get("owner_judged") == {"ignored_audit_files": 2})


@standing("scan_audit_files_without_a_git_repository")
def _scan_audits_without_git():
    root = new_root()
    audit_tree(root)
    rows, errors = inv.scan(root)
    expected = sorted([("Plans/.audits/" + name, "json", "unclassified_mentioning_container")
                       for name in ("ignored.jsonl", "kept.jsonl", "tracked.jsonl", "link/EVENTS.jsonl")])
    return case("scan_audit_files_without_a_git_repository", {"nodes": [], "errors": expected},
                {"nodes": rows, "errors": failure_sites(errors)}, not rows and failure_sites(errors) == expected)


class RecordedGit:
    def __init__(self):
        self.original = inv.SnapshotHistory._git
        self.calls = []

    def __enter__(self):
        def recorded(reader, *args, stdin=None):
            self.calls.append((args, stdin))
            return self.original(reader, *args, stdin=stdin)
        inv.SnapshotHistory._git = recorded
        self.installed = recorded
        return self

    def __exit__(self, *_):
        if inv.SnapshotHistory._git is self.installed:
            inv.SnapshotHistory._git = self.original
        return False

    def ignore_payloads(self):
        return [stdin for args, stdin in self.calls if "check-ignore" in args]


def spellings_sent(payload):
    return [os.fsdecode(entry) for entry in payload.rstrip(b"\0").split(b"\0")]


@standing("query_each_ignored_audit_symlink_once")
def _query_each_ignored_audit_symlink_once():
    root = new_root()
    (root / ".gitignore").write_text(AUDIT_IGNORE + "Plans/.audits/link\n")
    audits = root / "Plans" / ".audits"
    audits.mkdir()
    for name in ("ignored.jsonl", "kept.jsonl", "tracked.jsonl"):
        (audits / name).write_text(AUDIT_ROW)
    evidence = root / "evidence"
    evidence.mkdir()
    for name in ("EVENTS.jsonl", "MORE.jsonl", "THIRD.jsonl"):
        (evidence / name).write_text(AUDIT_ROW)
    (audits / "link").symlink_to(evidence, target_is_directory=True)
    write_exclusions(root, [])
    commit(root, "tracked audit evidence", paths=(".gitignore", "Plans/.audits/tracked.jsonl"))
    report = {}
    with RecordedGit() as recorded:
        rows, errors = inv.scan(root, report)
    expected = sorted([("Plans/.audits/" + name, "json", "unclassified_mentioning_container")
                       for name in ("kept.jsonl", "tracked.jsonl")])
    observed = {"errors": failure_sites(errors), "owner_judged": report.get("owner_judged"),
                "check_ignore_payloads": [spellings_sent(payload) for payload
                                          in recorded.ignore_payloads()]}
    spellings = sorted("Plans/.audits/" + name for name in
                       ("ignored.jsonl", "kept.jsonl", "link", "tracked.jsonl"))
    return case("query_each_ignored_audit_symlink_once",
                {"errors": expected, "owner_judged": {"ignored_audit_files": 4},
                 "check_ignore_payloads": [spellings]},
                observed,
                not rows and failure_sites(errors) == expected
                and report.get("owner_judged") == {"ignored_audit_files": 4}
                and [spellings_sent(payload) for payload in recorded.ignore_payloads()]
                == [spellings])


@standing("ignore_only_the_repositorys_tracked_rules")
def _ignore_only_tracked_rules():
    root = new_root()
    (root / ".gitignore").write_text(AUDIT_IGNORE)
    audits = root / "Plans" / ".audits"
    audits.mkdir()
    for name in ("hostonly.jsonl", "ignored.jsonl", "kept.jsonl", "tracked.jsonl"):
        (audits / name).write_text(AUDIT_ROW)
    write_exclusions(root, [])
    commit(root, "tracked audit evidence", paths=(".gitignore", "Plans/.audits/tracked.jsonl"))
    host = Path(tempfile.mkdtemp(prefix="pm-dt-snapshot-selftest."))
    _ROOTS.append(host)
    (host / "excludes").write_text("Plans/.audits/hostonly.jsonl\n")
    git(root, "config", "core.excludesFile", str(host / "excludes"))
    report = {}
    rows, errors = inv.scan(root, report)
    expected = sorted([("Plans/.audits/" + name, "json", "unclassified_mentioning_container")
                       for name in ("hostonly.jsonl", "kept.jsonl", "tracked.jsonl")])
    return case("ignore_only_the_repositorys_tracked_rules",
                {"errors": expected, "owner_judged": {"ignored_audit_files": 1}},
                {"errors": failure_sites(errors), "owner_judged": report.get("owner_judged")},
                not rows and failure_sites(errors) == expected
                and report.get("owner_judged") == {"ignored_audit_files": 1})


@standing("refuse_snapshot_owners_under_skipped_paths")
def _refuse_snapshot_owners_under_skipped_paths():
    root = new_root()
    owner = owner_doc(FENCE)
    (root / "Plans" / "Owner.md").write_bytes(owner)
    sharded_tree(root, {"Owner.md": owner.decode()})
    (root / "Plans" / ".audits" / "ignored").mkdir(parents=True)
    evil = EVIL_SPAN_DOC.encode()
    (root / "Plans" / ".audits" / "ignored" / "evil.md").write_bytes(evil)
    shard_path = next(path for path in sorted((root / "Plans" / "_shards" / "owner").glob("*.md"))
                      if b"## Records" in path.read_bytes())
    shard = shard_path.read_bytes()
    rows = [span_row(RUN, owner),
            span_row(RUN, shard, source_path=shard_path.relative_to(root).as_posix(),
                     byte_start=shard.index(b"## Records"), byte_end=len(shard)),
            span_row(RUN, evil, source_path="Plans/.audits/ignored/evil.md",
                     byte_start=evil.index(b"```json"), byte_end=len(evil))]
    rows[1]["span_id"], rows[2]["span_id"] = "Shard-S0001", "Evil-S0001"
    write_run(root, RUN, rows)
    write_pointer(root, RUN)
    write_exclusions(root, block_exclusions("Plans/Owner.md", owner))
    (root / ".gitignore").write_text(AUDIT_IGNORE)
    commit(root, "tracked snapshot rows naming skipped owners", paths=(".gitignore", "Plans", "scripts"))
    return refusal_case("refuse_snapshot_owners_under_skipped_paths", root,
                        [("snapshot_line_unmapped", None), ("snapshot_line_unmapped", None)],
                        {RUN: tally(fresh=1, refused=2)})


def run_cases():
    return [run_case(name) for name in CASES]


def main():
    cases = run_cases()
    print(json.dumps({"self_test": "snapshot_rule", "cases": cases,
                      "pass": all(c["ok"] for c in cases)}, indent=2))
    return int(not all(c["ok"] for c in cases))


if __name__ == "__main__":
    raise SystemExit(main())
