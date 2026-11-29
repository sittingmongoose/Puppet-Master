from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_goal_test_storage as storage

# 10**15 ms is year 33658 in UTC: a modeled clock can be advanced there, and CV-253's
# storage_utc_z profile names years 1..9999 only, so the formatter must refuse with a code.
FAR_FUTURE_MS = 10 ** 15
LAST_NAMABLE_MS = 253_402_300_799_000  # 9999-12-31T23:59:59.000Z


class ClockFormatRangeTest(unittest.TestCase):
    def test_far_future_clock_refuses_with_a_code(self):
        with self.assertRaises(storage.StorageRefusal) as caught:
            storage.format_ms(FAR_FUTURE_MS)
        self.assertEqual(caught.exception.code, "clock/format/range")

    def test_the_unsigned_clock_ceiling_refuses_with_a_code(self):
        with self.assertRaises(storage.StorageRefusal) as caught:
            storage.format_ms(2 ** 64 - 1)
        self.assertEqual(caught.exception.code, "clock/format/range")

    def test_the_last_namable_second_still_formats(self):
        self.assertEqual(storage.format_ms(LAST_NAMABLE_MS), "9999-12-31T23:59:59.000Z")

    def test_an_ordinary_clock_still_formats(self):
        self.assertEqual(storage.format_ms(1_000_000_000_000), "2001-09-09T01:46:40.000Z")


if __name__ == "__main__":
    unittest.main()
