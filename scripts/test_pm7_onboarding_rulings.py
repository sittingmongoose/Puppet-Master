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

    def test_unbound_ambiguous_negative_fails_with_a_verdict(self):
        fixtures = READ(SERVER_FIXTURES)
        fixtures["invalid"].append({"name": "ambiguous-without-base", "value": {}})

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
