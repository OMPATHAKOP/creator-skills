"""Convert SRT and WebVTT captions without changing cue times or text."""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


SRT_STAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
VTT_STAMP = r"(?:[0-9]{2,}:)?[0-5][0-9]:[0-5][0-9]\.[0-9]{3}"
TIMING = {
    "srt": re.compile(rf"({SRT_STAMP})[ \t]+-->[ \t]+({SRT_STAMP})"),
    "vtt": re.compile(rf"({VTT_STAMP})[ \t]+-->[ \t]+({VTT_STAMP})(?:[ \t]+(.+))?"),
}


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    lines: tuple


def to_ms(stamp):
    clock, milliseconds = re.split(r"[.,]", stamp)
    seconds = 0
    for part in clock.split(":"):
        seconds = seconds * 60 + int(part)
    return seconds * 1000 + int(milliseconds)


def clock(ms, separator):
    return (f"{ms // 3600000:02}:{ms // 60000 % 60:02}:"
            f"{ms // 1000 % 60:02}{separator}{ms % 1000:03}")


def blocks(text):
    """Split on blank lines without stripping the caption payload."""
    block = []
    for line in text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip(" \t"):
            block.append(line)
        elif block:
            yield block
            block = []
    if block:
        yield block


def parse(text, source):
    """Return (cues, warnings); reject bad cue blocks instead of dropping them."""
    if source not in TIMING:
        raise ValueError("source must be srt or vtt")
    parts = list(blocks(text))
    warnings = []
    if source == "vtt":
        if not parts or not re.fullmatch(r"WEBVTT(?:[ \t].*)?", parts[0][0]):
            raise ValueError("WebVTT input must start with WEBVTT")
        header = parts.pop(0)
        if any("-->" in line for line in header):
            raise ValueError("WebVTT header must be followed by a blank line")
        if any(line.startswith("X-TIMESTAMP-MAP") for line in header[1:]):
            raise ValueError("WebVTT timestamp maps are not supported; conversion may change timing")
        if header[0] != "WEBVTT" or len(header) > 1:
            warnings.append("dropped WebVTT header metadata")
    cues = []
    for block in parts:
        if source == "vtt":
            if re.match(r"^NOTE(?:[ \t]|$)", block[0]):
                warnings.append("dropped WebVTT NOTE block")
                continue
            if block[0] in ("STYLE", "REGION"):
                warnings.append(f"dropped WebVTT {block[0]} block")
                continue
        number = len(cues) + 1
        timing_index = 0
        if source == "srt":
            if not re.fullmatch(r"[0-9]+", block[0].strip()):
                raise ValueError(f"cue {number}: expected a numeric SRT index")
            timing_index = 1
        elif "-->" not in block[0]:
            timing_index = 1
            warnings.append(f"cue {number}: dropped WebVTT identifier")
        if timing_index >= len(block):
            raise ValueError(f"cue {number}: missing timing line")
        match = TIMING[source].fullmatch(block[timing_index].strip())
        if not match:
            raise ValueError(f"cue {number}: invalid timing line")
        start, end = to_ms(match[1]), to_ms(match[2])
        if end <= start:
            raise ValueError(f"cue {number}: end must be after start")
        lines = tuple(block[timing_index + 1:])
        if not lines or any("-->" in line for line in lines):
            raise ValueError(f"cue {number}: missing text or missing cue separator")
        if source == "vtt" and match[3]:
            warnings.append(f"cue {number}: dropped WebVTT cue settings ({match[3]})")
        cues.append(Cue(start, end, lines))
    if not cues:
        raise ValueError("no caption cues found")
    return cues, warnings


def render(cues, target):
    if target not in TIMING:
        raise ValueError("target must be srt or vtt")
    result = ["WEBVTT"] if target == "vtt" else []
    separator = "." if target == "vtt" else ","
    previous_start = -1
    for number, cue in enumerate(cues, 1):
        if target == "vtt" and cue.start < previous_start:
            raise ValueError(f"cue {number}: WebVTT requires nondecreasing start times")
        previous_start = cue.start
        timing = f"{clock(cue.start, separator)} --> {clock(cue.end, separator)}"
        lines = ([str(number)] if target == "srt" else []) + [timing, *cue.lines]
        result.append("\n".join(lines))
    return "\n\n".join(result) + "\n"


def convert(text, source, target):
    if source == target:
        raise ValueError("input and output formats must be different")
    cues, warnings = parse(text, source)
    return render(cues, target), warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="source .srt or .vtt file")
    parser.add_argument("output", type=Path, help="new .srt or .vtt file")
    args = parser.parse_args(argv)
    source = args.input.suffix.lower().lstrip(".")
    target = args.output.suffix.lower().lstrip(".")
    try:
        if source not in TIMING or target not in TIMING:
            raise ValueError("input and output extensions must be .srt or .vtt")
        converted, warnings = convert(args.input.read_text(encoding="utf-8-sig"), source, target)
        # Exclusive creation protects the input and every existing file.
        with args.output.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(converted)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    print(f"Converted to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
