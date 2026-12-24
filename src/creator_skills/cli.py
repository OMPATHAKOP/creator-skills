"""Command line for creator-skills."""

import argparse
import sys
from pathlib import Path

from . import __version__, library


def selected(root, names):
    return [library.find(root, name) for name in names] if names else library.skill_dirs(root)


def cmd_list(root, args):
    for path in library.skill_dirs(root):
        meta, _ = library.read_skill(path)
        print(f"{path.name}\n    {meta.get('description', '')}")
    return 0


def cmd_show(root, args):
    print((library.find(root, args.name) / "SKILL.md").read_text(encoding="utf-8"))
    return 0


def cmd_check(root, args):
    failed = False
    for path in selected(root, args.names):
        problems = library.check(path)
        print(f"{'FAIL' if problems else 'ok  '}  {path.name}")
        for problem in problems:
            print(f"      - {problem}")
        failed = failed or bool(problems)
    return int(failed)


def cmd_test(root, args):
    failed = []
    for path in selected(root, args.names):
        print(f"== {path.name}", flush=True)
        result = library.run_tests(path)
        if result is None:
            print("no tests")
        elif not result:
            failed.append(path.name)
    if failed:
        print(f"Failed: {', '.join(failed)}")
    return int(bool(failed))


def cmd_install(root, args):
    if not args.names and not args.all:
        raise library.SkillError("name at least one skill, or pass --all")
    if args.dest:
        destination = Path(args.dest).expanduser()
    elif args.project:
        destination = Path.cwd() / ".claude" / "skills"
    else:
        destination = Path.home() / ".claude" / "skills"
    for path in selected(root, [] if args.all else args.names):
        print(f"installed {library.install(path, destination, args.force)}")
    return 0


def cmd_new(root, args):
    print(f"created {library.scaffold(root, args.name)}")
    print(f"Fill in the TODOs, then run: creator-skills check {args.name}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="creator-skills", description="Agent skills for video creators.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("list", help="list every skill").set_defaults(run=cmd_list)
    show = commands.add_parser("show", help="print a skill's instructions")
    show.add_argument("name")
    show.set_defaults(run=cmd_show)
    for name, run, text in (("check", cmd_check, "validate skills"), ("test", cmd_test, "run skill tests")):
        command = commands.add_parser(name, help=text)
        command.add_argument("names", nargs="*", help="default: every skill")
        command.set_defaults(run=run)
    install = commands.add_parser("install", help="copy skills to where your agent looks for them")
    install.add_argument("names", nargs="*")
    install.add_argument("--all", action="store_true")
    install.add_argument("--force", action="store_true", help="replace a skill that is already installed")
    where = install.add_mutually_exclusive_group()
    where.add_argument("--project", action="store_true", help="use ./.claude/skills, not ~/.claude/skills")
    where.add_argument("--dest", help="use another skills folder")
    install.set_defaults(run=cmd_install)
    new = commands.add_parser("new", help="start a new skill from the template")
    new.add_argument("name")
    new.set_defaults(run=cmd_new)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(library.skills_root(), args)
    except library.SkillError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
