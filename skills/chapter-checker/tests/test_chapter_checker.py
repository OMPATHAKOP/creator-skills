import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chapter_checker as ch


class Test(unittest.TestCase):
    def problems(self, text, length=None):
        return " | ".join(ch.check(ch.parse(text), length))

    def test_good_list_in_mixed_styles(self):
        text = "My video!\n0:00 Intro\n- 01:10 - The siege\n(1:02:03) Aftermath\nSee 4:20 for more"
        self.assertEqual([c[1:] for c in ch.parse(text)], [(0, "Intro"), (70, "The siege"), (3723, "Aftermath")])
        self.assertEqual(self.problems(text), "")

    def test_must_start_at_zero_with_three(self):
        found = self.problems("0:05 A\n1:00 B")
        self.assertIn("not 0:00", found)
        self.assertIn("only 2", found)

    def test_short_and_out_of_order(self):
        found = self.problems("0:00 A\n0:05 B\n2:00 C\n1:00 D")
        self.assertIn("lasts 5s", found)
        self.assertIn("1:00 is not later than 2:00", found)

    def test_length_checks_the_last_chapter(self):
        text = "0:00 A\n1:00 B\n2:00 C"
        self.assertIn("lasts 5s", self.problems(text, 125))
        self.assertIn("after the video ends", self.problems(text, 100))

    def test_missing_title_and_impossible_time(self):
        found = self.problems("0:00 A\n1:00\n2:75 C")
        self.assertIn("1:00 has no title", found)
        self.assertIn("2:75 is not a valid time", found)


if __name__ == "__main__":
    unittest.main()
