# code-sentinel-skills

Claude Code audits its own code while it writes. Defects get fixed at the edit, not in a repair pass later.

## What it does

| When | What happens |
|---|---|
| Session start | Loads the goal, open findings, and the atlas pointer into context |
| Before each write | Strips stray whitespace and invisible characters, and never changes text inside a string. Blocks secrets, placeholder code, conflict markers, and bidi controls |
| After each write | Checks syntax and lint on that file. Reports only problems the edit added |
| When Claude tries to finish | Re-checks touched files, runs the goal's proof commands, refreshes the atlas. Sends Claude back until all pass. After 3 identical failures it lets Claude stop and shows you `NOT DONE` |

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

Until the plugin is merged into `main`, add the branch that holds it:

```
/plugin marketplace add CatCorner22/Claude_Skills_2#devin/1797007985-first-pass-plugin
```

Those lines are typed inside Claude Code. From a shell, with no Claude session open, the same
install is:

```
claude plugin marketplace add CatCorner22/Claude_Skills_2#devin/1797007985-first-pass-plugin
claude plugin install code-sentinel-skills@treasury-analyst-skills
```

After the merge into `main`, leave out `#devin/1797007985-first-pass-plugin`.

Check it: `claude plugin list` must show `code-sentinel-skills` as enabled.

The hooks need `python3`, version 3.8 or later, on PATH (3.11 for TOML checks), and Claude Code's
Bash tool. They run on macOS, Linux, and WSL. On Windows without WSL there is no `python3`
command, so the hooks fail and Claude Code goes on without them: nothing is checked. No packages
are needed. Linters are optional: the hooks use what is installed.

## First use in a project

1. Ask Claude to run `end-in-mind`. It writes `.sentinel/GOAL.md` with `verify:` lines.
2. Ask Claude to run `project-atlas`. It creates `docs/atlas/`.
3. Type `/code-sentinel-skills:trust`. Only you can run it. See [Trust](#trust).
4. Work as usual. The hooks do the rest.

## Trust

A project's files can name commands to run. So the plugin runs none of them until you say so.

| Project is | Proof commands | Formatters, the project's own linters |
|---|---|---|
| Not trusted | Claude runs each one with the Bash tool, under your normal permission rules | Not run |
| Trusted | The Stop hook runs them itself | Run |

- Trust a project: `/code-sentinel-skills:trust`
- Stop trusting it: `/code-sentinel-skills:untrust`
- See the state: `python3 lib/sentinel.py status <project>`

Trust ends by itself when a `verify:` line in `.sentinel/GOAL.md` is added, removed, or changed.
Trust you give while a Claude Code session is open counts from the next session: in the open
session the plugin still runs none of the project's commands, whatever Claude types.
The record is `~/.config/code-sentinel/trust.json`, outside every project. Claude Code asks you
before Claude may edit `.sentinel/GOAL.md` or `.sentinel/config.json`, or touch the trust record
or the plugin's own state, and before a Bash command that names `.sentinel/` and is not a plain
read. A Bash command can still reach those files in ways no pattern sees. So at Stop the plugin
tells you when the proof commands, the gate settings, or the trust state changed during the
session, and when a file that a proof command names, or its build file (`Makefile`,
`package.json`, `Cargo.toml` and the like), changed since the last stop.

## Limits

- Edits made through the Bash tool (`sed -i`, redirects) are not checked one by one. Any Bash
  command makes earlier proof stale, so the Stop gate still judges the result.
- The hooks fix characters only. They report logic problems; Claude fixes them.
- Invisible characters inside a string stay as written, and so do those between the first and
  the last quote of a line: they may be string data. Those before or after go. A joiner between 2
  letters stays, because it can be part of a name. Markdown and HTML keep them everywhere.
  Spaces at the end of a line outside a string still go.
- A YAML file over 500,000 bytes is not parsed after an edit; the hook says so.
- A goal file that is there and cannot be read as UTF-8 text blocks the Stop gate and is named.
- Text over 2 million characters is checked for secrets and not cleaned; the hook says so.
- A `verify:` line may be a list item, a numbered item, a checkbox, bold, or italic. A line that says
  `verify:` and gives no command blocks the Stop gate and is named.
- When Claude must ask you something before it can finish, it ends its message with a line that
  starts `WAITING ON USER:`. The gate lets that turn end and shows you `NOT DONE`.
- Not yet proven in a real Claude Code session. [docs/LIVE-CHECK.md](docs/LIVE-CHECK.md) is the check to run.

## Switch it off

Set `SENTINEL_OFF=1` in the shell that starts Claude Code, or under `env` in `.claude/settings.json`:

```json
{"env": {"SENTINEL_OFF": "1"}}
```

## Claude.ai

Claude.ai has no hooks and no slash commands from this plugin. Upload each folder under `skills/` as a skill to get the guidance without the enforcement. Steps marked "Claude Code only" do not work there.

## More

- [Live check](docs/LIVE-CHECK.md): the steps that prove the plugin in a real session
- [Living reference](docs/atlas/REFERENCE.md): architecture, research, similar plugins, decisions, sources
- [Mind map](docs/atlas/MINDMAP.md)
- [Index](docs/atlas/INDEX.md)
- [Hooks and config](skills/real-time-code-audit/references/hooks-and-config.md)
- [Language profiles](skills/language-guardrails/references/languages.md)

Test: `python3 tests/test_sentinel.py`
