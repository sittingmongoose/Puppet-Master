"""Focused regressions for the date-time mutation replay harness."""
import collections
from contextlib import redirect_stderr, redirect_stdout
import copy
import errno
import io
import json
import multiprocessing
import os
from pathlib import Path
import pickle
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

import pm_event_datetime_admission_checks as admission
import pm_event_datetime_mutations as replay
import pm_event_datetime_selfcheck as checks
import pm_event_datetime as dt
import pm_event_datetime_inventory as inventory
import pm_event_datetime_value_probe as probe
import pm_tree_reads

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

    def test_a_scratch_tree_keeps_the_committed_selection(self):
        context = checks.Context()
        self.addCleanup(context.close)
        inventory.resource_selections.cache_clear()
        self.addCleanup(inventory.resource_selections.cache_clear)
        selected = inventory._resource_selections
        with patch.object(inventory, "_resource_selections", side_effect=lambda root, text: (
                {"committed": {}} if Path(root) == context.root.resolve() else selected(root, text))) as validated:
            committed = inventory.resource_selections()
            self.assertTrue(checks.CHECKS["datetime_unit_resource_selections_refuses_invalid_inventory"](context))
            self.assertEqual(inventory.resource_selections(), committed)
        self.assertEqual(validated.call_count, 2)

    def test_resource_selection_refusal_answers_only_for_its_own_tree(self):
        import pm_event_datetime_inventory as inventory
        with tempfile.TemporaryDirectory() as temporary:
            refused, other = Path(temporary) / "refused", Path(temporary) / "other"
            for root in (refused, other):
                (root / "Plans").mkdir(parents=True)
                checks.write(root, inventory.INVENTORY_SCHEMA, (checks.ROOT / inventory.INVENTORY_SCHEMA).read_bytes())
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

    def test_a_selection_answers_only_for_the_files_it_was_made_from(self):
        context = checks.Context()
        self.addCleanup(context.close)
        row = context.row(*checks.REVIEWED)
        root = checks._inventory_root(context, [row])
        checks.write(root, inventory.INVENTORY, checks._inventory(context, [row]))
        inventory.resource_selections.cache_clear()
        self.addCleanup(inventory.resource_selections.cache_clear)
        with patch.object(inventory, "ROOT", root), patch.object(
                inventory, "_resource_selections", wraps=inventory._resource_selections) as made:
            selected = inventory.resource_selections()
            self.assertEqual(inventory.resource_selections(), selected)
            self.assertEqual(made.call_count, 1)
            for path, changed in ((row["path"], {}), (inventory.INVENTORY_SCHEMA, {"type": "array"}),
                                  (probe.BATTERY, {}), (probe.ROLES, [])):
                with self.subTest(path=path):
                    committed = (root / path).read_bytes()
                    checks.write(root, path, changed)
                    with self.assertRaisesRegex(inventory.DatetimeAdmissionError, "datetime_inventory_invalid"):
                        inventory.resource_selections()
                    (root / path).write_bytes(committed)
                    self.assertEqual(inventory.resource_selections(), selected)

    def test_a_repeated_selection_reads_no_unchanged_file_again(self):
        context = checks.Context()
        self.addCleanup(context.close)
        row = context.row(*checks.REVIEWED)
        root = checks._inventory_root(context, [row])
        checks.write(root, inventory.INVENTORY, checks._inventory(context, [row]))
        inventory.resource_selections.cache_clear()
        self.addCleanup(inventory.resource_selections.cache_clear)
        with patch.object(inventory, "ROOT", root), patch.object(pm_tree_reads, "SETTLED_AFTER_NS", 0):
            selected = inventory.resource_selections()
            inventory.resource_selections()
            with patch.object(Path, "read_bytes", autospec=True, side_effect=Path.read_bytes) as reads:
                self.assertEqual(inventory.resource_selections(), selected)
            self.assertEqual([str(call.args[0].relative_to(root)) for call in reads.call_args_list], [])

    def test_a_check_leaves_none_of_its_scratch_trees(self):
        context = checks.Context()
        self.addCleanup(context.close)
        earlier, made = context.scratch(), []

        def check(context):
            made.extend(context.scratch() for _ in range(2))
            self.assertTrue(all(root.is_dir() for root in made))
            raise ValueError("a failing check")
        with patch.dict(checks.CHECKS, {"makes_trees": check}):
            self.assertEqual(checks.run_check("makes_trees", context), "exception:ValueError")
        self.assertEqual([root.exists() for root in (earlier, *made)], [True, False, False])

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


