# code-sentinel-skills

Claude Code audits its own code while it writes. Defects get fixed at the edit, not in a repair pass later.

## What it does

| When | What happens |
|---|---|
| Session start | In a trusted project, loads the goal into context; otherwise points Claude to `.sentinel/GOAL.md` to read as project data. If there is no goal file, points to `end-in-mind`. Also includes open findings and the atlas pointer when present |
| Before each write | Strips stray whitespace and invisible characters, and never changes text inside a string. It blocks secrets even when an invisible character splits one, plus placeholder code, conflict markers, and bidi controls |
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
command, so the hooks fail and Claude Code goes on without them: nothing is checked. PyYAML is
optional, but required for YAML syntax checks; without it, the hook says YAML syntax was not
checked. Other packages are not needed. Linters are optional: the hooks use what is installed.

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

At Stop, formatters run only on files inside the project.

- Trust a project: `/code-sentinel-skills:trust`
- Stop trusting it: `/code-sentinel-skills:untrust`
- See the state from the project directory:
  `python3 "$(find "$HOME/.claude/plugins/cache" -type f -path '*/code-sentinel-skills/*/lib/sentinel.py' -print -quit)" status "$PWD"`
  (the cached script is under `~/.claude/plugins/cache/<marketplace>/code-sentinel-skills/<version>/lib/sentinel.py`;
  for a checkout install, use the `Read from` path shown by `claude plugin list`).

Trust ends by itself when a `verify:` line in `.sentinel/GOAL.md` is added, removed, or changed.
Trust you give while a Claude Code session is open counts from the next session: in the open
session the plugin still runs none of the project's commands, unless Claude rewrites the plugin's
own records (see Limits).
The record is `~/.config/code-sentinel/trust.json`, outside every project. Claude Code asks you
before Claude may edit `.sentinel/GOAL.md` or `.sentinel/config.json`, or touch the trust record
or the plugin's own state, and before a Bash command that names `.sentinel/` and is not a plain
read. A Bash command can still reach those files in ways no pattern sees. So at Stop the plugin
tells you when the proof commands, the gate settings, or the trust state changed during the
session, and when a file that a proof command names, or its build file (`Makefile`,
`package.json`, `Cargo.toml` and the like), changed since the last stop.

## Limits

- Edits made through the Bash tool (`sed -i`, redirects) are not checked one by one. A Bash command
  whose trimmed text matches a `verify:` line records that proof only if it finishes in the
  foreground, returns `stdout` without a failure signal, and runs in the governing project
  directory; an uncounted run of that command leaves earlier proofs unchanged, while any other
  Bash command or a failed Bash event makes them stale.
- The hooks fix characters only. They report logic problems; Claude fixes them.
- Invisible characters inside a string stay as written: they may be string data. Outside a string
  they go, between 2 strings on one line too. The invisible-character pass leaves a line it can
  misread alone: one with code set inside a string (`${x}`, `#{x}`, `{x}`, `$(x)`, `\(x)`), one
  that leaves a string open, and one with a back quote in a language that gives it no string.
  Trailing spaces are still removed. A joiner between 2 letters stays, because it can be part of a
  name.
- Markdown, HTML and YAML keep invisible characters and non-breaking spaces everywhere, because
  text with no quotes around it is data there. So does a JavaScript or TypeScript file that holds
  JSX (`/>`, `</div>`, `<>`). Spaces at the end of a line still go, except in Markdown. A file of
  a kind with no language profile, XML for one, is not cleaned at all.
- Refused as bidirectional controls: U+202A to U+202E and U+2066 to U+2069. The direction marks
  U+200E, U+200F and U+061C are not refused: outside a string they are removed, and inside a
  string they stay, because right-to-left text needs them; Markdown, HTML, YAML and JSX keep them
  too (see the format exception above).
- Removed outside strings: the soft hyphen (U+00AD), the Arabic letter mark (U+061C), the Mongolian
  vowel separator (U+180E), zero-width spaces, joiners and direction marks (U+200B to U+200F), the
  word joiner and invisible operators (U+2060 to U+2064), deprecated format characters (U+206A to
  U+206F), the byte-order mark (U+FEFF), interlinear annotation marks (U+FFF9 to U+FFFB), musical
  format controls (U+1D173 to U+1D17A), and tag characters (U+E0001, U+E0020 to U+E007F). Made a
  plain space: U+00A0, U+1680, U+2000 to U+200A,
  U+202F, U+205F and U+3000. Every other character is kept, rare format characters, variation
  selectors and control characters among them. Hangul fillers (U+115F, U+1160, U+3164, U+FFA0) are
  not removed by cleanup: they are refused outside strings and comments in code files because one can
  be an invisible variable name. Markdown, HTML and YAML do not refuse them. JSX files keep them in
  cleanup, but fillers outside strings and comments are still refused.
