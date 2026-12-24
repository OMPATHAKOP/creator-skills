---
name: claim-ledger
description: Lists the checkable claims in a video script (numbers, dates, superlatives, quotes) and tracks a source for each one. Use when a creator asks to fact-check a script, find what needs a source, or confirm it is ready to record.
---

# Claim ledger

1. Build the ledger:

       python3 scripts/claim_ledger.py build script.md > ledger.md

   English is the default. For a Spanish script, use `build script.md --lang es`.
   Spanish patterns look for digits, number words such as `millón`, superlatives such as `el más`,
   attributions such as `según`, and quotations in Spanish guillemets (`« »`). The ledger columns
   and statuses stay in English.

2. Read the script yourself and add claims the pattern search missed. It finds numbers, superlatives, quotes and "according to" phrases. It cannot spot a plain statement such as "the king was poisoned".
3. For each row, find a source and open it. Put its link or full citation in Source, then set Status:
   - `verified`: the source says this.
   - `disputed`: good sources disagree. The script should say so.
   - `wrong`: the source contradicts it.
   - `opinion`: not a factual claim. No source needed.
   - `unverified`: not checked yet.
4. Never mark a claim `verified` from memory or from a search-result snippet, and never invent a citation. If you cannot find a source, leave it `unverified`.
5. Check the ledger:

       python3 scripts/claim_ledger.py check ledger.md

   It fails if any row is `unverified` or `wrong`, or lacks a source it needs.

After the script changes, build a new ledger and copy over rows whose wording is the same.

## Report

List wrong claims first with a suggested correction, then disputed ones, then those with no source. A passing check means every row was filled in. It does not prove the sources are good.
