import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = "Plans/Decision_Log.md"
HEADING = "## End of the decisions\n"
END = HEADING + "\nNew decisions go in before this heading.\n"
ENTRY = "### DL-7: Keep the entry closed\n\n```yaml\nplan_unit_id: DL-7\n```\n"
VALID = "# Log\n\n" + ENTRY + "\n" + END
UNUSABLE_LOGS = {
    "no closing heading": ("# Log\n\n" + ENTRY + "\n", "found 0"),
    "two closing headings": (VALID + "\n" + END, "found 2"),
    "a deeper heading only": ("# Log\n\n" + ENTRY + "\n#### Detail\n", "found 0"),
    "no empty line before the heading": ("# Log\n\n" + ENTRY + END, "needs an empty line"),
    "an entry behind the heading": (VALID + "\n" + ENTRY.replace("DL-7", "DL-6"), "DL-6 at line 13 stands behind"),
    "an entry behind the heading, then another heading": (
        VALID + "\n" + ENTRY.replace("DL-7", "DL-6") + "\n## Appendix\n", "DL-6 at line 13 stands behind"),
    "CRLF line ends": (VALID.replace("\n", "\r\n"), "LF only"),
}
FENCED_HEADING_ENTRY = "### DL-7: Fence\n\n```text\n# not a Markdown heading\n```\n"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LAYOUT = load_script("pm-shard-plans")
SECTION = load_script("pm-ea-record-chain").decision_bytes


def sha256(value):
    return hashlib.sha256(value).hexdigest()


class DecisionLogCheckTests(unittest.TestCase):
    def check_document(self, text, name="Decision_Log"):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            module = load_script("pm-shard-plans")
            module.ROOT = root
            (root / "Plans").mkdir()
            (root / f"Plans/{name}.md").write_bytes(text.encode())
            shard_index = f"Plans/_shards/{name.lower()}/00-index.md"
            (root / "Plans/00-plans-index.md").write_text(
                f"| `{name}.md` | [`{shard_index}`]({shard_index}) |\n", encoding="utf-8")
            config = root / "Plans/sharding_config.json"
            config.write_text(json.dumps({"sources": [f"Plans/{name}.md"]}), encoding="utf-8")
            self.assertEqual(module.generate(config, None)["failures"], [])
            return module.check(config, None)

    def test_unusable_logs_are_reported(self):
        for name, (log, message) in UNUSABLE_LOGS.items():
            with self.subTest(name):
                failure, = self.check_document(log)["failures"]
                self.assertEqual((failure["path"], failure["error"]), (LOG, "decision_log_layout"))
                self.assertIn(message, failure["message"])

    def test_an_indented_fence_marker_does_not_hide_an_entry_without_the_heading(self):
        log = ("# Log\n\n" + ENTRY.replace("\n```\n", "\ncanonical_text: |-\n  line\n  ```\n```\n")
               + "\n## Another heading\n\n" + ENTRY.replace("DL-7", "DL-8"))
        self.assertEqual([row["error"] for row in self.check_document(log)["failures"]], ["decision_log_layout"])

    def test_log_with_its_closing_heading_passes(self):
        for log in (VALID, "# Log\n\n" + END):
            self.assertEqual(self.check_document(log)["failures"], [])

    def test_other_documents_may_end_with_a_decision_section(self):
        self.assertEqual(self.check_document("# Plan\n\n" + ENTRY, name="MiscPlan")["failures"], [])


