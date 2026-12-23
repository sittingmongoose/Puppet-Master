import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_ea_admission_mode import (  # noqa: E402
    PREDECESSOR_CASES,
    run_predecessor_scenarios,
    setUpModule,
    tearDownModule,
)
import pm_ea_admission_mode as admission_mode  # noqa: E402


class PredecessorRowStandingNegatives(unittest.TestCase):
    def test_predecessor_rows_only_through_the_exact_revision_record(self):
        results = run_predecessor_scenarios(admission_mode)
        self.assertEqual(len(results), len(PREDECESSOR_CASES))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
