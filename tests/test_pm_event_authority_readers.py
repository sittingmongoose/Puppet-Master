import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_ea_admission_mode as admission_mode
import pm_ea_postfix_corrections as corrections
import pm_pnc019_currentness as currentness
from jsonschema import Draft202012Validator
from pm_registry_rows import registry_schema_errors

LOG = ROOT / admission_mode.DECISION_LOG


def own_reader():
    return admission_mode.frozen_module(ROOT).decision_section_bytes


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

        def described(errors):
            return [(list(error.absolute_path), list(error.absolute_schema_path), error.message) for error in errors]

        expected = {name: described(Draft202012Validator(schema).iter_errors(value)) for name, value in documents.items()}
        self.assertEqual([name for name, errors in expected.items() if not errors], ["unchanged"])
        for again in range(2):
            for name, value in documents.items():
                with self.subTest(document=name, again=again):
                    self.assertEqual(described(registry_schema_errors(value, schema)), expected[name])

    def test_a_changed_row_schema_forgets_the_kept_rows(self):
        registry = {"families": [{"a": 1}]}
        accepted = {"properties": {"families": {"items": {"properties": {"a": {"type": "integer"}}}}}}
        refused = {"properties": {"families": {"items": {"properties": {"a": {"type": "string"}}}}}}
        self.assertEqual([len(list(registry_schema_errors(registry, schema))) for schema in (accepted, refused, accepted)],
                         [0, 1, 0])
        self.assertEqual(len(list(registry_schema_errors({"families": [{"a": "1"}]}, accepted))), 1)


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