class InsertDecisionTests(unittest.TestCase):
    entry = ENTRY.replace("DL-7", "DL-8")

    def test_entry_lands_in_front_of_the_closing_heading(self):
        self.assertEqual(LAYOUT.insert_decision(VALID, self.entry), "# Log\n\n" + ENTRY + "\n" + self.entry + "\n" + END)

    def test_no_other_stretch_changes(self):
        logs = [VALID]
        for number in ("DL-8", "DL-9", "DL-10"):
            logs.append(LAYOUT.insert_decision(logs[-1], ENTRY.replace("DL-7", number)))
        for number, first in (("DL-7", 0), ("DL-8", 1), ("DL-9", 2)):
            stretches = {SECTION(log.encode(), number) for log in logs[first:]}
            self.assertEqual(stretches, {(ENTRY.replace("DL-7", number) + "\n").encode()})

    def test_unusable_logs_are_refused(self):
        for name, (log, message) in UNUSABLE_LOGS.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                LAYOUT.insert_decision(log, self.entry)

    def test_unusable_entries_are_refused(self):
        cases = {
            "no heading of its own": ("```yaml\nplan_unit_id: DL-8\n```\n", "starts with its"),
            "CRLF line ends": (self.entry.replace("\n", "\r\n"), "LF only"),
            "a used number": (ENTRY, "DL-7 already exists"),
            "a second heading": (self.entry + "\n## More\n", "DL-8 would end early, at its own line '## More'"),
            "a heading line inside a code block": (
                FENCED_HEADING_ENTRY.replace("DL-7", "DL-8"), "at its own line '# not a Markdown heading'"),
        }
        for name, (entry, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                LAYOUT.insert_decision(VALID, entry)

    def test_near_misses_are_accepted(self):
        entry = "### DL-70: Neighbours\n\n#### Detail\n\n```yaml\nplan_unit_id: DL-70\n  # indented\n#tag\n```\n"
        extended = LAYOUT.insert_decision(VALID, entry)
        self.assertEqual(SECTION(extended.encode(), "DL-70"), (entry + "\n").encode())

    def test_an_old_entry_with_a_heading_line_in_a_code_block_stays_usable(self):
        log = "# Log\n\n" + FENCED_HEADING_ENTRY + "\n" + END
        extended = LAYOUT.insert_decision(log, self.entry)
        self.assertEqual(SECTION(extended.encode(), "DL-7"), SECTION(log.encode(), "DL-7"))


class DecisionWriterTests(unittest.TestCase):
    GOAL, EXISTING, NEW = "goal.blocked", "auth.github.authenticated", "goal.completed"
    REGISTRY = "Plans/event_family_registry.json"
    REVISIONS = "reports/event-authority-20261116/admission-merge-2/revisions"
    RECORDS = "reports/event-authority-20260911/admission-records"
    AUDIT = "Plans/.audits/event-authority-2026-08-12"
    INPUTS = (
        "scripts/pm-ea-*.py", "scripts/pm_ea_*.py", "scripts/pm_pnc019_currentness.py",
        "scripts/pm_shared_runs.py", "scripts/pm_tree_reads.py",
        "scripts/pm-shard-plans.py", "Plans/event_family_registry.schema.json",
        "Plans/storage_value_registry.json", "Plans/*event*fixtures.json", "Plans/event_authority_w3e_oracle_plan.json",
        "Plans/panel_event_contracts/*.json", f"{AUDIT}/known37_event_types.json",
        f"{AUDIT}/independent-validator/pm_event_authority_independent_validator.py",
        "tests/fixtures/event_record/legacy_normalization/golden/event_envelope_v1_to_event_record_v2.json",
    )

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name).resolve()
        registry = cls.load(cls.REGISTRY)
        cls.rows = {row["event_type"]: row for row in registry["families"] if row["event_type"] in (cls.GOAL, cls.EXISTING, cls.NEW)}
        registry["families"] = [cls.rows[cls.GOAL], cls.rows[cls.EXISTING]]
        cls.write(cls.REGISTRY, registry, indent=2)
        record = f"{cls.RECORDS}/{cls.EXISTING}.json"
        oracle_plan = cls.load("Plans/event_authority_w3e_oracle_plan.json")
        for path in {
            *(found.relative_to(ROOT).as_posix() for pattern in cls.INPUTS for found in ROOT.glob(pattern)),
            *re.findall(r"Plans/[\w./-]+", json.dumps(cls.rows)),
            *(family["payload_schema"] for family in oracle_plan["families"]),
            record, cls.load(record)["depth_assessment"]["path"],
        }:
            (cls.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, cls.root / path)
        (cls.root / "scripts/pm-implementation-readiness.py").write_text(
            "def event_family_registry_data_failures(*_, **__):\n    return []\n", encoding="utf-8")
        cls.commands = {
            "admission": cls.admission_command(), "registered revision": cls.revision_command(),
            "correction": cls.correction_command(),
        }
        cls.git("init", "-q")
        cls.git("config", "user.name", "Test")
        cls.git("config", "user.email", "test@example.invalid")
        cls.git("add", "-A")
        cls.git("commit", "-q", "-m", "inputs")

    @staticmethod
    def load(path):
        return json.loads((ROOT / path).read_text(encoding="utf-8"))

    @classmethod
    def write(cls, path, value, indent=None):
        raw = (json.dumps(value, indent=indent, ensure_ascii=False) + "\n").encode()
        (cls.root / path).parent.mkdir(parents=True, exist_ok=True)
        (cls.root / path).write_bytes(raw)
        return {"path": path, "sha256": sha256(raw)}

    @classmethod
    def git(cls, *arguments):
        return subprocess.run(["git", "-C", str(cls.root), *arguments], capture_output=True, text=True, check=True).stdout

    @classmethod
    def grade(cls, event):
        cells = cls.load(f"{cls.REVISIONS}/{event}.json")["rows"][0]["cells"]
        evidence = next(row for row in cells["owner_doc"]["evidence"] if row["path"] == "Plans/Goal_Runtime_System.md")
        return {"event_type": event, "cells": {name: {"status": "PASS", "finding": "Test", "evidence": [evidence]} for name in cells}}

    @classmethod
    def revision_command(cls):
        rows = load_script("pm_ea_admission_rows")
        grade = cls.write("inputs/revision-grade.json", {"rows": [cls.grade(cls.GOAL)]})
        row = cls.rows[cls.GOAL]
        manifest = cls.write("inputs/revision.json", {"revisions": [{
            "event_type": cls.GOAL, "registry_row": row, "before_row_sha256": rows.canonical_sha256(row),
            "grade_source": grade, "authority": "DL-7", "reason": "Test."}]})
        return ["pm-ea-registered-revision-writer.py", "--manifest", manifest["path"], "--sha256", manifest["sha256"],
                "--dl-start", "2999", "--revision-date", "2099-01-01"]

    @classmethod
    def correction_command(cls):
        manifest = cls.write("inputs/correction.json", {
            "families": [{"event_type": cls.EXISTING, "findings": [7], "expected_row": cls.rows[cls.EXISTING], "citations": []}],
            "hold": [], "review": "inputs/review.md", "review_sha256": "0" * 64})
        return ["pm-ea-postfix-correct.py", "apply-one", "--manifest", manifest["path"], "--sha256", manifest["sha256"],
                "--event", cls.EXISTING, "--decision", "2999"]

    @classmethod
    def admission_command(cls):
        writer = load_script("pm-ea-admission-writer")
        for path in writer.SELF_GRADES.values():
            cls.write(path, {"rows": []})
        cls.write(writer.RECOUNT_LIST, [])
        cls.write(writer.POST_AUGUST_RECEIPT, {})
        source = cls.write("inputs/admission-grade.json", {"rows": [cls.grade(cls.NEW)]})
        manifest = cls.write("inputs/admission.json", {"base": "test", "families": [{
            "event_type": cls.NEW, "status": "ready", "kind": "recount", "lane": "TEST", "registry_row": cls.rows[cls.NEW],
            "grade": source, "readiness": source}]})
        return ["pm-ea-admission-writer.py", "apply", "--manifest", manifest["path"], "--dl-ids", "DL-2999",
                "--revision-date", "2099-01-01", "--recorded-at", "2099-01-01T00:00:00Z", "--branch", "test", "--allow-new-base"]

    def run_writer(self, name, log):
        self.git("reset", "-q", "--hard")
        self.git("clean", "-fdq")
        (self.root / LOG).write_bytes(log.encode())
        self.git("add", "--", LOG)
        self.git("commit", "-q", "--allow-empty", "-m", "log")
        script, *arguments = self.commands[name]
        return subprocess.run([sys.executable, "-B", f"scripts/{script}", *arguments], cwd=self.root,
                              capture_output=True, text=True)

    def test_each_writer_puts_its_decision_in_front_of_the_closing_heading(self):
        for name in self.commands:
            with self.subTest(name):
                result = self.run_writer(name, VALID)
                written = (self.root / LOG).read_bytes()
                self.assertIn(b"### DL-2999: Event Authority", written, result.stderr[-2000:])
                self.assertIsNone(LAYOUT.decision_log_failure(written.decode()))
                self.assertEqual(SECTION(written, "DL-7"), SECTION(VALID.encode(), "DL-7"))

    def test_each_writer_refuses_before_it_writes(self):
        used = ENTRY.replace("DL-7", "DL-2999")
        logs = {**UNUSABLE_LOGS, "a used number": ("# Log\n\n" + used + "\n" + END, "DL-2999 already exists")}
        for name in self.commands:
            for case, (log, message) in logs.items():
                with self.subTest(name, log=case):
                    result = self.run_writer(name, log)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(self.git("status", "--porcelain"), "")
                    self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
