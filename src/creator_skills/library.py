"""Find, read, validate, test, install and scaffold skills."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MIN_DESCRIPTION = 40


class SkillError(Exception):
    """A problem the user can fix. The CLI prints it without a traceback."""


def skills_root():
    """Skills sit inside the package when installed, at the repo root in a clone."""
    here = Path(__file__).resolve().parent
    for candidate in (here / "skills", here.parents[1] / "skills"):
        if candidate.is_dir():
            return candidate
    raise SkillError("cannot find the skills folder")


def skill_dirs(root):
    return sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))


def find(root, name):
    if not NAME.fullmatch(name):
        raise SkillError(f"invalid skill name: {name!r}")
    path = root / name
    if not path.is_dir():
        known = ", ".join(p.name for p in skill_dirs(root))
        raise SkillError(f"no skill named {name!r}. Available: {known}")
    return path


def read_skill(path):
    """Return (metadata, body). Frontmatter is limited to one-line `key: value` pairs."""
    file = path / "SKILL.md"
    if not file.is_file():
        raise SkillError(f"{path.name}: SKILL.md is missing")
    lines = file.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise SkillError(f"{path.name}: SKILL.md must start with a --- line")
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise SkillError(f"{path.name}: frontmatter is never closed with ---") from None
    meta = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep or line[0].isspace():
            raise SkillError(f"{path.name}: use one-line 'key: value' frontmatter, not {line!r}")
        value = value.strip()
        quoted = len(value) > 1 and value[0] == value[-1] and value[0] in "\"'"
        if not quoted and ": " in value:
            raise SkillError(f"{path.name}: quote the {key.strip()} value, it contains ': '")
        meta[key.strip()] = value[1:-1] if quoted else value
    return meta, "\n".join(lines[end + 1:]).strip()


def check(path):
    """Return a list of problems. An empty list means the skill is valid."""
    problems = []
    if not NAME.fullmatch(path.name) or len(path.name) > MAX_NAME:
        problems.append("folder name must be lowercase words joined by hyphens")
    try:
        meta, body = read_skill(path)
    except SkillError as error:
        return problems + [str(error)]
    if meta.get("name") != path.name:
        problems.append("'name' in SKILL.md must match the folder name")
    description = meta.get("description", "")
    if not MIN_DESCRIPTION <= len(description) <= MAX_DESCRIPTION:
        problems.append(f"description must be {MIN_DESCRIPTION}-{MAX_DESCRIPTION} characters")
    if "use when" not in description.lower():
        problems.append("description must say when to use the skill ('Use when ...')")
    if not body:
        problems.append("SKILL.md has no instructions")
    if "TODO" in description or "TODO" in body:
        problems.append("SKILL.md still contains a TODO")
    for ref in sorted(set(re.findall(r"scripts/[\w./-]+\.py", body))):
        if not (path / ref).is_file():
            problems.append(f"SKILL.md mentions {ref}, which does not exist")
    if list(path.glob("scripts/*.py")) and not list(path.glob("tests/test_*.py")):
        problems.append("skills with scripts need tests/test_*.py")
    return problems


def run_tests(path):
    """Run one skill's tests in a separate process. None means it has none."""
    if not list(path.glob("tests/test_*.py")):
        return None
    command = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    return subprocess.run(command, cwd=path).returncode == 0


def install(path, destination, force=False):
    problems = check(path)
    if problems:
        raise SkillError(f"{path.name} is not valid: {'; '.join(problems)}")
    target = destination / path.name
    if target.is_symlink():
        raise SkillError(f"{target} is a symlink, so it was left alone")
    if target.exists():
        if not force:
            raise SkillError(f"{target} already exists. Use --force to replace it")
        if not (target / "SKILL.md").is_file():
            raise SkillError(f"{target} is not a skill, so it was left alone")
        shutil.rmtree(target)
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(path, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    return target


SKILL_TEMPLATE = """---
name: {name}
description: TODO say what it does. Use when TODO list what a creator would ask for.
---

# {title}

TODO explain the steps the agent should follow.

Run:

    python3 scripts/{module}.py INPUT

## Report

TODO say what to tell the creator, and what needs their judgement.
"""

SCRIPT_TEMPLATE = '''"""TODO one line on what this script does."""

import argparse


def run(text):
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        print(run(handle.read()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

TEST_TEMPLATE = '''import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import {module}


class Test(unittest.TestCase):
    def test_replace_me(self):
        self.fail("write a real test for {module}")


if __name__ == "__main__":
    unittest.main()
'''


def scaffold(root, name):
    if not NAME.fullmatch(name) or len(name) > MAX_NAME:
        raise SkillError("use lowercase words joined by hyphens, such as hook-checker")
    path = root / name
    if path.exists():
        raise SkillError(f"{path} already exists")
    module = name.replace("-", "_")
    if module[0].isdigit():
        module = "skill_" + module
    values = {"name": name, "module": module, "title": name.replace("-", " ").capitalize()}
    (path / "scripts").mkdir(parents=True)
    (path / "tests").mkdir()
    (path / "SKILL.md").write_text(SKILL_TEMPLATE.format(**values), encoding="utf-8")
    (path / "scripts" / f"{module}.py").write_text(SCRIPT_TEMPLATE, encoding="utf-8")
    (path / "tests" / f"test_{module}.py").write_text(TEST_TEMPLATE.format(**values), encoding="utf-8")
    return path
