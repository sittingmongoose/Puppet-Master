"""S6 closure claims: a post-seal bundle may say "closed" only by citing the receipt that recorded it.

Run with ``python3 -B -m unittest discover -s scripts -p test_pm_event_token_dispositions_closure.py -v``.

Both directions are pinned. A sizing bundle still claims nothing and passes; a post-seal bundle that
copies the claims from the S8 flip receipt and pins its bytes passes; and every way of asserting
closure without that binding fails -- no pointer, a stale hash, a different head, a different
denominator, an absolute path, a bundle that also claims build authority.
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

RECEIPT = "reports/event-authority-20261124/s8-seal/S8-FLIP-RECEIPT.json"


def load_script(module_name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


m = load_script("pm_event_token_dispositions_closure_test", "scripts/pm-event-token-dispositions.py")


class ClosureClaims(unittest.TestCase):
    def test_claims_are_copied_from_the_receipt_and_bound_to_its_bytes(self):
        claims, pointer = m.closure_claims(ROOT, ROOT / RECEIPT)
        self.assertEqual(claims, {"event_authority_closed": True, "complete_denominator_known": True,
                                  "contract_depth_complete": True})
        self.assertEqual(pointer["path"], RECEIPT)
        self.assertEqual(pointer["sha256"], m.sha((ROOT / RECEIPT).read_bytes()))
        self.assertEqual(pointer["receipt_head"], "dd999be14f3f78d79e5c72e0cd53145af55e790e")
        # The receipt's own four closure fields: it records `event_authority_closed` as
        # `fresh_denominator_closed`, so the pointer copies what the receipt actually says.
        self.assertEqual(pointer["after"], {"pass": True, "fresh_denominator_closed": True,
                                            "complete_denominator_known": True,
                                            "contract_depth_complete": True})

    def test_a_receipt_that_does_not_record_closure_is_refused(self):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "receipt.json"
            document = json.loads((ROOT / RECEIPT).read_text())
            document["after"] = {**document["after"], "contract_depth_complete": False}
            path.write_text(json.dumps(document))
            with self.assertRaises(m.InputError) as raised:
                m.closure_claims(ROOT, path)
            self.assertIn("contract_depth_complete", str(raised.exception))

    def test_a_receipt_outside_the_repository_is_refused_because_the_record_cannot_name_it(self):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "receipt.json"
            path.write_text((ROOT / RECEIPT).read_text())
            with self.assertRaises(m.InputError) as raised:
                m.closure_claims(ROOT, path)
            self.assertIn("repository file", str(raised.exception))


class ClosureClaimsVerified(unittest.TestCase):
    def setUp(self):
        self.sizing = {"mode": "sizing_only_not_final_s6_ledger", "event_authority_closed": False,
                       "complete_denominator_known": False, "contract_depth_complete": False,
                       "build_or_pnc019_authority": False}
        claims, self.pointer = m.closure_claims(ROOT, ROOT / RECEIPT)
        self.post_seal = {"mode": "post_seal_closure_record", **claims, "closure": self.pointer,
                          "build_or_pnc019_authority": False}

    def test_the_sizing_shape_still_passes_and_claims_nothing(self):
        self.assertEqual(m.closure_claims_verified(self.sizing, ROOT), (True, "no closure claimed"))

    def test_the_post_seal_shape_passes_and_names_the_receipt(self):
        ok, why = m.closure_claims_verified(self.post_seal, ROOT)
        self.assertTrue(ok, why)
        self.assertIn(RECEIPT, why)

    def test_closure_without_the_receipt_is_refused(self):
        claimed = {**self.post_seal}
        claimed.pop("closure")
        self.assertFalse(m.closure_claims_verified(claimed, ROOT)[0])

    def test_a_stale_hash_is_refused(self):
        stale = {**self.post_seal, "closure": {**self.pointer, "sha256": "0" * 64}}
        ok, why = m.closure_claims_verified(stale, ROOT)
        self.assertFalse(ok)
        self.assertIn("differ from the pointer", why)

    def test_a_pointer_that_disagrees_with_the_receipt_is_refused(self):
        for field, value in [("receipt_head", "0" * 40),
                             ("denominator", {"path": "Plans/other.json", "sha256": "0" * 64}),
                             ("after", {**self.pointer["after"], "fresh_denominator_closed": False})]:
            with self.subTest(field=field):
                pointer = {**self.pointer, field: value}
                self.assertFalse(m.closure_claims_verified({**self.post_seal, "closure": pointer}, ROOT)[0])

    def test_a_pointer_that_is_not_repository_relative_is_refused(self):
        for location in (str(ROOT / RECEIPT), "../" + RECEIPT):
            with self.subTest(location=location):
                pointer = {**self.pointer, "path": location}
                self.assertFalse(m.closure_claims_verified({**self.post_seal, "closure": pointer}, ROOT)[0])

    def test_a_missing_receipt_is_refused(self):
        pointer = {**self.pointer, "path": "reports/event-authority-20261124/s8-seal/absent.json"}
        ok, why = m.closure_claims_verified({**self.post_seal, "closure": pointer}, ROOT)
        self.assertFalse(ok)
        self.assertIn("not in this checkout", why)

    def test_partial_claims_and_a_sizing_bundle_with_a_pointer_are_refused(self):
        partial = {**self.post_seal, "contract_depth_complete": False}
        self.assertFalse(m.closure_claims_verified(partial, ROOT)[0])
        pointed = {**self.sizing, "closure": self.pointer}
        self.assertFalse(m.closure_claims_verified(pointed, ROOT)[0])

    def test_build_authority_is_never_claimable(self):
        claimed = copy.deepcopy(self.post_seal)
        claimed["build_or_pnc019_authority"] = True
        ok, why = m.closure_claims_verified(claimed, ROOT)
        self.assertFalse(ok)
        self.assertIn("build_or_pnc019_authority", why)


if __name__ == "__main__":
    unittest.main()
