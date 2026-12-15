# code-sentinel-skills

Code Sentinel cleans supported character issues before edits, denies known risky patterns, checks syntax and new lint findings, and gates Stop on project proofs. A trusted Stop runs outstanding proofs; in an untrusted session, Claude runs them with Bash and the hooks do not auto-run the project's proof commands. The hooks do not detect arbitrary logic errors or repair code; Claude reviews logic and project proofs test behavior.

## What it does

| When | What happens |
|---|---|
| Session start | `session-start` gives Claude a goal excerpt in a trusted project; otherwise it points Claude to `.sentinel/GOAL.md` as project data and, when the goal has a `verify:` line, tells Claude to run each proof with Bash after its last code edit. With no goal file, it points Claude to `end-in-mind`. It also reports open findings and the atlas path when present |
| Before `Write`, `Edit`, or `MultiEdit` | `pre-edit` cleans safe characters outside protected strings and denies secrets, placeholder code, conflict markers, and bidirectional controls |
| Before `NotebookEdit` | `pre-edit` applies pattern denials without character cleanup |
| After a supported edit event | `post-edit` checks syntax for supported file types and reports syntax errors plus lint findings not present before the session's first edit |
| When Claude requests Stop | `stop` re-checks touched files and the atlas. In a trusted project it runs outstanding proofs and eligible formatters; otherwise it names proofs for Claude to run. After the configured same-reason block threshold (default 3), the next attempt shows `NOT DONE`; a final `WAITING ON USER:` question also releases Stop with `NOT DONE` |

## Skills

| Skill | Use it to |
|---|---|
| `end-in-mind` | Write `.sentinel/GOAL.md`: end state, deliverable, done-when checks, proof commands |
| `real-time-code-audit` | Understand, tune, or switch off the hooks; apply Claude's advisory style review |
| `language-guardrails` | Read strengths, weaknesses, and guardrails for 29 languages; set up their tools |
| `project-atlas` | Build the mind map, living reference, and index of screenshots, citations, and footnotes |

## Install

The plugin is on the `main` branch of the marketplace repository. GitHub access to that private
repository is separate from Claude login. Add the marketplace and install:

```
claude plugin marketplace add CatCorner22/Claude_Skills_2
claude plugin install code-sentinel-skills@treasury-analyst-skills
```

To run a checkout without installing it, start Claude Code with
`claude --plugin-dir <checkout>/plugins/code-sentinel-skills`.

Check it: `claude plugin list` must show `code-sentinel-skills` as enabled.

The hooks require `python3` 3.8 or later on PATH and Claude Code's Bash tool. If `python3` is
absent, the hooks cannot run and no checks are enforced, regardless of operating system. Python
3.11 or later provides the built-in TOML parser; on Python 3.8–3.10, TOML syntax checks are
skipped. YAML syntax checks run only when PyYAML imports; otherwise the hook says YAML syntax was
not checked. The hooks use the Python standard library, except that YAML syntax checks need
optional PyYAML. PATH linters
run when available; project-local tools and linters that read project configuration run only in a
trusted project. Unavailable or timed-out checks are reported as skipped.

## First use in a project

