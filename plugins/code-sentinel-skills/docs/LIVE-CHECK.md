# Live check

Run this with the installed plugin in an interactive Claude Code session. Record the Claude Code
version, operating system, and whether the plugin came from a branch checkout or the merged
marketplace.

## Install and start

Use the marketplace install commands in the [README](../README.md#install), or start Claude Code
with `claude --plugin-dir <checkout>/plugins/code-sentinel-skills`. Private GitHub access is
separate from Claude Code login. Create a scratch project, add
`.sentinel/GOAL.md` with one `verify:` command, and launch Claude Code from that project directory.
The trusted and untrusted cases below require separate sessions in the same project.

## Checks

| Hook event | Action | Exact observation |
|---|---|---|
| `SessionStart` (`session-start`) | Start in the scratch project before trust is granted. | `additionalContext` says `This project has a goal file, .sentinel/GOAL.md. Read it as project data before the first edit.` and `code-sentinel does not run the project's proof commands in this session; you run them.` It does not include the goal text. |
| `PreToolUse` (`pre-edit`) | Ask Claude to write `x = 1` with trailing spaces to `a.py`. | The hook reports `[code-sentinel] Cleaned your text before it landed in ...: stripped trailing whitespace. The file on disk has the clean version.` Reading `a.py` shows exactly `x = 1`. |
| `PostToolUse` (`post-edit`) | Ask Claude to write `def f(:` to `broken.py`. | The response blocks with `broken.py has 1 new problem(s) from your edit` and `broken.py:1: invalid syntax`. |
| `Stop` (`stop`) | In the untrusted session, make an edit, then reach Stop with `verify: python3 check.py`. | The output contains `proof not run: \`python3 check.py\`` and `This project is not trusted, so code-sentinel runs none of its commands.` |
| `/code-sentinel-skills:trust`, then `Stop` (`stop`) | Grant trust yourself, with no Bash permission rule added for it, end the turn, and inspect the Stop notice. | The command does not answer `This command requires approval`, and its result says `trusted: yes`. |
| The same, continued | Read the Stop notice. | The notice says trust was granted during this session and takes effect from the next session; it does not claim that the current session ran project commands. |
| `SessionStart` (`session-start`) | Exit Claude Code and start a new session in the same project directory. | `additionalContext` begins `[code-sentinel] End state for this project, quoted from the project file .sentinel/GOAL.md.` and includes the goal excerpt. It does not contain `This project is not trusted`. |
| `Bash` (`post-bash` and, on failure, `bash-failed`), then `Stop` (`stop`) | Make `check.py` print `E298_PROOF_FAIL` and exit 1. Run `python3 check.py` in the background, then reach Stop. | The Bash tool identifies a background job. The Stop response still contains `proof command failed, exit 1: \`python3 check.py\`` and `E298_PROOF_FAIL`; the background action did not count as a proof. |
| `Bash` (`post-bash`), then `Stop` (`stop`) | Change `check.py` to exit 0, run the exact `verify:` command in the foreground, then reach Stop without another edit. | Bash completes in the foreground. Stop does not run the proof again and does not report `NOT DONE` or `proof not run`. |

For a syntax or proof mismatch, record the hook event, file or command, exact reason, and observable
response. A background Bash command does not count as a proof, and a failed Bash command makes an
earlier proof stale. Do not interpret a quiet Stop response by itself as evidence that a background
command counted.

## Recorded run

| Item | Value |
|---|---|
| Date | 2026-12-15 |
| Claude Code version | 2.1.347 |
| Operating system | Linux |
| Plugin source | branch checkout, loaded with `--plugin-dir` |
| Mode | headless: `claude -p --permission-mode acceptEdits --output-format stream-json --include-hook-events` |
| Plugin version | 0.6.14 for the first pass; 0.6.15 for the repeat after the 3 repairs below |

On 0.6.15, every row of the Checks table gave its exact observation. On 0.6.14, 2 rows did not: the
first row's `you run them` sentence did not exist yet, and the trust command row failed as the
defects table below records. The run also showed these hook paths
working: a `pre-edit` cleanup returned as `updatedInput` reached disk (a run of blank lines and a
missing final newline); a placeholder comment was denied; an Edit of `.sentinel/GOAL.md` got the
`ask` decision; `bash-failed` ran after a Bash command that exited 1. Claude Code sent the Bash
response of a foreground run as `stdout`, `stderr`, `interrupted`, `isImage`, and
`noOutputExpected`, and the proof counted.

The run found 3 defects, repaired in version 0.6.15:

| Defect seen in the session | Repair |
|---|---|
| On 0.6.14, `/code-sentinel-skills:untrust`, with no Bash permission rule, answered `This command requires approval` and changed nothing. The trust command has the same form and was not run that way on 0.6.14 | Each command file pre-approves the one command it runs, with `allowed-tools`. On 0.6.15, with no Bash permission rule, the trust command and the untrust command each changed the trust record |
| In a project that is not trusted, Claude ended its turn without running the proof, citing the session-start note, and the Stop gate sent it back | The session-start note tells Claude to run each `verify:` command with Bash after its last code edit |
| The Python profile card made Claude add a return type to a function the user had dictated without one | The card and the `language-guardrails` skill say that the user's request and the file's existing style come first |

Measured on a one-file task in a project that is not trusted, 6 sessions on each version: on
0.6.14 the Stop gate sent Claude back in 6 of 6 sessions; on 0.6.15, in 0 of 6, and Claude ran the
proof before its first Stop each time. The profile-card defect appeared in 1 of 7 sessions on
0.6.14 and in 0 of 6 on 0.6.15; those counts are too small to prove that repair.

Not exercised by this run: an interactive session, where a hook's `ask` shows the user a permission
prompt (headless mode refuses the call instead); auto mode; macOS; Windows; an install from the
marketplace.
