import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_browser_event_admission import (  # noqa: E402
    GATE,
    ROOT,
    ROWS,
)


PREPARATION_CLAUSE = (
    "Prepared without admission: its row in `Plans/browser_event_admission.json` stays "
    "`prepared_not_admitted`, the family is absent from `Plans/event_family_registry.json`, "
    "an append returns `missing_event_registration`, and no checkpoint advances."
)


class BrowserOwnerTextTests(unittest.TestCase):
    def test_all_s4b_admitted_owners_refuse_historical_preparation_claim(self):
        import pm_s4b_browser_events as s4b

        path = ROOT / "Plans/Section15_MVP_Promoted_Features_Spec.md"
        current = path.read_text(encoding="utf-8")
        self.assertEqual(len(s4b.FAMILIES), 51)
        self.assertEqual(s4b.spec_consistency(), [])
        historical = current
        for family, spec in s4b.FAM.items():
            with self.subTest(family=family):
                row = ROWS[family]
                self.assertEqual(row["admission_status"], "admitted_static_contract")
                self.assertEqual(GATE.browser_program_binding_failures(row), [])
                section = GATE._anchor_section(current, spec["semantic_anchor"])
                original = next(line for line in section.splitlines() if "Preparation outcome" in line)
                historical = historical.replace(original, original.split("Preparation outcome")[0] + PREPARATION_CLAUSE, 1)

        read_text = Path.read_text

        def historical_owner(target, *args, **kwargs):
            return historical if target == path else read_text(target, *args, **kwargs)

        source_text = GATE.source_text

        def historical_source(target):
            return historical if target == path else source_text(target)

        with patch.object(Path, "read_text", historical_owner), patch.object(GATE, "source_text", historical_source):
            for family in s4b.FAMILIES:
                with self.subTest(family=family):
                    self.assertEqual(GATE.browser_program_binding_failures(ROWS[family]),
                                     ["browser_program_section15_text"])
            self.assertEqual(set(s4b.spec_consistency()),
                             {(family, "section15_admission_status") for family in s4b.FAMILIES})

    def test_an_owner_that_says_both_registered_and_prepared_is_refused(self):
        import pm_s4b_browser_events as s4b

        path = ROOT / "Plans/Section15_MVP_Promoted_Features_Spec.md"
        source_text = GATE.source_text
        contradicting = source_text(path)
        for spec in s4b.FAM.values():
            section = GATE._anchor_section(contradicting, spec["semantic_anchor"])
            outcome = next(line for line in section.splitlines() if "Preparation outcome" in line)
            contradicting = contradicting.replace(outcome, outcome + " " + PREPARATION_CLAUSE, 1)

        def contradicting_source(target):
            return contradicting if target == path else source_text(target)

        with patch.object(GATE, "source_text", contradicting_source):
            for family in s4b.FAMILIES:
                with self.subTest(family=family):
                    self.assertEqual(GATE.browser_program_binding_failures(ROWS[family]),
                                     ["browser_program_section15_text"])

    def test_storage_reference_shape_and_cross_family_refusals(self):
        schema = GATE.load_json("Plans/browser_event_admission.schema.json")
        admission = GATE.load_json("Plans/browser_event_admission.json")
        self.assertEqual(list(GATE.Draft202012Validator(schema).iter_errors(admission)), [])
        row = next(r for r in admission["rows"] if r["event_type"] == "browser.workspace.closed")
        prop = schema["properties"]["rows"]["items"]["properties"]["authority_contract_ref"]
        for ref in ("Plans/other.md#SP-2500", "Plans/storage-plan.md#SP-x", "Plans/storage-plan.md#SP-02500",
                    "Plans/storage-plan.md#SP-2500/trailing", "Plans/storage-plan.md#SP-2500x"):
            with self.subTest(ref=ref):
                self.assertTrue(list(GATE.Draft202012Validator(prop).iter_errors(ref)))
        wrong = dict(row, authority_contract_ref="Plans/storage-plan.md#SP-2501")
        self.assertEqual(list(GATE.Draft202012Validator(prop).iter_errors(wrong["authority_contract_ref"])), [])
        self.assertTrue(GATE.browser_program_binding_failures(wrong))
        self.assertEqual(GATE.browser_program_binding_failures(row), [])


if __name__ == "__main__":
    unittest.main()
