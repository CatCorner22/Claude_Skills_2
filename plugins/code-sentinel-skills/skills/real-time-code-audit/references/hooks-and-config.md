# Hooks and config

## Contents
- [Hooks](#hooks)
- [Character fixes](#character-fixes)
- [Hard blocks](#hard-blocks)
- [Per-file checks](#per-file-checks)
- [Stop gate](#stop-gate)
- [Config](#config)
- [State](#state)
- [Limits](#limits)

## Hooks

| Event | Matcher | Handler | Timeout |
|---|---|---|---|
| SessionStart | all sources, including `compact` | `session-start` | 10 s |
| PreToolUse | `Write`, `Edit`, `MultiEdit`, `NotebookEdit` | `pre-edit` | 15 s |
| PreToolUse | `Bash` | `pre-bash` | 5 s |
| PostToolUse | `Write`, `Edit`, `MultiEdit`, `NotebookEdit` | `post-edit` | 30 s |
| PostToolUse | `Bash` | `post-bash` | 5 s |
| PostToolUseFailure | `Bash` | `bash-failed` | 5 s |
| Stop | all | `stop` | 600 s |

The slash commands trust and untrust act on the same project the hooks pick.

At session start in a project that is not trusted, the note points Claude to `.sentinel/GOAL.md`
and, when the goal has a `verify:` line, tells Claude to run each proof with Bash after its last
code edit. The note holds no text from the goal file. The first edit of each file type in a
session adds that language's profile card, marked as advice that ranks below the user's request
and the file's existing style.

Each handler (Claude Code only) is `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" hook <name>`.
It needs Python 3.8 or later. TOML syntax checks use Python 3.11's `tomllib`; Python 3.8–3.10
skip those checks. YAML syntax checks run only when optional PyYAML imports; otherwise the hook
reports that YAML syntax was not checked. If `python3` is absent, no hook can enforce checks.
The hooks use the Python standard library, except that YAML syntax checks need optional PyYAML.
A handler that crashes exits 1, which Claude Code treats as non-blocking.
Each handler stops its own work before its timeout, so it always answers: the Stop handler allows itself 560 s.

## Character fixes

Applied to the new text before it is written, for known file types only. The hook returns the
clean text as `updatedInput` and tells Claude what it changed.
The `pre-edit` hook applies pattern denials to `NotebookEdit` without character cleanup.

| Fix | Write | Edit | Notes |
|---|---|---|---|
| Remove zero-width space, word joiner, BOM, soft hyphen, direction marks, tag characters | yes | yes | Markdown, HTML and YAML keep invisible characters and non-breaking spaces. So does a JavaScript or TypeScript file that holds JSX. A joiner between 2 letters stays |
| Non-breaking and other odd-width spaces to space | yes | yes | Same rule |
| Normalize CRLF and unmasked lone CR | unless the file on disk uses CRLF | same | CRLF stays CRLF when the file on disk uses it |
| Strip trailing spaces and tabs | yes | all lines but the last | Markdown exempt |
| Collapse 3 or more blank lines to 2 | yes | no | |
| Exactly one final newline | yes | no | |

The last line of an Edit fragment is left alone because it may end mid-line.

The scanner masks recognized string spans, including triple-quoted strings, template literals,
heredocs, YAML block scalars, raw strings, Markdown code fences, and selected HTML elements.
Cleanup leaves characters inside those spans unchanged, including new text inserted into an open
multi-line string. Separate adjacent string literals are separate spans: characters between the
closed literals are outside both strings. Markdown, HTML, YAML, and JavaScript/TypeScript files
with JSX preserve invisible characters during cleanup. The scanner leaves an uncertain JavaScript
regex line unchanged. It also leaves text unchanged when it cannot follow a string form, including
Ruby `%q`, Elixir sigils, PHP mixed with HTML, or an Edit whose old text is not found exactly once.
Python cleanup compares syntax trees before and after and abandons changes that alter the tree.

## Hard blocks

The `pre-edit` hook denies a write that matches one of these patterns before it reaches disk.

- Secrets: private key header, AWS access key, GitHub token, Slack token, `sk-` API key, Google API key.
- Bidirectional controls U+202A–U+202E and U+2066–U+2069 (the Trojan Source ranges).
- The `pre-edit` hook denies a Hangul filler outside strings and comments in code, except inside
  recognized JSX text-child spans in `.jsx` and `.tsx`; JSX attribute strings remain protected.
  Markdown, HTML, and YAML do not deny fillers.
- Merge conflict markers (`<<<<<<< `, `>>>>>>> ` and `||||||| ` at the start of a line), in code files.
- Placeholder comments such as `// ... existing code ...`, `// ...` or `# rest of the implementation here`, in code files.
  A comment that only speaks of existing code (`# The existing code stays unchanged.`) passes.
- A marker or placeholder inside a string of the file it lands in (a test fixture) passes, for Write, Edit and MultiEdit.

## Per-file checks

Run after each write. Syntax problems always count. Lint problems count only if they were not in
the file before the session's first edit to it. Lines are compared with line and column numbers removed.

The hook uses Python's standard library for Python and JSON syntax. Python 3.11 or later adds the
built-in TOML parser; Python 3.8–3.10 skip TOML syntax checks. YAML syntax checks run with optional
PyYAML; without it, the hook reports that YAML syntax was not checked. Other checks run when the
tool is on PATH. A tool in the project's
`node_modules/.bin`, and a linter that loads project configuration (`eslint`, `stylelint`,
`luacheck`, `sqlfluff`), runs only in a trusted project. An unavailable or timed-out check is
reported as skipped. See the language reference in `code-sentinel-skills:language-guardrails`.

## Stop gate

The gate runs when the session made an edit or ran a Bash command. In order:
1. In a trusted project, format each touched file, if the project has that formatter's config
   file or, for Go, Rust, and Dart, the project file (`go.mod`, `Cargo.toml`, `pubspec.yaml`).
   The `autoformat` setting must be true, the formatter must be available, the file's real path
   must stay inside the project, and time must remain in the Stop budget.
2. Re-check each touched file.
3. Prove each `verify:` command from `.sentinel/GOAL.md` that has not passed since the last edit
   or other Bash command.

   | Event | Proof state |
   |---|---|
   | `post-bash` reports foreground execution whose trimmed command matches a `verify:` line, whose response has no failure signal, and whose cwd is the governing project | The hook counts the proof |
   | Matching command text with a background run, a different cwd, or an uncounted response | Earlier proof state stays unchanged |
   | Any other Bash command | Earlier proofs become stale |
   | `bash-failed` event | Earlier proofs become stale |

   In an untrusted project, the hook runs no proof and tells Claude to run it with Bash. The
   `proof not run` message identifies this untrusted-project case. A trusted hook can also skip a
   proof when its time budget expires; that message names the command it could not run.
4. Refresh `docs/atlas/` if it holds `MINDMAP.md` and `INDEX.md`, and fail on a broken link,
   image, footnote, or missing generated block, or when the refresh cannot finish. In a project
   that is not trusted the refresh does not run `git`, so it leaves the mind map as it is.

At session start, the hook selects the nearest eligible ancestor with `.sentinel/` and records it
as the governing project. Stop uses that recorded project if Claude later enters a nested project
or worktree. A per-file check that times out is reported to the user as skipped.

Any failure blocks the stop with the output. The gate lets Claude stop, and shows the user a
message that starts `[code-sentinel] NOT DONE`, in 2 cases: after `max_blocks` identical blocks
in a row, the next same-reason attempt releases Stop; and when Claude's final line starts
`WAITING ON USER:` and contains a question.

If the proof commands would take longer than the hook's 560 s, the hook does not go silent. It
blocks and names the commands it had no time to run.

## Trust

`python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" trust <project>` records the project's path and a hash of its `verify:`
commands in `~/.config/code-sentinel/trust.json`. `untrust` removes it. `status` shows it. The
slash commands `/code-sentinel-skills:trust` and `/code-sentinel-skills:untrust` run these for
the user; Claude cannot start them. Each command file pre-approves the one command it runs
(`allowed-tools`), so it works under the user's default permissions. Trust ends when a `verify:` line is added, removed, or changed.
Trust given while a session is open counts from the next session. What each session began with is
kept in `~/.config/code-sentinel/sessions/`, so deleting the plugin's cache does not change it.

Claude Code asks the user before Claude may write anything in `~/.config/code-sentinel/`,
`.sentinel/GOAL.md` or `.sentinel/config.json` (also through a link to one),
or run a Bash command that names the trust record or the trust command. When the proof commands
change during a session, the next stop tells the user.

## Config

`.sentinel/config.json` in the project. All keys are optional.

| Key | Default | Meaning |
|---|---|---|
| `fix_chars` | `true` | Clean characters before the write |
| `autoformat` | `true` | Run formatters at stop |
| `verify_timeout` | `300` | Seconds allowed per proof command |
| `max_blocks` | `3` | Identical stop blocks before giving up. Never below 1 |

A value of the wrong type is ignored and the default is used.

Set `SENTINEL_OFF=1` in the environment that starts Claude Code, or under `env` in `.claude/settings.json`, to switch every hook off.

## State

Session state lives in `${CLAUDE_PLUGIN_DATA}`, or `~/.cache/code-sentinel/` when that is unset.
It holds touched files, lint baselines, open findings, and which proof commands passed. A lock
file beside it lets hooks that run at the same time take turns. Session records stay outside the
project. A trusted Stop can also refresh `docs/atlas/` and run configured formatters, which can
modify project files.

## Limits

- Edits made by Bash (`sed -i`, redirects) are not checked one by one. A counted foreground
  `verify:` run leaves its proof current; any other Bash command or a `bash-failed` event makes
  earlier proof stale.
- NotebookEdit cells are not cleaned. Secrets and bidirectional controls are refused in every cell; Hangul fillers, conflict markers, and placeholder comments are refused in non-Markdown cells.
- The hooks need Python 3.8 or later on PATH and Claude Code's Bash tool. If `python3` is absent,
  the hooks cannot run and no checks are enforced, regardless of operating system.
- If the session-start record is missing because the plugin started mid-session or the record was
  removed, Stop reports the missing start state, treats the project as untrusted, and counts no
  proof as passed.
- Claude.ai has no hooks. There, the skills guide the work but nothing enforces it.
- In auto mode, Claude Code can ask Claude to re-issue a call whose input a hook changed.
