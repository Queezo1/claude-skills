# Claude Skills

Two Claude Code plugins I wrote and use myself. Each one is a skill folder with a `SKILL.md`, its references and, where needed, small Python scripts.

| Plugin | What it does | Language |
|---|---|---|
| [**one-reader**](plugins/one-reader/skills/one-reader/SKILL.md) | Writes and revises outward-facing text (emails, applications, cover letters, web copy, LinkedIn posts, reports) so it reads like one person wrote it for one reader. Works in passes: material, shape, draft, structure, surface, voice, then a scan and a cold read. | English, Austrian German |
| [**lerntutor-studium**](plugins/lerntutor-studium/skills/lerntutor-studium/SKILL.md) | Tutor mode for studying software engineering: every topic starts with the problem it solves, then theory step by step, an example, pitfalls and a short summary. Anything that runs in steps gets a small click-through example with its own data. For assignments it plans the approach with you and then gives hints instead of handing out solutions. | German |

## one-reader in more detail

- **Pipeline instead of a word list.** Most AI text is recognisable because it fits any reader and has the same shape every time. The skill therefore works on material and structure first, wording last.
- **Two checkers.** `scripts/stylecheck.py` flags surface patterns and form errors (for example a German salutation followed by a capital letter); `scripts/structure_check.py` compares a text with earlier ones so a series of letters does not share one skeleton. Both run on the Python standard library.
- **Nothing invented.** Missing facts become visible placeholders such as `[START DATE]`.
- **Personal data stays local.** The skill can read a `profile.local.md` with your CV facts; that file is in `.gitignore`.

```bash
python -I plugins/one-reader/skills/one-reader/scripts/stylecheck.py draft.txt --type letter
python -I plugins/one-reader/skills/one-reader/scripts/structure_check.py draft.txt older1.txt older2.txt
```

## Install

In Claude Code:

```
/plugin marketplace add Queezo1/claude-skills
/plugin install one-reader@queezo1-skills
/plugin install lerntutor-studium@queezo1-skills
```

Or copy a folder from `plugins/<name>/skills/` into `~/.claude/skills/`.

## Licence and sources

MIT, © 2026 Paul Pignitter. `one-reader/references/surface-patterns.md` is shared under CC BY-SA 4.0 because it is based on Wikipedia's "Signs of AI writing". All sources and their licences are listed in [ATTRIBUTION.md](plugins/one-reader/skills/one-reader/ATTRIBUTION.md).
