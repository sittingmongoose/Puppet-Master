import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_ea_admission_mode import (  # noqa: E402
    GOAL_CASES,
    REVISION_SCENARIOS,
    revision_git_refused_code,
    run_goal_scenarios,
    run_revision_scenarios,
    setUpModule,
    tearDownModule,
)
import pm_ea_admission_mode as admission_mode  # noqa: E402


class RevisionModeStandingNegatives(unittest.TestCase):
    def test_every_revision_scenario_has_its_expected_verdict(self):
        results = run_revision_scenarios(admission_mode)
        self.assertEqual(len(results), len(REVISION_SCENARIOS))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_goal_prepared_identity_accepts_only_the_exact_selected_successor(self):
        results = run_goal_scenarios(admission_mode)
        self.assertEqual(len(results), len(GOAL_CASES))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_every_revision_refusal_code_is_reached(self):
        reached = {code for *_, mode, code in REVISION_SCENARIOS if mode == "refused"}
        reached.add(revision_git_refused_code())
        self.assertEqual(reached, set(admission_mode.REVISION_CODES))


if __name__ == "__main__":
    unittest.main()
