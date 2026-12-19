import copy
import json
import site
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
sys.path.insert(0, str(REPO / "scripts"))

import pm_dch_stop as stop  # noqa: E402
import pm_ea_admission_mode as admission_mode  # noqa: E402


def live_registry():
    return json.loads((REPO / "Plans" / "event_family_registry.json").read_text())


def without_row(registry):
    changed = copy.deepcopy(registry)
    changed["families"] = [f for f in changed["families"] if f.get("event_type") != stop.EVENT]
    return changed


def unadmitted_row(registry):
    changed = copy.deepcopy(registry)
    row = next(f for f in changed["families"] if f.get("event_type") == stop.EVENT)
    row["family_revision"] = "9.9.9"
    return changed


class DchStopRegistration(unittest.TestCase):
    def setUp(self):
        admission_mode.reset_caches()

    def test_live_registration_is_admitted(self):
        self.assertIsNone(stop.registration_refusal(stop.EVENT, live_registry()))

    def test_missing_registry_row_is_refused(self):
        self.assertIsNotNone(stop.registration_refusal(stop.EVENT, without_row(live_registry())))

    def test_unadmitted_registry_row_is_refused(self):
        note = stop.registration_refusal(stop.EVENT, unadmitted_row(live_registry()))
        self.assertIsNotNone(note)
        self.assertTrue(note.startswith(" (admission mode refused: "), note)


if __name__ == "__main__":
    unittest.main()
