import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_dch_git_refusal import check_contracts_script_part  # noqa: E402


class ContractsScriptRefusal(unittest.TestCase):
    def test_a_refused_tree_names_the_git_refusal_for_this_part(self):
        check_contracts_script_part(self, 3)


if __name__ == "__main__":
    unittest.main()
