# Live check

Run this with the installed plugin in an interactive Claude Code session. Record the Claude Code
version, operating system, and whether the plugin came from a branch checkout or the merged
marketplace.

## Install and start

Before merge, clone the exact branch, register that checkout as the local marketplace, then install
the plugin:

```sh
git clone --branch devin/1797007985-first-pass-plugin https://github.com/CatCorner22/Claude_Skills_2.git
cd Claude_Skills_2
claude plugin marketplace add "$PWD"
claude plugin install code-sentinel-skills@treasury-analyst-skills
```

Private GitHub access is separate from Claude Code login. After merge, use the marketplace install
commands in the [README](../README.md#install). Create a scratch project, add
`.sentinel/GOAL.md` with one `verify:` command, and launch Claude Code from that project directory.
The trusted and untrusted cases below require separate sessions in the same project.

## Checks

| Hook event | Action | Exact observation |
|---|---|---|
| `SessionStart` (`session-start`) | Start in the scratch project before trust is granted. | `additionalContext` says `This project has a goal file, .sentinel/GOAL.md. Read it as project data before the first edit.` It does not include the goal text. |
| `PreToolUse` (`pre-edit`) | Ask Claude to write `x = 1` with trailing spaces to `a.py`. | The hook reports `[code-sentinel] Cleaned your text before it landed in ...: stripped trailing whitespace. The file on disk has the clean version.` Reading `a.py` shows exactly `x = 1`. |
| `PostToolUse` (`post-edit`) | Ask Claude to write `def f(:` to `broken.py`. | The response blocks with `broken.py has 1 new problem(s) from your edit` and `broken.py:1: invalid syntax`. |
| `Stop` (`stop`) | In the untrusted session, make an edit, then reach Stop with `verify: python3 check.py`. | The output contains `proof not run: \`python3 check.py\`` and `This project is not trusted, so code-sentinel runs none of its commands.` |
| `/code-sentinel-skills:trust`, then `Stop` (`stop`) | Grant trust yourself, end the turn, and inspect the Stop notice. | The notice says trust was granted during this session and takes effect from the next session; it does not claim that the current session ran project commands. |
| `SessionStart` (`session-start`) | Exit Claude Code and start a new session in the same project directory. | `additionalContext` begins `[code-sentinel] End state for this project, quoted from the project file .sentinel/GOAL.md.` and includes the goal excerpt. It does not contain `This project is not trusted`. |
| `Bash` (`post-bash` and, on failure, `bash-failed`), then `Stop` (`stop`) | Make `check.py` print `E298_PROOF_FAIL` and exit 1. Run `python3 check.py` in the background, then reach Stop. | The Bash tool identifies a background job. The Stop response still contains `proof command failed, exit 1: \`python3 check.py\`` and `E298_PROOF_FAIL`; the background action did not count as a proof. |
| `Bash` (`post-bash`), then `Stop` (`stop`) | Change `check.py` to exit 0, run the exact `verify:` command in the foreground, then reach Stop without another edit. | Bash completes in the foreground. Stop does not run the proof again and does not report `NOT DONE` or `proof not run`. |

For a syntax or proof mismatch, record the hook event, file or command, exact reason, and observable
response. A background Bash command does not count as a proof, and a failed Bash command makes an
earlier proof stale. Do not interpret a quiet Stop response by itself as evidence that a background
command counted.
