---
name: caption-converter
description: Convert SRT and WebVTT captions while preserving cue timestamps to the millisecond and the original text lines. Use when a creator needs captions in the other format for an editor, upload or playback tool.
---

# Caption converter

1. Ask which caption file and destination format the creator needs.
2. Choose a new output path with the opposite extension. Never overwrite the source or an existing file.
3. Run the converter locally using Python 3.9 or newer. No dependencies or network access are needed.

    python3 scripts/caption_converter.py INPUT.srt OUTPUT.vtt
    python3 scripts/caption_converter.py INPUT.vtt OUTPUT.srt

The script accepts UTF-8 files with or without a BOM and handles CRLF line endings. It preserves integer millisecond timestamps, cue order, overlapping cues and text lines (including inline markup); SRT indices are regenerated. VTT timestamps are written in full hour notation. It rejects malformed or empty captions, invalid duration, timestamp maps, and out-of-order starts when writing WebVTT; it does not repair or retime captions. Nonstandard SRT coordinate settings are not supported.

## Report

Tell the creator where the new file was written and report warnings. WebVTT identifiers, header metadata, NOTE, STYLE, REGION and cue settings such as positioning are dropped when converting to SRT. Text lines are copied literally: formatting, entities and inline markup can render differently in different players, so this is not a lossless conversion of visual appearance.

Exit 0 means the conversion succeeded; exit 2 means it failed. Do not claim success when the command failed, and do not treat conversion as a readability, synchronization or accuracy check. Ask the creator to preview the result, especially positioned or styled captions.
