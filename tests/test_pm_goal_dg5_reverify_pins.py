from __future__ import annotations

import importlib.util
import json
import pickle
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_goal_dg5_closure as closure

SPEC = importlib.util.spec_from_file_location("pm_goal_dg5_reverify", ROOT / "scripts/pm_goal_dg5_reverify.py")
assert SPEC is not None and SPEC.loader is not None
reverify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reverify)

IDENT = "dg5:278d726cbf1351e6"
# ca-recheck-013's own recorded pin (the closure module every archived CA report walked with).
ARCHIVE_ADAPTER_SHA256 = "488cf47552bb5636c1344db8589e30196f3d1accb962fc39bb46d1bba3da063a"


def report(adapter_sha256, crawl_sha256, covered=True):
    return (Path("ca-recheck-013.json"),
            dict(dg5_adapter_sha256=adapter_sha256,
                 closure_tool="scripts/pm_goal_go_schema_closure.py",
                 closure_tool_sha256=reverify.file_sha256(closure.go.__file__),
                 from_dump=dict(path="cancelled-ca3f.pkl", sha256=crawl_sha256),
                 roots={IDENT: dict(clauses={})} if covered else {}))


class ReverifyPinsTest(unittest.TestCase):
    def setUp(self):
        self.used = dict(dg5_adapter_sha256=reverify.file_sha256(closure.__file__),
                         closure_tool_sha256=reverify.file_sha256(closure.go.__file__),
                         from_dump_sha256="a" * 64)

    def test_another_closure_module_is_refused_not_judged(self):
        refusals = reverify.pin_refusals(reverify.report_pins([report(ARCHIVE_ADAPTER_SHA256, "a" * 64)], IDENT),
                                  self.used)
        self.assertEqual([(r["pin"], r["declared"]) for r in refusals],
                         [("dg5_adapter_sha256", ARCHIVE_ADAPTER_SHA256)])

    def test_another_crawl_is_refused_not_judged(self):
        refusals = reverify.pin_refusals(
            reverify.report_pins([report(self.used["dg5_adapter_sha256"], "b" * 64)], IDENT), self.used)
        self.assertEqual([r["pin"] for r in refusals], ["from_dump_sha256"])

    def test_matching_pins_judge_the_root(self):
        self.assertEqual(reverify.pin_refusals(
            reverify.report_pins(
                [report(self.used["dg5_adapter_sha256"], self.used["from_dump_sha256"])], IDENT), self.used), [])

    def test_a_report_without_the_root_declares_no_pin(self):
        pins = reverify.report_pins([report(ARCHIVE_ADAPTER_SHA256, "a" * 64, covered=False)], IDENT)
        self.assertEqual(pins, [])

    def test_reverify_records_the_refusal_and_no_failure(self):
        with tempfile.TemporaryDirectory(prefix="dg5-reverify-pins-") as work:
            dump = Path(work) / "dump.pkl"
            # The refusal is decided before the dump is walked, so the dump carries no roots at all.
            dump.write_bytes(pickle.dumps(dict(roots={})))
            input_report = Path(work) / "ca-recheck-013.json"
            input_report.write_text(json.dumps(report(ARCHIVE_ADAPTER_SHA256, "a" * 64)[1]))
            out = Path(work) / "out.json"
            self.assertEqual(reverify.reverify(dump, [input_report], out), 0)
            refused = json.loads(out.read_text())["roots"][IDENT]
            self.assertIn("refusal", refused)
            self.assertEqual(refused["verify"]["failed"], 0)
            self.assertNotIn("error", refused)


if __name__ == "__main__":
    unittest.main()
