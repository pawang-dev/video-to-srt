import unittest

import _setup  # noqa: F401  (must come before importing skill modules)
import common


class TimeFormats(unittest.TestCase):
    def test_parse_accepts_every_documented_form(self):
        self.assertEqual(common.parse_time(12.5), 12.5)
        self.assertEqual(common.parse_time("12.5"), 12.5)
        self.assertEqual(common.parse_time("1:05.5"), 65.5)
        self.assertEqual(common.parse_time("00:01:02,500"), 62.5)
        self.assertEqual(common.parse_time("1:00:00.000"), 3600.0)

    def test_fmt_srt(self):
        self.assertEqual(common.fmt_srt(0), "00:00:00,000")
        self.assertEqual(common.fmt_srt(3661.5), "01:01:01,500")

    def test_fmt_srt_rolls_over_instead_of_printing_1000_ms(self):
        self.assertEqual(common.fmt_srt(59.9996), "00:01:00,000")

    def test_roundtrip(self):
        for t in (0.0, 0.123, 59.999, 125.25, 3599.5):
            self.assertAlmostEqual(common.parse_time(common.fmt_srt(t)), t, places=3)

    def test_fmt_short(self):
        self.assertEqual(common.fmt_short(75.3), "1:15.3")


if __name__ == "__main__":
    unittest.main()
