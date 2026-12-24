import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from creator_skills import library

GOOD = """---
name: demo
description: Counts the words in a script. Use when a creator asks how long it is.
---
Count the words.
"""


class LibraryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def make(self, text=GOOD, name="demo"):
        path = self.root / name
        path.mkdir()
        (path / "SKILL.md").write_text(text, encoding="utf-8")
        return path

    def test_valid_skill(self):
        self.assertEqual(library.check(self.make()), [])

    def test_name_must_match_folder(self):
        self.assertTrue(any("match" in p for p in library.check(self.make(name="other"))))

    def test_missing_script_is_reported(self):
        path = self.make(GOOD + "Run scripts/gone.py\n")
        self.assertTrue(any("gone.py" in p for p in library.check(path)))

    def test_unquoted_colon_is_reported(self):
        path = self.make(GOOD.replace("Counts the", "Counts: the"))
        self.assertTrue(any("quote" in p for p in library.check(path)))

    def test_unclosed_frontmatter(self):
        self.assertTrue(library.check(self.make("---\nname: demo\n")))

    def test_scaffold_needs_finishing(self):
        path = library.scaffold(self.root, "new-one")
        self.assertTrue(any("TODO" in p for p in library.check(path)))

    def test_names_cannot_escape_the_folder(self):
        for bad in ("../x", "/etc", "a/b", ""):
            with self.assertRaises(library.SkillError):
                library.find(self.root, bad)

    def test_install_only_replaces_with_force(self):
        path, out = self.make(), self.root / "out"
        target = library.install(path, out)
        (target / "mine.txt").write_text("x")
        with self.assertRaises(library.SkillError):
            library.install(path, out)
        self.assertTrue((target / "mine.txt").exists())
        library.install(path, out, force=True)
        self.assertFalse((target / "mine.txt").exists())

    def test_force_leaves_other_folders_alone(self):
        path, out = self.make(), self.root / "out"
        (out / "demo").mkdir(parents=True)
        (out / "demo" / "keep.txt").write_text("x")
        with self.assertRaises(library.SkillError):
            library.install(path, out, force=True)
        self.assertTrue((out / "demo" / "keep.txt").exists())


if __name__ == "__main__":
    unittest.main()
