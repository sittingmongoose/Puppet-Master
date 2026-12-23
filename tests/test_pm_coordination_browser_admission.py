import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_pm_coordination_events import (  # noqa: E402
    CHECK,
    PREP_LEDGER,
    PREP_REGISTRY,
    admitted,
    documents,
    module,
    with_row,
)

BROWSER = module("coordination_browser_validation", "scripts/pm-browser-event-admission.py")


class BrowserValidationAfterAdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first = admitted(PREP_LEDGER, 0)
        cls.first_registry = with_row(PREP_REGISTRY, cls.first["rows"][0]["registry_row"])
        first = cls.first["rows"][0]["registry_row"]
        cls.records_before_the_first = {pin: digest for pin, digest in BROWSER.admitted_record_rows().items()
                                        if pin != (first["family_id"], first["event_type"])}

    def test_browser_validate_passes_after_a_simulated_first_admission(self):
        with patch.object(BROWSER, "load_json", side_effect=documents(self.first_registry, self.first)(BROWSER.load_json)), \
                patch.object(BROWSER, "admitted_record_rows", return_value=self.records_before_the_first):
            report = BROWSER.validate()
        browser = sum(1 for row in CHECK.load("Plans/browser_event_admission.json")["rows"] if row["admission_status"] == CHECK.ADMITTED)
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["registry_family_count"], len(PREP_REGISTRY["families"]) + 1)
        self.assertEqual(report["admitted_scoped_event_families"], browser)


if __name__ == "__main__":
    unittest.main()
