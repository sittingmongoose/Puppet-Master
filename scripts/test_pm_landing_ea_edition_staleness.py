"""Event Authority edition staleness in the landing check; run with unittest discovery on this file under scripts/.

DG5 checker D (rulings pm-ea-lead 1130223109, pm7-build 1130222933). The thin-spec landing of 2026-11-30
stopped on exactly two kinds, `event_authority_closure_frozen_pin_stale` on Plans/Decision_Log.md and
`event_authority_closure_token_ledger_stale`, both because the branch edited sources the CLOSED Event
Authority edition hashes. These fixtures use the landing suite's real-Git LandingRun with stubbed
aggregates, a temporary edition (inventory, frozen check receipt, closure evidence) and a temporary token
ledger read by the real pm_pnc019_currentness helper:

1. drift from branch-changed hashed sources is staleness: exit 1, not 2, reported as Event Authority
   edition staleness with a request for an edition re-install (P);
2. the same kinds without a branch-changed hashed source still block (exit 2): a source the edition does
   not hash, and a stale pin outside the row's printed sample on a source the branch did not change;
   a token ledger pin that fails for another reason also blocks;
3. another Event Authority kind on a branch-changed source still blocks (exit 2).

No production audit inputs are read and every fixture file is temporary.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = load_file("landing_ea_edition_test_fixtures", ROOT / "tests/test_pm_landing_check.py")
C = load_file("landing_ea_edition_currentness", ROOT / "scripts/pm_pnc019_currentness.py")

DECISION_LOG = "Plans/Decision_Log.md"
CONTRACTS = "Plans/Contracts_V0.md"
OTHER = "Plans/Other.md"
REGISTRY = C.EVENT_FAMILY_REGISTRY_REL_PATH
LEDGER = "reports/event-authority-test/TOKEN_DISPOSITIONS.jsonl"
FROZEN_PIN = "holding_authority_source_sha256"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frozen_row():
    return {"error": "event_authority_closure_frozen_pin_stale", "pin": FROZEN_PIN, "path": DECISION_LOG}


def input_drift():
    return {"error": "event_authority_closure_input_drift", "changed": [CONTRACTS], "added": [], "removed": []}


def ledger_row(*paths):
    return {"error": "event_authority_closure_token_ledger_stale", "count": len(paths),
            "sample": [{"exact_token": f"token{n}.v1", "detail": f"stale pin: {path}"} for n, path in enumerate(paths)]}


class EventAuthorityEditionStaleness(F.LandingRun):
    """A CLOSED edition whose sources the branch edits."""

    def setUp(self):
        super().setUp()
        self.assertEqual(C.EA_FROZEN_RECEIPT_PIN_PATHS[FROZEN_PIN], DECISION_LOG)
        self.edition_scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.edition_scratch.cleanup)
        self.edition = Path(self.edition_scratch.name) / "edition"
        self.module.SHARED_READINESS_AUDIT_ROOT = self.edition
        self.files = {
            DECISION_LOG: b"# Decision Log\nDL-001\n",
            CONTRACTS: b"# Contracts\nevent token0.v1 is emitted\n",
            OTHER: b"# Other\nevent token9.v1 is emitted\n",
            REGISTRY: json.dumps({"families": [{"event_type": "token0.v1"}]}, indent=1).encode(),
        }
        for rel, data in self.files.items():
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def registry_pin(self, row_sha256=None):
        value = {"event_type": "token0.v1"}
        return {"path": REGISTRY, "json_pointer": "/families/0", "sha256": sha(self.files[REGISTRY]),
                "row_sha256": row_sha256 or C._canonical_sha256(value)}

    def window_pin(self, rel, stored=None):
        return {"path": rel, "window_start_line": 2, "window_end_line": 2,
                "sha256": stored or sha(self.files[rel]), "excerpt": self.files[rel].decode().splitlines()[1]}

    def prepare(self, hashed=(DECISION_LOG, CONTRACTS, OTHER, REGISTRY), pins=None):
        """Commit the base tree and the ledger, write the edition, and record the baseline at the base."""
        # A window pin on the registry is read only as a window, never as a row pin: the shape of 518 rows of
        # the real S6 ledger, which a first draft of the scan misread as "pin without a JSON pointer".
        pins = pins if pins is not None else [self.registry_pin(), self.window_pin(REGISTRY), self.window_pin(CONTRACTS)]
        rows = [{"exact_token": "token0.v1", "disposition": "REGISTERED", "source_rows": pins}]
        ledger = self.repo / LEDGER
        ledger.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        self.git("add", *self.files, LEDGER)
        self.git("commit", "-qm", "event authority sources")
        self.base = self.git("rev-parse", "HEAD").strip()
        closure = self.edition / "closure"
        closure.mkdir(parents=True)
        (self.edition / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(json.dumps({
            "sources": [{"path": rel, "sha256": sha(self.files[rel])} for rel in hashed],
        }))
        (closure / "FROZEN_CHECK_RECEIPT.json").write_text(json.dumps({
            "input_pins": {FROZEN_PIN: sha(self.files[DECISION_LOG])},
        }))
        (closure / "CLOSURE_EVIDENCE.json").write_text(json.dumps({"token_ledger": {"path": LEDGER}}))
        self.stub(gates={self.RG_READINESS: []}, audit={self.AG_READINESS: []})
        self.record()

    def edit(self, *rels):
        for rel in rels:
            (self.repo / rel).write_bytes(self.files[rel] + b"edited on the branch\n")
        self.git("add", *rels)
        self.git("commit", "-qm", "branch edit")

    def compare_rows(self, rows):
        self.stub(gates={self.RG_READINESS: rows}, audit={self.AG_READINESS: rows})
        code, out = self.compare()
        json_code, report = self.compare("--json")
        self.assertEqual(code, json_code)
        return code, out, json.loads(report)

    # 1. Real drift from branch-changed hashed sources is staleness.

    def test_drift_from_branch_changed_hashed_sources_is_edition_staleness_and_exits_one(self):
        self.prepare()
        self.edit(DECISION_LOG, CONTRACTS)
        code, out, report = self.compare_rows([frozen_row(), ledger_row(CONTRACTS)])
        self.assertEqual(code, 1, out)
        self.assertEqual(report["blocking"], 0)
        errors = sorted((item["check"], item["error"], item["stale"], item.get("staleness"))
                        for item in report["on_branch"])
        self.assertEqual(errors, sorted(
            (check, row["error"], True, "event_authority_edition")
            for check in ("run-gates", "audit-governance") for row in (frozen_row(), ledger_row(CONTRACTS))))
        self.assertEqual(report["event_authority_edition_staleness"], {"on_branch": 4, "not_excused": {}})
        self.assertIn("of which Event Authority edition staleness", out)
        self.assertIn("edition re-install (P)", out)
        self.assertIn("Nothing reported stops the landing", out)

    # 2. The same kinds without a branch-changed hashed source still block.

    # These guards pass on main as well: what blocked there still blocks. The `..._says_why` tests that
    # follow each one check the reason the report gives, which only the fixed checker prints.

    def unexcused(self, code, out, report):
        self.assertEqual(code, 2, out)
        self.assertEqual(report["blocking"], 2)
        self.assertFalse(any(item["stale"] for item in report["on_branch"]))
        return code, out, report

    def not_hashed(self):
        self.prepare(hashed=(CONTRACTS, OTHER, REGISTRY))
        self.edit(DECISION_LOG)
        return self.compare_rows([frozen_row()])

    def unseen_untouched(self):
        # Plans/Other.md's pin was already stale at the base; the row prints only the Contracts entry.
        self.prepare(pins=[self.registry_pin(), self.window_pin(CONTRACTS), self.window_pin(OTHER, "f" * 64)])
        self.edit(CONTRACTS)
        return self.compare_rows([ledger_row(CONTRACTS)])

    def broken_pin(self):
        self.prepare(pins=[self.registry_pin("e" * 64), self.window_pin(CONTRACTS)])
        self.edit(CONTRACTS)
        return self.compare_rows([ledger_row(CONTRACTS)])

    def assert_why(self, report, out, text):
        whys = report["event_authority_edition_staleness"]["not_excused"]
        self.assertEqual(len(whys), 2, whys)
        self.assertTrue(all(text in why for why in whys.values()), whys)
        self.assertIn("not Event Authority edition staleness, so judged as before: 2", out)

    def test_a_source_the_edition_does_not_hash_still_blocks(self):
        self.unexcused(*self.not_hashed())

    def test_a_source_the_edition_does_not_hash_says_why(self):
        code, out, report = self.not_hashed()
        self.assert_why(report, out, f"{DECISION_LOG} is not a source the edition hashes")

    def test_a_stale_pin_outside_the_sample_on_a_source_the_branch_did_not_change_still_blocks(self):
        self.unexcused(*self.unseen_untouched())

    def test_a_stale_pin_outside_the_sample_says_why(self):
        code, out, report = self.unseen_untouched()
        self.assert_why(report, out, f"{OTHER} is not among the paths this branch changed")

    def test_a_ledger_pin_that_fails_for_another_reason_still_blocks(self):
        self.unexcused(*self.broken_pin())

    def test_a_ledger_pin_that_fails_for_another_reason_says_why(self):
        code, out, report = self.broken_pin()
        self.assert_why(report, out, "fails for another reason: pinned row changed")

    # 3. Another Event Authority kind still blocks.

    def test_another_event_authority_kind_on_a_branch_changed_source_still_blocks(self):
        self.prepare()
        self.edit(DECISION_LOG, CONTRACTS)
        code, out, report = self.compare_rows([input_drift()])
        self.assertEqual(code, 2, out)
        self.assertEqual(report["blocking"], 2)
        self.assertFalse(any(item["stale"] for item in report["on_branch"]))

    def test_another_kind_beside_edition_staleness_still_blocks_alone(self):
        self.prepare()
        self.edit(DECISION_LOG, CONTRACTS)
        code, out, report = self.compare_rows([frozen_row(), input_drift()])
        self.assertEqual(code, 2, out)
        self.assertEqual(report["blocking"], 2)
        kinds = {(item["error"], item["stale"]) for item in report["on_branch"]}
        self.assertEqual(kinds, {("event_authority_closure_frozen_pin_stale", True),
                                 ("event_authority_closure_input_drift", False)})


if __name__ == "__main__":
    unittest.main()
