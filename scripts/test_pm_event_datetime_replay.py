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

    def test_resource_selection_refusal_is_cached_and_raised_fresh(self):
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
                        raise ZeroDivisionError("first caller's own failure")
                    except ZeroDivisionError:
                        try:
                            inventory.resource_selections()
                        except inventory.DatetimeAdmissionError as error:
                            first = error
                    try:
                        inventory.resource_selections()
                    except inventory.DatetimeAdmissionError as error:
                        second = error
                self.assertIsNotNone(first)
                self.assertIsNotNone(second)
                self.assertEqual(first.reason, second.reason)
                self.assertIsNot(first, second)
                self.assertIsNone(second.__context__)
                self.assertEqual(validate.call_count, 1)
            finally:
                inventory.resource_selections.cache_clear()

    def test_resource_selection_refusal_answers_only_for_its_own_tree(self):
        import pm_event_datetime_inventory as inventory
        with tempfile.TemporaryDirectory() as temporary:
            refused, other = Path(temporary) / "refused", Path(temporary) / "other"
            for root in (refused, other):
                (root / "Plans").mkdir(parents=True)
            (refused / inventory.INVENTORY).write_text(json.dumps({"schema_id": "wrong"}))
            (other / inventory.INVENTORY).write_text(json.dumps({"nodes": []}))
            inventory.resource_selections.cache_clear()
            try:
                with patch.object(inventory, "ROOT", refused):
                    with self.assertRaises(inventory.DatetimeAdmissionError):
                        inventory.resource_selections()
                    with patch.object(inventory, "validate_inventory", return_value=[]):
                        (refused / inventory.INVENTORY).write_text(json.dumps({"nodes": []}))
                        self.assertEqual(inventory.resource_selections(), {})
                with patch.object(inventory, "ROOT", other), patch.object(
                        inventory, "validate_inventory", return_value=[]):
                    self.assertEqual(inventory.resource_selections(), {})
            finally:
                inventory.resource_selections.cache_clear()

    def test_unknown_witness_reaches_the_runner_instead_of_the_intact_filter(self):
        self.assertEqual(replay._intact_passing_witnesses(
            ["check:unknown", "check:failed"], {"check:failed": False, "check:passed": True}), ["check:unknown"])
        with self.assertRaisesRegex(ValueError, "unknown self-check"):
            replay.run_witness("check:does_not_exist", checks.Context())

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
            return {"status": "pass", "totals": {}, "intact_failures": [], "intact_errors": [], "problems": []}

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

    def test_mutations_judge_every_witness_family_by_the_intact_run(self):
        target = replay.TARGETS[0]
        points = [
            {"key": "survivor-point", "family": "test", "module": target, "function": "f", "line": 1,
             "action": "true", "text": "x"},
            {"key": "witnessed-point", "family": "test", "module": target, "function": "f", "line": 2,
             "action": "true", "text": "x"},
        ]
        spec = {"schema_id": "test", "generated": {"points": {
                    "survivor-point": {"survives": "reason"},
                    "witnessed-point": {"witness": "regression:intact_failure"}}},
                "mutations": [], "rules": [], "statements": []}

        def intact(root=None, progress=None):
            return {"intact_failure": False, "intact_pass": True}

        def regression_checks(root):
            return checks.run_all(root)

        def run_mutant(module, build, sources, witnesses, *, time_limit=180):
            failed = [witness for witness in witnesses if "intact_failure" in witness]
            if failed:
                return {"result": "caught", "failed": failed[:1], "seconds": 0}
            return {"result": "survives", "failed": [], "seconds": 0}

        def mutation_points(text, module):
            return points if module == target else []

        with patch.dict(replay._STATE, {"datetime_cases": {}, "integration_results": {}}, clear=True), patch.object(
                replay, "integration_names", return_value=[]), patch.object(
                checks, "run_all", side_effect=intact), patch.object(
                admission, "regression_checks", side_effect=regression_checks), patch.object(
                replay, "load_spec", return_value=spec), patch.object(
                replay, "_sources", return_value={name: ("", name) for name in replay.TARGETS}), patch.object(
                replay, "freshness", return_value=({name: [] for name in replay.FRESHNESS_CHECKS}, {})), patch.object(
                replay, "mutation_points", side_effect=mutation_points), patch.object(
                replay, "run_mutant", side_effect=run_mutant):
            result = replay.run_mutations(root=Path("unused"))

        rows = {row["key"]: row for row in result["generated"]}
        self.assertEqual(rows["survivor-point"]["result"], "survives")
        self.assertEqual(rows["witnessed-point"]["result"], "intact_witness_failed")
        self.assertEqual(result["intact_failures"], ["check:intact_failure", "regression:intact_failure"])
        self.assertEqual(result["status"], "fail")
        self.assertFalse(any("declared survivor is now caught" in problem for problem in result["problems"]))
        self.assertFalse(any("did not fail" in problem for problem in result["problems"]))

    def test_integration_family_refusal_still_judges_a_point_by_its_check_witness(self):
        import pm_event_datetime_inventory as inventory
        import pm_event_numbers_corpus as corpus_module
        target = replay.TARGETS[0]
        point = {"key": "refusal-point", "family": "test", "module": target, "function": "f", "line": 1,
                 "action": "true", "text": "x"}
        spec = {"schema_id": "test", "generated": {"points": {"refusal-point": {"witness": "check:passing"}}},
                "mutations": [], "rules": [], "statements": []}

        def integration_checks(*args, **kwargs):
            raise inventory.DatetimeAdmissionError("datetime_inventory_invalid: []")

        def run_mutant(module, build, sources, witnesses, *, time_limit=180):
            self.assertEqual(witnesses, ["check:passing"])
            return {"result": "caught", "failed": ["check:passing"], "seconds": 0}

        with patch.dict(replay._STATE, {"datetime_cases": {}}, clear=True), patch.object(
                checks, "run_all", return_value={"passing": True}), patch.object(
                admission, "regression_checks", return_value={}), patch.object(
                corpus_module, "datetime_integration_checks", side_effect=integration_checks), patch.object(
                replay, "load_spec", return_value=spec), patch.object(
                replay, "_sources", return_value={name: ("", name) for name in replay.TARGETS}), patch.object(
                replay, "freshness", return_value=({name: [] for name in replay.FRESHNESS_CHECKS}, {})), patch.object(
                replay, "run_mutant", side_effect=run_mutant), patch.object(
                replay, "mutation_points", side_effect=lambda text, module: [point] if module == target else []):
            report = replay.run_mutations(root=Path("unused"))

        row = report["generated"][0]
        self.assertEqual(row["result"], "caught")
        self.assertIs(row["witness_failed"], True)
        self.assertEqual(report["status"], "fail")
        self.assertEqual([(error["family"], error["error"]) for error in report["intact_errors"]],
                         [("integration", "exception:DatetimeAdmissionError")])
        self.assertIn("integration:eventrecord_datetime_valid", report["intact_errors"][0]["witnesses"])

    def test_an_integration_runner_exception_is_an_intact_error_not_a_credit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ("Plans", "scripts"):
                (root / name).mkdir()
            with patch.dict(replay._STATE, {"datetime_cases": {}, "regression_results": {}}, clear=True):
                intact = replay._intact_witnesses(root, {})
                self.assertEqual(replay._intact_family_errors(intact),
                                 {"integration": "exception:FileNotFoundError"})
                self.assertEqual(replay._intact_passing_witnesses(
                    ["integration:datetime_inventory_complete_and_classified", "check:unrelated"], intact),
                    ["check:unrelated"])
                self.assertEqual(sorted(name for name, ok in intact.items() if ok is False), [])

    def test_a_survivor_without_an_intact_passing_witness_is_not_judged(self):
        target = replay.TARGETS[0]
        point = {"key": "survivor-point", "family": "test", "module": target, "function": "f", "line": 1,
                 "action": "true", "text": "x"}
        spec = {"schema_id": "test", "generated": {"points": {"survivor-point": {"survives": "reason"}}},
                "mutations": [], "rules": [], "statements": []}

        def run_mutant(module, build, sources, witnesses, *, time_limit=180):
            self.assertEqual(witnesses, [])
            return {"result": "survives", "failed": [], "seconds": 0}

        with patch.dict(replay._STATE, {"datetime_cases": {}}, clear=True), patch.dict(
                checks.CHECKS, {}, clear=True), patch.object(
                checks, "run_all", return_value={}), patch.object(
                admission, "regression_checks", return_value={"__exception__": "exception:StopIteration"}), patch.object(
                replay, "load_spec", return_value=spec), patch.object(
                replay, "_sources", return_value={name: ("", name) for name in replay.TARGETS}), patch.object(
                replay, "freshness", return_value=({name: [] for name in replay.FRESHNESS_CHECKS}, {})), patch.object(
                replay, "run_mutant", side_effect=run_mutant), patch.object(
                replay, "mutation_points", side_effect=lambda text, module: [point] if module == target else []):
            report = replay.run_mutations(root=Path("unused"))

        row = report["generated"][0]
        self.assertEqual(row["result"], "not_judged")
        self.assertEqual([(error["family"], error["error"]) for error in report["intact_errors"]],
                         [("integration", "exception:FileNotFoundError"),
                          ("regression", "exception:StopIteration")])
        self.assertEqual(report["totals"]["not_judged"], 1)
        self.assertEqual(report["status"], "fail")
        self.assertFalse(any("declared survivor is now caught" in problem for problem in report["problems"]))

    def test_integration_names_do_not_rerun_regressions(self):
        with patch.dict(replay._STATE, {}, clear=True), patch.object(
                admission, "regression_checks", return_value={"example_regression": True}) as run, patch.object(
                dt, "datetime_validator") as validator:
            validator.return_value.is_valid.return_value = True
            self.assertEqual(replay.regression_names(), ["example_regression"])
            self.assertIn("eventrecord_datetime_valid", replay.integration_names())
            self.assertNotIn("example_regression", replay.integration_names())
            self.assertEqual(run.call_count, 1)