- A comment is refused as a placeholder only in these forms. (1) A comment made of an elision
  mark (`...`, `…`, or brackets around the whole comment) and words that name what was left out,
  one of them a word for code such as `code`, `imports`, `methods`, `implementation`, `file`:
  `# ... existing imports ...`, `# [rest of the implementation]`. Every form below is a comment
  alone on its line, unless the code before it is `pass`, `...`, `{}`, `{ }`, `{`, `return`,
  `return;`, or `;`, or a block header whose code before the comment ends in `)` followed by optional
  whitespace and `{` (for example, `function f() {`); a comment after other code on its line always
  passes.
  (2) A comment alone on its line, with no mark, that says `rest of the code here`,
  `rest of the file remains the same`, `other methods go here`, `your code here` and the like,
  again with a word for code; this form is refused only when its block or the file ends after it.
  (3) A comment alone on its line that is only `snip` or `snipped`.
  (4) A comment alone on its line that is only `...` or `…`, where its block or the file ends. A
  bare `...` after a comment line passes only when it has at least two spaces or tabs between the
  comment opener and `...`. A line ending in `,` or a `- ` list item still passes.
  Everything else passes: a comment with any other word in it, one that names no code
  (`# the rest is unchanged`, `# your name here`), an empty comment, and so a stub written as a
  sentence (`// existing code unchanged`, `# TODO: implement the rest`). A line over 200
  characters is not read for a stub.
- A failed Bash command triggers the `PostToolUseFailure` hook (`bash-failed`), which makes earlier
  proofs stale. A matching `post-bash` whose response reports a failure is not counted and leaves
  earlier proofs unchanged. The prompts before a Bash command match the command's text. A command
  that hides its words (`T=tru; sentinel.py ${T}st .`) or reaches code-sentinel's files through a
  variable or glob without naming the folder gets no prompt. The trust folder is
  `~/.config/code-sentinel`; the session-state folder is the value of `CLAUDE_PLUGIN_DATA` when set,
  otherwise `~/.cache/code-sentinel`. Bash commands that name either configured folder get a prompt,
  including the folder `CLAUDE_PLUGIN_DATA` names when it is set. Those files belong to the same
  user as Claude's Bash tool, so the plugin cannot protect them from it.
  What follows from that:
  - A command that hides the word `trust` can put the project on the trust record. In that
    session code-sentinel still runs none of the project's commands, and the Stop notice says the
    project became trusted. From your next session on it runs them, with no step from you. If
    you see that notice and did not run the trust command, run `/code-sentinel-skills:untrust`.
  - A command that deletes code-sentinel's records of the session leaves it with no record of the
    session's start. It then counts the project as not trusted and nothing as proven, and says so
    at Stop. The same happens when the plugin is switched on in the middle of a session.
  - A command that rewrites those records, and not only deletes them, can make them say that the
    project was trusted when the session began or that the proofs passed. The plugin cannot tell.
    Then it can run the project's proof commands, or let Claude stop with no notice.
- A proof run is accepted from Claude Code's response fields and the failure sentences the hook
  recognizes; an unrecognized way of reporting failure may be missed.
- A passing proof does not show that the tests still test the goal. At Stop, the hook names test
  files changed in the session.
- If cleanup would change a Python file but the parser cannot confirm that its meaning stays the
  same (for example, because it runs out of memory), only trailing spaces and tabs outside strings
  are removed; for a whole-file write, the final newline is fixed, and the hook says so.
- Placeholder detection is by pattern, so some omissions can pass: `TODO: implement the rest` or
  `existing code unchanged` after partial code; a no-mark comment followed by a stand-in such as
  `return None`; an inline `/* ... */` as a whole function body; an annotated TypeScript header
  (`): T {`) with an inline omission; and a bare `...` indented by two or more spaces inside its
  comment. In brace languages, an indented heading comment directly above code at a shallower depth
  may be refused as a stub.
- A bare `# ...` comment is refused even when it is meant as an ellipsis.
- The scanner does not parse JSX. A back quote in JSX text (``<p>run `make`</p>``) can make the
  scanner read the lines after it as the start of a template string; where it does, those lines
  are not cleaned, and a placeholder comment or conflict marker in them is not refused.
- A `/*` glued to a word, path or glob character with a quote, back quote or line break before the
  next `*/` is uncertain: cleanup leaves that text, including carriage returns, as written, but
  conflict markers and placeholder comments inside it are still refused.
- The atlas reads `$$` math blocks only at the start of a line or list item; inline `$...$` is not
  read as math.
- A `GOAL.md` over 200,000 bytes is not read; the Stop gate blocks and names it.
- A session is governed by the goal of the folder it began in, whatever folder Claude steps into:
  a nested project with its own `.sentinel/`, a `.sentinel/` that appears during the session, a
  git worktree made beside the project. Otherwise Claude could step into a folder with an empty
  goal and stop there. Edits in such a folder are judged by the first folder's proof commands.
  Start a new session in it to have its own goal govern. Only a session that began in a folder
  with no goal takes the goal of a folder that had one before the session.
- A `.sentinel/` folder owned by another user is ignored.
- The trust and untrust commands are in `commands/`, not `skills/`, and the pattern that reads a
  `verify:` line is written twice, in `lib/sentinel.py` and in `atlas.py`; a test holds the 2
  equal.
- At Stop you are told when a file that a proof command names changed, or a file under a folder
  it names, or its build file. Files that such a script loads in turn are not followed.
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
