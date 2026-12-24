"""Check SRT or WebVTT captions for timing and readability problems."""

import argparse
import html
import re
import sys

STAMP = r"(?:\d+:)?\d{1,2}:\d{2}[.,]\d{3}"
TIMING = re.compile(rf"^\s*({STAMP})\s+-->\s+({STAMP})")


def to_ms(stamp):
    clock, millis = re.split(r"[.,]", stamp)
    total = 0
    for part in clock.split(":"):
        total = total * 60 + int(part)
    return total * 1000 + int(millis)


def parse(text):
    """Return a list of (start_ms, end_ms, lines)."""
    cues = []
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    for block in re.split(r"\n\s*\n", text):
        lines = block.strip("\n").split("\n")
        for i, line in enumerate(lines):
            match = TIMING.match(line)
            if match:
                words = [html.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in lines[i + 1:]]
                cues.append((to_ms(match[1]), to_ms(match[2]), [w for w in words if w]))
                break
    return cues


def check(cues, max_line=42, max_lines=2, max_cps=20.0, min_seconds=0.8, max_seconds=7.0):
    problems = []
    previous_end = 0
    for number, (start, end, lines) in enumerate(cues, 1):
        def add(message):
            problems.append((number, start, message))

        if start < previous_end:
            add(f"overlaps an earlier cue by {(previous_end - start) / 1000:.2f}s")
        previous_end = max(previous_end, end)
        if not lines:
            add("has no text")
        if len(lines) > max_lines:
            add(f"has {len(lines)} lines (limit {max_lines})")
        for line in lines:
            if len(line) > max_line:
                add(f"has a {len(line)}-character line (limit {max_line})")
        if end <= start:
            add("ends before it starts")
            continue
        seconds = (end - start) / 1000
        if seconds < min_seconds:
            add(f"is on screen for {seconds:.2f}s (minimum {min_seconds:g}s)")
        if seconds > max_seconds:
            add(f"is on screen for {seconds:.2f}s (maximum {max_seconds:g}s)")
        cps = len(" ".join(lines)) / seconds
        if cps > max_cps:
            add(f"reads at {cps:.1f} characters a second (limit {max_cps:g})")
    return problems


def clock(ms):
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-line", type=int, default=42)
    parser.add_argument("--max-lines", type=int, default=2)
    parser.add_argument("--max-cps", type=float, default=20.0)
    parser.add_argument("--min-seconds", type=float, default=0.8)
    parser.add_argument("--max-seconds", type=float, default=7.0)
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        cues = parse(handle.read())
    if not cues:
        print("No captions found. Is this an SRT or WebVTT file?", file=sys.stderr)
        return 2
    problems = check(cues, args.max_line, args.max_lines, args.max_cps, args.min_seconds, args.max_seconds)
    for number, start, message in problems:
        print(f"cue {number} at {clock(start)} {message}")
    print(f"{len(cues)} cues checked, {len(problems)} problems found")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
