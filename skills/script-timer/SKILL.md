---
name: script-timer
description: Estimates how long a video script takes to narrate, in total and per section, and compares it with a target length. Use when a creator asks how long a script will run, or needs to cut or extend it to fit.
---

# Script timer

1. Save the script as Markdown or plain text. Headings (`#`) become sections. Put anything that is not spoken in square brackets, such as `[B-roll: harbour at dawn]`.
2. Run:

       python3 scripts/script_timer.py script.md --target 8:00

3. If the creator has a past recording, work out their real pace (words divided by minutes) and pass it with `--wpm`. The default, 150, is only a starting point.
4. If the script is over the target, look at the longest sections first. Suggest cuts and say what each one costs the story. Do not cut the hook or the payoff without asking.

Scripts in languages that do not put spaces between words, such as Thai, Chinese and Japanese, are not supported.

## Report

Give the total, the difference from the target, and the longest section. Call it an estimate: pauses, music and footage that plays without narration all add time.
