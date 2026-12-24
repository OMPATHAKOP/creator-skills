"""Estimate the narration time of a script, in total and per section."""

import argparse
import re


def sections(text):
    """Return a list of (heading, word_count), ignoring [notes], comments and markup."""
    text = re.sub(r"<!--.*?-->", " ", text.lstrip("\ufeff"), flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", lambda m: " " if m[0][0] == "!" else m[1], text)
    text = re.sub(r"\[[^\]]*\]", " ", text)
    found = [["(opening)", 0]]
    for line in text.splitlines():
        heading = re.match(r"\s*#{1,6}\s+(.*)", line)
        if heading:
            found.append([heading[1].strip(" #"), 0])
        else:
            found[-1][1] += len(re.findall(r"\w+(?:['’.,:-]\w+)*", line))
    if found[0][1] == 0:
        found.pop(0)
    return [tuple(item) for item in found]


def parse_target(value):
    match = re.fullmatch(r"(\d+)(?::([0-5]\d))?", value)
    if not match:
        raise argparse.ArgumentTypeError("use minutes or m:ss, such as 8 or 8:30")
    return int(match[1]) * 60 + int(match[2] or 0)


def pace(value):
    number = float(value)
    if not 0 < number < 1000:
        raise argparse.ArgumentTypeError("must be between 0 and 1000")
    return number


def clock(seconds):
    seconds = round(seconds)
    return f"{seconds // 60}:{seconds % 60:02}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--wpm", type=pace, default=150.0, help="words per minute (default 150)")
    parser.add_argument("--target", type=parse_target, help="target length, such as 8:30")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        found = sections(handle.read())
    for heading, words in found:
        print(f"{clock(words * 60 / args.wpm):>7}  {words:>6} words  {heading}")
    total = sum(words for _, words in found)
    seconds = total * 60 / args.wpm
    print(f"{clock(seconds):>7}  {total:>6} words  TOTAL at {args.wpm:g} words per minute")
    if args.target is not None:
        gap = round(seconds) - args.target
        words = round(abs(gap) * args.wpm / 60)
        side = "over" if gap > 0 else "under"
        print("On target" if gap == 0 else f"{clock(abs(gap))} {side} target, about {words} words")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
