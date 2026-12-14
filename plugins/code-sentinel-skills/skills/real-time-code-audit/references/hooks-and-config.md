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

Each handler (Claude Code only) is `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" hook <name>`.
It needs Python 3.8 or later; PyYAML is optional but required for YAML syntax checks (3.11 for TOML).
A handler that crashes exits 1, which Claude Code treats as non-blocking.
Each handler stops its own work before its timeout, so it always answers: the Stop handler allows itself 560 s.

## Character fixes

Applied to the new text before it is written, for known file types only. The hook returns the
clean text as `updatedInput` and tells Claude what it changed.

| Fix | Write | Edit | Notes |
|---|---|---|---|
| Remove zero-width space, word joiner, BOM, soft hyphen, direction marks, tag characters, fillers | yes | yes | Not in Markdown or HTML, where they can be real text. A joiner between 2 letters stays |
| Non-breaking and other odd-width spaces to space | yes | yes | Same rule |
| CRLF to LF | unless the file on disk uses CRLF | same | |
| Strip trailing spaces and tabs | yes | all lines but the last | Markdown exempt |
| Collapse 3 or more blank lines to 2 | yes | no | |
| Exactly one final newline | yes | no | |

The last line of an Edit fragment is left alone because it may end mid-line.

**Strings are never changed.** A scanner marks every character inside a string literal: quotes on
1 line, triple quotes, template literals, heredocs, YAML block scalars, raw strings, fenced code
in Markdown, and `<pre>`, `<script>`, `<style>`, `<textarea>` in HTML. Marked characters stay as
they are. An Edit is scanned in the file it lands in, so new text inside an open multi-line
string is left alone. Text with no quotes is data too, so YAML and any JavaScript or TypeScript
file with JSX tags get the prose rule: only trailing spaces and line ends are cleaned. A line with a
JavaScript regex literal is left whole. On any line, what lies between the first and the last quote
keeps its invisible characters, because it may be a nested string. Where the scanner cannot follow a string form (Ruby `%q`, Elixir sigils,
PHP mixed with HTML, an Edit whose old text is not found exactly once), it changes nothing. For
Python, the hook also compares the syntax tree before and after, and drops the cleanup if they differ.

## Hard blocks

The write is denied and never reaches disk.

- Secrets: private key header, AWS access key, GitHub token, Slack token, `sk-` API key, Google API key.
- Bidirectional control characters (the Trojan Source attack).
- Merge conflict markers (`<<<<<<< `, `>>>>>>> ` and `||||||| ` at the start of a line), in code files.
- Placeholder comments such as `// ... existing code ...`, `// ...` or `# rest of the implementation here`, in code files.
  A comment that only speaks of existing code (`# The existing code stays unchanged.`) passes.
- A marker or placeholder inside a string of the file it lands in (a test fixture) passes, for Write, Edit and MultiEdit.

## Per-file checks

Run after each write. Syntax problems always count. Lint problems count only if they were not in
the file before the session's first edit to it. Lines are compared with line and column numbers removed.

Built in: Python, JSON, TOML, and YAML (YAML needs PyYAML). Other checks run when the tool is on
PATH. A tool in the project's `node_modules/.bin`, and a linter that loads code from the project's
configuration (`eslint`, `stylelint`, `luacheck`, `sqlfluff`), runs only in a trusted project. See the language reference in `code-sentinel-skills:language-guardrails`.

## Stop gate

The gate runs when the session made an edit or ran a Bash command. In order:
1. In a trusted project, format each touched file, if the project has that formatter's config
   file or, for Go, Rust, and Dart, the project file (`go.mod`, `Cargo.toml`, `pubspec.yaml`).
2. Re-check each touched file.
3. Prove each `verify:` command from `.sentinel/GOAL.md` that has not passed since the last edit
   or other Bash command. In a trusted project the hook runs it. In a project that is not
   trusted the hook runs nothing: it sends Claude back to run the command with the Bash tool.
   A Bash run counts only when its text matches the `verify:` line exactly, it exited 0, and it
   ran in the foreground to the end. A Bash command that fails makes earlier proof stale.
4. Refresh `docs/atlas/` if it holds `MINDMAP.md` and `INDEX.md`, and fail on a broken link,
   image, footnote, or missing generated block, or when the refresh cannot finish. In a project
   that is not trusted the refresh does not run `git`, so it leaves the mind map as it is.

The project is the nearest folder at or above Claude's working folder that has `.sentinel/`.
A per-file check that times out is reported to the user as not run.

Any failure blocks the stop with the output. The gate lets Claude stop, and shows the user a
message that starts `[code-sentinel] NOT DONE`, in 2 cases: after `max_blocks` identical blocks
in a row, and when the last line of Claude's last message starts `WAITING ON USER:` and is not
inside a code fence.

If the proof commands would take longer than the hook's 560 s, the hook does not go silent. It
blocks and names the commands it had no time to run.

## Trust

`python3 lib/sentinel.py trust <project>` records the project's path and a hash of its `verify:`
commands in `~/.config/code-sentinel/trust.json`. `untrust` removes it. `status` shows it. The
slash commands `/code-sentinel-skills:trust` and `/code-sentinel-skills:untrust` run these for
the user; Claude cannot start them. Trust ends when a `verify:` line is added, removed, or changed.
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
file beside it lets hooks that run at the same time take turns. Nothing is written to the project
except what you create: `.sentinel/GOAL.md` and `.sentinel/config.json`.

## Limits

- Edits made by Bash (`sed -i`, redirects) are not checked one by one. Any Bash command makes
  earlier proof stale, so the Stop gate's proof commands still judge the result.
- Notebook edits are checked for secrets and bidirectional controls. They are not cleaned.
- The hooks need `python3` on PATH and the Bash tool: macOS, Linux, or WSL. On Windows without
  WSL they fail and Claude Code goes on without them.
- A session whose state file was deleted looks like a new session.
- Claude.ai has no hooks. There, the skills guide the work but nothing enforces it.
- In auto mode, Claude Code can ask Claude to re-issue a call whose input a hook changed.
