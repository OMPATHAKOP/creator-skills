import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import argparse

import script_timer as st


class Test(unittest.TestCase):
    def test_sections_and_notes(self):
        text = "# Hook\nThe city fell. [B-roll: old\nmap]\n## Part two\nIt didn't last 1,200 years.\n"
        self.assertEqual(st.sections(text), [("Hook", 3), ("Part two", 5)])

    def test_opening_before_first_heading(self):
        self.assertEqual(st.sections("Two words\n# A\nthree"), [("(opening)", 2), ("A", 1)])

    def test_markup_is_not_counted(self):
        text = "**Bold** move <!-- cut this --> - ![alt text](a.png) [linked words](http://x.y)"
        self.assertEqual(st.sections(text), [("(opening)", 4)])

    def test_empty_script(self):
        self.assertEqual(st.sections(""), [])

    def report(self, text, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "script.md"
            path.write_text(text, encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                st.main([str(path), *args])
            return output.getvalue().splitlines()

    def test_japanese_uses_characters_and_skips_notes(self):
        text = "# 朝\nおはよう、世界！[音楽]<!-- 休み -->\n## 夜\nまたね。"
        lines = self.report(text, "--cpm", "60", "--target", "0:08")
        self.assertEqual(lines[0].split(), ["0:06", "6", "characters", "朝"])
        self.assertEqual(lines[1].split(), ["0:03", "3", "characters", "夜"])
        self.assertIn("0:09", lines[2])
        self.assertIn("0:01 over target", lines[3])
        self.assertIn("0:01", self.report("こんにちは。")[0])

    def test_katakana_and_half_width_voicing_marks(self):
        self.assertEqual(st.section_counts("ゲーム・ｹﾞｰﾑ"), [("(opening)", 0, 6)])

    def test_mixed_script_adds_times_without_double_counting(self):
        lines = self.report("Start東京へgo！", "--wpm", "60", "--cpm", "30", "--target", "0:08")
        self.assertIn("2 words", lines[0])
        self.assertIn("3 characters", lines[0])
        self.assertIn("0:08", lines[1])
        self.assertEqual(lines[2], "On target")

    def test_english_report_unchanged(self):
        lines = self.report("Don't stop.", "--cpm", "90", "--target", "0:03")
        self.assertEqual(lines, [
            "   0:01       2 words  (opening)",
            "   0:01       2 words  TOTAL at 150 words per minute",
            "0:02 under target, about 5 words",
        ])

    def test_target(self):
        self.assertEqual(st.parse_target("8:30"), 510)
        self.assertEqual(st.parse_target("8"), 480)
        with self.assertRaises(argparse.ArgumentTypeError):
            st.parse_target("8:75")

    def test_clock_rounds_up_to_the_next_minute(self):
        self.assertEqual(st.clock(59.7), "1:00")


if __name__ == "__main__":
    unittest.main()
