# code-sentinel-skills

Claude Code audits its own code while it writes. Defects get fixed at the edit, not in a repair pass later.

## What it does

| When | What happens |
|---|---|
| Session start | Loads the goal, open findings, and the atlas pointer into context |
| Before each write | Strips stray whitespace and invisible characters. Blocks secrets, placeholder code, conflict markers, and bidi controls |
| After each write | Checks syntax and lint on that file. Reports only problems the edit added |
| When Claude tries to finish | Formats touched files, re-checks them, runs the goal's proof commands, refreshes the atlas. Blocks until all pass |

## Skills

| Skill | Use it to |
|---|---|
| `end-in-mind` | Write `.sentinel/GOAL.md`: end state, deliverable, done-when checks, proof commands |
| `real-time-code-audit` | Understand, tune, or switch off the hooks; hold the style bar |
| `language-guardrails` | Read strengths, weaknesses, and guardrails for 29 languages; set up their tools |
| `project-atlas` | Build the mind map, living reference, and index of screenshots, citations, and footnotes |

## Install

```
/plugin marketplace add CatCorner22/Claude_Skills_2
/plugin install code-sentinel-skills@treasury-analyst-skills
```

Needs Python 3.8 or later on PATH (3.11 for TOML checks). No packages. Linters are optional: the hooks use what is installed.

## First use in a project

1. Ask Claude to run `end-in-mind`. It writes `.sentinel/GOAL.md` with `verify:` lines.
2. Ask Claude to run `project-atlas`. It creates `docs/atlas/`.
3. Work as usual. The hooks do the rest.

Switch everything off with `SENTINEL_OFF=1`.

## Claude.ai

Claude.ai has no hooks. Upload each folder under `skills/` as a skill to get the guidance without the enforcement.

## More

- [Living reference](docs/atlas/REFERENCE.md): architecture, research, similar plugins, decisions, sources
- [Mind map](docs/atlas/MINDMAP.md)
- [Index](docs/atlas/INDEX.md)
- [Hooks and config](skills/real-time-code-audit/references/hooks-and-config.md)
- [Language profiles](skills/language-guardrails/references/languages.md)

Test: `python3 tests/test_sentinel.py`
