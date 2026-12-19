#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_pnc019_currentness import _DepthCitations, _sha256_bytes
REPO = Path(__file__).resolve().parents[1]
SIZING = Path(os.environ["PM_EA_C12_SIZING"]) if os.environ.get("PM_EA_C12_SIZING") else None
def git(root, *args, check=True):
    return subprocess.run(["git", *args], cwd=root, check=check, capture_output=True, text=True)
def pointer_value(doc, pointer):
    node = doc
    for token in pointer[2:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        node = node[int(token)] if isinstance(node, list) else node[token]
    return node
def pointer_parent(doc, pointer):
    return pointer_value(doc, "/".join(pointer.split("/")[:-1]))
def build_repo(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@t.t")
    git(root, "config", "user.name", "t")
    (root / "doc.md").write_bytes(b"old version\n")
    git(root, "add", "doc.md")
    git(root, "commit", "-qm", "old")
    old = git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "doc.md").write_bytes(b"new version\n")
    git(root, "add", "doc.md")
    git(root, "commit", "-qm", "new")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    git(root, "checkout", "-qb", "side", old)
    (root / "doc.md").write_bytes(b"side version\n")
    git(root, "add", "doc.md")
    git(root, "commit", "-qm", "side")
    side = git(root, "rev-parse", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "main")
    return old, head, side
class ItemCommitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.old, self.head, self.side = build_repo(self.root)
        self.old_sha = _sha256_bytes(b"old version\n")
        self.citations = _DepthCitations(self.root)
    def resolve(self, item, **kwargs):
        return self.citations.matching_revision("doc.md", item, None, **kwargs)
    def test_old_pin_without_commit_stays_unresolved(self):
        self.assertIsNone(self.resolve({"file_sha256": self.old_sha}))
        self.assertIsNone(self.resolve({"file_sha256": self.old_sha, "sha256": self.old_sha}))
    def test_ancestor_commit_with_matching_blob_resolves(self):
        match = self.resolve({"file_sha256": self.old_sha, "commit": self.old})
        self.assertIsNotNone(match)
        self.assertEqual(match[0], b"old version\n")
        self.assertEqual(match[1], self.old)
        match = self.resolve({"file_sha256": self.old_sha, "commit": self.side if False else self.old, "sha256": self.old_sha}, require_commit=True)
        self.assertEqual(match[1], self.old)
    def test_own_commit_is_last_after_working_tree(self):
        root_citations = _DepthCitations(self.root)
        (self.root / "doc.md").write_bytes(b"old version\n")
        match = root_citations.matching_revision("doc.md", {"file_sha256": self.old_sha, "commit": self.old}, None)
        self.assertIsNone(match[1])
    def test_ancestor_commit_with_differing_blob_stays_unresolved(self):
        self.assertIsNone(self.resolve({"file_sha256": _sha256_bytes(b"other\n"), "commit": self.old}))
        self.assertIsNone(self.resolve({"file_sha256": _sha256_bytes(b"side version\n"), "commit": self.old}))
    def test_non_ancestor_and_malformed_commits_are_ignored(self):
        self.assertIsNone(self.resolve({"file_sha256": _sha256_bytes(b"side version\n"), "commit": self.side}))
        blob = git(self.root, "hash-object", "-w", "doc.md").stdout.strip()
        self.assertRegex(blob, "^[0-9a-f]{40}$")
        self.assertEqual(git(self.root, "cat-file", "-t", blob).stdout.strip(), "blob")
        for bad in (self.old[:7], self.old.upper(), "garbage", "", "0" * 40, blob, 12345, None):
            with self.subTest(commit=bad):
                self.assertIsNone(self.resolve({"file_sha256": self.old_sha, "commit": bad}))
        self.assertIsNone(self.resolve({"file_sha256": self.old_sha, "commit": self.old[:7]}))
    def test_parent_commit_does_not_leak_to_child_locator(self):
        old_doc = b"# Title\n\n## Section\n\nold version\n"
        (self.root / "doc.md").write_bytes(old_doc)
        git(self.root, "add", "doc.md")
        git(self.root, "commit", "-qm", "heading and section")
        recorded = git(self.root, "rev-parse", "HEAD").stdout.strip()
        (self.root / "doc.md").write_bytes(b"# Title\n\n## Section\n\nnew version\n")
        git(self.root, "add", "doc.md")
        git(self.root, "commit", "-qm", "later edit")
        citations = _DepthCitations(self.root)
        parent = {"path": "doc.md", "quote": "old version", "line_start": 5, "line_end": 5,
                  "file_sha256": _sha256_bytes(old_doc), "commit": recorded}
        child = {"path": "doc.md", "quote": "old version", "line_start": 5, "line_end": 5,
                 "file_sha256": _sha256_bytes(old_doc)}
        contexts = list(citations.verified_contexts("doc.md", dict(parent, source_citation=child), None))
        self.assertEqual(len(contexts), 1)
        self.assertEqual(contexts[0].revision, recorded)
        contexts = list(citations.verified_contexts("doc.md", dict(child, source_citation=child), None))
        self.assertEqual(contexts, [])
    def test_require_commit_prefers_head_over_own_commit(self):
        item = {"file_sha256": _sha256_bytes(b"old version\n"), "commit": self.old}
        citations = _DepthCitations(self.root)
        match = citations.matching_revision("doc.md", item, None, require_commit=True)
        self.assertEqual(match[0], b"old version\n")
        self.assertEqual(match[1], self.old)
        (self.root / "doc.md").write_bytes(b"old version\n")
        git(self.root, "add", "doc.md")
        git(self.root, "commit", "-qm", "restore old")
        head = git(self.root, "rev-parse", "HEAD").stdout.strip()
        self.assertNotEqual(head, self.old)
        citations = _DepthCitations(self.root)
        match = citations.matching_revision("doc.md", item, None, require_commit=True)
        self.assertIsNotNone(match)
        self.assertEqual(match[0], b"old version\n")
        self.assertEqual(match[1], head)
        self.assertIsNone(citations.matching_revision("doc.md", item, None)[1])
def mutation_without_ancestor_check():
    import pm_pnc019_currentness as helper
    original = helper._DepthCitations.matching_revision
    def without_check(self, path, item, assessment_revision, maintenance_source=None, *, require_commit=False):
        own = item.get("commit") if isinstance(item, dict) else None
        if isinstance(own, str) and len(own) == 40 and all(c in "0123456789abcdef" for c in own) and self.is_commit(own):
            raw = self.read(path, own)
            if raw is not None and helper._sha256_bytes(raw) == item.get("file_sha256", item.get("sha256")):
                return raw, own
        return original(self, path, item, assessment_revision, maintenance_source, require_commit=require_commit)
    return without_check
class MutationBiteTests(unittest.TestCase):
    def test_removing_ancestor_check_admits_the_side_branch(self):
        import pm_pnc019_currentness as helper
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        old, head, side = build_repo(root)
        citations = helper._DepthCitations(root)
        item = {"file_sha256": _sha256_bytes(b"side version\n"), "commit": side}
        self.assertIsNone(citations.matching_revision("doc.md", item, None))
        mutated = mutation_without_ancestor_check()
        saved = helper._DepthCitations.matching_revision
        helper._DepthCitations.matching_revision = mutated
        try:
            poisoned = helper._DepthCitations(root)
            match = poisoned.matching_revision("doc.md", item, None)
        finally:
            helper._DepthCitations.matching_revision = saved
        self.assertIsNotNone(match)
        self.assertEqual(match[1], side)
    def test_parent_commit_leaking_to_the_child_locator_is_caught(self):
        import pm_pnc019_currentness as helper
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        build_repo(root)
        old_doc = b"# Title\n\n## Section\n\nold version\n"
        (root / "doc.md").write_bytes(old_doc)
        git(root, "add", "doc.md")
        git(root, "commit", "-qm", "heading and section")
        recorded = git(root, "rev-parse", "HEAD").stdout.strip()
        (root / "doc.md").write_bytes(b"# Title\n\n## Section\n\nnew version\n")
        git(root, "add", "doc.md")
        git(root, "commit", "-qm", "later edit")
        parent = {"path": "doc.md", "quote": "old version", "line_start": 5, "line_end": 5,
                  "file_sha256": _sha256_bytes(old_doc), "commit": recorded}
        child = {"path": "doc.md", "quote": "old version", "line_start": 5, "line_end": 5,
                 "file_sha256": _sha256_bytes(old_doc)}
        item = dict(parent, source_citation=child)
        self.assertEqual(len(list(helper._DepthCitations(root).verified_contexts("doc.md", item, None))), 1)
        original = helper._DepthCitations.verified_contexts
        def leak(self_citations, path, locator, assessment_revision, maintenance_source=None, assessment_source=None):
            own = locator.get("commit") if isinstance(locator, dict) else None
            inherited = locator.get("source_citation") if isinstance(locator, dict) else None
            if isinstance(own, str) and isinstance(inherited, dict) and "commit" not in inherited:
                locator = dict(locator, source_citation=dict(inherited, commit=own))
            return original(self_citations, path, locator, assessment_revision, maintenance_source, assessment_source)
        helper._DepthCitations.verified_contexts = leak
        try:
            poisoned = helper._DepthCitations(root)
            self.assertEqual(len(list(poisoned.verified_contexts("doc.md", item, None))), 2)
        finally:
            helper._DepthCitations.verified_contexts = original
    def test_own_commit_first_would_change_the_working_tree_match(self):
        import pm_pnc019_currentness as helper
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        old, head, side = build_repo(root)
        (root / "doc.md").write_bytes(b"old version\n")
        item = {"file_sha256": _sha256_bytes(b"old version\n"), "commit": old}
        citations = helper._DepthCitations(root)
        self.assertIsNone(citations.matching_revision("doc.md", item, None)[1])
        original = helper._DepthCitations.matching_revision
        def own_first(self, path, ev_item, assessment_revision, maintenance_source=None, *, require_commit=False):
            own = ev_item.get("commit") if isinstance(ev_item, dict) else None
            if isinstance(own, str) and len(own) == 40 and all(c in "0123456789abcdef" for c in own) and self.is_commit(own):
                raw = self.read(path, own)
                if raw is not None and helper._sha256_bytes(raw) == ev_item.get("file_sha256", ev_item.get("sha256")):
                    return raw, own
            return original(self, path, ev_item, assessment_revision, maintenance_source, require_commit=require_commit)
        helper._DepthCitations.matching_revision = own_first
        try:
            poisoned = helper._DepthCitations(root)
            self.assertEqual(poisoned.matching_revision("doc.md", item, None)[1], old)
        finally:
            helper._DepthCitations.matching_revision = original
def byte_stability_targets(rows, load):
    locators = {}
    for row in rows:
        locators[row["json_pointer"]] = pointer_parent(load(row["assessment"]), row["json_pointer"])
    cited = {locator["path"] for locator in locators.values()}
    return sorted({row["assessment"] for row in rows} | cited), list(locators.values())
def real_repo_doc(relative):
    return json.loads((REPO / relative).read_text(encoding="utf-8"))
class ByteStabilityCoverage(unittest.TestCase):
    def test_every_row_and_cited_file_is_snapshotted(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "reports/depth").mkdir(parents=True)
        (root / "Plans").mkdir(parents=True)
        rows, cited = [], set()
        for index in range(9):
            assessment, path = "reports/depth/row%d.json" % index, "Plans/cited%d.md" % index
            cited.add(path)
            (root / assessment).write_text(json.dumps({"rows": [{"event_type": "e%d" % index, "cells": {
                "c%d" % index: {"status": "PASS", "evidence": [{"path": path, "unit": "X-%d" % index}]}}}]}))
            (root / path).write_bytes(b"evidence\n")
            rows.append({"assessment": assessment,
                         "json_pointer": "#/rows/0/cells/c%d/evidence/0/unit" % index})
        files, locators = byte_stability_targets(
            rows, lambda relative: json.loads((root / relative).read_text(encoding="utf-8")))
        self.assertEqual(len(locators), len(rows))
        self.assertEqual(sorted(locator["path"] for locator in locators), sorted(cited))
        self.assertEqual(files, sorted({row["assessment"] for row in rows} | cited))
class RealRepoItemCommitTests(unittest.TestCase):
    def sizing_rows(self):
        if SIZING is None:
            self.skipTest("PM_EA_C12_SIZING is not set")
        rows = [json.loads(line) for line in SIZING.read_text(encoding="utf-8").splitlines() if line.strip()]
        return [r for r in rows if r["assessment"].startswith("reports/event-authority-20261116/admission-merge-2/depth/")]
    def test_admission_locators_resolve_to_their_own_commit(self):
        rows = self.sizing_rows()
        self.assertEqual(len(rows), 128)
        self.assertEqual(len({r["assessment"] for r in rows}), 101)
        citations = _DepthCitations(REPO)
        for row in rows:
            doc = json.loads((REPO / row["assessment"]).read_text(encoding="utf-8"))
            locator = pointer_parent(doc, row["json_pointer"])
            self.assertEqual(locator.get("file_sha256"), row.get("supplied_sha256") if "supplied_sha256" in row else locator.get("file_sha256"))
            match = citations.matching_revision(locator["path"], locator, None, None)
            self.assertIsNotNone(match, row["json_pointer"])
            self.assertEqual(match[1], locator.get("commit"), row["json_pointer"])
    def test_real_repo_bytes_unchanged_by_resolution(self):
        rows = self.sizing_rows()
        files, locators = byte_stability_targets(rows, real_repo_doc)
        before = {p: hashlib.sha256((REPO / p).read_bytes()).hexdigest() for p in files}
        status_before = git(REPO, "status", "--porcelain").stdout
        citations = _DepthCitations(REPO)
        for locator in locators:
            citations.matching_revision(locator["path"], locator, None, None)
        self.assertEqual(git(REPO, "status", "--porcelain").stdout, status_before)
        self.assertEqual({p: hashlib.sha256((REPO / p).read_bytes()).hexdigest() for p in files}, before)
if __name__ == "__main__":
    unittest.main(verbosity=2)
