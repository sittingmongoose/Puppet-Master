#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
TOOL = Path(__file__).resolve().with_name("pm-event-token-dispositions.py")
AUDIT = "Plans/.audits/event-authority-2026-08-13-currentness"


def load_tool():
    spec = importlib.util.spec_from_file_location("pm_s6_dispositions_evidence_map", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class EvidenceMapResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name).resolve()
        self.root = base / "repo"
        self.relocated = base / "relocated"
        (self.root / "Plans").mkdir(parents=True)
        (self.relocated / Path(AUDIT).name / "adjudication").mkdir(parents=True)
        self.logical = AUDIT + "/adjudication/EXPECTED_252_EVENT_TYPES.tsv"
        self.mapped = self.relocated / Path(AUDIT).name / "adjudication/EXPECTED_252_EVENT_TYPES.tsv"

    def environ(self):
        path = self.root.parent / "evidence-map.json"
        path.write_text(json.dumps({"schema_id": "pm.external_evidence_locations.v1",
                                    "mappings": [{"logical_root": "Plans/.audits",
                                                  "physical_root": str(self.relocated)}]}))
        return {"PM_EVIDENCE_MAP": str(path)}

    def test_the_adjudication_tsv_is_read_through_the_evidence_map(self):
        self.mapped.write_bytes(b"token\tclass\n")
        self.assertEqual(self.tool.evidence_input(self.root, self.logical, environ=self.environ()), self.mapped)

    def test_missing_mapped_evidence_is_refused_not_read_from_the_worktree(self):
        with self.assertRaises(self.tool.InputError):
            self.tool.evidence_input(self.root, self.logical, environ=self.environ())

    def test_without_a_map_a_present_worktree_file_resolves_to_itself(self):
        local = self.root / self.logical
        local.parent.mkdir(parents=True)
        local.write_bytes(b"token\tclass\n")
        self.assertEqual(self.tool.evidence_input(self.root, self.logical, environ={}), local)


if __name__ == "__main__":
    unittest.main(verbosity=2)
