from __future__ import annotations

import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_goal_test_demo_cf01 as demo_cf01
import pm_goal_test_owner_adapters as owner_adapters

# 4,400 decimal digits: one more than CPython's 4,300-digit int-to-str cap, so str(),
# json.dumps() and json.loads() all raise ValueError on it. Decimal is not subject to the cap.
OVER_CAP = 10 ** 4399 + 7
OVER_CAP_DIGITS = str(Decimal(OVER_CAP))
NESTED = {"a": [OVER_CAP, -OVER_CAP], "b": {"c": 1}}
NESTED_DIGITS = '{"a":[%s,-%s],"b":{"c":1}}' % (OVER_CAP_DIGITS, OVER_CAP_DIGITS)
BELOW_CAP = {"b": [1, -2, None, True, False], "a": "é", "c": {"d": 0}}


class ExactJsonDigitsTest(unittest.TestCase):
    def test_the_probe_is_over_the_cap(self):
        self.assertGreater(len(OVER_CAP_DIGITS), 4300)
        with self.assertRaises(ValueError):
            json.dumps(OVER_CAP)

    def test_over_cap_integer_keeps_every_digit(self):
        self.assertEqual(owner_adapters.exact_json({"probe": OVER_CAP}).decode("utf-8"),
                         '{"probe":%s}' % OVER_CAP_DIGITS)

    def test_over_cap_integer_nested_and_negative(self):
        self.assertEqual(owner_adapters.exact_json(NESTED).decode("utf-8"), NESTED_DIGITS)

    def test_below_cap_tree_keeps_json_dumps_bytes(self):
        expected = json.dumps(BELOW_CAP, ensure_ascii=False, separators=(",", ":"), sort_keys=True,
                              allow_nan=False).encode("utf-8")
        self.assertEqual(owner_adapters.exact_json(BELOW_CAP), expected)

    def test_demo_source_json_keeps_every_digit(self):
        self.assertEqual(demo_cf01.source_json(NESTED).decode("utf-8"), NESTED_DIGITS)

    def test_the_global_int_limit_is_left_alone(self):
        before = sys.get_int_max_str_digits()
        owner_adapters.exact_json({"probe": OVER_CAP})
        demo_cf01.source_json({"probe": OVER_CAP})
        self.assertEqual(sys.get_int_max_str_digits(), before)


if __name__ == "__main__":
    unittest.main()
