"""Record path forms: a record carries a path relative to a documented root, never host-absolute.

Run with ``python3 -B -m unittest discover -s scripts -p test_pm_record_paths.py -v``.

The evidence cases are built from the module's own epoch roots, so they hold on a host that has the
evidence mount and on one that does not; nothing here reads evidence bytes.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pm_record_paths as record_paths  # noqa: E402


def load_script(module_name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


dispositions = load_script("pm_event_token_dispositions_record_test", "scripts/pm-event-token-dispositions.py")
currentness = load_script("pm_event_authority_currentness_record_test", "scripts/pm-event-authority-currentness.py")


class RecordLocation(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.epoch = record_paths.evidence_epoch_roots()[0]

    def test_repository_path_is_repository_relative(self):
        self.assertEqual(record_paths.record_location(ROOT, ROOT / "scripts/pm_record_paths.py"),
                         ("scripts/pm_record_paths.py", record_paths.REPOSITORY))

    def test_evidence_path_is_relative_to_the_epoch_root_for_every_spelling(self):
        for spelling in record_paths.EVIDENCE_ROOTS:
            with self.subTest(spelling=str(spelling)):
                path = spelling / record_paths.EVIDENCE_EPOCH / "drafts/PNC019/c12-dg5/NAMED-AT-CERT.json"
                self.assertEqual(record_paths.record_location(ROOT, path),
                                 ("drafts/PNC019/c12-dg5/NAMED-AT-CERT.json", record_paths.EVIDENCE))

    def test_scratch_directory_is_not_a_record_location(self):
        self.assertEqual(record_paths.record_location(ROOT, self.scratch / "edition-open"),
                         (None, record_paths.UNRECORDED))

    def test_no_form_this_module_returns_is_host_absolute(self):
        for path in (ROOT / "Plans/Base.md", self.epoch / "drafts/x.json"):
            location, _ = record_paths.record_location(ROOT, path)
            self.assertFalse(Path(location).is_absolute(), location)


class WriterRecordForms(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.epoch = record_paths.evidence_epoch_roots()[0]

    def test_edition_identity_names_the_root_instead_of_the_host(self):
        under_evidence = self.epoch / "drafts/PNC019/c12-dg5/s8-seal/work/p5/edition-open"
        self.assertEqual(dispositions.edition_identity(ROOT, under_evidence),
                         {"edition": "drafts/PNC019/c12-dg5/s8-seal/work/p5/edition-open",
                          "edition_relative_to": record_paths.EVIDENCE})
        self.assertEqual(dispositions.edition_identity(ROOT, self.scratch / "edition-open"),
                         {"edition": None, "edition_relative_to": record_paths.UNRECORDED})

    def test_recorded_recount_pin_keeps_the_hash_and_drops_the_host(self):
        pin = {"path": str(self.epoch / "drafts/CA-SEAL2/resume/source-locations.json"), "sha256": "a" * 64}
        self.assertEqual(currentness.recorded_pin(pin),
                         {"path": "drafts/CA-SEAL2/resume/source-locations.json",
                          "recorded_from": record_paths.EVIDENCE, "sha256": "a" * 64})
        self.assertIsNone(currentness.recorded_pin(None))

    def test_recorded_recount_pin_marks_an_unrecordable_map_instead_of_pinning_it(self):
        map_path = self.scratch / "source-locations.json"
        map_path.write_text(json.dumps({"locations": {}}))
        self.assertEqual(currentness.recorded_pin({"path": str(map_path), "sha256": "b" * 64}),
                         {"path": None, "recorded_from": record_paths.UNRECORDED, "sha256": "b" * 64})


if __name__ == "__main__":
    unittest.main()