def _exact_answer(answer):
    return pickle.dumps(json.loads(json.dumps(answer)))


class SharedWork(unittest.TestCase):
    uri = "https://puppetmaster.local/Plans/a.json"
    other = "https://puppetmaster.local/Plans/b.json"
    row = {"path": "Plans/a.json", "origin": "json", "pointer": "/$defs/m", "resource_pointer": ""}
    stamp = {"type": "string", "format": "date-time"}

    def setUp(self):
        self.context = checks.Context()
        self.addCleanup(self.context.close)
        probe._PROBED.clear()
        self.addCleanup(probe._PROBED.clear)

    def source(self, value, **definitions):
        return {"$schema": checks.D202012, "$id": self.uri, "$defs": {
            "m": {**checks.BASIC, "additionalProperties": value}, **definitions}}

    def answer(self, document, root, roles=None):
        return probe.wildcard_probe(self.row, copy.deepcopy(document), root, checks._seeded(self.context, roles or {}))

    def first_answer(self, *args):
        remembered, probe._PROBED = probe._PROBED, {}
        try:
            return self.answer(*args)
        finally:
            probe._PROBED = remembered

    def assert_answers_for_its_own_source(self, before, after):
        self.answer(*before)
        fresh = self.first_answer(*after)
        self.assertNotEqual(_exact_answer(self.first_answer(*before)), _exact_answer(fresh))
        self.assertEqual(_exact_answer(self.answer(*after)), _exact_answer(fresh))

    def test_unchanged_source_is_measured_once(self):
        document, root = self.source(checks.SAFE), self.context.scratch()
        with patch.object(dt, "_closed_datetime_graph", wraps=dt._closed_datetime_graph) as measured:
            first = self.answer(document, root)
            second = self.answer(document, root)
        self.assertEqual(_exact_answer(first), _exact_answer(second))
        self.assertEqual(measured.call_count, 1)

    def test_a_changed_map_is_measured_again(self):
        root = self.context.scratch()
        self.assert_answers_for_its_own_source((self.source(checks.SAFE), root), (self.source(self.stamp), root))

    def test_a_reordered_map_is_measured_again(self):
        root = self.context.scratch()
        fields = {"schema_id": {"const": "x"}, "state": {"enum": ["y"]}}
        maps = [self.source(checks.SAFE) for _ in range(2)]
        maps[0]["$defs"]["m"].update(properties=fields, allOf=[{}], required=["state"])
        maps[1]["$defs"]["m"].update(properties=dict(reversed(fields.items())), allOf=[{}], required=["state"])
        self.assertEqual(maps[0], maps[1])
        orders = []
        for document in maps:
            evidence, _ = self.answer(document, root)
            orders.append([list(result["context"]) for result in evidence["results"] if "context" in result])
        self.assertTrue(orders[0])
        self.assertEqual([order[::-1] for order in orders[0]], orders[1])

    def test_a_changed_referenced_file_is_measured_again(self):
        roots = [self.context.scratch() for _ in range(2)]
        for root, value in zip(roots, (checks.SAFE, self.stamp)):
            checks.write(root, "Plans/b.json", {"$schema": checks.D202012, "$id": self.other, **value})
        document = self.source({"$ref": self.other})
        self.assert_answers_for_its_own_source((document, roots[0]), (document, roots[1]))

    def test_a_changed_same_file_resource_is_measured_again(self):
        root, row = self.context.scratch(), dict(self.row, pointer="/schemas/a/$defs/m", resource_pointer="/schemas/a")
        banks = [{"schemas": {"a": self.source({"$ref": self.other}),
                              "b": {"$schema": checks.D202012, "$id": self.other, **value}}}
                 for value in (checks.SAFE, self.stamp)]
        with patch.object(self, "row", row):
            self.assert_answers_for_its_own_source((banks[0], root), (banks[1], root))

    def test_a_reference_that_moves_into_the_file_is_measured_again(self):
        root, row = self.context.scratch(), dict(self.row, pointer="/schemas/a/$defs/m", resource_pointer="/schemas/a")
        checks.write(root, "Plans/b.json", {"$schema": checks.D202012, "$id": self.other, **checks.SAFE})
        outside = {"schemas": {"a": self.source({"$ref": self.other})}}
        inside = copy.deepcopy(outside)
        inside["schemas"]["b"] = {"$schema": checks.D202012, "$id": self.other, **checks.SAFE}
        with patch.object(self, "row", row):
            self.assert_answers_for_its_own_source((outside, root), (inside, root))

    def test_a_changed_review_context_is_measured_again(self):
        root, key = self.context.scratch(), ("Plans/a.json", "json", "/$defs/m")
        document = self.source(checks.SAFE)
        self.assert_answers_for_its_own_source(
            (document, root, {key: {"sibling_contexts": [{"state": "one"}]}}),
            (document, root, {key: {"sibling_contexts": [{"state": "two"}]}}))

    def test_a_changed_battery_is_measured_again(self):
        root, document = self.context.scratch(), self.source({"const": "2026-01-02T03:04:05Z"})
        battery = json.loads((self.context.root / probe.BATTERY).read_text())
        added = dict(battery["samples"][0], value="2026-01-02T03:04:05Z")
        samples = [s for s in battery["samples"] if s["value"] != added["value"]]
        answers = []
        for chosen in (samples, [added, *samples]):
            checks.write(root, probe.BATTERY, {**battery, "samples": chosen})
            answers.append(probe.wildcard_probe(self.row, document, root, {("reviewed_wildcard_roles",): {}})[0])
        self.assertEqual([answer["results"][0]["accepted"] for answer in answers], [0, 1])

    def test_a_caller_cannot_change_what_the_next_caller_reads(self):
        document, root = self.source(checks.SAFE), self.context.scratch()
        expected = _exact_answer(self.answer(document, root))
        for _ in range(2):
            evidence, citations = self.answer(document, root)
            evidence["results"].clear()
            citations.clear()
        self.assertEqual(_exact_answer(self.answer(document, root)), expected)

    def test_a_refusal_is_raised_by_every_probe_of_its_source(self):
        document, root = self.source({"$ref": "https://example.invalid/x.json"}), self.context.scratch()
        for _ in range(2):
            with self.assertRaises(Exception) as caught:
                self.answer(document, root)
            self.assertIn("source reference is not an offline Plans resource: https://example.invalid/x.json",
                          [str(error) for error in checks._chain(caught.exception)])

    def test_a_changed_checker_never_reads_an_intact_answer(self):
        document, root = self.source(checks.SAFE), self.context.scratch()
        intact = self.answer(document, root)[0]
        self.assertTrue(intact["all_refused"])
        sources = replay._sources()
        name = "pm_event_datetime_value_probe"
        text, file = sources[name]
        line = '    all_refused = all(r["accepted"] == 0 for r in results)\n'
        self.assertEqual(text.count(line), 1)
        changed = compile(text.replace(line, "    all_refused = False\n"), file, "exec")
        with replay.installed(name, changed, sources):
            import pm_event_datetime_value_probe as installed
            self.assertIsNot(installed, probe)
            self.assertEqual(installed._PROBED, {})
            answer = installed.wildcard_probe(self.row, copy.deepcopy(document), root, checks._seeded(self.context, {}))[0]
        self.assertFalse(answer["all_refused"])
        self.assertEqual(_exact_answer(self.answer(document, root)[0]), _exact_answer(intact))

    def test_an_object_reader_that_stops_early_loses_members_of_an_ordinary_object(self):
        name, key = "pm_event_datetime_inventory", "data:walk_domain:datetime_inventory:_unique_object:walk_first pairs#1"
        sources = replay._sources()
        text, file = sources[name]
        point, = (point for point in replay.mutation_points(text, name) if point["key"] == key)
        ordinary = '{"a": 1, "b": 2}'
        self.assertEqual(inventory.decoded_documents(ordinary), [("json", {"a": 1, "b": 2})])
        with replay.installed(name, replay.point_code(text, file, point), sources):
            import pm_event_datetime_inventory as changed
            self.assertEqual(changed.decoded_documents(ordinary), [("json", {"a": 1})])

    def rows_of_one_resource(self):
        path, bank = "Plans/bank.json", {"a": self.source({}), "b": {"$id": self.other, "type": "string"}}
        bank["a"]["$defs"] = {name: {"title": name, "properties": {"observed_at_utc": {"$ref": self.other}}}
                              for name in ("one", "two", "three")}
        root = checks._inventory_root(self.context, [], files=[(path, bank)])
        return root, checks._projected_rows(self.context, root, [
            checks._scratch_row(path, "/a/$defs/" + name) for name in bank["a"]["$defs"]])

    def test_one_validation_reads_the_resources_of_each_document_once(self):
        root, rows = self.rows_of_one_resource()
        with patch.object(inventory, "embedded_resources", wraps=inventory.embedded_resources) as read:
            self.assertEqual(checks._validate(self.context, rows, root=root), [])
        self.assertEqual(read.call_count, 1)

    def test_one_validation_fingerprints_each_resource_once(self):
        root, rows = self.rows_of_one_resource()
        self.assertEqual(len({row["resource_sha256"] for row in rows}), 1)
        with patch.object(inventory, "digest", wraps=inventory.digest) as taken:
            self.assertEqual(checks._validate(self.context, rows, root=root), [])
        taken_of = [inventory.canonical_digest(call.args[0]) for call in taken.call_args_list]
        self.assertEqual(taken_of.count(rows[0]["resource_sha256"]), 1)

    def test_one_scan_parses_each_markdown_file_once(self):
        fence = "```json\n%s\n```\n"
        named = [{"title": name, "properties": {"observed_at_utc": {"type": "string"}}} for name in ("one", "two")]
        root = self.context.scratch()
        for index, schema in enumerate(named):
            checks.write(root, "Plans/note%d.md" % index, fence % json.dumps({"$id": "urn:%d" % index, **schema}))
        with patch.object(inventory, "_markdown_blocks", wraps=inventory._markdown_blocks) as parsed:
            rows, errors = inventory.scan(root)
        self.assertEqual(errors, [])
        self.assertEqual([(row["path"], row["resource_id"]) for row in rows], [
            ("Plans/note%d.md" % index, "urn:%d" % index) for index in range(len(named))])
        self.assertEqual(parsed.call_count, len(named))

    def bound_value(self, value):
        resource = {"$schema": checks.D202012, "$id": self.uri, "type": "object", "properties": {"state": value}}
        return resource, dt.datetime_validator(resource)

    def test_an_unchanged_resource_is_fingerprinted_once(self):
        _, validator = self.bound_value({"enum": ["open"]})
        self.assertTrue(validator.is_valid({"state": "open"}))
        with patch.object(inventory.hashlib, "sha256", wraps=inventory.hashlib.sha256) as hashed:
            self.assertTrue(validator.is_valid({"state": "open"}))
            self.assertFalse(validator.is_valid({"state": "shut"}))
        self.assertEqual(hashed.call_count, 0)

    def test_an_edited_resource_is_refused_after_it_was_verified(self):
        for edit in (lambda state: state["enum"].append("shut"), lambda state: state.update(enum=["shut"]),
                     lambda state: state.clear(), lambda state: state.update(title="new")):
            resource, validator = self.bound_value({"enum": ["open"]})
            self.assertTrue(validator.is_valid({"state": "open"}))
            edit(resource["properties"]["state"])
            with self.assertRaises(Exception) as caught:
                validator.is_valid({"state": "open"})
            self.assertIn("datetime_schema_changed_after_admission",
                          [getattr(error, "reason", None) for error in checks._chain(caught.exception)])

    def test_equal_content_of_another_type_has_its_own_fingerprint(self):
        values = [{"a": 1}, {"a": True}, {"a": 1.0}, {"a": "1"}, {"a": None}, {"a": [1]}]
        self.assertEqual(len({inventory.digest(value) for value in values}), len(values))
        self.assertEqual(inventory.digest({"a": 1, "b": 2}), inventory.digest({"b": 2, "a": 1}))

    def test_nodes_of_one_document_share_its_resources(self):
        bank = {name: {"$schema": checks.D202012, "$id": "urn:pm:shared:" + name, "properties": {"v": {"const": name}}}
                for name in ("one", "two", "three")}
        root = self.context.scratch()
        checks.write(root, "Plans/bank.json", bank)
        local = checks.Context(root)
        self.addCleanup(local.close)
        with patch.object(inventory, "embedded_resources", wraps=inventory.embedded_resources) as read:
            for name, resource in bank.items():
                validator = checks._node_validator(local, {
                    "path": "Plans/bank.json", "origin": "json", "pointer": "/" + name, "resource_pointer": "/" + name,
                    "resource_sha256": inventory.digest(resource)})
                self.assertEqual([validator.is_valid({"v": other}) for other in bank], [name == o for o in bank])
        self.assertEqual(read.call_count, 1)

    def test_a_probe_does_not_repeat_a_string_for_each_declared_name(self):
        from jsonschema import Draft202012Validator
        seen = collections.Counter()
        pattern = Draft202012Validator.VALIDATORS["pattern"]

        def counted(validator, value, instance, schema):
            seen[value, instance] += 1
            yield from pattern(validator, value, instance, schema)

        document = self.source({"$ref": "#/$defs/word"}, word={"type": "string", "pattern": "^only this$"})
        with patch.dict(Draft202012Validator.VALIDATORS, pattern=counted):
            evidence, _ = self.answer(document, self.context.scratch())
        self.assertTrue(evidence["all_refused"])
        self.assertGreater(len(seen), 1000)
        self.assertLessEqual(max(seen.values()), 3)

    def test_a_remembering_validator_answers_like_the_stock_one(self):
        from jsonschema import Draft202012Validator, FormatChecker
        schema = {"$defs": {"tree": {"anyOf": [{"type": "string", "minLength": 3}, {"$ref": "#/$defs/list"}]},
                            "list": {"type": "array", "items": {"$ref": "#/$defs/tree"}}, "never": False},
                  "properties": {"a": {"$ref": "#/$defs/tree"}, "b": {"not": {"$ref": "#/$defs/tree"}},
                                 "c": {"oneOf": [{"$ref": "#/$defs/tree"}, {"enum": ["ab", "abc"]}]},
                                 "d": {"$ref": "#/$defs/never"}, "e": {"format": "ipv4"}},
                  "propertyNames": {"maxLength": 1}}
        values = ["ab", "abc", "abcd", ["ab"], ["abc", ["abc"]], 3, None, "127.0.0.1"]
        for formats in (None, FormatChecker()):
            stock = Draft202012Validator(schema, format_checker=formats)
            remembering = probe.once_per_string(Draft202012Validator)(schema, format_checker=formats)
            for name, value in 2 * [(name, value) for name in ("a", "b", "c", "d", "e", "long") for value in values]:
                self.assertEqual(remembering.is_valid({name: value}), stock.is_valid({name: value}), (name, value))

    def test_one_source_text_is_enumerated_once_and_never_shared_for_edits(self):
        text = "LIMITS = (1, 2, 3)\n\n\ndef f(a):\n    if a:\n        raise ValueError('one')\n    return a\n"
        with patch.object(replay.ast, "parse", wraps=replay.ast.parse) as parsed:
            first = replay.mutation_points(text, "pm_event_datetime")
            keys = [point["key"] for point in first]
            for point in first:
                point.clear()
            self.assertEqual([p["key"] for p in replay.mutation_points(text, "pm_event_datetime")], keys)
            calls = parsed.call_count
            other = replay.mutation_points(text.replace("'one'", "'two'"), "pm_event_datetime")
        self.assertTrue(keys)
        self.assertNotEqual([p["key"] for p in other], keys)
        self.assertEqual(calls, 1)

    def test_one_row_is_copied_without_the_rest_of_the_inventory(self):
        rows = self.context.inventory()["nodes"]
        path, pointer = rows[5]["path"], rows[5]["pointer"]
        with patch.object(checks.copy, "deepcopy", wraps=copy.deepcopy) as copied:
            row = self.context.row(path, pointer)
        self.assertEqual([call.args[0] == row for call in copied.call_args_list], [True])
        row["path"] = "changed"
        self.assertEqual(self.context.row(path, pointer), rows[5])


