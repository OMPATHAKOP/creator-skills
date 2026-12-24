"""Check the chapter timestamps in a YouTube description."""

import argparse
import re
import sys

LINE = re.compile(r"^\s*[-*•(\[]*\s*((?:\d+:)?\d{1,2}:\d{2})(?![\d:])[)\]]*\s*(?:[-–—:|]\s*)?(.*?)\s*$")


def to_seconds(stamp):
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def running_time(value):
    if not re.fullmatch(r"(?:\d+:)?\d{1,2}:\d{2}", value):
        raise argparse.ArgumentTypeError("use m:ss or h:mm:ss")
    return to_seconds(value)


def parse(text):
    """Return a list of (stamp, seconds, title) for lines that start with a timestamp."""
    matches = (LINE.match(line) for line in text.lstrip("\ufeff").splitlines())
    return [(m[1], to_seconds(m[1]), m[2]) for m in matches if m]


def check(chapters, length=None):
    problems = []
    if chapters[0][1] != 0:
        problems.append(f"the first chapter starts at {chapters[0][0]}, not 0:00")
    if len(chapters) < 3:
        problems.append(f"only {len(chapters)} chapters, at least 3 are needed")
    for i, (stamp, start, title) in enumerate(chapters):
        if not title:
            problems.append(f"{stamp} has no title")
        if any(int(part) > 59 for part in stamp.split(":")[1:]):
            problems.append(f"{stamp} is not a valid time")
        last = i + 1 == len(chapters)
        end = length if last else chapters[i + 1][1]
        if end is None:
            continue
        if end <= start:
            problems.append(f"{stamp} starts after the video ends" if last
                            else f"{chapters[i + 1][0]} is not later than {stamp}")
        elif end - start < 10:
            problems.append(f"{stamp} lasts {end - start}s, at least 10s is needed")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--length", type=running_time, help="video running time, such as 12:40")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        chapters = parse(handle.read())
    if not chapters:
        print("No chapters found. Start each line with a time, such as 0:00 Intro", file=sys.stderr)
        return 2
    problems = check(chapters, args.length)
    for problem in problems:
        print(problem)
    print(f"{len(chapters)} chapters checked, {len(problems)} problems found")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
