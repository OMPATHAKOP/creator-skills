# Contributing

New skills, fixes, tests and clearer instructions are all welcome. You do not need to understand the whole project to add a skill.

## Set up

```bash
git clone https://github.com/YOUR-USERNAME/creator-skills.git
cd creator-skills
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
```

On Windows, activate with `.venv\Scripts\activate`.

## Add a skill

1. Pick one from [wanted skills](docs/wanted-skills.md) and comment on its issue, or open a skill proposal issue for a new idea. That way nobody builds the same thing twice.
2. Run `creator-skills new your-skill-name`.
3. Fill in the three files it creates:

   ```
   skills/your-skill-name/
     SKILL.md                      what the agent should do, and when
     scripts/your_skill_name.py    the part that must be exact
     tests/test_your_skill_name.py
   ```

   A skill can be instructions only. Delete `scripts` and `tests` if you do not need them.
4. Run `creator-skills check your-skill-name` and `creator-skills test your-skill-name`.
5. Add a row to the table in `README.md` and open a pull request.

## What makes a good skill

- It does one job that a video creator really has.
- The description says what it does and includes "Use when ...". Agents choose skills by this text.
- Scripts use only the Python standard library and support Python 3.9. If a job needs a tool such as ffmpeg, say so in `SKILL.md` and give a clear error when it is missing.
- Scripts never change the creator's input file, and never use the network unless `SKILL.md` says so plainly.
- It says what it cannot check. A tool that sounds more certain than it is does harm.
- Test files contain only text you wrote or have the right to share.

## Pull requests

Keep each one to a single change. AI-assisted work is welcome if you have run it, understand it and can answer questions about it. Pull requests made only to raise a contribution count will be closed.

By contributing, you agree to license your work under the [MIT License](LICENSE).
