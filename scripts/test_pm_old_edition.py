import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import pm_event_authority_closure_fixture as fixture
import pm_event_evidence_adapter as adapter
import pm_pnc019_currentness as currentness
import pm_readiness_audit as audit

ASKS = {
    "pm-browser-event-admission.py": "    ask_first(ROOT)\n",
    "pm-event-authority-currentness.py": "pm_event_evidence_adapter",
    "pm-github-project-integration.py": "    ask_first(ROOT)\n",
    "pm-implementation-readiness.py": "        ask_first(ROOT)\n",
    "pm-landing-check.py": "other_edition(root, source)",
    "pm-plan-index.py": "        ask_first(ROOT)\n",
    "pm-plans-verify.py": "        ask_first(ROOT)\n",
    "pm-runtime-packet-source-refs.py": "    ask_first(ROOT)\n",
    "pm-testing-session-event-admission.py": "    ask_first(ROOT)\n",
    "pm_coordination_events.py": "    ask_first(ROOT)\n",
    "pm_event_evidence_adapter.py": "other_edition(root,output)",
    "pm_pnc019_currentness.py": "audit_input(root",
    "pm_readiness_audit.py": "def other_edition(",
}
STOPS_AT_THE_ROWS = {
    "pm-pnc019-certification-harness.py": "pnc019_event_authority_clearance_failures(ROOT",
}
READS_NO_INSTALLED_EDITION = {
    "pm-event-token-dispositions.py": "'--edition', type=Path, required=True",
    "pm-land.py": "def copy_inputs(",
}


