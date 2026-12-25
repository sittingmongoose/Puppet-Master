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
    "pm-testing-session-event-admission.py": "    ask_first(ROOT)\n",
    "pm_coordination_events.py": "    ask_first(ROOT)\n",
    "pm_event_evidence_adapter.py": "other_edition(root,output)",
    "pm_pnc019_currentness.py": "audit_input(root",
    "pm_readiness_audit.py": "def other_edition(",
}
STOPS_AT_THE_ROWS = {
    "pm-pnc019-certification-harness.py": "pnc019_event_authority_clearance_failures(ROOT",
}
WALKS_PLANS_BY_ITSELF = {
    "pm-plans-verify.py": "relative_parts[0] in USAGE_SOURCE_CONFIDENCE_EXCLUDED_PLAN_DIRS",
    "pm_ea_form_copies.py": "any(part.startswith('.') for part in path.parts)",
    "pm_goal_test_demo_r1.py": "_CONTENT.setdefault(sha(path.read_bytes()), path)",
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
        named = [json.dumps({"source_hashes": {name: value}}) for value in (None, "", 123, "not-a-sha", "0" * 65)]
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

    def test_a_file_of_the_edition_that_cannot_be_read_is_refused(self):
        self.assertIsNone(audit.other_edition(self.root))
        (self.edition / "README.md").chmod(0)
        self.assertIn("first README.md", audit.other_edition(self.root) or "")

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
        for name, put in (("extra.md", lambda path: path.write_text("Charlotte\n")), ("adjudication/link", lambda path: path.symlink_to(self.root)),
                          ("adjudication/empty/to-nothing", lambda path: path.symlink_to("nowhere"))):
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
        self.assertIn("holds another certificate edition than this tree", audit.other_edition(self.root) or "")

    def test_a_folder_that_cannot_be_read_whole_is_refused(self):
        inner = self.edition / "adjudication"
        for folder, mode in ((self.edition, 0o111), (inner, 0)):
            with self.subTest(folder):
                (folder / "extra.md").write_text("yesterday\n")
                folder.chmod(mode)
                try:
                    self.assertIn("cannot be read whole", audit.other_edition(self.root) or "")
                finally:
                    folder.chmod(0o755)
                self.assertIn("extra.md", audit.other_edition(self.root) or "")
                (folder / "extra.md").unlink()
        self.assertIsNone(audit.other_edition(self.root))

    def test_a_receipt_that_changes_in_the_middle_of_the_check_is_refused(self):
        read = audit._receipt
        for change in (lambda: self.plant_an_old_one(), lambda: self.receipt.unlink()):
            with self.subTest(change), mock.patch.object(audit, "_receipt", side_effect=lambda folder: (read(folder), change())[0]):
                self.assertIn(f"first {audit.EDITION_RECEIPT}", audit.other_edition(self.root) or "")
            self.setUp()

    def handed_in(self, name, root=None):
        return mock.patch.dict(os.environ, {audit.SNAPSHOT_ENV: str(name), audit.SNAPSHOT_REPO_ENV: str(root or self.root)})

    def test_a_blank_name_hands_nothing_in(self):
        for name in ("", " ", "\n"):
            with self.subTest(name), self.handed_in(name):
                self.assertEqual(audit.ask_first(self.root), self.edition)
        self.plant_an_old_one()
        for name in ("", " ", "\n"):
            with self.subTest(name), self.handed_in(name), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                audit.ask_first(self.root)

    def test_a_name_of_something_that_is_no_edition_stops_whoever_asks(self):
        new, empty = self.root.parent / "new", self.root.parent / "empty"
        empty.mkdir()
        shutil.copytree(self.edition, new)
        spoils = {"nothing there": lambda: self.root.parent / "vanished", "an empty folder": lambda: empty, "a file": lambda: new / "README.md",
                  "a receipt without a word": lambda: ((empty / audit.EDITION_RECEIPT).touch(), empty)[1], "a receipt that cannot be read": lambda: ((new / audit.EDITION_RECEIPT).chmod(0), new)[1], "a folder that cannot be listed": lambda: (new.chmod(0o111), new)[1]}
        for what, spoil in spoils.items():
            for asked in (audit.ask_first, audit.snapshot_for, lambda root: audit.audit_input(root, f"{audit.AUDIT_REL}/README.md")):
                with self.subTest(what), self.handed_in(spoil()), self.assertRaisesRegex(audit.OtherEdition, "is no folder with a VALIDATOR_RECEIPT.json that can be read"):
                    asked(self.root)
            new.chmod(0o755)
            (new / audit.EDITION_RECEIPT).chmod(0o600)
        with self.handed_in(new):
            self.assertEqual(audit.ask_first(self.root), new)

    def test_a_folder_that_vanishes_while_a_program_runs_stops_it(self):
        new = self.root.parent / "new"
        shutil.copytree(self.edition, new)
        with self.handed_in(new):
            self.assertEqual(audit.ask_first(self.root), new)
            shutil.rmtree(new)
            with self.assertRaisesRegex(audit.OtherEdition, "is no folder with a"):
                audit.ask_first(self.root)

    def test_a_relative_name_is_refused_from_every_folder(self):
        shutil.copytree(self.edition, self.root.parent / "new")
        for folder, name in ((self.root.parent, "new"), (self.root.parent, "./new/"), (self.root, "new"), (self.root, audit.AUDIT_REL)):
            with self.subTest(name, folder=folder.name), contextlib.chdir(folder), self.handed_in(name), self.assertRaisesRegex(audit.OtherEdition, "must hold an absolute name"):
                audit.ask_first(self.root)

    def test_a_full_name_with_blanks_around_it_or_through_a_link_means_the_folder(self):
        verify = program("pm-plans-verify.py")
        new, link = self.root.parent / "new", self.root.parent / "link"
        shutil.copytree(self.edition, new)
        link.symlink_to(new)
        self.plant_an_old_one()
        with mock.patch.object(verify, "ROOT", self.root):
            for name in (f"{new}/", f" {new}\n", link):
                with self.subTest(name), self.handed_in(name):
                    self.assertEqual(audit.ask_first(self.root), new)
                    opened, failure = verify.exact_path(f"{audit.AUDIT_REL}/README.md")
                    self.assertEqual((opened, failure, verify.rel(opened)), (new / "README.md", None, f"{audit.AUDIT_REL}/README.md"))

    def test_every_way_to_write_the_name_of_the_folder_asks(self):
        self.assertEqual(audit.audit_input(self.root, audit.AUDIT_REL), self.edition)
        self.assertEqual(audit.audit_input(self.root, f"{audit.AUDIT_REL}-old/README.md"), self.root / f"{audit.AUDIT_REL}-old/README.md")
        self.plant_an_old_one()
        for name in (audit.AUDIT_REL, f"{audit.AUDIT_REL}/README.md", f"./{audit.AUDIT_REL}/README.md", f"Plans//{audit.AUDIT_REL.removeprefix('Plans/')}/"):
            with self.subTest(name), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                audit.audit_input(self.root, name)
        verify = program("pm-plans-verify.py")
        with mock.patch.object(verify, "ROOT", self.root):
            for name in (f"{audit.AUDIT_REL}/README.md", f"./{audit.AUDIT_REL}/README.md"):
                with self.subTest(name), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                    verify.exact_path(name)

    def test_whoever_walks_never_finds_the_edition_and_whoever_names_it_asks_first(self):
        plans, inner, beside = self.root / "Plans", self.edition / "adjudication", Path(f"{self.edition}-old")
        beside.mkdir()
        (beside / "kept.md").write_text("kept\n")
        new = self.root.parent / "new"
        shutil.copytree(self.edition, new)
        self.assertEqual({path.relative_to(self.edition) for path in audit.tree_paths(self.root, self.edition)}, {path.relative_to(self.edition) for path in self.edition.rglob("*")})
        self.plant_an_old_one()
        for start in (self.root, plans, self.edition.parent, beside):
            found = [path for path in start.rglob("*") if not path.is_relative_to(self.edition)]
            for handed_in in ("", new):
                with self.subTest(start), self.handed_in(handed_in):
                    self.assertCountEqual(list(audit.tree_paths(self.root, start)), found)
        self.assertIn(beside / "kept.md", found)
        for start in (self.edition, inner):
            with self.subTest(start), self.assertRaisesRegex(audit.OtherEdition, "holds another certificate edition"):
                list(audit.tree_paths(self.root, start))
        with self.handed_in(new):
            self.assertCountEqual(audit.tree_paths(self.root, inner), (new / "adjudication").rglob("*"))

    def test_a_walk_leaves_out_an_edition_that_is_a_link_and_follows_no_other(self):
        away = self.root.parent / "away"
        self.edition.rename(away)
        self.edition.symlink_to(away)
        link = self.root / "Plans/link"
        link.symlink_to(away)
        found = list(audit.tree_paths(self.root, self.root / "Plans"))
        self.assertIn(link, found)
        self.assertFalse([path for path in found if path.is_relative_to(self.edition) or link in path.parents])

    def test_a_plan_check_that_opens_the_folder_tells_one_row_and_one_that_walks_never_meets_it(self):
        verify = program("pm-plans-verify.py")
        opened = lambda args: verify.report_status("open", [], path=verify.exact_path(f"{audit.AUDIT_REL}/README.md"))
        walked = lambda args: verify.report_status("walk", [{"error": "met", "path": str(path)} for path in verify.plan_text_files() if path.is_relative_to(self.edition)])
        ran = lambda: (verify.main(), json.loads(said.getvalue()))
        for command, stops in ((opened, 1), (walked, 0)):
            for spoil, code in ((lambda: None, 0), (self.plant_an_old_one, stops)):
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
        for root, goes_on in ((self.root, True), (f"{self.root}/", True), (self.root.parent, False), ("", False)):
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
            with mock.patch.dict(os.environ, PM_EVENT_AUDIT_OUT=str(self.edition)), self.assertRaisesRegex(adapter.EvidencePathError, "holds another certificate edition"):
                adapter.configure({"ROOT": self.root}, outdir=None, command="validate")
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

    def test_the_list_of_live_plan_files_is_the_same_beside_an_old_one(self):
        sources = program("pm-runtime-packet-source-refs.py")
        (self.root / "Plans/One.md").write_text("one\n")
        with mock.patch.object(sources, "ROOT", self.root):
            before = sources.live_root_plan_files()
            self.assertIn(self.root / "Plans/One.md", before)
            self.assertFalse([path for path in before if path.is_relative_to(self.edition)])
            (self.edition / "README.md").write_text("corrected-runtime-packet:stale\n")
            self.assertEqual(sources.live_root_plan_files(), before)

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
        names = re.compile(r"event-authority-2026-08-13-currentness|\bAUDIT_REL\b|\bREADINESS_AUDIT_REL\b|(?:from |import |module_name = \")pm_pnc019_currentness\b")
        found = {path.name: text for path in SCRIPTS.glob("*.py") if not path.name.startswith("test_") and names.search(text := path.read_text(encoding="utf-8"))}
        known = {**ASKS, **STOPS_AT_THE_ROWS, **READS_NO_INSTALLED_EDITION}
        self.assertEqual(set(found), set(known))
        for name, words in known.items():
            with self.subTest(name):
                self.assertIn(words, found[name])

    def test_every_program_that_walks_over_all_plans_takes_the_one_walk_or_cannot_meet_the_edition(self):
        walks = re.compile(r"(?:Plans['\"]\)|\bPLANS|\bplans)\.r?glob\(([^)]*)\)|os\.walk\(ROOT / 'Plans'\)")
        named = json.loads(self.receipt.read_text())["artifact_hashes"]
        self.assertFalse([path for path in named if path.endswith(".schema.json")])
        found = {}
        for path in SCRIPTS.glob("*.py"):
            for walk in walks.finditer(path.read_text(encoding="utf-8")) if not path.name.startswith("test_") else ():
                if ("rglob" in walk[0] or "os.walk" in walk[0] or "**" in walk[0]) and (walk[1] or "").strip("'\"") != "*.schema.json":
                    found.setdefault(path.name, []).append(walk[0])
        self.assertEqual({name: len(there) for name, there in found.items()}, dict.fromkeys(WALKS_PLANS_BY_ITSELF, 1), found)
        for name, words in WALKS_PLANS_BY_ITSELF.items():
            with self.subTest(name):
                self.assertIn(words, (SCRIPTS / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
