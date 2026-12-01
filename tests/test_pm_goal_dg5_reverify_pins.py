from __future__ import annotations

import hashlib
import importlib.util
import json
import pickle
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_goal_dg5_closure as closure

SPEC = importlib.util.spec_from_file_location("pm_goal_dg5_reverify", ROOT / "scripts/pm_goal_dg5_reverify.py")
assert SPEC is not None and SPEC.loader is not None
reverify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reverify)

IDENT = "dg5:278d726cbf1351e6"


def sha(path):
    """sha256 of a file, computed here so the end-to-end case needs no tool helper (T314)."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
# ca-recheck-013's own recorded pin (the closure module every archived CA report walked with).
ARCHIVE_ADAPTER_SHA256 = "488cf47552bb5636c1344db8589e30196f3d1accb962fc39bb46d1bba3da063a"
ARCHIVE_CLOSURE_SHA256 = "9a07455a5d59618108d4c45904e6205cd0ad0fc9542c677bb2829ed2d8e7e1d4"
ARCHIVE_GO2_SHA256 = "d8076347472ff40e2e6f210f74d0209f9f594f8e4cdcf550fd5d7b8b73e10085"
ARCHIVE_COMMON_SHA256 = "cd08c2c5666643e576a319ca3b1cbd677761039f63d3146ef09f36ed055c7bd5"
# The lane's version-2 crawl pin for that run: the stock referencing crawl it replaced, and
# the pin implementation it installed over it (base_identity.crawl_pin in the sidecar).
ARCHIVE_CRAWL_PIN = {
    "pin_sha256": "2cdf10a5e9e0ab100cbab240e0a0553590507b7efbd20a4665e295b05e13d061",
    "replaced_crawl_sha256": "5e1c0ae6a839b8ea62219a270f5b76ad87a4b2fcd91c7f79f6a15f87fe30d700",
    "version": 2,
}


def report(adapter_sha256, crawl_sha256, covered=True):
    return (Path("ca-recheck-013.json"),
            dict(dg5_adapter_sha256=adapter_sha256,
                 closure_tool="scripts/pm_goal_go_schema_closure.py",
                 closure_tool_sha256=sha(closure.go.__file__),
                 from_dump=dict(path="cancelled-ca3f.pkl", sha256=crawl_sha256),
                 roots={IDENT: dict(clauses={})} if covered else {}))


def archived_report(dump_sha256, crawl_sha256=None):
    """The published ca-recheck-013 report, as its own end check wrote it."""
    return {
        "calls": 22223,
        "closure_tool": "scripts/pm_goal_go_schema_closure.py",
        "closure_tool_sha256": ARCHIVE_CLOSURE_SHA256,
        "collection_failures": [],
        "dg5_adapter_sha256": ARCHIVE_ADAPTER_SHA256,
        "family": "goal.cancelled",
        "from_dump": {"path": "cancelled-ca3f.pkl", "sha256": crawl_sha256 or dump_sha256},
        "method": "C12-DG5 schema clause closure over every DG owner root the five families' "
                  "complete calls validate.",
        "mode": "close",
        "native_execution": "NOT_RUN",
        "roots": {IDENT: {"clauses": {}, "counts": {"KILLED": 24}, "refused": 135,
                          "verify": {"controls_checked": 2, "failed": 0, "failures": [], "passed": 34,
                                     "unverifiable": 0}}},
        "seconds": 8.9,
        "shard": "0/1",
        "source": "pm_goal_dg5_ca",
        "totals": {"COVERED_BY_CONST": 1, "COVERED_LATER": 10, "KILLED": 24,
                   "SELECTOR_OR_NEGATED": 5, "UNREACHABLE": 1},
        "uncovered": [],
    }


def archived_sidecar(dump_sha256):
    """The published ca-recheck-013 resume sidecar, with its version-2 crawl pin."""
    return {
        "base_identity": {
            "crawl_pin": dict(ARCHIVE_CRAWL_PIN),
            "dump_sha256": dump_sha256,
            "hashseed": "0",
            "tools": {"pm_goal_dg5_closure.py": ARCHIVE_ADAPTER_SHA256,
                      "pm_goal_go2_closure.py": ARCHIVE_GO2_SHA256,
                      "pm_goal_go_schema_closure.py": ARCHIVE_CLOSURE_SHA256,
                      "pm_goal_oracle_common.py": ARCHIVE_COMMON_SHA256},
            "wrapper_sha256": "6e84d0fe87365c922654c583878bbe81ec56fd27c6eda6a666bb481e9475fdca",
        },
        "crawl_pin_stats": {"crawls": 6, "replaced_entries": 112, "rounds_max": 2, "unified_groups": 78},
        "sessions": [],
    }


class ReverifyPinsTest(unittest.TestCase):
    def setUp(self):
        self.used = dict(dg5_adapter_sha256=sha(closure.__file__),
                         closure_tool_sha256=sha(closure.go.__file__),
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

    def test_a_sidecar_crawl_pin_this_process_has_not_installed_is_refused(self):
        stock = dict(version=None, pin_sha256=None, source_sha256=ARCHIVE_CRAWL_PIN["replaced_crawl_sha256"])
        refusals = reverify.pin_refusals(
            [dict(report="ca-recheck-013.json", crawl_pin=dict(ARCHIVE_CRAWL_PIN))], self.used, stock)
        self.assertEqual([r["pin"] for r in refusals], ["crawl_pin"])
        self.assertEqual(refusals[0]["declared"], ARCHIVE_CRAWL_PIN)

    def test_the_report_s_crawl_pin_binds_the_walk(self):
        installed = dict(version=2, pin_sha256=ARCHIVE_CRAWL_PIN["pin_sha256"],
                         source_sha256="b" * 64)
        self.assertEqual(reverify.pin_refusals(
            [dict(report="ca-recheck-013.json", crawl_pin=dict(ARCHIVE_CRAWL_PIN))], self.used, installed), [])

    def test_a_sidecar_tool_pin_difference_is_refused(self):
        refusals = reverify.pin_refusals(
            [dict(report="ca-recheck-013.json",
                  tools={"pm_goal_dg5_closure.py": ARCHIVE_ADAPTER_SHA256, "unknown_tool.py": "c" * 64})],
            dict(self.used, tools={"pm_goal_dg5_closure.py": "d" * 64}))
        self.assertEqual([r["pin"] for r in refusals], ["tools:pm_goal_dg5_closure.py"])

    def test_the_loaded_closure_module_must_provide_the_walk(self):
        with mock.patch.object(reverify, "c", types.SimpleNamespace(go=object())):
            self.assertEqual(reverify.verifier_gaps(),
                             ["_rebuild_plain", "closure_validator", "agree", "_clause_inventory",
                              "_clause_inventory_pin", "verify_witnesses"])
            text = reverify.refusal_text([dict(report=None, pin="verifier",
                                               missing=reverify.verifier_gaps())])
        self.assertIn("_clause_inventory", text)
        self.assertIn("cannot establish a verifier compatible with the report", text)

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

    def test_the_archived_report_is_refused_end_to_end(self):
        """The published ca-recheck-013 report, sidecar and dump shape, end to end.

        The report and its sidecar agree with each other; this process neither has the
        closure module the report walked with nor installed the crawl pin the sidecar
        records, so the root is refused before the walk and never judged (T314).
        """
        with tempfile.TemporaryDirectory(prefix="dg5-reverify-archive-") as work:
            dump = Path(work) / "cancelled-ca3f.pkl"
            dump.write_bytes(pickle.dumps(dict(roots={IDENT: dict()})))
            dump_sha256 = sha(dump)
            input_report = Path(work) / "ca-recheck-013.json"
            input_report.write_text(json.dumps(archived_report(dump_sha256), indent=1, sort_keys=True))
            Path(str(input_report) + ".resume.json").write_text(
                json.dumps(archived_sidecar(dump_sha256), indent=1, sort_keys=True))
            out = Path(work) / "out.json"
            self.assertEqual(reverify.reverify(dump, [input_report], out), 0)
            refused = json.loads(out.read_text())["roots"][IDENT]
            pins = [r["pin"] for r in refused["refused_pins"]]
            self.assertIn("refusal", refused)
            self.assertEqual(refused["verify"]["failed"], 0)
            self.assertNotIn("error", refused)
            self.assertIn("dg5_adapter_sha256", pins)
            self.assertIn("crawl_pin", pins)
            self.assertIn("the report was verified at another module or on another crawl", refused["refusal"])

    def test_matching_pins_without_the_walk_api_refuse_instead_of_crashing(self):
        """The reviewer's case: every pin matches and the module still cannot be walked.

        Loading the four byte-matching historical modules made all three checks match, and
        the walk then raised AttributeError on a function that module does not have. The
        refusal now comes first and names the missing API.
        """
        with tempfile.TemporaryDirectory(prefix="dg5-reverify-verifier-") as work:
            dump = Path(work) / "cancelled-ca3f.pkl"
            dump.write_bytes(pickle.dumps(dict(roots={IDENT: dict()})))
            dump_sha256 = sha(dump)
            input_report = Path(work) / "ca-recheck-013.json"
            input_report.write_text(json.dumps(archived_report(dump_sha256), indent=1, sort_keys=True))
            Path(str(input_report) + ".resume.json").write_text(
                json.dumps(archived_sidecar(dump_sha256), indent=1, sort_keys=True))
            out = Path(work) / "out.json"
            # As if this process had loaded the report's own modules and installed its crawl pin.
            same_pins = {"dg5_adapter_sha256": ARCHIVE_ADAPTER_SHA256,
                         "closure_tool_sha256": ARCHIVE_CLOSURE_SHA256,
                         "from_dump_sha256": dump_sha256,
                         "tools": dict(archived_sidecar(dump_sha256)["base_identity"]["tools"])}
            pinned = dict(version=2, pin_sha256=ARCHIVE_CRAWL_PIN["pin_sha256"], source_sha256="b" * 64)
            stub = types.SimpleNamespace(go=types.SimpleNamespace(__file__=str(dump)))
            with mock.patch.object(reverify, "used_pins", lambda path: same_pins), \
                    mock.patch.object(reverify, "used_crawl", lambda: pinned), \
                    mock.patch.object(reverify, "c", stub):
                self.assertEqual(reverify.reverify(dump, [input_report], out), 0)
            refused = json.loads(out.read_text())["roots"][IDENT]
            self.assertEqual([r["pin"] for r in refused["refused_pins"]], ["verifier"])
            self.assertIn("_clause_inventory", refused["refusal"])
            self.assertEqual(refused["verify"]["failed"], 0)
            self.assertNotIn("error", refused)


if __name__ == "__main__":
    unittest.main()
