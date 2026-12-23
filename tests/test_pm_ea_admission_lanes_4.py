import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_pm_ea_admission_mode as admission_tests


def setUpModule():
    admission_tests.setUpModule()


def tearDownModule():
    admission_tests.tearDownModule()


class LaneAdmissionFunctions(unittest.TestCase):
    def test_every_lane_function_accepts_only_the_record_bound_admission(self):
        admission_tests.check_lane_share(self, 4)


if __name__ == "__main__":
    unittest.main()
