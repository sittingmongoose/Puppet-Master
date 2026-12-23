import copy
import hashlib
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_ea_admission_mode as admission_mode
import pm_ea_postfix_corrections as corrections
import pm_pnc019_currentness as currentness
from pm_event_payload_route import StrictValidator
from pm_registry_rows import registry_schema_errors

LOG = ROOT / admission_mode.DECISION_LOG


def own_reader():
    return admission_mode.frozen_module(ROOT).decision_section_bytes


def script_module(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_") + "_of_the_readers", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def with_line_break_in_a_row(registry):
    rows = copy.deepcopy(registry["families"])
    rows[9]["family_revision"] += "\n"
    return dict(registry, families=rows)


def outcome(reader, *args):
    try:
        return reader(*args)
    except ValueError as error:
        return str(error)


class DecisionSectionTests(unittest.TestCase):
    def test_every_live_decision_reads_as_the_seal_check_reads_it(self):
        reader = own_reader()
        numbers = re.findall(r"(?m)^### (DL-\d+):", LOG.read_text(encoding="utf-8"))
        self.assertGreater(len(numbers), 500)
        for number in numbers:
            with self.subTest(number=number):
                self.assertEqual(outcome(reader, LOG, number), outcome(reader.reader, LOG, number))

    def test_missing_repeated_quoted_and_edited_entries_read_the_same(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "log.md"
            reader = own_reader()
            for text in ("### DL-1: one\nbody\n### DL-2: two\n## Next\n",
                         "### DL-1: one\nbody\n### DL-1: again\n### DL-2: two",
                         "#### DL-1: deep\nsee ### DL-2: inside\n# end\n",
                         "### note ### DL-1: nested\n\n#none\n### DL-2: x\n",
                         "### DL-1: one\nsee ### DL-1: quoted\n### DL-2: two\n#### part\nbody\n# end\n",
                         "### DL-2: only\n",
                         "### DL-2: other\n"):
                log.write_text(text, encoding="utf-8")
                for number in ("DL-1", "DL-2", "DL-3"):
                    with self.subTest(text=text, number=number):
                        self.assertEqual(outcome(reader, log, number), outcome(reader.reader, log, number))
            self.assertEqual(outcome(reader, log, "DL-2", (b"absent",)), "DL-2 authority text missing or changed")


class RegistryHashTests(unittest.TestCase):
    def test_a_hash_from_kept_rows_equals_the_hash_of_the_written_file(self):
        registry = admission_mode.load_registry(ROOT)
        hashes = corrections.RegistryHashes()
        changed = corrections.with_row(registry, 7, dict(registry["families"][7], family_revision="9.9.9 ü"), "other")
        shorter = dict(registry, families=registry["families"][:40])
        empty = dict(registry, families=[])
        written = [corrections.sha(corrections.rendered(doc)) for doc in (registry, changed, shorter, empty)]
        self.assertEqual([hashes.sha256(doc) for doc in (registry, changed, shorter, empty)], written)
        self.assertEqual(len(set(written)), 4)
        self.assertEqual(hashes.sha256(json.loads(json.dumps(registry))), written[0])


class RegistryRowTests(unittest.TestCase):
    def test_kept_rows_give_the_errors_of_a_full_validation(self):
        registry = admission_mode.load_registry(ROOT)
        registry["families"] = registry["families"][:60]
        schema = json.loads((ROOT / "Plans/event_family_registry.schema.json").read_text(encoding="utf-8"))
        documents = {"unchanged": registry}
        for name, field, value in (("missing", "family_revision", None), ("number", "family_id", 1),
                                   ("truth", "family_id", True), ("text", "source_refs", "x"), ("list", "source_refs", [])):
            changed = documents[name] = copy.deepcopy(registry)
            changed["families"][9][field] = value
            if value is None:
                del changed["families"][9][field]
        documents["no rows"] = dict(registry, families=[])
        documents["rows are text"] = dict(registry, families="x")
        documents["extra member"] = dict(registry, other=1)
        documents["revision ends in a line break"] = dict(registry, registry_revision=registry["registry_revision"] + "\n")
        documents["row revision ends in a line break"] = with_line_break_in_a_row(registry)

        def described(errors):
            return [(list(error.absolute_path), list(error.absolute_schema_path), error.message) for error in errors]

        expected = {name: described(StrictValidator(schema).iter_errors(value)) for name, value in documents.items()}
        self.assertEqual([name for name, errors in expected.items() if not errors], ["unchanged"])
        for again in range(2):
            for name, value in documents.items():
                with self.subTest(document=name, again=again):
                    self.assertEqual(described(registry_schema_errors(value, schema)), expected[name])

    def test_the_gate_and_readiness_refuse_a_revision_that_ends_in_a_line_break(self):
        gate = script_module("pm-browser-event-admission")
        for unrelated in ("candidate_failures", "event_failures", "event_authority_denominator_status",
                          "authority_binding_failures", "workspace_created_authority", "workspace_reset_authority"):
            self.enterContext(mock.patch.object(gate, unrelated))
        readiness = script_module("pm-implementation-readiness")
        registry = admission_mode.load_registry(ROOT)
        schema = json.loads((ROOT / "Plans/event_family_registry.schema.json").read_text(encoding="utf-8"))
        documents = {"unchanged": registry, "with_line_break_in_a_row": with_line_break_in_a_row(registry),
                     "registry": dict(registry, registry_revision=registry["registry_revision"] + "\n")}
        refusing = {"unchanged": set(), "with_line_break_in_a_row": {"gate", "readiness"}, "registry": {"gate", "readiness"}}
        load = gate.load_json
        for name, document in documents.items():
            with self.subTest(document=name):
                with mock.patch.object(gate, "load_json", side_effect=lambda path: (
                        document if path == "Plans/event_family_registry.json" else load(path))):
                    gate_errors = [failure for failure in gate.validate()["failures"]
                                   if failure["error"] == "central_registry_schema"]
                readiness_errors = [failure for failure in readiness.event_family_registry_data_failures(
                    document, schema, path_label=name, include_residuals=False)
                    if failure["error"] == "event_family_registry_schema_validation_failed"]
                self.assertEqual({who for who, errors in (("gate", gate_errors), ("readiness", readiness_errors)) if errors},
                                 refusing[name])

    def test_a_changed_row_schema_forgets_the_kept_rows(self):
        registry = {"families": [{"a": 1}]}
        accepted = {"properties": {"families": {"items": {"properties": {"a": {"type": "integer"}}}}}}
        refused = {"properties": {"families": {"items": {"properties": {"a": {"type": "string"}}}}}}
        self.assertEqual([len(list(registry_schema_errors(registry, schema))) for schema in (accepted, refused, accepted)],
                         [0, 1, 0])
        self.assertEqual(len(list(registry_schema_errors({"families": [{"a": "1"}]}, accepted))), 1)


class RegistryLineageTests(unittest.TestCase):
    NEW = {"event_type": "a.b", "family_id": "x", "n": 2}
    OLD = {"event_type": "a.b", "family_id": "x", "n": 1}
    REVISIONS = admission_mode.REVISION_DIR_GLOB.replace("*", "x")

    def setUp(self):
        self.addCleanup(admission_mode.reset_caches)
        admission_mode.reset_caches()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.now = {"registry_revision": "r2", "families": [self.NEW]}
        for place in (self.REVISIONS, admission_mode.CORRECTION_DIR):
            (self.root / place).mkdir(parents=True)
        self.record = self.root / self.REVISIONS / "a.json"
        self.write(before_row=self.OLD)

    def write(self, before_row):
        before = {"registry_revision": "r1", "families": [before_row]}
        self.record.write_text(json.dumps({
            "registry_after": self.pinned(self.now), "registry_before": self.pinned(before),
            "registry_row": self.NEW, "before_row": before_row}), encoding="utf-8")

    @staticmethod
    def pinned(registry):
        return {"revision": registry["registry_revision"], "family_count": 1,
                "sha256": hashlib.sha256(admission_mode.rendered(registry)).hexdigest()}

    def lineage(self):
        return admission_mode.registry_lineage(self.now, self.root)

    def test_an_unchanged_record_gives_the_kept_lineage(self):
        self.assertIs(self.lineage(), self.lineage())

    def test_a_changed_record_under_the_same_registry_is_read_again(self):
        first = self.lineage()
        self.write(before_row=dict(self.OLD, n=0))
        self.assertIsNot(self.lineage(), first)

    def test_a_record_moved_to_the_other_folder_is_read_again(self):
        first = self.lineage()
        moved = self.root / admission_mode.CORRECTION_DIR / self.record.name
        self.record.rename(moved)
        with self.assertRaisesRegex(KeyError, "event_type"):
            self.lineage()
        moved.rename(self.record)
        self.assertIs(self.lineage(), first)


class CensusReaderTests(unittest.TestCase):
    NAMES = {"goal_run.started", "goal.created", "crew.formed"}

    def test_a_line_names_a_family_exactly_when_the_plain_search_finds_one(self):
        plain = re.compile("|".join(re.escape(name) for name in sorted(self.NAMES)))
        named = currentness.NamedIn(self.NAMES)
        lines = ["", "goal.created", "xgoal.createdx", "goal_created", "goal.create", "`goal_run.started`, crew",
                 "crew.formed/goal.created", "crew formed", "GOAL.CREATED", "agoal_run.startedé", "goal.\ncreated"]
        self.assertEqual([named(line) for line in lines], [plain.search(line) is not None for line in lines])
        self.assertIn(True, map(named, lines))

    def test_an_event_cue_is_found_exactly_when_the_plain_search_finds_one(self):
        windows = ["", "Event Type", "EVENT-TYPE", "eventtypes", "emits", "Emitting", "remit", "appended", "\u017Feglog",
                   "SEGLOG", "append\u212A", "é emitted", "persisted event", "PERSISTING EVENT", "event stream"]
        plain = [currentness.EA_EVENT_CUE_RE.search(window) is not None for window in windows]
        self.assertEqual([currentness.has_event_cue(window) for window in windows], plain)
        self.assertEqual(set(plain), {True, False})


if __name__ == "__main__":
    unittest.main()
