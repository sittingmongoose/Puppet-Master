"""Readiness input custody regressions; run with unittest discovery on this file under scripts/.

Use the existing landing suite's real-Git fixture and aggregate report stubs. No production audit
inputs are read, no repository baseline is recorded, and all fixture files are temporary.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = load_file("landing_readiness_test_fixtures", ROOT / "tests/test_pm_landing_check.py")
C = load_file("landing_readiness_currentness", ROOT / "scripts/pm_pnc019_currentness.py")


class LandingWithACertificate(F.LandingRun):
    RECORDED = "2026-12-01T00:00:00.000000Z"

    def setUp(self):
        super().setUp()
        self.audit_scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.audit_scratch.cleanup)
        self.source = Path(self.audit_scratch.name) / "audit"
        self.make_audit(self.source)
        self.module.SHARED_READINESS_AUDIT_ROOT = self.source
        self.stub(gates={self.RG_READINESS: []}, audit={self.AG_READINESS: []})

    def make_audit(self, source):
        source.mkdir(parents=True)
        for name in self.module.READINESS_AUDIT_DIRECT_INPUTS:
            path = source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}\n")
        self.artifact = "EVENT_OCCURRENCES.jsonl"
        (source / self.artifact).write_text("original audit bytes\n")
        (source / "VALIDATOR_RECEIPT.json").write_text(json.dumps({
            "artifact_hashes": {f"{self.module.READINESS_AUDIT_REL}/{self.artifact}": "a" * 64},
        }))

    def certify(self, *paths, certificate=None):
        rows = [{"path": path, "sha256": hashlib.sha256((self.repo / path).read_bytes()).hexdigest()} for path in paths]
        ((certificate or self.source) / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(
            json.dumps({"generated_at_utc": self.RECORDED, "sources": rows}))


class ReadinessInputs(LandingWithACertificate):
    @property
    def local(self):
        return self.repo / self.module.READINESS_AUDIT_REL

    def baseline(self):
        return json.loads((self.repo / "baseline.json").read_text())

    def assert_refused_before_checks(self, message):
        self.timeouts.clear()
        before = (self.repo / "baseline.json").read_bytes()
        code, out = self.compare()
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn(message, self.stderr)
        self.assertEqual(self.timeouts, [])
        self.assertEqual((self.repo / "baseline.json").read_bytes(), before)
        self.assertFalse(self.local.is_symlink())

    def test_direct_dependency_list_matches_the_readiness_validator(self):
        self.assertEqual(self.module.READINESS_AUDIT_REL, C.EVENT_AUTHORITY_AUDIT_ROOT)
        expected = {C.EVENT_AUTHORITY_RECEIPT_REL_PATH, C.EVENT_AUTHORITY_STATUS_REL_PATH,
                    C.EVENT_AUTHORITY_GROUP_MANIFEST_REL_PATH, C.EVENT_AUTHORITY_QUARANTINE_LEDGER_REL_PATH,
                    C.EVENT_AUTHORITY_SOURCE_INVENTORY_REL_PATH}
        self.assertEqual({f"{self.module.READINESS_AUDIT_REL}/{p}"
                          for p in self.module.READINESS_AUDIT_DIRECT_INPUTS}, expected)

    def test_recorder_binds_direct_and_receipt_linked_actual_bytes_and_cleans_up(self):
        before = {p.relative_to(self.source): p.read_bytes() for p in self.source.rglob("*") if p.is_file()}
        self.record()
        binding = self.baseline()["readiness_audit_inputs"]
        self.assertEqual(binding["schema_id"], self.module.READINESS_AUDIT_INPUTS_SCHEMA_ID)
        self.assertEqual(binding["files"], {
            f"{self.module.READINESS_AUDIT_REL}/{p.as_posix()}": hashlib.sha256(data).hexdigest()
            for p, data in before.items()})
        self.assertFalse(self.local.exists())
        self.assertFalse(self.local.is_symlink())
        self.assertEqual({p.relative_to(self.source): p.read_bytes()
                          for p in self.source.rglob("*") if p.is_file()}, before)
        code, out = self.compare("--json")
        self.assertEqual(code, 0, out + self.stderr)
        self.assertEqual(json.loads(out)["readiness_audit_inputs"], binding)

    def test_equal_bytes_at_a_different_source_location_compare_normally(self):
        self.record()
        other = Path(self.audit_scratch.name) / "elsewhere"
        shutil.copytree(self.source, other)
        code, out = self.compare("--readiness-audit-root", str(other))
        self.assertEqual(code, 0, out + self.stderr)
        self.assertIn(str(other), out)
        self.assertFalse(self.local.exists())

    def test_same_size_same_mtime_artifact_edit_is_not_excused_by_equal_failure_counts(self):
        self.record()
        path = self.source / self.artifact
        stamp = path.stat()
        old = path.read_bytes()
        path.write_bytes(b"x" * len(old))
        os.utime(path, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        self.assert_refused_before_checks(self.artifact)

    def test_missing_input_is_different_from_present_input(self):
        self.record()
        (self.source / "CURRENT_EVENT_SOURCE_INVENTORY.json").unlink()
        self.assert_refused_before_checks("CURRENT_EVENT_SOURCE_INVENTORY.json")

    def test_receipt_dependency_set_change_is_not_excused(self):
        self.record()
        path = self.source / "VALIDATOR_RECEIPT.json"
        receipt = json.loads(path.read_text())
        receipt["artifact_hashes"][f"{self.module.READINESS_AUDIT_REL}/new-artifact.json"] = "b" * 64
        path.write_text(json.dumps(receipt))
        self.assert_refused_before_checks("new-artifact.json")

    def test_malformed_receipt_bytes_are_still_bound(self):
        (self.source / "VALIDATOR_RECEIPT.json").write_text("invalid json\n")
        self.record()
        binding = self.baseline()["readiness_audit_inputs"]
        self.assertEqual(len(binding["files"]), 5)
        (self.source / "VALIDATOR_RECEIPT.json").write_text("other invalid json\n")
        self.assert_refused_before_checks("VALIDATOR_RECEIPT.json")

    def test_unrelated_ignored_audit_files_do_not_change_the_binding(self):
        self.record()
        (self.source / "unconsumed.log").write_text("unrelated audit output\n")
        code, out = self.compare()
        self.assertEqual(code, 0, out + self.stderr)

    def test_canonical_source_edits_remain_validator_findings(self):
        self.record()
        self.touch("Plans/Base.md")
        self.stub(gates={self.RG_READINESS: [F.drift("Plans/Base.md")]},
                  audit={self.AG_READINESS: [F.drift("Plans/Base.md")]})
        code, out = self.compare()
        self.assertEqual(code, 1, out + self.stderr)
        self.assertIn("event_authority_currentness_source_drift", out)

    def test_a_real_new_failure_with_identical_inputs_still_blocks(self):
        self.record()
        self.touch("Plans/Touched.md")
        failure = {"path": "Plans/Touched.md", "error": "event_authority_currentness_source_missing"}
        self.stub(gates={self.RG_READINESS: [failure]}, audit={self.AG_READINESS: [failure]})
        code, out = self.compare()
        self.assertEqual(code, 2, out + self.stderr)
        self.assertIn("the baseline does not excuse", out)

    def test_old_or_invalid_binding_refuses_comparison_without_rewriting_baseline(self):
        self.record()
        baseline = self.baseline()
        for value in [None, {"schema_id": "other", "files": {}},
                      {"schema_id": self.module.READINESS_AUDIT_INPUTS_SCHEMA_ID, "files": {}}]:
            with self.subTest(value=value):
                candidate = dict(baseline)
                if value is None:
                    candidate.pop("readiness_audit_inputs")
                else:
                    candidate["readiness_audit_inputs"] = value
                (self.repo / "baseline.json").write_text(json.dumps(candidate))
                self.assert_refused_before_checks("readiness audit inputs")

    def test_changes_during_each_aggregate_stop_and_leave_the_baseline_untouched(self):
        self.record()
        baseline = (self.repo / "baseline.json").read_bytes()
        path = self.source / self.artifact
        original = path.read_bytes()
        inner = self.module.run_check
        for check in self.module.CHECKS:
            with self.subTest(check=check):
                path.write_bytes(original)
                def changing(name, *args):
                    result = inner(name, *args)
                    if name == check:
                        path.write_text("changed during validation\n")
                    return result
                self.module.run_check = changing
                code, out = self.compare()
                self.assertEqual(code, 3, out + self.stderr)
                self.assertIn(f"changed during {check}", self.stderr)
                self.assertEqual((self.repo / "baseline.json").read_bytes(), baseline)
                self.assertFalse(self.local.is_symlink())

    def test_changed_inputs_refuse_recording_and_preserve_an_existing_baseline(self):
        self.record()
        baseline = (self.repo / "baseline.json").read_bytes()
        inner = self.module.run_check
        def changing(*args):
            result = inner(*args)
            (self.source / self.artifact).write_text("changed while recording\n")
            return result
        self.module.run_check = changing
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3, out + self.stderr)
        self.assertEqual((self.repo / "baseline.json").read_bytes(), baseline)
        self.assertFalse(self.local.is_symlink())

    def test_changes_during_exports_stop_before_classifying_failures(self):
        self.record()
        def changing(*args, **kwargs):
            (self.source / self.artifact).write_text("changed during export\n")
            return {}, []
        self.module.key_from_exports = changing
        code, out = self.compare()
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("changed during the exports", self.stderr)
        self.assertFalse(self.local.is_symlink())

    def test_existing_local_inputs_are_never_replaced_and_can_be_explicitly_selected(self):
        self.record()
        self.local.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(self.source, self.local)
        self.assert_refused_before_checks("already exists")
        code, out = self.compare("--readiness-audit-root", str(self.local))
        self.assertEqual(code, 0, out + self.stderr)
        self.assertTrue(self.local.is_dir())
        self.assertFalse(self.local.is_symlink())

    def test_a_failed_check_removes_only_its_temporary_link(self):
        self.record()
        self.module.run_check = mock.Mock(side_effect=RuntimeError("validator failed"))
        code, out = self.compare()
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("validator failed", self.stderr)
        self.assertFalse(self.local.is_symlink())
        self.assertTrue(self.source.is_dir())

    def test_failed_link_creation_removes_its_empty_temporary_parent(self):
        with mock.patch.object(Path, "symlink_to", side_effect=PermissionError("link denied")):
            code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("link denied", self.stderr)
        self.assertFalse(self.local.parent.exists())
        self.assertFalse((self.repo / "baseline.json").exists())
        self.assertTrue(self.source.is_dir())

    def test_an_explicit_missing_source_is_refused(self):
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json",
                                  "--readiness-audit-root", str(self.source / "absent"))
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("readiness audit source is not a directory", self.stderr)
        self.assertFalse((self.repo / "baseline.json").exists())
        self.assertFalse(self.local.is_symlink())

    def test_an_unreadable_input_is_not_recorded_as_missing(self):
        path = self.source / "VALIDATOR_RECEIPT.json"
        path.unlink()
        path.mkdir()
        code, out = self.run_main("--record-baseline", "--baseline", "baseline.json")
        self.assertEqual(code, 3, out + self.stderr)
        self.assertIn("cannot identify readiness audit input", self.stderr)
        self.assertFalse((self.repo / "baseline.json").exists())
        self.assertFalse(self.local.is_symlink())

    def test_missing_audit_state_is_explicit_and_later_presence_is_rejected(self):
        self.module.SHARED_READINESS_AUDIT_ROOT = Path(self.audit_scratch.name) / "absent"
        self.record()
        self.assertEqual(set(self.baseline()["readiness_audit_inputs"]["files"].values()), {None})
        self.module.SHARED_READINESS_AUDIT_ROOT = self.source
        self.assert_refused_before_checks("differ from the baseline")


class LapsedCertificate(LandingWithACertificate):
    def commit_at(self, when, path, text):
        (self.repo / path).write_text(text)
        self.git("add", path)
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}):
            self.git("commit", "-qm", path)
        return self.git("rev-parse", "HEAD").strip()

    def debt(self):
        now = self.module.datetime(2026, 12, 11, tzinfo=self.module.timezone.utc)
        return self.module.lapse(self.repo, self.source, now)

    def test_a_certificate_that_matches_all_its_sources_is_no_debt(self):
        self.certify("Plans/Base.md")
        self.assertIsNone(self.debt())
        self.record()
        code, out = self.compare("--json")
        self.assertEqual((code, json.loads(out)["lapsed_certificate"]), (0, None))

    def test_the_debt_names_each_changed_source_with_the_commit_that_changed_it_and_its_age(self):
        self.commit_at("2026-11-20T00:00:00Z", "Plans/Second.md", "second")
        self.certify("Plans/Base.md", "Plans/Second.md")
        second = self.commit_at("2026-12-09T00:00:00Z", "Plans/Second.md", "changed later")
        base = self.commit_at("2026-12-06T08:00:00Z", "Plans/Base.md", "changed first")
        self.commit_at("2026-12-10T00:00:00Z", "Plans/Base.md", "changed again")
        debt = self.debt()
        self.assertEqual([(row["path"], row["commit"]) for row in debt["documents"]],
                         [("Plans/Base.md", base), ("Plans/Second.md", second)])
        self.assertEqual((debt["recorded_at"], debt["commit"], debt["since"], debt["age_days"]),
                         (self.RECORDED, base, "2026-12-06T08:00:00+00:00", 4.67))

    def test_a_change_that_came_with_a_merge_is_the_merges(self):
        self.certify("Plans/Base.md")
        line = self.git("branch", "--show-current").strip()
        self.git("checkout", "-qb", "side")
        self.commit_at("2026-12-03T00:00:00Z", "Plans/Base.md", "written on a branch")
        self.git("checkout", "-q", line)
        self.commit_at("2026-12-04T00:00:00Z", "Plans/Second.md", "second")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-12-07T00:00:00Z"}):
            self.git("merge", "-q", "--no-ff", "-m", "merged", "side")
        self.assertEqual((self.debt()["commit"], self.debt()["age_days"]), (self.git("rev-parse", "HEAD").strip(), 4.0))

    def test_an_inventory_nobody_can_read_gives_no_debt(self):
        for text in ("{", "[]", "{}", '{"sources": [{}]}', '{"sources": [], "generated_at_utc": "yesterday"}'):
            with self.subTest(text=text):
                (self.source / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(text)
                self.assertIsNone(self.debt())
        (self.source / "CURRENT_EVENT_SOURCE_INVENTORY.json").unlink()
        self.assertIsNone(self.debt())

    def test_the_message_names_five_changed_sources_and_counts_the_rest(self):
        for count, named in ((5, "5 of its sources changed: a, b, c, d, e. Its renewal"),
                             (6, "6 of its sources changed: a, b, c, d, e and 1 more. Its renewal"),
                             (7, "7 of its sources changed: a, b, c, d, e and 2 more. Its renewal")):
            with self.subTest(count=count):
                self.assertIn(named, self.module.describe_lapse({
                    "recorded_at": self.RECORDED, "since": self.RECORDED, "commit": None, "age_days": 1.0,
                    "documents": [{"path": path} for path in "abcdefg"[:count]]}))
        self.assertIn(", first by commit 0123456789ab: 1 of", self.module.describe_lapse({
            "recorded_at": self.RECORDED, "since": self.RECORDED, "commit": "0123456789abcdef" * 2 + "01234567", "age_days": 1.0,
            "documents": [{"path": "a"}]}))

    def test_a_change_committed_before_the_certificate_was_recorded_counts_from_the_recording(self):
        self.certify("Plans/Base.md")
        commit = self.commit_at("2026-11-02T00:00:00Z", "Plans/Base.md", "written long ago, landed now")
        self.assertEqual((self.debt()["commit"], self.debt()["age_days"]), (commit, 10.0))

    def test_a_deleted_source_is_a_debt_too(self):
        self.certify("Plans/Base.md")
        self.git("rm", "-q", "Plans/Base.md")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-12-08T00:00:00Z"}):
            self.git("commit", "-qm", "deleted")
        self.assertEqual((self.debt()["commit"], self.debt()["age_days"]),
                         (self.git("rev-parse", "HEAD").strip(), 3.0))

    def test_a_source_that_became_a_folder_is_a_debt_too(self):
        self.certify("Plans/Base.md")
        (self.repo / "Plans/Base.md").unlink()
        (self.repo / "Plans/Base.md").mkdir()
        self.assertEqual([row["path"] for row in self.debt()["documents"]], ["Plans/Base.md"])

    def test_a_source_whose_recorded_text_no_commit_holds_counts_from_the_recording(self):
        self.certify("Plans/Base.md")
        inventory = json.loads((self.source / "CURRENT_EVENT_SOURCE_INVENTORY.json").read_text())
        inventory["sources"][0]["sha256"] = "0" * 64
        (self.source / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(json.dumps(inventory))
        debt = self.debt()
        self.assertEqual((debt["commit"], debt["age_days"], debt["documents"]),
                         (None, 10.0, [{"path": "Plans/Base.md", "commit": None, "committed": None}]))
        self.assertNotIn("first by commit", self.module.describe_lapse(debt))

    def test_the_landing_that_lets_it_lapse_and_every_later_check_show_the_debt(self):
        self.certify("Plans/Base.md")
        self.record()
        self.touch("Plans/Base.md")
        old_checksum = [F.frozen_pin("Plans/Base.md")]
        self.stub(gates={self.RG_READINESS: old_checksum}, audit={self.AG_READINESS: old_checksum})
        code, out = self.compare("--json")
        self.assertEqual((code, [row["path"] for row in json.loads(out)["lapsed_certificate"]["documents"]]),
                         (1, ["Plans/Base.md"]), out)
        (self.repo / "baseline.json").unlink()
        self.record()
        self.base = self.git("rev-parse", "HEAD").strip()
        self.touch("Plans/Other.md")
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"OPEN DEBT: the event certificate recorded 2026-12-01T00:00:00.000000Z has lapsed for "
                              r"[\d.]+ days, since \S+, first by commit [0-9a-f]{12}: 1 of its sources changed: "
                              r"Plans/Base.md. Its renewal is the next work of its lane")


class RenewedCertificate(LandingWithACertificate):
    def setUp(self):
        super().setUp()
        self.new = Path(self.audit_scratch.name) / "renewed"
        shutil.copytree(self.source, self.new)
        (self.new / self.artifact).write_text("renewed audit bytes\n")

    def readiness(self, installed, renewed):
        self.stub(gates={self.RG_READINESS: installed}, audit={self.AG_READINESS: installed})
        with_installed = self.module.run_check
        self.stub(gates={self.RG_READINESS: renewed}, audit={self.AG_READINESS: renewed})
        with_renewed = self.module.run_check

        def run_check(name, root, run_dir, timeout, jobs=1, env=None, supports_jobs=True):
            read = Path(env[self.module.SNAPSHOT_ENV], self.artifact).read_text()
            chosen = with_renewed if read.startswith("renewed") else with_installed
            return chosen(name, root, run_dir, timeout, jobs, env, supports_jobs)

        self.module.run_check = run_check

    def judged(self, *argv):
        code, out = self.compare("--json", *argv)
        return code, json.loads(out)

    def landing_with(self, installed, renewed):
        self.readiness([], [])
        self.record()
        self.touch("Plans/LEDGER.jsonl")
        self.readiness(installed, renewed)
        return self.judged("--renewed-certificate", str(self.new))

    def test_rows_that_are_gone_with_the_renewed_certificate_do_not_stop_the_landing(self):
        old_ledger = [F.frozen_pin("Plans/LEDGER.jsonl")]
        code, report = self.landing_with(installed=old_ledger, renewed=[])
        self.assertEqual((code, report["blocking"], report["new"]), (0, 0, []))
        self.assertEqual(report["renewed_certificate"],
                         {"folder": str(self.new), "files": self.module.readiness_edition_hashes(self.new)})
        self.assertEqual(self.module._load_pm_land().certificate_files(self.new), report["renewed_certificate"]["files"])
        self.assertEqual(self.judged()[0], 2)
        self.assertIsNone(self.judged()[1]["renewed_certificate"])

    def test_the_report_names_the_folder_of_a_renewed_certificate_in_full_and_a_file_is_none(self):
        self.landing_with(installed=[], renewed=[])
        nearby = os.path.relpath(self.new)
        self.assertEqual(self.judged("--renewed-certificate", nearby)[1]["renewed_certificate"]["folder"], str(self.new))
        code, _out = self.compare("--renewed-certificate", str(self.new / self.artifact))
        self.assertEqual(code, 3)
        self.assertIn("the renewed certificate is not a folder", self.stderr)

    def test_every_row_about_the_renewed_certificate_stops_the_landing_whatever_would_excuse_the_installed_one(self):
        self.certify("Plans/Base.md")
        for row in (F.frozen_pin("Plans/LEDGER.jsonl"), F.drift("Plans/LEDGER.jsonl"), F.drift("Plans/Base.md"),
                    {"error": "event_authority_closure_evidence_unavailable", "detail": "not there"}):
            with self.subTest(row=row):
                code, report = self.landing_with(installed=[], renewed=[row])
                self.assertEqual((code, report["blocking"]), (2, 2), report["on_branch"])
                named = "Plans/LEDGER.jsonl" if "Plans/LEDGER.jsonl" in row.values() else self.module.READINESS_AUDIT_REL
                self.assertEqual([item["branch_paths"] for item in report["on_branch"]], [[named]] * 2)
                (self.repo / "baseline.json").unlink()

    def test_a_row_the_baseline_holds_of_the_installed_certificate_stops_the_landing_with_the_renewed_one(self):
        row = [F.drift("Plans/Base.md")]
        self.readiness(row, row)
        self.record()
        self.touch("Plans/LEDGER.jsonl")
        self.assertEqual(self.judged()[0], 0)
        self.assertEqual(self.judged("--renewed-certificate", str(self.new))[0], 2)

    def test_a_new_readiness_row_that_names_no_file_of_the_branch_stops_a_landing_with_a_renewed_certificate(self):
        row = [{"error": "pnc019_denominator_open", "path": "Plans/Base.md"}]
        self.assertEqual(self.landing_with(installed=row, renewed=row)[0], 2)
        self.assertEqual(self.judged()[0], 1)

    def test_only_a_name_of_the_certificates_own_kind_is_about_the_certificate_when_the_row_is_old(self):
        for error, about in (("event_authority_closure_input_drift", True), ("no_event_authority_row", False)):
            item = {"check": "run-gates", "subcheck": self.RG_READINESS, "error": error, "stale": False}
            with self.subTest(error=error):
                self.assertIs(self.module.says_the_certificate_is_wrong(item, False), about)

    def test_old_and_stale_readiness_rows_that_are_not_about_the_certificate_are_judged_as_usual(self):
        old = {"error": "pnc019_denominator_open", "path": "Plans/Base.md"}
        self.readiness([old], [old])
        self.record()
        self.touch("Plans/LEDGER.jsonl")
        stale = {"error": "pnc019_source_hash_stale", "path": "Plans/LEDGER.jsonl"}
        self.readiness([old], [old, stale])
        self.assertEqual(self.judged("--renewed-certificate", str(self.new))[0], 1)

    def test_a_new_row_of_another_check_says_nothing_about_the_renewed_certificate(self):
        self.record()
        self.touch("Plans/LEDGER.jsonl")
        self.stub(gates={self.RG_READINESS: [], "lint_path_refs": [
            {"error": "wrong_owner", "path": "Plans/Base.md"}, {"error": "event_authority_word_missing", "path": "Plans/Base.md"}]},
                  audit={self.AG_READINESS: []})
        code, report = self.judged("--renewed-certificate", str(self.new))
        self.assertEqual((code, len(report["new"]), report["blocking_rows"]), (1, 2, []))

    def test_a_renewed_certificate_that_is_current_pays_the_debt_of_the_installed_one(self):
        self.certify("Plans/Base.md")
        self.record()
        self.touch("Plans/Base.md")
        self.assertEqual([row["path"] for row in self.judged()[1]["lapsed_certificate"]["documents"]], ["Plans/Base.md"])
        self.certify("Plans/Base.md", certificate=self.new)
        self.assertIsNone(self.judged("--renewed-certificate", str(self.new))[1]["lapsed_certificate"])
        self.module.target_readiness_snapshot_support = lambda root: False
        self.assertIsNotNone(self.judged()[1]["lapsed_certificate"])

    def test_a_certificate_that_changes_while_it_is_copied_ends_without_a_result(self):
        self.record()
        copy, inputs = self.module.copy_readiness_edition, self.module.readiness_audit_inputs

        def torn(live, snapshot):
            copy(live, snapshot)
            (snapshot / self.artifact).chmod(0o600)
            (snapshot / self.artifact).write_text("torn\n")

        def changed(live, snapshot):
            (live / self.artifact).write_text("changed\n")
            copy(live, snapshot)

        for name, copied, argv in (("torn", torn, ()), ("torn", torn, ("--renewed-certificate", str(self.new))), ("changed", changed, ())):
            with self.subTest(name=name, argv=argv), mock.patch.object(self.module, "copy_readiness_edition", copied):
                self.assertEqual(self.compare(*argv)[0], 3)
                self.assertIn("edition changed while taking its snapshot", self.stderr)
        (self.source / self.artifact).write_text("original audit bytes\n")
        with mock.patch.object(self.module, "readiness_audit_inputs", lambda root, snapshot=None: {
                **inputs(root, snapshot), **({"files": {}} if snapshot else {})}):
            self.assertEqual(self.compare()[0], 3)
        self.assertIn("changed while taking the snapshot", self.stderr)

    def test_the_baseline_still_has_to_be_of_the_installed_certificate(self):
        self.record()
        (self.source / self.artifact).write_text("another certificate was installed\n")
        code, out = self.compare("--renewed-certificate", str(self.new))
        self.assertEqual(code, 3, out)
        self.assertIn("differ from the baseline", self.stderr)

    def test_a_readiness_check_without_all_its_rows_proves_nothing(self):
        self.record()
        for rows in (([{"error": "a_row"}], 900), [{"error": "subcheck_timeout"}]):
            with self.subTest(rows=rows):
                self.stub(gates={self.RG_READINESS: rows}, audit={self.AG_READINESS: rows})
                code, out = self.compare("--renewed-certificate", str(self.new))
                self.assertEqual(code, 3, out)
                self.assertIn("nothing is proven about the renewed certificate", self.stderr)

    def test_a_folder_that_is_not_there_and_a_tree_that_cannot_take_one_end_without_a_result(self):
        self.record()
        self.assertEqual(self.compare("--renewed-certificate", str(self.new / "missing"))[0], 3)
        self.module.target_readiness_snapshot_support = lambda root: False
        code, _out = self.compare("--renewed-certificate", str(self.new))
        self.assertEqual(code, 3)
        self.assertIn("cannot be given a renewed certificate", self.stderr)

    def test_a_baseline_is_never_recorded_with_a_renewed_certificate(self):
        with self.assertRaises(SystemExit):
            self.run_main("--record-baseline", "--baseline", "baseline.json", "--renewed-certificate", str(self.new))

    def test_the_text_report_names_the_renewed_certificate(self):
        self.record()
        code, out = self.compare("--renewed-certificate", str(self.new))
        self.assertEqual(code, 0, out)
        self.assertIn(f"judged with the renewed event certificate in {self.new}", out)


if __name__ == "__main__":
    unittest.main()