class SharedWitnesses(unittest.TestCase):
    names = ["check_%02d" % index for index in range(40)]
    cases = ["case_%02d" % index for index in range(40)]
    admission_names, freshness_names, integration = ["own"], ["fresh"], ["owner_a", "owner_b"]

    def setUp(self):
        self.parent, self.answered = os.getpid(), []
        self.enterContext(patch.dict(replay._STATE, datetime_cases=dict.fromkeys(self.cases), regression_results=(
            dict.fromkeys([*self.names, *self.admission_names, *self.freshness_names], True))))
        self.witnesses = [
            *("check:" + name for name in self.names), *("case:" + name for name in self.cases),
            *("regression:" + name for name in replay.regression_names()),
            *("integration:" + name for name in self.integration)]

    def replayed(self, faults=(), workers=1, witnesses=None, act=lambda name: None, time_limit=60, always=()):
        sources = replay._sources()
        name = "pm_event_datetime"
        text, file = sources[name]

        def outcome(witness):
            act(witness)
            return witness not in always and (witness not in faults or sys.modules["pm_event_datetime"] is dt)

        def check(name):
            def run(context):
                if name == self.names[3]:
                    self.answered.append(name)
                return outcome("check:" + name)
            return run

        def again(root, *, names=None):
            return {name: outcome("regression:" + name) for name in names or self.names}

        self.answered.clear()
        replay._STATE["workers"] = workers
        with patch.object(checks, "CHECKS", {name: check(name) for name in self.names}), patch.object(
                checks, "run_all", again), patch.object(
                replay, "_committed_selection_answered", lambda: bool(self.answered)), patch.object(
                replay, "run_case", lambda name: outcome("case:" + name)), patch.object(
                admission, "admission_checks", lambda root: {"own": outcome("regression:own")}), patch.object(
                replay, "freshness_checks", lambda root: ({"fresh": outcome("regression:fresh")}, [], {})), patch.object(
                replay, "integration_names", lambda: self.integration), patch.object(
                replay, "_integration_outcomes", lambda: {n: outcome("integration:" + n) for n in self.integration}):
            result = replay.run_mutant(name, lambda: compile(text, file, "exec"), sources, witnesses or self.witnesses,
                                       time_limit=time_limit)
        result.pop("seconds", None)
        return result

    def test_copies_answer_like_one_process(self):
        single = [()] + [(witness,) for witness in (
            "check:check_01", "check:check_30", "case:case_00", "case:case_39", "regression:check_22",
            "regression:own", "regression:fresh", "integration:owner_b")]
        pairs = [("check:check_39", "check:check_12"), ("case:case_02", "regression:own"),
                 ("integration:owner_a", "regression:check_39"), ("regression:own", "regression:check_05")]
        for faults in single + pairs:
            with self.subTest(faults=faults):
                alone = self.replayed(faults)
                self.assertEqual(alone, {"result": "caught" if faults else "survives", "failed": alone["failed"]})
                self.assertEqual(self.replayed(faults, workers=3), alone)

    def test_every_witness_runs_once_and_in_copies_after_the_shared_start(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "log"

            def act(witness):
                with log.open("a") as stream:
                    stream.write("%s %s\n" % (witness, os.getpid() == self.parent))
            self.assertEqual(self.replayed(workers=3, act=act), {"result": "survives", "failed": []})
            ran = [line.split() for line in log.read_text().splitlines()]
        self.assertEqual(sorted(witness for witness, _ in ran), sorted(self.witnesses))
        self.assertEqual([witness for witness, parent in ran if parent == "True"], self.witnesses[:4])

    def in_a_copy(self, witness, action):
        return lambda name: action() if name == witness and os.getpid() != self.parent else None

    def test_a_copy_that_dies_never_counts_as_a_caught_change(self):
        result = self.replayed(workers=2, act=self.in_a_copy("check:check_20", lambda: os._exit(1)))
        self.assertEqual(result["result"], "runner_exception")
        self.assertIn("BrokenProcessPool", result["error"])

    def test_the_time_limit_ends_every_copy_and_its_files(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, TMPDIR=directory):
            result = self.replayed(workers=2, time_limit=2, act=self.in_a_copy("case:case_20", signal.pause))
            self.assertEqual(list(Path(directory).iterdir()), [])
        self.assertEqual(result, {"result": "runner_exception", "error": "MutantTimeout: mutation run exceeded 2 s"})
        self.assertEqual(multiprocessing.active_children(), [])

    def test_a_witness_without_a_part_is_refused(self):
        for witnesses in ([*self.witnesses[:4], "check:gone", "case:case_01"],
                          ["check:check_03", "check:check_05", "case:case_00", "check:check_04"]):
            with self.subTest(witnesses=witnesses):
                result = self.replayed(workers=2, witnesses=witnesses)
                self.assertEqual(result["result"], "runner_exception")
                self.assertIn("order of their families", result["error"])

    def test_a_witness_that_fails_without_the_change_proves_nothing(self):
        for witness in ("check:check_01", "check:check_30", "case:case_39", "regression:own", "integration:owner_b"):
            for workers in (1, 3):
                with self.subTest(witness=witness, workers=workers):
                    self.assertEqual(self.replayed(always=(witness,), workers=workers), {
                        "result": "runner_exception",
                        "error": "ValueError: %s does not pass on the unchanged program either: False" % witness})

    def test_a_witness_that_fails_only_once_proves_nothing(self):
        for witness in ("check:check_30", "case:case_39"):
            for workers in (1, 3):
                with self.subTest(witness=witness, workers=workers), tempfile.TemporaryDirectory() as directory:
                    marker = Path(directory) / "disk_was_full"

                    def full_once(name):
                        if name == witness and not marker.exists():
                            marker.touch()
                            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
                    self.assertEqual(self.replayed(workers=workers, act=full_once), {
                        "result": "runner_exception",
                        "error": "ValueError: %s failed once and passed when it was repeated" % witness})

    def test_an_unknown_family_is_refused_before_anything_runs(self):
        for workers in (1, 2):
            with self.subTest(workers=workers):
                ran = []
                self.assertEqual(self.replayed(workers=workers, witnesses=[*self.witnesses[:6], "bogus:anything"],
                                               act=ran.append), {
                    "result": "runner_exception", "error": "ValueError: unknown witness kind: bogus:anything"})
                self.assertEqual(ran, [])


class OnlyTheChangeIsBlamed(unittest.TestCase):
    scan, battery = "check:datetime_unit_scan_finds_declaration", "check:datetime_unit_battery_committed"

    def judged(self, witness, target="pm_event_datetime_value_probe", old="", new="", time_limit=180):
        sources = replay._sources()
        text, file = sources[target]
        self.assertTrue(not old or text.count(old) == 1)
        result = replay.run_mutant(target, lambda: compile(text.replace(old, new) if old else text, file, "exec"),
                                   sources, [witness], time_limit=time_limit)
        result.pop("seconds", None)
        return result

    def unproven(self, witness, reason):
        return {"result": "runner_exception", "error": "ValueError: %s %s" % (witness, reason)}

    def test_a_failed_witness_runs_on_the_unchanged_program_and_again_on_the_changed_one(self):
        ran = []

        def fails_when_changed(context):
            unchanged = sys.modules["pm_event_datetime_inventory"] is inventory
            ran.append((unchanged, list(checks.CODE)))
            return unchanged
        with patch.dict(checks.CHECKS, {"fails_when_changed": fails_when_changed}):
            self.assertEqual(self.judged("check:fails_when_changed"),
                             {"result": "caught", "failed": ["check:fails_when_changed"]})
        changed = (False, ["pm_event_datetime_value_probe"])
        self.assertEqual(ran, [changed, (True, []), changed])
        self.assertIs(sys.modules["pm_event_datetime_inventory"], inventory)
        self.assertEqual(checks.CODE, {})

    def test_each_run_of_a_failed_witness_has_the_whole_time_limit(self):
        left = []

        def uses_almost_all_of_it(context):
            left.append(signal.getitimer(signal.ITIMER_REAL)[0])
            signal.alarm(30)
            return sys.modules["pm_event_datetime_inventory"] is inventory
        with patch.dict(checks.CHECKS, {"slow": uses_almost_all_of_it}):
            self.assertEqual(self.judged("check:slow"), {"result": "caught", "failed": ["check:slow"]})
        self.assertEqual([seconds > 60 for seconds in left], [True, True, True])

    def test_a_repeat_that_never_ends_is_stopped(self):
        ran = []

        def hangs_when_repeated(context):
            unchanged = sys.modules["pm_event_datetime_inventory"] is inventory
            ran.append(unchanged)
            if len(ran) == 3:
                signal.pause()
            return unchanged
        with patch.dict(checks.CHECKS, {"hangs": hangs_when_repeated}):
            self.assertEqual(self.judged("check:hangs", time_limit=2), {
                "result": "runner_exception", "error": "MutantTimeout: mutation run exceeded 2 s"})
        self.assertEqual(ran, [False, True, False])

    def test_a_full_disk_is_no_catch(self):
        def full(context, *copies, **options):
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        with patch.object(checks.Context, "scratch", full):
            self.assertEqual(self.judged(self.scan), self.unproven(
                self.scan, "does not pass on the unchanged program either: exception:OSError"))
        self.assertEqual(self.judged(self.scan), {"result": "survives", "failed": []})

    def test_a_missing_file_is_a_catch_only_when_the_change_misses_it(self):
        begin = checks.Context.__init__
        with tempfile.TemporaryDirectory() as empty, patch.object(
                checks.Context, "__init__", lambda context, root=None: begin(context, empty)):
            self.assertEqual(self.judged(self.battery), self.unproven(
                self.battery, "does not pass on the unchanged program either: exception:FileNotFoundError"))
        self.assertEqual(self.judged(self.battery), {"result": "survives", "failed": []})
        self.assertEqual(self.judged(self.battery, old=probe.BATTERY, new="scripts/no_such_battery.json"),
                         {"result": "caught", "failed": [self.battery]})

    def test_a_selection_that_failed_once_is_not_remembered_as_a_catch(self):
        for failures, expected in ((1, "failed once and passed when it was repeated"), (2, None)):
            with self.subTest(failures=failures):
                self.addCleanup(inventory.resource_selections.cache_clear)
                inventory.resource_selections.cache_clear()
                left = [OSError(errno.EIO, os.strerror(errno.EIO)) for _ in range(failures)]

                def select(root, text):
                    if left and sys.modules["pm_event_datetime_inventory"] is not inventory:
                        raise left.pop()
                    return {}

                def selects(context):
                    current = sys.modules["pm_event_datetime_inventory"]
                    with patch.object(current, "_resource_selections", select):
                        return current.resource_selections() == {}
                with patch.dict(checks.CHECKS, {"selects": selects}):
                    self.assertEqual(self.judged("check:selects"), self.unproven("check:selects", expected) if expected
                                     else {"result": "caught", "failed": ["check:selects"]})


class FoldersThatStay(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, TMPDIR=folder))
        self.enterContext(patch.object(tempfile, "tempdir", folder))
        remove = checks.shutil.rmtree

        def refuses_busy(path, *args, **options):
            if any(Path(path).rglob("busy")):
                raise OSError(errno.EBUSY, os.strerror(errno.EBUSY), str(path))
            return remove(path, *args, **options)
        self.enterContext(patch.object(checks.shutil, "rmtree", refuses_busy))
        self.enterContext(patch.dict(checks.CHECKS, {"busy": self.leaves_a_busy_folder, "free": self.leaves_a_folder},
                                     clear=True))

    def leaves_a_folder(self, context):
        return context.scratch().is_dir()

    def leaves_a_busy_folder(self, context):
        (context.scratch() / "busy").touch()
        return self.leaves_a_folder(context)

    def test_the_other_checks_are_still_judged(self):
        with self.assertWarnsRegex(UserWarning, r"self-check busy was not judged: could not remove \S+/root1 \(OSError\)$"):
            self.assertEqual(checks.run_all(), {"busy": False, "free": True})

    def test_the_folder_ends_the_run_of_a_change(self):
        sources = replay._sources()
        text, file = sources["pm_event_datetime"]
        for witness, expected in (("check:busy", "runner_exception"), ("check:free", "survives")):
            with self.subTest(witness=witness):
                result = replay.run_mutant("pm_event_datetime", lambda: compile(text, file, "exec"), sources, [witness])
                self.assertEqual(result["result"], expected)
                self.assertEqual("self-check busy was not judged" in result.get("error", ""), witness == "check:busy")

    def test_a_time_out_is_not_hidden_by_the_folder(self):
        def expires(context):
            self.leaves_a_busy_folder(context)
            raise replay.MutantTimeout("expired")
        context = checks.Context()
        with patch.dict(checks.CHECKS, {"expires": expires}), self.assertRaises(replay.MutantTimeout):
            checks.run_check("expires", context)
        context.close()
