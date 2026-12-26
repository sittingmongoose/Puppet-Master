"""Synthetic fixtures for the landing check: key normalization, the baseline diff, the branch match.

Every fixture here fails for the reason its test names. None of them run the real repository-wide
checks; the report shapes are copied from what `run-gates`, `audit-governance` and
`pm-plan-migration.py validate` actually print.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import io
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import unittest.mock
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CHECKOUT = Path("/home/someone/pm-worktrees/example-20260917")


def load_module():
    spec = importlib.util.spec_from_file_location("pm_landing_check", ROOT / "scripts" / "pm-landing-check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


M = load_module()
RAW_CAPTURE_LINK = sys.modules["pm_tree_reads"].RAW_CAPTURE_LINK


def key_of(failure, check="run-gates", subcheck="verify_spec_lock", root=CHECKOUT):
    return M.normalize(check, subcheck, failure, root)["key"]


# The shapes below are the ones the three checks emit.
STALE_HASH = {
    "path": "Plans/00-plans-index.md",
    "error": "stale_hash",
    "expected": "24a7ca33ea3d19d9b98478c575ae914f2177763dc5b80f6bcf3363b012201929",
    "actual": "f64fadcc2548f34619f1bbbf06c476b9a21967fa29110062077e316591172d36",
}
SPAN_META = {
    "path": "Plans/.plan_migration/run-017/span_map.jsonl",
    "error": "current_snapshot_live_span_metadata_mismatch",
    "span_id": "00-plans-index-S0002",
    "field": "line_end",
    "expected": 89,
    "actual": 65,
}
COVERAGE = {
    "path": "Plans/.plan_migration/run-017/coverage_map.jsonl",
    "error": "current_snapshot_coverage_not_exact_same_document_planunit_set",
    "span_id": "assistant-chat-design-S0001",
    "expected": ["ACD-001", "ACD-002"],
    "actual": ["ACD-001"],
}
PATH_REF = {
    "path": "Plans/.plan_index/plan_units.jsonl",
    "error": "implementation_surface_missing_or_untyped",
    "implementation_surface": "tests/fixtures/pm7_shared",
    "plan_unit_id": "ATS-037",
    "line": 744,
}


INDEX_FAILURE = {
    "path": "Plans/.plan_index/plan_units.jsonl",
    "error": "implementation_surface_missing_or_untyped",
    "plan_unit_id": "ATS-020",
    "implementation_surface": "scratchpad/gone/runner.py",
    "line": 727,
}


class KeyNormalization(unittest.TestCase):
    def test_hash_values_do_not_change_the_key(self):
        """A stale hash keeps one key however often the document is edited."""
        later = dict(STALE_HASH, actual="0" * 64)
        self.assertEqual(key_of(STALE_HASH), key_of(later))
        self.assertIn("stale_hash", key_of(STALE_HASH))
        self.assertIn("Plans/00-plans-index.md", key_of(STALE_HASH))

    def test_hashes_inside_a_detail_string_do_not_change_the_key(self):
        """The audit-closure validator reports both hashes inside one prose detail."""
        first = {
            "path": "Plans/.audits/_semantic_closure_registry.jsonl",
            "error": "audit_closure_validator_error",
            "detail": "owner_evidence_hashes for Plans/Planning_Ledger_System.md is stale "
            "(stored 871bbad705af93bdc708a0e52a6c9e778082a4e2ff3a554a838ee6c7dc6ebe0b, "
            "current 489240b5746d19d2778fe8f8f2282483710638965e24c7608aaaaaaaaaaaaaaaa)",
        }
        second = dict(first, detail=first["detail"].replace("871bbad705af93bdc708a0e52a6c9e778082a4e2ff3a554a838ee6c7dc6ebe0b", "b" * 64))
        self.assertEqual(key_of(first), key_of(second))

    def test_measured_values_do_not_change_the_key_but_the_field_does(self):
        """A line that moved is the same finding; a different field is a different finding."""
        moved = dict(SPAN_META, expected=104, actual=80)
        self.assertEqual(key_of(SPAN_META), key_of(moved))
        other_field = dict(SPAN_META, field="line_start")
        self.assertNotEqual(key_of(SPAN_META), key_of(other_field))

    def test_identity_fields_keep_failures_distinct(self):
        other_span = dict(SPAN_META, span_id="00-plans-index-S0003")
        self.assertNotEqual(key_of(SPAN_META), key_of(other_span))

    def test_timestamps_do_not_change_the_key(self):
        first = {"path": "Plans/x.json", "error": "e", "detail": "seen at 2026-09-17T21:12:03Z"}
        second = {"path": "Plans/x.json", "error": "e", "detail": "seen at 2026-09-18T04:00:00Z"}
        self.assertEqual(key_of(first), key_of(second))

    def test_generated_at_utc_is_dropped_entirely(self):
        with_stamp = {"path": "Plans/x.json", "error": "e", "generated_at_utc": "2026-09-17T21:12:03Z"}
        without = {"path": "Plans/x.json", "error": "e"}
        self.assertEqual(key_of(with_stamp), key_of(without))

    def test_the_checkout_it_ran_in_does_not_change_the_key(self):
        """A traceback quotes the absolute path of the tree it ran in; two trees must agree."""
        other = Path("/mnt/Cursor/PuppetMaster")
        crash = {
            "error": "invalid_validator_output",
            "output": "FileNotFoundError: '{root}/tests/fixtures/pm7_shared/motion_frame_matrix.json'",
        }
        here = {"error": crash["error"], "output": crash["output"].format(root=CHECKOUT)}
        there = {"error": crash["error"], "output": crash["output"].format(root=other)}
        self.assertEqual(
            key_of(here, root=CHECKOUT),
            key_of(there, subcheck="verify_spec_lock", root=other),
        )
        self.assertNotIn(str(CHECKOUT), M.normalize("run-gates", "s", here, CHECKOUT)["fields"]["output"])

    def test_a_bare_string_failure_is_accepted(self):
        """validate-testing-session-event-admission reports a bare string, not an object."""
        item = M.normalize("run-gates", "validate_testing_session_event_admission",
                           "preexisting_registry_rows_changed", CHECKOUT)
        self.assertEqual(item["error"], "preexisting_registry_rows_changed")
        self.assertEqual(item["path"], "")
        self.assertEqual(item["key"].rsplit("|", 1)[1], "-")

    def test_the_key_names_the_check_and_the_subcheck(self):
        self.assertTrue(key_of(STALE_HASH).startswith("run-gates|verify_spec_lock|stale_hash|"))
        self.assertTrue(
            key_of(STALE_HASH, check="audit-governance", subcheck="spec_lock").startswith(
                "audit-governance|spec_lock|stale_hash|"
            )
        )


class KeyIntegrity(unittest.TestCase):
    """The diff leans on these; a quiet regression in any one of them hides a real failure."""

    def test_the_fingerprint_is_wide_enough_to_tell_failures_apart(self):
        seen = {}
        for n in range(500):
            item = M.normalize("c", "s", dict(SPAN_META, span_id=f"doc-S{n:04d}"), CHECKOUT)
            print_fp = item["key"].rsplit("|", 1)[1]
            self.assertEqual(len(print_fp), 12, print_fp)
            self.assertNotIn(print_fp, seen, f"collision between doc-S{n:04d} and {seen.get(print_fp)}")
            seen[print_fp] = f"doc-S{n:04d}"

    def test_canonical_sorts_keys_so_the_baseline_is_stable(self):
        self.assertEqual(M.canonical({"b": 1, "a": 2}), M.canonical({"a": 2, "b": 1}))
        self.assertEqual(M.canonical({"b": 1, "a": 2}), '{"a":2,"b":1}')

    def test_scrub_reaches_into_nested_values(self):
        nested = {"error": "e", "rows": [{"sha": "a" * 64, "when": "2026-09-17T21:12:03Z"}]}
        scrubbed = M.scrub(nested, CHECKOUT)
        self.assertEqual(scrubbed["rows"][0]["sha"], "<hash>")
        self.assertEqual(scrubbed["rows"][0]["when"], "<time>")

    def test_a_short_hex_run_is_not_mistaken_for_a_hash(self):
        """Masking too wide would merge distinct paths into one bucket."""
        self.assertEqual(M.scrub({"path": "Plans/abcdef1.md"}, CHECKOUT)["path"], "Plans/abcdef1.md")
        self.assertEqual(M.scrub({"path": "x/" + "a" * 31 + ".md"}, CHECKOUT)["path"], "x/" + "a" * 31 + ".md")
        self.assertEqual(M.scrub({"v": "a" * 32}, CHECKOUT)["v"], "<hash>")


class StalenessClassification(unittest.TestCase):
    def test_governance_staleness_is_recognised(self):
        for failure in (STALE_HASH, SPAN_META, COVERAGE):
            self.assertTrue(M.normalize("c", "s", failure, CHECKOUT)["stale"], failure["error"])

    def test_a_missing_reference_is_not_staleness(self):
        self.assertFalse(M.normalize("c", "s", PATH_REF, CHECKOUT)["stale"])

    def test_a_stale_detail_string_is_recognised(self):
        failure = {
            "path": "Plans/.audits/_semantic_closure_registry.jsonl",
            "error": "audit_closure_validator_error",
            "detail": (
                "Plans/.audits/_semantic_closure_registry.jsonl:87: owner_evidence_hashes for "
                f"Plans/A.md is stale (stored {'a' * 64}, current {'b' * 64})"
            ),
        }
        self.assertTrue(M.normalize("c", "s", failure, CHECKOUT)["stale"])

    def test_closure_staleness_rejects_bare_is_stale_and_mutated_quote(self):
        """N1: only the validator's actual `is stale (stored <hex>, current <hex>)` form is staleness."""
        mutated_quote = (
            "Plans/.audits/_semantic_closure_registry.jsonl:87: evidence quote is not in "
            "scripts/pm-audit-closure.py#pydef=validate_hash_group at recheck_commit: "
            '\'f"{path_label}: {group_name} for {ref} is stale "TYPO\''
        )
        non_stale_cases = [
            ("mutated_quote", "audit_closure_validator_error", mutated_quote),
            ("bare_is_stale", "audit_closure_validator_error", "owner hashes is stale (a, b)"),
            ("literal_hash_placeholder", "audit_closure_validator_error",
             "Plans/.audits/_semantic_closure_registry.jsonl:87: owner_evidence_hashes for Plans/A.md "
             "is stale (stored <hash>, current <hash>)"),
            ("trailing_quote_after_hashes", "audit_closure_validator_error",
             f"evidence quote: 'x is stale (stored {'a' * 64}, current {'b' * 64})'"),
            ("non_hex_stored_hash", "audit_closure_validator_error",
             f"owner_evidence_hashes for Plans/A.md is stale (stored CORRUPT, current {'b' * 64})"),
            ("non_closure_error_kind", "registry_entry_mismatch",
             f"owner_evidence_hashes for Plans/A.md is stale (stored {'a' * 64}, current {'b' * 64})"),
        ]
        for label, error, detail in non_stale_cases:
            with self.subTest(case=label):
                failure = {"path": "Plans/.audits/_semantic_closure_registry.jsonl", "error": error, "detail": detail}
                self.assertFalse(M.normalize("c", "s", failure, CHECKOUT)["stale"], label)

        evidence = AuditClosureCompleteExport.C_EVIDENCE
        if evidence.is_file():
            raw_bytes = evidence.read_bytes()
            self.assertEqual(hashlib.sha256(raw_bytes).hexdigest(), AuditClosureCompleteExport.C_EVIDENCE_SHA256)
            errors = json.loads(raw_bytes.decode("utf-8"))["errors"]
            self.assertEqual(len(errors), 290)
            for idx, detail in enumerate(errors):
                failure = {"path": CLOSURE_REGISTRY, "error": "audit_closure_validator_error", "detail": detail}
                self.assertTrue(M.normalize("c", "s", failure, CHECKOUT)["stale"], f"C error #{idx}: {detail}")


RUN_GATES_REPORT = {
    "check": "run-gates",
    "status": "fail",
    "failures": [
        {"check": "verify_spec_lock", "status": "fail", "failures": [STALE_HASH]},
        {"check": "lint_path_refs", "status": "fail", "failures": [PATH_REF]},
    ],
    # run-gates keeps the true per-subcheck totals here; the block above is a sample.
    "checks": {
        "verify_spec_lock": {"status": "fail", "failures": 35, "failure_samples": [STALE_HASH]},
        "lint_path_refs": {"status": "fail", "failures": 10, "failure_samples": [PATH_REF]},
        "json_syntax": {"status": "pass", "failures": 0, "failure_samples": []},
    },
}

AUDIT_GOVERNANCE_REPORT = {
    "check": "audit-governance",
    "status": "fail",
    "failures": [{"check": "spec_lock", "failures": [STALE_HASH]}],
    # audit-governance keeps the totals at the top level instead of under "checks".
    "spec_lock": {"status": "fail", "failures": 35, "failure_samples": [STALE_HASH]},
}

MIGRATION_REPORT = {
    "schema_id": "pm.plan_migration.validation_report.v1",
    "status": "fail",
    "failures": [SPAN_META, COVERAGE],
}


class Extraction(unittest.TestCase):
    def test_run_gates_totals_come_from_the_checks_map_not_the_sample(self):
        items, counts = M.extract("run-gates", RUN_GATES_REPORT, CHECKOUT)
        self.assertEqual(len(items), 2)
        self.assertEqual(counts["verify_spec_lock"], {"reported": 35, "sampled": 1})
        self.assertEqual(counts["lint_path_refs"], {"reported": 10, "sampled": 1})
        self.assertNotIn("json_syntax", counts)

    def test_audit_governance_totals_come_from_the_top_level(self):
        items, counts = M.extract("audit-governance", AUDIT_GOVERNANCE_REPORT, CHECKOUT)
        self.assertEqual(counts["spec_lock"], {"reported": 35, "sampled": 1})
        self.assertEqual(items[0]["subcheck"], "spec_lock")

    def test_the_migration_report_is_one_unnamed_subcheck(self):
        items, counts = M.extract("plan-migration-validate", MIGRATION_REPORT, CHECKOUT)
        self.assertEqual(counts, {"": {"reported": 2, "sampled": 2}})
        self.assertEqual([item["subcheck"] for item in items], ["", ""])


def baseline_from(reports, max_fingerprints=200):
    items, counts, statuses = [], {}, {}
    for check, report in reports.items():
        got, count = M.extract(check, report, CHECKOUT)
        items += got
        counts[check] = count
        statuses[check] = report.get("status", "fail")
    return items, M.build_baseline("c0ffee", "Plans/.plan_migration/run-017", items, counts,
                                   statuses, max_fingerprints, [])


ALL_REPORTS = {
    "run-gates": RUN_GATES_REPORT,
    "audit-governance": AUDIT_GOVERNANCE_REPORT,
    "plan-migration-validate": MIGRATION_REPORT,
}


class RenamedShardStaleness(unittest.TestCase):
    """T32: a `missing_ref` from sealed evidence to a regenerated shard whose line-range name changed is
    staleness (the Q5 landing, 2026-11-05: its bucket grew 1 -> 3 and stopped the landing). Every other
    `missing_ref` keeps its class: a deleted unit, a missing non-shard path, a reference from a file that
    is not sealed evidence."""

    EVIDENCE = "Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
    OLD = "Plans/_shards/prd_planning_runtime_contracts/002-lines-201-235.md"
    NEW = "Plans/_shards/prd_planning_runtime_contracts/002-lines-201-237.md"
    OLD_SCHEMA = "Plans/_shards/prd_planning_runtime_contracts.schema/004-lines-601-637.md"
    NEW_SCHEMA = "Plans/_shards/prd_planning_runtime_contracts.schema/004-lines-601-646.md"

    def setUp(self):
        # T53: the base revision holds the old range names and the evidence; the working tree is the branch,
        # where regeneration renamed the shards
        self.root = Path(tempfile.mkdtemp(prefix="landing-renamed-shard-"))
        self.addCleanup(shutil.rmtree, self.root)
        self.manifest("prd_planning_runtime_contracts", [("001", "001-lines-1-200.md"), ("002", "002-lines-201-235.md")])
        self.manifest("prd_planning_runtime_contracts.schema", [("004", "004-lines-601-637.md")])
        evidence = self.root / self.EVIDENCE
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text("{}\n")
        git = lambda *a: subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)
        git("init", "--quiet", "--initial-branch=base")
        git("add", "-A")
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "base")
        git("tag", "base")
        for old in (self.OLD, self.OLD_SCHEMA):
            (self.root / old).unlink()
        self.manifest("prd_planning_runtime_contracts", [("001", "001-lines-1-200.md"), ("002", "002-lines-201-237.md")])
        self.manifest("prd_planning_runtime_contracts.schema", [("004", "004-lines-601-646.md")])
        self.context = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])

    def manifest(self, doc, shards):
        folder = self.root / "Plans" / "_shards" / doc
        folder.mkdir(parents=True, exist_ok=True)
        for stale in folder.glob("*.md"):
            stale.unlink()
        rows = []
        for shard_id, name in shards:
            (folder / name).write_text("shard\n")
            rows.append({"shard_id": shard_id, "path": f"Plans/_shards/{doc}/{name}", "split_rule": "line-count-200"})
        (folder / "manifest.json").write_text(json.dumps({"schema_id": "pm.plan_shards.manifest.v1", "shards": rows}))

    def ref(self, target, source=None):
        source = source or self.EVIDENCE
        return {"path": source, "artifact": target, "artifact_ref": target, "error": "missing_ref"}

    def stale(self, failure, context=None):
        return M.normalize("run-gates", "validate_evidence", failure, self.root, context or self.context)["stale"]

    def test_q5_renamed_line_range_shards_are_staleness(self):
        self.assertTrue(self.stale(self.ref(self.OLD)))
        self.assertTrue(self.stale(self.ref(self.OLD_SCHEMA)))

    def test_q5_bucket_growth_by_renamed_shards_does_not_stop_the_landing(self):
        unrelated = self.ref("Plans/_shards/gone_doc/001-lines-1-200.md")
        items = [M.normalize("audit-governance", "evidence", f, self.root, self.context) for f in (unrelated, self.ref(self.OLD), self.ref(self.OLD_SCHEMA))]
        name = M.bucket_of(items[0])
        self.assertTrue(all(M.bucket_of(item) == name for item in items))
        renamed = {name: sum(1 for item in items if item["stale"])}
        rows = M.grown_buckets({name: 3}, {name: 1}, renamed)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["stale"])
        self.assertEqual(M.blocking_items([], rows, []), [])
        # The same growth without the rename rule (the tool before T32) stopped the landing.
        self.assertFalse(M.grown_buckets({name: 3}, {name: 1})[0]["stale"])

    def test_growth_beyond_the_renamed_shards_still_stops_the_landing(self):
        name = M.bucket_of(M.normalize("audit-governance", "evidence", self.ref(self.OLD), self.root, self.context))
        rows = M.grown_buckets({name: 4}, {name: 1}, {name: 2})
        self.assertFalse(rows[0]["stale"])
        self.assertEqual(len(M.blocking_items([], rows, [])), 1)

    # T63 (REVIEW-etools-tb3-opus findings 7 and 8): the branch left the evidence file alone, in its commits read raw
    # and in the working tree, and the file is no symbolic link
    def test_clean_crlf_evidence_keeps_the_rename_excuse(self):
        evidence = self.root / self.EVIDENCE
        self._git("config", "core.autocrlf", "true")
        evidence.unlink()
        self._git("checkout-index", "--index", "--", self.EVIDENCE)
        self.assertEqual(evidence.read_bytes(), b"{}\r\n")
        self.assertEqual(self._git("status", "--porcelain", "--", self.EVIDENCE).stdout, b"")
        self.assertTrue(self.stale(self.ref(self.OLD)), self.context.why)
        self.assertNotIn(self.EVIDENCE, self.context.why)

    def test_filtered_blob_check_rejects_content_edits_even_when_status_is_clean(self):
        self._git("config", "core.autocrlf", "true")
        (self.root / self.EVIDENCE).write_bytes(b'{"edited": true}\r\n')
        real_git = self.context._git

        def hide_status(*args):
            if args[0] == "status":
                return subprocess.CompletedProcess(args, 0, stdout=b"")
            return real_git(*args)

        with patch.object(self.context, "_git", side_effect=hide_status):
            self.assertFalse(self.stale(self.ref(self.OLD)))
        self.assertEqual(self.context.why[self.EVIDENCE], "evidence differs from HEAD on disk")

    def test_an_uncommitted_edit_of_the_evidence_keeps_its_class(self):
        (self.root / self.EVIDENCE).write_text('{"edited": true}\n')
        self.assertFalse(self.stale(self.ref(self.OLD)))

    def test_an_untracked_evidence_file_keeps_its_class(self):
        fresh = "Plans/.evidence/fresh-run/evidence.json"
        (self.root / fresh).parent.mkdir(parents=True, exist_ok=True)
        (self.root / fresh).write_text("{}\n")
        self.assertFalse(self.stale(self.ref(self.OLD, source=fresh)))

    def test_an_evidence_symlink_keeps_its_class(self):
        real = self.root / "Plans/elsewhere.json"
        real.write_text("{}\n")
        link = self.root / "Plans/.evidence/linked/evidence.json"
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(real)
        git = lambda *a: subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)
        git("add", "Plans/elsewhere.json", "Plans/.evidence/linked/evidence.json")
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "link")
        context = M.RenameContext(self.root, "HEAD", [self.NEW, self.NEW_SCHEMA])
        self.assertFalse(self.stale(self.ref(self.OLD, source="Plans/.evidence/linked/evidence.json"), context))

    def test_a_non_ascii_evidence_path_the_branch_edited_keeps_its_class(self):
        name = "Plans/.evidence/\u00e9t\u00e9/evidence.json"
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("{}\n")
        git = lambda *a: subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)
        git("add", name)
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "evidence")
        git("tag", "evidence-base")
        target.write_text('{"edited": true}\n')
        git("add", name)
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "branch edit")
        touched = M.branch_paths(self.root, "evidence-base")
        self.assertIn(name, touched)
        context = M.RenameContext(self.root, "base", touched)
        self.assertFalse(self.stale(self.ref(self.OLD, source=name), context))

    # T88 (TOOLBATCH4 pre-check findings 5 to 7): a committed rename's old path is one of the branch's paths; files git
    # status does not report still lose the excuse; and the check never writes the index
    def _git(self, *a):
        return subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)

    def _commit(self, message):
        self._git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", message)

    def test_a_committed_rename_names_its_old_path_among_the_branch_paths(self):
        notes = self.root / "Plans/notes.md"
        notes.write_text("notes\n" * 40)
        self._git("add", "-A"); self._commit("notes")
        self._git("tag", "rename-base")
        self._git("mv", "Plans/notes.md", "Plans/notes-renamed.md"); self._commit("rename")
        touched = M.branch_paths(self.root, "rename-base")
        self.assertIn("Plans/notes.md", touched)
        self.assertIn("Plans/notes-renamed.md", touched)

    def test_an_ignored_untracked_evidence_file_keeps_its_class(self):
        (self.root / ".gitignore").write_text("coverage/\n")
        self._git("add", ".gitignore"); self._commit("ignore")
        fresh = "Plans/.evidence/coverage/evidence.json"
        (self.root / fresh).parent.mkdir(parents=True, exist_ok=True)
        (self.root / fresh).write_text("{}\n")
        context = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])
        self.assertFalse(self.stale(self.ref(self.OLD, source=fresh), context))
        self.assertIn(fresh, context.why)
        self.assertRegex(context.why[fresh], r"^evidence has working-tree changes: !! ")

    def test_an_excluded_untracked_evidence_file_keeps_its_class(self):
        (self.root / ".git/info").mkdir(parents=True, exist_ok=True)
        (self.root / ".git/info/exclude").write_text("Plans/.evidence/scratch/\n")
        fresh = "Plans/.evidence/scratch/evidence.json"
        (self.root / fresh).parent.mkdir(parents=True, exist_ok=True)
        (self.root / fresh).write_text("{}\n")
        self.assertFalse(self.stale(self.ref(self.OLD, source=fresh), M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])))

    def test_a_skip_worktree_edit_of_the_evidence_keeps_its_class(self):
        self._git("update-index", "--skip-worktree", self.EVIDENCE)
        (self.root / self.EVIDENCE).write_text('{"edited": true}\n')
        context = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])
        self.assertFalse(self.stale(self.ref(self.OLD), context))
        self.assertIn("skip-worktree", context.why[self.EVIDENCE])

    def test_an_assume_unchanged_edit_of_the_evidence_keeps_its_class(self):
        self._git("update-index", "--assume-unchanged", self.EVIDENCE)
        (self.root / self.EVIDENCE).write_text('{"edited": true}\n')
        context = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])
        self.assertFalse(self.stale(self.ref(self.OLD), context))
        self.assertIn("assume-unchanged", context.why[self.EVIDENCE])

    def test_the_untouched_evidence_still_keeps_the_excuse_and_the_index_is_not_written(self):
        index = self.root / ".git/index"
        os.utime(self.root / self.EVIDENCE, (1, 1))             # stale stat data: a plain git status would refresh the index
        before = (index.stat().st_mtime_ns, index.read_bytes())
        context = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA])
        self.assertTrue(self.stale(self.ref(self.OLD), context))
        self.assertEqual((index.stat().st_mtime_ns, index.read_bytes()), before)
        self.assertNotIn(self.EVIDENCE, context.why)

    def test_a_deleted_unit_is_not_staleness(self):
        # the document's manifest no longer holds shard 002 at all
        self.manifest("prd_planning_runtime_contracts", [("001", "001-lines-1-200.md")])
        self.assertFalse(self.stale(self.ref(self.OLD)))

    def test_a_missing_non_shard_path_is_not_staleness(self):
        self.assertFalse(self.stale(self.ref("Plans/prd_planning_runtime_contracts.md")))
        self.assertFalse(self.stale(self.ref("Plans/.plan_index/plan_units.jsonl")))

    def test_a_reference_from_a_file_that_is_not_sealed_evidence_is_not_staleness(self):
        self.assertFalse(self.stale(self.ref(self.OLD, source="Plans/plan_graph.json")))
        self.assertFalse(self.stale({"path": self.OLD, "error": "missing_ref"}))

    def test_a_renamed_slug_shard_is_not_a_line_range_rename(self):
        self.manifest("some_doc", [("013", "013-8.-testing-renamed.md")])
        self.assertFalse(self.stale(self.ref("Plans/_shards/some_doc/013-8.-testing.md")))

    def test_another_error_kind_keeps_its_class(self):
        failure = dict(self.ref(self.OLD), error="missing_artifact")
        self.assertFalse(self.stale(failure))

    # T53 (TOOLBATCH2 pre-check finding 9): the base revision and the branch's own edits.
    def test_p8_a_range_name_that_never_existed_is_not_staleness(self):
        # the ordinal 002 still exists, but 002-lines-1-99999.md was never a shard at the base
        self.assertFalse(self.stale(self.ref("Plans/_shards/prd_planning_runtime_contracts/002-lines-1-99999.md")))

    def test_p8_evidence_the_branch_edited_is_not_staleness(self):
        edited = M.RenameContext(self.root, "base", [self.NEW, self.NEW_SCHEMA, self.EVIDENCE])
        self.assertFalse(self.stale(self.ref(self.OLD), edited))

    def test_p6_a_source_path_that_leaves_the_evidence_folder_is_not_staleness(self):
        for source in ("Plans/.evidence/../x", "Plans/.evidence/./pm7/evidence.json", "Plans/.evidence//pm7/evidence.json",
                       "Plans/.evidence/pm7/../../plan_graph.json"):
            self.assertFalse(self.stale(self.ref(self.OLD, source=source)), source)

    def test_p6_a_target_path_that_is_not_in_its_normal_form_is_not_staleness(self):
        for target in ("Plans/_shards/prd_planning_runtime_contracts/./002-lines-201-235.md",
                       "Plans/_shards//prd_planning_runtime_contracts/002-lines-201-235.md"):
            self.assertFalse(self.stale(self.ref(target)), target)

    def test_without_a_base_the_rule_never_applies(self):
        self.assertFalse(M.normalize("run-gates", "validate_evidence", self.ref(self.OLD), self.root)["stale"])

    def test_the_base_lookup_is_real_git(self):
        self.assertTrue(self.context.existed_at_base(self.OLD))
        self.assertFalse(self.context.existed_at_base(self.NEW))
        self.assertFalse(M.RenameContext(self.root, "no-such-revision", []).existed_at_base(self.OLD))

    def assert_printed_and_exported(self, failure, context, stale):
        """Both aggregates must make the same decision before and after complete-export replacement."""
        failures = [failure] + [{"path": "Plans/Other.md", "error": "artifact_hash_stale", "artifact": f"shard-{n}"}
                                for n in range(101)]
        printed, counts, argv = [], {}, {}
        for check, subcheck, cap in (("run-gates", "validate_evidence", 50), ("audit-governance", "evidence", 100)):
            report = {"failures": [{"check": subcheck, "failures": failures[:cap]}],
                      subcheck: {"failures": len(failures)}}
            items, counted = M.extract(check, report, self.root, context)
            printed.extend(items)
            counts[check] = counted
            argv[check, subcheck] = ["validate-evidence"]
        result = {"report": {"failures": failures}, "elapsed_seconds": 0, "timed_out": False}
        with patch.object(M, "run_export", return_value=result):
            exported, decisions = M.key_from_exports(self.root, counts, {}, set(), argv, 600,
                                                      items=printed, context=context)
        self.assertEqual([row["case"] for row in decisions], ["keyed", "keyed"])
        for check, subcheck in argv:
            before = next(row for row in printed if (row["check"], row["subcheck"]) == (check, subcheck))
            after = exported[check, subcheck][0]
            for route, row in (("printed", before), ("exported", after)):
                with self.subTest(check=check, route=route):
                    self.assertEqual(row["stale"], stale)
                    bucket = M.bucket_of(row)
                    growth = M.grown_buckets({bucket: 2}, {bucket: 1}, {bucket: int(row["stale"])})
                    self.assertEqual(len(M.blocking_items([], growth, [])), 0 if stale else 1)
            self.assertEqual(before["key"], after["key"])

    def test_complete_exports_keep_the_same_rename_context_as_printed_rows(self):
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, True)

    def test_export_and_printed_paths_refuse_an_old_target_absent_at_base(self):
        self.assert_printed_and_exported(self.ref("Plans/_shards/prd_planning_runtime_contracts/002-lines-1-99999.md"),
                                         self.context, False)

    def test_export_and_printed_paths_refuse_evidence_edited_in_commits(self):
        self.assertTrue(self.context.left_alone(self.EVIDENCE))
        (self.root / self.EVIDENCE).write_text('{"edited": true}\n')
        self._git("add", "--", self.EVIDENCE)
        self._commit("edit evidence after context creation")
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        self.assertEqual(self.context.why[self.EVIDENCE], "the branch's commits changed it")

    def test_export_and_printed_paths_recheck_evidence_after_a_working_tree_edit(self):
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, True)
        (self.root / self.EVIDENCE).write_text('{"edited": true}\n')
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        self.assertIn("working-tree changes", self.context.why[self.EVIDENCE])

    def test_export_and_printed_paths_recheck_evidence_after_a_staged_edit(self):
        self.assertTrue(self.context.left_alone(self.EVIDENCE))
        original = (self.root / self.EVIDENCE).read_bytes()
        (self.root / self.EVIDENCE).write_bytes(original + b"\n")
        self._git("add", "--", self.EVIDENCE)
        (self.root / self.EVIDENCE).write_bytes(original)
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)

    def test_a_committed_evidence_rename_refuses_both_paths_with_rename_detection_configured(self):
        self.assertTrue(self.context.left_alone(self.EVIDENCE))
        self._git("config", "diff.renames", "true")
        self._git("mv", self.EVIDENCE, self.EVIDENCE + ".moved")
        self._commit("rename evidence")
        self.assertIn(self.EVIDENCE, M.branch_paths(self.root, "base"))
        with patch.object(self.context, "_git", wraps=self.context._git) as calls:
            self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        diffs = [call.args for call in calls.call_args_list if call.args[0] == "diff"]
        self.assertTrue(diffs)
        self.assertTrue(all("--no-renames" in args and "--no-ext-diff" in args for args in diffs))
        self.assertEqual(self.context.why[self.EVIDENCE], "the branch's commits changed it")

    def test_evidence_symlink_refuses_both_paths_with_the_explicit_diagnostic(self):
        self.assertTrue(self.context.left_alone(self.EVIDENCE))
        target = self.root / "Plans/elsewhere.json"
        target.write_bytes((self.root / self.EVIDENCE).read_bytes())
        (self.root / self.EVIDENCE).unlink()
        (self.root / self.EVIDENCE).symlink_to(target)
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        self.assertEqual(self.context.why[self.EVIDENCE], "evidence is or sits under a symbolic link")

    def test_evidence_parent_symlink_refuses_both_paths_with_the_explicit_diagnostic(self):
        self.assertTrue(self.context.left_alone(self.EVIDENCE))
        parent = (self.root / self.EVIDENCE).parent
        target = parent.with_name("moved-evidence")
        parent.rename(target)
        parent.symlink_to(target, target_is_directory=True)
        self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        self.assertEqual(self.context.why[self.EVIDENCE], "evidence is or sits under a symbolic link")

    def test_export_recording_without_context_never_excuses_a_rename(self):
        self.assert_printed_and_exported(self.ref(self.OLD), None, False)

    def test_a_failed_current_commit_lookup_refuses_both_paths(self):
        git = self.context._git
        def fail_diff(*args):
            return subprocess.CompletedProcess(args, 1, b"", b"failed") if args[0] == "diff" else git(*args)
        with patch.object(self.context, "_git", side_effect=fail_diff):
            self.assert_printed_and_exported(self.ref(self.OLD), self.context, False)
        self.assertEqual(self.context.why[self.EVIDENCE], "git diff failed")


class BaselineDiff(unittest.TestCase):
    def setUp(self):
        self.items, self.baseline = baseline_from(ALL_REPORTS)
        self.known, self.counts = M.baseline_index(self.baseline)

    def new_keys(self, items):
        out = []
        for item in items:
            fingerprints = self.known.get(M.bucket_of(item), set())
            if fingerprints is not None and item["key"].rsplit("|", 1)[1] not in fingerprints:
                out.append(item["key"])
        return out

    def test_the_baseline_is_a_schema_document_with_its_commit(self):
        self.assertEqual(self.baseline["schema_id"], "pm.landing_check.baseline.v1")
        self.assertEqual(self.baseline["commit"], "c0ffee")
        self.assertEqual(self.baseline["checks"]["run-gates"]["failure_total"], 45)

    def test_a_failure_already_in_the_baseline_is_not_new(self):
        self.assertEqual(self.new_keys(self.items), [])

    def test_a_failure_absent_from_the_baseline_is_new(self):
        arrival = dict(STALE_HASH, path="Plans/Decision_Log.md")
        items, _ = M.extract(
            "run-gates",
            {"failures": [{"check": "verify_spec_lock", "failures": [STALE_HASH, arrival]}], "checks": {}},
            CHECKOUT,
        )
        new = self.new_keys(items)
        self.assertEqual(len(new), 1)
        self.assertIn("Plans/Decision_Log.md", new[0])

    def test_the_same_failure_with_a_changed_hash_is_not_new(self):
        moved = dict(STALE_HASH, actual="e" * 64)
        items, _ = M.extract(
            "run-gates",
            {"failures": [{"check": "verify_spec_lock", "failures": [moved]}], "checks": {}},
            CHECKOUT,
        )
        self.assertEqual(self.new_keys(items), [])

    def test_a_bucket_over_the_cap_is_matched_by_count_only(self):
        many = [dict(SPAN_META, span_id=f"00-plans-index-S{n:04d}") for n in range(5)]
        items, baseline = baseline_from(
            {"plan-migration-validate": dict(MIGRATION_REPORT, failures=many)}, max_fingerprints=2
        )
        row = [r for r in baseline["buckets"] if r["error"] == SPAN_META["error"]][0]
        self.assertIsNone(row["fingerprints"])
        self.assertEqual(row["count"], 5)
        known, counts = M.baseline_index(baseline)
        # An unseen span inside a count-only bucket is not reported as a new key ...
        unseen, _ = M.extract(
            "plan-migration-validate",
            dict(MIGRATION_REPORT, failures=[dict(SPAN_META, span_id="00-plans-index-S9999")]),
            CHECKOUT,
        )
        self.assertIsNone(known[M.bucket_of(unseen[0])])
        # ... so growth in that bucket is what has to be caught, by the count.
        grown, _ = M.extract(
            "plan-migration-validate",
            dict(MIGRATION_REPORT, failures=many + [dict(SPAN_META, span_id="00-plans-index-S9999")]),
            CHECKOUT,
        )
        seen = {}
        for item in grown:
            seen[M.bucket_of(item)] = seen.get(M.bucket_of(item), 0) + 1
        risen = [name for name, count in seen.items() if count > counts.get(name, 0)]
        self.assertEqual(len(risen), 1)
        self.assertIn(SPAN_META["error"], risen[0])

    def test_a_bucket_the_baseline_never_saw_is_new_not_growth(self):
        """Its failures are already named one by one; counting the bucket too says it twice."""
        arrival = {"path": "Plans/Decision_Log.md", "error": "brand_new_error_kind"}
        items, _ = M.extract(
            "run-gates",
            {"failures": [{"check": "verify_spec_lock", "failures": [arrival]}], "checks": {}},
            CHECKOUT,
        )
        seen = {M.bucket_of(item): 1 for item in items}
        self.assertEqual(M.grown_buckets(seen, self.counts), [])
        self.assertEqual(len(self.new_keys(items)), 1)

    def test_a_bucket_that_grew_is_reported_with_both_counts(self):
        seen = {name: count + 2 for name, count in self.counts.items()}
        rows = M.grown_buckets(seen, self.counts)
        self.assertEqual(len(rows), len(self.counts))
        for row in rows:
            self.assertEqual(row["count"], row["baseline_count"] + 2)

    def test_a_bucket_that_shrank_is_not_growth(self):
        seen = {name: max(count - 1, 0) for name, count in self.counts.items()}
        self.assertEqual(M.grown_buckets(seen, self.counts), [])

    def test_growth_is_reported_for_a_count_only_bucket_too(self):
        """These three buckets are the ones with no fingerprints, so the count is the only signal."""
        many = [dict(SPAN_META, span_id=f"00-plans-index-S{n:04d}") for n in range(5)]
        _, baseline = baseline_from(
            {"plan-migration-validate": dict(MIGRATION_REPORT, failures=many)}, max_fingerprints=2)
        _, counts = M.baseline_index(baseline)
        bucket = next(name for name in counts if SPAN_META["error"] in name)
        self.assertIsNone(M.baseline_index(baseline)[0][bucket])
        self.assertEqual(M.grown_buckets({bucket: 6}, counts)[0]["count"], 6)
        self.assertEqual(M.grown_buckets({bucket: 5}, counts), [])

    def test_the_cap_is_inclusive(self):
        """A bucket of exactly max_fingerprints keeps them; one more and it is counted instead."""
        for size, enumerated in ((3, True), (4, False)):
            failures = [dict(SPAN_META, span_id=f"d-S{n:04d}") for n in range(size)]
            _, baseline = baseline_from(
                {"plan-migration-validate": dict(MIGRATION_REPORT, failures=failures)}, max_fingerprints=3)
            row = next(r for r in baseline["buckets"] if r["error"] == SPAN_META["error"])
            self.assertEqual(row["fingerprints"] is not None, enumerated, size)
            self.assertEqual(row["count"], size)

    def test_the_baseline_lists_its_buckets_and_fingerprints_in_order(self):
        _, baseline = baseline_from(ALL_REPORTS)
        names = [f"{r['check']}|{r['subcheck']}|{r['error']}|{r['path']}" for r in baseline["buckets"]]
        self.assertEqual(names, sorted(names))
        for row in baseline["buckets"]:
            if row["fingerprints"]:
                self.assertEqual(row["fingerprints"], sorted(row["fingerprints"]))

    def test_a_count_only_bucket_keeps_its_count_for_the_growth_check(self):
        """It has no fingerprints, so the count is the only thing standing between it and silence."""
        many = [dict(SPAN_META, span_id=f"d-S{n:04d}") for n in range(5)]
        _, baseline = baseline_from(
            {"plan-migration-validate": dict(MIGRATION_REPORT, failures=many)}, max_fingerprints=2)
        known, counts = M.baseline_index(baseline)
        bucket = next(name for name in counts if SPAN_META["error"] in name)
        self.assertIsNone(known[bucket])
        self.assertEqual(counts[bucket], 5)
        self.assertEqual(M.grown_buckets({bucket: 6}, counts), [
            {"bucket": bucket, "baseline_count": 5, "count": 6, "stale": True}])

    def test_a_bucket_under_the_cap_keeps_its_fingerprints(self):
        row = [r for r in self.baseline["buckets"] if r["error"] == "stale_hash"][0]
        self.assertIsInstance(row["fingerprints"], list)
        self.assertEqual(len(row["fingerprints"]), 1)

    def test_a_failure_that_went_away_is_reported_as_gone_not_as_new(self):
        fewer, _ = M.extract("plan-migration-validate", dict(MIGRATION_REPORT, failures=[SPAN_META]), CHECKOUT)
        seen = {M.bucket_of(item) for item in fewer}
        gone = sorted(set(self.counts) - seen)
        self.assertTrue(any(COVERAGE["error"] in name for name in gone))
        self.assertEqual(self.new_keys(fewer), [])

    def test_the_baseline_stays_small_and_deterministic(self):
        again = M.build_baseline(
            "c0ffee", "Plans/.plan_migration/run-017", list(reversed(self.items)),
            {c: M.extract(c, r, CHECKOUT)[1] for c, r in ALL_REPORTS.items()},
            {c: "fail" for c in ALL_REPORTS}, 200, [],
        )
        left = json.dumps({k: v for k, v in self.baseline.items() if k != "recorded_at_utc"}, sort_keys=True)
        right = json.dumps({k: v for k, v in again.items() if k != "recorded_at_utc"}, sort_keys=True)
        self.assertEqual(left, right)


class TheDecision(unittest.TestCase):
    """What stops a landing. This is the one line that decides it, so it gets its own fixtures."""

    def item(self, *, stale, on_branch_path=None):
        failure = STALE_HASH if stale else PATH_REF
        item = M.normalize("run-gates", "s", failure, CHECKOUT)
        return {**M.public(item), "branch_paths": [on_branch_path]} if on_branch_path else M.public(item)

    def test_a_new_off_branch_failure_that_is_not_staleness_does_not_stop_the_landing(self):
        """It names none of the branch's files, so the rule says push and report it."""
        new = [self.item(stale=False)]
        blocking = M.blocking_items([], [], [])
        self.assertEqual(blocking, [])
        self.assertEqual(M.exit_code(new, [], [], blocking), 1)

    def test_a_non_staleness_failure_on_the_branch_stops_the_landing(self):
        on_branch = [self.item(stale=False, on_branch_path="Plans/.plan_index/plan_units.jsonl")]
        blocking = M.blocking_items(on_branch, [], [])
        self.assertEqual(len(blocking), 1)
        self.assertEqual(M.exit_code(on_branch, [], [], blocking), 2)

    def test_staleness_on_the_branch_does_not_stop_the_landing(self):
        on_branch = [self.item(stale=True, on_branch_path="Plans/00-plans-index.md")]
        blocking = M.blocking_items(on_branch, [], [])
        self.assertEqual(blocking, [])
        self.assertEqual(M.exit_code(on_branch, [], [], blocking), 1)

    def test_nothing_reported_is_exit_zero(self):
        self.assertEqual(M.exit_code([], [], [], []), 0)

    def test_a_grown_bucket_that_is_not_staleness_stops_the_landing(self):
        grown = [{"bucket": "c|s|some_error|p", "baseline_count": 1, "count": 2, "stale": False}]
        blocking = M.blocking_items([], grown, [])
        self.assertEqual(len(blocking), 1)
        self.assertEqual(M.exit_code([], grown, [], blocking), 2)

    def test_a_grown_staleness_bucket_does_not_stop_the_landing(self):
        grown = [{"bucket": "c|s|stale_hash|p", "baseline_count": 1, "count": 2, "stale": True}]
        self.assertEqual(M.blocking_items([], grown, []), [])
        self.assertEqual(M.exit_code([], grown, [], []), 1)

    def test_a_rise_in_a_truncated_subcheck_stops_the_landing(self):
        """Above the print cap nothing is keyed, so the branch match cannot see what was added."""
        rows = [{"check": "run-gates", "subcheck": "validate_evidence", "baseline_reported": 1552,
                 "reported": 1553, "sampled": 50, "truncated": True}]
        blocking = M.blocking_items([], [], rows)
        self.assertEqual(len(blocking), 1)
        self.assertEqual(M.exit_code([], [], rows, blocking), 2)

    def test_every_cause_of_exit_two_is_named(self):
        item = self.item(stale=False, on_branch_path="Plans/.plan_index/plan_units.jsonl")
        bucket = {"bucket": "c|s|some_error|p", "baseline_count": 1, "count": 2, "stale": False}
        nonstale = {"bucket": "c|s|audit_closure_validator_error|p", "baseline_count": 67, "count": 67,
                    "stale": False, "baseline_nonstale_count": 3, "nonstale_count": 4}
        total = {"check": "run-gates", "subcheck": "validate_evidence", "baseline_reported": 1552,
                 "reported": 1553, "sampled": 50, "truncated": True}
        blocking = M.blocking_items([item, item], [bucket, nonstale], [total])
        names = M.blocking_names(blocking, ["the pages are not rebuilt", None])
        self.assertEqual(names, sorted([
            item["key"], item["key"], "c|s|some_error|p|grew from 1 to 2",
            "c|s|audit_closure_validator_error|p|grew from 67 to 67, not stale 3 to 4",
            "run-gates|validate_evidence|grew from 1552 to 1553", "the pages are not rebuilt"]))
        self.assertEqual(M.blocking_names([], [None, None]), [])

    def test_a_rise_in_a_subcheck_that_prints_everything_does_not(self):
        """Its failures are all keyed, so the ordinary new and on-branch rules already judged them."""
        rows = [{"check": "run-gates", "subcheck": "verify_spec_lock", "baseline_reported": 35,
                 "reported": 36, "sampled": 36, "truncated": False}]
        self.assertEqual(M.blocking_items([], [], rows), [])
        self.assertEqual(M.exit_code([], [], rows, []), 1)


class SubcheckTotals(unittest.TestCase):
    BASELINE = {
        "run-gates": {"failure_total": 1587, "subchecks": {
            "verify_spec_lock": {"reported": 35, "sampled": 35},
            "validate_evidence": {"reported": 1552, "sampled": 50},
        }},
    }

    def counts(self, **subchecks):
        return {"run-gates": subchecks}

    def test_a_rise_above_the_print_cap_is_reported_as_truncated(self):
        rows = M.grown_subchecks(
            self.counts(validate_evidence={"reported": 1600, "sampled": 50}), self.BASELINE)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["baseline_reported"], 1552)
        self.assertEqual(rows[0]["reported"], 1600)
        self.assertTrue(rows[0]["truncated"])

    def test_an_unchanged_total_is_not_reported(self):
        self.assertEqual(
            M.grown_subchecks(self.counts(validate_evidence={"reported": 1552, "sampled": 50}), self.BASELINE), [])

    def test_a_fallen_total_is_not_reported(self):
        self.assertEqual(
            M.grown_subchecks(self.counts(validate_evidence={"reported": 10, "sampled": 10}), self.BASELINE), [])

    def test_a_subcheck_the_baseline_never_saw_counts_from_zero(self):
        rows = M.grown_subchecks(self.counts(json_syntax={"reported": 2, "sampled": 2}), self.BASELINE)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["subcheck"], rows[0]["baseline_reported"], rows[0]["truncated"]), ("json_syntax", 0, False))

    def test_a_rise_in_a_fully_printed_subcheck_is_reported_but_not_truncated(self):
        rows = M.grown_subchecks(self.counts(verify_spec_lock={"reported": 36, "sampled": 36}), self.BASELINE)
        self.assertEqual([(r["subcheck"], r["truncated"]) for r in rows], [("verify_spec_lock", False)])

    def test_the_rows_are_ordered(self):
        rows = M.grown_subchecks(
            self.counts(validate_evidence={"reported": 1600, "sampled": 50},
                        aaa={"reported": 1, "sampled": 1},
                        verify_spec_lock={"reported": 40, "sampled": 40}),
            self.BASELINE)
        self.assertEqual([r["subcheck"] for r in rows], ["aaa", "validate_evidence", "verify_spec_lock"])


class BranchPathMatch(unittest.TestCase):
    def match(self, failure, paths, check="run-gates", subcheck="s"):
        item = M.normalize(check, subcheck, failure, CHECKOUT)
        return M.names_branch_path(item, M.path_tokens(paths), CHECKOUT)

    def test_the_path_field_matches(self):
        self.assertEqual(self.match(STALE_HASH, ["Plans/00-plans-index.md"]), ["Plans/00-plans-index.md"])

    def test_a_nested_field_matches(self):
        """The migration snapshot names the live document in doc_path, not in path."""
        failure = {
            "path": "Plans/.plan_migration/run-017/inventory.json",
            "error": "current_snapshot_live_sha256_mismatch",
            "doc_path": "Plans/External_Research.md",
        }
        self.assertEqual(self.match(failure, ["Plans/External_Research.md"]), ["Plans/External_Research.md"])

    def test_a_span_id_matches_the_document_it_belongs_to(self):
        """Coverage failures name the document only through its span ids."""
        self.assertEqual(
            self.match(COVERAGE, ["Plans/assistant-chat-design.md"]),
            ["Plans/assistant-chat-design.md"],
        )

    def test_a_span_id_does_not_match_a_different_document(self):
        self.assertEqual(self.match(COVERAGE, ["Plans/assistant-chat.md"]), [])

    def test_a_stem_that_is_the_tail_of_another_stem_does_not_match(self):
        """The opening quote: without it `chat-design` matches `assistant-chat-design-S0001`."""
        self.assertEqual(self.match(COVERAGE, ["Plans/chat-design.md"]), [])

    def test_a_span_id_with_more_after_its_number_does_not_match(self):
        """The closing quote: without it `...-S0001` matches `...-S0001-draft`."""
        failure = dict(COVERAGE, span_id="assistant-chat-design-S0001-draft")
        self.assertEqual(self.match(failure, ["Plans/assistant-chat-design.md"]), [])

    def test_a_longer_name_that_begins_with_a_touched_path_does_not_match(self):
        """A file whose name only starts with a touched path is a different file."""
        for other in ("Plans/.plan_index/plan_units.jsonl_backup",
                      "Plans/.plan_index/plan_units.jsonl2",
                      "Plans/.plan_index/plan_units.jsonl/part-1"):
            failure = {"path": other, "error": "stale_hash"}
            self.assertEqual(self.match(failure, ["Plans/.plan_index/plan_units.jsonl"]), [], other)

    def test_a_location_inside_a_touched_file_does_match(self):
        """implementation-readiness failures point into a file: Plans/x.json:families[107]."""
        failure = {"path": "Plans/storage_value_registry.json:families[107]",
                   "error": "storage_value_secret_material_key"}
        self.assertEqual(
            self.match(failure, ["Plans/storage_value_registry.json"]),
            ["Plans/storage_value_registry.json"],
        )

    def test_a_failure_that_names_nothing_on_the_branch_does_not_match(self):
        self.assertEqual(self.match(SPAN_META, ["scripts/pm-landing-check.py"]), [])

    def test_a_document_named_only_inside_a_measured_value_still_matches(self):
        """The key drops actual/expected, but the branch match reads the failure as it came:
        current_snapshot_batch_doc_set_not_exactly_once names its documents only in those lists."""
        failure = {
            "path": "Plans/.plan_migration/run-017/batch_report.jsonl",
            "error": "current_snapshot_batch_doc_set_not_exactly_once",
            "expected": ["Plans/00-plans-index.md", "Plans/Decision_Log.md"],
            "actual": ["Plans/00-plans-index.md"],
        }
        item = M.normalize("plan-migration-validate", "", failure, CHECKOUT)
        self.assertEqual(item["fields"]["expected"], "<list>")
        self.assertEqual(self.match(failure, ["Plans/Decision_Log.md"]), ["Plans/Decision_Log.md"])

    def test_the_printed_item_carries_no_private_fields(self):
        item = M.normalize("run-gates", "s", STALE_HASH, CHECKOUT)
        self.assertIn("_raw", item)
        self.assertNotIn("_raw", M.public(item))
        self.assertEqual(set(M.public(item)), {"key", "check", "subcheck", "error", "path", "fields", "stale"})

    def test_a_touched_script_is_matched_by_its_own_path(self):
        failure = {"path": "Plans/.plan_index/plan_units.jsonl", "error": "implementation_surface_missing_or_untyped",
                   "implementation_surface": "scripts/pm-landing-check.py"}
        self.assertEqual(self.match(failure, ["scripts/pm-landing-check.py"]), ["scripts/pm-landing-check.py"])

    def test_branch_paths_reports_a_bad_revision_instead_of_returning_nothing(self):
        with self.assertRaises(RuntimeError):
            M.branch_paths(ROOT, "no-such-revision-cafebabe")


class EndToEnd(unittest.TestCase):
    """Drive main() itself, with the three checks stubbed and a real git repository underneath.

    Everything above tests a helper. Mutation testing showed that a helper suite cannot see a
    regression in main's own wiring: dropping the count-only guard, never returning 2, counting
    off-branch items as blocking and reversing the resolved set all left the suite green. These
    exercise the wiring.
    """

    SPAN = dict(SPAN_META)
    OFF_BRANCH_NEW = {"path": "Plans/Glossary.md", "error": "brand_new_kind"}
    ON_BRANCH_NEW = {"path": "Plans/Touched.md", "error": "brand_new_kind"}

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name)
        self.module = load_module()
        self.module.SHARED_READINESS_AUDIT_ROOT = self.repo / "no-shared-audit"
        # The fixture repo is its own shared checkout, so the ignored-input guard has nothing to miss.
        self.module.SHARED_CHECKOUT = self.repo
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        (self.repo / "Plans").mkdir()
        (self.repo / "Plans" / "Base.md").write_text("base\n", encoding="utf-8")
        self.git("add", "Plans/Base.md")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.reports = {}

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True, check=True).stdout

    def touch(self, name):
        self.touch_path(f"Plans/{name}")

    def touch_path(self, rel):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(path.read_text(encoding="utf-8") + "x\n" if path.exists() else "x\n", encoding="utf-8")
        self.git("add", rel)
        self.git("commit", "-qm", rel)

    def write_index(self, owners):
        index = self.repo / M.PLAN_UNITS_INDEX
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text("".join(
            json.dumps({"plan_unit_id": unit, "owner_doc": owner}) + "\n" for unit, owner in owners.items()
        ), encoding="utf-8")
        self.git("add", M.PLAN_UNITS_INDEX)
        self.git("commit", "-qm", "index")

    def stub_checks(self, gates_failures, migration_failures, gates_reported=None, root_in_failure=False):
        """Stand in for the three subprocess runs, so a test costs milliseconds, not ten minutes.

        `root_in_failure` reproduces what a crashing validator really emits: a traceback quoting the
        absolute path of the checkout it ran in.
        """
        sampled = len(gates_failures) + (1 if root_in_failure else 0)
        reported = sampled if gates_reported is None else gates_reported
        def build(root):
            rows = list(gates_failures)
            if root_in_failure:
                rows.append({"error": "invalid_validator_output",
                             "output": f"FileNotFoundError: '{root}/tests/fixtures/pm7_shared/x.json'"})
            return rows
        reports = {
            "run-gates": {
                "check": "run-gates", "status": "fail" if gates_failures or root_in_failure else "pass",
                "failures": [{"check": "verify_spec_lock", "failures": gates_failures}] if gates_failures or root_in_failure else [],
                "checks": {"verify_spec_lock": {"status": "fail", "failures": reported}},
            },
            "audit-governance": {"check": "audit-governance", "status": "pass", "failures": []},
            "plan-migration-validate": {
                "status": "fail" if migration_failures else "pass", "failures": list(migration_failures)},
        }
        def run_check(name, root, run_dir, timeout, jobs=1, env=None, supports_jobs=True):
            report = json.loads(json.dumps(reports[name]))
            if name == "run-gates" and report["failures"]:
                report["failures"][0]["failures"] = build(root)
            return report
        self.module.run_check = run_check
        self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
        self.module.target_readiness_snapshot_support = lambda root: True
        self.module.target_closure_export_support = lambda root: True

    def run_main(self, *argv):
        import io, contextlib
        out, err = io.StringIO(), io.StringIO()
        argv = list(argv)
        if "--jobs" not in argv:
            # The stubbed checks cost milliseconds; the serial path is the one the fixtures describe.
            argv = ["--jobs", "1", *argv]
        sys.argv = ["pm-landing-check.py", "--root", str(self.repo), *argv]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.module.main()
        self.stderr = err.getvalue()
        return code, out.getvalue()

    def record(self, *argv):
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json", *argv)
        self.assertEqual(code, 0, out)
        return json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))

    def compare(self, *argv):
        return self.run_main("--base", self.base, "--baseline", "baseline.json", *argv)

    def test_a_tree_that_matches_its_baseline_exits_zero(self):
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        self.assertIn("Nothing to report", out)

    def test_a_new_failure_that_names_no_branch_file_exits_one(self):
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.stub_checks([STALE_HASH, self.OFF_BRANCH_NEW], [self.SPAN])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("New since the baseline: 1", out)
        self.assertIn("Naming a path this branch touches: 0", out)
        self.assertIn("Nothing reported stops the landing", out)

    def test_a_non_staleness_failure_on_a_branch_file_exits_two(self):
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.stub_checks([STALE_HASH, self.ON_BRANCH_NEW], [self.SPAN])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("Naming a path this branch touches: 1", out)
        self.assertIn("the baseline does not excuse", out)

    def commit_pointer(self, run="run-017", refreshed=0, run_path=None):
        rel = "Plans/.plan_migration/current_run.json"
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"run_id": run, "run_path": run_path or f"Plans/.plan_migration/{run}",
                                    "refreshed": refreshed}) + "\n", encoding="utf-8")
        self.git("add", rel)
        self.git("commit", "-qm", f"point at {run}")

    def start_at_pointer(self, run="run-017"):
        self.commit_pointer(run)
        self.base = self.git("rev-parse", "HEAD").strip()

    def test_a_working_tree_pointer_edit_does_not_move_the_snapshot_backstop(self):
        real_current_run_dir = self.module.current_run_dir
        self.start_at_pointer()
        rel = "Plans/.plan_migration/run-017/inventory.json"
        row = {"path": rel, "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        self.module.current_run_dir = real_current_run_dir
        self.record()
        self.touch_path(rel)
        self.stub_checks([], [row])
        self.module.current_run_dir = real_current_run_dir
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        pointer = self.repo / "Plans/.plan_migration/current_run.json"
        pointer.write_text(json.dumps({"run_id": "run-018", "run_path": "Plans/.plan_migration/run-018"}) + "\n",
                           encoding="utf-8")
        self.assertEqual(self.module.current_run_dir(self.repo), "Plans/.plan_migration/run-018")
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_a_run_dir_override_does_not_move_the_snapshot_backstop(self):
        self.start_at_pointer()
        row = {
            "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
            "error": "historical_successor_terminal_current_snapshot_invalid",
            "historical_run_id": "pds-20260611-002-atomize-planunits",
            "terminal_run_id": "run-017",
            "terminal_failure_count": 1,
            "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
        }
        self.stub_checks([row], [])
        self.record()
        self.touch_path("Plans/.plan_migration/run-017/inventory.json")
        self.stub_checks([row], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        code, out = self.compare("--run-dir", "Plans/.plan_migration/run-002")
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_a_baseline_only_follow_up_with_a_surviving_current_run_exact_mismatch_exits_two(self):
        self.commit_pointer()
        self.base = self.git("rev-parse", "HEAD").strip()
        row = {"path": "Plans/.plan_migration/run-017/inventory.json",
               "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.assertEqual(self.git("diff", "--name-only", f"{self.base}..HEAD").split(), [self.module.DEFAULT_BASELINE])
        self.stub_checks([], [row])
        code, out = self.compare("--json")
        self.assertEqual((code, [(named["error"], named["branch_paths"]) for named in json.loads(out)["on_branch"]]),
                         (2, [("current_snapshot_inventory_json_exact_mismatch", [self.module.DEFAULT_BASELINE])]), out)

    HISTORICAL_LAG = {
        "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
        "error": "historical_successor_terminal_current_snapshot_invalid",
        "historical_run_id": "pds-20260611-002-atomize-planunits",
        "terminal_run_id": "run-017",
        "terminal_failure_count": 1,
        "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
    }
    EXACT_LAG = {"path": "Plans/.plan_migration/run-017/inventory.json",
                 "error": "current_snapshot_inventory_json_exact_mismatch",
                 "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}

    POINTER_INVALID = {"path": "Plans/.plan_migration/current_run.json",
                       "error": "current_snapshot_current_run_pointer_invalid", "field": "run_path",
                       "expected": "Plans/.plan_migration/run-017", "actual": "Plans/.plan_migration/run-018"}

    def carried_rows_under_an_inconsistent_pointer(self, gates_rows, migration_rows):
        self.start_at_pointer()
        self.stub_checks(gates_rows, migration_rows)
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.commit_pointer(refreshed=1, run_path="Plans/.plan_migration/run-018")
        self.stub_checks(gates_rows, [*migration_rows, self.POINTER_INVALID])
        return self.compare()

    def test_a_carried_historical_successor_under_an_inconsistent_committed_pointer_exits_two(self):
        code, out = self.carried_rows_under_an_inconsistent_pointer([self.HISTORICAL_LAG], [])
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)
        self.assertIn("names run_id run-017 but run_path 'Plans/.plan_migration/run-018'", out)

    def test_a_carried_exact_mismatch_under_an_inconsistent_committed_pointer_exits_two(self):
        code, out = self.carried_rows_under_an_inconsistent_pointer([], [self.EXACT_LAG])
        self.assertEqual(code, 2, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)
        self.assertIn("names run_id run-017 but run_path 'Plans/.plan_migration/run-018'", out)

    def test_an_inconsistent_committed_pointer_alone_stops_a_follow_up_but_not_a_plan_edit(self):
        code, out = self.carried_rows_under_an_inconsistent_pointer([], [])
        self.assertEqual(code, 2, out)
        self.assertIn("names run_id run-017 but run_path 'Plans/.plan_migration/run-018'", out)
        self.base = self.git("rev-parse", "HEAD").strip()
        self.stub_checks([], [self.POINTER_INVALID])
        self.record()
        self.touch_path("Plans/Touched.md")
        self.stub_checks([], [self.POINTER_INVALID])
        code, out = self.compare()
        self.assertNotEqual(code, 2, out)
        self.assertNotIn("names run_id run-017 but run_path", out)

    def test_a_trailing_slash_committed_run_path_alone_stops_a_follow_up(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.commit_pointer(refreshed=1, run_path="Plans/.plan_migration/run-017/")
        self.stub_checks([], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("names run_id run-017 but run_path 'Plans/.plan_migration/run-017/'", out)

    def test_a_deleted_committed_pointer_alone_stops_a_follow_up_with_an_explicit_run_dir(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        (self.repo / "Plans/.plan_migration/current_run.json").unlink()
        self.git("add", "-A")
        self.git("commit", "-qm", "delete current run pointer")
        self.stub_checks([], [])
        code, out = self.compare("--run-dir", "Plans/.plan_migration/run-017")
        self.assertEqual(code, 2, out)
        self.assertIn("Plans/.plan_migration/current_run.json is absent", out)

    def test_a_deleted_committed_pointer_alone_stops_a_follow_up_without_a_run_dir(self):
        real_current_run_dir = self.module.current_run_dir
        self.start_at_pointer()
        self.stub_checks([], [])
        self.module.current_run_dir = real_current_run_dir
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        (self.repo / "Plans/.plan_migration/current_run.json").unlink()
        self.git("add", "-A")
        self.git("commit", "-qm", "delete current run pointer")
        self.stub_checks([], [])
        self.module.current_run_dir = real_current_run_dir
        code, out = self.compare()
        self.assertEqual(code, 3, out)
        self.assertIn("Plans/.plan_migration/current_run.json is absent", out)
        self.assertIn("rewrite the pointer with snapshot-current", out)
        json_code, json_out = self.compare("--json")
        self.assertEqual(json_code, 3, json_out + self.stderr)
        self.assertEqual(json_out, "")
        self.assertIn("Plans/.plan_migration/current_run.json is absent", self.stderr)
        self.assertIn("rewrite the pointer with snapshot-current", self.stderr)

    def test_a_baseline_only_follow_up_with_a_surviving_carried_historical_successor_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([self.HISTORICAL_LAG], [])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.stub_checks([self.HISTORICAL_LAG], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_a_baseline_only_follow_up_with_both_lag_rows_new_since_the_baseline_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.stub_checks([self.HISTORICAL_LAG], [self.EXACT_LAG])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_a_snapshot_follow_up_with_a_surviving_carried_historical_successor_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([self.HISTORICAL_LAG], [])
        self.record()
        self.touch_path(self.module.DEFAULT_BASELINE)
        self.commit_pointer(refreshed=1)
        self.stub_checks([self.HISTORICAL_LAG], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_a_current_snapshot_exact_mismatch_on_a_branch_snapshot_file_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        rel = "Plans/.plan_migration/run-017/inventory.json"
        self.touch_path(rel)
        row = {"path": rel, "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_a_historical_successor_invalid_for_a_branch_snapshot_run_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path("Plans/.plan_migration/run-017/inventory.json")
        self.commit_pointer(refreshed=1)
        row = {
            "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
            "error": "historical_successor_terminal_current_snapshot_invalid",
            "historical_run_id": "pds-20260611-002-atomize-planunits",
            "terminal_run_id": "run-017",
            "terminal_failure_count": 1,
            "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
        }
        self.stub_checks([row], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_a_historical_successor_invalid_for_an_untouched_run_still_exits_one(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path("Plans/Touched.md")
        row = {
            "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
            "error": "historical_successor_terminal_current_snapshot_invalid",
            "historical_run_id": "pds-20260611-002-atomize-planunits",
            "terminal_run_id": "run-017",
            "terminal_failure_count": 1,
            "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
        }
        self.stub_checks([row], [])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_a_surviving_exact_mismatch_in_a_refreshed_baseline_exits_two(self):
        self.start_at_pointer()
        rel = "Plans/.plan_migration/run-017/inventory.json"
        row = {"path": rel, "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        self.record()
        self.touch_path(rel)
        self.stub_checks([], [row])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_a_surviving_historical_successor_in_a_refreshed_baseline_exits_two(self):
        self.start_at_pointer()
        row = {
            "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
            "error": "historical_successor_terminal_current_snapshot_invalid",
            "historical_run_id": "pds-20260611-002-atomize-planunits",
            "terminal_run_id": "run-017",
            "terminal_failure_count": 1,
            "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
        }
        self.stub_checks([row], [])
        self.record()
        self.touch_path("Plans/.plan_migration/run-017/inventory.json")
        self.commit_pointer(refreshed=1)
        self.stub_checks([row], [])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_an_exact_mismatch_on_an_artifact_the_follow_up_did_not_rewrite_exits_two(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path("Plans/.plan_migration/run-017/other.json")
        self.commit_pointer(refreshed=1)
        row = {"path": "Plans/.plan_migration/run-017/inventory.json",
               "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_an_exact_mismatch_without_any_plan_migration_touch_still_exits_one(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path("Plans/Touched.md")
        row = {"path": "Plans/.plan_migration/run-017/inventory.json",
               "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_an_exact_mismatch_for_a_non_current_run_on_its_touched_artifact_exits_one(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        rel = "Plans/.plan_migration/run-016/inventory.json"
        self.touch_path(rel)
        row = {"path": rel, "error": "current_snapshot_inventory_json_exact_mismatch",
               "expected_sha256": "a" * 64, "actual_sha256": "b" * 64}
        self.stub_checks([], [row])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("current_snapshot_inventory_json_exact_mismatch", out)

    def test_a_historical_successor_for_a_non_current_run_on_its_touched_dir_exits_one(self):
        self.start_at_pointer()
        self.stub_checks([], [])
        self.record()
        self.touch_path("Plans/.plan_migration/run-016/inventory.json")
        row = {
            "path": "Plans/.plan_migration/pds-20260611-002-atomize-planunits/final_validation_summary.json",
            "error": "historical_successor_terminal_current_snapshot_invalid",
            "historical_run_id": "pds-20260611-002-atomize-planunits",
            "terminal_run_id": "run-016",
            "terminal_failure_count": 1,
            "terminal_failure_errors": ["current_snapshot_inventory_json_exact_mismatch"],
        }
        self.stub_checks([row], [])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("historical_successor_terminal_current_snapshot_invalid", out)

    def test_staleness_on_a_branch_file_exits_one_and_is_counted_by_kind(self):
        self.stub_checks([dict(STALE_HASH, path="Plans/Touched.md")], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("Naming a path this branch touches: 1", out)
        self.assertIn("stale_hash", out)
        self.assertIn("excused as governance staleness, by kind", out)

    def test_growth_inside_a_count_only_bucket_is_caught(self):
        many = [dict(self.SPAN, span_id=f"d-S{n:04d}") for n in range(5)]
        self.stub_checks([STALE_HASH], many)
        baseline = self.record("--max-fingerprints", "2")
        row = next(r for r in baseline["buckets"] if r["error"] == self.SPAN["error"])
        self.assertIsNone(row["fingerprints"])
        self.touch("Touched.md")
        self.stub_checks([STALE_HASH], many + [dict(self.SPAN, span_id="d-S9999")])
        code, out = self.compare()
        self.assertIn("New since the baseline: 0", out)  # the bucket is matched by count, not by key
        self.assertIn("Checks whose failure count rose: 1", out)
        self.assertIn("5 -> 6", out)
        self.assertEqual(code, 1, out)  # current_snapshot_ is staleness, so it does not block

    def test_a_count_only_bucket_does_not_flood_the_new_list(self):
        """Every span inside it is unknown by key; only the count may speak."""
        many = [dict(self.SPAN, span_id=f"d-S{n:04d}") for n in range(5)]
        self.stub_checks([STALE_HASH], many)
        self.record("--max-fingerprints", "2")
        self.touch("Touched.md")
        swapped = many[:-1] + [dict(self.SPAN, span_id="d-S8888")]
        self.stub_checks([STALE_HASH], swapped)
        code, out = self.compare()
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Checks whose failure count rose: 0", out)
        self.assertEqual(code, 0, out)

    def test_a_rise_above_a_print_cap_is_caught_and_blocks(self):
        self.stub_checks([STALE_HASH], [self.SPAN], gates_reported=1552)
        self.record()
        self.touch("Touched.md")
        self.stub_checks([STALE_HASH], [self.SPAN], gates_reported=1553)
        code, out = self.compare()
        self.assertIn("Subchecks reporting more failures than the baseline: 1", out)
        self.assertIn("1552 -> 1553", out)
        self.assertIn("cannot be matched", out)
        self.assertEqual(code, 2, out)

    def test_a_failure_that_went_away_is_resolved_not_new(self):
        self.stub_checks([STALE_HASH, self.OFF_BRANCH_NEW], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.stub_checks([STALE_HASH], [self.SPAN])
        code, out = self.compare()
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Gone since the baseline (nothing to do): 1", out)
        self.assertEqual(code, 0, out)

    def test_the_json_mode_carries_the_totals_a_wrapper_needs(self):
        self.stub_checks([STALE_HASH], [self.SPAN], gates_reported=1552)
        self.record()
        self.touch("Touched.md")
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(report["checks"]["run-gates"]["failure_total"], 1552)
        self.assertEqual(report["checks"]["run-gates"]["baseline_failure_total"], 1552)
        self.assertEqual(report["checks"]["run-gates"]["subchecks"]["verify_spec_lock"],
                         {"reported": 1552, "sampled": 1})
        for key in ("new", "on_branch", "grown_buckets", "grown_subchecks", "excused_by_kind", "resolved_buckets",
                    "changed_on_branch"):
            self.assertIn(key, report)
        self.assertNotIn("_raw", out)
        self.assertEqual(code, 0, out)

    def test_two_checkouts_produce_the_same_keys(self):
        """A validator traceback names the tree it ran in. Record in one checkout, compare in
        another: the failure is the same failure, so it must not read as new."""
        self.stub_checks([STALE_HASH], [self.SPAN], root_in_failure=True)
        self.record()
        self.touch("Touched.md")
        # A sibling name that does not start with the first checkout's path, so the assertNotIn below cannot
        # match the second checkout's own paths (seen on macOS, where /var resolves to /private/var).
        other = Path(self.scratch.name).parent / ("second-" + Path(self.scratch.name).name)
        shutil.copytree(self.repo, other)
        self.addCleanup(shutil.rmtree, other, True)
        code, out = self.run_main("--base", self.base, "--baseline", "baseline.json", "--root", str(other))
        self.assertIn("New since the baseline: 0", out)
        self.assertEqual(code, 0, out)
        self.assertNotIn(str(self.repo), out)

    def test_sample_churn_in_a_truncated_subcheck_is_not_new(self):
        """The rows printed changed; nothing was added or removed. The control is the total, which
        did not move, so the run has nothing to say."""
        self.stub_checks([STALE_HASH], [self.SPAN], gates_reported=1552)
        self.record()
        self.touch("Touched.md")
        churned = dict(STALE_HASH, path="Plans/SomeOther.md")
        self.stub_checks([churned], [self.SPAN], gates_reported=1552)
        code, out = self.compare()
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Gone since the baseline (nothing to do): 0", out)
        self.assertIn("compared by their total only", out)
        self.assertEqual(code, 0, out)

    def test_the_same_churn_in_a_fully_printed_subcheck_is_new(self):
        """The control for the control: where every failure is printed, a row that was not there
        before really is a new failure."""
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.stub_checks([dict(STALE_HASH, path="Plans/SomeOther.md")], [self.SPAN])
        code, out = self.compare()
        self.assertIn("New since the baseline: 1", out)
        self.assertEqual(code, 1, out)

    def test_a_churned_row_that_names_a_branch_file_is_still_reported(self):
        """Being compared by total does not take the sample out of the branch match. The baseline
        printed 1 of 1552 and this run reports the same total, so T272 makes the churned row
        unknown-pre-existing rather than blocking: it is still named, and exits 1."""
        self.stub_checks([STALE_HASH], [self.SPAN], gates_reported=1552)
        self.record()
        self.touch("Touched.md")
        self.stub_checks([dict(self.ON_BRANCH_NEW, path="Plans/Touched.md")], [self.SPAN], gates_reported=1552)
        code, out = self.compare()
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Naming a path this branch touches: 1", out)
        self.assertIn("[unknown-pre-existing] run-gates/verify_spec_lock  brand_new_kind  Plans/Touched.md", out)
        self.assertEqual(code, 1, out)

    def test_a_regenerated_index_row_for_an_untouched_unit_does_not_stop_the_landing(self):
        self.write_index({"ATS-020": "Plans/Untouched.md"})
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.touch_path("Plans/.plan_index/plan_units.jsonl")
        self.stub_checks([STALE_HASH, INDEX_FAILURE], [self.SPAN])
        code, out = self.compare()
        self.assertIn("Naming a path this branch touches: 0", out)
        self.assertIn("regenerated files are matched on the units they name", out)
        self.assertEqual(code, 1, out)  # new, but on none of the branch's files

    def test_a_regenerated_index_row_for_a_touched_unit_does(self):
        self.write_index({"ATS-020": "Plans/Touched.md"})
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.record()
        self.touch("Touched.md")
        self.touch_path("Plans/.plan_index/plan_units.jsonl")
        self.stub_checks([STALE_HASH, INDEX_FAILURE], [self.SPAN])
        code, out = self.compare()
        self.assertIn("Naming a path this branch touches: 1", out)
        self.assertEqual(code, 2, out)

    def test_a_sparse_worktree_is_refused_before_anything_runs(self):
        """A dry run on a worktree without Concepts and tests produced three blocking items and 76
        new failures that were all the absent cone. None of them was about the branch."""
        ran = []
        self.stub_checks([STALE_HASH], [self.SPAN])
        inner = self.module.run_check
        self.module.run_check = lambda *a, **k: (ran.append(1), inner(*a, **k))[1]
        self.module.sparse_paths = lambda root: ["Plans", "scripts"]
        code, out = self.compare()
        self.assertEqual(code, 3)
        self.assertEqual(ran, [])
        self.assertEqual(out, "")
        self.assertIn("this worktree is sparse, limited to: Plans, scripts", self.stderr)
        self.assertIn("git sparse-checkout disable", self.stderr)
        self.assertIn("--allow-sparse", self.stderr)

    def test_recording_a_baseline_on_a_sparse_worktree_is_refused_too(self):
        """A baseline taken on a partial tree would bake the absent cone into every later landing."""
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.module.sparse_paths = lambda root: ["Plans"]
        code, _ = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3)
        self.assertFalse((self.repo / "baseline.json").exists())

    def test_allow_sparse_runs_it_anyway(self):
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.module.sparse_paths = lambda root: ["Plans"]
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json", "--allow-sparse")
        self.assertEqual(code, 0, self.stderr)
        self.touch("Touched.md")
        code, out = self.compare("--allow-sparse")
        self.assertEqual(code, 0, out)
        self.assertIn("Nothing to report", out)

    def test_a_whole_worktree_is_not_refused(self):
        self.stub_checks([STALE_HASH], [self.SPAN])
        self.assertEqual(self.module.sparse_paths(self.repo), [])
        code, _ = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0)

    def test_a_missing_baseline_stops_before_running_anything(self):
        ran = []
        self.stub_checks([], [])
        inner = self.module.run_check
        self.module.run_check = lambda *a, **k: (ran.append(1), inner(*a, **k))[1]
        code, _ = self.compare()
        self.assertEqual(code, 3)
        self.assertEqual(ran, [])


class DerivedFilesAreMatchedOnUnits(unittest.TestCase):
    """A branch that edits one owner document regenerates every shard and index row in the
    repository. Matching on those paths made a failure about a unit the branch never opened stop its
    landing: the author's own second trial matched 14 of them on plan_units.jsonl."""

    TOUCHED = [
        "Plans/Bootstrap_Planning_Migration.md",
        "Plans/_shards/decision_log/003-entries.md",
        "Plans/.plan_index/plan_units.jsonl",
        "scripts/pm-landing-check.py",
    ]

    def test_the_derived_paths_are_taken_out_of_the_touched_set(self):
        direct, derived = M.split_touched(self.TOUCHED)
        self.assertEqual(direct, ["Plans/Bootstrap_Planning_Migration.md", "scripts/pm-landing-check.py"])
        self.assertEqual(derived, ["Plans/_shards/decision_log/003-entries.md",
                                   "Plans/.plan_index/plan_units.jsonl"])

    def test_an_index_row_for_a_unit_the_branch_never_edited_does_not_match(self):
        """The control: with plan_units.jsonl still in the touched set this failure matched."""
        item = M.normalize("run-gates", "lint_path_refs", INDEX_FAILURE, CHECKOUT)
        direct, _ = M.split_touched(self.TOUCHED)
        self.assertEqual(M.names_branch_path(item, M.path_tokens(direct), CHECKOUT, {"OTH-001": "Plans/Other.md"}), [])
        # the regression this fixes, shown rather than described:
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(self.TOUCHED), CHECKOUT),
            ["Plans/.plan_index/plan_units.jsonl"],
        )

    def test_an_index_row_for_a_unit_of_a_touched_document_does_match(self):
        item = M.normalize("run-gates", "lint_path_refs", INDEX_FAILURE, CHECKOUT)
        direct, _ = M.split_touched(self.TOUCHED)
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(direct), CHECKOUT,
                                {"ATS-020": "Plans/Bootstrap_Planning_Migration.md"}),
            ["Plans/Bootstrap_Planning_Migration.md"],
        )

    def test_a_shard_failure_is_narrowed_the_same_way_as_an_index_failure(self):
        """Both derived prefixes, not just the index: shards are regenerated whole too."""
        failure = {"path": "Plans/_shards/decision_log/003-entries.md", "error": "shard_body_mismatch",
                   "plan_unit_id": "ATS-020"}
        item = M.normalize("run-gates", "check_shards", failure, CHECKOUT)
        direct, _ = M.split_touched(self.TOUCHED)
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(direct), CHECKOUT, {"OTH-001": "Plans/Other.md"}), [])
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(direct), CHECKOUT,
                                {"ATS-020": "Plans/Bootstrap_Planning_Migration.md"}),
            ["Plans/Bootstrap_Planning_Migration.md"])
        # the regression: with the shard path in the touched set it matched on the path alone
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(self.TOUCHED), CHECKOUT),
            ["Plans/_shards/decision_log/003-entries.md"])

    def test_a_derived_failure_that_names_no_unit_at_all_does_not_match(self):
        failure = {"path": "Plans/.plan_index/plan_units.jsonl", "error": "index_row_unreadable", "line": 12}
        item = M.normalize("run-gates", "s", failure, CHECKOUT)
        direct, _ = M.split_touched(self.TOUCHED)
        self.assertEqual(
            M.names_branch_path(item, M.path_tokens(direct), CHECKOUT,
                                {"ATS-020": "Plans/Bootstrap_Planning_Migration.md"}), [])

    def test_a_non_derived_failure_is_not_matched_on_units(self):
        """Unit identity is the rule for generated indexes only, not a second way in everywhere."""
        failure = {"path": "Plans/Other.md", "error": "e", "plan_unit_id": "ATS-020"}
        item = M.normalize("run-gates", "s", failure, CHECKOUT)
        self.assertEqual(M.names_branch_path(item, M.path_tokens(["Plans/Touched.md"]), CHECKOUT,
                                             {"ATS-020": "Plans/Touched.md"}), [])

    def test_a_derived_failure_naming_a_touched_path_in_its_text_still_matches(self):
        failure = {"path": "Plans/.plan_index/plan_units.jsonl", "error": "e",
                   "implementation_surface": "scripts/pm-landing-check.py"}
        item = M.normalize("run-gates", "s", failure, CHECKOUT)
        direct, _ = M.split_touched(self.TOUCHED)
        self.assertEqual(M.names_branch_path(item, M.path_tokens(direct), CHECKOUT, {}),
                         ["scripts/pm-landing-check.py"])

    def test_the_owning_units_are_read_from_the_index(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "Plans" / ".plan_index").mkdir(parents=True)
            (root / M.PLAN_UNITS_INDEX).write_text(
                json.dumps({"plan_unit_id": "ATS-020", "owner_doc": "Plans/Touched.md"}) + "\n"
                + json.dumps({"plan_unit_id": "OTH-001", "owner_doc": "Plans/Other.md"}) + "\n"
                + "\n" + "{not json}\n", encoding="utf-8")
            self.assertEqual(M.units_of_touched_docs(root, ["Plans/Touched.md"]),
                             {"ATS-020": "Plans/Touched.md"})
            self.assertEqual(M.units_of_touched_docs(root, ["scripts/x.py"]), {})
            self.assertEqual(M.units_of_touched_docs(Path(scratch) / "nowhere", ["Plans/Touched.md"]), {})


class SampledSubchecksAreComparedByTotal(unittest.TestCase):
    """Which rows land inside a 50- or 100-row sample can change with nothing added or removed, so a
    fingerprint first seen there means nothing. A peer build reported exactly this churn as new
    failures."""

    COUNTS = {"run-gates": {"validate_evidence": {"reported": 1552, "sampled": 50},
                            "verify_spec_lock": {"reported": 35, "sampled": 35}}}
    BASELINE = {"run-gates": {"subchecks": {"validate_evidence": {"reported": 1552, "sampled": 50},
                                            "verify_spec_lock": {"reported": 35, "sampled": 35}}}}

    def test_a_truncated_subcheck_is_named_from_either_side(self):
        self.assertEqual(M.partial_subchecks(self.COUNTS, self.BASELINE),
                         {("run-gates", "validate_evidence")})
        full = {"run-gates": {"validate_evidence": {"reported": 50, "sampled": 50}}}
        self.assertEqual(M.partial_subchecks(full, self.BASELINE), {("run-gates", "validate_evidence")})
        self.assertEqual(M.partial_subchecks(self.COUNTS, {}), {("run-gates", "validate_evidence")})
        self.assertEqual(M.partial_subchecks(full, {}), set())

    def test_a_bucket_name_gives_back_its_check_and_subcheck(self):
        self.assertEqual(M.bucket_subcheck("run-gates|validate_evidence|stale_hash|Plans/a|b"),
                         ("run-gates", "validate_evidence"))
        self.assertEqual(M.bucket_subcheck("plan-migration-validate||err|p|f"),
                         ("plan-migration-validate", ""))


class SparseDetection(unittest.TestCase):
    """Against a real sparse worktree, not a stub, because the refusal is only as good as this."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name)
        def git(*args):
            return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True, check=True)
        self.g = git
        git("init", "-q", "-b", "main")
        git("config", "user.email", "t@example.invalid")
        git("config", "user.name", "t")
        for folder in ("Plans", "Concepts"):
            (self.repo / folder).mkdir()
            (self.repo / folder / "f.md").write_text("x\n", encoding="utf-8")
        (self.repo / "root.md").write_text("x\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "base")

    def test_a_whole_worktree_reports_no_cone(self):
        self.assertEqual(M.sparse_paths(self.repo), [])
        self.assertTrue((self.repo / "Concepts" / "f.md").exists())

    def test_a_sparse_worktree_reports_its_cone_and_is_really_missing_files(self):
        self.g("sparse-checkout", "set", "--cone", "Plans")
        self.assertEqual(M.sparse_paths(self.repo), ["Plans"])
        self.assertFalse((self.repo / "Concepts" / "f.md").exists())
        self.assertTrue((self.repo / "Plans" / "f.md").exists())

    def test_disabling_it_puts_the_tree_back(self):
        self.g("sparse-checkout", "set", "--cone", "Plans")
        self.g("sparse-checkout", "disable")
        self.assertEqual(M.sparse_paths(self.repo), [])
        self.assertTrue((self.repo / "Concepts" / "f.md").exists())

    def test_a_directory_that_is_not_a_repository_is_not_called_sparse(self):
        with tempfile.TemporaryDirectory() as plain:
            self.assertEqual(M.sparse_paths(Path(plain)), [])


class LandingRun(unittest.TestCase):
    """main() on a real git repository, with each aggregate stubbed subcheck by subcheck.

    The stub prints at most 50 rows of a run-gates subcheck and 100 of an audit-governance one, and
    reports the true total beside them, as the real checks do. The rule tests below use it.
    """

    RG_READINESS = "validate_implementation_readiness"
    AG_READINESS = "implementation_readiness"

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name)
        self.module = load_module()
        self.module.SHARED_READINESS_AUDIT_ROOT = self.repo / "no-shared-audit"
        # The fixture repo is its own shared checkout, so the ignored-input guard has nothing to miss.
        self.module.SHARED_CHECKOUT = self.repo
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        (self.repo / "Plans").mkdir()
        (self.repo / "Plans" / "Base.md").write_text("base\n", encoding="utf-8")
        self.git("add", "Plans/Base.md")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.timeouts = []

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True, check=True).stdout

    def touch(self, rel):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as edited:
            edited.write("edited\n")
        self.git("add", rel)
        self.git("commit", "-qm", rel)

    def stub(self, gates=None, audit=None, migration=()):
        """`gates` and `audit` map a subcheck to its rows, or to (rows, true total)."""
        def aggregate(name, spec, cap):
            blocks, totals = [], {}
            for subcheck, value in (spec or {}).items():
                rows, reported = value if isinstance(value, tuple) else (value, len(value))
                if reported:
                    blocks.append({"check": subcheck, "status": "fail", "failures": list(rows)[:cap]})
                totals[subcheck] = {"status": "fail" if reported else "pass", "failures": reported,
                                    "failure_samples": list(rows)[:10]}
            report = {"check": name, "status": "fail" if blocks else "pass", "failures": blocks}
            if name == "run-gates":
                report["checks"] = totals
            else:
                report.update(totals)
            return report
        reports = {
            "run-gates": aggregate("run-gates", gates, 50),
            "audit-governance": aggregate("audit-governance", audit, 100),
            "plan-migration-validate": {"status": "fail" if migration else "pass", "failures": list(migration)},
        }
        def run_check(name, root, run_dir, timeout, jobs=1, env=None, supports_jobs=True):
            self.timeouts.append(timeout)
            return json.loads(json.dumps(reports[name]))
        self.module.run_check = run_check
        self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
        self.module.target_readiness_snapshot_support = lambda root: True
        self.module.target_closure_export_support = lambda root: True

    def run_main(self, *argv):
        import io, contextlib
        out, err = io.StringIO(), io.StringIO()
        argv = list(argv)
        if "--jobs" not in argv:
            # The stubbed checks cost milliseconds; the serial path is the one the fixtures describe.
            argv = ["--jobs", "1", *argv]
        sys.argv = ["pm-landing-check.py", "--root", str(self.repo), *argv]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.module.main()
        self.stderr = err.getvalue()
        return code, out.getvalue()

    def record(self):
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out + self.stderr)

    def compare(self, *argv):
        return self.run_main("--base", self.base, "--baseline", "baseline.json", *argv)


class ClosureRegistryGrowth(LandingRun):
    PATH = "Plans/.audits/_semantic_closure_registry.jsonl"
    REGISTRY = "Plans/event_family_registry.json"
    ERROR = "audit_closure_validator_error"

    def setUp(self):
        super().setUp()
        self.old = [self.closure_row(f"{self.PATH}:{n}: missing required closure proof") for n in range(1, 68)]
        self.stale = self.closure_row(
            f"{self.PATH}:1539: closure_evidence_hashes for {self.REGISTRY}#json=/families is stale "
            f"(stored {'a' * 64}, current {'b' * 64})"
        )
        self.nonstale = self.closure_row(f"{self.PATH}:1540: missing required closure proof")
        self.stub(audit={"audit_closure": self.old})
        self.record()
        self.touch(self.REGISTRY)

    def closure_row(self, detail):
        return {"path": self.PATH, "error": self.ERROR, "detail": detail}

    def compare_closure(self, rows, expected_exit):
        self.stub(audit={"audit_closure": rows})
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, expected_exit, (report["grown_buckets"], report["grown_subchecks"]))
        return report

    def assert_stale_only_growth(self):
        report = self.compare_closure(self.old + [self.stale], 1)
        self.assertEqual((report["blocking"], report["blocking_rows"]), (0, []))
        self.assertEqual(report["grown_buckets"], [{
            "bucket": f"audit-governance|audit_closure|{self.ERROR}|{self.PATH}",
            "baseline_count": 67, "count": 68, "stale": True,
        }])
        self.assertEqual([(row["error"], row["stale"]) for row in report["new"]], [(self.ERROR, True)])

    def test_complete_closure_growth_by_the_merge_3a_stale_row_exits_one(self):
        self.assert_stale_only_growth()

    def test_complete_closure_growth_by_a_nonstale_row_exits_two(self):
        for added in (self.nonstale, self.old[0]):
            with self.subTest(added=added):
                report = self.compare_closure(self.old + [added], 2)
                self.assertEqual(report["blocking"], 1)
                self.assertEqual(report["blocking_rows"], [
                    f"audit-governance|audit_closure|{self.ERROR}|{self.PATH}|grew from 67 to 68, not stale 67 to 68"])
                self.assertFalse(report["grown_buckets"][0]["stale"])
        self.assert_stale_only_growth()

    def test_complete_mixed_closure_growth_exits_two(self):
        # Replacing an old non-stale finding keeps their count level but adds a new fingerprint.
        for old in (self.old, self.old[1:]):
            with self.subTest(removed=len(self.old) - len(old)):
                report = self.compare_closure(old + [self.stale, self.nonstale], 2)
                self.assertEqual(report["blocking"], 1)
                self.assertFalse(report["grown_buckets"][0]["stale"])
        self.assert_stale_only_growth()

    def test_truncated_closure_growth_keeps_the_total_only_rule(self):
        report = self.compare_closure(self.old + [self.stale] * 34, 2)
        self.assertEqual(report["blocking"], 1)
        self.assertEqual(report["blocking_rows"], ["audit-governance|audit_closure|grew from 67 to 101"])
        self.assertEqual(report["grown_buckets"], [])
        self.assertEqual(report["subchecks_compared_by_total_only"], ["audit-governance/audit_closure"])
        (growth,) = report["grown_subchecks"]
        self.assertEqual((growth["baseline_reported"], growth["reported"], growth["sampled"]), (67, 101, 100))
        self.assertTrue(growth["truncated"])
        self.assertFalse(growth["stale"])
        self.assert_stale_only_growth()


def drift(source_path):
    """The Event Authority currentness row for one inventoried source whose stored hash no longer
    matches. It names the source only in `source_path`; its `path` is empty."""
    return {"error": "event_authority_currentness_source_drift", "source_path": source_path}


def pnc_stale(source_path):
    return {"path": "Plans/.implementation_readiness/pnc019_certification_receipt.json",
            "error": "pnc019_source_hash_stale", "source_path": source_path,
            "expected": "a" * 64, "actual": "b" * 64}


def registry_row(family):
    """A readiness failure that is not staleness, one bucket per family, as the validator reports."""
    return {"path": f"Plans/storage_value_registry.json:families[{family}]",
            "error": "storage_value_secret_material_key", "key": "api_token"}


class RuleOneStalenessKinds(unittest.TestCase):
    """Rule 1: governance staleness covers every kind the AGENTS.md rule names."""

    NAMED = (
        "stale_hash",                                      # Spec Lock
        "artifact_hash_stale",                             # artifact evidence hashes
        "event_authority_currentness_source_drift",        # owner evidence hash of an edited source
        "event_authority_currentness_validator_drift",     # the receipt's hash of an edited validator
        "pnc019_source_hash_stale",                        # stale readiness rows
        "buildability_gate_report_stale_or_not_canonical",
        "buildability_passed_with_stale_source_hashes",
        "event_record_spec_lock_hash_stale",
        "execution_unit_context_spec_lock_hash_stale",
        "non_executable_closure_spec_lock_hash_stale",
        "storage_value_registry_spec_lock_hash_stale",
        "current_snapshot_live_span_metadata_mismatch",    # the plan-migration snapshot
        "stale_batch_report_sha256_after",
    )
    NOT_NAMED = (
        "event_authority_currentness_audit_unavailable",   # the audit inputs are absent, not stale
        "event_authority_currentness_artifact_drift",       # gitignored artifacts: no branch moves them
        "event_authority_checkpoint_changed_requires_fresh_approval",
        "pnc019_source_hash_path_missing",
        "implementation_readiness_self_tests_failed",
        "storage_value_secret_material_key",
        "shard_hash_stale",                                # regeneration forgotten: the branch's to fix
        "stale_generated_index_artifact",
        "subprocess_timeout",
    )

    def test_every_kind_the_rule_names_is_staleness_as_a_row_and_as_a_grown_bucket(self):
        for error in self.NAMED:
            item = M.normalize("run-gates", "s", {"path": "Plans/x.md", "error": error}, CHECKOUT)
            self.assertTrue(item["stale"], error)
            bucket = f"run-gates|s|{error}|Plans/x.md"
            self.assertTrue(M.grown_buckets({bucket: 10}, {bucket: 4})[0]["stale"], error)

    def test_kinds_the_rule_does_not_name_stay_failures(self):
        for error in self.NOT_NAMED:
            item = M.normalize("run-gates", "s", {"path": "Plans/x.md", "error": error}, CHECKOUT)
            self.assertFalse(item["stale"], error)
            bucket = f"run-gates|s|{error}|Plans/x.md"
            self.assertFalse(M.grown_buckets({bucket: 2}, {bucket: 1})[0]["stale"], error)


class RuleOneOnABranch(LandingRun):
    def test_staleness_the_baseline_never_printed_stays_staleness(self):
        printed, stale = [registry_row(n) for n in range(50)], pnc_stale("Plans/Base.md")
        self.stub(gates={self.RG_READINESS: ([*printed, stale], 51)})
        self.record()
        self.touch("Plans/Base.md")
        self.stub(gates={self.RG_READINESS: ([stale, *printed], 51)})
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual((code, report["unknown_pre_existing"]), (1, []))
        self.assertEqual([(row["error"], row.get("standing")) for row in report["on_branch"]], [("pnc019_source_hash_stale", None)])

    def test_source_drift_on_an_edited_document_is_staleness_and_exits_one(self):
        """The row the two 2026-09-21 shared-checkout landings stopped on: an edited document's
        currentness hash, named only in source_path."""
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md")]},
                  audit={self.AG_READINESS: [pnc_stale("Plans/Base.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md"), drift("Plans/Touched.md")]},
                  audit={self.AG_READINESS: [pnc_stale("Plans/Base.md"), drift("Plans/Touched.md")]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("Naming a path this branch touches: 2", out)
        self.assertIn("excused as governance staleness, by kind (2 in total)", out)
        self.assertIn("event_authority_currentness_source_drift", out)

    def test_an_edited_currentness_validator_is_staleness_with_a_reseal_request(self):
        """Review L-12, as decided: editing the validator the currentness receipt hashes makes its
        stored hash stale; only a currentness edition clears it, so it is reported, not blocked."""
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md")]})
        self.record()
        self.touch("scripts/pm-event-authority-currentness.py")
        drifted = {"error": "event_authority_currentness_validator_drift",
                   "validator_path": "scripts/pm-event-authority-currentness.py"}
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md"), drifted]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("Naming a path this branch touches: 1", out)
        self.assertIn("event_authority_currentness_validator_drift", out)
        self.assertIn("report a reseal request to Jared", out)

    def test_a_readiness_failure_that_is_not_staleness_on_an_edited_document_exits_two(self):
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        missing = {"error": "event_authority_currentness_source_missing", "source_path": "Plans/Touched.md"}
        self.stub(gates={self.RG_READINESS: [pnc_stale("Plans/Base.md"), missing]})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("the baseline does not excuse", out)


class RuleOneReadinessGrowthCounter(LandingRun):
    """The readiness total is the growth counter of the stale readiness rows. Both 2026-09-21
    shared-checkout landings stopped on it: 124 to 218 in each aggregate, 50 and 100 rows printed."""

    def baseline_rows(self):
        return [pnc_stale("Plans/A.md"), pnc_stale("Plans/B.md"), registry_row(96), registry_row(99)]

    def record_readiness(self):
        self.stub(gates={self.RG_READINESS: (self.baseline_rows(), 124)},
                  audit={self.AG_READINESS: (self.baseline_rows(), 124)})
        self.record()
        self.touch("Plans/Touched.md")

    def test_a_rise_past_the_print_cap_made_of_stale_rows_exits_one(self):
        self.record_readiness()
        grown = [drift("Plans/Touched.md"), drift("Plans/Other.md")] + self.baseline_rows()
        self.stub(gates={self.RG_READINESS: (grown, 218)}, audit={self.AG_READINESS: (grown, 218)})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[staleness] run-gates/validate_implementation_readiness  124 -> 218", out)
        self.assertIn("[staleness] audit-governance/implementation_readiness  124 -> 218", out)
        self.assertIn("readiness growth counter", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 0)
        self.assertTrue(all(row["stale"] for row in report["grown_subchecks"]))

    def test_a_rise_whose_sample_shows_a_new_failure_that_is_not_staleness_blocks(self):
        self.record_readiness()
        grown = [drift("Plans/Touched.md"), registry_row(147)] + self.baseline_rows()
        self.stub(gates={self.RG_READINESS: (grown, 218)}, audit={self.AG_READINESS: (grown, 218)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking ] run-gates/validate_implementation_readiness  124 -> 218", out)

    def test_a_rise_whose_sample_shows_a_swapped_failure_that_is_not_staleness_blocks(self):
        self.record_readiness()
        kept = self.baseline_rows()
        grown = [drift("Plans/Touched.md"), *kept[:-1], {**kept[-1], "key": "client_secret"}]
        self.stub(gates={self.RG_READINESS: (grown, 218)}, audit={self.AG_READINESS: (grown, 218)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking ] run-gates/validate_implementation_readiness  124 -> 218", out)

    def test_a_rise_whose_sample_shows_no_stale_growth_blocks(self):
        """Nothing printed says the rise is staleness, so it is judged like any truncated rise."""
        self.record_readiness()
        self.stub(gates={self.RG_READINESS: (self.baseline_rows(), 218)},
                  audit={self.AG_READINESS: (self.baseline_rows(), 218)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("cannot be matched", out)

    def test_a_truncated_rise_outside_readiness_still_blocks_even_when_its_rows_are_stale(self):
        """Growth counters are the readiness rule only; evidence and plan-graph rises keep exit 2."""
        stale_rows = [{"path": f"Plans/_shards/d{n}/manifest.json", "error": "artifact_hash_stale"} for n in range(3)]
        self.stub(gates={"validate_evidence": (stale_rows[:2], 665)})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"validate_evidence": (stale_rows, 876)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking ] run-gates/validate_evidence  665 -> 876", out)


def self_test_row(*failing, scenario="case_l_verification_integration"):
    """implementation_readiness_self_tests_failed as the readiness validator prints it: it names the
    validator and lists the scenario's checks that came out false."""
    return {"path": "scripts/pm-implementation-readiness.py",
            "error": "implementation_readiness_self_tests_failed",
            "failures": [{"scenario": scenario, "checks": {name: False for name in failing}}]}


class RuleTwoPreExisting(LandingRun):
    """Rule 2: a failure in a baseline bucket whose count has not risen is pre-existing, content
    changed or not. It never blocks and is reported as pre-existing or improved with both counts."""

    VALIDATOR = "scripts/pm-implementation-readiness.py"

    def test_seven_rows_dropping_to_three_on_a_touched_file_are_improved_and_exit_one(self):
        seven = [self_test_row(f"check_{n}", "residual") for n in range(7)]
        self.stub(audit={self.AG_READINESS: seven})
        self.record()
        self.touch(self.VALIDATOR)
        three = [self_test_row(f"check_{n}") for n in range(3)]
        self.stub(audit={self.AG_READINESS: three})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Pre-existing, in a baseline bucket whose count has not risen (never blocks): 3", out)
        self.assertIn("[improved    ] audit-governance/implementation_readiness  "
                      "implementation_readiness_self_tests_failed  scripts/pm-implementation-readiness.py  7 -> 3", out)
        self.assertIn("3 of them with changed content on files this branch touched", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 0)
        self.assertEqual(report["changed_on_branch"], 3)
        self.assertEqual({(i["standing"], i["baseline_count"], i["count"]) for i in report["on_branch"]},
                         {("improved", 7, 3)})

    def test_a_row_that_lists_one_failing_check_more_blocks_though_the_count_fell(self):
        self.stub(audit={self.AG_READINESS: [self_test_row(f"check_{n}") for n in range(7)]})
        self.record()
        self.touch(self.VALIDATOR)
        self.stub(audit={self.AG_READINESS: [self_test_row("check_0", "added"), self_test_row("check_1")]})
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual((code, report["blocking"], len(report["pre_existing"])), (2, 1, 1), out)

    def test_the_recorded_shape_one_row_whose_list_shrank_is_pre_existing(self):
        """What the storage registry repairs landing saw: one row listing seven false checks on main
        and three on the branch. One bucket of one row both times; only the fingerprint moved."""
        self.stub(audit={self.AG_READINESS: [self_test_row(*[f"check_{n}" for n in range(7)])]})
        self.record()
        self.touch(self.VALIDATOR)
        self.stub(audit={self.AG_READINESS: [self_test_row("check_0", "check_1", "check_2")]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[pre-existing] audit-governance/implementation_readiness  "
                      "implementation_readiness_self_tests_failed  scripts/pm-implementation-readiness.py  1 -> 1", out)

    def test_a_count_that_rose_on_a_touched_file_still_blocks(self):
        three = [self_test_row(f"check_{n}") for n in range(3)]
        self.stub(audit={self.AG_READINESS: three})
        self.record()
        self.touch(self.VALIDATOR)
        self.stub(audit={self.AG_READINESS: three + [self_test_row("check_new")]})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("Pre-existing, in a baseline bucket whose count has not risen (never blocks): 0", out)
        self.assertIn("Checks whose failure count rose: 1", out)
        self.assertIn("3 -> 4", out)

    def test_a_failure_that_names_another_surface_off_the_branch_is_new_and_does_not_block(self):
        self.stub(gates={"lint_path_refs": [PATH_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [dict(PATH_REF, implementation_surface="tests/fixtures/other")]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("New since the baseline: 1", out)
        self.assertIn("[new         ] run-gates/lint_path_refs", out)

    def test_a_failure_off_the_branch_that_only_moved_is_pre_existing_not_new(self):
        self.stub(gates={"lint_path_refs": [PATH_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [dict(PATH_REF, line=750)]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("1 -> 1", out)
        self.assertIn("(content changed)", out)
        recorded = json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))["commit"]
        self.assertIn(f"counted against the baseline recorded at {recorded[:12]}, not against main", out)

    def test_a_sampled_subcheck_compares_the_counts_inside_its_sample(self):
        """In a truncated subcheck both counts are the rows printed; the row is in both samples."""
        filler = [registry_row(n) for n in range(49)]
        row = self_test_row("check_0")
        self.stub(gates={self.RG_READINESS: ([row] + filler, 79)})
        self.record()
        self.touch(self.VALIDATOR)
        self.stub(gates={self.RG_READINESS: ([self_test_row("check_1")] + filler, 79)})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_a_row_the_baseline_sample_never_printed_is_unknown_pre_existing_not_a_block(self):
        """T272: rule 2 reads baseline.json, and a row above the baseline's print cap is not in it.
        When the row falls inside the sample on a touched file the old rule called it new and blocked,
        although main had it. The baseline's reported total covers this run's rows, so it is
        unknown-pre-existing now. The storage registry repairs landing's run-gates copy of the self-test
        row was such a row; with no audit-governance copy to judge it instead (review L-07,
        PairedValidatorCopies below), it exits 1."""
        filler = [registry_row(n) for n in range(50)]
        row = self_test_row("check_0")
        self.stub(gates={self.RG_READINESS: (filler + [row], 51)})
        self.record()
        self.touch(self.VALIDATOR)
        self.stub(gates={self.RG_READINESS: ([row] + filler, 51)})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)
        self.assertIn("(baseline reported 51, printed 50, 1 never keyed", out)


def missing_link(ref, line=10, **more):
    return {"path": "Plans/Touched.md", "error": "missing_ref", "ref": ref, "line": line, **more}


def summary_row(*names, total=None, line=700):
    return {"path": "Plans/Touched.md", "error": "audit_closure_reopened_rows_present",
            "row_count": total or len(names),
            "rows": [{"closure_id": name, "line": line + n} for n, name in enumerate(names)]}


def two_samples_row(missing, extra, missing_count, extra_count):
    return {"path": "Plans/Touched.md", "error": "denominator_mismatch",
            "missing_count": missing_count, "missing_sample": list(missing),
            "extra_count": extra_count, "extra_sample": list(extra)}


def open_findings(*findings):
    rows = [{"finding_key": key, "closure_id": record, "line": 700} for key, record in findings]
    return {"error": "closed_rows_reopened", "path": "Plans/Touched.md", "row_count": len(rows), "rows": rows}


class OneSubcheckLanding(LandingRun):
    SUBCHECK = "lint_path_refs"

    def landing(self, before, after, touched="Plans/Touched.md", record=(), stale_baseline=False):
        self.stub(gates={self.SUBCHECK: before})
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json", *record)
        self.assertEqual(code, 0, out + self.stderr)
        if stale_baseline:
            recorded = Path(self.repo, "baseline.json")
            recorded.write_text(json.dumps({**json.loads(recorded.read_text(encoding="utf-8")), "commit": None}),
                                encoding="utf-8")
        self.touch(touched)
        self.stub(gates={self.SUBCHECK: after})
        code, out = self.compare("--json")
        report = json.loads(out)
        return code, report, [item["fields"].get("ref") for item in report["new"]]

    def recorded_then_touched(self):
        self.stub(gates={})
        self.record()
        self.touch("scripts/tool.py")

    def assert_blocks(self, before, after, **how):
        code, report, _new = self.landing(before, after, **how)
        self.assertEqual((code, report["blocking"], len(report["new"])), (2, 1, 1), report["on_branch"])

    def assert_old(self, standing, before, after, **how):
        code, report, _new = self.landing(before, after, **how)
        self.assertEqual((code, report["blocking"], report["new"]), (1, 0, []), report["on_branch"])
        self.assertEqual({item["standing"] for item in report["on_branch"]}, {standing})
        return report


class PageChecks(OneSubcheckLanding):
    SUBCHECK = "validate_pm7_canon"
    OLD = "QA2: source helper: window is not defined"
    NEW = "L-2 busy-button/thinking source sizes differ"
    PAGES = ("validate_pm7_build", "validate_pm7_canon", "validate_pm7_demo_canon", "validate_pm7_onboarding_rulings")

    def judged(self, before, after, **how):
        code, report, _refs = self.landing(before, after, touched="scripts/tool.py", **how)
        return code, report["blocking_rows"]

    def without(self, document, field):
        return {name: value for name, value in document.items() if name != field}

    def answer(self, entry, *blocks, **changed):
        self.stub(gates={})
        plain = self.module.run_check

        def run_check(name, *args, **kwargs):
            report = plain(name, *args, **kwargs)
            if name == "run-gates":
                report["checks"][self.SUBCHECK] = entry
                status = entry.get("status") if isinstance(entry, dict) else None
                report["failures"] = changed.get(
                    "listed", [{"check": self.SUBCHECK, "status": status, "failures": rows} for rows in blocks])
            return report

        self.module.run_check = run_check

    def assert_could_not_run(self, reason):
        kept = Path(self.repo, "baseline.json").read_bytes()
        self.assertEqual(self.compare("--json"), (3, ""))
        self.assertIn(f"check again. {self.SUBCHECK}: {reason}", self.stderr)
        self.assertEqual(self.run_main("--record-baseline", "--baseline", "baseline.json")[0], 3)
        self.assertEqual(Path(self.repo, "baseline.json").read_bytes(), kept)

    def test_a_new_page_finding_stops_a_landing_that_touches_only_scripts(self):
        for self.SUBCHECK in self.PAGES:
            with self.subTest(self.SUBCHECK):
                code, rows = self.judged([], [self.NEW])
                self.assertEqual((code, [row.rsplit("|", 2)[0] for row in rows]),
                                 (2, [f"run-gates|{self.SUBCHECK}|{self.NEW}"]))

    def test_a_page_finding_that_names_a_file_of_the_branch_is_one_blocking_row(self):
        code, rows = self.judged([], ["scripts/tool.py draws the button twice"])
        self.assertEqual((code, len(rows)), (2, 1))

    def test_every_new_page_finding_is_a_row_of_its_own_though_two_share_a_key(self):
        same = [{"error": "size_diff", "actual": name} for name in ("scripts/tool.py", "other.py")]
        code, rows = self.judged([], same)
        self.assertEqual((code, len(rows), len(set(rows))), (2, 2, 1))

    def test_the_same_landing_with_green_pages_passes(self):
        self.assertEqual(self.judged([], []), (0, []))

    def test_an_older_page_finding_the_branch_did_not_cause_stops_nothing(self):
        for name in (self.OLD, "stale_hash"):
            with self.subTest(name):
                self.assertEqual(self.judged([name], [name]), (0, []))
                code, rows = self.judged([name], [name, self.NEW])
                self.assertEqual((code, len(rows), self.NEW in rows[0]), (2, 1, True))

    def test_a_page_finding_worded_like_staleness_still_stops(self):
        for sentence in ("stale_hash", "page_stale_hash"):
            with self.subTest(sentence):
                code, rows = self.judged([], [sentence])
                self.assertEqual((code, len(rows)), (2, 1))
                self.assertRegex(self.compare()[1], rf"\[blocking *\] run-gates/{self.SUBCHECK}  {sentence}")

    def test_a_page_finding_that_grew_stops_whatever_its_name_and_the_age_of_the_baseline(self):
        for name in ("stale_hash", "page_stale_hash", self.OLD):
            for stale_baseline in (False, True):
                with self.subTest(name=name, stale_baseline=stale_baseline):
                    code, rows = self.judged([name], [name, name], stale_baseline=stale_baseline)
                    grew = [row for row in rows if row.endswith("|grew from 1 to 2")]
                    self.assertEqual((code, len(grew)), (2, 1), rows)

    def test_growth_of_a_staleness_kind_in_another_check_stops_nothing(self):
        self.SUBCHECK = "validate_settings_layering"
        for stale_baseline in (False, True):
            with self.subTest(stale_baseline=stale_baseline):
                self.assertEqual(self.judged(["stale_hash"], ["stale_hash"] * 2, stale_baseline=stale_baseline), (1, []))

    def test_a_new_finding_of_another_check_that_names_no_file_of_the_branch_stops_nothing(self):
        self.SUBCHECK = "validate_settings_layering"
        self.assertEqual(self.judged([], [self.NEW]), (1, []))

    def test_a_page_check_that_could_not_run_ends_as_exit_three_in_both_modes(self):
        self.recorded_then_touched()
        for error in ("subprocess_timeout", "subcheck_timeout", "validator_killed_by_signal", "validator_no_output",
                      "validator_output_not_json", "validator_failed_without_reported_failures",
                      "validator_output_contract_invalid", "subcheck_exception"):
            for self.SUBCHECK in self.PAGES:
                with self.subTest(error, page=self.SUBCHECK):
                    self.stub(gates={self.SUBCHECK: [{"error": error, "path": "scripts/pm7-canon-check.py"}]})
                    self.assert_could_not_run(error)

    def test_a_page_check_that_contradicts_itself_could_not_run(self):
        self.recorded_then_touched()
        for self.SUBCHECK in self.PAGES:
            entry = {"status": "fail", "failures": 1, "failure_samples": [self.NEW]}
            block = {"check": self.SUBCHECK, "status": "fail", "failures": [self.NEW]}
            green = {"status": "pass", "failures": 0, "failure_samples": []}
            for told, listed in (
                (entry, [{**block, "status": "pass"}]), (entry, [{**block, "status": "WRONG"}]), (entry, [self.without(block, "status")]),
                (entry, None), (entry, {}), (entry, "bad"), (green, None), (green, {}), (green, ""), (green, "corrupt"),
                (self.without(green, "failure_samples"), []), (self.without(entry, "failure_samples"), [block]),
                *(({**entry, "failure_samples": wrong}, [block]) for wrong in ("bad", None, [], {}, [self.OLD], [self.NEW, self.NEW])),
            ):
                with self.subTest(page=self.SUBCHECK, entry=told, listed=listed):
                    self.answer(told, listed=listed)
                    self.assert_could_not_run("its answer is incomplete or contradicts itself: {")
            self.answer(entry, listed=[block])
            self.assertEqual(self.compare("--json")[0], 2)
            for status, count, *blocks in (("fail", 0, []), ("pass", 1), ("pass", 1, [self.NEW]), (None, 0, []),
                                           ("skipped", 0, []), ("pass", 0, []), ("fail", 1), ("fail", 1, []), ("fail", 0, [self.NEW]),
                                           ("fail", 2, [self.NEW]), ("fail", 1, [self.NEW], [self.NEW]), ("pass", -1),
                                           ("pass", None), ("pass", "0"), ("fail", True, [self.NEW]), ("fail", 3, "bad"),
                                           ("fail", 1, None), ("fail", 1, {"error": "one"}), ("fail", 1, 1)):
                with self.subTest(page=self.SUBCHECK, status=status, count=count, blocks=blocks):
                    rows = blocks[0] if blocks and isinstance(blocks[0], list) else []
                    self.answer({"status": status, "failures": count, "failure_samples": rows}, *blocks)
                    self.assert_could_not_run("its answer is incomplete or contradicts itself: {")
            for entry in (None, [], "pass", 0, {}, {"status": "pass"}, {"failures": 0},
                          {"status": "pass", "failures": 0, "failure_samples": None},
                          {"status": "pass", "failures": 0, "failure_samples": ""},
                          {"status": "fail", "failures": 1, "failure_samples": [self.NEW]},
                          {"status": "pass", "failures": 0, "failure_samples": [], "returncode": 1}):
                with self.subTest(page=self.SUBCHECK, entry=entry):
                    self.answer(entry)
                    self.assert_could_not_run("its answer is incomplete or contradicts itself: ")

    def test_a_page_check_is_read_from_its_own_block_and_gives_its_own_reason(self):
        green = {"status": "pass", "failures": 0, "failure_samples": []}
        block = {"check": self.SUBCHECK, "status": "fail", "failures": [self.NEW]}
        entry = {"status": "fail", "failures": 1, "failure_samples": [self.NEW]}
        other = {"check": "validate_settings_layering", "status": "fail", "failures": [self.OLD]}

        def unanswered(told, *listed):
            return self.module.pages_without_answer({"checks": {self.SUBCHECK: told}, "failures": list(listed)}, set())

        for told, *listed in ((entry, block), (entry, block, other), (entry, other, block), (entry, "a sentence", None, block),
                              (green,), (green, other), (green, "a sentence", None)):
            with self.subTest(entry=told, listed=listed):
                self.assertEqual(unanswered(told, *listed), [])
        for told, changed in ((entry, {"failures": None}), (entry, {"failures": 1}), (entry, {"failures": {"error": "one"}}),
                              ({**entry, "failure_samples": 1}, {}), ({**entry, "failure_samples": True}, {})):
            with self.subTest(entry=told, changed=changed):
                said, = unanswered(told, {**block, **changed})
                self.assertIn("its answer is incomplete or contradicts itself", said)
        rows = [self.NEW, {"error": "size_diff"}, {"actual": "no error"}, {"error": "validator_no_output"}]
        self.assertEqual(unanswered({**entry, "failures": 4, "failure_samples": rows}, {**block, "failures": rows}),
                         [f"{self.SUBCHECK}: validator_no_output"])

    def test_only_run_gates_has_page_checks(self):
        for name in self.PAGES:
            self.assertTrue(self.module.is_page_check("run-gates", name))
            self.assertFalse(self.module.is_page_check("audit-governance", name))
        self.assertFalse(self.module.is_page_check("run-gates", "validate_settings_layering"))

    def test_the_list_of_new_findings_says_which_ones_block(self):
        self.SUBCHECK = "validate_settings_layering"
        for finding, code, tag in (("scripts/tool.py draws the button twice", 2, "blocking"), (self.NEW, 1, "new")):
            with self.subTest(finding):
                self.assertEqual(self.judged([], [finding])[0], code)
                first = self.compare()[1].split("New since the baseline: 1\n")[1].splitlines()[0]
                self.assertRegex(first, rf"\[{tag} *\] run-gates/{self.SUBCHECK} ")

    def test_a_page_check_that_answers_clearly_is_judged(self):
        self.recorded_then_touched()
        many = [f"finding {number}" for number in range(50)]
        for code, entry, *blocks in ((0, {"status": "pass", "failures": 0, "failure_samples": []}),
                                     (0, {"status": "pass", "failures": 0, "failure_samples": [], "returncode": 0}),
                                     (2, {"status": "fail", "failures": 1, "failure_samples": [self.NEW]}, [self.NEW]),
                                     (2, {"status": "fail", "failures": 60, "failure_samples": many[:10], "returncode": 1}, many)):
            with self.subTest(entry=entry):
                self.answer(entry, *blocks)
                self.assertEqual(self.compare("--json")[0], code)

    def test_another_check_that_passes_without_a_list_of_findings_stops_nothing(self):
        self.recorded_then_touched()
        self.SUBCHECK = "validate_working_notebook_contracts"
        self.answer({"status": "pass", "failures": 0, "failure_samples": None})
        self.assertEqual(self.compare("--json")[0], 0)

    def test_a_page_check_run_gates_offers_but_does_not_report_could_not_run(self):
        self.recorded_then_touched()
        Path(self.repo, "scripts/pm-plans-verify.py").write_text(
            "".join(f'"{name.replace("_", "-")}"\n' for name in self.PAGES), encoding="utf-8")
        for missing in self.PAGES:
            with self.subTest(missing):
                self.SUBCHECK = missing
                self.stub(gates={name: [] for name in self.PAGES if name != missing})
                self.assert_could_not_run("run-gates reported nothing about it")
        self.stub(gates={name: [] for name in self.PAGES})
        self.assertEqual(self.compare("--json")[0], 0)
        for table in (None, [], list(self.PAGES), " ".join(self.PAGES), 1):
            with self.subTest(table=table):
                self.assertEqual(self.module.pages_without_answer({"checks": table, "failures": []}, set(self.PAGES)),
                                 [f"{name}: run-gates reported nothing about it" for name in self.PAGES])

    def test_the_offered_page_checks_are_the_names_the_program_holds_however_it_quotes_them(self):
        program = Path(self.repo, "scripts/pm-plans-verify.py")
        program.parent.mkdir(exist_ok=True)
        for source, offered in (("COMMANDS = {'validate-pm7-build': 1}\n", {"validate_pm7_build"}),
                                ("COMMANDS = {\"validate-pm7-\" \"canon\": 1}\n", {"validate_pm7_canon"}),
                                ("COMMANDS = {}  # \"validate-pm7-build\"\n", set()), ("COMMANDS = {\n", set())):
            with self.subTest(source=source):
                program.write_text(source, encoding="utf-8")
                self.assertEqual(self.module.offered_page_checks(self.repo), offered)
        program.write_bytes(b"NAME = 'validate-pm7-build'  # \xff\n")
        self.assertEqual(self.module.offered_page_checks(self.repo), set())

    def test_run_gates_offers_every_page_check_under_the_names_both_programs_use(self):
        self.assertEqual(self.module.offered_page_checks(ROOT), set(self.PAGES))
        spec = importlib.util.spec_from_file_location("pm_plans_verify_pages", ROOT / "scripts/pm-plans-verify.py")
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        self.assertLessEqual(set(self.PAGES), {name for name, *_rest in verifier.run_gates_check_specs(600)})
        self.assertEqual({name: verifier._aggregate_subcheck_command_id(name) for name in self.PAGES},
                         self.module.page_subchecks())

    def test_another_check_that_could_not_run_is_judged_as_before(self):
        self.SUBCHECK = "validate_settings_layering"
        self.assertEqual(self.judged([], [{"error": "validator_no_output"}]), (1, []))


class LandingThroughTheRealVerifier(OneSubcheckLanding):
    COMMAND = "cmd_validate_pm7_canon"

    def setUp(self):
        super().setUp()
        spec = importlib.util.spec_from_file_location("pm_plans_verify_roads", ROOT / "scripts/pm-plans-verify.py")
        self.verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.verifier)

    def script_answers(self, code, text):
        return patch.object(self.verifier, "run_validator_subprocess",
                            return_value=(subprocess.CompletedProcess([], code, text, ""), None))

    def run_gates(self, code, text):
        with self.script_answers(code, text):
            report = getattr(self.verifier, self.COMMAND)(argparse.Namespace(subcheck_timeout_seconds=600))
        with patch.object(self.verifier, "run_aggregate_checks", return_value=[(self.SUBCHECK, report)]):
            return self.verifier.cmd_run_gates(argparse.Namespace(subcheck_timeout_seconds=600, quiet_progress=True))

    def run_gates_reports(self, report):
        self.stub(gates={})
        plain = self.module.run_check
        self.module.run_check = lambda name, *args, **kwargs: (
            json.loads(json.dumps(report)) if name == "run-gates" else plain(name, *args, **kwargs))


class ARedCheckWithoutFindings(LandingThroughTheRealVerifier):
    COMMAND, SUBCHECK = "cmd_validate_working_notebook_contracts", "validate_working_notebook_contracts"
    SCRIPT, EXAMPLES = "scripts/pm-working-notebook-contracts.py", "Plans/working_notebook_contract_fixtures.json"
    SCHEMA, REGISTRY = "Plans/working_notebook_contracts.schema.json", "Plans/storage_value_registry.json"
    KEY = f"run-gates|{SUBCHECK}|validator_failed_without_reported_failures|{SCRIPT}|"
    NAMED = f"run-gates|{SUBCHECK}|working_notebook_check_failed|{SCRIPT}|"
    PASSED = {"name": "fixtures_schema_id", "status": "pass", "detail": "v1"}
    GREEN = {"status": "pass", "checks": [PASSED], "fixtures_ref": EXAMPLES}

    def red(self, *problems):
        return {**self.GREEN, "status": "fail", "why": list(problems)}

    def named(self, **details):
        failed = [{"name": name, "status": "fail", "detail": detail} for name, detail in details.items()]
        return {**self.GREEN, "status": "fail", "checks": [self.PASSED, *failed]}

    def judged(self, before, after, touched="Plans/Touched.md"):
        self.run_gates_reports(self.run_gates(int(before["status"] != "pass"), json.dumps(before)))
        self.record()
        self.touch(touched)
        self.run_gates_reports(self.run_gates(int(after["status"] != "pass"), json.dumps(after)))
        code, out = self.compare("--json")
        report = json.loads(out)
        return code, [row["key"].rsplit("|", 1)[0] + "|" for row in report["new"]], report["blocking_rows"]

    def test_a_new_one_is_reported_and_stops_the_branch_whose_file_it_names(self):
        for touched, red in itertools.product(
                ("Plans/Touched.md", self.EXAMPLES, self.SCHEMA, self.REGISTRY, self.SCRIPT),
                (self.red("family a is gone"), {"status": "fail"})):
            stops = touched != "Plans/Touched.md"
            with self.subTest(touched, red=red):
                self.base = self.git("rev-parse", "HEAD").strip()
                code, new, blocking = self.judged(self.GREEN, red, touched)
                self.assertEqual((code, len(blocking)), (2, 1) if stops else (1, 0))
                self.assertEqual(new, [self.KEY])
                self.assertTrue(all(row.startswith(self.KEY) for row in blocking))
                self.assertIn(f"{self.SUBCHECK}  validator_failed_without_reported_failures", self.compare()[1])

    def test_the_finding_names_every_file_the_script_opens(self):
        spec = importlib.util.spec_from_file_location("notebook_contracts", ROOT / self.SCRIPT)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        opened = [value.relative_to(ROOT).as_posix() for name, value in vars(script).items() if name.endswith("_PATH")]
        row, = self.run_gates(1, json.dumps(self.red("family a is gone")))["failures"][0]["failures"]
        self.assertEqual((sorted(row["reads"]), len(opened)), (sorted(opened), 3))

    def test_a_broken_anchor_that_only_this_check_knows_stops_the_branch_that_broke_it(self):
        document = "Plans/usage-feature.md"
        one, other, elsewhere = (f"ref {name}: anchor '{name}' does not resolve inside {path}" for name, path in (
            ("UF-100", document), ("UF-101", document), ("T-183", "Plans/Tools.md")))
        broken = self.named(explicit_invariants=[one])
        for before, after, touched, expected in (
                *((self.GREEN, broken, touched, (2, [self.NAMED])) for touched in (document, self.EXAMPLES, self.SCHEMA, self.REGISTRY, self.SCRIPT)),
                (self.GREEN, broken, "Plans/Touched.md", (1, [self.NAMED])), (broken, broken, document, (1, [])),
                (self.named(explicit_invariants=[one, other]), broken, document, (1, [])),
                (broken, self.named(explicit_invariants=[one, other]), document, (2, [self.NAMED])),
                (self.GREEN, self.named(explicit_invariants=[one, elsewhere]), "Plans/Touched.md", (1, [self.NAMED] * 2))):
            with self.subTest(before=before, after=after, touched=touched):
                self.base = self.git("rev-parse", "HEAD").strip()
                code, new, blocking = self.judged(before, after, touched)
                self.assertEqual((code, new), expected)
                self.assertEqual(bool(blocking), code == 2)

    def test_two_faults_of_two_parts_are_two_findings(self):
        both = self.named(explicit_invariants=["a"], storage_registry_linkage=["b"])
        self.assertEqual(self.judged(self.GREEN, both)[:2], (1, [self.NAMED] * 2))
        line, _other = [line for line in self.compare()[1].splitlines() if line.startswith("  [new ")]
        self.assertIn(f'''  {self.SCRIPT}  {{"failed":{{"detail":"a","name":"explicit_invariants","status":"fail"}},''', line)
        self.assertRegex(line.partition(f"  {self.SCRIPT}  ")[2], r"^.{87}\.\.\.$")

    def test_a_green_check_without_a_list_stays_green(self):
        self.assertEqual(self.judged(self.GREEN, self.GREEN), (0, [], []))

    def test_the_red_that_the_baseline_holds_is_not_new_and_another_red_is(self):
        old = self.red("family a is gone")
        code, new, blocking = self.judged(old, old, self.EXAMPLES)
        self.assertEqual((code, new, blocking), (1, [], []))
        for touched, expected in ((self.EXAMPLES, 2), ("Plans/Touched.md", 1)):
            self.base = self.git("rev-parse", "HEAD").strip()
            code, new, blocking = self.judged(old, self.red("family b is gone"), touched)
            self.assertEqual((code, new, len(blocking)), (expected, [self.KEY], expected - 1))

    def test_a_file_the_report_only_lists_does_not_stop_the_branch_that_touched_it(self):
        listed = [f"Plans/doc_{number}.md" for number in range(100)]
        for answer in ({"status": "fail", "docs": listed}, {"status": "fail", "docs": listed, "failures": 1}, listed):
            for touched, expected in ((listed[0], 1), (self.SCRIPT, 2)):
                with self.subTest(str(answer)[:60], touched=touched):
                    self.base = self.git("rev-parse", "HEAD").strip()
                    self.run_gates_reports(self.run_gates(0, json.dumps(self.GREEN)))
                    self.record()
                    self.touch(touched)
                    self.run_gates_reports(self.run_gates(1, json.dumps(answer)))
                    code, out = self.compare("--json")
                    row, = json.loads(out)["new"]
                    self.assertIn(listed[0], row["fields"]["report_says"])
                    self.assertEqual((code, row["path"]), (expected, self.SCRIPT))

    def test_the_text_names_the_script_and_the_first_words_of_its_answer(self):
        for answer, words in ((self.red("family a is gone"), f'''"fail" {{"checks":[],"fixtures_ref":"{self.EXAMPLES}","why":["family a is gone"]}}'''),
                              ({"status": "fail", "failures": 1}, 'its failures are a int, not a list  "fail" {"failures":1}'),
                              ({"status": "fail", "why": "y" * 900}, '"fail" {"why":"' + "y" * 135 + "\n")):
            with self.subTest(words):
                self.base = self.git("rev-parse", "HEAD").strip()
                self.judged(self.GREEN, answer)
                line, = [line for line in self.compare()[1].splitlines(keepends=True) if line.startswith("  [new ")]
                self.assertIn(f"  {self.SCRIPT}  {words}", line)

    def test_a_baseline_recorded_before_this_rule_stops_nothing_on_an_unchanged_main(self):
        self.run_gates_reports({"status": "fail", "failures": [{"check": self.SUBCHECK, "status": "fail", "failures": []}],
                                "checks": {self.SUBCHECK: {"status": "fail", "failures": 0, "failure_samples": []}}})
        self.record()
        recorded = json.loads(Path(self.repo, "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(recorded["checks"]["run-gates"]["subchecks"], {self.SUBCHECK: {"reported": 0, "sampled": 0}})
        self.run_gates_reports(self.run_gates(1, json.dumps(self.red("family a is gone"))))
        code, out = self.compare("--json")
        self.assertEqual((code, len(json.loads(out)["new"]), json.loads(out)["blocking"]), (1, 1, 0))

    def test_a_red_check_with_findings_keeps_its_rows(self):
        missing = missing_link("Plans/New.md")
        report = self.run_gates(1, json.dumps({"status": "fail", "failures": [missing]}))
        self.assertEqual((report["failures"][0]["failures"], report["checks"][self.SUBCHECK]["failures"]), ([missing], 1))


class AnswersOfTheProgramsTheLandingCheckStarts(OneSubcheckLanding):
    MIGRATION, VERIFIER = "scripts/pm-plan-migration.py", "scripts/pm-plans-verify.py"
    GREEN = """print('{"status": "pass", "failures": []}')"""
    TO_THE_REPORT_FILE = "import sys\ntarget = sys.argv[sys.argv.index('--report') + 1]\nopen(target, 'w').write(%r)\n"

    def judged(self, check, body, touched="Plans/Touched.md", *, on_the_base=None, compared_with=()):
        self.base = self.git("rev-parse", "HEAD").strip()
        self.stub()
        plain, script = self.module.run_check, Path(self.repo, self.MIGRATION if check == "plan-migration-validate" else self.VERIFIER)
        script.parent.mkdir(exist_ok=True)

        def runs(program):
            def run_check(name, *args, **kwargs):
                if name != check or program is None:
                    return plain(name, *args, **kwargs)
                script.write_text(program, encoding="utf-8")
                return M.run_check(name, self.repo, "Plans/.plan_migration/run-017", 30, supports_jobs=False)
            self.module.run_check = run_check

        runs(on_the_base)
        self.record()
        self.touch(touched)
        runs(body)
        code, self.answered = self.compare("--json", *compared_with)
        rows = json.loads(self.answered)["new"] if code != 3 else []
        self.git("checkout", "-q", "--", ".")
        return code, [(row["check"], row["error"], row["path"], row["fields"].get("returncode")) for row in rows]

    def test_a_red_plan_migration_check_without_findings_is_a_finding(self):
        for body, returncode in (("""print('{"status": "fail", "failures": []}')\nraise SystemExit(1)""", 1), ("print('{}')", 0),
                                 (f"{self.GREEN}\nraise SystemExit(4)", 4), ("""print('{"status": "fail", "failures": []}')""", 0)):
            for touched, expected in ((self.MIGRATION, 2), ("Plans/Touched.md", 1)):
                with self.subTest(body, touched=touched):
                    self.assertEqual(self.judged("plan-migration-validate", body, touched), (
                        expected, [("plan-migration-validate", M.RED_WITHOUT_FINDINGS_ERROR, self.MIGRATION, returncode)]))

    def test_a_plan_migration_check_that_is_green_or_names_its_findings_is_read_as_before(self):
        self.assertEqual(self.judged("plan-migration-validate", self.GREEN), (0, []))
        named = """print('{"status": "fail", "failures": [{"error": "e", "path": "Plans/A.md"}]}')\nraise SystemExit(1)"""
        self.assertEqual(self.judged("plan-migration-validate", named), (1, [("plan-migration-validate", "e", "Plans/A.md", None)]))

    def test_an_aggregate_that_is_red_without_a_word_is_a_finding_of_the_verifier(self):
        for check in ("run-gates", "audit-governance"):
            for answer, code in (('{"status": "fail", "failures": []}', 1), ('{"status": "pass", "failures": []}', 1), ("{}", 0)):
                for touched, expected in ((self.VERIFIER, 2), ("Plans/Touched.md", 1)):
                    with self.subTest(check, answer=answer, touched=touched):
                        self.assertEqual(
                            self.judged(check, self.TO_THE_REPORT_FILE % answer + f"sys.exit({code})", touched),
                            (expected, [(check, M.RED_WITHOUT_FINDINGS_ERROR, self.VERIFIER, code)]))

    def test_a_red_aggregate_of_the_base_is_the_same_one_whatever_the_next_run_costs(self):
        def written(cost, failures):
            entry = {"status": "fail", "failures": failures, "failure_samples": [], "returncode": 1, **dict.fromkeys(M.RUN_COST_FIELDS, cost)}
            passed = {**entry, "status": "pass", "failures": 0, "warnings": cost}
            answer = {"status": "fail", "failures": [], "elapsed_ms": cost, **({"checks": {"links": entry, "ids": passed}}
                                                                               if check == "run-gates" else {"links": entry, "ids": passed})}
            return self.TO_THE_REPORT_FILE % json.dumps(answer) + "sys.exit(1)"

        for check, touched in itertools.product(("run-gates", "audit-governance"), (self.VERIFIER, "Plans/Touched.md")):
            with self.subTest(check, touched=touched):
                own = int(touched == self.VERIFIER)
                self.assertEqual(self.judged(check, written(2.5, 1), touched, on_the_base=written(1, 1)), (own, []))
                self.assertEqual(self.judged(check, written(4, 2), touched, on_the_base=written(3, 1)), (
                    own + 1, [(check, M.RED_WITHOUT_FINDINGS_ERROR, self.VERIFIER, 1)]))

    def test_the_finding_names_files_from_the_checkout_it_judges(self):
        Path(self.repo, self.MIGRATION).parent.mkdir(exist_ok=True)
        Path(self.repo, self.MIGRATION).write_text(
            """import json, os\nprint(json.dumps({"status": "fail", "why": os.getcwd() + "/Plans/A.md"}))""", encoding="utf-8")
        row, = M.run_check("plan-migration-validate", Path(self.repo).resolve(), "Plans/.plan_migration/run-017", 30)["failures"]
        self.assertEqual(row["report_says"], '"fail" {"why":"Plans/A.md"}')

    def test_a_failure_of_an_aggregate_that_is_no_block_is_a_finding(self):
        answer = '{"status": "fail", "failures": ["oh"]}'
        self.assertEqual(self.judged("run-gates", self.TO_THE_REPORT_FILE % answer + "sys.exit(1)"), (1, [("run-gates", "oh", "", None)]))

    def test_a_finding_of_the_aggregate_itself_is_counted_and_in_the_row_report(self):
        block = {"check": "ids", "status": "fail", "failures": ["a"]}
        for failures, own in (([], 1), (["oh", "no"], 2), ([block, "oh"], 1), ([block], None)):
            with self.subTest(failures=failures), tempfile.TemporaryDirectory(prefix="pm-row-report-") as folder:
                answer = self.TO_THE_REPORT_FILE % json.dumps({"status": "fail", "failures": failures}) + "sys.exit(1)"
                rows_file = Path(folder, "rows.json")
                self.judged("run-gates", answer, compared_with=("--row-report", str(rows_file)))
                total = json.loads(self.answered)["checks"]["run-gates"]["failure_total"]
                rows = json.loads(rows_file.read_text(encoding="utf-8"))["subchecks"].get("run-gates/-")
                self.assertEqual(total, (own or 0) + failures.count(block))
                self.assertEqual(rows and (rows["reported"], rows["complete"], len(rows["rows"])), own and (own, True, own))

    def test_a_program_that_did_not_answer_could_not_run(self):
        killed = "import os\nos.kill(os.getpid(), 9)\n"
        green = '{"status": "pass", "failures": []}'
        for check, body, reason in (
                ("plan-migration-validate", f"import sys\n{self.GREEN}\nsys.stdout.flush()\n{killed}", "validator_killed_by_signal)"),
                ("run-gates", self.TO_THE_REPORT_FILE % green + killed, "validator_killed_by_signal)"),
                ("audit-governance", "print()", "validator_no_output)"),
                ("plan-migration-validate", "print('oh')", "validator_output_not_json: Expecting value"),
                ("plan-migration-validate", "print('[]')", "validator_output_contract_invalid: the report is a list, not an object)"),
                ("run-gates", self.TO_THE_REPORT_FILE % '{"status": "pass", "failures": 1}',
                 "validator_output_contract_invalid: its failures are a int, not a list)")):
            with self.subTest(check, body=body):
                self.assertEqual(self.judged(check, body), (3, []))
                self.assertIn(f"{check}: could not read the check's JSON output ({reason}", self.stderr)


class EveryRoadReadsAPageCheckAlike(LandingThroughTheRealVerifier):
    SUBCHECK = "validate_pm7_canon"
    RED = {"status": "fail", "failures": [PageChecks.NEW]}
    GREEN = {"status": "pass", "failures": []}
    MANY = {"status": "fail", "failures": [f"finding {number}" for number in range(60)]}
    ANSWERS = (
        (0, 0, GREEN), (2, 1, RED), (2, 1, MANY), (3, 0, MANY), (3, 2, MANY),
        *((3, 1, {"status": "pass", "failures": [f"finding {number}" for number in range(count)]}) for count in (1, 49, 50, 60)),
        *((3, 0, wrong) for wrong in ({}, [], None, "pass", 0, {"status": "pass"}, {**GREEN, "failures": ""},
                                      {**GREEN, "failures": None}, {**GREEN, "failures": {}}, {**GREEN, "failures": 0},
                                      {**GREEN, "failures": ["one"]}, {**GREEN, "status": "PASS"}, RED)),
        *((3, 1, wrong) for wrong in (GREEN, {"status": "fail"}, {**RED, "failures": "bad"}, {**RED, "failures": None},
                                      {**RED, "failures": {"one": 1}}, {**RED, "failures": 1}, {**RED, "failures": []})),
        (3, 2, RED), (3, -9, RED))

    def setUp(self):
        super().setUp()
        self.land = self.module._load_pm_land()
        self.folder = tempfile.TemporaryDirectory(prefix="pm-page-roads-")
        self.addCleanup(self.folder.cleanup)

    def page_only(self, code, text):
        printed = Path(self.folder.name, "validate-pm7-canon.json")
        with (self.script_answers(code, text), patch.object(sys, "argv", ["pm-plans-verify.py", "validate-pm7-canon"]),
              printed.open("w", encoding="utf-8") as out, contextlib.redirect_stdout(out)):
            code = self.verifier.main()
        page = self.land.page_result(Path(self.folder.name), "validate-pm7-canon", code)
        return self.land.concepts_exit(0, 0, {"validate-pm7-canon": page})

    def test_the_page_only_check_the_comparison_and_the_baseline_agree_on_every_answer(self):
        self.recorded_then_touched()
        answers = [(expected, code, json.dumps(answer)) for expected, code, answer in self.ANSWERS]
        for expected, code, text in (*answers, (3, 0, ""), (3, 1, ""), (3, 0, '{"status": "pass", "fail')):
            with self.subTest(code=code, text=text[:80]):
                self.run_gates_reports(self.run_gates(code, text))
                recorded = Path(self.repo, "recorded.json")
                recorded.unlink(missing_ok=True)
                baseline = self.run_main("--record-baseline", "--baseline", "recorded.json")[0]
                self.assertEqual((self.page_only(code, text), self.compare("--json")[0]), (expected, expected))
                self.assertEqual((baseline, recorded.exists()), (3, False) if expected == 3 else (0, True))


class EveryCauseOfExitTwo(OneSubcheckLanding):
    SUBCHECK = "validate_settings_layering"

    def rows(self, before, after, **how):
        code, report, _refs = self.landing(before, after, **how)
        self.assertEqual(code, 2)
        self.assertEqual(self.compare()[0], 2)
        return report["blocking_rows"]

    def test_a_finding_on_a_file_of_the_branch(self):
        row, = self.rows([], [missing_link("Plans/New.md")])
        self.assertTrue(row.startswith("run-gates|validate_settings_layering|missing_ref|Plans/Touched.md|"), row)

    def test_a_new_page_finding_elsewhere(self):
        self.SUBCHECK = "validate_pm7_build"
        self.assertEqual(self.rows([], ["a button is gone"]), ["run-gates|validate_pm7_build|a button is gone||-"])

    def test_a_bucket_that_grew(self):
        row = {"error": "wrong_owner", "path": "Plans/Base.md"}
        self.assertEqual(self.rows([row], [row, row], stale_baseline=True),
                         ["run-gates|validate_settings_layering|wrong_owner|Plans/Base.md|grew from 1 to 2"])

    def test_more_findings_that_are_not_stale_in_a_closure_bucket_that_did_not_grow(self):
        where = "Plans/.audits/_semantic_closure_registry.jsonl"
        said = lambda text: {"path": where, "error": "audit_closure_validator_error", "detail": f"{where}:{text}"}
        old, new = said("7: missing required closure proof"), said("9: missing required owner")
        stale = said(f"8: closure_evidence_hashes for Plans/Base.md is stale (stored {'a' * 64}, current {'b' * 64})")
        self.assertEqual(self.rows([old, stale], [old, new]), [
            f"run-gates|validate_settings_layering|audit_closure_validator_error|{where}|"
            "grew from 2 to 2, not stale 1 to 2"])

    def test_a_rise_in_a_check_that_prints_only_a_sample(self):
        rows = [{"error": "wrong_owner", "path": "Plans/Base.md", "ref": f"r{n}"} for n in range(50)]
        self.assertEqual(self.rows((rows, 60), (rows, 61)),
                         ["run-gates|validate_settings_layering|grew from 60 to 61"])

    def test_a_changed_settings_inventory_without_its_pages(self):
        self.assertEqual(self.rows([], [], touched=self.module.PM7_INVENTORY), [self.module.PM7_INVENTORY_MESSAGE])

    def test_a_follow_up_under_an_unreadable_pointer(self):
        row, = self.rows([], [], touched="Plans/.plan_migration/run-017/note.md")
        self.assertIn("rewrite the pointer with snapshot-current", row)

    def test_no_other_function_of_the_check_answers_two(self):
        source = ast.parse(Path(ROOT, "scripts/pm-landing-check.py").read_text(encoding="utf-8"))
        answers = {(function.name, getattr(value, "value", None))
                   for function in ast.walk(source) if isinstance(function, ast.FunctionDef)
                   for line in ast.walk(function) if isinstance(line, ast.Return)
                   for value in (line.value, getattr(line.value, "body", None))}
        self.assertEqual({name for name, value in answers if type(value) is int and value == 2},
                         {"exit_code", "apply_pm7_inventory"})


class WhatAReaderJudged(OneSubcheckLanding):
    def setUp(self):
        super().setUp()
        for known in ("Plans/Named.md", "Plans/With a space.md", "Plans/Quiet.md"):
            self.touch(known)
        self.base = self.git("rev-parse", "HEAD").strip()

    def evidence(self, *rows, **how):
        code, report, _refs = self.landing([], list(rows), **how)
        self.assertEqual(code, 2)
        self.assertEqual(sorted(report["blocking_evidence"]), sorted(set(report["blocking_rows"])))
        return report["blocking_evidence"]

    def files(self, row, **how):
        entry, = self.evidence(row, **how).values()
        return entry["files"]

    def sums(self, *paths):
        return {path: hashlib.sha256((self.repo / path).read_bytes()).hexdigest() for path in paths}

    def test_a_blocking_row_comes_with_every_file_it_names(self):
        for name, said in (("alone", "Plans/Named.md"), ("with a line", "Plans/Named.md:7: no owner"),
                           ("with a heading", "Plans/Named.md#a-part"), ("at the end of a sentence", "no owner in Plans/Named.md."),
                           ("in quotes", "no owner in `Plans/Named.md`, says the map"), ("deep inside", {"seen": [{"at": "Plans/Named.md"}]}),
                           ("under the project folder", f"{self.repo}/Plans/Named.md")):
            with self.subTest(name=name):
                (self.repo / "baseline.json").unlink(missing_ok=True)
                files = self.files({"path": "Plans/Touched.md", "error": "wrong_owner", "detail": said})
                self.assertEqual(files, self.sums("Plans/Named.md", "Plans/Touched.md"))
        (self.repo / "baseline.json").unlink()
        self.assertEqual(self.files({"path": "Plans/With a space.md", "error": "wrong_owner", "detail": "Plans/Touched.md"}),
                         self.sums("Plans/With a space.md", "Plans/Touched.md"))
        (self.repo / "baseline.json").unlink()
        self.assertEqual(self.files({"path": "Plans/Touched.md", "error": "wrong_owner",
                                     "detail": "Plans/With a space.md: no owner\nin its second part"}),
                         self.sums("Plans/With a space.md", "Plans/Touched.md"))

    def test_a_file_that_is_not_there_or_outside_the_project_is_not_named(self):
        for said in ("Plans/Gone.md", "../outside.md", "/etc/hostname", "Plans", "Plans/../Plans/Base.md"):
            with self.subTest(said=said):
                (self.repo / "baseline.json").unlink(missing_ok=True)
                self.assertEqual(self.files({"path": "Plans/Touched.md", "error": "wrong_owner", "detail": said}),
                                 self.sums("Plans/Touched.md"))

    def test_a_row_found_twice_says_so_twice_and_what_it_says_tells_two_rows_apart(self):
        said = lambda count: {"path": "Plans/Touched.md", "error": "wrong_owner", "count": count}
        one, = self.evidence(said(3)).values()
        (self.repo / "baseline.json").unlink()
        two, = self.evidence(said(3), said(3)).values()
        self.assertEqual((len(one["says"]), two["says"]), (1, one["says"] * 2))
        (self.repo / "baseline.json").unlink()
        other, = self.evidence(said(4)).values()
        self.assertNotEqual(other["says"], one["says"])

    def test_two_findings_under_one_key_say_the_same_in_any_order(self):
        rows = [{"path": "Plans/Touched.md", "error": "wrong_owner", "actual": actual} for actual in ("chat", "goals", "usage")]
        entry, = self.evidence(*rows).values()
        self.assertEqual(len(set(entry["says"])), 3)
        (self.repo / "baseline.json").unlink()
        again, = self.evidence(*reversed(rows)).values()
        self.assertEqual(again["says"], entry["says"])

    def test_a_file_the_row_means_without_its_path_is_named_too(self):
        self.assertEqual(self.files({"path": "Plans/Named.md", "error": "wrong_owner", "span_id": "Touched-S0004"}),
                         self.sums("Plans/Named.md", "Plans/Touched.md"))

    def test_the_report_says_everything_a_later_reader_of_it_needs(self):
        old, new = ({"path": path, "error": "wrong_owner"} for path in ("Plans/Named.md", "Plans/Touched.md"))
        self.landing([old], [old, new])
        with tempfile.TemporaryDirectory() as kept:
            code, out = self.compare("--json", "--keep-check-reports", kept)
        report = json.loads(out)
        self.assertEqual(out, json.dumps(report, indent=1, sort_keys=True) + "\n")
        key = "run-gates|lint_path_refs|wrong_owner|Plans/Touched.md|-"
        row = {"check": "run-gates", "subcheck": "lint_path_refs", "error": "wrong_owner", "path": "Plans/Touched.md",
               "fields": {}, "key": key, "stale": False}
        commands, without = self.module.target_export_commands(True)
        measured = {name: report.pop(name) for name in ("generated_at_utc", "baseline_currency", "blocking_evidence", "readiness_audit_inputs")}
        self.assertLess(datetime.now(timezone.utc) - datetime.fromisoformat(measured["generated_at_utc"]), timedelta(minutes=5))
        self.assertTrue(measured["baseline_currency"]["rule_two_applies"])
        self.assertEqual([*measured["blocking_evidence"]], [key])
        self.assertEqual(measured["readiness_audit_inputs"], self.module.readiness_audit_inputs(self.repo))
        self.assertEqual((code, report), (2, {
            "schema_id": "pm.landing_check.report.v1", "commit": self.git("rev-parse", "HEAD").strip(), "base": self.base,
            "baseline_commit": self.base, "baseline_records_findings": True, "branch_paths": ["Plans/Touched.md"], "branch_units": 0,
            "readiness_audit_source": str(self.repo / self.module.READINESS_AUDIT_REL), "renewed_certificate": None,
            "lapsed_certificate": None, "derived_paths_excluded": [], "subchecks_compared_by_total_only": [], "validator_pairs": [],
            "exports": {"complete_export_commands": sorted(commands), "no_complete_export": without, "subchecks": [],
                        "compared_with_baseline_exports": []},
            "checks": {
                "run-gates": {"status": "fail", "failure_total": 2, "baseline_failure_total": 1,
                              "subchecks": {"lint_path_refs": {"reported": 2, "sampled": 2}}},
                "audit-governance": {"status": "pass", "failure_total": 0, "baseline_failure_total": 0, "subchecks": {}},
                "plan-migration-validate": {"status": "pass", "failure_total": 0, "baseline_failure_total": 0,
                                            "subchecks": {"": {"reported": 0, "sampled": 0}}}},
            "new": [row], "on_branch": [{**row, "branch_paths": ["Plans/Touched.md"]}], "pre_existing": [], "unknown_pre_existing": [],
            "grown_buckets": [], "grown_subchecks": [{"check": "run-gates", "subcheck": "lint_path_refs", "baseline_reported": 1,
                                                      "reported": 2, "sampled": 2, "stale": False, "truncated": False}],
            "rename_excuse_lost": {}, "excused_by_kind": {}, "resolved_buckets": [],
            "subcheck_totals": {"plan-migration-validate/-": 0, "run-gates/lint_path_refs": 2}, "validator_costs": [],
            "bucket_counts": {"run-gates|lint_path_refs|wrong_owner|Plans/Named.md": 1,
                              "run-gates|lint_path_refs|wrong_owner|Plans/Touched.md": 1},
            "changed_on_branch": 0, "infrastructure": [], "subcheck_timeout_seconds": 1800,
            "kept_check_reports": str(Path(kept).resolve()), "blocking": 1, "blocking_rows": [key]}))

    def test_the_help_says_what_a_renewed_certificate_is_for(self):
        with (patch.dict(os.environ, {"COLUMNS": "4000"}), patch.object(sys, "argv", ["pm-landing-check.py", "--help"]),
              contextlib.redirect_stdout(io.StringIO()) as told, self.assertRaisesRegex(SystemExit, "^0$")):
            self.module.main()
        self.assertRegex(told.getvalue(), r"\n  --renewed-certificate DIR\s+judge the branch with the renewed event certificate in DIR")

    def test_a_count_that_grew_names_no_file_and_a_plain_message_has_no_entry(self):
        row = {"error": "wrong_owner", "path": "Plans/Base.md"}
        code, report, _refs = self.landing([row], [row, row], stale_baseline=True)
        self.assertEqual((code, report["blocking_evidence"]), (2, {
            "run-gates|lint_path_refs|wrong_owner|Plans/Base.md|grew from 1 to 2": {"says": [], "files": {}}}))
        (self.repo / "baseline.json").unlink()
        code, report, _refs = self.landing([], [], touched=self.module.PM7_INVENTORY)
        self.assertEqual((code, report["blocking_rows"], report["blocking_evidence"]),
                         (2, [self.module.PM7_INVENTORY_MESSAGE], {}))

    def test_a_landing_with_nothing_that_stops_has_no_evidence(self):
        code, report, _refs = self.landing([], [])
        self.assertEqual((code, report["blocking_evidence"]), (0, {}))


class SwappedFaults(OneSubcheckLanding):
    def test_a_new_fault_blocks_when_an_old_one_of_the_same_file_and_kind_disappears(self):
        code, report, new = self.landing(
            [missing_link("Plans/Old.md"), missing_link("Plans/Kept.md", 30)],
            [missing_link("Plans/New.md"), missing_link("Plans/Kept.md", 30)])
        self.assertEqual((code, report["blocking"], new), (2, 1, ["Plans/New.md"]))
        self.assertEqual({item["fields"]["ref"]: item.get("standing") for item in report["on_branch"]},
                         {"Plans/New.md": None, "Plans/Kept.md": "pre-existing"})

    def test_a_fault_that_only_moved_by_some_lines_is_old(self):
        self.assert_old("pre-existing", [missing_link("Plans/Old.md", 10)], [missing_link("Plans/Old.md", 25)])

    def test_a_fault_whose_message_names_its_line_is_old_after_it_moved(self):
        said = "Plans/Touched.md:{0}: bad anchor at line {0} column 3"
        self.assert_old("pre-existing", [missing_link("Plans/Old.md", 10, detail=said.format(10))],
                        [missing_link("Plans/Old.md", 25, detail=said.format(25))])

    def test_a_record_number_in_a_ledger_names_the_fault_and_is_no_position(self):
        said = "Plans/ledger.jsonl:{}: missing required closure proof"
        self.assert_blocks([missing_link("-", detail=said.format(10))], [missing_link("-", detail=said.format(25))])

    def test_the_same_fault_twice_where_it_was_once_blocks_though_the_count_did_not_rise(self):
        self.assert_blocks([missing_link("Plans/Old.md"), missing_link("Plans/Gone.md", 30)],
                           [missing_link("Plans/Old.md"), missing_link("Plans/Old.md", 40)])

    def test_the_same_fault_twice_with_the_same_text_blocks(self):
        self.assert_blocks([missing_link("Plans/Old.md"), missing_link("Plans/Gone.md", 30)],
                           [missing_link("Plans/Old.md")] * 2)

    def test_the_same_fault_twice_on_both_sides_is_old(self):
        self.assert_old("pre-existing", [missing_link("Plans/Old.md"), missing_link("Plans/Old.md", 40)],
                        [missing_link("Plans/Old.md", 12), missing_link("Plans/Old.md", 42)])

    def test_an_old_finding_that_a_later_record_judges_open_again_is_old(self):
        self.assert_old("pre-existing", [open_findings(("sfk-1", "audit-1"), ("sfk-2", "audit-2"))],
                        [open_findings(("sfk-1", "reaudit--audit-1"))])

    def test_a_new_finding_among_findings_that_later_records_judge_blocks(self):
        self.assert_blocks([open_findings(("sfk-1", "audit-1"), ("sfk-2", "audit-2"))],
                           [open_findings(("sfk-1", "reaudit--audit-1"), ("sfk-3", "audit-2"))])

    def test_two_records_without_a_finding_key_are_two_faults(self):
        self.assert_blocks([missing_link("-", closure_id="audit-1")], [missing_link("-", closure_id="reaudit--audit-1")])

    def test_an_unchanged_old_fault_on_the_branch_is_old(self):
        self.assert_old("pre-existing", [missing_link("Plans/Old.md")], [missing_link("Plans/Old.md")])

    def test_an_unchanged_old_fault_off_the_branch_is_not_reported(self):
        code, report, new = self.landing([missing_link("Plans/Old.md")], [missing_link("Plans/Old.md")],
                                         touched="Plans/Elsewhere.md")
        self.assertEqual((code, new, report["pre_existing"], report["on_branch"]), (0, [], [], []))

    def test_a_finding_that_found_another_value_blocks(self):
        self.assert_blocks([missing_link("-", expected=["a", "b"], actual=["a"])],
                           [missing_link("-", expected=["a", "b"], actual=["b"])])

    def test_a_finding_whose_hash_or_number_moved_is_old(self):
        self.assert_old("pre-existing", [missing_link("-", expected=41, actual="a" * 64)],
                        [missing_link("-", expected=42, actual="b" * 64)])

    def test_a_swapped_fault_off_the_branch_is_reported_new_and_does_not_block(self):
        elsewhere = {"path": "Plans/Base.md"}
        code, report, new = self.landing([{**missing_link("Plans/Old.md"), **elsewhere}],
                                         [{**missing_link("Plans/New.md"), **elsewhere}])
        self.assertEqual((code, report["blocking"], new, report["pre_existing"]), (1, 0, ["Plans/New.md"], []))

    def test_a_swapped_fault_blocks_in_a_bucket_too_large_for_its_fingerprints(self):
        many = [missing_link(f"Plans/Old{n}.md", n) for n in range(5)]
        self.assert_blocks(many, [*many[:-1], missing_link("Plans/New.md")], record=("--max-fingerprints", "2"))

    def test_a_summary_row_that_lists_another_fault_blocks_though_it_lists_as_many(self):
        self.assert_blocks([summary_row("a", "b")], [summary_row("a", "c")])

    def test_a_summary_row_that_lists_one_fault_more_blocks_though_it_is_still_one_row(self):
        self.assert_blocks([summary_row("a", "b")], [summary_row("a", "b", "c")])

    def test_a_summary_row_that_lists_fewer_faults_is_old(self):
        self.assert_old("pre-existing", [summary_row("a", "b", "c")], [summary_row("c", "a", line=900)])

    def test_a_summary_row_that_prints_only_a_sample_of_no_more_faults_is_neither_provably_old_nor_new(self):
        report = self.assert_old("unknown-pre-existing", [summary_row("a", "b", total=9)],
                                 [summary_row("a", "c", total=8)])
        self.assertEqual([(row["baseline_total"], row["baseline_sampled"], row["unprinted_rows"], row["unmatched_rows"])
                          for row in report["unknown_pre_existing"]], [(9, 2, 7, 1)])

    def test_what_one_list_left_unprinted_does_not_excuse_another_list(self):
        self.assert_blocks([two_samples_row("ab", "x", 10, 1)], [two_samples_row("ab", "y", 10, 1)])

    def test_a_list_without_a_name_of_its_own_is_not_excused_by_a_plain_count(self):
        row = {"path": "Plans/Touched.md", "error": "stale"}
        self.assert_blocks([{**row, "count": 9, "sample": ["a", "b"]}], [{**row, "count": 8, "sample": ["a", "c"]}])

    def test_a_summary_row_that_no_longer_says_its_total_is_not_excused_by_the_recorded_one(self):
        now = summary_row("a", "c")
        del now["row_count"]
        self.assert_blocks([summary_row("a", "b", total=9)], [now])

    def self_test(self, **checks):
        return missing_link("Plans/Old.md", failures=[{"scenario": "one", "checks": checks}])

    def test_a_self_test_that_prints_every_check_is_old_when_fewer_of_them_fail(self):
        self.assert_old("pre-existing", [self.self_test(a=False, b=False, c=True)], [self.self_test(a=False, b=True, c=True)])

    def test_a_self_test_with_one_more_check_that_passes_is_old(self):
        self.assert_old("pre-existing", [self.self_test(a=False)], [self.self_test(a=False, added=True)])

    def test_a_self_test_with_one_more_check_that_fails_is_new(self):
        self.assert_blocks([self.self_test(a=False)], [self.self_test(a=False, added=False)])

    def test_a_self_test_whose_other_check_fails_now_is_new(self):
        self.assert_blocks([self.self_test(a=False, b=False, c=True)], [self.self_test(a=False, b=True, c=False)])

    def test_a_fault_that_no_longer_says_all_that_was_recorded_is_new(self):
        self.assert_blocks([missing_link("Plans/Old.md", symbol="OldName")], [missing_link("Plans/Old.md")])

    def test_a_fault_with_a_listed_part_that_says_less_than_was_recorded_is_new(self):
        self.assert_blocks([missing_link("Plans/Old.md", at=[{"name": "one", "symbol": "OldName"}])],
                           [missing_link("Plans/Old.md", at=[{"name": "one"}])])

    def test_what_a_list_itself_left_unprinted_still_excuses_it(self):
        self.assert_old("unknown-pre-existing", [two_samples_row("ab", "x", 10, 1)], [two_samples_row("ac", "x", 10, 1)])

    def test_a_list_whose_total_nobody_wrote_down_is_not_excused_by_another_number(self):
        row = {"path": "Plans/Touched.md", "error": "quarantined", "quarantined_row_count": 9}
        self.assert_blocks([{**row, "evidence_refs": ["a"]}], [{**row, "evidence_refs": ["b"]}])

    def test_two_shrunk_rows_are_both_old_when_each_has_a_row_it_shrank_from(self):
        for order in (1, -1):
            with self.subTest(order=order):
                self.setUp()
                self.assert_old("pre-existing", [summary_row(*"ab"), summary_row(*"bcd")],
                                [summary_row("b"), summary_row("a")][::order])

    def test_two_shrunk_rows_that_only_one_old_row_explains_are_one_old_and_one_new(self):
        code, report, _new = self.landing([summary_row(*"ab"), summary_row(*"bcd")],
                                          [summary_row("a"), summary_row("a", line=900)])
        self.assertEqual((code, report["blocking"], len(report["new"])), (2, 1, 1), report["on_branch"])

    def test_a_shrunk_row_leaves_the_row_that_a_turned_over_sample_needs(self):
        for order in (1, -1):
            with self.subTest(order=order):
                self.setUp()
                code, report, _new = self.landing([summary_row(*"abq", total=7), summary_row(*"abefghiz")],
                                                  [summary_row("a"), summary_row(*"abc", total=6)][::order])
                self.assertEqual((code, report["blocking"], report["new"]), (1, 0, []), report["on_branch"])
                self.assertEqual(sorted(item["standing"] for item in report["on_branch"]),
                                 ["pre-existing", "unknown-pre-existing"])

    def test_a_summary_row_whose_sample_stands_for_more_faults_than_before_blocks(self):
        self.assert_blocks([summary_row("a", "b", total=9)], [summary_row("a", "b", total=10)])

    def landing_on_a_baseline_without_findings(self, after):
        baseline, read = self.repo / "baseline.json", self.module.load_baseline

        def without_findings(path):
            recorded = read(path)
            for row in recorded["buckets"] + recorded["export_buckets"]:
                row.pop("findings", None)
            return recorded

        self.assertFalse(baseline.exists())
        self.module.load_baseline = without_findings
        return self.landing([missing_link("Plans/Old.md")], [after])

    def test_a_baseline_without_recorded_findings_still_knows_an_unchanged_fault(self):
        code, report, _new = self.landing_on_a_baseline_without_findings(missing_link("Plans/Old.md"))
        self.assertEqual((code, report["blocking"], report["baseline_records_findings"]), (1, 0, False))

    def test_a_baseline_without_recorded_findings_calls_a_changed_fault_new(self):
        code, report, new = self.landing_on_a_baseline_without_findings(missing_link("Plans/New.md"))
        self.assertEqual((code, new, report["baseline_records_findings"]), (2, ["Plans/New.md"], False))


def stale_ledger(ledger="reports/tokens.jsonl", broken=(), **tokens_by_document):
    pins = {f"Plans/{name}.md": sorted(tokens) for name, tokens in tokens_by_document.items()}
    said = {row["exact_token"]: row["detail"] for row in broken}
    said.update({token: f"stale pin: {document}" for document, listed in pins.items() for token in listed})
    return {"error": "event_authority_closure_token_ledger_stale", "count": len(said),
            "sample": [{"exact_token": token, "detail": said[token]} for token in sorted(said)[:20]],
            "ledger": ledger, "stale_pins": pins, "broken_pins": list(broken)}


def frozen_pin(path):
    return {"error": "event_authority_closure_frozen_pin_stale", "pin": "registry_sha256", "path": path}


class StaleLedgerPins(OneSubcheckLanding):
    SUBCHECK = "validate_implementation_readiness"

    def assert_stale(self, before, after, **how):
        code, report, _new = self.landing(before, after, **how)
        self.assertEqual((code, report["blocking"], [item["stale"] for item in report["on_branch"]]), (1, 0, [True]))

    def test_stale_pins_on_edited_documents_do_not_stop_the_landing(self):
        self.assert_stale([], [stale_ledger(Touched="ab")])

    def test_a_stale_pin_on_an_untouched_document_stops_the_landing(self):
        self.assert_blocks([], [stale_ledger(Touched="ab", Base="c")])

    def test_a_stale_pin_on_an_untouched_document_past_the_printed_sample_stops_the_landing(self):
        many = [f"a.{n:03}" for n in range(40)]
        self.assert_stale([], [stale_ledger(Touched=many)])
        (self.repo / "baseline.json").unlink()
        self.assert_blocks([], [stale_ledger(Touched=many, Base=["z.last"])])

    def test_a_branch_that_edits_the_ledger_and_pins_an_untouched_document_wrongly_is_stopped(self):
        self.assert_blocks([], [stale_ledger(Base="a")], touched="reports/tokens.jsonl")

    def test_new_pins_on_untouched_documents_that_no_edit_of_the_branch_explains_are_reported_and_do_not_stop(self):
        code, report, _new = self.landing([], [stale_ledger(Base="a")])
        self.assertEqual((code, report["blocking"], len(report["new"]), report["on_branch"]), (1, 0, 1, []))

    def test_old_stale_pins_on_untouched_documents_stay_old_while_edited_documents_add_theirs(self):
        self.assert_old("pre-existing", [stale_ledger(Base="ab")], [stale_ledger(Base="ab", Touched="cde")])

    def test_an_untouched_document_with_fewer_stale_pins_is_old(self):
        self.assert_old("pre-existing", [stale_ledger(Base="ab")],
                        [stale_ledger(Base="b", Touched="c", ledger="reports/tokens-2.jsonl")])

    def test_an_untouched_document_without_stale_pins_any_more_is_old(self):
        self.assert_old("pre-existing", [stale_ledger(Base="ab", Other="c")], [stale_ledger(Base="ab", Touched="d")])

    def test_a_swapped_stale_pin_on_an_untouched_document_stops_the_landing(self):
        self.assert_blocks([stale_ledger(Base="ab", Touched="c")], [stale_ledger(Base="ad", Touched="c")])

    def test_a_pin_that_is_wrong_and_not_stale_stops_the_landing_though_its_document_was_edited(self):
        wrong = {"exact_token": "b", "detail": "pinned row changed: Plans/Touched.md/0"}
        self.assert_blocks([], [stale_ledger(Touched="a", broken=[wrong])])

    def test_a_row_that_does_not_list_its_pins_by_document_stops_the_landing(self):
        row = stale_ledger(Touched="ab")
        del row["stale_pins"]
        self.assert_blocks([], [row])

    def test_a_row_that_counts_pins_and_lists_none_stops_the_landing(self):
        self.assert_blocks([], [{**stale_ledger(Touched="ab"), "stale_pins": {}}])

    def test_an_old_checksum_of_a_plan_document_the_branch_edited_does_not_stop_the_landing(self):
        self.assert_stale([], [frozen_pin("Plans/Touched.md")])

    def test_an_old_checksum_of_any_other_file_the_branch_edited_stops_the_landing(self):
        for path in ("Plans/event_family_registry.json", "Plans/.audits/event-authority/LEDGER.jsonl",
                     "reports/receipt.md", "Plans/deeper/Touched.md"):
            with self.subTest(path=path):
                self.assert_blocks([], [frozen_pin(path)], touched=path)
                (self.repo / "baseline.json").unlink()

    def test_an_old_checksum_of_a_plan_document_the_branch_deleted_stops_the_landing(self):
        self.stub(gates={self.SUBCHECK: []})
        self.record()
        self.git("rm", "-q", "Plans/Base.md")
        self.git("commit", "-qm", "deleted")
        self.stub(gates={self.SUBCHECK: [frozen_pin("Plans/Base.md")]})
        self.assertEqual(self.compare()[0], 2)

    def test_only_the_path_of_a_plan_document_makes_an_old_checksum_staleness(self):
        for row, excused in (({"path": "Plans/A.md"}, {}), ({"path": "Plans/A.md.txt"}, None), ({}, None)):
            document = row.get("path", "None")
            (self.repo / document).parent.mkdir(exist_ok=True)
            (self.repo / document).write_text("edited")
            with self.subTest(row=row):
                self.assertEqual(self.module.faults_no_edit_explains(
                    self.module.OLD_CHECKSUM_OF_ONE_FILE, row, [document], self.repo), excused)

    def test_an_old_checksum_of_a_plan_document_the_branch_left_alone_is_reported_as_new(self):
        code, report, _new = self.landing([], [frozen_pin("Plans/Base.md")])
        self.assertEqual((code, report["blocking"], [item["stale"] for item in report["new"]]), (1, 0, [False]))

    def test_an_old_checksum_the_baseline_already_holds_does_not_stop_the_landing(self):
        self.assert_stale([frozen_pin("Plans/Touched.md")], [frozen_pin("Plans/Touched.md")])


class RuleTwoNeedsACurrentBaseline(LandingRun):
    """Review L-05, as the brief owner answered it: rule 2 applies only while the baseline is current,
    its commit an ancestor of the base and no more than seven days older than it by commit time.
    Against a stale baseline such a failure on a touched file stops the landing, as before rule 2,
    and the report's first lines say the baseline must be re-recorded before the next landing."""

    VALIDATOR = "scripts/pm-implementation-readiness.py"

    def record_seven(self):
        """The recorded shape of rule 2: one self-test row listing seven false checks at the baseline."""
        self.stub(audit={self.AG_READINESS: [self_test_row(*[f"check_{n}" for n in range(7)])]})
        self.record()

    def main_moves_on(self, seconds):
        """A commit on main `seconds` after the baseline's commit by commit time: the rebase target."""
        then = int(self.git("show", "-s", "--format=%ct", "HEAD").strip()) + seconds
        env = dict(os.environ, GIT_COMMITTER_DATE=f"@{then} +0000", GIT_AUTHOR_DATE=f"@{then} +0000")
        (self.repo / "Plans" / "Later.md").write_text("main moved on\n", encoding="utf-8")
        self.git("add", "Plans/Later.md")
        subprocess.run(["git", "commit", "-qm", "later"], cwd=self.repo, env=env, check=True, capture_output=True)
        return self.git("rev-parse", "HEAD").strip()

    def land(self, base):
        """The branch edits the validator and its self-test row now lists three false checks: same
        bucket, same count, changed content. Returns the text run and the --json run."""
        self.touch(self.VALIDATOR)
        self.stub(audit={self.AG_READINESS: [self_test_row("check_0", "check_1", "check_2")]})
        text = self.run_main("--base", base, "--baseline", "baseline.json")
        code, out = self.run_main("--base", base, "--baseline", "baseline.json", "--json")
        return text, (code, json.loads(out), self.stderr)

    def test_a_baseline_seven_days_older_than_the_base_is_current_and_rule_two_applies(self):
        """The bound is inclusive: exactly seven days older still counts as current."""
        self.record_seven()
        base = self.main_moves_on(7 * 86400)
        (code, out), (json_code, report, _) = self.land(base)
        self.assertEqual((code, json_code), (1, 1), out)
        self.assertTrue(out.startswith("pm-landing-check: baseline "), out)
        self.assertIn("the baseline is current, so rule 2 applies: its commit", out)
        self.assertIn("and 7.00 days older than it, within 7", out)
        self.assertIn("[pre-existing] audit-governance/implementation_readiness", out)
        currency = report["baseline_currency"]
        self.assertEqual((currency["rule_two_applies"], currency["ancestor"], currency["age_days"]), (True, True, 7.0))
        self.assertEqual((len(report["pre_existing"]), report["blocking"]), (1, 0))

    def test_a_baseline_more_than_seven_days_older_turns_rule_two_off_and_says_so_first(self):
        self.record_seven()
        base = self.main_moves_on(8 * 86400)
        (code, out), (json_code, report, stderr) = self.land(base)
        self.assertEqual((code, json_code), (2, 2), out)
        first = out.splitlines()[:3]
        self.assertTrue(first[0].startswith("pm-landing-check: the baseline is stale, so rule 2 (pre-existing "
                                            "failures never block) is off for this landing: its commit"), first)
        self.assertIn("is 8.00 days older than the base", first[0])
        self.assertIn("more than the 7 rule 2 allows", first[0])
        self.assertIn("on a file this branch touched it stops the landing", first[1])
        self.assertIn("Re-record the baseline before the next landing", first[2])
        self.assertIn("never to make this landing pass", first[2])
        self.assertIn("(never blocks): 0 (rule 2 is off: the baseline is stale", out)
        self.assertIn("[blocking    ] audit-governance/implementation_readiness", out)
        self.assertIn("the baseline does not excuse", out)
        currency = report["baseline_currency"]
        self.assertEqual((currency["rule_two_applies"], currency["ancestor"], currency["age_days"]), (False, True, 8.0))
        self.assertEqual((report["pre_existing"], report["blocking"]), ([], 1))
        self.assertTrue(stderr.startswith("pm-landing-check: the baseline is stale"), stderr)

    def test_a_baseline_whose_commit_is_not_on_the_base_turns_rule_two_off(self):
        """The first baseline named its branch's own first commit, which the rebase at landing left off
        main: a baseline must be recorded at a commit of main."""
        self.git("checkout", "-q", "-b", "side")
        (self.repo / "Plans" / "Side.md").write_text("side\n", encoding="utf-8")
        self.git("add", "Plans/Side.md")
        self.git("commit", "-qm", "side")
        self.record_seven()
        self.git("checkout", "-q", "main")
        (code, out), (_, report, _) = self.land(self.base)
        self.assertEqual(code, 2, out)
        self.assertIn("is off for this landing: its commit", out.splitlines()[0])
        self.assertIn("is not an ancestor of the base", out.splitlines()[0])
        self.assertEqual((report["baseline_currency"]["ancestor"], report["blocking"]), (False, 1))

    def test_one_second_past_seven_days_is_stale_and_an_unknown_commit_is_never_current(self):
        self.stub()
        base = self.main_moves_on(7 * 86400 + 1)
        past = self.module.baseline_currency(self.repo, self.base, base)
        self.assertFalse(past["rule_two_applies"], past)
        self.assertTrue(self.module.baseline_currency(self.repo, self.base, self.base)["rule_two_applies"])
        self.assertEqual(self.module.baseline_currency(self.repo, None, base)["reason"],
                         "the baseline names no commit")
        unknown = self.module.baseline_currency(self.repo, "c0ffee" * 6 + "c0ff", base)
        self.assertFalse(unknown["rule_two_applies"])
        self.assertIn("is not a commit this repository has", unknown["reason"])


AUDIT_CLOSURE = "audit_closure"
CLOSURE_REGISTRY = "Plans/.audits/_semantic_closure_registry.jsonl"


def closure_error(n):
    """One of the closure validator's errors, as cmd_validate_audit_closure reports them."""
    return {"path": CLOSURE_REGISTRY, "error": "audit_closure_validator_error",
            "detail": f"reopened closure AC-{n:04d} has no resolution"}


def reopened_rows(count):
    """The row the validator appends after its capped errors: the registry's reopened rows."""
    return {"path": CLOSURE_REGISTRY, "error": "audit_closure_reopened_rows_present",
            "rows": [{"line": n, "closure_id": f"AC-{n:04d}", "finding_key": "k"}
                     for n in range(min(count, 2))],
            "row_count": count}


class TruncatedBaselineRows(LandingRun):
    """T272, the fp-s2 shape: audit-governance's audit_closure printed 100 of 201, so its reopened-rows
    row, appended after the 200 capped validator errors, was never keyed. A branch that cuts the total
    under the cap prints every row; the reopened row names the registry, its bucket is absent from the
    baseline, and the old rule blocked on it although main had it all along. It is now
    `unknown-pre-existing`: the baseline's reported total covers this run's rows, the report names the
    row and that total, and it never blocks. A rise keeps the truncated rule."""

    def baseline_201(self):
        """The recorded shape: 201 failures, the first 100 printed, the reopened row above the cap."""
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(100)], 201)})
        self.record()

    def test_the_fp_s2_shape_exits_one_with_the_row_and_the_baseline_total(self):
        self.baseline_201()
        self.touch(CLOSURE_REGISTRY)
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(67)] + [reopened_rows(56)], 68)})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("In a subcheck or a summary row the baseline only sampled, its total covering this run's rows, "
                      "so neither provably old nor new (never blocks): 1", out)
        self.assertIn("[unknown-pre-existing] audit-governance/audit_closure  "
                      "audit_closure_reopened_rows_present  "
                      "Plans/.audits/_semantic_closure_registry.jsonl", out)
        self.assertIn("(baseline reported 201, printed 100, 101 never keyed", out)
        self.assertIn("1 in a subcheck the baseline only sampled", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 0)
        self.assertEqual([(item["standing"], item["baseline_total"], item["baseline_sampled"])
                          for item in report["unknown_pre_existing"]],
                         [("unknown-pre-existing", 201, 100)])

    def test_a_subcheck_that_rose_still_stops_the_landing(self):
        """A real new failure raises the total, and the truncated rise is judged as before."""
        self.baseline_201()
        self.touch(CLOSURE_REGISTRY)
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(100)], 202)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking ] audit-governance/audit_closure  201 -> 202", out)
        self.assertIn("1 item the baseline does not excuse", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((report["blocking"], report["unknown_pre_existing"]), (1, []))

    def test_a_row_absent_from_a_complete_baseline_still_stops_the_landing(self):
        """There the baseline printed every row it counted, so a row it does not hold is new."""
        self.stub(audit={AUDIT_CLOSURE: [closure_error(n) for n in range(40)]})
        self.record()
        self.touch(CLOSURE_REGISTRY)
        self.stub(audit={AUDIT_CLOSURE: [closure_error(n) for n in range(40)] + [reopened_rows(56)]})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("the baseline does not excuse", out)
        self.assertIn("audit_closure_reopened_rows_present", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((report["blocking"], report["unknown_pre_existing"]), (1, []))

    def test_unmatched_rows_above_unprinted_allowance_stop_at_equal_total(self):
        """T287 (1): when unmatched rows exceed the baseline's unprinted allowance, at least one must be new."""
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(50)], 51)})
        self.record()
        self.touch(CLOSURE_REGISTRY)
        extra = {"path": CLOSURE_REGISTRY, "error": "audit_closure_extra_error"}
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(48)] + [reopened_rows(56), extra], 51)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertNotIn("[unknown-pre-existing]", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((report["blocking"], report["unknown_pre_existing"]), (2, []))

    def test_unmatched_rows_above_unprinted_allowance_stop_at_falling_total(self):
        """T287 (1): a falling total still blocks when unmatched rows exceed the baseline's unprinted rows."""
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(50)], 51)})
        self.record()
        self.touch(CLOSURE_REGISTRY)
        extra = {"path": CLOSURE_REGISTRY, "error": "audit_closure_extra_error"}
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(38)] + [reopened_rows(56), extra], 40)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertNotIn("[unknown-pre-existing]", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((report["blocking"], report["unknown_pre_existing"]), (2, []))

    def test_unknown_pre_existing_row_prints_once_in_the_text_report(self):
        """T287 (2): an unknown-pre-existing row is listed once, not repeated under Naming a path."""
        self.baseline_201()
        self.touch(CLOSURE_REGISTRY)
        self.stub(audit={AUDIT_CLOSURE: ([closure_error(n) for n in range(5)] + [reopened_rows(56)], 6)})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("[unknown-pre-existing] audit-governance/audit_closure"), 1, out)
        self.assertIn("Naming a path this branch touches: 6", out)
        self.assertIn("of which unknown-pre-existing, listed above: 1", out)


def timeout_row(command_id="lint-contractrefs", seconds=180):
    """What pm-plans-verify.py reports for a subcheck it killed at its bound: the row both aggregates
    printed for lint-contractrefs at the terminal.workgroup_moved landing of 2026-09-24."""
    return {"error": "subprocess_timeout", "timeout_seconds": seconds, "process_group_killed": True,
            "kill_mechanism": "os.killpg(1533414, SIGKILL)", "stdout_excerpt": "", "stderr_excerpt": "",
            "command_id": command_id}


def killed_row(command_id="validate-plan-graph", signum=9):
    """What pm-plans-verify.py reports for a validator killed from outside: no report at all."""
    return {"error": "validator_killed_by_signal", "signal": signum,
            "signal_name": "SIGKILL" if signum == 9 else f"SIG{signum}", "returncode": -signum,
            "likely_cause": "external_oom_or_signal_kill", "stdout_excerpt": "", "stderr_excerpt": "",
            "command_id": command_id}


MISSING_REF = {"path": "Plans/00-plans-index.md", "error": "missing_ref",
               "bad_ref": "Plans/.audits/audit-20260829-001-pmconcept7-widget-followup/audit_report.json"}


class RuleThreeTimeouts(LandingRun):
    """Rule 3: a subcheck that times out is an infrastructure result, never a new failure, growth or
    a blocker. Measured case: lint-contractrefs takes about 199 s in the shared checkout on the
    network mount and finds nothing when run alone; the old 180 s bound killed it."""

    def test_the_default_bound_matches_the_successful_1800_second_baseline_retry(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.assertEqual(self.timeouts, [1800, 1800, 1800])
        self.assertLess(199, self.module.DEFAULT_SUBCHECK_TIMEOUT_SECONDS)
        self.touch("Plans/Touched.md")
        _, out = self.compare("--json")
        self.assertEqual(self.timeouts[3:], [1800, 1800, 1800])
        self.assertEqual(json.loads(out)["subcheck_timeout_seconds"], 1800)

    def test_lint_contractrefs_killed_at_its_bound_is_reported_on_its_own_line(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [STALE_HASH], "lint_contractrefs": [timeout_row()]},
                  audit={"support_refs": [timeout_row()]})
        code, out = self.compare("--subcheck-timeout-seconds", "180")
        self.assertEqual(code, 1, out)  # review L-08: not fully verified, so never 0
        self.assertIn("Infrastructure results, not failures of this tree (never new, growth or blocking): 2", out)
        self.assertIn("[infrastructure] run-gates/lint_contractrefs  subprocess_timeout (lint-contractrefs)  "
                      "killed after 180 s, at its limit of 180 s; what it would report is unknown", out)
        self.assertIn("[infrastructure] audit-governance/support_refs  subprocess_timeout (lint-contractrefs)  "
                      "killed after 180 s", out)
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Subchecks reporting more failures than the baseline: 0", out)
        self.assertIn("1 infrastructure result among them", out)
        self.assertIn("2 subchecks did not finish within 180 s, the limit (", out)
        report = json.loads(self.compare("--json", "--subcheck-timeout-seconds", "180")[1])
        self.assertEqual([(r["check"], r["subcheck"], r["elapsed_seconds"], r["limit_seconds"])
                          for r in report["infrastructure"]],
                         [("run-gates", "lint_contractrefs", 180, 180), ("audit-governance", "support_refs", 180, 180)])
        self.assertTrue(all("kind" not in row for row in report["infrastructure"]))
        self.assertEqual((report["new"], report["grown_subchecks"], report["blocking"]), ([], [], 0))

    def test_a_timeout_lifts_exit_zero_to_one_and_leaves_one_and_two_alone(self):
        """Review L-08: a timeout is never growth or a blocker, so it cannot make a 2; it only says the
        run was not fully verified, which lifts a 0 to 1."""
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        cases = (
            ([], 0, 1),
            ([{"path": "Plans/Glossary.md", "error": "brand_new_kind"}], 1, 1),
            ([{"path": "Plans/Touched.md", "error": "brand_new_kind"}], 2, 2),
        )
        for extra, expected_without, expected_with in cases:
            with self.subTest(expected=expected_without):
                self.stub(gates={"verify_spec_lock": [STALE_HASH] + extra})
                without, _ = self.compare()
                self.stub(gates={"verify_spec_lock": [STALE_HASH] + extra, "lint_contractrefs": [timeout_row()]},
                          audit={"support_refs": [timeout_row()]})
                code, out = self.compare()
                self.assertEqual((without, code), (expected_without, expected_with), out)

    def test_what_a_timed_out_subcheck_found_before_is_not_reported_gone(self):
        """Its result is unknown, so the baseline's rows for it are neither gone nor compared."""
        self.stub(gates={"lint_contractrefs": [MISSING_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_contractrefs": [timeout_row()]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)  # review L-08: the timeout alone lifts 0 to 1
        self.assertIn("Gone since the baseline (nothing to do): 0", out)

    def test_a_baseline_is_not_recorded_from_a_run_with_a_timeout(self):
        self.stub(gates={"lint_contractrefs": [timeout_row()]})
        code, _ = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3)
        self.assertFalse((self.repo / "baseline.json").exists())
        self.assertIn("not recording a baseline", self.stderr)

    def test_the_in_process_timeout_is_infrastructure_too(self):
        row = {"check": "verify_spec_lock", "error": "subcheck_timeout", "timeout_seconds": 600,
               "message": "verify_spec_lock exceeded 600s"}
        infra, rest = M.split_infrastructure([M.normalize("run-gates", "verify_spec_lock", row, CHECKOUT)])
        self.assertEqual((len(infra), rest), (1, []))
        self.assertEqual(infra[0]["elapsed_seconds"], 600)

    def test_a_validator_killed_by_a_signal_did_not_finish(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [STALE_HASH], "lint_contractrefs": [killed_row()]},
                  audit={"support_refs": [killed_row()]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)  # nothing read, so never 0; nothing found, so never 2
        self.assertIn("New since the baseline: 0", out)
        self.assertIn("Infrastructure results, not failures of this tree (never new, growth or blocking): 2", out)
        self.assertIn("[infrastructure] run-gates/lint_contractrefs  validator_killed_by_signal "
                      "(validate-plan-graph)  killed by SIGKILL (an OOM kill or a watchdog); what it would "
                      "report is unknown", out)
        self.assertIn("2 subchecks did not finish (run-gates/lint_contractrefs killed by SIGKILL, "
                      "audit-governance/support_refs killed by SIGKILL)", out)
        self.assertIn("[total] run-gates/lint_contractrefs  killed by a signal", out)
        self.assertIn("[total] audit-governance/support_refs  killed by a signal", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual([(row["check"], row["subcheck"], row["kind"], row["signal_name"],
                           row["elapsed_seconds"], row["limit_seconds"]) for row in report["infrastructure"]],
                         [("run-gates", "lint_contractrefs", "killed", "SIGKILL", None, 1800),
                          ("audit-governance", "support_refs", "killed", "SIGKILL", None, 1800)])
        self.assertIn("Subchecks reporting more failures than the baseline: 0", out)
        self.assertIn("Gone since the baseline (nothing to do): 0", out)

    def test_a_killed_validator_cannot_lower_two_to_one(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        blocking = {"path": "Plans/Touched.md", "error": "brand_new_kind"}
        self.stub(gates={"verify_spec_lock": [STALE_HASH, blocking]})
        without, _ = self.compare()
        self.stub(gates={"verify_spec_lock": [STALE_HASH, blocking], "lint_contractrefs": [killed_row()]},
                  audit={"support_refs": [killed_row()]})
        code, out = self.compare()
        self.assertEqual((without, code), (2, 2), out)

    def test_a_baseline_is_not_recorded_from_a_run_where_a_validator_was_killed(self):
        self.stub(gates={"lint_contractrefs": [killed_row()]})
        code, _ = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3)
        self.assertFalse((self.repo / "baseline.json").exists())
        self.assertIn("not recording a baseline", self.stderr)
        self.assertIn("killed by a signal", self.stderr)

    def test_a_killed_validators_baseline_rows_are_not_reported_gone(self):
        self.stub(gates={"lint_contractrefs": [MISSING_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_contractrefs": [killed_row()]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("Gone since the baseline (nothing to do): 0", out)

    def test_split_infrastructure_takes_the_killed_row_and_keeps_a_crash_a_failure(self):
        killed = M.normalize("run-gates", "lint_contractrefs", killed_row(), CHECKOUT)
        infra, rest = M.split_infrastructure([killed])
        self.assertEqual((len(infra), rest), (1, []))
        self.assertEqual((infra[0]["kind"], infra[0]["signal_name"], infra[0]["elapsed_seconds"]),
                         ("killed", "SIGKILL", None))
        crash = M.normalize("run-gates", "lint_contractrefs",
                            {"error": "subcheck_exception", "message": "boom"}, CHECKOUT)
        self.assertEqual(M.split_infrastructure([crash]), ([], [crash]))

    def test_a_real_lint_contractrefs_failure_is_still_a_failure(self):
        """Only the timeout row is infrastructure: what the subcheck reports when it finishes counts,
        and so does a crash."""
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [STALE_HASH], "lint_contractrefs": [MISSING_REF]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("New since the baseline: 1", out)
        self.assertIn("[off-branch] run-gates/lint_contractrefs  0 -> 1", out)
        self.assertIn("Infrastructure results, not failures of this tree (never new, growth or blocking): 0", out)
        crash = M.normalize("run-gates", "lint_contractrefs", {"error": "subcheck_exception", "message": "boom"}, CHECKOUT)
        self.assertEqual(M.split_infrastructure([crash]), ([], [crash]))


class ReviewLimits(LandingRun):
    """Review findings L-02, L-04 and L-08 of the 2026-09-24 blind review."""

    def test_a_readiness_rise_whose_stale_growth_names_no_branch_file_blocks(self):
        """L-02: main's own drift rows are visible, the branch's edited files show no staleness, and
        a real failure sits above the cap. The rise is not the branch's staleness, so it blocks."""
        rows = [pnc_stale(f"Plans/P{n}.md") for n in range(60)] + [registry_row(n) for n in range(64)]
        self.stub(gates={self.RG_READINESS: (rows, 124)}, audit={self.AG_READINESS: (rows, 124)})
        self.record()
        self.touch("Plans/Touched.md")
        grown = [drift(f"Plans/D{n}.md") for n in range(94)] + rows
        self.stub(gates={self.RG_READINESS: (grown, 218)}, audit={self.AG_READINESS: (grown, 218)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking ] run-gates/validate_implementation_readiness  124 -> 218", out)

    def test_a_same_bucket_swap_on_a_touched_file_blocks_and_names_the_new_failure(self):
        self.stub(gates={"lint_path_refs": [dict(MISSING_REF, path="Plans/Touched.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [dict(MISSING_REF, path="Plans/Touched.md", bad_ref="Plans/Other.md")]})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("New since the baseline: 1", out)
        self.assertIn("[blocking    ] run-gates/lint_path_refs", out)
        self.assertNotIn("nothing for this branch to fix", out)

    def test_a_timeout_alone_is_not_reported_as_nothing(self):
        """L-08: the summary must not call the run clean; since the follow-up it exits 1, not 0."""
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [STALE_HASH], "lint_path_refs": [timeout_row("lint-path-refs")]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Nothing to report.", out)
        self.assertIn("This is not a clean result", out)
        self.assertIn("before pushing main", out)


def same_validator_commands(root, names, timeout_seconds):
    """Stands in for pm-plans-verify.py's own map: `validate_<x>` in run-gates and `<x>` in
    audit-governance run one command, as they do in the real script."""
    def command(name):
        return "validate-" + (name[len("validate_"):] if name.startswith("validate_") else name).replace("_", "-")
    return {(check, name): command(name) for check in names for name in names[check]}


class PairedValidatorCopies(LandingRun):
    """Review L-07, as the brief owner answered it: the run-gates copy of a validator is judged by its
    audit-governance copy when both ran the same validator at the same version on the same inputs in
    the same run and their totals agree, and the audit-governance copy printed every failure; then
    the run-gates sample is not used. Otherwise the run-gates copy keeps the truncated rule, and the
    summary says why. Either way it prints the pairing, so a replay shows which copy was judged."""

    VALIDATOR = "scripts/pm-implementation-readiness.py"

    def setUp(self):
        super().setUp()
        self.module.aggregate_subcheck_commands = same_validator_commands

    def storage_shape(self, gates=None, audit=None):
        """The storage registry repairs landing of 2026-09-24. At the baseline the readiness validator
        reported 79: run-gates printed 50 of them, without the self-test row, and audit-governance all
        79, with it. On the branch, which edits the validator, both print all 33, and the self-test row
        lists three false checks instead of seven."""
        at_baseline = [registry_row(n) for n in range(78)] + [self_test_row(*[f"check_{n}" for n in range(7)])]
        self.stub(gates={self.RG_READINESS: at_baseline}, audit={self.AG_READINESS: at_baseline})
        self.record()
        self.touch(self.VALIDATOR)
        on_branch = [registry_row(n) for n in range(32)] + [self_test_row("check_0", "check_1", "check_2")]
        self.stub(gates={self.RG_READINESS: on_branch if gates is None else gates},
                  audit={self.AG_READINESS: on_branch if audit is None else audit})
        return on_branch

    def test_the_storage_registry_shape_is_judged_by_the_complete_audit_governance_copy(self):
        """The motivating case: exit 2 on the run-gates copy's row before, exit 1 now."""
        self.storage_shape()
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("1 run-gates subcheck prints only a sample of its failures, now or in the baseline; 1 of "
                      "them is judged by the audit-governance copy", out)
        self.assertIn("[paired    ] run-gates/validate_implementation_readiness (33 of 33 printed, 50 of 79 in "
                      "the baseline) is judged by audit-governance/implementation_readiness: the same command "
                      "(validate-implementation-readiness) at the same version, totals 33 = 33", out)
        self.assertIn("[pre-existing] audit-governance/implementation_readiness  "
                      "implementation_readiness_self_tests_failed  scripts/pm-implementation-readiness.py  1 -> 1", out)
        self.assertNotIn("[blocking", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 0)
        [pair] = report["validator_pairs"]
        self.assertEqual((pair["paired"], pair["judged"], pair["audit_governance"]),
                         (True, "audit-governance/implementation_readiness", "implementation_readiness"))
        self.assertEqual({row["check"] for row in report["on_branch"]}, {"audit-governance"})
        self.assertNotIn("run-gates/validate_implementation_readiness", report["subchecks_compared_by_total_only"])

    def test_totals_that_disagree_fall_back_to_the_truncated_rule_and_say_why(self):
        """Not paired, so the run-gates copy is judged on its own: its row is in no baseline bucket
        (the baseline printed 50 of 79, without the self-test row) and T272 makes it
        unknown-pre-existing, never blocking. The audit-governance row it could not be paired with
        reads in full and is pre-existing."""
        on_branch = self.storage_shape(audit=[registry_row(n) for n in range(1, 32)]
                                       + [self_test_row("check_0", "check_1", "check_2")])
        self.assertEqual(len(on_branch), 33)
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[not paired] run-gates/validate_implementation_readiness and "
                      "audit-governance/implementation_readiness (33 of 33 printed, 50 of 79 in the baseline): "
                      "the totals disagree: run-gates 33, audit-governance 32; the run-gates copy is judged on "
                      "its own, by the truncated rule", out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_a_timeout_in_the_audit_governance_copy_falls_back(self):
        self.storage_shape(audit=[timeout_row("validate-implementation-readiness", 600)])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("(33 of 33 printed, 50 of 79 in the baseline): the audit-governance copy timed out;",
                      out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_a_run_gates_row_the_audit_governance_copy_lacks_falls_back(self):
        """Equal totals are not enough: the rows must be the same failures."""
        self.storage_shape(gates=[registry_row(n) for n in range(32)] + [self_test_row("check_9")])
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn(": 1 of the rows the run-gates copy printed is not among the audit-governance copy's rows;", out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_validator_code_that_changes_between_the_two_aggregates_falls_back(self):
        self.storage_shape()
        inner = self.module.run_check

        def run_check(name, root, run_dir, timeout, jobs=1, env=None, supports_jobs=True):
            if name == "audit-governance":
                (self.repo / "scripts" / "pm-plans-verify-helper.py").write_text("edited mid-run\n", encoding="utf-8")
            return inner(name, root, run_dir, timeout)
        self.module.run_check = run_check
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn(": a file under scripts/ changed between the two aggregate runs;", out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_an_audit_governance_copy_that_prints_only_a_sample_does_not_judge(self):
        """The evidence and plan-graph shape: both copies are truncated, so both rises still block."""
        stale_rows = [{"path": f"Plans/_shards/d{n}/manifest.json", "error": "artifact_hash_stale"} for n in range(3)]
        self.stub(gates={"validate_evidence": (stale_rows[:2], 665)}, audit={"evidence": (stale_rows[:2], 665)})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"validate_evidence": (stale_rows, 876)}, audit={"evidence": (stale_rows, 876)})
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[not paired] run-gates/validate_evidence and audit-governance/evidence (3 of 876 printed, "
                      "2 of 665 in the baseline): the audit-governance copy prints 3 of 876, so its rows do not "
                      "key every failure", out)
        self.assertIn("[blocking ] run-gates/validate_evidence  665 -> 876", out)
        self.assertIn("[blocking ] audit-governance/evidence  665 -> 876", out)

    def test_without_the_subcheck_map_nothing_is_paired(self):
        """A tree whose scripts/pm-plans-verify.py cannot be read pairs nothing and says so; the
        run-gates copy is judged on its own, and its sampled-baseline row is unknown-pre-existing."""
        self.module.aggregate_subcheck_commands = M.aggregate_subcheck_commands
        self.storage_shape()
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("what each subcheck runs could not be read from scripts/pm-plans-verify.py "
                      "(RuntimeError: scripts/pm-plans-verify.py is missing)", out)
        self.assertIn("[unknown-pre-existing] run-gates/validate_implementation_readiness", out)

    def test_the_real_pm_plans_verify_map_pairs_what_both_aggregates_run(self):
        names = {"run-gates": {"validate_implementation_readiness", "verify_spec_lock", "lint_contractrefs",
                               "validate_evidence", "validate_new_contracts"},
                 "audit-governance": {"implementation_readiness", "spec_lock", "support_refs", "plan_graph"}}
        path_before = list(sys.path)
        commands = M.aggregate_subcheck_commands(ROOT, names, 600)
        self.assertEqual(sys.path, path_before)
        self.assertEqual(commands[("run-gates", "validate_implementation_readiness")],
                         "validate-implementation-readiness --subcheck-timeout-seconds 600")
        self.assertEqual(commands[("run-gates", "validate_implementation_readiness")],
                         commands[("audit-governance", "implementation_readiness")])
        self.assertEqual(commands[("run-gates", "verify_spec_lock")], commands[("audit-governance", "spec_lock")])
        self.assertEqual(commands[("run-gates", "lint_contractrefs")], commands[("audit-governance", "support_refs")])
        self.assertNotEqual(commands[("run-gates", "validate_evidence")], commands[("audit-governance", "plan_graph")])


class TimeoutsLiftExitZero(LandingRun):
    """Review L-08, as the brief owner answered it: a subcheck timeout lifts exit 0 to 1, because the
    run was not fully verified; exit 0 stays for a complete run with nothing to report."""

    def run_with(self, *extra_subchecks):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [STALE_HASH], **dict(extra_subchecks)})
        return self.compare()

    def test_a_timeout_alone_exits_one_because_the_run_was_not_fully_verified(self):
        code, out = self.run_with(("lint_path_refs", [timeout_row("lint-path-refs", 1800)]))
        self.assertEqual(code, 1, out)
        self.assertIn("not fully verified and exits 1, not 0", out)
        # The timeout line names the subcheck, how long it ran and the limit.
        self.assertIn("[infrastructure] run-gates/lint_path_refs  subprocess_timeout (lint-path-refs)  "
                      "killed after 1800 s, at its limit of 1800 s", out)
        self.assertIn("1 subcheck did not finish within 1800 s, the limit "
                      "(run-gates/lint_path_refs killed after 1800 s)", out)
        self.assertIn("it cannot exit 0", out)

    def test_a_complete_run_with_nothing_to_report_still_exits_zero(self):
        code, out = self.run_with()
        self.assertEqual(code, 0, out)
        self.assertIn("Nothing to report. The three checks found only what the baseline already knew.", out)
        self.assertNotIn("not fully verified", out)

    def test_the_exit_code_counts_a_timeout_only_where_it_would_otherwise_be_zero(self):
        infra = [{"check": "run-gates", "subcheck": "lint_path_refs", "error": "subprocess_timeout"}]
        blocking = [{"stale": False}]
        self.assertEqual(M.exit_code([], [], [], []), 0)
        self.assertEqual(M.exit_code([], [], [], [], infra), 1)
        self.assertEqual(M.exit_code([{"k": 1}], [], [], [], infra), 1)
        self.assertEqual(M.exit_code([{"k": 1}], [], [], blocking, infra), 2)


class KeptCheckReports(LandingRun):
    """Review L-03: the --json report keeps only the rows it reports, so a replay of a sampled
    subcheck from it cannot see the rest of the sample. --keep-check-reports keeps every printed row."""

    def test_each_check_s_full_report_is_kept_outside_the_repository(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]}, migration=[SPAN_META])
        self.record()
        self.touch("Plans/Touched.md")
        with tempfile.TemporaryDirectory() as keep:
            code, out = self.compare("--keep-check-reports", keep)
            self.assertEqual(code, 0, out)
            self.assertIn(f"full check reports kept in {Path(keep).resolve()}", out)
            self.assertEqual(sorted(path.name for path in Path(keep).iterdir()),
                             ["audit-governance.json", "plan-migration-validate.json", "run-gates.json"])
            kept = json.loads((Path(keep) / "run-gates.json").read_text(encoding="utf-8"))
            self.assertEqual(kept["failures"][0]["failures"], [STALE_HASH])
            migration = json.loads((Path(keep) / "plan-migration-validate.json").read_text(encoding="utf-8"))
            self.assertEqual(migration["failures"], [SPAN_META])

    def test_a_directory_inside_the_repository_is_refused_before_anything_runs(self):
        ran = []
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        inner = self.module.run_check
        self.module.run_check = lambda *a, **k: (ran.append(1), inner(*a, **k))[1]
        code, _ = self.compare("--keep-check-reports", str(self.repo / "kept"))
        self.assertEqual(code, 3)
        self.assertEqual(ran, [])
        self.assertFalse((self.repo / "kept").exists())
        self.assertIn("--keep-check-reports must name a directory outside the repository", self.stderr)


# ------------------------------------------------------------------ keyed from exports (2026-09-24)

# The reviewer's export of validate-plan-graph on plans/ea-certified-anchors-20260924 rebased on b3169c48d9
# (~/PM-Experiments/review-ea-anchors-20260924/chk-validate-plan-graph-export-rebased.json, SHA-256
# c6a0a6d105ae113d6ea58e538314df2deec448483e0a6b2b59cdeb7ba4934063): 133 rows in this order. First 132
# artifact_hash_stale rows of the live plan-sharding evidence bundle, for Plans/storage-plan.md, its 84
# shards, Plans/Goal_Runtime_System.md and its 46 shards; then main's one missing_ref. The artifacts and the
# missing_ref are copied as they are. The hash values are stand-ins: the key drops `expected` and `actual`
# (VALUE_KEYS), and nothing else reads them.
EA_EVIDENCE_BUNDLE = "Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json"
EA_STORAGE_PLAN_SHARDS = (
    "00-index.md", "manifest.json", "001-preamble.md", "002-canonical-owner-section-requirements.md",
    "003-summary.md", "004-table-of-contents.md", "005-1.-definitions-and-concepts.md",
    "006-2.-how-we-re-going-to-do-it.md", "007-3.-implementation-checklist.md",
    "008-4.-impact-on-chat-assistant-interview.md", "009-5.-gaps-and-how-we-address-them.md",
    "010-6.-potential-problems-and-solutions.md",
    "011-7.-backup-restore-compaction-and-optional-storage-enhancements.md",
    "012-8.-implementation-order-and-testing.md", "013-version-history.md",
    "014-scheduler-runtime-safe-point-and-remediation-storage-addendum-20.md",
    "015-runtime-attempt-safe-point-queue-analysis-storage-addendum-2026-.md",
    "016-runtime-attempt-safe-point-queue-analysis-canonical-alignment-20.md",
    "017-runtime-recovery-persistence-and-restart-canonical-alignment-202.md",
    "018-permission-snapshot-storage-and-safe-point-namespace-addendum.md",
    "019-assistant-worktree-binding-storage-addendum.md", "020-8.-web-content-caching-persistence.md",
    "021-owner-consumer-map.md", "022-planunits.md", "023-migration-coverage.md",
    "024-ledger-compile-addendum-pldg-20260614-001.md", "025-ledger-compile-addendum-pldg-20260616-001.md",
    "026-ledger-compile-addendum-pldg-20260616-002.md",
    "027-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md",
    "028-ledger-compile-addendum-pldg-20260622-001-fff.md",
    "029-ledger-compile-addendum-pldg-20260626-001-feature-name.md",
    "030-ledger-compile-addendum-pldg-20260627-001-feature-intake.md",
    "031-ledger-compile-addendum-pldg-20260629-001-feature-name.md",
    "032-ledger-compile-addendum-pldg-20260630-001-feature-intake.md",
    "033-ledger-compile-addendum-pldg-20260703-001-feature-intake.md",
    "034-fable-deferred-action-concrete-repair-addendum-2026-07-08.md",
    "035-fable-remaining-action-plan-audit-lineage-notes-2026-07-08.md",
    "036-usage-gui-propagation-addendum-2026-07-09.md", "037-case-l-durable-state-owner-canon-2026-07-17.md",
    "038-known-37-case-l-owner-materialization.md", "039-pmconcept7-home-workspace-layout-2026-08-04.md",
    "040-run-debug-revival-addendum-2026-07-27.md",
    "041-shared-integration-runtime-persistence-and-migration-addendum-20.md",
    "042-u11-prism-ii-usage-view-state-addendum-2026-08-18.md",
    "043-pmconcept7-recovery-settled-layout-addendum-2026-08-27.md",
    "044-packet-authoritative-storage-disposition-and-redaction-addendum-.md",
    "045-back-seat-driver-contract-family-persistence-disposition-addendu.md",
    "046-forge-backup-v2-and-go-tsnet-storage-redaction-transaction-2026-.md",
    "047-additive-correction-v4-records-replay-and-migration-matrix-2026-.md",
    "048-working-notebook-and-context-transition-storage-addendum-2026-09.md",
    "049-research-decision-disposition-persistence.md",
    "050-compaction-completion-persistence-contract-dl-039-and-dl-040.md",
    "051-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md",
    "052-scoped-browser-event-persistence-2026-09-10.md", "053-jujutsu-d5-owner-requirements-2026-09-11.md",
    "054-run-start-index-consumers-and-checkpoint-2026-09-11.md",
    "055-browser-workspace-created-index-and-checkpoint-2026-09-11.md",
    "056-restore-point-created-consumer-checkpoint-contract.md", "057-restore-point-retention-summary-contract.md",
    "058-run-start-and-restore-created-versioned-index-adoption.md",
    "059-browser-workspace-reset-filtered-checkpoint-2026-09-11.md", "060-first-append-receipt-custody.md",
    "061-goal-body-storage-custody.md", "062-restore-point-deletion-custody-and-checkpoint.md",
    "063-restore-point-delete-original-result-custody.md", "064-restore-point-expired-custody-and-checkpoint.md",
    "065-restore-point-original-admission-and-retained-custody-read-phase.md",
    "066-legal-hold-transition-custody-and-passive-history.md",
    "067-original-standard-certification-receipt-custody.md",
    "068-storage-integrity-finding-custody-and-read-contract.md", "069-platform-capability-decision-custody.md",
    "070-boot-recovery-aggregate-and-original-producer-custody.md",
    "071-boot-earliest-receipt-continuity-and-activation.md",
    "072-recovery-original-action-custody-and-publication.md",
    "073-goal-start-original-command-custody-and-publication.md",
    "074-sp-294-goal-start-original-command-custody-and-publication.md",
    "075-compaction-original-native-source-phase-custody-and-detail-retir.md",
    "076-goal-created-passive-current-reader-and-original-command-members.md",
    "077-original-goal-update-source-physical-custody-and-publication.md",
    "078-sp-314-original-standard-authority-families-and-fresh-whole-stor.md",
    "079-sp-315-certified-producer-current-and-retained-source-disclosure.md",
    "080-sp-316-seven-compact-authority-families-eleven-v7-profile-qualif.md",
    "081-sp-317-two-projection-checkpoint-families-and-exact-rp-projectio.md",
    "082-terminal-workgroup-moved-exact-passive-source-read.md",
)
EA_GOAL_RUNTIME_SHARDS = (
    "00-index.md", "manifest.json", "001-preamble.md", "002-0.-scope.md", "003-1.-ownership-and-consumers.md",
    "004-goal-v2-record-and-retired-fields.md", "005-durable-host-continuation.md", "006-goal-change-authority.md",
    "007-goal-activity-domain-surface.md", "008-internal-workflow-use-of-goal-v2.md",
    "009-retired-goal-structure-and-negative-ownership.md",
    "010-goal-v2-exact-commands-and-required-result-boundaries.md", "011-goal-v2-events.md",
    "012-goal-v1-to-v2-migration.md", "013-goal-v2-verification.md", "014-2.-canonical-planunits.md",
    "015-server-command-gap-owner-closure-goal-handoff-family-2026-09-01.md",
    "016-remaining-runtime-integration-addendum-2026-08-13.md",
    "017-ledger-compile-addendum-pldg-20260630-001-feature-intake.md",
    "018-3.-contracts-schemas-events-or-data-shapes.md", "019-4.-integration-surfaces.md",
    "020-5.-validation-and-acceptance.md", "021-6.-plan-to-node-readiness.md",
    "022-7.-deferred-retired-compatibility-and-non-goals.md", "023-8.-source-lineage-and-governance.md",
    "024-ledger-compile-addendum-pldg-20260616-002.md",
    "025-ledger-compile-addendum-pldg-20260617-001-plans-to-code-handoff.md",
    "026-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md",
    "027-ledger-compile-addendum-pldg-20260703-001-feature-intake.md",
    "028-case-l-durable-goal-recovery-consumer-addendum-2026-07-17.md",
    "029-additive-correction-v4-goal-replay-lineage-completion-guards-and.md",
    "030-working-notebook-authority-boundary-addendum-2026-09-05.md",
    "031-cumulative-v3-goal-activity-detail-and-plan-binding-specificatio.md",
    "032-goal-body-currentness-and-history.md", "033-current-creation-consumers-and-canonical-goal-state.md",
    "034-current-update-consumers-and-accepted-goal-state.md", "035-original-standard-certification-receipt.md",
    "036-original-goal-creation-command-settlement.md", "037-grs-066-original-goal-creation-command-settlement.md",
    "038-passive-original-goal-creation-observation.md",
    "039-original-goal-objective-update-acceptance-and-settlement.md",
    "040-current-workflow-activation-and-certification-child-scope.md",
    "041-grs-082-fresh-standard-workflow-certification-original-source-20.md",
    "042-grs-083-original-certified-producer-composition-and-source-only-.md",
    "043-grs-084-whole-certified-v3-event-identity-released-custody-nativ.md",
    "044-grs-085-mandatory-started-cancelled-certified-prefix-projection-.md",
)
PLAN_GRAPH_MISSING_REF = {"error": "missing_ref", "node_id": "pm.p6.personas-ledger-transfer", "output": ".gitignore",
                          "output_ref": ".gitignore", "path": "Plans/plan_graph.json"}


def ea_anchors_rows(kind="artifact_hash_stale"):
    """The reviewer's export, with every artifact row's error kind replaced by `kind` for the negative case."""
    artifacts = (["Plans/storage-plan.md"] + [f"Plans/_shards/storage-plan/{name}" for name in EA_STORAGE_PLAN_SHARDS]
                 + ["Plans/Goal_Runtime_System.md"]
                 + [f"Plans/_shards/goal_runtime_system/{name}" for name in EA_GOAL_RUNTIME_SHARDS])
    rows = [{"path": EA_EVIDENCE_BUNDLE, "artifact": artifact, "error": kind,
             "expected": hashlib.sha256(f"expected {artifact}".encode()).hexdigest(),
             "actual": hashlib.sha256(f"actual {artifact}".encode()).hexdigest()} for artifact in artifacts]
    return rows + [dict(PLAN_GRAPH_MISSING_REF)]


def contract_rows(count, touched_at=None, touched_ref="#/$defs/moved"):
    """validate-prd-planning-runtime-contracts rows: unresolved local refs in one schema, and optionally one
    in Plans/Touched.schema.json at position `touched_at`."""
    rows = [{"path": "Plans/home_layout_event_contracts.schema.json", "error": "unresolved_local_ref",
             "ref": f"#/$defs/row{n}"} for n in range(count)]
    if touched_at is not None:
        rows[touched_at] = {"path": "Plans/Touched.schema.json", "error": "unresolved_local_ref", "ref": touched_ref}
    return rows


def same_validator_argv(root, names, timeout_seconds):
    """same_validator_commands, as the argument lists run_export is handed."""
    return {key: [line] for key, line in same_validator_commands(root, names, timeout_seconds).items()}


def flat(text):
    """The summary with its wrapped lines joined, so a phrase can be found across a line break."""
    return " ".join(line.strip() for line in text.splitlines())


class ValidatorCostReport(LandingRun):
    def test_the_json_report_lists_the_time_and_memory_of_every_validator(self):
        self.stub(gates={"verify_spec_lock": [], "json_syntax": []}, audit={"json_syntax": []})
        measured = {"elapsed_seconds": 4.5, "cpu_seconds": 4.25, "peak_memory_mb": 52, "reused_run": False}
        inner = self.module.run_check

        def run_check(name, *args, **kwargs):
            report = inner(name, *args, **kwargs)
            if name == "run-gates":
                report["checks"]["json_syntax"].update(measured)
            elif name == "audit-governance":
                report["json_syntax"].update({**measured, "reused_run": True})
            else:
                report.update(measured)
            return report

        self.module.run_check = run_check
        self.record()
        code, out = self.compare("--json")
        self.assertEqual(code, 0, out + self.stderr)
        self.assertEqual(json.loads(out)["validator_costs"], [
            {"check": "run-gates", "subcheck": "json_syntax", **measured},
            {"check": "audit-governance", "subcheck": "json_syntax", **measured, "reused_run": True},
            {"check": "plan-migration-validate", "subcheck": "", **measured},
        ])

    def cost_of_a_check_that_holds(self, held_mb):
        script = self.repo / "scripts/pm-plan-migration.py"
        script.parent.mkdir(exist_ok=True)
        script.write_text(f"held = bytearray(b'x') * ({held_mb} * 2**20)\n"
                          'print(\'{"status": "pass", "failures": []}\')\n', encoding="utf-8")
        return M.run_check("plan-migration-validate", self.repo, "Plans/.plan_migration/run-017", 30)

    def test_a_check_that_reports_no_cost_gets_the_cost_of_its_process(self):
        report = self.cost_of_a_check_that_holds(600)
        self.assertEqual((report["status"], report["failures"], report["reused_run"]), ("pass", [], False))
        self.assertGreater(report["elapsed_seconds"], 0)
        if hasattr(os, "wait4"):
            self.assertGreater(report["peak_memory_mb"], 600)
            self.assertGreaterEqual(report["cpu_seconds"], 0)

    def test_a_check_smaller_than_the_program_that_starts_it_gets_no_peak_of_its_own(self):
        self.assertIsNone(self.cost_of_a_check_that_holds(0)["peak_memory_mb"])


class ExportKeyedSubchecks(LandingRun):
    """The exports brief of 2026-09-24. A subcheck that prints only a sample is keyed from the complete
    export its command writes, when the export's total equals the printed total and the baseline holds its
    rows in full. It is then not truncated, and the kind rules judge every row. Otherwise the truncated rule
    applies as before, and the summary says which case and why.

    The motivating case is plans/ea-certified-anchors-20260924, rebased on b3169c48d9. It edits two canon
    documents, and validate_plan_graph rises from main's 1 to 133, past both print caps, so the check exited
    2 on staleness that the rule says never stops a landing."""

    TOUCHED = ("Plans/Goal_Runtime_System.md", "Plans/storage-plan.md",
               "Plans/_shards/storage-plan/00-index.md", "Plans/.plan_index/plan_units.jsonl")
    PRD_RG, PRD_AG, PRD = ("validate_prd_planning_runtime_contracts", "prd_planning_runtime_contracts",
                           "validate-prd-planning-runtime-contracts")

    def setUp(self):
        super().setUp()
        self.module.aggregate_subcheck_argv = same_validator_argv
        self.exports = {}
        self.export_calls = []

        def run_export(root, argv, timeout_seconds, env=None, slot_pool=None):
            self.export_calls.append(list(argv))
            rows = self.exports.get(argv[0], "unreadable")
            if rows == "timeout":
                return {"report": None, "timed_out": True, "error": None, "elapsed_seconds": timeout_seconds}
            if rows == "unreadable":
                return {"report": None, "timed_out": False, "error": "its report is not JSON (stand-in)",
                        "elapsed_seconds": 0.1}
            answer, returncodes = rows if isinstance(rows, tuple) else (
                {"check": argv[0], "status": "fail" if rows else "pass", "failures": [dict(row) for row in rows]}, [])
            return {"report": answer, "timed_out": False, "error": None, "elapsed_seconds": 0.1, "returncodes": returncodes}
        self.module.run_export = run_export

    def test_an_export_that_is_no_answer_ends_a_page_check_as_exit_three_and_leaves_another_check_to_its_sample(self):
        rows = [{"error": "size_diff", "actual": f"button {number}"} for number in range(60)]
        red = {"status": "fail", "failures": rows, "returncode": 1}
        killed, late = ({"error": "validator_killed_by_signal"}, {"error": "subcheck_timeout"})
        sampled, keyed = 2, 1
        for name, export, page, other in (
            ("complete", (red, [1]), 2, keyed), ("of an earlier run", (red, []), 2, keyed),
            ("without the exit code of its script", ({"status": "fail", "failures": rows}, []), 2, keyed),
            ("green with rows", ({**red, "status": "pass"}, []), 3, keyed),
            ("green with rows and exit 0", ({**red, "status": "pass", "returncode": 0}, [0]), 3, keyed),
            ("its script ended with 0", ({**red, "returncode": 0}, [1]), 3, keyed),
            ("its script ended with 2", ({**red, "returncode": 2}, [1]), 3, keyed),
            ("it ended with 0", (red, [0]), 3, keyed), ("it ended with 2", (red, [2]), 3, keyed),
            ("one row fewer", ({**red, "failures": rows[1:]}, [1]), 3, sampled),
            ("one row more", ({**red, "failures": [*rows, rows[0]]}, [1]), 3, sampled),
            ("other rows", ({**red, "failures": [{"error": "size_diff", "actual": n, "by": n} for n in range(60)]}, [1]), 3, sampled),
            ("killed", ({**red, "failures": [*rows[:59], killed]}, [1]), 3, sampled),
            ("out of time", ({**red, "failures": [*rows[:59], late]}, [1]), 3, sampled),
            ("no output", ({**red, "failures": [*rows[:50], {"error": "validator_no_output"}, *rows[51:]]}, [1]), 3, None),
            ("unreadable", "unreadable", 3, sampled), ("timeout", "timeout", 3, sampled),
        ):
            for subcheck, expected in (("validate_pm7_canon", page), ("validate_settings_layering", other)):
                if expected is None:
                    continue
                with self.subTest(name, subcheck=subcheck):
                    self.setUp()
                    self.stub(gates={subcheck: []})
                    self.record()
                    self.touch("scripts/tool.py")
                    self.stub(gates={subcheck: (rows, 60)})
                    self.exports[subcheck.replace("_", "-")] = export
                    code, out = self.compare("--json")
                    recorded = Path(self.repo, "recorded.json")
                    baseline = self.run_main("--record-baseline", "--baseline", "recorded.json")[0]
                    self.assertEqual((code, baseline, recorded.exists()), (expected, 3, False) if expected == 3 else (expected, 0, True))
                    if expected == 3:
                        self.assertEqual(out, "")
                        self.assertIn(f"check again. {subcheck}: its export (validate-pm7-canon) ", self.stderr)

    def land_ea_anchors(self, rows, export=None, argv=()):
        """main's one missing_ref in both copies of the plan-graph validator at the baseline; on the branch,
        the two documents and their regenerated files, and `rows`, of which each copy prints 50 or 100."""
        self.stub(gates={"validate_plan_graph": [PLAN_GRAPH_MISSING_REF]}, audit={"plan_graph": [PLAN_GRAPH_MISSING_REF]})
        self.record()
        for rel in self.TOUCHED:
            self.touch(rel)
        self.stub(gates={"validate_plan_graph": (rows, len(rows))}, audit={"plan_graph": (rows, len(rows))})
        self.exports["validate-plan-graph"] = rows if export is None else export
        return self.compare(*argv)

    def test_the_complete_rows_of_a_page_check_say_that_they_block(self):
        rows = [{"error": "size_diff", "actual": f"button {number}"} for number in range(60)]
        for subcheck, said, code in (("validate_pm7_canon", "blocking", 2), ("validate_settings_layering", "new", 1)):
            with self.subTest(subcheck):
                self.setUp()
                self.stub(gates={subcheck: []})
                self.record()
                self.touch("scripts/tool.py")
                self.stub(gates={subcheck: (rows, 60)})
                self.exports[subcheck.replace("_", "-")] = rows
                got, out = self.compare("--json")
                exported, = json.loads(out)["exports"]["subchecks"]
                self.assertEqual((got, exported["case"], exported["classes"]), (code, "keyed", {said: 60}))
                self.record()
                got, out = self.compare("--json")
                exported, = json.loads(out)["exports"]["subchecks"]
                self.assertEqual((got, exported["case"], exported["classes"]), (0, "keyed", {"in a baseline bucket": 60}))

    def land_readiness(self, rows, export="unreadable"):
        before = [registry_row(n) for n in range(124)]
        self.stub(gates={self.RG_READINESS: before}, audit={self.AG_READINESS: before})
        self.exports["validate-implementation-readiness"] = before
        self.record()
        for touched in ("Plans/Touched.md", "Plans/storage_value_registry.json"):
            self.touch(touched)
        after = [drift("Plans/Touched.md"), *rows]
        self.stub(gates={self.RG_READINESS: after}, audit={self.AG_READINESS: after})
        self.exports["validate-implementation-readiness"] = after if export == "read" else export
        return self.compare()

    def test_a_readiness_sample_that_turned_over_is_judged_row_by_row_from_the_export(self):
        turned_over = [registry_row(n) for n in reversed(range(124))]
        for rows, export, expected in ((turned_over, "read", 1),
                                       ([*turned_over[:-1], registry_row(999)], "read", 2),
                                       (turned_over, "unreadable", 2)):
            with self.subTest(export=export, last=rows[-1]):
                self.setUp()
                code, out = self.land_readiness(rows, export)
                self.assertEqual(code, expected, out)

    def record_contracts(self, rows):
        """A baseline in which both copies of the contracts validator print a sample of `rows` and are keyed
        from its export."""
        self.stub(gates={self.PRD_RG: rows}, audit={self.PRD_AG: rows})
        self.exports[self.PRD] = rows
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out + self.stderr)
        return out, json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))

    def test_q5_export_replacement_keeps_rename_staleness_and_the_preexisting_missing_ref(self):
        """Exercise main's context handoff and row replacement, with both renamed rows past both print caps."""
        evidence = RenamedShardStaleness.EVIDENCE
        pairs = ((RenamedShardStaleness.OLD, RenamedShardStaleness.NEW),
                 (RenamedShardStaleness.OLD_SCHEMA, RenamedShardStaleness.NEW_SCHEMA))
        source = self.repo / evidence
        source.parent.mkdir(parents=True)
        source.write_text("{}\n")
        paths = [evidence]
        for old, new in pairs:
            target = self.repo / old
            target.parent.mkdir(parents=True)
            target.write_text("shard\n")
            manifest = target.parent / "manifest.json"
            manifest.write_text(json.dumps({"shards": [{"shard_id": target.name.split("-")[0], "path": old}]}))
            paths.extend([old, str(manifest.relative_to(self.repo))])
        self.git("add", "--", *paths)
        self.git("commit", "-qm", "Q5 base evidence and shards")
        self.base = self.git("rev-parse", "HEAD").strip()
        padding = [{"path": evidence, "error": "artifact_hash_stale", "artifact": f"Plans/owner-{n}.md"}
                   for n in range(101)]
        unrelated = {"path": evidence, "error": "missing_ref",
                     "artifact_ref": "Plans/_shards/storage_value_registry/631-lines-125818-125835.md"}
        baseline_rows = padding + [unrelated]
        self.stub(gates={"validate_evidence": baseline_rows}, audit={"evidence": baseline_rows})
        self.exports["validate-evidence"] = baseline_rows
        self.record()
        for old, new in pairs:
            self.git("mv", old, new)
            manifest = (self.repo / new).parent / "manifest.json"
            manifest.write_text(json.dumps({"shards": [{"shard_id": Path(new).name.split("-")[0], "path": new}]}))
            self.git("add", "--", str(manifest.relative_to(self.repo)))
        self.git("commit", "-qm", "Q5 regenerate line-range shards")
        rows = baseline_rows + [{"path": evidence, "error": "missing_ref", "artifact_ref": old} for old, new in pairs]
        self.stub(gates={"validate_evidence": rows}, audit={"evidence": rows})
        self.exports["validate-evidence"] = rows
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 1, out + self.stderr)
        self.assertEqual(report["blocking"], 0)
        self.assertEqual(len(report["exports"]["subchecks"]), 2)
        self.assertTrue(all(row["case"] == "keyed" for row in report["exports"]["subchecks"]))
        grown = [row for row in report["grown_buckets"] if "|missing_ref|" in row["bucket"]]
        self.assertEqual(len(grown), 2)
        self.assertTrue(all((row["baseline_count"], row["count"], row["renamed_shard_refs"], row["stale"]) ==
                            (1, 3, 2, True) for row in grown))
        renamed = [row for row in report["new"] if row["error"] == "missing_ref"]
        self.assertEqual(len(renamed), 4)
        self.assertTrue(all(row["stale"] for row in renamed))

    def test_the_reviewers_export_is_keyed_and_exits_one(self):
        """132 artifact_hash_stale rows on the two edited documents and their shards, and main's one
        missing_ref: staleness and pre-existing, every row keyed from the export, so exit 1, not 2."""
        rows = ea_anchors_rows()
        self.assertEqual((len(rows), sum(row["error"] == "artifact_hash_stale" for row in rows)), (133, 132))
        code, out = self.land_ea_anchors(rows)
        self.assertEqual(code, 1, out)
        for check, subcheck, printed in (("run-gates", "validate_plan_graph", 50), ("audit-governance", "plan_graph", 100)):
            self.assertIn(f"[keyed    ] {check}/{subcheck} ({printed} of 133 printed): its export (validate-plan-graph) "
                          "holds all 133 rows, the printed total: 132 staleness, 1 pre-existing", out)
            self.assertIn(f"[keyed    ] {check}/{subcheck}  1 -> 133 (keyed from its export", out)
        self.assertIn("2 subchecks print only a sample of their failures in this run; 2 of them are keyed from the "
                      "export of their command", out)
        self.assertEqual(self.export_calls, [["validate-plan-graph"]])  # one run serves both copies
        self.assertNotIn("[blocking", out)
        self.assertIn("Naming a path this branch touches: 4", out)
        self.assertIn("      4  artifact_hash_stale", out)
        self.assertIn("with every failure keyed from its export", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 0)
        self.assertEqual((len(report["new"]), {row["error"] for row in report["new"]}, {row["stale"] for row in report["new"]}),
                         (264, {"artifact_hash_stale"}, {True}))
        self.assertEqual(sorted(path for row in report["on_branch"] for path in row["branch_paths"]),
                         ["Plans/Goal_Runtime_System.md"] * 2 + ["Plans/storage-plan.md"] * 2)
        self.assertTrue(all(row["stale"] for row in report["on_branch"]))
        # The missing_ref is unchanged and names no branch file: counted as pre-existing, not listed.
        self.assertEqual(report["pre_existing"], [])
        self.assertEqual([(row["check"], row["case"], row["exported"], row["classes"]) for row in report["exports"]["subchecks"]],
                         [("run-gates", "keyed", 133, {"staleness": 132, "pre-existing": 1}),
                          ("audit-governance", "keyed", 133, {"staleness": 132, "pre-existing": 1})])
        self.assertEqual(report["subchecks_compared_by_total_only"], [])
        self.assertEqual(report["checks"]["run-gates"]["subchecks"]["validate_plan_graph"],
                         {"reported": 133, "sampled": 50, "exported": 133})
        self.assertEqual([(row["subcheck"], row["truncated"], row.get("keyed_from_export")) for row in report["grown_subchecks"]],
                         [("plan_graph", False, True), ("validate_plan_graph", False, True)])

    def test_the_same_rows_with_a_kind_that_is_not_staleness_exit_two(self):
        code, out = self.land_ea_anchors(ea_anchors_rows(kind="missing_artifact"))
        self.assertEqual(code, 2, out)
        self.assertIn("[keyed    ] run-gates/validate_plan_graph (50 of 133 printed): its export (validate-plan-graph) holds "
                      "all 133 rows, the printed total: 130 new, 2 blocking, 1 pre-existing", out)
        self.assertIn(f"[blocking    ] run-gates/validate_plan_graph  missing_artifact  {EA_EVIDENCE_BUNDLE}", out)
        self.assertIn(f"[blocking    ] audit-governance/plan_graph  missing_artifact  {EA_EVIDENCE_BUNDLE}", out)
        self.assertIn("4 items the baseline does not excuse", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual(report["blocking"], 4)
        self.assertEqual(sorted(path for row in report["on_branch"] for path in row["branch_paths"]),
                         ["Plans/Goal_Runtime_System.md"] * 2 + ["Plans/storage-plan.md"] * 2)
        self.assertFalse(any(row["stale"] for row in report["on_branch"]))

    def test_an_export_whose_total_disagrees_falls_back_to_the_truncated_rule_and_says_why(self):
        rows = ea_anchors_rows()
        code, out = self.land_ea_anchors(rows, export=rows[:-1])
        self.assertEqual(code, 2, out)
        self.assertIn("[not keyed] run-gates/validate_plan_graph (50 of 133 printed): its export (validate-plan-graph) holds "
                      "132 rows, but the printed total is 133; the truncated rule applies", out)
        self.assertIn("[not keyed] audit-governance/plan_graph (100 of 133 printed): its export (validate-plan-graph) holds "
                      "132 rows, but the printed total is 133; the truncated rule applies", out)
        self.assertIn("[blocking ] run-gates/validate_plan_graph  1 -> 133 (only 50 of 133 are printed, so what was added "
                      "cannot be matched)", out)
        self.assertIn("[blocking ] audit-governance/plan_graph  1 -> 133 (only 100 of 133 are printed", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual([(row["case"], row["keyed"], row["exported"]) for row in report["exports"]["subchecks"]],
                         [("total_mismatch", False, 132)] * 2)
        self.assertEqual(report["checks"]["run-gates"]["subchecks"]["validate_plan_graph"], {"reported": 133, "sampled": 50})
        self.assertEqual(report["subchecks_compared_by_total_only"],
                         ["audit-governance/plan_graph", "run-gates/validate_plan_graph"])
        self.assertEqual(report["blocking"], 2)

    def test_a_printed_row_the_export_does_not_hold_falls_back_at_an_equal_total(self):
        """Review X-09: the export is a second run. When a row the aggregate printed is not among its rows, at an
        equal total, the second run did not see what the aggregate saw, and the printed row must still be judged."""
        rows = ea_anchors_rows()
        printed = list(rows)
        printed[5] = {"path": "Plans/storage-plan.md", "error": "missing_ref", "ref": "#gone"}
        code, out = self.land_ea_anchors(printed, export=rows)
        self.assertEqual(code, 2, out)
        self.assertIn("[not keyed] run-gates/validate_plan_graph (50 of 133 printed): its export (validate-plan-graph) holds "
                      "all 133 rows, but 1 of the rows the aggregate printed is not among them; the truncated rule applies", out)
        self.assertIn("[blocking    ] run-gates/validate_plan_graph  missing_ref  Plans/storage-plan.md", out)

    def test_an_export_that_times_out_or_cannot_be_read_falls_back_and_says_so(self):
        for export, reason in (("timeout", "did not finish within 1800 s"),
                               ("unreadable", "could not be read: its report is not JSON (stand-in)")):
            with self.subTest(export=export):
                self.setUp()
                code, out = self.land_ea_anchors(ea_anchors_rows(), export=export)
                self.assertEqual(code, 2, out)
                self.assertIn(f"[not keyed] run-gates/validate_plan_graph (50 of 133 printed): its export "
                              f"(validate-plan-graph) {reason}; the truncated rule applies", out)
                self.assertIn("[blocking ] run-gates/validate_plan_graph  1 -> 133", out)
                # The subcheck itself finished: an export that did not is no infrastructure result.
                self.assertIn("Infrastructure results, not failures of this tree (never new, growth or blocking): 0", out)

    def test_a_command_without_a_complete_export_keeps_the_truncated_rule_and_is_never_run(self):
        closure = [{"path": "Plans/.audits/_semantic_closure_registry.jsonl", "error": "audit_closure_validator_error",
                    "detail": f"closure row {n} lacks its evidence"} for n in range(201)]
        self.stub(gates={"validate_audit_closure": (closure, 200)}, audit={"audit_closure": (closure, 200)})
        self.module.target_closure_export_support = lambda root: False
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"validate_audit_closure": (closure, 201)}, audit={"audit_closure": (closure, 201)})
        self.module.target_closure_export_support = lambda root: False
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[not keyed] run-gates/validate_audit_closure (50 of 201 printed): validate-audit-closure writes no "
                      "complete export: cmd_validate_audit_closure keeps only the first 200 of pm-audit-closure.py's "
                      "errors, so its own report is a sample whenever there are more; the truncated rule applies", out)
        self.assertIn("[blocking ] run-gates/validate_audit_closure  200 -> 201", out)
        self.assertEqual(self.export_calls, [])

    def test_a_baseline_that_holds_only_a_sample_is_not_compared_with_an_export(self):
        """Until a baseline is recorded from exports, a subcheck it holds only a sample of keeps the
        truncated rule: complete rows now against a sample then would read pre-existing failures as grown."""
        rows = contract_rows(120)
        self.stub(gates={self.PRD_RG: rows}, audit={self.PRD_AG: rows})
        self.exports[self.PRD] = "unreadable"
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out)
        self.assertIn("[not keyed] run-gates/validate_prd_planning_runtime_contracts (50 of 120 printed): its export "
                      "(validate-prd-planning-runtime-contracts) could not be read: its report is not JSON (stand-in); "
                      "the baseline records only its printed sample, so landings keep the truncated rule for it", out)
        baseline = json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(baseline["checks"]["run-gates"]["subchecks"][self.PRD_RG], {"reported": 120, "sampled": 50})
        self.assertEqual(baseline["export_buckets"], [])
        calls = len(self.export_calls)
        self.touch("Plans/Touched.md")
        self.exports[self.PRD] = rows
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.export_calls), calls)  # nothing to compare an export with, so none is run
        self.assertIn("[not keyed] run-gates/validate_prd_planning_runtime_contracts (50 of 120 printed): the baseline "
                      "printed 50 of its 120 and recorded no export, so it holds no complete rows to compare an export "
                      "with; the truncated rule applies", out)

    def test_a_baseline_recorded_from_exports_keys_rows_beyond_the_printed_sample(self):
        """The row on the touched schema sits at 110 of 120, past both print caps, where the truncated rule
        never saw it. Recorded from the export, the baseline holds it, and each landing judges it."""
        out, baseline = self.record_contracts(contract_rows(120, touched_at=110))
        self.assertIn("export buckets: 4, the complete rows of 2 subchecks keyed from their export", out)
        self.assertIn("complete exports, read in scripts/pm-plans-verify.py", out)  # the record run lists them too
        self.assertIn("[keyed    ] run-gates/validate_prd_planning_runtime_contracts (50 of 120 printed): its export "
                      "(validate-prd-planning-runtime-contracts) holds all 120 rows, the printed total", out)
        self.assertEqual(baseline["checks"]["run-gates"]["subchecks"][self.PRD_RG],
                         {"reported": 120, "sampled": 50, "exported": 120})
        self.assertEqual(baseline["checks"]["audit-governance"]["subchecks"][self.PRD_AG],
                         {"reported": 120, "sampled": 100, "exported": 120})
        self.assertEqual([(row["check"], row["count"]) for row in baseline["export_buckets"]
                          if row["path"] == "Plans/Touched.schema.json"], [("audit-governance", 1), ("run-gates", 1)])
        self.assertFalse(any(row["path"] == "Plans/Touched.schema.json" for row in baseline["buckets"]))

        self.touch("Plans/Touched.schema.json")
        swapped = contract_rows(120, touched_at=110, touched_ref="#/$defs/renamed")
        self.stub(gates={self.PRD_RG: swapped}, audit={self.PRD_AG: swapped})
        self.exports[self.PRD] = swapped
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("holds all 120 rows, the printed total: 119 pre-existing, 1 blocking", out)

        kept = contract_rows(120, touched_at=110)
        self.stub(gates={self.PRD_RG: kept}, audit={self.PRD_AG: kept})
        self.exports[self.PRD] = kept
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("[pre-existing] run-gates/validate_prd_planning_runtime_contracts  unresolved_local_ref  "
                      "Plans/Touched.schema.json  1 -> 1", out)
        self.assertIn("holds all 120 rows, the printed total: 120 pre-existing", out)
        # The control: with the export gone the same row is past the sample and unseen, as before.
        self.exports[self.PRD] = "timeout"
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        self.assertIn("Naming a path this branch touches: 0", out)

        # A row added on the touched schema: its bucket grew, so it blocks, and it is named.
        added = kept + [{"path": "Plans/Touched.schema.json", "error": "unresolved_local_ref", "ref": "#/$defs/added"}]
        self.stub(gates={self.PRD_RG: added}, audit={self.PRD_AG: added})
        self.exports[self.PRD] = added
        code, out = self.compare()
        self.assertEqual(code, 2, out)
        self.assertIn("[blocking    ] run-gates/validate_prd_planning_runtime_contracts  unresolved_local_ref  "
                      "Plans/Touched.schema.json", out)
        self.assertIn("[keyed    ] run-gates/validate_prd_planning_runtime_contracts  120 -> 121 (keyed from its export", out)
        self.assertNotIn("cannot be matched", out)

    def test_an_export_that_falls_back_after_an_exported_baseline_compares_the_printed_samples(self):
        """The baseline keeps its printed rows beside the exported ones, so a fallback compares sample with
        sample, as before: 50 -> 50, not the export's 119 against a sample of 50."""
        self.record_contracts(contract_rows(120, touched_at=110))
        self.touch("Plans/home_layout_event_contracts.schema.json")
        self.exports[self.PRD] = "timeout"
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("did not finish within 1800 s; the truncated rule applies", out)
        self.assertIn("[pre-existing] run-gates/validate_prd_planning_runtime_contracts  unresolved_local_ref  "
                      "Plans/home_layout_event_contracts.schema.json  50 -> 50", out)
        self.assertNotIn("[improved", out)
        self.assertIn("Checks whose failure count rose: 0", out)

    def test_a_killed_export_falls_back_with_signal_wording(self):
        self.record_contracts(contract_rows(120))
        self.exports[self.PRD] = [killed_row()]
        code, out = self.compare("--json")
        self.assertEqual(code, 0, out)
        rows = json.loads(out)["exports"]["subchecks"]
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["case"], "export_killed")
            self.assertIn("was killed by a signal", row["reason"])

    def test_a_readiness_copy_recorded_from_its_export_is_judged_on_its_own_rows(self):
        """Review L-07 judges a sampled run-gates copy by its complete audit-governance copy. The storage
        registry shape, recorded from its export, is complete at the baseline, so the run-gates copy needs
        no pairing: it is compared with the rows the baseline recorded from the export."""
        self.module.aggregate_subcheck_commands = same_validator_commands
        rg, ag = "validate_implementation_readiness", "implementation_readiness"
        at_baseline = [registry_row(n) for n in range(78)] + [self_test_row(*[f"check_{n}" for n in range(7)])]
        self.stub(gates={rg: at_baseline}, audit={ag: at_baseline})
        self.exports["validate-implementation-readiness"] = at_baseline
        self.record()
        self.touch("scripts/pm-implementation-readiness.py")
        on_branch = [registry_row(n) for n in range(32)] + [self_test_row("check_0", "check_1", "check_2")]
        self.stub(gates={rg: on_branch}, audit={ag: on_branch})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("compared with the complete rows the baseline recorded from their export, since they print every "
                      "failure now: run-gates/validate_implementation_readiness", out)
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((report["validator_pairs"], report["blocking"]), ([], 0))
        self.assertEqual(report["exports"]["compared_with_baseline_exports"], ["run-gates/validate_implementation_readiness"])
        self.assertEqual({(row["check"], row["standing"]) for row in report["on_branch"]},
                         {("run-gates", "pre-existing"), ("audit-governance", "pre-existing")})

    def test_the_run_header_lists_the_commands_that_write_a_complete_export(self):
        self.stub(gates={"verify_spec_lock": [STALE_HASH]})
        self.record()
        self.touch("Plans/Touched.md")
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        header = flat(out.split("\n\n", 1)[0])
        self.assertIn("complete exports, read in scripts/pm-plans-verify.py: the report each of these 42 commands writes "
                      "with --report holds every row it counts, so a subcheck that runs one and prints only a sample is "
                      "keyed from it when its total equals the printed total:", header)
        for command in sorted(M.EXPORT_COMMANDS):
            self.assertIn(f" {command}", header)
        self.assertNotIn("no complete export:", header)
        self.assertEqual(self.export_calls, [])
        report = json.loads(self.compare("--json")[1])
        self.assertEqual((len(report["exports"]["complete_export_commands"]), report["exports"]["subchecks"]), (42, []))
        self.assertEqual(sorted(report["exports"]["no_complete_export"]), [])

        # Historical targets without landing_closure_export_v1 still list validate-audit-closure under no_complete_export.
        self.module.target_closure_export_support = lambda root: False
        legacy_code, legacy_out = self.compare()
        self.assertEqual(legacy_code, 0, legacy_out)
        legacy_header = flat(legacy_out.split("\n\n", 1)[0])
        self.assertIn("these 41 commands writes", legacy_header)
        self.assertIn("no complete export: validate-audit-closure, because cmd_validate_audit_closure keeps only the "
                      "first 200 of pm-audit-closure.py's errors", legacy_header)
        legacy_report = json.loads(self.compare("--json")[1])
        self.assertEqual(len(legacy_report["exports"]["complete_export_commands"]), 41)
        self.assertEqual(sorted(legacy_report["exports"]["no_complete_export"]), ["validate-audit-closure"])

    def test_kept_check_reports_keep_each_export(self):
        with tempfile.TemporaryDirectory() as keep:
            code, out = self.land_ea_anchors(ea_anchors_rows(), argv=("--keep-check-reports", keep))
            self.assertEqual(code, 1, out)
            kept = json.loads((Path(keep) / "exports" / "validate-plan-graph.json").read_text(encoding="utf-8"))
            self.assertEqual((kept["argv"], kept["timed_out"], len(kept["report"]["failures"])),
                             (["validate-plan-graph"], False, 133))

    def test_the_real_map_reads_every_aggregate_command_as_a_complete_export(self):
        """The enumeration against scripts/pm-plans-verify.py as it stands: every subcheck the two aggregates
        run maps to a command in EXPORT_COMMANDS, and both copies of a validator run one command line. A
        command added to the aggregates later fails here until someone reads it."""
        import ast
        tree = ast.parse((ROOT / "scripts" / "pm-plans-verify.py").read_text(encoding="utf-8"))
        names = {}
        spec_functions = {"run_gates_check_specs": "run-gates",
                          "audit_governance_check_specs": "audit-governance"}
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in spec_functions:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Return) and isinstance(sub.value, ast.List):
                        names[spec_functions[node.name]] = {
                            element.elts[0].value for element in sub.value.elts}
        path_before = list(sys.path)
        argv = M.aggregate_subcheck_argv(ROOT, names, 600)
        self.assertEqual(sys.path, path_before)
        commands = {line[0] for line in argv.values()}
        self.assertEqual(commands - M.EXPORT_COMMANDS, set(M.NO_EXPORT_COMMANDS))
        self.assertEqual(M.EXPORT_COMMANDS - commands, set())
        self.assertEqual(M.NO_EXPORT_COMMANDS, {})
        for rg, ag in (("validate_plan_graph", "plan_graph"), ("validate_evidence", "evidence"),
                       ("validate_prd_planning_runtime_contracts", "prd_planning_runtime_contracts"),
                       ("validate_implementation_readiness", "implementation_readiness"),
                       ("validate_audit_closure", "audit_closure")):
            self.assertEqual(argv[("run-gates", rg)], argv[("audit-governance", ag)], rg)
        self.assertEqual(argv[("run-gates", "validate_plan_graph")], ["validate-plan-graph"])
        self.assertEqual(M.aggregate_subcheck_commands(ROOT, {"run-gates": {"validate_implementation_readiness"}}, 600),
                         {("run-gates", "validate_implementation_readiness"):
                          "validate-implementation-readiness --subcheck-timeout-seconds 600"})


class AuditClosureCompleteExport(LandingRun):
    """Stream C fix79: validate-audit-closure writes a complete export, keyed in both aggregates so
    stale closure hashes over the print cap (and over the old 200 cap) are classified individually."""

    RG = "validate_audit_closure"
    AG = "audit_closure"
    CMD = "validate-audit-closure"
    REGISTRY = CLOSURE_REGISTRY
    C_EVIDENCE = Path(
        "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/fix79/landcheck/"
        "validate-audit-closure-207887b456.json"
    )
    C_EVIDENCE_SHA256 = "94850e55407423e5a66b7dfb46ddca9fa61741042ec9e3095ddb00d008de79d3"

    def setUp(self):
        super().setUp()
        self.module.aggregate_subcheck_argv = same_validator_argv
        self.exports = {}
        self.export_calls = []

        def run_export(root, argv, timeout_seconds, env=None, slot_pool=None):
            self.export_calls.append(list(argv))
            rows = self.exports.get(argv[0], "unreadable")
            if rows == "timeout":
                return {"report": None, "timed_out": True, "error": None, "elapsed_seconds": timeout_seconds}
            if rows == "unreadable":
                return {"report": None, "timed_out": False, "error": "its report is not JSON (stand-in)",
                        "elapsed_seconds": 0.1}
            return {"report": {"check": argv[0], "status": "fail" if rows else "pass",
                               "failures": [dict(row) for row in rows]},
                    "timed_out": False, "error": None, "elapsed_seconds": 0.1}

        self.module.run_export = run_export

    def stale_closure_row(self, line: int, target: str) -> dict:
        return {
            "path": self.REGISTRY,
            "error": "audit_closure_validator_error",
            "detail": (
                f"{self.REGISTRY}:{line}: owner_evidence_hashes for {target} is stale "
                f"(stored {'a' * 64}, current {'b' * 64})"
            ),
        }

    def nonstale_closure_row(self, line: int, target: str) -> dict:
        return {
            "path": self.REGISTRY,
            "error": "audit_closure_validator_error",
            "detail": f"{self.REGISTRY}:{line}: owner_evidence_hashes anchor {target} no longer resolves: missing",
        }

    def baseline_40(self) -> list[dict]:
        rows = [self.stale_closure_row(400 + n, f"Plans/Base_{n:02d}.md") for n in range(39)]
        rows.append(reopened_rows(93))
        self.stub(gates={self.RG: rows}, audit={self.AG: rows})
        self.record()
        return rows

    def stale_291(self) -> list[dict]:
        rows = [
            self.stale_closure_row(
                1000 + n,
                f"Plans/Media_Generation_and_Capabilities.md#unit=MGAC-{n:03d}" if n % 2 == 0
                else f"Plans/Tools.md#unit=T-{n:03d}",
            )
            for n in range(290)
        ]
        rows.append(reopened_rows(93))
        return rows

    def test_closure_over_print_cap_with_only_stale_errors_is_keyed_and_exits_one(self):
        self.baseline_40()
        self.touch("Plans/Media_Generation_and_Capabilities.md")
        self.touch("Plans/Tools.md")
        rows = self.stale_291()
        self.stub(gates={self.RG: rows}, audit={self.AG: rows})
        self.exports[self.CMD] = rows
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 1, out)
        self.assertEqual(report["blocking"], 0)
        self.assertEqual(self.export_calls, [[self.CMD]])
        self.assertEqual(report["subchecks_compared_by_total_only"], [])
        self.assertEqual(
            [(r["check"], r["subcheck"], r["case"], r["keyed"], r["exported"]) for r in report["exports"]["subchecks"]],
            [
                ("run-gates", self.RG, "keyed", True, 291),
                ("audit-governance", self.AG, "keyed", True, 291),
            ],
        )
        self.assertEqual(
            [(r["check"], r["subcheck"], r["truncated"], r.get("keyed_from_export")) for r in report["grown_subchecks"]],
            [
                ("audit-governance", self.AG, False, True),
                ("run-gates", self.RG, False, True),
            ],
        )
        self.assertEqual(len(report["grown_buckets"]), 2)
        self.assertTrue(all(r["stale"] and r["baseline_count"] == 39 and r["count"] == 290 for r in report["grown_buckets"]))
        self.assertTrue(report["on_branch"])
        self.assertTrue(all(item["stale"] for item in report["on_branch"]))
        self.assertEqual(report["excused_by_kind"], {"audit_closure_validator_error": 580})

    def test_one_nonstale_closure_error_above_caps_still_stops_with_exit_two(self):
        for label, target in (("off_branch", "Plans/Other.md#unit=O-250"), ("on_branch", "Plans/Tools.md#unit=T-250")):
            with self.subTest(target=label):
                self.setUp()
                self.baseline_40()
                self.touch("Plans/Media_Generation_and_Capabilities.md")
                self.touch("Plans/Tools.md")
                rows = self.stale_291()
                # Position 250 sits above both aggregate print caps (50/100) and the old 200 cap.
                rows[250] = self.nonstale_closure_row(1250, target)
                self.stub(gates={self.RG: rows}, audit={self.AG: rows})
                self.exports[self.CMD] = rows
                code, out = self.compare("--json")
                report = json.loads(out)
                self.assertEqual(code, 2, out)
                self.assertEqual(
                    [(r["case"], r["keyed"], r["exported"]) for r in report["exports"]["subchecks"]],
                    [("keyed", True, 291), ("keyed", True, 291)],
                )
                self.assertEqual(len(report["grown_buckets"]), 2)
                self.assertTrue(all(not r["stale"] for r in report["grown_buckets"]))
                if label == "on_branch":
                    nonstale_on_branch = [item for item in report["on_branch"] if not item["stale"]]
                    self.assertEqual(len(nonstale_on_branch), 2)
                    self.assertEqual(report["blocking"], 4)
                else:
                    self.assertEqual(report["blocking"], 2)

    def test_closure_export_total_mismatch_falls_back_to_total_only_rule(self):
        for export_count in (290, 201):
            with self.subTest(export_count=export_count):
                self.setUp()
                self.baseline_40()
                self.touch("Plans/Media_Generation_and_Capabilities.md")
                rows = self.stale_291()
                self.stub(gates={self.RG: rows}, audit={self.AG: rows})
                self.exports[self.CMD] = rows[:export_count]
                code, out = self.compare("--json")
                report = json.loads(out)
                self.assertEqual(code, 2, out)
                self.assertEqual(
                    [(r["case"], r["keyed"], r["exported"]) for r in report["exports"]["subchecks"]],
                    [("total_mismatch", False, export_count)] * 2,
                )
                self.assertEqual(
                    report["subchecks_compared_by_total_only"],
                    [f"audit-governance/{self.AG}", f"run-gates/{self.RG}"],
                )
                self.assertTrue(all(r["truncated"] and not r["stale"] for r in report["grown_subchecks"]))
                self.assertEqual(report["blocking"], 2)

    def test_closure_export_rows_mismatch_at_equal_total_falls_back(self):
        self.baseline_40()
        self.touch("Plans/Media_Generation_and_Capabilities.md")
        rows = self.stale_291()
        mismatched = list(rows)
        mismatched[5] = self.stale_closure_row(9999, "Plans/Media_Generation_and_Capabilities.md#unit=MGAC-999")
        self.stub(gates={self.RG: rows}, audit={self.AG: rows})
        self.exports[self.CMD] = mismatched
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 2, out)
        self.assertEqual(
            [(r["case"], r["keyed"], r["exported"]) for r in report["exports"]["subchecks"]],
            [("rows_mismatch", False, 291)] * 2,
        )
        self.assertEqual(report["blocking"], 2)

    def test_replay_stream_c_real_290_error_json_exits_one_with_only_staleness(self):
        if not self.C_EVIDENCE.is_file():
            self.skipTest("stream C fix79 evidence JSON is not mounted here")
        raw_bytes = self.C_EVIDENCE.read_bytes()
        self.assertEqual(hashlib.sha256(raw_bytes).hexdigest(), self.C_EVIDENCE_SHA256)
        raw_report = json.loads(raw_bytes.decode("utf-8"))
        self.assertEqual(len(raw_report["errors"]), 290)

        spec = importlib.util.spec_from_file_location("pm_plans_verify_c_replay", ROOT / "scripts/pm-plans-verify.py")
        verify = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verify)

        open_rows = raw_report["registry"]["open_rows"]
        max_line = max(row["line"] for row in open_rows)
        by_line = {row["line"]: row for row in open_rows}
        registry_file = self.repo / self.REGISTRY
        registry_file.parent.mkdir(parents=True, exist_ok=True)
        registry_file.write_text(
            "".join(
                json.dumps(
                    by_line.get(line, {"closure_id": f"pad-{line}", "finding_key": f"sfk-{line}", "closure_status": "repaired"}),
                    sort_keys=True,
                ) + "\n"
                for line in range(1, max_line + 1)
            ),
            encoding="utf-8",
        )
        fake_proc = subprocess.CompletedProcess(
            args=["python3", "scripts/pm-audit-closure.py", "validate"],
            returncode=1,
            stdout=raw_bytes.decode("utf-8"),
            stderr="",
        )
        import argparse
        with (
            patch.object(verify, "ROOT", self.repo),
            patch.object(verify, "run_validator_subprocess", return_value=(fake_proc, None)),
        ):
            closure_report = verify.cmd_validate_audit_closure(
                argparse.Namespace(registry=str(registry_file), subcheck_timeout_seconds=60)
            )
        rows = closure_report["failures"]
        self.assertEqual(len(rows), 291)
        reopened_row = rows[-1]
        self.assertEqual(reopened_row["error"], "audit_closure_reopened_rows_present")

        # Baseline holds 39 errors + the same reopened row (matching reports/landing-checks/baseline.json's 40).
        base_rows = [self.stale_closure_row(100 + n, f"Plans/Unchanged_{n:02d}.md") for n in range(39)] + [reopened_row]
        self.stub(gates={self.RG: base_rows}, audit={self.AG: base_rows})
        self.record()
        for doc in ("Plans/Media_Generation_and_Capabilities.md", "Plans/Tools.md", "Plans/storage-plan.md"):
            self.touch(doc)
        self.stub(gates={self.RG: rows}, audit={self.AG: rows})
        self.exports[self.CMD] = rows
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 1, out)
        self.assertEqual(report["blocking"], 0)
        self.assertEqual(self.export_calls, [[self.CMD]])
        self.assertEqual(
            [(r["check"], r["subcheck"], r["case"], r["exported"]) for r in report["exports"]["subchecks"]],
            [("run-gates", self.RG, "keyed", 291), ("audit-governance", self.AG, "keyed", 291)],
        )
        self.assertEqual(report["subchecks_compared_by_total_only"], [])
        self.assertTrue(all(item["stale"] for item in report["new"]))
        self.assertTrue(report["on_branch"])
        self.assertTrue(all(item["stale"] for item in report["on_branch"]))
        self.assertEqual(len(report["grown_buckets"]), 2)
        self.assertTrue(all(r["stale"] and r["baseline_count"] == 39 and r["count"] == 290 for r in report["grown_buckets"]))

        # Negative control on the exact C replay: one non-stale error at #250 still stops the landing.
        mutated = list(rows)
        mutated[250] = self.nonstale_closure_row(1500, "Plans/Tools.md#unit=T-158")
        self.stub(gates={self.RG: mutated}, audit={self.AG: mutated})
        self.exports[self.CMD] = mutated
        bad_code, bad_out = self.compare("--json")
        bad_report = json.loads(bad_out)
        self.assertEqual(bad_code, 2, bad_out)
        self.assertGreaterEqual(bad_report["blocking"], 2)
        self.assertTrue(all(not r["stale"] for r in bad_report["grown_buckets"]))

    def test_historical_target_without_closure_export_capability_keeps_no_export_rule(self):
        self.baseline_40()
        self.touch("Plans/Tools.md")
        rows = self.stale_291()
        self.stub(gates={self.RG: (rows, 201)}, audit={self.AG: (rows, 201)})
        self.module.target_closure_export_support = lambda root: False
        self.exports[self.CMD] = rows[:201]
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 2, out)
        self.assertEqual(self.export_calls, [])
        self.assertIn(self.CMD, report["exports"]["no_complete_export"])
        self.assertNotIn(self.CMD, report["exports"]["complete_export_commands"])
        self.assertEqual(
            [(r["case"], r["command"], r["keyed"]) for r in report["exports"]["subchecks"]],
            [("no_export", self.CMD, False)] * 2,
        )
        self.assertEqual(report["blocking"], 2)

    def test_290_row_stale_baseline_classifies_291_stale_growth_and_blocks_stale_for_nonstale_swap(self):
        """N2: post-C baseline (>200 rows) keeps full export fingerprints and non-stale counts so
        290 -> 291 pure stale growth exits 1 while a 290 -> 290 stale-for-non-stale swap exits 2."""
        base_rows = self.stale_291()  # 290 stale + 1 reopened
        self.stub(gates={self.RG: base_rows}, audit={self.AG: base_rows})
        self.exports[self.CMD] = base_rows
        self.record()  # default --max-fingerprints 200
        baseline = json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))
        closure_export_buckets = [
            row for row in baseline["export_buckets"]
            if row["error"] == "audit_closure_validator_error"
        ]
        self.assertEqual(len(closure_export_buckets), 2)
        with self.subTest("baseline_export_buckets"):
            for row in closure_export_buckets:
                self.assertEqual(row["count"], 290)
                self.assertIsInstance(row["fingerprints"], list)
                self.assertEqual(len(row["fingerprints"]), 290)
                self.assertEqual(row["nonstale_count"], 0)
                self.assertEqual(row["nonstale_fingerprints"], [])

        self.touch("Plans/Tools.md")

        # 1. 290 -> 291 pure stale growth must exit 1 (blocking 0), not false-block.
        with self.subTest("stale_growth_290_to_291"):
            grown_stale = list(base_rows[:-1]) + [
                self.stale_closure_row(1999, "Plans/Tools.md#unit=T-999"),
                base_rows[-1],
            ]
            self.stub(gates={self.RG: grown_stale}, audit={self.AG: grown_stale})
            self.exports[self.CMD] = grown_stale
            code, out = self.compare("--json")
            report = json.loads(out)
            self.assertEqual(code, 1, out)
            self.assertEqual(report["blocking"], 0)
            self.assertEqual(report["subchecks_compared_by_total_only"], [])
            self.assertEqual(len(report["grown_buckets"]), 2)
            self.assertTrue(
                all(r["stale"] and r["baseline_count"] == 290 and r["count"] == 291 for r in report["grown_buckets"]),
                report["grown_buckets"],
            )

            # Row-report must agree with the check's grown_stale classification on the 291-row stale branch.
            with tempfile.TemporaryDirectory() as folder:
                rr_path = Path(folder) / "rows.json"
                rr_code, rr_out = self.compare("--row-report", str(rr_path))
                self.assertEqual(rr_code, 1, rr_out)
                rr_doc = json.loads(rr_path.read_text(encoding="utf-8"))
                for key in (f"run-gates/{self.RG}", f"audit-governance/{self.AG}"):
                    closure_rows = [r for r in rr_doc["subchecks"][key]["rows"]
                                    if "|audit_closure_validator_error|" in r["key"]]
                    self.assertEqual(len(closure_rows), 291)
                    self.assertTrue(all(r["grown_stale"] for r in closure_rows), key)

        # 2. 290 -> 290 swap of 1 stale row for 1 non-stale row must exit 2 (both on-branch and off-branch).
        for label, target in (("on_branch", "Plans/Tools.md#unit=T-250"), ("off_branch", "Plans/Other.md#unit=O-250")):
            with self.subTest(swap=label):
                swapped = list(base_rows)
                swapped[250] = self.nonstale_closure_row(1250, target)
                self.stub(gates={self.RG: swapped}, audit={self.AG: swapped})
                self.exports[self.CMD] = swapped
                swap_code, swap_out = self.compare("--json")
                swap_report = json.loads(swap_out)
                self.assertEqual(swap_code, 2, swap_out)
                self.assertEqual(len(swap_report["grown_buckets"]), 2)
                self.assertTrue(
                    all(
                        not r["stale"] and r["baseline_count"] == 290 and r["count"] == 290
                        and r["baseline_nonstale_count"] == 0 and r["nonstale_count"] == 1
                        for r in swap_report["grown_buckets"]
                    ),
                    swap_report["grown_buckets"],
                )
                self.assertEqual(
                    [i for i in swap_report["pre_existing"] if i["error"] == "audit_closure_validator_error"],
                    [],
                )
                if label == "on_branch":
                    self.assertEqual(swap_report["blocking"], 4)
                else:
                    self.assertEqual(swap_report["blocking"], 2)

    def test_290_row_mixed_closure_baseline_preserves_preexisting_nonstale_and_blocks_new_swap(self):
        """N2: a 290-row mixed baseline (289 stale + 1 pre-existing non-stale) exits 0 unchanged,
        exits 1 on +1 stale (even if the pre-existing non-stale row names a touched file), and
        exits 2 when a stale row is swapped for a second non-stale error."""
        mixed_base = list(self.stale_291())
        mixed_base[10] = self.nonstale_closure_row(1010, "Plans/Other.md#unit=O-010")
        self.stub(gates={self.RG: mixed_base}, audit={self.AG: mixed_base})
        self.exports[self.CMD] = mixed_base
        self.record()

        eq_code, eq_out = self.compare("--json")
        self.assertEqual(eq_code, 0, eq_out)

        self.touch("Plans/Other.md")
        self.touch("Plans/Tools.md")

        mixed_plus_stale = list(mixed_base[:-1]) + [
            self.stale_closure_row(2000, "Plans/Tools.md#unit=T-998"),
            mixed_base[-1],
        ]
        self.stub(gates={self.RG: mixed_plus_stale}, audit={self.AG: mixed_plus_stale})
        self.exports[self.CMD] = mixed_plus_stale
        ms_code, ms_out = self.compare("--json")
        ms_report = json.loads(ms_out)
        self.assertEqual(ms_code, 1, ms_out)
        self.assertEqual(ms_report["blocking"], 0)
        self.assertTrue(all(r["stale"] for r in ms_report["grown_buckets"]))
        self.assertEqual(
            {(i["check"], i["standing"], i["baseline_count"], i["count"]) for i in ms_report["pre_existing"]},
            {("run-gates", "pre-existing", 1, 1), ("audit-governance", "pre-existing", 1, 1)},
        )

        mixed_swap = list(mixed_base)
        mixed_swap[250] = self.nonstale_closure_row(1250, "Plans/Elsewhere.md#unit=E-250")
        self.stub(gates={self.RG: mixed_swap}, audit={self.AG: mixed_swap})
        self.exports[self.CMD] = mixed_swap
        mx_code, mx_out = self.compare("--json")
        mx_report = json.loads(mx_out)
        self.assertEqual(mx_code, 2, mx_out)
        # 2 grown buckets (non-stale 1 -> 2) + 2 on-branch non-stale rows (Rule 2 off when non-stale count rose).
        self.assertEqual(mx_report["blocking"], 4)
        self.assertTrue(
            all(not r["stale"] and r["baseline_nonstale_count"] == 1 and r["nonstale_count"] == 2
                for r in mx_report["grown_buckets"]),
            mx_report["grown_buckets"],
        )

    def test_mutated_is_stale_quote_past_print_cap_is_not_staleness_and_exits_two(self):
        """N1 end-to-end: reviewer's mutated quote containing bare 'is stale' at row #250 must block."""
        self.baseline_40()
        self.touch("Plans/Tools.md")
        self.touch(self.REGISTRY)
        rows = self.stale_291()
        rows[250] = {
            "path": self.REGISTRY,
            "error": "audit_closure_validator_error",
            "detail": (
                f"{self.REGISTRY}:87: evidence quote is not in "
                "scripts/pm-audit-closure.py#pydef=validate_hash_group at recheck_commit: "
                '\'f"{path_label}: {group_name} for {ref} is stale "TYPO\''
            ),
        }
        self.stub(gates={self.RG: rows}, audit={self.AG: rows})
        self.exports[self.CMD] = rows
        code, out = self.compare("--json")
        report = json.loads(out)
        self.assertEqual(code, 2, out)
        self.assertEqual(report["blocking"], 4)
        self.assertTrue(all(not r["stale"] for r in report["grown_buckets"]))
        blocking_on_branch = [i for i in report["on_branch"] if not i["stale"] and not i.get("standing")]
        self.assertEqual(len(blocking_on_branch), 2)
        self.assertTrue(all(i["error"] == "audit_closure_validator_error" for i in blocking_on_branch))

    def test_landing_checks_readme_documents_complete_closure_export_and_historical_fallback(self):
        """N3: reports/landing-checks/README.md matches the complete audit-closure export contract."""
        readme = (ROOT / "reports/landing-checks/README.md").read_text(encoding="utf-8")
        self.assertNotIn("`validate-audit-closure` (no complete export)", readme)
        self.assertNotIn(
            "test_the_real_map_reads_every_aggregate_command_as_a_complete_export_but_audit_closure",
            readme,
        )
        self.assertNotIn("audit-closure (201) keeps it after the refresh too, because it has no complete export", readme)
        self.assertNotIn("What this leaves open: audit-closure stays sampled", readme)
        self.assertIn("test_the_real_map_reads_every_aggregate_command_as_a_complete_export", readme)
        self.assertIn("landing_closure_export_v1", readme)
        self.assertIn("`validate-audit-closure`", readme)


class RunExport(unittest.TestCase):
    """run_export against a stand-in scripts/pm-plans-verify.py, not a stub: the report it writes with
    --report, output that is not a report, and a command killed with its whole process group at the bound."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        (self.root / "scripts").mkdir()

    def fake(self, body):
        (self.root / "scripts" / "pm-plans-verify.py").write_text(textwrap.dedent(body), encoding="utf-8")

    def test_the_report_written_with_report_is_read_and_the_file_is_outside_the_repository(self):
        self.fake("""
            import json, os, sys
            args = sys.argv[1:]
            path = args[args.index("--report") + 1]
            rows = [{"error": "e", "n": n, "argv": args, "child": os.environ.get("PM_PLANS_VERIFY_AGGREGATE_CHILD")}
                    for n in range(3)]
            open(path, "w").write(json.dumps({"check": args[0], "status": "fail", "failures": rows}))
            print("{}")
            sys.exit(1)
        """)
        result = M.run_export(self.root, ["validate-plan-graph", "--subcheck-timeout-seconds", "600"], 30)
        self.assertEqual((result["timed_out"], result["error"]), (False, None))
        rows = result["report"]["failures"]
        self.assertEqual(len(rows), 3)
        self.assertEqual((rows[0]["argv"][:2], rows[0]["argv"][3:]),
                         (["validate-plan-graph", "--report"], ["--subcheck-timeout-seconds", "600"]))
        self.assertEqual(rows[0]["child"], "1")  # run as an aggregate's child, so its validators share its group
        written = Path(rows[0]["argv"][2])
        self.assertNotIn(self.root, written.parents)
        self.assertFalse(written.exists())

    def test_stdout_is_read_when_no_report_file_is_written_and_garbage_is_an_error(self):
        self.fake("""
            import json
            print(json.dumps({"check": "x", "status": "fail", "failures": [{"error": "e"}]}))
        """)
        result = M.run_export(self.root, ["validate-evidence"], 30)
        self.assertEqual(len(result["report"]["failures"]), 1)
        self.fake("print('not a report')")
        result = M.run_export(self.root, ["validate-evidence"], 30)
        self.assertEqual((result["report"], result["timed_out"], result["returncodes"]), (None, False, [0]))
        self.assertGreaterEqual(result["elapsed_seconds"], 0)
        self.assertIn("its report cannot be read (validator_output_not_json", result["error"])
        self.fake("import json, os; print(json.dumps({'status': 'fail', 'why': os.getcwd() + '/Plans/A.md'}))")
        row, = M.run_export(self.root, ["validate-evidence"], 30)["report"]["failures"]
        self.assertEqual(row["report_says"], '"fail" {"why":"Plans/A.md"}')
        self.fake("import json; print(json.dumps({'failures': 3}))")
        self.assertIn("its report cannot be read (validator_output_contract_invalid: its failures are a int, not a list); returncode 0",
                      M.run_export(self.root, ["validate-evidence"], 30)["error"])
        self.fake("""print('{"status": "pass"}')""")
        self.assertEqual(M.run_export(self.root, ["validate-evidence"], 30)["error"], "its report holds no list of failures")

    def test_an_export_is_read_with_the_exit_code_of_its_command(self):
        written = """
            import json, os, sys
            open(sys.argv[sys.argv.index("--report") + 1], "w").write(json.dumps({"status": "pass", "failures": []}))
        """
        self.fake(written)
        self.assertEqual(M.run_export(self.root, ["validate-evidence"], 30)["report"]["failures"], [])
        self.fake(written + "    os.kill(os.getpid(), 9)\n")
        result = M.run_export(self.root, ["validate-evidence"], 30)
        self.assertEqual((result["report"], result["returncodes"]), (None, [-9]))
        self.assertIn("(validator_killed_by_signal); returncode -9", result["error"])
        self.fake(written + "    sys.exit(3)\n")
        row, = M.run_export(self.root, ["validate-evidence"], 30)["report"]["failures"]
        self.assertEqual({name: row[name] for name in ("error", "path", "command_id", "returncode")}, {
            "error": M.RED_WITHOUT_FINDINGS_ERROR, "path": "scripts/pm-plans-verify.py", "command_id": "validate-evidence", "returncode": 3})

    def test_a_command_that_runs_past_the_bound_is_killed_with_its_whole_group(self):
        pid_file = self.root / "grandchild.pid"
        self.fake(f"""
            import subprocess, sys, time
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            open({str(pid_file)!r}, "w").write(str(child.pid))
            time.sleep(60)
        """)
        started = time.monotonic()
        result = M.run_export(self.root, ["validate-evidence"], 2)
        self.assertLess(time.monotonic() - started, 30)
        self.assertEqual((result["timed_out"], result["report"]), (True, None))
        pid = int(pid_file.read_text(encoding="utf-8"))
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            state = Path(f"/proc/{pid}/status")
            if not state.exists() or "\nState:\tZ" in state.read_text(encoding="utf-8"):
                break
            time.sleep(0.1)
        else:
            self.fail(f"the command's own child {pid} outlived the bound")

    def test_the_export_holds_a_shared_slot_while_it_runs(self):
        import contextlib

        self.fake("""
            import json, sys
            args = sys.argv[1:]
            open(args[args.index("--report") + 1], "w").write(
                json.dumps({"check": args[0], "status": "pass", "failures": []}))
        """)
        events = []

        class Pool:
            @contextlib.contextmanager
            def hold(self, label):
                events.append(("start", label))
                try:
                    yield
                finally:
                    events.append(("end", label))

        result = M.run_export(self.root, ["validate-evidence"], 30, slot_pool=Pool())
        self.assertEqual((result["timed_out"], result["error"]), (False, None))
        self.assertEqual(events, [("start", "validate-evidence"), ("end", "validate-evidence")])

    def landing_that_shares_runs_in(self, folder):
        return {**os.environ, "PM_LANDING_CHECK_SHARED_RUNS_DIR": str(folder),
                "PM_LANDING_READINESS_REPO": str(self.root), "PM_LANDING_READINESS_SNAPSHOT": f"{folder}/no-edition"}

    def test_an_export_reads_the_run_that_already_answered_until_an_input_changes(self):
        with tempfile.TemporaryDirectory() as outside:
            starts, shared = Path(outside) / "starts", Path(outside) / "shared"
            shared.mkdir()
            self.fake(f"""
                import json, sys
                args = sys.argv[1:]
                open({str(starts)!r}, "a").write(args[0] + "\\n")
                open(args[args.index("--report") + 1], "w").write(json.dumps(
                    {{"check": args[0], "status": "fail", "failures": [open("watched.txt").read()]}}))
            """)
            watched = self.root / "watched.txt"
            environment = self.landing_that_shares_runs_in(shared)

            def export():
                return M.run_export(self.root, ["validate-evidence"], 30, environment)

            watched.write_text("one", encoding="utf-8")
            first, second = export(), export()
            self.assertEqual(starts.read_text(encoding="utf-8").split(), ["validate-evidence"])
            self.assertEqual(first["report"], second["report"])
            self.assertEqual((first["reused_run"], second["reused_run"]), (False, True))
            watched.write_text("two", encoding="utf-8")
            self.assertEqual(export()["report"]["failures"], ["two"])
            self.assertEqual(len(starts.read_text(encoding="utf-8").split()), 2)

    def test_an_export_that_cannot_be_read_is_never_kept(self):
        with tempfile.TemporaryDirectory() as shared:
            environment = self.landing_that_shares_runs_in(shared)
            self.fake("print('not a report')")
            for _use in range(2):
                self.assertIn("its report cannot be read (validator_output_not_json",
                              M.run_export(self.root, ["validate-evidence"], 30, environment)["error"])
            self.assertEqual([path.suffix for path in Path(shared).iterdir()], [".lock"])


class Pm7InventoryStale(unittest.TestCase):
    """The settings inventory hook. The runner stands in for build.py, so the real page check never runs."""

    def runner(self, code):
        seen = {}

        def run(cmd, cwd, capture_output, text):
            seen["cmd"] = cmd
            seen["cwd"] = cwd
            seen["capture_output"] = capture_output
            seen["text"] = text
            return subprocess.CompletedProcess(cmd, code, stdout="check ok\n", stderr="")

        run.seen = seen
        return run

    def test_a_diff_without_the_inventory_does_not_run_the_page_check(self):
        run = self.runner(1)
        self.assertIsNone(M.pm7_inventory_stale(["Plans/00-plans-index.md"], ROOT, runner=run))
        self.assertEqual(run.seen, {})

    def test_a_clean_page_check_leaves_the_landing_code_alone(self):
        run = self.runner(0)
        message = M.pm7_inventory_stale([M.PM7_INVENTORY], ROOT, runner=run)
        self.assertIsNone(message)
        self.assertEqual(run.seen["cmd"], [
            "python3", "Concepts/onboarding/opus-5.5/tools/build.py", "--publish-pm7", "--check"])
        self.assertEqual(run.seen["cwd"], ROOT)
        self.assertEqual(M.apply_pm7_inventory(1, message, False), 1)

    def test_a_failed_page_check_is_blocking_and_names_the_regeneration(self):
        run = self.runner(1)
        message = M.pm7_inventory_stale([M.PM7_INVENTORY, "scripts/x.py"], ROOT, runner=run)
        self.assertEqual(message, "Plans inventory changed; regenerate the PM7 pages")
        code, out, err = capture(lambda: M.apply_pm7_inventory(0, message, False))
        self.assertEqual((code, out, err), (2, "Plans inventory changed; regenerate the PM7 pages\n", ""))
        code, out, err = capture(lambda: M.apply_pm7_inventory(0, message, True))
        self.assertEqual((code, out, err), (2, "", "Plans inventory changed; regenerate the PM7 pages\n"))


def capture(fn):
    import io
    out, err = io.StringIO(), io.StringIO()
    previous = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = out, err
    try:
        code = fn()
    finally:
        sys.stdout, sys.stderr = previous
    return code, out.getvalue(), err.getvalue()


class BaselineReading(unittest.TestCase):
    def test_a_foreign_document_is_refused(self):
        import tempfile

        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "baseline.json"
            path.write_text(json.dumps({"schema_id": "something.else"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                M.load_baseline(path)


class WhatEachRunAlsoReports(LandingRun):
    """Lines added for comparing one run with the next. Nothing judges them and the baseline does not hold them."""

    ADDED = re.compile(r"^(?:  \[gone\] .*|Subcheck totals this run: \d+|  \[total\] .*|Bucket counts this run: \d+|  \[count\] .*)\n", re.M)

    @staticmethod
    def row(ref, path="Plans/A.md"):
        return {"path": path, "error": "missing_ref", "ref": ref}

    def without_additions(self, text):
        return self.ADDED.sub("", text)

    def row_report(self, *argv):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.json"
            code, out = self.compare("--row-report", str(path), *argv)
            return code, out, json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    def test_the_ids_of_the_gone_buckets_follow_their_count(self):
        self.stub(gates={"lint_path_refs": [self.row("#1", "Plans/B.md"), self.row("#2", "Plans/A.md"), self.row("#3", "Plans/C.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [self.row("#3", "Plans/C.md")]})
        code, out = self.compare()
        self.assertIn("Gone since the baseline (nothing to do): 2\n"
                      "  [gone] run-gates|lint_path_refs|missing_ref|Plans/A.md\n"
                      "  [gone] run-gates|lint_path_refs|missing_ref|Plans/B.md\n"
                      "Subcheck totals this run: ", out)
        self.assertEqual(code, 0, out)

    def test_nothing_gone_prints_no_id(self):
        self.stub(gates={"lint_path_refs": [self.row("#1")]})
        self.record()
        self.touch("Plans/Touched.md")
        _code, out = self.compare()
        self.assertIn("Gone since the baseline (nothing to do): 0\nSubcheck totals this run: ", out)
        self.assertNotIn("[gone]", out)

    def test_every_subchecks_total_is_printed_each_run_passing_ones_too(self):
        self.stub(gates={"lint_path_refs": [self.row("#1")], "lint_x": [], "big": ([self.row(f"#{n}", "Plans/D.md") for n in range(60)], 120)},
                  audit={"evidence": [], "plan_graph": [self.row("#2", "Plans/E.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        _code, out = self.compare()
        self.assertIn("Subcheck totals this run: 6\n"
                      "  [total] run-gates/big  120\n"
                      "  [total] run-gates/lint_path_refs  1\n"
                      "  [total] run-gates/lint_x  0\n"
                      "  [total] audit-governance/evidence  0\n"
                      "  [total] audit-governance/plan_graph  1\n"
                      "  [total] plan-migration-validate/-  0\n", out)

    def test_a_subcheck_that_timed_out_has_no_total(self):
        self.stub(gates={"lint_contractrefs": [MISSING_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_contractrefs": [timeout_row()]})
        code, out = self.compare()
        self.assertEqual(code, 1, out)
        self.assertIn("  [total] run-gates/lint_contractrefs  timed out\n", out)

    def test_they_are_in_the_json_report(self):
        self.stub(gates={"lint_path_refs": [self.row("#1"), self.row("#2", "Plans/B.md")], "gone_too": [self.row("#9", "Plans/G.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [self.row("#1")], "lint_contractrefs": [timeout_row()]})
        _code, out = self.compare("--json")
        doc = json.loads(out)
        self.assertEqual(doc["resolved_buckets"], ["run-gates|gone_too|missing_ref|Plans/G.md",
                                                   "run-gates|lint_path_refs|missing_ref|Plans/B.md"])
        self.assertEqual(doc["subcheck_totals"], {"plan-migration-validate/-": 0, "run-gates/lint_contractrefs": None,
                                                  "run-gates/lint_path_refs": 1})

    def test_every_buckets_count_is_printed_each_run(self):
        self.stub(gates={"lint_path_refs": [self.row("#1", "Plans/B.md"), self.row("#2", "Plans/B.md"), self.row("#3")],
                         "big": ([self.row(f"#{n}", "Plans/D.md") for n in range(60)], 120)})
        self.record()
        self.touch("Plans/Touched.md")
        _code, out = self.compare()
        self.assertIn("Bucket counts this run: 2\n"
                      "  [count] run-gates|lint_path_refs|missing_ref|Plans/A.md  1\n"
                      "  [count] run-gates|lint_path_refs|missing_ref|Plans/B.md  2\n", out)
        self.assertNotIn("Plans/D.md  ", out[out.index("Bucket counts this run"):], "a subcheck that prints a sample has only its total")
        doc = json.loads(self.compare("--json")[1])
        self.assertEqual(doc["bucket_counts"], {"run-gates|lint_path_refs|missing_ref|Plans/A.md": 1,
                                                "run-gates|lint_path_refs|missing_ref|Plans/B.md": 2})

    def test_one_bucket_raised_as_another_falls_shows_in_their_counts_and_nowhere_else(self):
        """Exit 0 and the same total: only the counts tell these two runs apart. Alone this stops, see scripts/pm-land.py."""
        first, second = [self.row("#1", "Plans/B.md"), self.row("#1", "Plans/C.md"), self.row("#2", "Plans/C.md")], \
            [self.row("#1", "Plans/B.md"), self.row("#2", "Plans/B.md"), self.row("#1", "Plans/C.md")]
        self.stub(gates={"lint_path_refs": first + [self.row("#2", "Plans/B.md")]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": first})
        code_one, one = self.compare()
        self.stub(gates={"lint_path_refs": second})
        code_two, two = self.compare()
        self.assertEqual((code_one, code_two), (0, 0))
        self.assertIn("  [count] run-gates|lint_path_refs|missing_ref|Plans/B.md  1\n", one)
        self.assertIn("  [count] run-gates|lint_path_refs|missing_ref|Plans/B.md  2\n", two)
        self.assertEqual(re.sub(r"^  \[count\] .*\n", "", one, flags=re.M), re.sub(r"^  \[count\] .*\n", "", two, flags=re.M))

    def test_the_row_report_holds_every_row_of_a_complete_subcheck_and_what_each_stale_row_names(self):
        stale = {"path": "Plans/A.md", "error": "stale_hash", "actual": "1", "expected": "2"}
        shard = {"path": "Plans/.evidence/e.json", "error": "artifact_hash_stale", "artifact": "Plans/_shards/A/001.md"}
        other = {"path": "Plans/Untouched.md", "error": "stale_hash"}
        plain = self.row("#1", "Plans/A.md")
        self.stub(gates={"verify_spec_lock": [stale, shard, other], "lint_path_refs": [plain], "lint_x": []})
        self.record()
        self.touch("Plans/A.md")
        self.touch("Plans/_shards/A/001.md")
        code, _out, doc = self.row_report()
        self.assertEqual(doc["schema_id"], "pm.landing_check.rows.v1")
        rows = doc["subchecks"]["run-gates/verify_spec_lock"]
        self.assertEqual((rows["reported"], rows["complete"]), (3, True))
        self.assertEqual([row["stale"] for row in rows["rows"]], [True, True, True])
        self.assertEqual([row["names"] for row in rows["rows"]], [["Plans/A.md"], ["Plans/_shards/A/001.md"], []])
        self.assertTrue(rows["rows"][0]["key"].startswith("run-gates|verify_spec_lock|stale_hash|Plans/A.md|"))
        self.assertEqual(doc["subchecks"]["run-gates/lint_path_refs"]["rows"][0]["stale"], False)
        self.assertEqual(doc["subchecks"]["run-gates/lint_path_refs"]["rows"][0]["names"], [], "only staleness rows are attributed")
        self.assertEqual(doc["subchecks"]["run-gates/lint_x"], {"reported": 0, "complete": True, "rows": []})
        self.assertEqual(doc["subchecks"]["plan-migration-validate/-"], {"reported": 0, "complete": True, "rows": []})
        self.assertEqual(code, 1)

    def test_a_mapping_that_cannot_be_read_is_not_a_permanent_sample(self):
        """A2-1: a producer that could not read what a subcheck runs has not said it writes no export.

        Only a `no_export` that names a command is permanence; the mapping failure gets its own case, so a batch
        reading the export block cannot take the sample as one it may compare by its total alone.
        """
        counts = {"run-gates": {"validate_evidence": {"reported": 665, "sampled": 50}}}
        decisions = M.key_from_exports(self.repo, counts, {}, set(), "unreadable", 600)[1]
        self.assertEqual(decisions[0]["case"], "mapping_unreadable")
        self.assertIn("could not be read", decisions[0]["reason"])
        decisions = M.key_from_exports(self.repo, counts, {}, set(), {}, 600)[1]
        self.assertEqual(decisions[0]["case"], "mapping_unreadable")
        self.assertIn("names no command", decisions[0]["reason"])
        # A named validator that writes no complete export is the permanent sample the reader may accept.
        legacy_exports, legacy_no_exports = M.target_export_commands(False)
        counts = {"run-gates": {"validate_audit_closure": {"reported": 54, "sampled": 50}}}
        decisions = M.key_from_exports(
            self.repo, counts, {}, set(),
            {("run-gates", "validate_audit_closure"): ["validate-audit-closure"]}, 600,
            export_commands=legacy_exports, no_export_commands=legacy_no_exports,
        )[1]
        self.assertEqual(decisions[0]["case"], "no_export")
        self.assertEqual(decisions[0]["command"], "validate-audit-closure")

    def test_a_command_the_producer_never_classified_is_command_unread(self):
        """R7-B2: only `NO_EXPORT_COMMANDS` is the producer's positive statement that no complete export exists.

        A validator command in neither list is unaudited, so its sample's counts are unknown; the case says so, and a
        batch reading the block cannot take it as a permanent sample however the total reads.
        """
        counts = {"run-gates": {"validate_new_gate": {"reported": 120, "sampled": 50}}}
        decisions = M.key_from_exports(self.repo, counts, {}, set(),
                                       {("run-gates", "validate_new_gate"): ["validate-new-gate"]}, 600)[1]
        self.assertEqual(decisions[0]["case"], "command_unread")
        self.assertEqual(decisions[0]["command"], "validate-new-gate")
        self.assertIn("not among the commands read", decisions[0]["reason"])
        # The positive case is still `no_export`, and it still names the command.
        legacy_exports, legacy_no_exports = M.target_export_commands(False)
        decisions = M.key_from_exports(
            self.repo, counts, {}, set(),
            {("run-gates", "validate_new_gate"): ["validate-audit-closure"]}, 600,
            export_commands=legacy_exports, no_export_commands=legacy_no_exports,
        )[1]
        self.assertEqual(decisions[0]["case"], "no_export")
        self.assertEqual(decisions[0]["command"], "validate-audit-closure")

    def test_the_row_report_says_which_stale_rows_are_stale_by_error_kind(self):
        """A2-5: `kind_stale` is the check's own classification by error kind, which a sampled baseline cannot make
        false; `grown_stale` is the whole-bucket classification that needs a complete baseline."""
        by_kind = {"path": "Plans/A.md", "error": "stale_hash"}
        by_detail = {
            "path": "Plans/A.md",
            "error": "audit_closure_validator_error",
            "detail": (
                "Plans/.audits/_semantic_closure_registry.jsonl:1: owner_evidence_hashes for "
                f"Plans/A.md is stale (stored {'a' * 64}, current {'b' * 64})"
            ),
        }
        plain = {"path": "Plans/A.md", "error": "missing_ref", "ref": "#1"}
        self.stub(gates={"verify_spec_lock": [by_kind, by_detail, plain]})
        self.record()
        self.touch("Plans/Touched.md")
        _code, _out, doc = self.row_report()
        rows = {row["key"].split("|")[2]: row for row in doc["subchecks"]["run-gates/verify_spec_lock"]["rows"]}
        self.assertEqual((rows["stale_hash"]["stale"], rows["stale_hash"]["kind_stale"]), (True, True))
        self.assertEqual((rows["audit_closure_validator_error"]["stale"], rows["audit_closure_validator_error"]["kind_stale"]),
                         (True, False))
        self.assertEqual((rows["missing_ref"]["stale"], rows["missing_ref"]["kind_stale"]), (False, False))

    def test_the_row_report_says_what_the_check_calls_that_rows_bucket_growing(self):
        """Review F1: a row can be stale by its detail text, and a rise in its bucket still blocks."""
        by_kind = {"path": "Plans/A.md", "error": "stale_hash"}
        by_detail = {
            "path": "Plans/A.md",
            "error": "audit_closure_validator_error",
            "detail": (
                "Plans/.audits/_semantic_closure_registry.jsonl:1: owner_evidence_hashes for "
                f"Plans/A.md is stale (stored {'a' * 64}, current {'b' * 64})"
            ),
        }
        plain = {"path": "Plans/A.md", "error": "missing_ref", "ref": "#1"}
        self.stub(gates={"verify_spec_lock": [by_kind, plain]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"verify_spec_lock": [by_kind, by_detail, plain]})
        _code, _out, doc = self.row_report()
        rows = {row["key"].split("|")[2]: row for row in doc["subchecks"]["run-gates/verify_spec_lock"]["rows"]}
        self.assertEqual((rows["stale_hash"]["stale"], rows["stale_hash"]["grown_stale"]), (True, True))
        self.assertEqual((rows["audit_closure_validator_error"]["stale"], rows["audit_closure_validator_error"]["grown_stale"]), (True, False))
        self.assertEqual((rows["missing_ref"]["stale"], rows["missing_ref"]["grown_stale"]), (False, False))
        for name in rows:
            bucket = f"run-gates|verify_spec_lock|{name}|Plans/A.md"
            self.assertEqual(rows[name]["grown_stale"], self.module.grown_buckets({bucket: 2}, {bucket: 1})[0]["stale"], name)

    def test_a_renamed_shard_row_is_grown_stale_exactly_where_the_check_counts_it_as_renamed(self):
        """Main's third grown_buckets argument: a `missing_ref` row the rename rule excuses, and a sample it does not."""
        item = {"check": "run-gates", "subcheck": "lint_path_refs", "error": "missing_ref", "path": "Plans/A.md",
                "key": "run-gates|lint_path_refs|missing_ref|Plans/A.md|-", "stale": True, "fields": {}, "_raw": {}}
        counts = {"run-gates": {"lint_path_refs": {"reported": 1, "sampled": 1}}}
        for partial, paired, expected in ((set(), set(), True),
                                          ({("run-gates", "lint_path_refs")}, set(), False),
                                          (set(), {("run-gates", "lint_path_refs")}, False)):
            with self.subTest(partial=bool(partial), paired=bool(paired)), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "rows.json"
                touched = self.module.branch_paths(self.repo, self.base)
                self.module.write_row_report(path, self.repo, self.base, touched, [dict(item)], counts, {}, set(),
                                             partial, paired, {})
                row = json.loads(path.read_text(encoding="utf-8"))["subchecks"]["run-gates/lint_path_refs"]["rows"][0]
                self.assertEqual(row["grown_stale"], expected)

    def test_the_row_report_uses_the_checks_audit_closure_exemption(self):
        """F8: a closure bucket whose non-stale rows are all recorded baseline fingerprints is staleness, not growth.

        The row writer and the check's own loop ask the same whole-bucket classification, so the batch cannot
        order a solo run for growth the check excused. The baseline's fingerprint, an unknown one, and a sampled
        or paired copy are the three cases.
        """
        fingerprint = "8e6ae899e5d4"
        bucket = ("run-gates|validate_audit_closure|audit_closure_validator_error|"
                  "Plans/event_family_registry.json")
        item = {"check": "run-gates", "subcheck": "validate_audit_closure",
                "error": "audit_closure_validator_error", "path": "Plans/event_family_registry.json",
                "key": f"{bucket}|{fingerprint}", "stale": False, "fields": {}, "_raw": {}}
        counts = {"run-gates": {"validate_audit_closure": {"reported": 1, "sampled": 1}}}
        cases = ((set(), set(), {bucket: {fingerprint}}, True),
                 (set(), set(), {bucket: {"000000000000"}}, False),
                 ({("run-gates", "validate_audit_closure")}, set(), {bucket: {fingerprint}}, False),
                 (set(), {("run-gates", "validate_audit_closure")}, {bucket: {fingerprint}}, False))
        for partial, paired, fingerprints, expected in cases:
            with self.subTest(partial=bool(partial), paired=bool(paired), expected=expected), \
                    tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "rows.json"
                touched = self.module.branch_paths(self.repo, self.base)
                self.module.write_row_report(path, self.repo, self.base, touched, [dict(item)], counts, {}, set(),
                                             partial, paired, fingerprints)
                row = json.loads(path.read_text(encoding="utf-8"))[
                    "subchecks"]["run-gates/validate_audit_closure"]["rows"][0]
                self.assertEqual(row["grown_stale"], expected)
                self.assertFalse(row["stale"])

    def test_the_row_report_names_a_path_git_would_read_as_renamed(self):
        (self.repo / "Plans" / "Old.md").write_text("".join(f"line {n}\n" for n in range(30)), encoding="utf-8")
        self.git("add", "Plans/Old.md")
        self.git("commit", "-qm", "old")
        self.base = self.git("rev-parse", "HEAD").strip()
        gone = {"path": "Plans/.evidence/e.json", "error": "artifact_hash_stale", "artifact": "Plans/Old.md"}
        self.stub(gates={"validate_evidence": [gone]})
        self.record()
        self.git("mv", "Plans/Old.md", "Plans/New.md")
        self.git("commit", "-qm", "renamed")
        _code, _out, doc = self.row_report()
        self.assertEqual(doc["subchecks"]["run-gates/validate_evidence"]["rows"][0]["names"], ["Plans/Old.md"])

    def test_a_subcheck_that_prints_a_sample_is_not_complete_and_lists_no_rows(self):
        rows = [self.row(f"#{n}", "Plans/D.md") for n in range(60)]
        self.stub(gates={"big": (rows, 120)})
        self.record()
        self.touch("Plans/Touched.md")
        _code, _out, doc = self.row_report()
        self.assertEqual(doc["subchecks"]["run-gates/big"], {"reported": 120, "complete": False, "rows": []})

    def test_a_subcheck_that_timed_out_is_not_complete(self):
        self.stub(gates={"lint_contractrefs": [MISSING_REF]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_contractrefs": [timeout_row()]})
        _code, _out, doc = self.row_report()
        self.assertEqual(doc["subchecks"]["run-gates/lint_contractrefs"], {"reported": None, "complete": False, "rows": []})

    def test_the_row_report_changes_nothing_else(self):
        self.stub(gates={"lint_path_refs": [self.row("#1")], "lint_x": [self.row("#2", "Plans/B.md")]})
        self.record()
        self.touch("Plans/A.md")
        without = self.compare()
        with_report = self.row_report()
        self.assertEqual((with_report[0], with_report[1]), without)

    def test_ro_still_means_root_as_it_did_before_row_report_existed(self):
        """Gate 3 SG3-7S: the abbreviation was accepted, so an added option must not make it ambiguous."""
        self.stub(gates={"lint_path_refs": [self.row("#1")]})
        self.record()
        self.touch("Plans/A.md")
        by_root = self.compare()
        for argv in (("--ro", str(self.repo)), (f"--ro={self.repo}",)):
            self.assertEqual(self.compare(*argv), by_root, argv)

    def test_ro_is_accepted_on_the_command_line_and_hidden_from_help(self):
        script = ROOT / "scripts" / "pm-landing-check.py"
        run = subprocess.run([sys.executable, "-B", str(script), "--ro", str(self.repo), "--help"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("ambiguous", run.stderr)
        self.assertNotIn("--ro ", run.stdout.replace("--root", ""))
        self.assertIn("--root ROOT", run.stdout)
        self.assertIn("--row-report FILE", run.stdout)

    def test_help_creates_no_files_with_bytecode_enabled(self):
        scripts = self.repo / "scripts"
        scripts.mkdir()
        for name in ("pm-landing-check.py", "pm_event_certificate.py", "pm_evidence_paths.py", "pm_readiness_audit.py",
                     "pm_shared_runs.py", "pm_tree_reads.py", "pm_validator_answers.py"):
            shutil.copyfile(ROOT / "scripts" / name, scripts / name)
        before = set(scripts.rglob("*"))
        # Ignore a developer shell's PYTHONDONTWRITEBYTECODE and PYTHONPYCACHEPREFIX.
        run = subprocess.run([sys.executable, "-E", str(scripts / "pm-landing-check.py"), "--help"],
                             cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("--readiness-audit-root", run.stdout)
        self.assertEqual(set(scripts.rglob("*")), before)

    def test_the_row_report_must_be_outside_the_repository(self):
        self.stub(gates={"lint_path_refs": [self.row("#1")]})
        self.record()
        code, _out = self.compare("--row-report", str(self.repo / "rows.json"))
        self.assertEqual(code, 3)
        self.assertIn("--row-report must name a file outside the repository", self.stderr)
        self.assertFalse((self.repo / "rows.json").exists())

    def test_a_bucket_id_holding_a_newline_stays_on_one_line(self):
        """A real validator's YAML error holds newlines, and the error is part of the bucket's id."""
        odd = {"path": "Plans/B.md", "error": "mapping values are not allowed here\n  in line 7"}
        self.stub(gates={"lint_path_refs": [odd], "gone_soon": [{"path": "Plans/C.md", "error": "first\nsecond"}]})
        self.record()
        self.touch("Plans/Touched.md")
        self.stub(gates={"lint_path_refs": [odd]})
        _code, out = self.compare()
        self.assertIn("  [gone] run-gates|gone_soon|first\\nsecond|Plans/C.md\n", out)
        self.assertIn("  [count] run-gates|lint_path_refs|mapping values are not allowed here\\n  in line 7|Plans/B.md  1\n", out)

    def test_the_baseline_holds_none_of_it_and_recording_prints_none_of_it(self):
        self.stub(gates={"lint_path_refs": [self.row("#1")]})
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out)
        self.assertIsNone(self.ADDED.search(out))
        doc = json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(key for key in doc if "total" in key or "gone" in key or "bucket_count" in key), [])

    def test_the_report_is_the_report_it_was_with_these_lines_added(self):
        """The tail of a report as scripts/pm-landing-check.py printed it before these lines, byte for byte."""
        kept, gone, fresh = self.row("#kept"), self.row("#gone", "Plans/Gone.md"), self.row("#new", "Plans/Other.md")
        self.stub(gates={"lint_path_refs": [kept, gone], "lint_x": []}, audit={"evidence": []})
        self.record()
        self.touch("Plans/A.md")
        self.stub(gates={"lint_path_refs": [kept], "lint_x": [fresh]}, audit={"evidence": []})
        code, out = self.compare()
        self.assertEqual(code, 1)
        self.assertIsNotNone(self.ADDED.search(out))
        tail = self.without_additions(out[out.index("New since the baseline"):])
        self.assertEqual(re.sub(r"\b[0-9a-f]{12}\b", "<sha>", tail), TAIL_BEFORE_THE_COMPARISON_LINES)


TAIL_BEFORE_THE_COMPARISON_LINES = (
    "New since the baseline: 1\n"
    "  [new         ] run-gates/lint_x  missing_ref  Plans/Other.md  {\"ref\":\"#new\"}\n"
    "Pre-existing, in a baseline bucket whose count has not risen (never blocks): 1\n"
    "  counted against the baseline recorded at <sha>, not against main: a failure main fixed after that commit and this branch brings back reads as pre-existing\n"
    "  [pre-existing] run-gates/lint_path_refs  missing_ref  Plans/A.md  1 -> 1  {\"ref\":\"#kept\"}  (names Plans/A.md)\n"
    "Checks whose failure count rose: 0\n"
    "Subchecks reporting more failures than the baseline: 1\n"
    "  [off-branch] run-gates/lint_x  0 -> 1\n"
    "Naming a path this branch touches: 1\n"
    "  of which pre-existing or improved, listed above: 1\n"
    "  [pre-existing] run-gates/lint_path_refs  missing_ref  Plans/A.md  1 -> 1  {\"ref\":\"#kept\"}\n"
    "Infrastructure results, not failures of this tree (never new, growth or blocking): 0\n"
    "Gone since the baseline (nothing to do): 1\n"
    "\n"
    "Nothing reported stops the landing: it is pre-existing failures whose count has not risen, so nothing for this branch to fix; and new but names no file this branch touched, so report it to Jared; and a subcheck that reports more than the baseline, with every failure still printed.\n"
)


class RecordBaselineIgnoredInputGuard(unittest.TestCase):
    """--record-baseline refuses (exit 2) without the shared checkout's ignored inputs."""

    def run_main(self, argv, guard_code):
        land = unittest.mock.Mock()
        land.ignored_input_guard.return_value = guard_code
        with patch.object(sys, "argv", ["pm-landing-check.py", *argv]), \
             patch.object(M, "_load_pm_land", return_value=land), \
             patch.object(M, "readiness_source_identity", side_effect=RuntimeError("reached the checks")):
            code = M.main()
        return code, land

    def test_missing_inputs_refuse_before_the_checks_run(self):
        code, land = self.run_main(["--record-baseline", "--root", str(ROOT)], 2)
        self.assertEqual(code, 2)
        args, kwargs = land.ignored_input_guard.call_args
        self.assertEqual(args, ("pm-landing-check", "record a baseline", ROOT.resolve()))
        self.assertIs(kwargs["allow_missing"], False)
        # The currentness edition has its own binding through --readiness-audit-root.
        self.assertEqual(kwargs["exclude"], (M.READINESS_AUDIT_REL,))

    def test_present_inputs_go_on_to_the_checks(self):
        with patch("sys.stderr"):
            code, land = self.run_main(["--record-baseline", "--root", str(ROOT)], None)
        self.assertEqual(code, 3)  # the stub stops at the first step after the guard
        land.ignored_input_guard.assert_called_once()

    def test_override_reaches_the_guard(self):
        with patch("sys.stderr"):
            code, land = self.run_main(["--record-baseline", "--allow-missing-inputs", "--root", str(ROOT)], None)
        self.assertEqual(code, 3)
        self.assertIs(land.ignored_input_guard.call_args.kwargs["allow_missing"], True)

    def test_a_sparse_tree_keeps_its_own_refusal_first(self):
        with patch.object(M, "sparse_paths", return_value=["Plans"]), patch("sys.stderr"):
            code, land = self.run_main(["--record-baseline", "--root", str(ROOT)], 2)
        self.assertEqual(code, 3)
        land.ignored_input_guard.assert_not_called()
        with patch.object(M, "sparse_paths", return_value=["Plans"]):
            code, land = self.run_main(["--record-baseline", "--allow-sparse", "--root", str(ROOT)], 2)
        self.assertEqual(code, 2)

    def test_a_comparison_run_takes_no_guard_and_no_override(self):
        with patch("sys.stderr"):
            code, land = self.run_main(["--root", str(ROOT)], None)
        self.assertEqual(code, 3)
        land.ignored_input_guard.assert_not_called()
        with patch("sys.stderr"), self.assertRaises(SystemExit) as raised:
            self.run_main(["--allow-missing-inputs"], None)
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()


class AggregateReportsTests(unittest.TestCase):
    """The three aggregate checks overlap, and their reports come back in CHECKS order."""

    def runner(self, delays, state, lock, fail=None):
        def run(check):
            with lock:
                state["now"] += 1
                state["peak"] = max(state["peak"], state["now"])
            try:
                time.sleep(delays.get(check, 0))
                if fail and check in fail:
                    raise RuntimeError(fail[check])
                return {"status": "pass", "check": check}
            finally:
                with lock:
                    state["now"] -= 1
        return run

    def test_jobs_one_is_the_serial_loop(self):
        import threading
        state = {"now": 0, "peak": 0}
        reports = M.aggregate_reports(
            self.runner({name: 0.01 for name in M.CHECKS}, state, threading.Lock()), 1)
        self.assertEqual(list(reports), list(M.CHECKS))
        self.assertEqual(state["peak"], 1)

    def test_parallel_reports_keep_the_check_order(self):
        import threading
        state = {"now": 0, "peak": 0}
        delays = {M.CHECKS[0]: 0.06, M.CHECKS[1]: 0.01, M.CHECKS[2]: 0.02}
        reports = M.aggregate_reports(self.runner(delays, state, threading.Lock()), 3)
        self.assertEqual(list(reports), list(M.CHECKS))
        self.assertGreater(state["peak"], 1)

    def test_an_unreadable_check_is_raised_in_check_order(self):
        import threading
        state = {"now": 0, "peak": 0}
        with self.assertRaises(RuntimeError) as raised:
            M.aggregate_reports(
                self.runner({}, state, threading.Lock(),
                            fail={M.CHECKS[1]: "audit fell over", M.CHECKS[2]: "migration fell over"}),
                3)
        self.assertEqual(str(raised.exception), "audit fell over")


class AggregateReadinessInputs(LandingRun):
    def test_readiness_source_link_changes_refuse_comparison_and_recording(self):
        self.check_readiness_source_link_changes(supports_snapshot=True)

    def test_historical_readiness_source_link_changes_refuse_comparison_and_recording(self):
        self.check_readiness_source_link_changes(supports_snapshot=False)

    def check_readiness_source_link_changes(self, *, supports_snapshot):
        self.stub()
        self.module.target_worker_support = lambda root: (True, True)
        self.module.target_readiness_snapshot_support = lambda root: supports_snapshot
        original_check = self.module.run_check
        mkdtemp = tempfile.mkdtemp
        edition_a, edition_b = (self.repo / name for name in ("edition-a", "edition-b"))
        inventory = "CURRENT_EVENT_SOURCE_INVENTORY.json"
        for edition, value in ((edition_a, "A"), (edition_b, "B")):
            edition.mkdir()
            (edition / inventory).write_text(json.dumps({"edition": value}))
        selected = self.repo / "selected"
        current = self.repo / "current"

        def publish(link, target):
            replacement = link.with_suffix(".new")
            replacement.symlink_to(target, target_is_directory=True)
            replacement.replace(link)

        publish(selected, edition_a)
        common = ("--readiness-audit-root", str(selected))
        self.assertEqual(self.run_main(*common, "--record-baseline", "--baseline", "baseline.json")[0],
                         0, self.stderr)
        baseline = self.repo / "baseline.json"
        original_bytes = baseline.read_bytes()
        refused = self.repo / "refused.json"
        row_report = Path(self.enterContext(tempfile.TemporaryDirectory())) / "rows.json"
        for timing in ("startup", "dispatch", "rollback", "verdict"):
            for jobs in (1, 4):
                for record in (False, True):
                    with self.subTest(timing=timing, jobs=jobs, record=record):
                        publish(current, edition_a)
                        publish(selected, edition_a if timing == "startup" else current)
                        seen = []

                        def make_scratch(*args, **kwargs):
                            if timing == "startup" and kwargs.get("prefix") == "pm-landing-check-slots-":
                                publish(selected, edition_b)
                            return mkdtemp(*args, **kwargs)

                        def run_check(check, root, run_dir, timeout, workers, env, supports_jobs):
                            if check == "run-gates" and timing != "startup":
                                edition = Path(env.get(M.SNAPSHOT_ENV, root / M.READINESS_AUDIT_REL))
                                seen.append(json.loads((edition / inventory).read_bytes())["edition"])
                                if timing in ("dispatch", "rollback"):
                                    publish(current, edition_b)
                                    if timing == "rollback":
                                        publish(current, edition_a)
                            return original_check(check, root, run_dir, timeout, workers, env, supports_jobs)

                        finish_name = "build_baseline" if record else "pm7_inventory_stale"
                        finish = getattr(self.module, finish_name)

                        def finish_report(*args, **kwargs):
                            result = finish(*args, **kwargs)
                            if timing == "verdict":
                                publish(current, edition_b)
                            return result

                        mode = (("--record-baseline", "--baseline", str(refused)) if record else
                                ("--base", self.base, "--baseline", str(baseline),
                                 "--row-report", str(row_report)))
                        with patch.object(tempfile, "mkdtemp", make_scratch), \
                                patch.object(self.module, "run_check", run_check), \
                                patch.object(self.module, finish_name, finish_report):
                            code, out = self.run_main(*common, "--jobs", str(jobs), *mode)
                        self.assertEqual(code, 3, out + self.stderr)
                        self.assertEqual(out, "")
                        self.assertIn("readiness audit", self.stderr)
                        self.assertEqual(seen, [] if timing == "startup" else ["A"])
                        self.assertEqual(selected.resolve(), edition_a if timing == "rollback" else edition_b)
                        self.assertEqual(baseline.read_bytes(), original_bytes)
                        self.assertFalse(refused.exists())
                        self.assertFalse(row_report.exists())

    def test_the_supplied_path_must_still_open_before_comparison_or_recording(self):
        self.stub()
        self.module.target_worker_support = lambda root: (True, True)
        edition = self.repo / "edition"
        edition.mkdir()
        (edition / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text("{}", encoding="utf-8")
        intermediate = self.repo / "intermediate"
        intermediate.mkdir()
        moved = intermediate.with_name("moved")
        selected = self.repo / "selected"
        selected.symlink_to("intermediate/../edition", target_is_directory=True)
        source = ("--readiness-audit-root", str(selected))
        baseline = self.repo / "baseline.json"
        recorded = self.repo / "recorded.json"
        rows = Path(self.enterContext(tempfile.TemporaryDirectory())) / "rows.json"
        code, out = self.run_main(*source, "--record-baseline", "--baseline", str(baseline))
        self.assertEqual(code, 0, out + self.stderr)
        original_bytes = baseline.read_bytes()
        original_check = self.module.run_check

        def disconnect(check, *args):
            if check == "run-gates":
                intermediate.rename(moved)
                with self.assertRaises(FileNotFoundError):
                    selected.stat()
                self.assertTrue(edition.is_dir())
            return original_check(check, *args)

        for jobs in (1, 4):
            for record in (False, True):
                with self.subTest(jobs=jobs, record=record):
                    mode = (("--record-baseline", "--baseline", str(recorded)) if record else
                            ("--base", self.base, "--baseline", str(baseline), "--row-report", str(rows)))
                    try:
                        with patch.object(self.module, "run_check", disconnect):
                            code, out = self.run_main(*source, "--jobs", str(jobs), *mode)
                        self.assertEqual(code, 3, out + self.stderr)
                        self.assertIn("readiness audit source is not a directory", self.stderr)
                        self.assertIn(str(selected), self.stderr)
                        self.assertEqual(out, "")
                        self.assertEqual(baseline.read_bytes(), original_bytes)
                        self.assertFalse(recorded.exists())
                        self.assertFalse(rows.exists())
                    finally:
                        moved.rename(intermediate)

    def test_readers_share_a_snapshot_when_the_live_edition_is_restored_before_aggregate_returns(self):
        import threading

        self.stub()
        readiness = self.repo / M.READINESS_AUDIT_REL
        readiness.mkdir(parents=True)
        inventory = readiness / "CURRENT_EVENT_SOURCE_INVENTORY.json"
        inventory.write_text('{"edition": 1}', encoding="utf-8")
        common = ("--readiness-audit-root", str(readiness))
        code, out = self.run_main(*common, "--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out + self.stderr)
        compare_baseline = self.repo / "baseline.json"
        new_baseline = self.repo / "mixed.json"
        baseline_bytes = compare_baseline.read_bytes()
        original_check = self.module.run_check

        for jobs in (1, 4):
            for record in (False, True):
                with self.subTest(jobs=jobs, record=record):
                    inventory.write_text('{"edition": 1}', encoding="utf-8")
                    self.module.target_worker_support = lambda root: (True, True)
                    self.module.target_readiness_snapshot_support = lambda root: True
                    first_read, restored = threading.Event(), threading.Event()
                    seen = {}

                    def read_edition(check, root, run_dir, timeout, workers, env, supports_jobs):
                        snapshot = Path(env.get(M.SNAPSHOT_ENV, readiness))
                        if check == "run-gates":
                            inventory.write_text('{"edition": 2}', encoding="utf-8")
                            seen[check] = json.loads((snapshot / inventory.name).read_bytes())["edition"]
                            first_read.set()
                            if jobs > 1:
                                self.assertTrue(restored.wait(timeout=5))
                        if check == "audit-governance":
                            self.assertTrue(first_read.wait(timeout=5))
                            inventory.write_text('{"edition": 1}', encoding="utf-8")
                            seen[check] = json.loads((snapshot / inventory.name).read_bytes())["edition"]
                            restored.set()
                        if check == "plan-migration-validate" and jobs > 1:
                            self.assertTrue(restored.wait(timeout=5))
                        return original_check(check, root, run_dir, timeout, workers, env, supports_jobs)

                    mode = (("--record-baseline", "--baseline", str(new_baseline)) if record else
                            ("--base", self.base, "--baseline", str(compare_baseline)))
                    with patch.object(self.module, "run_check", read_edition):
                        code, out = self.run_main(*common, "--jobs", str(jobs), *mode)
                    self.assertEqual(code, 3, out + self.stderr)
                    self.assertIn("readiness audit", self.stderr)
                    if jobs > 1:
                        self.assertEqual(seen, {"run-gates": 1, "audit-governance": 1})
                        self.assertEqual(inventory.read_text(encoding="utf-8"), '{"edition": 1}')
                    self.assertEqual(compare_baseline.read_bytes(), baseline_bytes)
                    self.assertFalse(new_baseline.exists())

    def test_exports_receive_the_aggregate_snapshot_and_its_tampering_refuses_the_baseline(self):
        self.stub()
        self.module.target_readiness_snapshot_support = lambda root: True
        live = self.repo / M.READINESS_AUDIT_REL
        live.mkdir(parents=True)
        inventory = live / "CURRENT_EVENT_SOURCE_INVENTORY.json"
        inventory.write_bytes(b'{"edition": 1}')
        read_paths = []
        original_check = self.module.run_check

        def capture_snapshot(check, root, run_dir, timeout, jobs, env, supports_jobs):
            snapshot = Path(env[M.SNAPSHOT_ENV])
            read_paths.append(snapshot)
            self.assertEqual((snapshot / inventory.name).read_bytes(), inventory.read_bytes())
            self.assertEqual(snapshot.stat().st_mode & 0o222, 0)
            self.assertEqual((snapshot / inventory.name).stat().st_mode & 0o222, 0)
            return original_check(check, root, run_dir, timeout, jobs, env, supports_jobs)

        def tamper_with_snapshot(*args, env, **kwargs):
            snapshot = Path(env[M.SNAPSHOT_ENV])
            self.assertEqual(read_paths, [snapshot] * len(M.CHECKS))
            copy = snapshot / inventory.name
            copy.chmod(0o600)
            copy.write_bytes(b'{"edition": 2}')
            return {}, []

        with patch.object(self.module, "run_check", capture_snapshot), \
                patch.object(self.module, "key_from_exports", tamper_with_snapshot):
            code, out = self.run_main("--record-baseline", "--baseline", "baseline.json",
                                      "--readiness-audit-root", str(live))
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("readiness audit snapshot changed", self.stderr)
        self.assertEqual(inventory.read_bytes(), b'{"edition": 1}')
        self.assertFalse(read_paths[0].parent.exists())
        self.assertFalse((self.repo / "baseline.json").exists())

    def test_a_changed_edition_is_rejected_even_if_the_next_worker_restores_it(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor

        self.stub()
        self.module.target_worker_support = lambda root: (True, True)
        self.module.target_readiness_snapshot_support = lambda root: True
        readiness = self.repo / M.READINESS_AUDIT_REL
        readiness.mkdir(parents=True)
        inventory = readiness / "CURRENT_EVENT_SOURCE_INVENTORY.json"
        inventory.write_text('{"edition": 1}', encoding="utf-8")
        original_check = self.module.run_check
        compare_baseline = self.repo / "baseline.json"
        new_baseline = self.repo / "mixed.json"
        common_args = ("--readiness-audit-root", str(readiness))
        code, out = self.run_main(*common_args, "--record-baseline", "--baseline", str(compare_baseline))
        self.assertEqual(code, 0, out + self.stderr)
        baseline_bytes = compare_baseline.read_bytes()

        for jobs in (1, 4):
            for record in (False, True):
                with self.subTest(jobs=jobs, record=record):
                    inventory.write_text('{"edition": 1}', encoding="utf-8")
                    audit_finished = threading.Event()

                    class SignalAuditCompletion(ThreadPoolExecutor):
                        def submit(self, fn, check):
                            future = super().submit(fn, check)
                            if check == "audit-governance":
                                future.add_done_callback(lambda _: audit_finished.set())
                            return future

                    def change_edition(check, *args):
                        if check == "audit-governance":
                            inventory.write_text('{"edition": 2}', encoding="utf-8")
                        if check == "run-gates" and jobs > 1:
                            self.assertTrue(audit_finished.wait(timeout=5))
                            inventory.write_text('{"edition": 1}', encoding="utf-8")
                        return original_check(check, *args)

                    mode = (("--record-baseline", "--baseline", str(new_baseline)) if record else
                            ("--base", self.base, "--baseline", str(compare_baseline)))
                    with tempfile.TemporaryDirectory() as keep, \
                            patch.object(self.module, "ThreadPoolExecutor", SignalAuditCompletion), \
                            patch.object(self.module, "run_check", change_edition):
                        code, out = self.run_main(*common_args, "--jobs", str(jobs), *mode,
                                                  "--keep-check-reports", keep)
                        kept = {path.stem for path in Path(keep).glob("*.json")}
                        expected = set(M.CHECKS) if jobs > 1 else {"run-gates", "audit-governance"}
                        self.assertEqual(kept, expected)
                    if jobs > 1:
                        self.assertEqual(inventory.read_text(encoding="utf-8"), '{"edition": 1}')
                    self.assertEqual(code, 3, out + self.stderr)
                    self.assertIn("readiness audit inputs changed during audit-governance", self.stderr)
                    self.assertEqual(compare_baseline.read_bytes(), baseline_bytes)
                    self.assertFalse(new_baseline.exists())


class SharedWorkerBudget(LandingRun):
    """Review N-F: --jobs is one budget for the whole check, capped, and gated on free memory."""

    def capture(self):
        self.module.target_worker_support = lambda root: (True, True)
        self.module.target_readiness_snapshot_support = lambda root: True
        seen = []

        def run_check(name, root, run_dir, timeout, jobs=1, env=None, supports_jobs=True):
            if env is None:
                seen.append((name, jobs, None))
            else:
                slot_dir = Path(env[M.SLOTS_DIR_ENV]) if M.SLOTS_DIR_ENV in env else None
                seen.append((name, jobs, {
                    "count": env.get(M.SLOTS_COUNT_ENV),
                    "floor": env.get(M.MEMORY_FLOOR_MB_ENV),
                    "headroom": env.get(M.MEMORY_HEADROOM_MB_ENV),
                    "settle": env.get(M.START_SETTLE_SECONDS_ENV),
                    "files": sorted(path.name for path in slot_dir.glob("slot-*.lock")) if slot_dir else [],
                }))
            return {"check": name, "status": "pass", "failures": []}

        self.module.run_check = run_check
        self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
        return seen

    def test_the_children_get_one_budget_of_the_stated_size(self):
        seen = self.capture()
        code, out = self.run_main("--jobs", "4", "--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out + self.stderr)
        self.assertEqual(sorted(name for name, _jobs, _env in seen), sorted(M.CHECKS))
        for _name, jobs, environment in seen:
            self.assertEqual(jobs, 4)
            self.assertEqual(environment, {"count": "4", "floor": "6144", "headroom": "2048", "settle": "10",
                                           "files": [f"slot-{index}.lock" for index in range(4)]})

    def test_jobs_one_has_no_budget_and_no_floor(self):
        seen = self.capture()
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 0, out + self.stderr)
        for _name, jobs, environment in seen:
            self.assertEqual(jobs, 1)
            # Review A3: the environment is explicit even here, and carries no budget.
            self.assertEqual(environment, {"count": None, "floor": None, "headroom": None, "settle": None,
                                           "files": []})

    def refused(self, *argv):
        import contextlib
        import io

        self.capture()
        errors = io.StringIO()
        sys.argv = ["pm-landing-check.py", "--root", str(self.repo), *argv,
                    "--record-baseline", "--baseline", "baseline.json"]
        with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as raised:
            self.module.main()
        self.assertEqual(raised.exception.code, 2)
        return errors.getvalue()

    def test_more_workers_than_the_cap_is_refused(self):
        self.assertIn("--jobs must be between 1 and", self.refused("--jobs", str(M.MAX_JOBS + 1)))

    def test_a_negative_memory_floor_is_refused(self):
        self.assertIn("--memory-floor-gb must not be negative",
                      self.refused("--memory-floor-gb", "-1"))

    def test_a_negative_headroom_is_refused(self):
        self.assertIn("--memory-headroom-gb must not be negative",
                      self.refused("--memory-headroom-gb", "-1"))

    def test_a_negative_settle_is_refused(self):
        self.assertIn("--start-settle-seconds must not be negative",
                      self.refused("--start-settle-seconds", "-1"))

    def test_worker_limits_must_be_finite(self):
        for option in ("--memory-floor-gb", "--memory-headroom-gb", "--start-settle-seconds"):
            for value in ("nan", "inf", "-inf"):
                with self.subTest(option=option, value=value):
                    self.assertIn(f"{option} must be finite", self.refused("--jobs", "4", f"{option}={value}"))

    def runs_are_shared(self, *argv, current_target=True):
        self.capture()
        self.module.target_readiness_snapshot_support = lambda root: current_target
        shared = []
        check = self.module.run_check

        def seen(name, root, run_dir, timeout, jobs, env, supports_jobs):
            shared.append(M.SHARED_RUNS_DIR_ENV in env)
            return check(name, root, run_dir, timeout, jobs, env, supports_jobs)

        with patch.object(self.module, "run_check", seen):
            code, out = self.run_main(*argv, "--baseline", "baseline.json")
        self.assertEqual((code, len(shared), len(set(shared))), (0, len(M.CHECKS), 1), out + self.stderr)
        return shared[0]

    def test_a_comparison_of_a_current_target_shares_runs_whatever_the_number_of_jobs(self):
        self.runs_are_shared("--record-baseline")
        for jobs in ("1", "4"):
            with self.subTest(jobs=jobs):
                self.assertTrue(self.runs_are_shared("--base", self.base, "--jobs", jobs))

    def test_a_baseline_recording_and_a_historical_target_run_every_copy_on_its_own(self):
        for jobs in ("1", "4"):
            with self.subTest(jobs=jobs):
                self.assertFalse(self.runs_are_shared("--record-baseline", "--jobs", jobs))
                self.assertFalse(self.runs_are_shared("--base", self.base, "--jobs", jobs, current_target=False))

    def link_the_raw_captures(self):
        captures = self.repo.parent / f"{self.repo.name}-captures"
        captures.mkdir()
        self.addCleanup(shutil.rmtree, captures)
        for name in ("a.json", "b.json"):
            (captures / name).write_text("{}", encoding="utf-8")
        link = self.repo / RAW_CAPTURE_LINK
        link.parent.mkdir(parents=True)
        link.symlink_to(captures, target_is_directory=True)
        return captures

    def landing_while(self, change, *, at, argv=()):
        self.capture()
        check, export = self.module.run_check, self.module.key_from_exports

        def checking(name, *how):
            if name == at:
                change()
            return check(name, *how)

        def exporting(*how, **more):
            exported = export(*how, **more)
            if at == "exports":
                change()
            return exported

        with patch.object(self.module, "run_check", checking), \
                patch.object(self.module, "key_from_exports", exporting):
            code, _out = self.run_main(*(argv or ("--base", self.base)), "--baseline", "baseline.json")
        return code

    def test_a_raw_capture_that_changed_during_the_checks_stops_the_landing_by_name(self):
        captures = self.link_the_raw_captures()
        self.capture()
        self.record()
        for at in (*M.CHECKS, "exports"):
            with self.subTest(at=at):
                code = self.landing_while(lambda: (captures / "b.json").write_text(f"[{at!r}]"), at=at)
                self.assertEqual(code, 3, self.stderr)
                self.assertIn(f"{RAW_CAPTURE_LINK}/b.json", self.stderr)
                self.assertNotIn("a.json", self.stderr)
                self.assertIn("run the check again", self.stderr)

    def test_a_landing_whose_raw_captures_stand_still_goes_on(self):
        captures = self.link_the_raw_captures()
        self.capture()
        self.record()
        for at in (*M.CHECKS, "exports"):
            with self.subTest(at=at):
                self.assertEqual(self.landing_while(lambda: (captures / "b.json").read_text(), at=at), 0, self.stderr)

    def test_a_baseline_recording_reads_the_raw_captures_anew_for_every_use_and_goes_on(self):
        captures = self.link_the_raw_captures()
        self.assertEqual(self.landing_while(lambda: (captures / "b.json").write_text("[1]"), at="exports",
                                            argv=("--record-baseline",)), 0, self.stderr)

    def test_many_changed_raw_captures_are_counted_past_the_first_five(self):
        captures = self.link_the_raw_captures()
        self.capture()
        self.record()

        def add_twelve():
            for index in range(12):
                (captures / f"new-{index:02}.json").write_text("{}", encoding="utf-8")

        self.assertEqual(self.landing_while(add_twelve, at="run-gates"), 3)
        self.assertIn("new-04.json and 7 more", self.stderr)
        self.assertNotIn("new-05.json", self.stderr)

    def test_the_children_learn_what_the_branch_is_measured_against(self):
        self.capture()
        self.record()
        seen = []
        check = self.module.run_check

        def noting(name, root, run_dir, timeout, jobs, env, supports_jobs):
            seen.append(env.get("PM_LANDING_CHECK_BASE"))
            return check(name, root, run_dir, timeout, jobs, env, supports_jobs)

        with patch.object(self.module, "run_check", noting):
            self.compare()
        self.assertEqual(seen, [self.base] * len(M.CHECKS))

    def test_inherited_budget_and_child_flag_never_reach_children(self):
        seen = self.capture()
        inherited = {name: "inherited" for name in (
            M.SLOTS_DIR_ENV, M.SLOTS_COUNT_ENV, M.MEMORY_FLOOR_MB_ENV, M.MEMORY_HEADROOM_MB_ENV,
            M.START_SETTLE_SECONDS_ENV, M.AGGREGATE_CHILD_ENV, M.SHARED_RUNS_DIR_ENV, "PM_LANDING_CHECK_BASE",
        )}
        check = self.module.run_check

        def capture_env(name, root, run_dir, timeout, jobs, env, supports_jobs):
            self.assertTrue(inherited.keys().isdisjoint(env))
            return check(name, root, run_dir, timeout, jobs, env, supports_jobs)

        with patch.dict(os.environ, inherited), patch.object(self.module, "run_check", capture_env):
            self.record()
        self.assertEqual(len(seen), len(M.CHECKS))



OLD_TARGET_VERIFIER = '''import json, sys
if "--help" in sys.argv:
    print("usage: pm-plans-verify.py run-gates [--subcheck-timeout-seconds N] [--report FILE]")
    raise SystemExit(0)
if "--jobs" in sys.argv:
    print("pm-plans-verify.py: error: unrecognized arguments: --jobs", file=sys.stderr)
    raise SystemExit(2)
with open(sys.argv[sys.argv.index("--report") + 1], "w", encoding="utf-8") as handle:
    json.dump({"schema_id": "pm.plans_verify.report.v1", "check": sys.argv[1], "status": "pass",
               "failures": []}, handle)
print(json.dumps({"status": "pass"}))
'''

NEW_TARGET_VERIFIER = '''import json, sys
if "--help" in sys.argv:
    print("usage: pm-plans-verify.py run-gates [--jobs N] [--subcheck-timeout-seconds N] [--report FILE]")
    raise SystemExit(0)
if "--jobs" not in sys.argv:
    print("pm-plans-verify.py: error: --jobs is required by this test", file=sys.stderr)
    raise SystemExit(2)
with open(sys.argv[sys.argv.index("--report") + 1], "w", encoding="utf-8") as handle:
    json.dump({"schema_id": "pm.plans_verify.report.v1", "check": sys.argv[1], "status": "pass",
               "failures": []}, handle)
print(json.dumps({"status": "pass"}))
'''


class HistoricalTargetEnvironment(LandingRun):
    def test_a_stable_historical_target_runs_serially_even_with_a_worker_budget(self):
        import threading

        scripts = self.repo / "scripts"
        scripts.mkdir()
        verifier = NEW_TARGET_VERIFIER.replace("[--report FILE]",
                                               f"[--report FILE] {M.LANDING_BUDGET_CAPABILITY}")
        (scripts / "pm-plans-verify.py").write_text(verifier, encoding="utf-8")
        (scripts / "pm-plan-migration.py").write_text(
            """print('{"status": "pass", "failures": []}')""", encoding="utf-8")
        self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
        self.module.aggregate_subcheck_commands = lambda *args: {}
        real_run_check = self.module.run_check
        caller = threading.get_ident()
        calls = []

        def run_check(name, root, run_dir, timeout, workers, env, supports_jobs):
            calls.append((name, threading.get_ident(), workers))
            self.assertTrue(set(M.SNAPSHOT_ENV_NAMES).isdisjoint(env))
            self.assertNotIn(M.SLOTS_DIR_ENV, env)
            return real_run_check(name, root, run_dir, timeout, workers, env, supports_jobs)

        source = self.repo / "edition"
        source.mkdir()
        (source / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text("{}", encoding="utf-8")
        args = ("--readiness-audit-root", str(source))
        expected_dispatch = [(name, caller, 1) for name in M.CHECKS]
        results = []
        with patch.object(self.module, "run_check", run_check):
            for jobs in (1, 4):
                with self.subTest(jobs=jobs):
                    requested = (*args, "--jobs", str(jobs))
                    calls.clear()
                    code, out = self.run_main(*requested, "--record-baseline", "--baseline", "baseline.json")
                    self.assertEqual(code, 0, out + self.stderr)
                    code, out = self.run_main(*requested, "--base", self.base, "--baseline", "baseline.json")
                    self.assertEqual(code, 0, out + self.stderr)
                    results.append(out)
                    self.assertEqual(calls, expected_dispatch * 2)
                    self.assertEqual(self.stderr.count("historical target: serial with end-of-run check"), 1)
                    self.assertFalse((self.repo / M.READINESS_AUDIT_REL).exists())
        self.assertEqual(results, results[:1] * 2)

    def test_retired_cache_environment_cannot_change_a_verifier_result(self):
        scripts = self.repo / "scripts"
        scripts.mkdir()
        (scripts / "pm-plans-verify.py").write_text(textwrap.dedent("""
            import json, os, sys
            from pathlib import Path

            args = sys.argv[1:]
            check = "help" if "--help" in args else args[0]
            legacy_env = sorted(name for name in os.environ if name.startswith("PM_PLANS_VERIFY_DEDUPE"))
            Path(check + ".env.json").write_text(json.dumps(legacy_env))
            if check == "help":
                print("usage: pm-plans-verify.py run-gates [--jobs N] landing-readiness-snapshot-v1")
                raise SystemExit()

            # This version reuses a stale passing result when both cache inputs are present.
            cached_pass = os.environ.get("PM_PLANS_VERIFY_DEDUPE_DIR") and os.environ.get(
                "PM_PLANS_VERIFY_DEDUPE_STAMP")
            rows = [] if cached_pass else [{"error": "real_failure", "line": n} for n in (1, 2)]
            if check == "run-gates":
                report = {
                    "checks": {"lint_path_refs": {"status": "fail", "failures": len(rows)}},
                    "failures": [{"check": "lint_path_refs", "failures": rows[:1]}] if rows else [],
                }
            else:
                if check == "audit-governance":
                    rows = []
                report = {"failures": rows}
            report.update(check=check, status="fail" if rows else "pass")
            Path(args[args.index("--report") + 1]).write_text(json.dumps(report))
        """), encoding="utf-8")
        (scripts / "pm-plan-migration.py").write_text(textwrap.dedent("""
            import json, os
            from pathlib import Path
            legacy_env = sorted(name for name in os.environ if name.startswith("PM_PLANS_VERIFY_DEDUPE"))
            Path("migration.env.json").write_text(json.dumps(legacy_env))
            print(json.dumps({"status": "pass", "failures": []}))
        """), encoding="utf-8")
        self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
        self.module.aggregate_subcheck_argv = lambda *args: {("run-gates", "lint_path_refs"): ["lint-path-refs"]}
        inherited = {
            "PM_PLANS_VERIFY_DEDUPE_DIR": "old-cache",
            "PM_PLANS_VERIFY_DEDUPE_STAMP": "old-inputs",
            "PM_PLANS_VERIFY_DEDUPE_OWNER_TOKEN": "old-token",
            "PM_PLANS_VERIFY_DEDUPE_FUTURE_SETTING": "also-retired",
        }
        with patch.dict(os.environ, inherited):
            self.record()
            self.assertEqual({key: os.environ[key] for key in inherited}, inherited)

        baseline = json.loads((self.repo / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(baseline["checks"]["run-gates"]["failure_total"], 2)
        self.assertEqual(sum(row["count"] for row in baseline["export_buckets"]), 2)
        for check in ("help", "run-gates", "audit-governance", "migration", "lint-path-refs"):
            with self.subTest(check=check):
                received = json.loads((self.repo / f"{check}.env.json").read_text(encoding="utf-8"))
                self.assertEqual(received, [])


class TargetBudgetNegotiation(LandingRun):
    def test_snapshot_capable_targets_without_the_budget_run_whole_aggregates_serially(self):
        import threading

        scripts = self.repo / "scripts"
        scripts.mkdir()
        (scripts / "pm-plan-migration.py").write_text(
            """print('{"status": "pass", "failures": []}')""", encoding="utf-8")
        caller = threading.get_ident()
        real_run_check = self.module.run_check
        for source, cli_jobs, reason in ((OLD_TARGET_VERIFIER, False, "--jobs"),
                                         (NEW_TARGET_VERIFIER, True, "shared validator budget")):
            with self.subTest(reason=reason):
                # Probe each target once using the real subprocess path.
                self.module = load_module()
                self.module.SHARED_READINESS_AUDIT_ROOT = self.repo / "no-shared-audit"
                self.module.SHARED_CHECKOUT = self.repo
                self.module.current_run_dir = lambda root: "Plans/.plan_migration/run-017"
                source = source.replace("[--report FILE]", f"[--report FILE] {M.SNAPSHOT_CAPABILITY}")
                (scripts / "pm-plans-verify.py").write_text(source, encoding="utf-8")
                calls = []

                def run_check(name, root, run_dir, timeout, jobs, env, supports_jobs):
                    calls.append((name, threading.get_ident(), jobs, supports_jobs, M.SLOTS_DIR_ENV in env))
                    self.assertEqual(env[M.SNAPSHOT_REPO_ENV], str(root))
                    self.assertNotEqual(env[M.SNAPSHOT_ENV], str(self.repo / "elsewhere"))
                    return real_run_check(name, root, run_dir, timeout, jobs, env, supports_jobs)

                inherited = {key: str(self.repo / "elsewhere") for key in M.SNAPSHOT_ENV_NAMES}
                with patch.dict(os.environ, inherited), patch.object(self.module, "run_check", run_check):
                    code, out = self.run_main("--jobs", "4", "--record-baseline", "--baseline", "baseline.json")
                self.assertEqual(code, 0, out + self.stderr)
                self.assertEqual(calls, [(name, caller, 1, cli_jobs, False) for name in M.CHECKS])
                self.assertIn("running serially", self.stderr)
                self.assertIn(reason, self.stderr)


class TargetJobsNegotiation(unittest.TestCase):
    """Review A2: the checker runs a target checkout's own verifier, which may predate --jobs."""

    def make_root(self, files):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        (root / "scripts").mkdir(parents=True)
        for name, body in files.items():
            (root / "scripts" / name).write_text(body, encoding="utf-8")
        return root

    def test_capability_probe_leaves_a_cold_target_unchanged(self):
        root = self.make_root({
            "pm-plans-verify.py": "from probe_helper import capability\nprint(capability)\n",
            "probe_helper.py": f"capability = {M.SNAPSHOT_CAPABILITY!r}\n",
        })
        before = sorted(root.rglob("*"))
        with patch.dict(os.environ):
            os.environ.pop("PYTHONDONTWRITEBYTECODE", None)
            os.environ.pop("PYTHONPYCACHEPREFIX", None)
            self.assertTrue(M.target_readiness_snapshot_support(root))
        self.assertEqual(sorted(root.rglob("*")), before)

    def test_an_older_target_is_run_without_the_option(self):
        root = self.make_root({"pm-plans-verify.py": OLD_TARGET_VERIFIER})
        self.assertFalse(M.target_accepts_jobs(root))
        report = M.run_check("run-gates", root, "run", 1800, 4, dict(os.environ), None)
        self.assertEqual(report["status"], "pass")

    def test_a_newer_target_gets_the_option(self):
        root = self.make_root({"pm-plans-verify.py": NEW_TARGET_VERIFIER})
        self.assertTrue(M.target_accepts_jobs(root))
        report = M.run_check("run-gates", root, "run", 1800, 4, dict(os.environ), None)
        self.assertEqual(report["status"], "pass")
        argv = M.check_argv("run-gates", Path("/tmp/report.json"), 1800, 4, True)
        self.assertEqual(argv[argv.index("--jobs") + 1], "4")
        self.assertEqual(M.check_argv("run-gates", Path("/tmp/report.json"), 1800, 4, False).count("--jobs"), 0)

    def test_snapshot_refs_keep_the_logical_path_and_case_errors(self):
        root = self.make_root({})
        live = root / M.READINESS_AUDIT_REL
        live.mkdir(parents=True)
        with tempfile.TemporaryDirectory() as scratch:
            snapshot = Path(scratch) / "edition"
            snapshot.mkdir()
            (snapshot / "receipt.json").write_text("{}")
            spec = importlib.util.spec_from_file_location("snapshot_path_test", ROOT / "scripts/pm-plans-verify.py")
            verifier = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(verifier)
            env = {M.SNAPSHOT_ENV: str(snapshot), M.SNAPSHOT_REPO_ENV: str(root)}
            logical = f"{M.READINESS_AUDIT_REL}/receipt.json"
            wrong_case = logical.replace(live.name, live.name.upper())
            with patch.object(verifier, "ROOT", root), patch.dict(os.environ, env):
                resolved, error = verifier.exact_path(logical)
                self.assertIsNone(error)
                self.assertEqual(resolved, snapshot / "receipt.json")
                self.assertEqual(verifier.rel(resolved), logical)
                resolved, error = verifier.exact_path(wrong_case)
                self.assertIsNone(resolved)
                self.assertEqual(error["error"], "case_mismatched_ref")
                self.assertEqual(error["actual"], M.READINESS_AUDIT_REL)

    def test_slot_hold_diagnostics_reach_stderr_before_the_aggregate_finishes(self):
        import contextlib
        import io

        root = self.make_root({"pm-plans-verify.py": textwrap.dedent("""
            import json, sys, time
            from pathlib import Path

            print("other diagnostic", file=sys.stderr, flush=True)
            print("[pm-plans-verify] holding back validate-evidence", file=sys.stderr, flush=True)
            acknowledgement = Path("hold-forwarded")
            deadline = time.monotonic() + 2
            while not acknowledgement.exists() and time.monotonic() < deadline:
                time.sleep(0.01)
            print(json.dumps({"forwarded": acknowledgement.exists()}))
        """)})

        class AcknowledgeHold(io.StringIO):
            def write(self, value):
                if "holding back" in value:
                    (root / "hold-forwarded").touch()
                return super().write(value)

        stderr = AcknowledgeHold()
        with contextlib.redirect_stderr(stderr):
            report = M.run_check("run-gates", root, "run", 1800, supports_jobs=True)

        self.assertTrue(report["forwarded"])
        self.assertEqual(stderr.getvalue(), "[pm-plans-verify] holding back validate-evidence\n")

    def test_a_check_that_outgrew_its_reservation_is_named_to_the_person(self):
        import contextlib
        import io

        spec = importlib.util.spec_from_file_location("reservation_test", ROOT / "scripts/pm-plans-verify.py")
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        reserved = verifier.reserved_memory_mb("lint-path-refs", 0)
        printed, forwarded = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(printed):
            print("[pm-plans-verify] start lint-path-refs", file=sys.stderr)
            verifier.report_outgrown_reservation("lint-path-refs", {"peak_memory_mb": 2 * reserved})
        with contextlib.redirect_stderr(forwarded):
            M.stream_check_stderr(io.StringIO(printed.getvalue()))
        self.assertIn(f"lint-path-refs used {2 * reserved} MB", forwarded.getvalue())
        self.assertEqual(len(forwarded.getvalue().splitlines()), 1)

    def test_what_a_full_temporary_disk_cost_is_named_to_the_person(self):
        import contextlib
        import errno
        import io

        printed, forwarded = io.StringIO(), io.StringIO()
        problem = OSError(errno.ENOSPC, "No space left on device")
        slot = unittest.mock.Mock(**{"truncate.side_effect": problem})
        spec = importlib.util.spec_from_file_location("full_disk_test", ROOT / "scripts/pm-plans-verify.py")
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        with contextlib.redirect_stderr(printed):
            print("[pm-plans-verify] start lint-path-refs", file=sys.stderr)
            sys.modules["pm_shared_runs"].say_not_shared(["python3", "lint-path-refs"], problem)
            verifier.ValidatorSlots(ROOT, 1, fcntl_module=None)._note_reservation(slot, "lint-path-refs", 40)
        with contextlib.redirect_stderr(forwarded):
            M.stream_check_stderr(io.StringIO(printed.getvalue()))
        self.assertEqual(forwarded.getvalue().splitlines(), printed.getvalue().splitlines()[1:])
        self.assertEqual(len(forwarded.getvalue().splitlines()), 2)

    def test_the_base_verifier_really_predates_the_option(self):
        """Two real versions of the same path: the base commit's verifier and this tree's."""
        def show(path):
            return subprocess.run(["git", "-C", str(ROOT), "show", f"9ac9e84a27:{path}"],
                                  capture_output=True, text=True)

        script, wiring = show("scripts/pm-plans-verify.py"), show("scripts/pm_wiring_inventory.py")
        if script.returncode or wiring.returncode:
            self.skipTest("the branch's base commit is not in this clone")
        self.assertNotIn("--jobs", script.stdout)
        old = self.make_root({"pm-plans-verify.py": script.stdout,
                              "pm_wiring_inventory.py": wiring.stdout})
        self.assertFalse(M.target_accepts_jobs(old))
        self.assertFalse(M.target_closure_export_support(old))
        self.assertEqual(M.target_worker_support(ROOT), (True, True))
        self.assertTrue(M.target_readiness_snapshot_support(ROOT))
        self.assertTrue(M.target_closure_export_support(ROOT))
