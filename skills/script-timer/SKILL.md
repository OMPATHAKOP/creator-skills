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

For Japanese, the timer counts common kana and kanji at 300 characters per minute by default. Use `--cpm` to match a recording. For example, for 280 spoken characters in one minute, run:

    python3 scripts/script_timer.py script.md --cpm 280 --wpm 150

Mixed scripts add the time for Japanese characters to the time for words, even when they touch. A mixed target comparison gives the time gap alone because a cut could come from either part.

This is a written character count. It cannot infer pronunciation or distinguish shared Chinese and Japanese characters. Numbers use the word pace. Thai segmentation is unsupported.

## Report

Give the total, the difference from the target, and the longest section. Call it an estimate: pauses, music and footage that plays without narration all add time.
