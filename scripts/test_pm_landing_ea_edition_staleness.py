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

Review ASTRA62MAX-landcheck-d-20261201 added four cases:
- B1 (false pass): the checker replays the helper's token check after the aggregates finish, so the inputs it
  reads can be different ones. The row's complete refusal evidence, a digest over every `stale pin` the
  originating run filed with its expected pin hash and the source bytes it saw, must be reproduced exactly;
  a replay that reads a different set of stale pins under the same count and the same 20 printed entries,
  and a pin that no longer holds the inventory's stored hash, both keep the row blocking. The second case runs
  on the real CLOSED fixture (`pm_event_authority_closure_fixture.build(..., closed=True)`).
- B2 (false stop): a clean `core.autocrlf=true` checkout stores LF and materializes CRLF, so the working tree
  is compared with the bytes Git checks out for HEAD there, and a committed change by base and head blob.
- B3 (false stop): the helper is loaded from the checked target, not from this checkout's `scripts/`.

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
import shutil
import subprocess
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
FX = load_file("landing_ea_edition_closure_fixture", ROOT / "scripts/pm_event_authority_closure_fixture.py")
M = F.M

DECISION_LOG = "Plans/Decision_Log.md"
CONTRACTS = "Plans/Contracts_V0.md"
FEATURE_LIST = "Plans/feature-list.md"
OTHER = "Plans/Other.md"
LATE = "Plans/Late.md"
SECOND = "Plans/Second.md"
OFFBRANCH = "Plans/OffBranch.md"
REGISTRY = C.EVENT_FAMILY_REGISTRY_REL_PATH
LANDED = C.EA_DISPOSITION_LEDGER_REL_PATH
LEDGER = "reports/event-authority-test/TOKEN_DISPOSITIONS.jsonl"
# The helper a target's validators load sits beside their own script, so every fixture checkout holds one.
HELPER = "scripts/pm_pnc019_currentness.py"
HELPER_AUDIT = "scripts/pm_readiness_audit.py"
FROZEN_PIN = "holding_authority_source_sha256"
STALE_KIND = "event_authority_closure_token_ledger_stale"
VERSION_TOKENS = [f"tok{n:02d}.v2" for n in range(21)]  # more than the 20 a row prints
# Review B3: the helper a historical target's validator loads did not require the cohort-pins file, and that
# target's tree never had one. Written onto the copy in the target's `scripts/`.
HISTORICAL_COHORT_SHIM = '''

def _historical_cohort_pins(root: Path) -> bytes:
    """The helper this target's validator loads read the cohort pins when they were there."""
    try:
        return _read_rel(root, EA_COHORT_PINS_REL_PATH)
    except (ClosureInputError, OSError):
        return json.dumps({"cohorts": {"known37": {"event_types": _closure_known37(root)}}}).encode("utf-8")
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frozen_row():
    return {"error": "event_authority_closure_frozen_pin_stale", "pin": FROZEN_PIN, "path": DECISION_LOG}


def input_drift():
    return {"error": "event_authority_closure_input_drift", "changed": [CONTRACTS], "added": [], "removed": []}


class EventAuthorityEditionFixture(F.LandingRun):
    """A CLOSED edition whose sources the branch edits, and the trees and rows the cases below use."""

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
            SECOND: b"# Second\nthe schema version second.v1 is pinned\n",
            OFFBRANCH: b"# Off branch\nthe schema version off.v1 is pinned\n",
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

    def ledger_rows(self, landed_row_sha256=None, late=False, extra_rows=()):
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
        return [registered, landed, *version, *extra_rows]

    def version_row(self, rel, token):
        return {
            "exact_token": token, "disposition": "NON_EVENT_VERSION_IDENTIFIER",
            "resolution_state": "mechanical", "rule_id": "version_identifier",
            "source_rows": [self.window(rel, token)],
        }

    # ---------------------------------------------------------------------- the trees

    def install_helper(self, root):
        """Write the governed helper and its sibling module where that target's validators load them."""
        for rel in (HELPER, HELPER_AUDIT):
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / rel).read_bytes())
        return (HELPER, HELPER_AUDIT)

    def git_in(self, root, *args):
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout

    def install_edition(self, tokens, hashed, root):
        """The CLOSED edition the validators read, over the bytes `root` holds for `hashed`."""
        closure = self.edition / "closure"
        closure.mkdir(parents=True, exist_ok=True)
        (self.edition / "CURRENT_EVENT_SOURCE_INVENTORY.json").write_text(json.dumps({
            "sources": [{"path": rel, "sha256": sha((root / rel).read_bytes())} for rel in hashed],
        }))
        (closure / "FROZEN_CHECK_RECEIPT.json").write_text(json.dumps({
            "input_pins": {FROZEN_PIN: sha((root / DECISION_LOG).read_bytes())},
        }))
        (closure / "CLOSURE_EVIDENCE.json").write_text(json.dumps({"token_ledger": {"path": LEDGER}}))
        (self.edition / "EVENT_OCCURRENCES.jsonl").write_text("".join(
            json.dumps({"exact_token": r["exact_token"], "primary_mechanical_classification": "x"}) + "\n"
            for r in tokens))

    def prepare(self, hashed=(DECISION_LOG, CONTRACTS, FEATURE_LIST, OTHER, LATE, REGISTRY), main_edits=(), **rows):
        """Commit M0 and its ledger, install the edition at M0, commit `main_edits` as M1, record the baseline there."""
        tokens = self.ledger_rows(**rows)
        for rel, data in {**self.files, LEDGER: "".join(json.dumps(r) + "\n" for r in tokens).encode()}.items():
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.git("add", *self.files, LEDGER, *self.install_helper(self.repo))
        self.git("commit", "-qm", "event authority sources (M0)")
        hashed = [rel for rel in hashed if rel in self.files]
        self.install_edition(tokens, hashed, self.repo)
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

    def token_check(self, helper=C, root=None):
        """What the real _closure_token_ledger files on the fixture tree, with the inputs compute_closure_evidence gives it."""
        root = self.repo if root is None else root
        others, failures = [], []
        _summary, live = helper._closure_registry(root, others)
        known37 = helper._closure_known37(root)
        records = helper._closure_admission_records(root, others)
        _d, outcome_rows, recount_names = helper._closure_denominator(root, live, known37, records, others)
        occurrences = (self.edition / "EVENT_OCCURRENCES.jsonl").read_bytes()
        helper._closure_token_ledger(root, LEDGER, occurrences, live, outcome_rows, recount_names, failures)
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

class EventAuthorityEditionStaleness(EventAuthorityEditionFixture):
    """The r2 cases, and the r3 case that needs only this fixture."""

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

    # 4. Review B1: the replay must reproduce the originating run's complete refusal evidence.

    def reopened_inputs(self):
        """Astra B1: 467 refusals read on one input set, 467 on another, the same count and printed sample.

        Readiness read the row while an off-branch source was modified and `Plans/Second.md` held its base
        bytes; before the migration check that source was back at HEAD's bytes and this branch had committed
        an edit to `Plans/Second.md` instead. Every printed field is the same and the set is not.
        """
        self.prepare(hashed=(DECISION_LOG, CONTRACTS, FEATURE_LIST, OTHER, LATE, SECOND, OFFBRANCH, REGISTRY),
                     extra_rows=[self.version_row(SECOND, "second.v1"), self.version_row(OFFBRANCH, "off.v1")])
        self.edit(CONTRACTS)
        off = self.repo / OFFBRANCH
        off.write_bytes(self.files[OFFBRANCH] + b"an owner edit\n")  # not committed: not this branch's
        (row,) = self.token_check()
        self.assertEqual(row["count"], 22)
        self.assertEqual(len(row["sample"]), 20)
        self.assertTrue(all(entry["detail"] == f"stale pin: {CONTRACTS}" for entry in row["sample"]))
        off.write_bytes(self.files[OFFBRANCH])
        self.edit(SECOND)
        (replayed,) = self.token_check()
        self.assertEqual((replayed["count"], replayed["sample"]), (row["count"], row["sample"]))
        return row

    def test_review_b1_a_replay_that_reads_other_inputs_still_blocks(self):
        self.unexcused(*self.compare_rows([self.reopened_inputs()]))

    def test_review_b1_a_replay_that_reads_other_inputs_says_why(self):
        code, out, report = self.compare_rows([self.reopened_inputs()])
        self.assert_why(report, out, "complete refusal evidence")

    def test_review_b1_a_row_without_the_complete_refusal_evidence_still_blocks(self):
        # A row recorded before the evidence was bound cannot be re-judged from a later read of the inputs.
        self.prepare()
        self.edit(CONTRACTS)
        (ledger,) = self.token_check()
        ledger.pop("evidence_sha256", None)
        self.assertEqual(ledger["count"], 21)
        self.unexcused(*self.compare_rows([ledger]))


class EventAuthorityClosureFixturePins(unittest.TestCase):
    """Review B1 on the real CLOSED fixture: a stored pin that no longer holds the inventory's stored hash.

    The review's second reproduction: the tracked S6 ledger is edited (one mechanical occurrence pin gets a
    different valid digest), readiness reports the stale row, and the ledger is restored before the replay.
    Every printed field is the same, so a replay on the restored input would excuse a refusal that the
    originating run made for a pin the edition no longer agrees with. The row is judged with the checker's
    own `EventAuthorityEdition`, as the aggregate rows are; a baseline over this fixture's tree would
    exercise the whole landing check rather than this rule.
    """

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name) / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        FX.build(self.repo, C, closed=True)
        scripts = self.repo / "scripts"
        scripts.mkdir(exist_ok=True)
        for rel in (HELPER, HELPER_AUDIT):
            (self.repo / rel).write_bytes((ROOT / rel).read_bytes())
        self.git("add", "-A")
        self.git("commit", "-qm", "the CLOSED fixture and its sources")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.edition = self.repo / C.EVENT_AUTHORITY_AUDIT_ROOT
        self.doc = FX.EVENTS_DOC
        self.ledger = self.repo / FX.TOKEN_LEDGER
        self.assertEqual(C.event_authority_closure_failures(self.repo), [])
        # This branch appends a line to the inventoried document the ledger's windows pin.
        path = self.repo / self.doc
        path.write_bytes(path.read_bytes() + b"A later owner edit.\n")
        self.git("add", self.doc)
        self.git("commit", "-qm", "edit " + self.doc)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True, check=True).stdout

    def readiness_row(self):
        """The stale row readiness reported, from a ledger one of whose pins no longer matches the inventory."""
        original = self.ledger.read_bytes()
        rows = [json.loads(line) for line in original.splitlines()]
        mechanical = next(row for row in rows if row["rule_id"] == "version_identifier")
        mechanical["source_rows"][0]["sha256"] = "9" * 64
        self.ledger.write_text("".join(json.dumps(row) + "\n" for row in rows))
        try:
            reported = C.event_authority_closure_failures(self.repo)
        finally:
            self.ledger.write_bytes(original)
        stale = [row for row in reported if row["error"] == STALE_KIND]
        self.assertEqual(len(stale), 1, reported)
        return stale[0]

    def judge(self):
        row = self.readiness_row()
        (replayed,) = [r for r in C.event_authority_closure_failures(self.repo) if r["error"] == STALE_KIND]
        # The restored ledger reads the same count and the same six entries as the reported row.
        self.assertEqual((replayed["count"], replayed["sample"]), (row["count"], row["sample"]))
        item = M.normalize("run-gates", "validate_implementation_readiness", row, self.repo)
        edition = M.EventAuthorityEdition(self.repo, self.edition, [self.doc], self.base)
        excused = edition.excuses(item)
        return excused, str(edition.why.get(item["key"])), row

    def test_a_pin_that_disagrees_with_the_inventory_still_blocks(self):
        excused, _why, row = self.judge()
        self.assertEqual(row["count"], 6)
        self.assertFalse(excused)

    def test_a_pin_that_disagrees_with_the_inventory_says_why(self):
        _excused, why, _row = self.judge()
        self.assertIn("complete refusal evidence", why)


class EventAuthorityEditionStalenessLineEndings(EventAuthorityEditionFixture):
    """Review B2: Git stores LF and can materialize CRLF, so a clean checkout must not read as a dirty file."""

    CRLF_KEPT = (".json", ".jsonl")

    def crlf_case(self, autocrlf):
        self.git("config", "core.autocrlf", "true" if autocrlf else "false")
        self.files = {rel: (data if rel.endswith(self.CRLF_KEPT) else data.replace(b"\n", b"\r\n"))
                      for rel, data in self.files.items()}
        self.prepare(hashed=(DECISION_LOG,))
        path = self.repo / DECISION_LOG
        path.write_bytes(path.read_bytes() + b"\r\n")
        self.git("add", DECISION_LOG)
        self.git("commit", "-qm", "a CRLF blank line on " + DECISION_LOG)
        self.git("checkout-index", "--force", "--", DECISION_LOG)
        self.assertEqual(self.git("status", "--porcelain", "--", DECISION_LOG).strip(), "")
        rows = [frozen_row()]
        return rows, self.compare_rows(rows)

    def test_a_clean_crlf_checkout_accepts_a_branch_edit(self):
        rows, (code, out, report) = self.crlf_case(autocrlf=True)
        self.assert_edition_staleness(code, out, report, rows)

    def test_the_same_edit_without_line_ending_conversion_is_accepted(self):
        rows, (code, out, report) = self.crlf_case(autocrlf=False)
        self.assert_edition_staleness(code, out, report, rows)


class EventAuthorityEditionHelperFromTarget(EventAuthorityEditionFixture):
    """Review B3: the helper is the one the checked target's validators load, not this checkout's.

    The target is a historical one: its helper did not require the cohort-pins file and its tree never had
    one, so this checkout's helper cannot rerun the token check there at all (`_closure_denominator` reads
    that file). The row is the one the target's validator reported, and the target's helper reproduces it.
    """

    def target(self):
        target = Path(tempfile.mkdtemp(dir=str(self.scratch.name)))
        self.addCleanup(shutil.rmtree, target, ignore_errors=True)
        scripts = target / "scripts"
        scripts.mkdir()
        source = (ROOT / "scripts/pm_pnc019_currentness.py").read_text()
        patched = source.replace("_read_rel(root, EA_COHORT_PINS_REL_PATH)", "_historical_cohort_pins(root)")
        self.assertEqual(patched.count("_historical_cohort_pins(root)"), 2)
        (scripts / "pm_pnc019_currentness.py").write_text(patched + HISTORICAL_COHORT_SHIM)
        shutil.copy2(ROOT / "scripts/pm_readiness_audit.py", scripts / "pm_readiness_audit.py")
        tokens = self.ledger_rows()
        files = {rel: data for rel, data in self.files.items() if rel != C.EA_COHORT_PINS_REL_PATH}
        files[LEDGER] = "".join(json.dumps(row) + "\n" for row in tokens).encode()
        for rel, data in files.items():
            path = target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        for command in (("init", "-q", "-b", "main"), ("config", "user.email", "t@example.invalid"),
                        ("config", "user.name", "t"), ("add", *files),
                        ("commit", "-qm", "the target's sources (M0)")):
            self.git_in(target, *command)
        base = self.git_in(target, "rev-parse", "HEAD").strip()
        hashed = (DECISION_LOG, CONTRACTS, FEATURE_LIST, OTHER, LATE, SECOND, OFFBRANCH, REGISTRY)
        self.install_edition(tokens, hashed, target)
        (target / CONTRACTS).write_bytes(self.files[CONTRACTS] + b"edited\n")
        self.git_in(target, "add", CONTRACTS)
        self.git_in(target, "commit", "-qm", "edit " + CONTRACTS)
        return target, base

    def test_the_helper_is_the_one_the_checked_target_loads(self):
        target, base = self.target()
        helper = load_file("landing_ea_target_currentness", target / "scripts/pm_pnc019_currentness.py")
        (row,) = self.token_check(helper=helper, root=target)
        self.assertEqual(row["count"], 21)
        item = M.normalize("run-gates", "validate_implementation_readiness", row, target)
        judge = M.EventAuthorityEdition(target, self.edition, [CONTRACTS], base)
        self.assertTrue(judge.excuses(item), judge.why.get(item["key"]))


if __name__ == "__main__":
    unittest.main()
