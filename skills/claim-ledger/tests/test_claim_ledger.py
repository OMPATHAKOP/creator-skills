import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import claim_ledger as cl

HEAD = "| # | Claim | Why | Status | Source |\n|---|---|---|---|---|\n"


class Test(unittest.TestCase):
    def test_finds_claims_and_skips_the_rest(self):
        text = "# 1453\nThe siege lasted 53 days. It was cold.\n\nIt was the largest cannon. [Map 3]"
        self.assertEqual(list(cl.claims(text)), [
            ("The siege lasted 53 days.", ["number"]),
            ("It was the largest cannon.", ["superlative"]),
        ])

    def test_abbreviations_do_not_split(self):
        self.assertEqual(list(cl.sentences("Dr. Smith left. He ran.")), ["Dr. Smith left.", "He ran."])

    def test_list_items_are_separate(self):
        self.assertEqual(list(cl.sentences("- One here\n- Two here")), ["One here", "Two here"])

    def test_new_ledger_is_all_unverified(self):
        count, problems = cl.check(cl.build("It cost 5 | 6 coins. It took 9 years."))
        self.assertEqual((count, problems), (2, ["claim 1: unverified", "claim 2: unverified"]))

    def test_finished_ledger_passes(self):
        rows = "| 1 | a | number | verified | https://example.org |\n| 2 | b | quote | opinion | |\n"
        self.assertEqual(cl.check(HEAD + rows), (2, []))

    def test_verified_needs_a_source(self):
        _, problems = cl.check(HEAD + "| 1 | a | number | verified | |\n")
        self.assertEqual(problems, ["claim 1: verified but no source given"])

    def test_bad_rows(self):
        _, problems = cl.check(HEAD + "| 1 | a | number | maybe | x |\n| 2 | b |\n")
        self.assertEqual(len(problems), 2)


if __name__ == "__main__":
    unittest.main()
