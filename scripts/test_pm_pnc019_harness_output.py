"""PNC-019 certification harness receipt-path regressions.

Run with ``python3 -B -m unittest discover -s scripts -p test_pm_pnc019_harness_output.py -v``.

The harness accepts ``--output`` for a receipt that may live outside the repository: a scratch
directory, an evidence root, or beside the run that asked for it. Reporting that path used to be a
``ValueError`` from the repository-relative helper, so a passing run exited 1 after writing a
correct receipt. The tests below pin both halves: a path inside the repository stays relative, a
path outside it is reported as resolved, and a passing run that writes outside exits 0.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "pm_pnc019_certification_harness_output_test", ROOT / "scripts/pm-pnc019-certification-harness.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


harness = load_harness()


class HarnessReceiptPath(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.outside = Path(scratch.name) / "receipt.json"

    def test_receipt_path_inside_the_repository_stays_repository_relative(self):
        inside = harness.ROOT / "Plans/.implementation_readiness/pnc019_certification_receipt.json"
        self.assertEqual(harness.rel(inside), "Plans/.implementation_readiness/pnc019_certification_receipt.json")

    def test_receipt_path_outside_the_repository_is_reported_as_resolved(self):
        self.assertFalse(self.outside.resolve().is_relative_to(harness.ROOT))
        self.assertEqual(harness.rel(self.outside), self.outside.resolve().as_posix())

    def test_pass_writing_a_receipt_outside_the_repository_exits_zero(self):
        receipt = {"status": "pass"}
        printed = io.StringIO()
        with mock.patch.object(harness, "certification_preflight_failures", return_value=[]), \
                mock.patch.object(harness.CertificationHarness, "receipt", return_value=receipt), \
                mock.patch.object(harness, "validate_receipt_semantics", return_value=[]), \
                contextlib.redirect_stdout(printed):
            code = harness.cmd_run(argparse.Namespace(output=str(self.outside)))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(printed.getvalue()),
                         {"status": "pass", "receipt_path": self.outside.resolve().as_posix(), "failures": []})
        self.assertEqual(json.loads(self.outside.read_text(encoding="utf-8")), receipt)


if __name__ == "__main__":
    unittest.main()
