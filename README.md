# creator-skills

Open-source agent skills for people who make videos. Each skill gives an AI agent clear steps, and a small tested script for the parts that should not be guessed.

| Skill | What it does |
|---|---|
| [caption-converter](skills/caption-converter/SKILL.md) | Converts SRT and WebVTT while preserving cue times and text lines |
| [caption-checker](skills/caption-checker/SKILL.md) | Finds overlaps, bad timing and captions that go by too fast |
| [script-timer](skills/script-timer/SKILL.md) | Estimates how long a script runs, section by section |
| [claim-ledger](skills/claim-ledger/SKILL.md) | Lists the claims in a script and tracks a source for each |
| [chapter-checker](skills/chapter-checker/SKILL.md) | Checks YouTube chapter timestamps before you publish |

Everything runs on your computer. The scripts need Python 3.9 or later and nothing else: no accounts, API keys or network access.

## Install

```bash
git clone https://github.com/OMPATHAKOP/creator-skills.git
cd creator-skills
python3 -m pip install .
creator-skills install --all
```

This copies the skills to `~/.claude/skills`, where Claude Code finds them. Use `--project` for the current project only, or `--dest FOLDER` for another agent that reads `SKILL.md` files. Skills you already have are never replaced unless you pass `--force`.

Then ask your agent something like "check these captions before I upload them".

## Use a script without an agent

```bash
python3 skills/caption-checker/scripts/caption_checker.py captions.srt
python3 skills/script-timer/scripts/script_timer.py script.md --target 8:00
```

## Commands

| Command | What it does |
|---|---|
| `creator-skills list` | List every skill |
| `creator-skills show NAME` | Print a skill's instructions |
| `creator-skills install NAME` | Install one skill, or `--all` |
| `creator-skills new NAME` | Start a new skill from the template |
| `creator-skills check` | Validate every skill |
| `creator-skills test` | Run every skill's tests |

## Contribute

Each skill is its own folder, so you can add one without learning the rest of the code. Start with [CONTRIBUTING.md](CONTRIBUTING.md), or pick something from the [list of wanted skills](docs/wanted-skills.md).

## License

[MIT](LICENSE)
