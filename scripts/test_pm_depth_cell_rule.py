from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_pnc019_currentness import _depth_cell_passes

REPO = Path(__file__).resolve().parents[1]
ASSESSMENT_PIN = "d40290457bdba327929cb21ac0f7de55131971b7"
STORAGE_PLAN = "Plans/storage-plan.md"
S8_ASSESSMENT = "reports/event-authority-20261124/s8-depth/DEPTH-ASSESSMENT-39.json"
S8_ASSESSMENT_COMMIT = "8321d79d3b5ad9fba50f9b244e1bfb585062ba1c"
S8_REPLACEMENT_COMMIT = "fedc623635baa65d0002cdfa4794c924118b3de8"
CAPTURE_ORACLE_COMMIT = "03a09c66360991e5fb7b5620a84bc85b681e3635"
CAPTURE_ASSESSMENT_COMMIT = "b331a66bd5e5e47e0a60b418eeb6c02f2202ae55"


@lru_cache(maxsize=8)
def historical_file(path, revision=ASSESSMENT_PIN):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=REPO)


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

    def historical_storage_locator(self, event_type, criterion, unit, line=None):
        path = f"reports/event-authority-20261116/admission-merge-2/depth/{event_type}.json"
        row = json.loads(historical_file(path))["rows"][0]
        cell = row["cells"][criterion]
        cite, = [
            item for item in cell["evidence"]
            if item["path"] == STORAGE_PLAN and item["unit"] == unit
            and (line is None or item["line_start"] == line)
        ]
        pinned = historical_file(STORAGE_PLAN)
        self.assertEqual(hashlib.sha256(pinned).hexdigest(), cite["file_sha256"])
        start, end = cite["line_start"], cite["line_end"]
        self.assertIn(cite["quote"].encode(), b"\n".join(pinned.splitlines()[start - 1:end]))
        return dict(cell, evidence=[dict(cite, reanchor={"head": ASSESSMENT_PIN})]), row["family_id"]

    def test_verified_sibling_window_is_refused_at_the_assessment_pin(self):
        event_type = "auth.github.device_code.issued"
        for criterion in ("scope_identity", "compatibility_withdrawal", "redaction_custody"):
            with self.subTest(criterion=criterion):
                cell, family_id = self.historical_storage_locator(event_type, criterion, "SP-670")
                self.assertFalse(_depth_cell_passes(
                    REPO, cell, criterion=criterion, event_type=event_type, family_id=family_id,
                ))

    def check_s8_replacement(self, event_type, criterion, old_unit, old_line, unit, line, phrase):
        assessment = json.loads(historical_file(S8_ASSESSMENT, S8_ASSESSMENT_COMMIT))
        row, = [row for row in assessment["rows"] if row["event_type"] == event_type]
        cell = row["cells"][criterion]
        locator, = cell["evidence"]
        self.assertEqual((locator["path"], locator["unit"]), (STORAGE_PLAN, old_unit))
        self.assertEqual((locator["line_start"], locator["line_end"]), (old_line, old_line))
        pin = assessment["reanchored_at_head"]
        storage = historical_file(STORAGE_PLAN, pin)
        self.assertEqual(hashlib.sha256(storage).hexdigest(), locator["file_sha256"])
        self.assertIn(locator["quote"].encode(), storage.splitlines()[old_line - 1])
        storage = historical_file(STORAGE_PLAN, S8_REPLACEMENT_COMMIT)
        quote = storage.decode().splitlines()[line - 1]
        self.assertIn(phrase, quote)
        replacement = {
            "path": STORAGE_PLAN, "unit": unit, "line_start": line, "line_end": line, "quote": quote,
            "file_sha256": hashlib.sha256(storage).hexdigest(), "reanchor": {"head": S8_REPLACEMENT_COMMIT},
        }
        kwargs = dict(criterion=criterion, event_type=event_type, family_id=row["family_id"], assessment_revision=pin)
        self.assertTrue(_depth_cell_passes(REPO, dict(cell, evidence=[replacement]), **kwargs))
        self.assertFalse(_depth_cell_passes(REPO, cell, **kwargs))

    def test_verified_workflow_cancellation_quote_does_not_prove_goal_blocked_replay(self):
        self.check_s8_replacement(
            "goal.blocked", "replay_idempotency", "SP-310", 31643,
            "SP-429", 56370, "goal.blocked.lifecycle.v1:{D}",
        )

    def test_verified_thread_blocked_quote_is_outside_declared_goal_evidence_unit(self):
        self.check_s8_replacement(
            "goal.evidence_captured", "retention", "SP-431", 35458,
            "SP-431", 56495, "RP-AUTHORITY-INDEFINITE",
        )

    def test_verified_predecessor_assignment_is_a_reference(self):
        event_type = "wizard.deferred_payload.loaded"
        cell, family_id = self.historical_storage_locator(
            event_type, "producer", "Wizard Deferred Payload Loaded Original Custody", line=55445,
        )
        self.assertTrue(_depth_cell_passes(
            REPO, cell, criterion="producer", event_type=event_type, family_id=family_id,
        ))

    def test_verified_shared_group_respects_exceptions_and_scope(self):
        event_type = "brainstorm.plan_synthesized"
        cell, family_id = self.historical_storage_locator(event_type, "transitions", "SP-460", line=37750)
        self.assertTrue(_depth_cell_passes(
            REPO, cell, criterion="transitions", event_type=event_type, family_id=family_id,
        ))
        for event_type in (
            "collaboration.created", "collaboration.started", "collaboration.configuration_changed",
            "wizard.deferred_payload.loaded",
        ):
            with self.subTest(event_type=event_type):
                self.assertFalse(_depth_cell_passes(
                    REPO, cell, criterion="transitions", event_type=event_type,
                    family_id="event-family-" + event_type.replace(".", "-").replace("_", "-"),
                ))

    def test_pinned_capture_oracle_manifest_supplies_the_shared_family(self):
        event_type = "testing.capture.started"
        criterion = "positive_negative_oracles"
        assessment = f"reports/event-authority-20261114/admission-merge-1/depth/{event_type}.json"
        doc = json.loads(historical_file(assessment, CAPTURE_ASSESSMENT_COMMIT))
        row, = doc["rows"]
        self.assertEqual(doc["base_commit"], CAPTURE_ORACLE_COMMIT)
        source = "Plans/Automated_Testing_System.md"
        locator, = [item for item in row["cells"][criterion]["evidence"] if item["path"] == source]
        self.assertEqual((locator["unit"], locator["line_start"], locator["line_end"]), ("ATS-1221", 13199, 13199))
        pinned = historical_file(source, CAPTURE_ORACLE_COMMIT)
        self.assertEqual(hashlib.sha256(pinned).hexdigest(), locator["file_sha256"])
        self.assertIn(locator["quote"].encode(), pinned.splitlines()[13198])
        cell = {"status": "PASS", "evidence": [locator]}
        for family, identifier, expected in (
            (event_type, row["family_id"], True),
            ("plugin.load_failed", "event-family-plugin-load-failed", False),
        ):
            with self.subTest(event_type=family):
                self.assertEqual(_depth_cell_passes(
                    REPO, cell, criterion=criterion, event_type=family, family_id=identifier,
                    assessment_revision=CAPTURE_ORACLE_COMMIT, assessment_source=assessment,
                ), expected)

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
                         "This custody rule applies to `catalog.install.completed`.\n"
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
