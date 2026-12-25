"""Estimate the narration time of a script, in total and per section."""

import argparse
import re


# Common kana, iteration marks, long vowels and Han ideographs.
JAPANESE = re.compile(r"[々〇ぁ-ゖゝ-ゟァ-ヺー-ヿ\u3400-\u4dbf\u4e00-\u9fffｦ-ﾝ][ﾞﾟ]?")


def sections(text):
    """Return the word counts without the separately timed characters."""
    return [(heading, words) for heading, words, _ in section_counts(text)]


def section_counts(text):
    """Count words and Japanese characters after removing unspoken markup."""
    text = re.sub(r"<!--.*?-->", " ", text.lstrip("\ufeff"), flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", lambda m: " " if m[0][0] == "!" else m[1], text)
    text = re.sub(r"\[[^\]]*\]", " ", text)
    found = [["(opening)", 0, 0]]
    for line in text.splitlines():
        heading = re.match(r"\s*#{1,6}\s+(.*)", line)
        if heading:
            found.append([heading[1].strip(" #"), 0, 0])
        else:
            line, chars = JAPANESE.subn(" ", line)
            found[-1][2] += chars
            found[-1][1] += len(re.findall(r"\w+(?:['’.,:-]\w+)*", line))
    if not any(found[0][1:]):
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
    parser.add_argument("--cpm", type=pace, default=300.0,
                        help="Japanese characters per minute (default 300)")
    parser.add_argument("--target", type=parse_target, help="target length, such as 8:30")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        found = section_counts(handle.read())

    def report(heading, words, chars):
        seconds = words * 60 / args.wpm + chars * 60 / args.cpm
        counts = []
        if words or not chars:
            counts.append(f"{words:>6} words")
        if chars:
            counts.append(f"{chars:>6} characters")
        print(f"{clock(seconds):>7}  {' + '.join(counts)}  {heading}")
        return seconds

    for heading, words, chars in found:
        report(heading, words, chars)
    total_words = sum(words for _, words, _ in found)
    total_chars = sum(chars for _, _, chars in found)
    rates = []
    if total_words or not total_chars:
        rates.append(f"{args.wpm:g} words per minute")
    if total_chars:
        rates.append(f"{args.cpm:g} characters per minute")
    seconds = report("TOTAL at " + " and ".join(rates), total_words, total_chars)
    if args.target is not None:
        gap = round(seconds) - args.target
        side = "over" if gap > 0 else "under"
        message = f"{clock(abs(gap))} {side} target"
        if not total_chars:
            message += f", about {round(abs(gap) * args.wpm / 60)} words"
        elif not total_words:
            message += f", about {round(abs(gap) * args.cpm / 60)} characters"
        print("On target" if gap == 0 else message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
