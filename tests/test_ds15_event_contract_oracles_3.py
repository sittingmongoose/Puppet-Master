import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_shared_runtime_storage_contracts as storage_tests


class Ds15EventContractOracles(unittest.TestCase):
    def test_semantic_numeric_and_migration_oracles_of_this_part(self):
        storage_tests.check_ds15_part(self, 3)


if __name__ == "__main__":
    unittest.main()