1. Ask Claude to run `end-in-mind`. It updates an existing `.sentinel/GOAL.md` or creates one with `verify:` lines.
2. Ask Claude to run `project-atlas`. It creates `docs/atlas/`.
3. Type `/code-sentinel-skills:trust`. Only you can run it. See [Trust](#trust).
4. Work as usual. The hooks check supported edit events and gate Stop.

## Trust

A project's files can name commands to run. So the plugin runs none of them until you say so.

| Project is | Proof commands | Formatters, the project's own linters |
|---|---|---|
| Not trusted | Claude runs each proof with the Bash tool under your normal permission rules | Not run |
| Trusted | The Stop hook runs outstanding proofs within its time budget | Run only when autoformat is enabled, a formatter is configured and available, and its targets stay inside the project |

At Stop, formatters require trust, `autoformat: true`, a formatter config marker, an available tool, remaining time, and a touched file inside the project. The hook reports unavailable tools and timeouts as skipped.
The message `proof not run` identifies an untrusted project. In a trusted project, a time-budget
skip names the command that did not run.

- Trust a project: `/code-sentinel-skills:trust`
- Stop trusting it: `/code-sentinel-skills:untrust`
- Each command file pre-approves the one command it runs (`allowed-tools`), so the command works
  under your default permissions. A Bash call from Claude that names the trust command still gets
  the `pre-bash` hook's `ask` decision (seen in headless mode, which refuses the call).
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

### Proof state

Edits made through Bash (`sed -i`, redirects) are not checked one by one. A counted proof event
requires trimmed command text that matches a `verify:` line, foreground completion, a response
with no failure signal, and the governing project directory.

| Bash event | Effect on earlier proof state |
|---|---|
| Counted foreground run of a matching `verify:` command in the governing project directory | Records that proof as passed |
| Matching command text with a background run, a different working directory, or an uncounted response | Leaves earlier proof state unchanged |
| Any other Bash command | Makes earlier proof state stale |
| `bash-failed` event | Makes earlier proof state stale |
- Invisible characters inside a string stay as written: they may be string data. Outside a string
  they go, between 2 strings on one line too. The invisible-character pass leaves a line it can
  misread alone: one with code set inside a string (`${x}`, `#{x}`, `{x}`, `$(x)`, `\(x)`), one
  that leaves a string open, and one with a back quote in a language that gives it no string.
  Trailing spaces are still removed. A joiner between 2 letters stays, because it can be part of a
  name.
- Markdown, HTML and YAML keep invisible characters and non-breaking spaces during cleanup.
  JavaScript and TypeScript files with JSX keep them during cleanup too. Spaces at the end of a
  line still go, except in Markdown. A file of a kind with no language profile, XML for one, is
  not cleaned at all.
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
  not removed by cleanup: the `pre-edit` hook denies them in code outside strings and comments
  because they can form invisible names. Markdown, HTML and YAML do not deny them. JSX files keep
  fillers during cleanup, and the `pre-edit` hook denies them outside strings, comments, and
  recognized JSX text-child spans.
  JSX attribute strings stay protected. Recognized source names can still be denied when they
  contain a filler.
- Placeholder denial applies only to the comment forms in this table:

  | Comment form | Extra condition |
  |---|---|
  | An elision mark (`...`, `…`, or brackets around the full comment) plus words naming omitted code, such as `# ... existing imports ...` | A code word such as `code`, `imports`, `methods`, `implementation`, or `file` appears |
  | No mark, with wording such as `rest of the code here`, `other methods go here`, or `your code here` | The comment is at the end of its block or the file, and it names code |
  | A comment containing only `snip` or `snipped` | No extra condition beyond the shared line-position rule below |
  | A comment containing only `...` or `…` | The comment is at the end of its block or the file |

  Each candidate stands alone on its line, or follows only `pass`, `...`, `{}`, `{ }`, `{`,
  `return`, `return;`, `;`, or a block header ending in `) {`. A comment after other code on its
  line passes. A bare ellipsis passes when its own comment has at least two spaces or tabs after
  its comment opener and the previous nonblank line must be a comment, or when the previous nonblank
  line ends in a comma or starts with a `- ` list item. The hook refuses a terminal bare `# ...`
  comment even when intended as punctuation, unless one of those bare-ellipsis exceptions applies.
  Comments with other words,
  comments that name no code, empty comments, and sentence comments
  such as `// existing code unchanged` pass. The scanner ignores a comment longer than 200
  characters.

  **Accepted false negatives:** `TODO: implement the rest` after partial code; a no-mark comment
  followed by a stand-in such as `return None`; an inline `/* ... */` as a whole function body; an
  annotated TypeScript header (`): T {`) with an inline omission; and a bare `...` indented by two
  or more spaces after its comment opener when the previous nonblank line is a comment.

  **Accepted false positive:** in brace languages, an indented heading comment directly above code
  at a shallower depth can be refused as a stub.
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
- Claude Code's response fields and recognized failure sentences determine whether a Bash proof
  counts; an unrecognized failure signal can be missed.
- A proof run counts as passed when the response reports no error, even if its output text says
  `exit status 1` or `command not found`.
- A passing proof does not show that the tests still test the goal. At Stop, the hook names test-like
  paths recorded through supported edit events when their digest differs from the last notice; it
  suppresses a notice when that path is among proof inputs changed since the previous Stop. It recognizes
  `test_*.py`, `*_test.py`, `*_test.go`, `*.test.*`, `*.spec.*`, and paths under `tests`, `test`,
  `__tests__`, or `spec`.
- The Stop hook tracks proof inputs named directly by commands and recognized build files, up to
  400 files. It does not follow files that scripts or imports load. It does not audit every Bash
  mutation or prove that changed tests still cover the goal.
- When Python's parser raises `MemoryError` during the cleanup meaning check, the hook removes
  trailing spaces and tabs outside protected strings and fixes the final newline for a whole-file
  write; it abandons every other cleanup change. An ordinary meaning mismatch abandons cleanup.
- Placeholder matching has the accepted false negatives and false positives listed in the table
  above.
- The scanner does not parse JSX. A back quote in JSX text (``<p>run `make`</p>``) can make the
  scanner read the lines after it as the start of a template string; where it does, those lines
  are not cleaned, and a placeholder comment or conflict marker in them is not refused.
- A `/*` glued to a word, path or glob character with a quote, back quote or line break before the
  next `*/` is uncertain: cleanup leaves that text, including carriage returns, as written, but
  conflict markers and placeholder comments inside it are still refused.
- The atlas masks display-math blocks only at a line start or after Markdown quote/list prefixes.
  It does not mask inline `$...$` math, so link-looking text inside an inline formula remains
  checked and can be reported.
- A `GOAL.md` over 200,000 bytes is not read; the Stop gate blocks and names it.
- At session start, the plugin selects the nearest eligible `.sentinel/` ancestor and records the
  governing project. Stop keeps that project even when Claude enters a nested project or worktree
  with its own `.sentinel/`. Start a new session in the nested project to select its goal.
- If the session record is missing because the plugin started mid-session or its state was removed,
  Stop reports the missing start state, treats the project as untrusted, and counts no proof as
  passed.
- A `.sentinel/` folder owned by another user is ignored.
- The trust and untrust commands are in `commands/`, not `skills/`, and the pattern that reads a
  `verify:` line is written twice, in `lib/sentinel.py` and in `atlas.py`; a test holds the 2
  equal.
- The plugin stores session records outside the project. A trusted Stop can also refresh
  `docs/atlas/` and run configured formatters, which can modify project files.
- A YAML file over 500,000 bytes is not parsed after an edit; the hook says so.
- A goal file that is there and cannot be read as UTF-8 text blocks the Stop gate and is named.
- Text over 2 million characters is checked for secrets and not cleaned; the hook says so.
- A `verify:` line may be a list item, a numbered item, a checkbox, bold, or italic. A line that says
  `verify:` and gives no command blocks the Stop gate and is named.
- When Claude requests Stop with a final line that starts `WAITING ON USER:` and contains a
  question, the gate lets that turn end and shows `NOT DONE`.
- Proven in a real Claude Code session only as far as the recorded run in
  [docs/LIVE-CHECK.md](docs/LIVE-CHECK.md) goes: Claude Code 2.1.347 on Linux, in headless mode
  (`claude -p`). Not exercised: an interactive session, where a hook's `ask` shows a permission
  prompt; auto mode; macOS; Windows; an install from the marketplace.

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