def program(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").removesuffix(".py"), SCRIPTS / name)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class OldEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kept = tempfile.TemporaryDirectory(prefix="edition-")
        fixture.build(Path(cls.kept.name) / "tree", currentness, closed=True)

    @classmethod
    def tearDownClass(cls):
        cls.kept.cleanup()

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="edition-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "tree"
        shutil.copytree(Path(self.kept.name) / "tree", self.root)
        self.edition = self.root / audit.AUDIT_REL
        self.receipt = self.edition / audit.EDITION_RECEIPT
        self.certificate = self.root / audit.CERTIFICATE_REL
        self.certify()

    def certify(self):
        self.certificate.parent.mkdir(parents=True, exist_ok=True)
        named = {f"{audit.AUDIT_REL}/{audit.EDITION_RECEIPT}": hashlib.sha256(self.receipt.read_bytes()).hexdigest()}
        self.certificate.write_text(json.dumps({"source_hashes": named}))

    def plant_an_old_one(self):
        self.receipt.write_bytes(self.receipt.read_bytes() + b"\n")

    def rows(self):
        return currentness.rederived_event_authority_audit_failures(self.root)

    def test_the_right_edition_passes_everywhere(self):
        self.assertIsNone(audit.other_edition(self.root))
        self.assertEqual(self.rows(), [])
        self.assertEqual(currentness.event_authority_checkpoint(self.root).denominator_status, "CLOSED")

    def test_an_old_one_is_told_with_both_checksums_and_nothing_is_counted(self):
        named = hashlib.sha256(self.receipt.read_bytes()).hexdigest()
        self.plant_an_old_one()
        held = hashlib.sha256(self.receipt.read_bytes()).hexdigest()
        row, = self.rows()
        self.assertEqual(row["error"], "event_authority_currentness_audit_unavailable")
        for words in ("holds another certificate edition than this tree", held[:8], named[:8], "pm-land.py copy-inputs"):
            self.assertIn(words, row["detail"])
        self.assertNotEqual(currentness.event_authority_checkpoint(self.root).denominator_status, "CLOSED")

    def test_each_file_of_the_edition_counts(self):
        files = [path for path in json.loads(self.receipt.read_text())["artifact_hashes"] if path.startswith(audit.AUDIT_REL)]
        self.assertGreater(len(files), 5)
        for path in files:
            for spoil in (lambda file: file.write_bytes(file.read_bytes() + b" "), Path.unlink):
                with self.subTest(path):
                    file = self.root / path
                    kept = file.read_bytes()
                    spoil(file)
                    self.assertIn(f"1 of its files changed, are missing or do not belong to it, first {path.removeprefix(audit.AUDIT_REL + '/')}", audit.other_edition(self.root))
                    self.assertEqual(len(self.rows()), 1)
                    file.write_bytes(kept)
                    self.assertIsNone(audit.other_edition(self.root))

    def test_a_change_that_keeps_size_and_time_is_seen(self):
        file = self.edition / "README.md"
        self.assertIsNone(audit.other_edition(self.root))
        seen, text = file.stat(), file.read_bytes()
        file.write_bytes(bytes([text[0] ^ 1]) + text[1:])
        os.utime(file, ns=(seen.st_atime_ns, seen.st_mtime_ns))
        self.assertIn("first README.md", audit.other_edition(self.root) or "")

    def test_a_certificate_that_names_no_edition_is_left_to_its_own_check(self):
        name = f"{audit.AUDIT_REL}/{audit.EDITION_RECEIPT}"
        named = [json.dumps({"source_hashes": {name: value}}) for value in (None, "", 123, "not-a-sha")]
        for text in ("{", "[]", "{}", '{"source_hashes": []}', '{"source_hashes": {}}', *named):
            with self.subTest(text):
                self.certificate.write_text(text)
                self.assertIsNone(audit.other_edition(self.root))
        told = currentness.pnc019_source_hash_failures(self.root, {})
        self.assertIn(("pnc019_source_hash_stale", name, None), [(row["error"], row["source_path"], row.get("actual")) for row in told])
        self.certificate.unlink()
        self.assertIsNone(audit.other_edition(self.root))

    def test_a_missing_edition_keeps_its_own_message(self):
        shutil.rmtree(self.edition)
        self.assertIsNone(audit.other_edition(self.root))
        row, = self.rows()
        self.assertIn("No such file", row["detail"])

    def test_a_folder_without_a_receipt_that_can_be_read_is_no_edition(self):
        text = self.receipt.read_bytes()

        def folder():
            self.receipt.unlink()
            self.receipt.mkdir()

        def link_to_nothing():
            self.receipt.unlink()
            self.receipt.symlink_to("nowhere")
        for spoil, repair in ((self.receipt.unlink, lambda: None), (folder, self.receipt.rmdir), (link_to_nothing, self.receipt.unlink), (lambda: self.receipt.chmod(0), lambda: self.receipt.chmod(0o600))):
            spoil()
            self.assertIn("holds another certificate edition than this tree", audit.other_edition(self.root) or "")
            row, = self.rows()
            self.assertIn("holds another certificate edition than this tree", row["detail"])
            repair()
            self.receipt.write_bytes(text)
            self.assertIsNone(audit.other_edition(self.root))

    def test_a_file_that_does_not_belong_to_the_edition_counts_too(self):
        (self.edition / "adjudication/empty").mkdir()
        self.assertIsNone(audit.other_edition(self.root))
        for name, put in (("extra.md", lambda path: path.write_text("Charlotte\n")), ("adjudication/link", lambda path: path.symlink_to(self.root))):
            with self.subTest(name):
                put(self.edition / name)
                self.assertIn(f"first {name}", audit.other_edition(self.root) or "")
                (self.edition / name).unlink()

    def test_a_link_is_read_like_the_folder_behind_it_and_one_to_nothing_is_no_missing_folder(self):
        away = self.root.parent / "away"
        self.edition.rename(away)
        self.edition.symlink_to(away)
        self.assertIsNone(audit.other_edition(self.root))
        (away / "README.md").write_text("another\n")
        self.assertIn("first README.md", audit.other_edition(self.root) or "")
        shutil.rmtree(away)
        self.assertIn("is missing", audit.other_edition(self.root) or "")

    def test_an_empty_name_or_a_folder_without_a_receipt_hands_nothing_in(self):
        self.plant_an_old_one()
        empty = self.root.parent / "empty"
        empty.mkdir()
        for named, said in (("", "holds another certificate edition"), (str(empty), "holds no VALIDATOR_RECEIPT.json")):
            with self.subTest(named), mock.patch.dict(os.environ, {audit.SNAPSHOT_ENV: named, audit.SNAPSHOT_REPO_ENV: str(self.root)}):
                with self.assertRaisesRegex(audit.OtherEdition, said):
                    audit.ask_first(self.root)

    def test_whoever_walks_over_the_folder_asks_first_and_whoever_walks_beside_it_does_not(self):
        plans, beside = self.root / "Plans", self.root / "Plans/.implementation_readiness"
        self.assertIn(self.receipt, audit.tree_paths(self.root, plans))
        self.plant_an_old_one()
        for start in (self.root, plans, self.edition):
            with self.subTest(start), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                list(audit.tree_paths(self.root, start))
        self.assertEqual(list(audit.tree_paths(self.root, beside)), list(beside.rglob("*")))

    def test_a_plan_check_that_walks_or_opens_the_folder_tells_one_row(self):
        verify = program("pm-plans-verify.py")
        opened = lambda args: verify.report_status("open", [], path=verify.exact_path(f"{audit.AUDIT_REL}/README.md"))
        walked = lambda args: verify.report_status("walk", [], files=len(verify.plan_text_files()))
        ran = lambda: (verify.main(), json.loads(said.getvalue()))
        for command in (opened, walked):
            for spoil, code in ((lambda: None, 0), (self.plant_an_old_one, 1)):
                spoil()
                with mock.patch.multiple(verify, ROOT=self.root, PLANS=self.root / "Plans", DEFAULT_PLAN_MIGRATION_RUN=self.root / "Plans/run"), mock.patch.dict(verify.COMMANDS, {"lint-contractrefs": command}), \
                        mock.patch.object(sys, "argv", ["pm-plans-verify.py", "lint-contractrefs"]), contextlib.redirect_stdout(io.StringIO()) as said:
                    ended, report = ran()
                self.assertEqual((ended, [row["error"] for row in report["failures"]]), (code, ["other_certificate_edition"] * code))
            self.setUp()

    def test_whoever_hands_an_edition_in_answers_for_it(self):
        new = self.root.parent / "new"
        shutil.copytree(self.edition, new)
        self.plant_an_old_one()
        for root, goes_on in ((self.root, True), (self.root.parent, False)):
            with self.subTest(root), mock.patch.dict(os.environ, {audit.SNAPSHOT_ENV: str(new), audit.SNAPSHOT_REPO_ENV: str(root)}):
                if goes_on:
                    audit.ask_first(self.root)
                    self.assertEqual(audit.audit_input(self.root, f"{audit.AUDIT_REL}/README.md"), new / "README.md")
                else:
                    with self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                        audit.ask_first(self.root)
                self.assertIn("holds another certificate edition", audit.other_edition(self.root))

    def test_the_readiness_program_does_nothing_beside_an_old_one(self):
        readiness = program("pm-implementation-readiness.py")
        self.plant_an_old_one()
        for command in ("generate", "validate", "self-test", "validate-case-l"):
            function = "cmd_" + command.replace("-", "_")
            with self.subTest(command), mock.patch.object(readiness, "ROOT", self.root), mock.patch.object(sys, "argv", ["pm-implementation-readiness.py", command]), \
                    mock.patch.object(readiness, function, side_effect=AssertionError("it went on")), contextlib.redirect_stderr(io.StringIO()) as said:
                self.assertEqual(readiness.main(), 2)
                self.assertIn(f"refusing to {command}: {self.edition} holds another certificate edition", said.getvalue())

    def test_the_readiness_program_goes_on_beside_the_right_one(self):
        readiness = program("pm-implementation-readiness.py")
        with mock.patch.object(readiness, "ROOT", self.root), mock.patch.object(sys, "argv", ["pm-implementation-readiness.py", "validate"]), \
                mock.patch.object(readiness, "cmd_validate", return_value=0) as went_on:
            self.assertEqual(readiness.main(), 0)
        went_on.assert_called_once()

    def test_the_plan_index_neither_writes_nor_validates_beside_an_old_one(self):
        index = program("pm-plan-index.py")
        self.plant_an_old_one()
        before = sorted(self.root.rglob("*"))
        for command in ("generate", "validate"):
            with self.subTest(command), mock.patch.object(index, "ROOT", self.root), mock.patch.object(sys, "argv", ["pm-plan-index.py", command]), \
                    mock.patch.object(index, command, side_effect=AssertionError("it went on")), contextlib.redirect_stderr(io.StringIO()) as said:
                self.assertEqual(index.main(), 2)
                self.assertIn(f"refusing to {command}: {self.edition} holds another certificate edition", said.getvalue())
        self.assertEqual(sorted(self.root.rglob("*")), before)

    def test_the_plan_index_goes_on_beside_the_right_one(self):
        index = program("pm-plan-index.py")
        with mock.patch.object(index, "ROOT", self.root), mock.patch.object(sys, "argv", ["pm-plan-index.py", "validate"]), \
                mock.patch.object(index, "validate", return_value={"status": "pass"}) as went_on, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(index.main(), 0)
        went_on.assert_called_once()

    def test_validating_the_installed_edition_asks_first_and_another_folder_is_not_asked_about(self):
        historical = self.root / adapter.HISTORICAL
        historical.parent.mkdir(parents=True, exist_ok=True)
        historical.touch()
        with mock.patch.dict(os.environ):
            os.environ.pop("PM_EVENT_AUDIT_OUT", None)
            adapter.configure({"ROOT": self.root}, outdir=None, command="validate")
            self.plant_an_old_one()
            with self.assertRaisesRegex(adapter.EvidencePathError, "holds another certificate edition"):
                adapter.configure({"ROOT": self.root}, outdir=None, command="validate")
            with self.assertRaisesRegex(adapter.EvidencePathError, "holds another certificate edition"):
                adapter.configure({"ROOT": self.root}, outdir=str(self.edition), command="validate")
            made = self.root.parent / "made"
            shutil.copytree(self.edition, made)
            adapter.configure({"ROOT": self.root}, outdir=str(made), command="validate")

    def test_the_programs_that_tell_the_state_of_the_events_tell_nothing_beside_an_old_one(self):
        self.plant_an_old_one()
        for name in ("pm-browser-event-admission.py", "pm-github-project-integration.py", "pm-testing-session-event-admission.py", "pm_coordination_events.py"):
            with self.subTest(name):
                module = program(name)
                for asked in ({}, {"payloads_only": True}) if "payloads_only" in module.validate.__code__.co_varnames else ({},):
                    with mock.patch.object(module, "ROOT", self.root), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                        module.validate(**asked)

    def test_the_list_of_live_plan_files_is_not_made_beside_an_old_one(self):
        sources = program("pm-runtime-packet-source-refs.py")
        with mock.patch.object(sources, "ROOT", self.root):
            self.assertIn(self.receipt, sources.live_root_plan_files())
            self.plant_an_old_one()
            with self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                sources.live_root_plan_files()

    def test_the_certification_run_is_red_beside_an_old_one(self):
        self.assertEqual(currentness.pnc019_event_authority_clearance_failures(self.root), [])
        self.plant_an_old_one()
        self.assertIn("event_authority_currentness_audit_unavailable", json.dumps(currentness.pnc019_event_authority_clearance_failures(self.root)))

    def test_a_new_edition_that_is_handed_in_can_be_certified_while_the_tree_still_names_the_old_one(self):
        self.receipt.write_bytes(self.receipt.read_bytes() + b"\n")
        handed = {audit.SNAPSHOT_ENV: str(self.edition), audit.SNAPSHOT_REPO_ENV: str(self.root)}
        with mock.patch.dict(os.environ, handed):
            self.assertEqual(currentness.pnc019_event_authority_clearance_failures(self.root), [])
            for name, command, function in (("pm-implementation-readiness.py", "validate-case-l", "cmd_validate_case_l"), ("pm-plan-index.py", "validate", "validate")):
                started = program(name)
                with self.subTest(name), mock.patch.object(started, "ROOT", self.root), mock.patch.object(sys, "argv", [name, command]), \
                        mock.patch.object(started, function, return_value={"status": "pass"} if function == "validate" else 0) as went_on, contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(started.main(), 0)
                    went_on.assert_called_once()
            (self.edition / "README.md").write_text("another\n")
            self.assertIn("event_authority_currentness_artifact_drift", json.dumps(currentness.pnc019_event_authority_clearance_failures(self.root)))

    def test_every_program_that_names_the_folder_asks_first(self):
        names = re.compile(r"\(ROOT / \"Plans\"\)\.rglob\(\"\*\"\)|event-authority-2026-08-13-currentness|\bAUDIT_REL\b|\bREADINESS_AUDIT_REL\b|(?:from |import |module_name = \")pm_pnc019_currentness\b")
        found = {path.name: text for path in SCRIPTS.glob("*.py") if not path.name.startswith("test_") and names.search(text := path.read_text(encoding="utf-8"))}
        known = {**ASKS, **STOPS_AT_THE_ROWS, **READS_NO_INSTALLED_EDITION}
        self.assertEqual(set(found), set(known))
        for name, words in known.items():
            with self.subTest(name):
                self.assertIn(words, found[name])


if __name__ == "__main__":
    unittest.main()
