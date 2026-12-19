#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TOOL = HERE / "pm_pnc019_currentness.py"


def load():
    name = "pm_pnc019_currentness_inventory_under_test"
    spec = importlib.util.spec_from_file_location(name, TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def build_root(base):
    root = base / "repo"
    (root / "Plans").mkdir(parents=True)
    (root / "Plans/00-plans-index.md").write_text(
        "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n", encoding="utf-8")
    (root / "Plans/alpha.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "Plans/beta.json").write_text("{}\n", encoding="utf-8")
    (root / "Plans/gamma.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "Plans/event_family_registry.json").write_text(
        json.dumps({"families": [{"event_type": "a.b", "payload_schema_ref": {"path": "Plans/beta.json"}}]}),
        encoding="utf-8")
    return root


class SelectorJsonlAlternation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = build_root(Path(self.tmp.name).resolve())

    def derived(self, index_text):
        (self.root / "Plans/00-plans-index.md").write_text(index_text, encoding="utf-8")
        return self.tool.event_authority_machine_inputs_from_selector(self.root, b'{"sources": []}')

    def test_a_jsonl_named_by_the_index_is_required(self):
        self.assertIn("Plans/alpha.jsonl", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_json_named_by_the_index_is_still_required(self):
        self.assertIn("Plans/beta.json", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_jsonl_the_index_does_not_name_is_not_required(self):
        self.assertNotIn("Plans/gamma.jsonl", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_jsonl_name_without_its_file_is_not_required(self):
        self.assertNotIn("Plans/delta.jsonl", self.derived(
            "See Plans/alpha.jsonl, Plans/beta.json and Plans/delta.jsonl.\n"))


class NonMarkdownCitationBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "repo"
        (self.root / "Plans").mkdir(parents=True)
        (self.root / "Plans/fixture_events.json").write_text(json.dumps(
            {"meta": {"owner": "unrelated"},
             "families": [{"event_type": "alpha.beta", "note": "the family row"}]}), encoding="utf-8")
        (self.root / "Plans/event_family_registry.json").write_text(json.dumps({"families": [
            {"event_type": "alpha.beta", "family_id": "FX-1", "source_refs": ["Plans/owners.json"]}]}),
            encoding="utf-8")
        (self.root / "Plans/owners.json").write_text(json.dumps({"owner": "unrelated"}), encoding="utf-8")

    def passes(self, item):
        cell = {"status": "PASS", "evidence": [item]}
        return self.tool._depth_cell_passes(
            self.root, cell, criterion="producer", event_type="alpha.beta", family_id="FX-1",
            citations=self.tool._DepthCitations(self.root))

    def test_the_cited_value_naming_the_family_passes(self):
        self.assertTrue(self.passes({"path": "Plans/fixture_events.json", "unit": "#/families/0"}))

    def test_a_file_naming_the_family_elsewhere_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/meta"}))

    def test_a_citation_without_a_pointer_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json"}))

    def test_an_unresolvable_pointer_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/families/9"}))

    def test_a_registered_owner_reference_passes(self):
        self.assertTrue(self.passes({"path": "Plans/owners.json"}))

    def test_a_registered_owner_reference_for_another_path_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/meta"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
