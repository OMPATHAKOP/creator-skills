"""Build and check a ledger of the factual claims in a script."""

import argparse
import re
import sys
import unicodedata

STATUSES = {"unverified", "verified", "disputed", "wrong", "opinion"}
NEEDS_SOURCE = {"verified", "disputed", "wrong"}
KINDS = [
    ("number", re.compile(r"\d|\b(?:hundreds?|thousands?|millions?|billions?|half|percent)\b", re.I)),
    ("superlative", re.compile(
        r"\b(?:first|last|only|never|always|every|most|least|largest|biggest|smallest|greatest|"
        r"oldest|youngest|richest|fastest|deadliest|longest|tallest|worst|best)\b", re.I)),
    ("quote", re.compile(r"[\"“”]")),
    ("attribution", re.compile(
        r"\b(?:according to|historians|scientists|researchers|experts|studies|reportedly)\b", re.I)),
]
ABBREVIATION = re.compile(r"\b(?:Dr|Mr|Mrs|Ms|St|Prof|Gen|vs|c|ca|approx|No|[A-Z])\.$")
SPANISH_ABBREVIATION = re.compile(r"\b(?:Dr|Dra|Sr|Sra|Srta|Prof|Gral|aprox|EE|UU|[A-ZÁÉÍÓÚÜÑ])\.$")
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+|(?<=[.!?][\"”])\s+")
SPANISH_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+|(?<=[.!?][\"”»])\s+")
SPANISH_KINDS = [
    ("number", re.compile(
        r"\d|\b(?:cien(?:tos?)?|mil(?:es)?|mill(?:ón|ones)|bill(?:ón|ones)|mitad|por ciento)\b",
        re.I)),
    ("superlative", re.compile(
        r"\b(?:primer(?:[oa]s?)?|últim[oa]s?|únic[oa]s?|nunca|jamás|siempre|"
        r"(?:el|la|los|las) (?:(?:mejor|peor|mayor|menor)(?:es)?|más|menos))\b", re.I)),
    ("quote", re.compile(r"[\"“”«»]")),
    ("attribution", re.compile(
        r"\b(?:según|de acuerdo con|científic[oa]s?|(?:historiador|investigador)(?:a|es|as)?|"
        r"expert[oa]s?|estudios)\b", re.I)),
]
LANGUAGE_KINDS = {"en": KINDS, "es": SPANISH_KINDS}


def sentences(text, lang="en"):
    sentence_break = SPANISH_SENTENCE_BREAK if lang == "es" else SENTENCE_BREAK
    abbreviation = SPANISH_ABBREVIATION if lang == "es" else ABBREVIATION
    text = re.sub(r"<!--.*?-->|\[[^\]]*\](?!\()", " ", text.lstrip("\ufeff"), flags=re.S)
    for paragraph in re.split(r"\n\s*\n|\n(?=\s*(?:[-*#]|\d+\.)\s)|(?<=\n)(?=#)", text):
        if re.match(r"\s*#", paragraph):
            paragraph = paragraph.partition("\n")[2]
        paragraph = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", paragraph)
        pending = ""
        for piece in sentence_break.split(" ".join(paragraph.split())):
            pending = f"{pending} {piece}".strip()
            if pending and not abbreviation.search(pending):
                yield pending
                pending = ""
        if pending:
            yield pending


def claims(text, lang="en"):
    patterns = LANGUAGE_KINDS[lang]
    for sentence in sentences(text, lang=lang):
        sample = unicodedata.normalize("NFC", sentence) if lang == "es" else sentence
        kinds = [name for name, pattern in patterns if pattern.search(sample)]
        if kinds:
            yield sentence, kinds


def build(text, lang="en"):
    rows = ["| # | Claim | Why | Status | Source |", "|---|---|---|---|---|"]
    for number, (sentence, kinds) in enumerate(claims(text, lang=lang), 1):
        claim = sentence.replace("|", "\\|")
        rows.append(f"| {number} | {claim} | {', '.join(kinds)} | unverified | |")
    return "\n".join(rows)


def check(text):
    """Return (row_count, problems)."""
    count, problems = 0, []
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip().startswith("|"):
            continue
        row = re.sub(r"(?<!\\)\|$", "", line.strip()[1:].rstrip())
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", row)]
        if cells[0] == "#" or set("".join(cells)) <= set("-: "):
            continue
        count += 1
        if len(cells) != 5:
            problems.append(f"line {line_number}: expected 5 columns, found {len(cells)}")
            continue
        label, status, source = f"claim {cells[0]}", cells[3].lower(), cells[4]
        if status not in STATUSES:
            problems.append(f"{label}: unknown status {cells[3]!r}")
        elif status in ("unverified", "wrong"):
            problems.append(f"{label}: {status}")
        if status in NEEDS_SOURCE and not source:
            problems.append(f"{label}: {status} but no source given")
    return count, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "check"])
    parser.add_argument("file")
    parser.add_argument("--lang", choices=LANGUAGE_KINDS, default="en",
                        help="language of the script for build (default: en)")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        text = handle.read()
    if args.action == "build":
        print(build(text, lang=args.lang))
        return 0
    count, problems = check(text)
    if not count:
        print("No claims found in this ledger", file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    print(f"{count} claims checked, {len(problems)} problems found")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
