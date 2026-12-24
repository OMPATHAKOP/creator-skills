# Wanted skills

Each of these is a good first contribution and has an [open issue](https://github.com/OMPATHAKOP/creator-skills/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Comment on the issue to claim it.

| Skill | The job | Hint |
|---|---|---|
| `silence-finder` | List long pauses in a recording as a suggested cut list | Parse ffmpeg `silencedetect` output |
| `caption-converter` | Convert between SRT and WebVTT without losing timing | Text only |
| `caption-shifter` | Move all captions earlier or later, or fix steady drift | Text only |
| `pronunciation-sheet` | List the names and unusual words a narrator should check | Text only |
| `shot-list` | Turn `[B-roll: ...]` notes in a script into a shot list | Text only |
| `loudness-checker` | Compare a video's loudness with a target | Parse ffmpeg `ebur128` output |
| `credits-builder` | Build an attribution list from a file of media sources, and flag missing licenses | CSV input |
| `export-checker` | Check resolution, frame rate and codecs before upload | Parse `ffprobe` JSON |
| `sponsor-checker` | Check that a script has the disclosure and talking points a brief asks for | Text only |
| `description-checker` | Find placeholder text and malformed links in a description | Text only |

## Improve an existing skill

- **script-timer**: support languages that do not put spaces between words, such as Thai or Japanese.
- **claim-ledger**: carry over statuses and sources when a script changes and the ledger is rebuilt.
- **claim-ledger**: recognize claims in languages other than English.
- **caption-checker**: add ready-made limits for vertical video.
- **chapter-checker**: read the running time from a video file with `ffprobe`.
