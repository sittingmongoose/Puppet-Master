import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_dch_checkpoint_physical_first import REPO, temp_root  # noqa: E402

LANDER_ORDER = ("test_pm_dch_case_expectations.CaseExpectations",
                "test_pm_dch_checkpoint_physical_first.DchCheckpointPhysicalFirstTests."
                "test_authorized_pack_reaches_the_logical_schema_refusal",
                "test_pm_dch_git_refusal")


class SharedProcessCheckout(unittest.TestCase):
    def _scratch(self):
        scratch = Path(tempfile.mkdtemp(prefix="dch-physical-shared-", dir=temp_root()))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        return scratch

    def test_the_shared_scratch_is_under_the_configured_temp_root(self):
        self.assertEqual(temp_root(), self._scratch().parent)

    def test_the_lander_order_passes_in_one_process(self):
        scratch = self._scratch()
        env = dict(os.environ)
        env.update({"TMPDIR": str(scratch), "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory",
                    "GIT_CONFIG_VALUE_0": "*"})
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", *LANDER_ORDER],
                              cwd=str(REPO / "scripts"), capture_output=True, text=True, timeout=7200, env=env)
        self.assertEqual(0, proc.returncode, proc.stderr[-6000:])


if __name__ == "__main__":
    unittest.main()
