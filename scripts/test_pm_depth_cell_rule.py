from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_pnc019_currentness import _depth_cell_passes


class DepthCellRuleTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def cite(self, path, text):
        full_path = self.root / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        raw = text.encode("utf-8")
        full_path.write_bytes(raw)
        return {"path": path, "file_sha256": hashlib.sha256(raw).hexdigest()}

    def passes(self, *evidence, criterion="closed_payload_schema"):
        return _depth_cell_passes(
            self.root, {"status": "PASS", "evidence": list(evidence)},
            criterion=criterion, event_type="catalog.install.completed",
            family_id="event-family-catalog-install-completed",
        )

    def test_unrelated_plan_is_refused_even_with_a_family_in_the_stored_quote(self):
        unrelated = self.cite("Plans/Planning_Contract.md", "Planning contract prose.")
        unrelated["quote"] = "catalog.install.completed"
        self.assertFalse(self.passes(unrelated))

    def test_oracle_exemption_requires_a_pinned_script_that_names_the_family(self):
        rules = self.cite("Plans/Automated_Testing_System.md", "Generic oracle policy.")
        script = self.cite("scripts/test_catalog.py", "FAMILY = 'catalog.install.completed'\n")
        self.assertTrue(self.passes(rules, script, criterion="positive_negative_oracles"))
        self.assertFalse(self.passes(script, criterion="positive_negative_oracles"))
        self.assertFalse(self.passes(rules, script))
        self.cite(script["path"], "FAMILY = 'catalog.install.completed'  # changed\n")
        self.assertFalse(self.passes(rules, script, criterion="positive_negative_oracles"))
        unrelated = self.cite(script["path"], "FAMILY = 'catalog.install.failed'\n")
        self.assertFalse(self.passes(rules, unrelated, criterion="positive_negative_oracles"))

    def test_names_at_identifier_component_boundaries(self):
        for spelling in (
            "catalog.install.completed",
            "pm.ds15.catalog_install_completed.payload.v1",
            "CATALOG INSTALL COMPLETED",
            "event_family_catalog_install_completed",
        ):
            with self.subTest(spelling=spelling):
                cite = self.cite("Plans/catalog.schema.json", f'{{"id": "{spelling}"}}')
                self.assertTrue(self.passes(cite))

    def test_payload_schema_must_name_the_family_at_both_boundaries(self):
        cite = self.cite("Plans/catalog.schema.json", '{"id": "pm.precatalog_install_completed.payload.v1"}')
        self.assertFalse(self.passes(cite))
        cite = self.cite("Plans/catalog.schema.json", '{"id": "pm.catalog_install_completedness.payload.v1"}')
        self.assertFalse(self.passes(cite))


if __name__ == "__main__":
    unittest.main()
