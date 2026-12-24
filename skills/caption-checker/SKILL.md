---
name: caption-checker
description: Checks SRT and WebVTT captions for overlaps, bad timing, long lines and text that goes by too fast to read. Use when a creator asks to check, review or fix captions or subtitles before publishing.
---

# Caption checker

1. Run the checker on the caption file:

       python3 scripts/caption_checker.py captions.srt

   It accepts `.srt` and `.vtt`. Exit code 1 means it found problems.
2. Fix timing problems first (overlaps, end before start), then reading speed, then line length.
3. To fix fast captions, split the cue or extend it into the silence after it. Only shorten the words if the creator agrees, because captions should match what is said.
4. Save the result as a new file and run the checker again.

The defaults are common starting points, not platform rules: 42 characters a line, 2 lines, 20 characters a second, 0.8 to 7 seconds on screen. For vertical video try `--max-line 24`. If the creator has a style guide, use its numbers. See `--help`.

## Report

Say how many cues were checked, what you fixed, and which cues need the creator's decision. The checker cannot hear the video, so say that it does not confirm the words are right.
