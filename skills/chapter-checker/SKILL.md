---
name: chapter-checker
description: Checks the chapter timestamps in a YouTube description against the rules that make chapters appear. Use when a creator asks to write, check or fix video chapters, or says their chapters are not showing.
---

# Chapter checker

1. Save the video description to a text file and run:

       python3 scripts/chapter_checker.py description.txt --length 12:40

   `--length` is the video's running time. Without it, the last chapter's length is not checked.
2. Fix what it reports. The rules it checks: the first chapter starts at 0:00, there are at least three, they are in order, and each lasts at least 10 seconds.
3. When writing titles, say what happens in the chapter. Take times from the transcript or the edit, never guess them.
4. Run the checker again on the new text.

## Report

Give the corrected chapter list, ready to paste. If the list passes and chapters still do not show, say that this tool only sees the text, and suggest checking the video's chapter settings in YouTube Studio and YouTube's current help page.
