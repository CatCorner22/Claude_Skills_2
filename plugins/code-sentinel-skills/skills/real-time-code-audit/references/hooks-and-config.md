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
| PreToolUse | `Write`, `Edit`, `MultiEdit` | `pre-edit` | 15 s |
| PostToolUse | `Write`, `Edit`, `MultiEdit` | `post-edit` | 30 s |
| PostToolUse | `Bash` | `post-bash` | 5 s |
| Stop | all | `stop` | 600 s |

Each handler is `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" hook <name>`. It needs Python 3.8
or later and no packages (3.11 for the TOML check). A handler that crashes exits 1, which Claude Code treats as non-blocking.

## Character fixes

Applied to the new text before it is written, for known file types only. The hook returns the
clean text as `updatedInput` and tells Claude what it changed.

| Fix | Write | Edit | Notes |
|---|---|---|---|
| Remove zero-width space, joiners, word joiner, BOM, soft hyphen | yes | yes | Code files only. Lines with a quote are left alone: the character may be string data |
| Non-breaking space to space | yes | yes | Same rule |
| CRLF to LF | yes | if the file uses LF | |
| Strip trailing spaces and tabs | yes | all lines but the last | Markdown exempt |
| Collapse 3 or more blank lines to 2 | yes | no | |
| Exactly one final newline | yes | no | |

The last line of an Edit fragment is left alone because it may end mid-line.

## Hard blocks

The write is denied and never reaches disk.

- Secrets: private key header, AWS access key, GitHub token, Slack token, `sk-` API key, Google API key.
- Bidirectional control characters (the Trojan Source attack).
- Merge conflict markers, in code files.
- Placeholder comments such as `// ... existing code ...` or `# rest of the implementation here`, in code files.

## Per-file checks

Run after each write. Syntax problems always count. Lint problems count only if they were not in
the file before the session's first edit to it. Lines are compared with line and column numbers removed.

Built in: Python, JSON, TOML, and YAML (YAML needs PyYAML). Other checks run when the tool is on
PATH or in `node_modules/.bin`. See the language reference in `code-sentinel-skills:language-guardrails`.

## Stop gate

In order:
1. Format each touched file, if the project has that formatter's config.
2. Re-check each touched file.
3. Run each `verify:` command from `.sentinel/GOAL.md` that has not passed since the last edit.
   A pass counts only when the Bash command matches the `verify:` line exactly and no edit or
   other Bash command came after it.
4. Refresh `docs/atlas/` if it exists, and fail on broken links or footnotes.

Any failure blocks the stop with the output. After `max_blocks` identical blocks the gate lets
Claude stop and shows the user a "NOT DONE" message.

## Config

`.sentinel/config.json` in the project. All keys are optional.

| Key | Default | Meaning |
|---|---|---|
| `fix_chars` | `true` | Clean characters before the write |
| `autoformat` | `true` | Run formatters at stop |
| `verify_timeout` | `300` | Seconds allowed per proof command |
| `max_blocks` | `3` | Identical stop blocks before giving up |

Set `SENTINEL_OFF=1` in the environment to switch every hook off.

## State

Session state lives in `${CLAUDE_PLUGIN_DATA}`, or `~/.cache/code-sentinel/` when that is unset.
It holds touched files, lint baselines, open findings, and which proof commands passed. Nothing
is written to the project except what you create: `.sentinel/GOAL.md` and `.sentinel/config.json`.

## Limits

- The hooks do not see edits made by Bash (`sed -i`, redirects). The Stop gate's proof commands still do.
- Notebook edits are not cleaned.
- A trailing space inside a multi-line string literal is stripped. Set `fix_chars` to `false` if a file needs one.
- Claude.ai has no hooks. There, the skills guide the work but nothing enforces it.
- In auto mode, Claude Code can ask Claude to re-issue a call whose input a hook changed.
