"""Event Authority edition staleness in the landing check; run with unittest discovery on this file under scripts/.

DG5 checker D (rulings pm-ea-lead 1130223109, pm7-build 1130222933; review fix NEONXHIGH-landcheck-d-20261130
B1). The thin-spec landing of 2026-11-30 stopped on exactly two kinds, `event_authority_closure_frozen_pin_stale`
on Plans/Decision_Log.md and `event_authority_closure_token_ledger_stale`, both because the branch edited
sources the CLOSED Event Authority edition hashes.

These fixtures use the landing suite's real-Git LandingRun with stubbed aggregates. The edition (inventory,
frozen check receipt, closure evidence, occurrences) and the S6 token ledger are temporary, with valid S6
rows: a `registered` row, a `landed_exclusion` row and `version_identifier` rows, each with the pins the
real ledger gives that rule, including pins the helper never reads for it. The readiness stub reports
what the real pm_pnc019_currentness._closure_token_ledger files on the fixture tree.

1. drift from branch-changed hashed sources is staleness: exit 1, not 2, reported as Event Authority
   edition staleness with a request for an edition re-install (P); the same holds when main already drifted
   sources that only pins the helper never reads name (review B1: Contracts_V0 on the branch, feature-list
   on main);
2. the same kinds without a branch-changed hashed source still block (exit 2): a source the edition does
   not hash, and a stale pin past the row's printed sample on a source the branch did not change; a pin the
   helper reads that fails for another reason, or a row the rerun does not reproduce, also blocks;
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
FEATURE_LIST = "Plans/feature-list.md"
OTHER = "Plans/Other.md"
LATE = "Plans/Late.md"
REGISTRY = C.EVENT_FAMILY_REGISTRY_REL_PATH
LANDED = C.EA_DISPOSITION_LEDGER_REL_PATH
LEDGER = "reports/event-authority-test/TOKEN_DISPOSITIONS.jsonl"
FROZEN_PIN = "holding_authority_source_sha256"
STALE_KIND = "event_authority_closure_token_ledger_stale"
VERSION_TOKENS = [f"tok{n:02d}.v2" for n in range(21)]  # more than the 20 a row prints


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frozen_row():
    return {"error": "event_authority_closure_frozen_pin_stale", "pin": FROZEN_PIN, "path": DECISION_LOG}


def input_drift():
    return {"error": "event_authority_closure_input_drift", "changed": [CONTRACTS], "added": [], "removed": []}


class EventAuthorityEditionStaleness(F.LandingRun):
    """A CLOSED edition whose sources the branch edits."""

    def setUp(self):
        super().setUp()
        self.assertEqual(C.EA_FROZEN_RECEIPT_PIN_PATHS[FROZEN_PIN], DECISION_LOG)
        self.edition_scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.edition_scratch.cleanup)
        self.edition = Path(self.edition_scratch.name) / "edition"
        self.module.SHARED_READINESS_AUDIT_ROOT = self.edition
        self.landed_row = {"event_type": "account.switched", "disposition": "CONFIRM_EXACT_EXCLUDE", "bucket": "b"}
        self.files = {
            DECISION_LOG: b"# Decision Log\nDL-001\n",
            CONTRACTS: ("# Contracts\n" + "".join(f"the schema version {t} is pinned\n" for t in VERSION_TOKENS)).encode(),
            FEATURE_LIST: b"# Features\nthe event account.switched is excluded\n",
            OTHER: b"# Other\nthe event token0.v1 is emitted\n",
            LATE: b"# Late\nthe schema version late.v3 is pinned\n",
            REGISTRY: json.dumps({"families": [{"event_type": "token0.v1"}]}, indent=1).encode(),
            C.EA_KNOWN37_REL_PATH: json.dumps({"event_types": ["token0.v1"], "count": 1}).encode(),
            C.EA_COHORT_PINS_REL_PATH: json.dumps({"cohorts": {"known37": {"event_types": ["token0.v1"]}}}).encode(),
            LANDED: (json.dumps(self.landed_row) + "\n").encode(),
            C.EA_RECOUNT_LIST_REL_PATH: b"[]\n",
        }

    # ---------------------------------------------------------------------- the S6 rows

    def window(self, rel, token):
        lines = self.files[rel].decode().splitlines()
        line = next(n for n, text in enumerate(lines, 1) if token in text)
        return {"path": rel, "window_start_line": line, "window_end_line": line,
                "sha256": sha(self.files[rel]), "excerpt": lines[line - 1]}

    def row_pin(self, rel, pointer, value, row_sha256=None):
        return {"path": rel, "json_pointer": pointer, "sha256": sha(self.files[rel]),
                "row_sha256": row_sha256 or C._canonical_sha256(value)}

    def ledger_rows(self, landed_row_sha256=None, late=False):
        registered = {
            "exact_token": "token0.v1", "disposition": "REGISTERED_MEMBERSHIP_OBSERVED",
            "resolution_state": "observed", "rule_id": "registered",
            "source_rows": [
                self.row_pin(REGISTRY, "/families/0", {"event_type": "token0.v1"}),
                # Pins the `registered` rule never reads, as on 491 + 518 real rows: a landed-ledger pin
                # whose row hash is wrong, and an occurrence window on a document main may drift.
                self.row_pin(LANDED, "/0", self.landed_row, "e" * 64),
                self.window(OTHER, "token0.v1"),
            ],
        }
        landed = {
            "exact_token": "account.switched", "disposition": "EXCLUDED_BY_LANDED_ROW",
            "resolution_state": "disposed", "rule_id": "landed_exclusion",
            "source_rows": [
                self.row_pin(LANDED, "/0", self.landed_row, landed_row_sha256),
                # Read by no rule but the mechanical ones: review B1's Plans/feature-list.md.
                self.window(FEATURE_LIST, "account.switched"),
            ],
        }
        version = [{
            "exact_token": token, "disposition": "NON_EVENT_VERSION_IDENTIFIER",
            "resolution_state": "mechanical", "rule_id": "version_identifier",
            "source_rows": [self.window(CONTRACTS, token)],
        } for token in VERSION_TOKENS]
        if late:
            version.append({
                "exact_token": "late.v3", "disposition": "NON_EVENT_VERSION_IDENTIFIER",
                "resolution_state": "mechanical", "rule_id": "version_identifier",
                "source_rows": [self.window(LATE, "late.v3")],
            })
        return [registered, landed, *version]

    # ---------------------------------------------------------------------- the trees

    def prepare(self, hashed=(DECISION_LOG, CONTRACTS, FEATURE_LIST, OTHER, LATE, REGISTRY), main_edits=(),
                **rows):
        """Commit M0 and its ledger, install the edition at M0, commit `main_edits` as M1, record the baseline there."""
        tokens = self.ledger_rows(**rows)
        for rel, data in {**self.files, LEDGER: "".join(json.dumps(r) + "\n" for r in tokens).encode()}.items():
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.git("add", *self.files, LEDGER)
        self.git("commit", "-qm", "event authority sources (M0)")
        closure = self.edition / "closure"
        closure.mkdir(parents=True)
        (self.edition / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(json.dumps({
            "sources": [{"path": rel, "sha256": sha(self.files[rel])} for rel in hashed],
        }))
        (closure / "FROZEN_CHECK_RECEIPT.json").write_text(json.dumps({
            "input_pins": {FROZEN_PIN: sha(self.files[DECISION_LOG])},
        }))
        (closure / "CLOSURE_EVIDENCE.json").write_text(json.dumps({"token_ledger": {"path": LEDGER}}))
        (self.edition / "EVENT_OCCURRENCES.jsonl").write_text("".join(
            json.dumps({"exact_token": r["exact_token"], "primary_mechanical_classification": "x"}) + "\n"
            for r in tokens))
        if main_edits:
            self.edit(*main_edits)
        self.base = self.git("rev-parse", "HEAD").strip()
        self.stub(gates={self.RG_READINESS: []}, audit={self.AG_READINESS: []})
        self.record()

    def edit(self, *rels):
        for rel in rels:
            (self.repo / rel).write_bytes(self.files[rel] + b"edited\n")
        self.git("add", *rels)
        self.git("commit", "-qm", "edit " + " ".join(rels))

    def token_check(self):
        """What the real _closure_token_ledger files on the fixture tree, with the inputs compute_closure_evidence gives it."""
        others, failures = [], []
        _summary, live = C._closure_registry(self.repo, others)
        known37 = C._closure_known37(self.repo)
        records = C._closure_admission_records(self.repo, others)
        _d, outcome_rows, recount_names = C._closure_denominator(self.repo, live, known37, records, others)
        occurrences = (self.edition / "EVENT_OCCURRENCES.jsonl").read_bytes()
        C._closure_token_ledger(self.repo, LEDGER, occurrences, live, outcome_rows, recount_names, failures)
        return [row for row in failures if row["error"] == STALE_KIND]

    def compare_rows(self, rows):
        self.stub(gates={self.RG_READINESS: rows}, audit={self.AG_READINESS: rows})
        code, out = self.compare()
        json_code, report = self.compare("--json")
        self.assertEqual(code, json_code)
        return code, out, json.loads(report)

    # 1. Real drift from branch-changed hashed sources is staleness.

    def assert_edition_staleness(self, code, out, report, rows):
        self.assertEqual(code, 1, out)
        self.assertEqual(report["blocking"], 0)
        errors = sorted((item["check"], item["error"], item["stale"], item.get("staleness"))
                        for item in report["on_branch"])
        self.assertEqual(errors, sorted((check, row["error"], True, "event_authority_edition")
                                        for check in ("run-gates", "audit-governance") for row in rows))
        self.assertEqual(report["event_authority_edition_staleness"], {"on_branch": 2 * len(rows), "not_excused": {}})
        self.assertIn("of which Event Authority edition staleness", out)
        self.assertIn("edition re-install (P)", out)
        self.assertIn("Nothing reported stops the landing", out)

    def test_drift_from_branch_changed_hashed_sources_is_edition_staleness_and_exits_one(self):
        self.prepare()
        self.edit(DECISION_LOG, CONTRACTS)
        (ledger,) = self.token_check()
        self.assertEqual((ledger["count"], len(ledger["sample"])), (21, 20))
        rows = [frozen_row(), ledger]
        self.assert_edition_staleness(*self.compare_rows(rows), rows)

    def test_b1_main_drift_on_pins_the_helper_never_reads_does_not_stop_a_contracts_only_branch(self):
        # Main drifted Plans/feature-list.md (only a landed_exclusion window names it) and Plans/Other.md
        # (only a registered window): the helper files nothing for them, so the baseline holds no row.
        self.prepare(main_edits=(FEATURE_LIST, OTHER))
        self.edit(CONTRACTS)
        (ledger,) = self.token_check()
        self.assertEqual({entry["detail"] for entry in ledger["sample"]}, {f"stale pin: {CONTRACTS}"})
        self.assert_edition_staleness(*self.compare_rows([ledger]), [ledger])

    # 2. The same kinds without a branch-changed hashed source still block. The `..._still_blocks` guards
    # pass on main as well; the `..._says_why` tests check the reason only the fixed checker prints.

    def unexcused(self, code, out, report):
        self.assertEqual(code, 2, out)
        self.assertEqual(report["blocking"], 2)
        self.assertFalse(any(item["stale"] for item in report["on_branch"]))

    def assert_why(self, report, out, text):
        whys = report["event_authority_edition_staleness"]["not_excused"]
        self.assertEqual(len(whys), 2, whys)
        self.assertTrue(all(text in why for why in whys.values()), whys)
        self.assertIn("not Event Authority edition staleness, so judged as before: 2", out)

    def not_hashed(self):
        self.prepare(hashed=(CONTRACTS, FEATURE_LIST, OTHER, LATE, REGISTRY))
        self.edit(DECISION_LOG)
        return self.compare_rows([frozen_row()])

    def past_the_sample(self):
        # Plans/Late.md drifted on main; its token is the 22nd entry, past the 20 the row prints.
        self.prepare(main_edits=(LATE,), late=True)
        self.edit(CONTRACTS)
        (ledger,) = self.token_check()
        self.assertEqual(ledger["count"], 22)
        self.assertNotIn(LATE, json.dumps(ledger["sample"]))
        return self.compare_rows([ledger])

    def read_pin_broken(self):
        # The landed_exclusion rule reads its ledger pin: a wrong row hash is "pinned row changed".
        self.prepare(landed_row_sha256="d" * 64)
        self.edit(CONTRACTS)
        (ledger,) = self.token_check()
        return self.compare_rows([ledger])

    def not_reproduced(self):
        self.prepare()
        self.edit(CONTRACTS)
        (ledger,) = self.token_check()
        ledger["sample"] = ledger["sample"][1:]
        return self.compare_rows([ledger])

    def test_a_source_the_edition_does_not_hash_still_blocks(self):
        self.unexcused(*self.not_hashed())

    def test_a_source_the_edition_does_not_hash_says_why(self):
        code, out, report = self.not_hashed()
        self.assert_why(report, out, f"{DECISION_LOG} is not a source the edition hashes")

    def test_a_stale_pin_past_the_sample_on_a_source_the_branch_did_not_change_still_blocks(self):
        self.unexcused(*self.past_the_sample())

    def test_a_stale_pin_past_the_sample_says_why(self):
        code, out, report = self.past_the_sample()
        self.assert_why(report, out, f"{LATE} is not among the paths this branch changed")

    def test_a_read_pin_that_fails_for_another_reason_still_blocks(self):
        self.unexcused(*self.read_pin_broken())

    def test_a_read_pin_that_fails_for_another_reason_says_why(self):
        code, out, report = self.read_pin_broken()
        self.assert_why(report, out, "fails for another reason: pinned row changed")

    def test_a_row_the_rerun_does_not_reproduce_still_blocks(self):
        self.unexcused(*self.not_reproduced())

    def test_a_row_the_rerun_does_not_reproduce_says_why(self):
        code, out, report = self.not_reproduced()
        self.assert_why(report, out, "does not reproduce the row")

    # 3. Another Event Authority kind still blocks.

    def test_another_event_authority_kind_on_a_branch_changed_source_still_blocks(self):
        self.prepare()
        self.edit(DECISION_LOG, CONTRACTS)
        self.unexcused(*self.compare_rows([input_drift()]))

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
