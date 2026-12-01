from __future__ import annotations

import json
import subprocess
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
# Every interior chunk is full width and all nines: a 1,000-digit chunk or a lost zero shows here.
ALL_NINES = 10 ** 4400 - 1
ALL_NINES_DIGITS = str(Decimal(ALL_NINES))
# 4,302 digits with a single low digit: the padding of every interior chunk is carried by this one.
PADDED = 10 ** 4301 + 1
PADDED_DIGITS = str(Decimal(PADDED))
# Run under the lowest cap CPython accepts, so the fallback has to work inside the process's own cap.
LOW_CAP_CHILD = """
import sys
from decimal import Decimal
sys.path.insert(0, sys.argv[1] + '/scripts')
import pm_goal_test_owner_adapters as A
import pm_goal_test_demo_cf01 as D
cap = sys.get_int_max_str_digits()
for value in (10 ** 640 + 7, 10 ** 4400 - 1):
    want = str(Decimal(value))
    assert A.exact_json({'probe': value}).decode('utf-8') == '{"probe":%s}' % want
    assert D.source_json({'probe': value}).decode('utf-8') == '{"probe":%s}' % want
assert cap == 640, cap
assert sys.get_int_max_str_digits() == 640
print('ok')
"""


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

    def test_full_width_interior_chunks_keep_every_digit(self):
        self.assertEqual(owner_adapters.exact_json({"probe": ALL_NINES}).decode("utf-8"),
                         '{"probe":%s}' % ALL_NINES_DIGITS)
        self.assertEqual(demo_cf01.source_json({"probe": ALL_NINES}).decode("utf-8"),
                         '{"probe":%s}' % ALL_NINES_DIGITS)

    def test_interior_chunk_padding_keeps_every_digit(self):
        self.assertEqual(owner_adapters.exact_json({"probe": PADDED}).decode("utf-8"),
                         '{"probe":%s}' % PADDED_DIGITS)
        self.assertEqual(demo_cf01.source_json({"probe": PADDED}).decode("utf-8"),
                         '{"probe":%s}' % PADDED_DIGITS)

    def test_a_lower_process_digit_cap_still_writes_every_digit(self):
        child = subprocess.run([sys.executable, "-B", "-X", "int_max_str_digits=640", "-c", LOW_CAP_CHILD,
                                str(ROOT)], capture_output=True, text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        self.assertEqual(child.stdout.strip(), "ok")

    def test_the_global_int_limit_is_left_alone(self):
        before = sys.get_int_max_str_digits()
        owner_adapters.exact_json({"probe": OVER_CAP})
        demo_cf01.source_json({"probe": OVER_CAP})
        self.assertEqual(sys.get_int_max_str_digits(), before)


if __name__ == "__main__":
    unittest.main()
