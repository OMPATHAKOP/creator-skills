import sys
import unittest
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

    def test_target(self):
        self.assertEqual(st.parse_target("8:30"), 510)
        self.assertEqual(st.parse_target("8"), 480)
        with self.assertRaises(argparse.ArgumentTypeError):
            st.parse_target("8:75")

    def test_clock_rounds_up_to_the_next_minute(self):
        self.assertEqual(st.clock(59.7), "1:00")


if __name__ == "__main__":
    unittest.main()
