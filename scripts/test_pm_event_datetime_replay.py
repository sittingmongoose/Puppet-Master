"""Focused regressions for the date-time mutation replay harness."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pm_event_datetime_admission_checks as admission
import pm_event_datetime_mutations as replay
import pm_event_datetime_selfcheck as checks
import pm_event_datetime as dt

class ReplayCoverage(unittest.TestCase):
    def test_history_replay_includes_profiled_cases(self):
        data = replay._corpus()
        profiled = {c["id"] for c in data["cases"]
                    if c["op"] == "history" and c.get("date_time_profile")}
        self.assertTrue(profiled)
        with patch.object(replay, "regression_names", return_value=[]), patch.object(
                replay, "integration_names", return_value=[]):
            listed = {w.removeprefix("case:") for w in replay.survivor_witnesses() if w.startswith("case:")}
        self.assertEqual(listed & {c["id"] for c in data["cases"] if c["op"] == "history"}, profiled)
        direct = [c for c in data["cases"] if c["id"] in profiled
                  and c.get("original") not in data["historical_envelope_resources"]]
        self.assertTrue(direct)
        self.assertTrue(all(replay.run_case(c["id"]) for c in direct))
        with self.assertRaisesRegex(ValueError, "not a date-time corpus case"):
            replay.run_case("history-current-original")
        self.assertEqual(replay._entry_problems("test", {"witness": "case:" + direct[0]["id"]}, checks), [])

    def test_resource_selection_refusal_is_cached(self):
        import pm_event_datetime_inventory as inventory
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "Plans").mkdir()
            (root / inventory.INVENTORY).write_text(json.dumps({"schema_id": "wrong"}))
            inventory.resource_selections.cache_clear()
            try:
                with patch.object(inventory, "ROOT", root), patch.object(
                        inventory, "validate_inventory", return_value=[{"error": "inventory_schema"}]) as validate:
                    first = second = None
                    try:
                        inventory.resource_selections()
                    except inventory.DatetimeAdmissionError as error:
                        first = error
                    try:
                        inventory.resource_selections()
                    except inventory.DatetimeAdmissionError as error:
                        second = error
                self.assertIsNotNone(first)
                self.assertIs(first, second)
                self.assertEqual(validate.call_count, 1)
            finally:
                inventory.resource_selections.cache_clear()

    def test_run_all_reports_self_check_progress(self):
        seen = []

        def first(context):
            self.assertEqual(seen, [(1, 2, "first")])
            return True

        def second(context):
            self.assertEqual(seen, [(1, 2, "first"), (2, 2, "second")])
            return True

        with patch.dict(checks.CHECKS, {"first": first, "second": second}, clear=True):
            result = checks.run_all(progress=lambda index, total, name: seen.append((index, total, name)))
        self.assertEqual(result, {"first": True, "second": True})
        self.assertEqual(seen, [(1, 2, "first"), (2, 2, "second")])

    def test_cli_prints_self_check_progress(self):
        def self_test(root=None, progress=None):
            progress(1, 2, "selftest_case")
            return {"status": "pass", "checks": 1, "failures": [], "freshness_problems": [], "totals": {}}

        def run_mutations(root=None, *, only=None, time_limit=180, survivor_time_limit=3600, progress=None,
                          self_check_progress=None):
            self_check_progress(2, 2, "mutation_case")
            return {"status": "pass", "totals": {}, "problems": []}

        for argv, function, expected in (
                (["--self-test"], self_test, "self-check 1 of 2 selftest_case"),
                (["--mutations"], run_mutations, "self-check 2 of 2 mutation_case")):
            with self.subTest(argv=argv), patch.object(
                    replay, "self_test" if argv == ["--self-test"] else "run_mutations", function):
                stdout, stderr = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    exit_code = replay.main(argv)
                self.assertEqual(exit_code, 0)
                self.assertIn(expected, stderr.getvalue())

    def test_integration_names_do_not_rerun_regressions(self):
        with patch.dict(replay._STATE, {}, clear=True), patch.object(
                admission, "regression_checks", return_value={"example_regression": True}) as run, patch.object(
                dt, "datetime_validator") as validator:
            validator.return_value.is_valid.return_value = True
            self.assertEqual(replay.regression_names(), ["example_regression"])
            self.assertIn("eventrecord_datetime_valid", replay.integration_names())
            self.assertNotIn("example_regression", replay.integration_names())
            self.assertEqual(run.call_count, 1)
