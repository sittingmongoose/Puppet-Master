import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
PLANS = ROOT / "Plans"
SPEC = importlib.util.spec_from_file_location(
    "runtime_integration_canon", ROOT / "scripts/pm-runtime-integration-canon-validate.py"
)
CANON = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CANON)


class RuntimeIntegrationDispositionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(
            (PLANS / "runtime_integration_disposition.schema.json").read_text(encoding="utf-8")
        )
        cls.register = json.loads(
            (PLANS / "runtime_integration_disposition.json").read_text(encoding="utf-8")
        )

    def test_schema_and_instance_validate(self) -> None:
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.register)

    def test_canon_and_implementation_axes_are_separate(self) -> None:
        rows = self.register["items"]
        self.assertEqual(len(rows), 163)
        self.assertEqual(len({row["item_id"] for row in rows}), 163)
        self.assertEqual(Counter(row["implementation_status"] for row in rows), Counter({"not_started": 163}))
        self.assertEqual(sum(row["canon_closure"]["canon_repair_required_at_baseline"] for row in rows), 41)
        self.assertEqual(sum(row["canon_closure"]["implementation_only"] for row in rows), 8)
        self.assertEqual(sum(row["canon_closure"]["product_decision_required"] for row in rows), 0)
        self.assertTrue(all(not row["unresolved_conflicts"] for row in rows))
        self.assertTrue(all(not row["evidence"]["implementation_evidence"] for row in rows))

    def test_every_row_has_primary_owner_source_and_hash_evidence(self) -> None:
        for row in self.register["items"]:
            with self.subTest(item_id=row["item_id"]):
                self.assertTrue(row["evidence"]["source_packet"])
                primary = row["canonical_owner"]["primary"].split("#", 1)[0]
                anchors = row["evidence"]["exact_live_plan_anchors"]
                self.assertTrue(any(anchor["path"] == primary for anchor in anchors))
                self.assertTrue((ROOT / primary).is_file())

    def test_bounded_validator_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, "scripts/pm-runtime-integration-canon-validate.py", "validate"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "pass")

    def new_failures(self, change) -> set[str]:
        changed = copy.deepcopy(self.register)
        change({row["item_id"]: row for row in changed["items"]})
        return set(CANON.validate(changed)) - set(CANON.validate(self.register))

    def test_a_hash_is_judged_by_its_own_commit_and_not_by_todays_text(self) -> None:
        recorded = CANON.recorded_file_hashes(self.register)
        later_edited = [path for path, sha in recorded.items()
                        if CANON.hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != sha]
        self.assertIn("Plans/newtools.md", later_edited)
        self.assertEqual(CANON.dated_file_sha256("Plans/newtools.md"), recorded["Plans/newtools.md"])

        def forge(rows):
            rows["ONB-018"]["evidence"]["exact_live_plan_anchors"][0]["owner_file_sha256"] = "0" * 64

        def accept_todays_text(rows):
            rows["ONB-018"]["evidence"]["exact_live_plan_anchors"][0]["owner_file_sha256"] = (
                CANON.hashlib.sha256((ROOT / "Plans/newtools.md").read_bytes()).hexdigest())

        for change in (forge, accept_todays_text):
            with self.subTest(change=change.__name__):
                self.assertEqual(self.new_failures(change), {"ONB-018:owner_file_hash_not_of_its_commit:Plans/newtools.md"})

    def test_the_one_hash_nobody_can_check_is_accepted_only_where_the_decision_names_it(self) -> None:
        known = CANON.HASH_OF_A_TEXT_THAT_WAS_NEVER_COMMITTED
        held = {(row["item_id"], anchor["path"]) for row in self.register["items"]
                for anchor in row["evidence"]["exact_live_plan_anchors"]
                if anchor["owner_file_sha256"] == known["owner_file_sha256"]}
        self.assertEqual(held, {(item_id, known["path"]) for item_id in known["item_ids"]})
        self.assertNotEqual(CANON.dated_file_sha256(known["path"]), known["owner_file_sha256"])

        def set_hash(item_id, path, sha256):
            def change(rows):
                for anchor in rows[item_id]["evidence"]["exact_live_plan_anchors"]:
                    if anchor["path"] == path:
                        anchor["owner_file_sha256"] = sha256
            return change

        def move_to_another_item(rows):
            rows["ONB-018"]["evidence"]["exact_live_plan_anchors"].append(
                next(anchor for anchor in rows["MGR-003"]["evidence"]["exact_live_plan_anchors"] if anchor["path"] == known["path"]))

        def give_an_excepted_item_the_hash_at_another_document(rows):
            rows["MGR-003"]["evidence"]["exact_live_plan_anchors"].append(dict(
                rows["ONB-018"]["evidence"]["exact_live_plan_anchors"][0], owner_file_sha256=known["owner_file_sha256"]))

        self.assertIn("MGR-003", known["item_ids"])
        self.assertEqual(self.new_failures(lambda rows: None), set())
        refused = ":owner_file_hash_not_of_its_commit:"
        for name, change, failure in (
            ("another wrong hash", set_hash("MGR-003", known["path"], "0" * 64), "MGR-003" + refused + known["path"]),
            ("another document", set_hash("ONB-018", "Plans/newtools.md", known["owner_file_sha256"]),
             "ONB-018" + refused + "Plans/newtools.md"),
            ("another item", move_to_another_item, "ONB-018" + refused + known["path"]),
            ("excepted item at another document", give_an_excepted_item_the_hash_at_another_document,
             "MGR-003" + refused + "Plans/newtools.md"),
        ):
            with self.subTest(name):
                self.assertEqual(self.new_failures(change), {failure})
        with mock.patch.object(CANON, "decision_text", return_value="a decision that names no hash"):
            self.assertEqual({failure.split(refused)[0] for failure in CANON.validate(self.register) if refused in failure},
                             known["item_ids"])

    def test_the_document_and_its_anchor_must_still_exist(self) -> None:
        def anchor(rows):
            return rows["ONB-018"]["evidence"]["exact_live_plan_anchors"][0]

        self.assertEqual(self.new_failures(lambda rows: anchor(rows).update(anchor_or_plan_unit_id="N2-999999")),
                         {"ONB-018:plan_unit_anchor_missing:N2-999999"})
        self.assertIn("ONB-018:missing_anchor_path:Plans/gone.md",
                      self.new_failures(lambda rows: anchor(rows).update(path="Plans/gone.md")))

    def test_the_lines_added_after_the_register_are_exactly_what_the_commit_has_more(self) -> None:
        path = "Plans/00-plans-index.md"
        recorded = CANON.recorded_file_hashes(self.register)[path]
        self.assertEqual(CANON.dated_file_sha256(path), recorded)
        later = CANON.LINES_ADDED_AFTER_THE_REGISTER[path]
        for kept in ((), later[:1], later[1:]):
            with self.subTest(kept=kept), mock.patch.dict(CANON.LINES_ADDED_AFTER_THE_REGISTER, {path: kept}):
                self.assertNotEqual(CANON.dated_file_sha256.__wrapped__(path), recorded)

    def test_building_the_register_again_keeps_every_recorded_hash(self) -> None:
        self.assertEqual(CANON.build(self.register), self.register)

    def test_a_missing_commit_fails_every_row(self) -> None:
        CANON.dated_file_sha256.cache_clear()
        self.addCleanup(CANON.dated_file_sha256.cache_clear)
        with mock.patch.object(CANON, "OWNER_FILES_COMMIT", "0" * 40):
            stale = [failure for failure in CANON.validate(self.register) if ":owner_file_hash_not_of_its_commit:" in failure]
        self.assertEqual({failure.split(":")[0] for failure in stale},
                         {row["item_id"] for row in self.register["items"]
                          if any(not CANON.decided_as_uncheckable(row["item_id"], anchor)
                                 for anchor in row["evidence"]["exact_live_plan_anchors"])})


if __name__ == "__main__":
    unittest.main()
