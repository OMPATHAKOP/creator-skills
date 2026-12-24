import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import caption_checker as cc

SRT = "1\n00:00:01,000 --> 00:00:03,000\nHello there.\n\n2\n00:00:03,000 --> 00:00:05,000\n<i>Tom &amp; Jo</i>\n"


class Test(unittest.TestCase):
    def messages(self, *cues, **limits):
        return " | ".join(m for _, _, m in cc.check(list(cues), **limits))

    def test_clean_srt(self):
        cues = cc.parse("\ufeff" + SRT.replace("\n", "\r\n"))
        self.assertEqual(cues[1], (3000, 5000, ["Tom & Jo"]))
        self.assertEqual(cc.check(cues), [])

    def test_vtt_without_hours_and_with_settings(self):
        cues = cc.parse("WEBVTT\n\nNOTE hi\n\nintro\n00:01.500 --> 00:03.000 align:start\nHi all\n")
        self.assertEqual(cues, [(1500, 3000, ["Hi all"])])

    def test_overlap_with_a_long_earlier_cue(self):
        found = self.messages((0, 6000, ["one"]), (1000, 2000, ["two"]), (3000, 4000, ["three"]))
        self.assertEqual(found.count("overlaps"), 2)

    def test_reading_speed_and_line_length(self):
        found = self.messages((0, 1000, ["x" * 50]))
        self.assertIn("50.0 characters a second", found)
        self.assertIn("50-character line", found)

    def test_bad_durations(self):
        self.assertIn("ends before", self.messages((2000, 1000, ["a"])))
        self.assertIn("minimum", self.messages((0, 100, ["a"])))
        self.assertIn("maximum", self.messages((0, 9000, ["a"])))

    def test_limits_can_change(self):
        self.assertEqual(self.messages((0, 9000, ["a"]), max_seconds=10), "")


if __name__ == "__main__":
    unittest.main()
