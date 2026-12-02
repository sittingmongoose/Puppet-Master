from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_pnc019_currentness import _depth_cell_passes

REPO = Path(__file__).resolve().parents[1]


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

    def registry(self):
        self.cite("Plans/event_family_registry.json", json.dumps({"families": [
            {"event_type": "catalog.install.completed", "family_id": "event-family-catalog-install-completed"},
            {"event_type": "catalog.install.failed", "family_id": "event-family-catalog-install-failed"},
        ]}))

    def test_verified_sibling_window_is_refused_at_the_assessment_pin(self):
        revision = "d40290457bdba327929cb21ac0f7de55131971b7"
        event_type = "auth.github.device_code.issued"
        path = f"reports/event-authority-20261116/admission-merge-2/depth/{event_type}.json"
        row = json.loads((REPO / path).read_bytes())["rows"][0]
        for criterion in ("scope_identity", "compatibility_withdrawal", "redaction_custody"):
            with self.subTest(criterion=criterion):
                cell = row["cells"][criterion]
                evidence = [
                    dict(item, reanchor={"head": revision}) if item["path"] == "Plans/storage-plan.md" else item
                    for item in cell["evidence"]
                ]
                cite, = [item for item in evidence if item["path"] == "Plans/storage-plan.md"]
                pinned = subprocess.check_output(["git", "show", f"{revision}:{cite['path']}"], cwd=REPO)
                self.assertEqual(hashlib.sha256(pinned).hexdigest(), cite["file_sha256"])
                self.assertIn(cite["quote"].encode(), pinned.splitlines()[cite["line_start"] - 1])
                self.assertFalse(_depth_cell_passes(
                    REPO, dict(cell, evidence=evidence), criterion=criterion,
                    event_type=event_type, family_id=row["family_id"],
                ))

    def test_shared_rule_names_both_families(self):
        self.registry()
        path = "Plans/catalog.md"
        shared = "The same replay rule applies to `catalog.install.completed` and `catalog.install.failed`."
        sibling = "The writer retires after checkpointing."
        cite = self.cite(path, f"## Shared replay\n{shared}\n## `catalog.install.failed`\n{sibling}\n")
        self.assertTrue(self.passes(dict(cite, line_start=2, quote=shared)))
        self.assertFalse(self.passes(dict(cite, line_start=4, quote=sibling)))

    def test_related_event_does_not_own_the_rule(self):
        self.registry()
        related = "Retain the receipt even when preceded by `catalog.install.failed`."
        sibling = "Only `catalog.install.failed` retains a failure receipt."
        cite = self.cite("Plans/catalog.md", f"## Catalog install custody\n{related}\n{sibling}\n"
                         "## `catalog.install.completed`\nKeep the completion receipt.\n")
        self.assertTrue(self.passes(dict(cite, line_start=2, quote=related)))
        self.assertFalse(self.passes(dict(cite, line_start=3, quote=sibling)))

    def historical_oracle_passes(self, revision, *, reanchor=None):
        event_type = "browser.program.completed"
        script_path = "scripts/pm_s4b_browser_events.py"
        digest = "65528f01c62c5f1fd25e906122c820a61febe5748811fb669846656b2d7de8a0"
        self.assertNotEqual(hashlib.sha256((REPO / script_path).read_bytes()).hexdigest(), digest)
        oracle = {"path": script_path, "file_sha256": digest}
        if reanchor:
            oracle["reanchor"] = {"head": reanchor}
        cell = {"status": "PASS", "evidence": [{"path": "Plans/Automated_Testing_System.md"}, oracle]}
        return _depth_cell_passes(
            REPO, cell, criterion="positive_negative_oracles", event_type=event_type,
            family_id="event-family-browser-program-completed", assessment_revision=revision,
        )

    def test_historical_oracle_rejects_a_tree_object(self):
        commit = "45b4ccf25270c486dbc682805cd455ce4ca25fb0"
        tree = subprocess.check_output(["git", "rev-parse", f"{commit}^{{tree}}"], cwd=REPO).decode().strip()
        self.assertTrue(self.historical_oracle_passes(commit))
        self.assertFalse(self.historical_oracle_passes(tree))

    def test_stale_oracle_hint_falls_back_to_assessment_commit(self):
        commit = "45b4ccf25270c486dbc682805cd455ce4ca25fb0"
        stale = "283c9d42e8761e72e59c535961e364bc57cc32fb"
        self.assertFalse(self.historical_oracle_passes(stale))
        self.assertTrue(self.historical_oracle_passes(commit, reanchor=stale))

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
