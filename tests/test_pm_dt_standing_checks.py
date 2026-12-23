"""Regression checks for the DT checkpoint length mutation."""

import contextlib
import copy
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("dt_standing", SCRIPTS / "pm-dt-standing-checks.py")
assert SPEC is not None and SPEC.loader is not None
standing = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(standing)

FAMILY = "approval.requested"
SCHEMA_PATH = "Plans/dt_event_contracts.schema.json"
DEFINITION = "approval_requested_checkpoint"


def anchor_schema(schema):
    return schema["properties"]["index_read_token"]["properties"]["generation_anchor_sha256"]


class SharedChecksOfTheWholeRunTests(unittest.TestCase):
    def test_the_last_share_and_the_whole_run_do_the_shared_checks_once(self):
        for share, times in (((), 1), ((1, 3), 0), ((3, 3), 1)):
            with self.subTest(share=share), mock.patch.object(standing.dt, "share_of", return_value=[]), \
                 mock.patch.object(standing.dt, "shared_checks") as shared, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(standing.dt.main(*share), 0)
                self.assertEqual(shared.call_count, times)


class SourceConstraintsOfTheLaneValidatorTests(unittest.TestCase):
    def test_a_changed_constraints_file_changes_the_kept_validator(self):
        dt = standing.dt
        declaration = json.loads(dt.CHECKPOINT_CONSTRAINTS.read_text(encoding="utf-8"))
        schema = {"properties": {"index_read_token": declaration["canonical_durable_selector_schema"]}}

        def constraint():
            return dt.lane_validator(schema).schema["properties"]["index_read_token"]

        with tempfile.TemporaryDirectory() as folder:
            constraints = Path(folder) / "constraints.json"
            with mock.patch.object(dt, "CHECKPOINT_CONSTRAINTS", constraints):
                for strict in (declaration["source_constraint_schema"], {"const": "changed"}):
                    constraints.write_text(json.dumps(dict(declaration, source_constraint_schema=strict)), encoding="utf-8")
                    self.assertEqual(constraint(), strict)
                    self.assertIs(dt.lane_validator(schema), dt.lane_validator(copy.deepcopy(schema)))
        self.assertEqual(constraint(), declaration["source_constraint_schema"])


class DateTimeStandingChecksTests(unittest.TestCase):
    def test_standing_ten_preserves_verified_batch_attempt_evidence(self):
        dt = standing.dt
        inputs = dt.checker_inputs()
        name = "tool.invoked"
        contract = next(c for c in inputs["contracts"] if c["event_type"] == name)
        fixture = inputs["fixtures"][name]

        def history_probe():
            history = dt.historical_results(contract, fixture, inputs["schemas"])
            variant = next(v for v in history["variants"] if v["case"] == "batch_child_provider_fallback")
            print(json.dumps({"routed_child": variant["result"], "withdrawn": history["withdrawn"]["result"]}))
            return 0

        for family, withdrawn in ((name, "retained"), (FAMILY, "unavailable")):
            with self.subTest(family=family), mock.patch.object(dt, "main", side_effect=history_probe):
                code, result = standing.run_fault(family, "10", reader_fault="withdrawn")
                self.assertEqual(code, 0)
                self.assertEqual(result, {"routed_child": "retained", "withdrawn": withdrawn})

    def test_standing_five_cuts_effective_checkpoint_max_length(self):
        dt = standing.dt
        contract = next(row for row in dt.first_editions(dt.ROOT / "Plans/dt_event_contracts.json", "families")
                        if row["event_type"] == FAMILY)
        fixture = next(row for row in dt.load("Plans/dt_event_contract_fixtures.json")["families"]
                       if row["event_type"] == FAMILY)
        positive = fixture["checkpoint_cases"][0]
        negative = copy.deepcopy(positive)
        token = negative["proposed"]["index_read_token"]
        token["generation_anchor_sha256"] += "\n"
        negative["context"]["current_token"] = copy.deepcopy(token)
        negative["context"]["verified_prefix"]["index_read_token"] = copy.deepcopy(token)

        def evaluate(case, schema):
            return dt.checkpoint_result(contract, case["previous"], case["proposed"], case["context"], schema)

        schemas = dt.load(SCHEMA_PATH)["$defs"]
        schema = schemas[DEFINITION]
        self.assertEqual(evaluate(positive, schema), "published")
        self.assertEqual(evaluate(negative, schema), "schema_refused")

        def identifier_probes(definitions):
            probes = []
            dt.identifier_checks(contract, fixture, definitions, lambda _, name: probes.append(name))
            return probes

        def checkpoint_probe():
            changed_schemas = dt.load(SCHEMA_PATH)["$defs"]
            changed = changed_schemas[DEFINITION]
            ref = SCHEMA_PATH + "#/$defs/" + DEFINITION
            mirror = next(row["value_schema"] for row in dt.load("Plans/storage_value_registry.json")["families"]
                          if row["value_schema_ref"] == ref)
            expected = dt.checkpoint_source_constraints(schema)
            del anchor_schema(expected)["maxLength"]
            self.assertEqual(changed, expected)
            self.assertEqual(mirror, expected)
            self.assertEqual(identifier_probes(changed_schemas), identifier_probes(schemas))
            self.assertEqual(evaluate(positive, changed), "published")
            print(json.dumps({"coherent_trailing_lf": evaluate(negative, changed)}))
            return 0

        with mock.patch.object(dt, "main", side_effect=checkpoint_probe):
            code, result = standing.run_fault(FAMILY, "5")
        self.assertEqual(code, 0)
        self.assertEqual(result["coherent_trailing_lf"], "published")
        self.assertEqual(dt.load(SCHEMA_PATH)["$defs"][DEFINITION], schema)

    def test_missing_max_length_reports_setup_error_without_checker_run(self):
        dt = standing.dt
        load = dt.load
        schema = load(SCHEMA_PATH)
        effective = dt.checkpoint_source_constraints(schema["$defs"][DEFINITION])
        del anchor_schema(effective)["maxLength"]
        schema["$defs"][DEFINITION] = effective
        with mock.patch.object(dt, "load", side_effect=lambda path: schema if path == SCHEMA_PATH else load(path)), mock.patch.object(
            dt, "main"
        ) as checker:
            code, result = standing.run_fault(FAMILY, "5")
            checker.assert_not_called()
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "not_run")
        self.assertIn("generation_anchor_sha256.maxLength", result["mutation_setup_error"])


if __name__ == "__main__":
    unittest.main()
