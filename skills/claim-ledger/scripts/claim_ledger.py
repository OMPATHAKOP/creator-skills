"""Build and check a ledger of the factual claims in a script."""

import argparse
import re
import sys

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


def sentences(text):
    text = re.sub(r"<!--.*?-->|\[[^\]]*\](?!\()", " ", text.lstrip("\ufeff"), flags=re.S)
    for paragraph in re.split(r"\n\s*\n|\n(?=\s*(?:[-*#]|\d+\.)\s)|(?<=\n)(?=#)", text):
        if re.match(r"\s*#", paragraph):
            paragraph = paragraph.partition("\n")[2]
        paragraph = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", paragraph)
        pending = ""
        for piece in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”])\s+", " ".join(paragraph.split())):
            pending = f"{pending} {piece}".strip()
            if pending and not ABBREVIATION.search(pending):
                yield pending
                pending = ""
        if pending:
            yield pending


def claims(text):
    for sentence in sentences(text):
        kinds = [name for name, pattern in KINDS if pattern.search(sentence)]
        if kinds:
            yield sentence, kinds


def build(text):
    rows = ["| # | Claim | Why | Status | Source |", "|---|---|---|---|---|"]
    for number, (sentence, kinds) in enumerate(claims(text), 1):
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
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        text = handle.read()
    if args.action == "build":
        print(build(text))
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
