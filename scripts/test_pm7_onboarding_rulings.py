#!/usr/bin/env python3
"""Regression tests for onboarding's negative fixture selection."""

import runpy
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parent
CHECK = runpy.run_path(str(SCRIPTS / "pm7-onboarding-rulings-check.py"))["check"]
READ = CHECK.__globals__["read"]
SERVER_FIXTURES = "server_system_contract_fixtures.json"


class OnboardingRulingsTests(unittest.TestCase):
    def test_current_server_fixtures_reach_a_verdict(self):
        result = CHECK()
        self.assertEqual(result["status"], "pass", result["failures"])
        self.assertEqual(result["counts"]["server_system"]["negative"], len(READ(SERVER_FIXTURES)["invalid"]))

    def test_settings_home_negatives_keep_their_base_contract(self):
        verifier = runpy.run_path(str(SCRIPTS / "pm-new-contracts-verify.py"))
        schema = READ("server_system_contracts.schema.json")
        fixtures = READ(SERVER_FIXTURES)
        positive_cases = {case["name"]: case for case in fixtures["valid"]}
        positives = {name: case["value"] for name, case in positive_cases.items()}
        negatives = {case["name"]: case for case in fixtures["invalid"]}

        for suffix in (
            "apply-missing-old_writer_fence_evidence",
            "apply-null-preview_sha256",
            "apply-missing-preview_sha256",
            "promotion-rejects-null-fence",
            "promotion-rejects-unnamed-copy",
        ):
            with self.subTest(case=suffix):
                case = negatives[f"wonder-settings-home-{suffix}"]
                base_name = case["base_valid"]
                base_case = positive_cases[base_name]
                base, _ = verifier["select_definition"](schema, base_case, base_case["value"], require_valid=True)
                value = verifier["materialize_invalid"](case, positives)
                selected, _ = verifier["select_negative_definition"](schema, case, value, {base_name: base})
                self.assertEqual(selected, "settings_home_move_request")

    def test_unbound_ambiguous_negative_fails_with_a_verdict(self):
        fixtures = READ(SERVER_FIXTURES)
        fixtures["invalid"] = [{"name": "ambiguous-without-base", "value": {}}]

        def read_with_unbound_negative(name):
            return fixtures if name == SERVER_FIXTURES else READ(name)

        with patch.dict(CHECK.__globals__, read=read_with_unbound_negative):
            result = CHECK()
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["failures"], [
            f"{SERVER_FIXTURES}: negative ambiguous-without-base: negative_definition_ambiguous",
        ])


if __name__ == "__main__":
    unittest.main()
