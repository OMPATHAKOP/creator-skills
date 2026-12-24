import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import claim_ledger as cl

HEAD = "| # | Claim | Why | Status | Source |\n|---|---|---|---|---|\n"


class Test(unittest.TestCase):
    def test_finds_claims_and_skips_the_rest(self):
        text = "# 1453\nThe siege lasted 53 days. It was cold.\n\nIt was the largest cannon. [Map 3]"
        expected = [
            ("The siege lasted 53 days.", ["number"]),
            ("It was the largest cannon.", ["superlative"]),
        ]
        self.assertEqual(list(cl.claims(text)), expected)
        self.assertEqual(list(cl.claims(text, lang="en")), expected)

    def test_spanish_numbers_superlatives_and_attributions(self):
        text = (
            "Costó 1.234,50 euros. Llegó a un millón de lectores. Fue la más rápida. "
            "¡Fue la única vez! ¿Fue el primer intento? "
            "SEGÚN la Dra. Ruiz, hace frío. Hacía viento."
        )
        self.assertEqual(list(cl.claims(text, lang="es")), [
            ("Costó 1.234,50 euros.", ["number"]),
            ("Llegó a un millón de lectores.", ["number"]),
            ("Fue la más rápida.", ["superlative"]),
            ("¡Fue la única vez!", ["superlative"]),
            ("¿Fue el primer intento?", ["superlative"]),
            ("SEGÚN la Dra. Ruiz, hace frío.", ["attribution"]),
        ])

    def test_spanish_preserves_original_spelling_and_abbreviations(self):
        text = "Segu\u0301n Ruiz, EE. UU. llegó a un millo\u0301n de lectores."
        self.assertEqual(list(cl.claims(text, lang="es")), [(text, ["number", "attribution"])])

    def test_spanish_comparatives_are_not_superlatives(self):
        text = "Ana es mayor que Luis. Entró en la Plaza Mayor. Fue la mejor."
        self.assertEqual(list(cl.claims(text, lang="es")), [("Fue la mejor.", ["superlative"])])

    def test_spanish_quotes_end_a_sentence(self):
        self.assertEqual(list(cl.claims("«¡Hola!» Llegó a mil personas.", lang="es")), [
            ("«¡Hola!»", ["quote"]),
            ("Llegó a mil personas.", ["number"]),
        ])

    def test_build_can_select_spanish(self):
        with TemporaryDirectory() as folder:
            script = Path(folder) / "script.md"
            script.write_text("Según Ruiz, fue la última vez.", encoding="utf-8")
            stdout = StringIO()
            with redirect_stdout(stdout):
                result = cl.main(["build", str(script), "--lang", "es"])
        self.assertEqual(result, 0)
        self.assertEqual(stdout.getvalue(), HEAD + (
            "| 1 | Según Ruiz, fue la última vez. | superlative, attribution | unverified | |\n"
        ))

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
