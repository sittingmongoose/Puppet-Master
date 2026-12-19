#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
import tempfile
import unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE))


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, HERE / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AuthorityClosedFlag(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load("pm-event-token-dispositions.py", "pm_s6_dispositions_claims")

    def test_a_sizing_summary_never_claims_the_authority_closed(self):
        self.assertFalse(self.tool.authority_closed(self.tool.SIZING_MODE, [], 0))

    def test_judgement_residue_keeps_it_open(self):
        self.assertFalse(self.tool.authority_closed(self.tool.FINAL_LEDGER_MODE, [{"exact_token": "a.b"}], 0))

    def test_a_pending_row_keeps_it_open(self):
        self.assertFalse(self.tool.authority_closed(self.tool.FINAL_LEDGER_MODE, [], 3))

    def test_a_final_ledger_with_nothing_left_closes(self):
        self.assertTrue(self.tool.authority_closed(self.tool.FINAL_LEDGER_MODE, [], 0))


class RecountMapPinPath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.producer = load("pm-event-authority-currentness.py", "pm_ea_currentness_recount_pin")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "repo"
        (self.root / "reports").mkdir(parents=True)

    def test_a_map_inside_the_tree_is_recorded_repo_relative(self):
        path = self.root / "reports/recount-map.json"
        path.write_bytes(b"{}\n")
        source_map, pin = self.producer.recount_map_pin(self.root, str(path))
        self.assertEqual(source_map, path)
        self.assertEqual(pin["path"], "reports/recount-map.json")
        self.assertFalse(Path(pin["path"]).is_absolute())
        self.assertEqual(len(pin["sha256"]), 64)

    def test_a_map_outside_the_tree_is_refused(self):
        outside = Path(self.tmp.name).resolve() / "elsewhere.json"
        outside.write_bytes(b"{}\n")
        with self.assertRaises(ValueError):
            self.producer.recount_map_pin(self.root, str(outside))


if __name__ == "__main__":
    unittest.main(verbosity=2)
