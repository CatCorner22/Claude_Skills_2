4c80a362c0c24795a2caa219fadc4ca0 https://app.devin.ai/sessions/4c80a362c0c24795a2caa219fadc4ca0

identifier: devin-4c80a362c0c24795a2caa219fadc4ca0

Commit checked out: `0287edda0d52fc57099da9d64fd2896d49aa7d97` (tip of `devin/1797007985-first-pass-plugin`). Paths are under `plugins/code-sentinel-skills/` unless they name another folder.

## What breaks

1. **C6 names the wrong command.** For the correctness auditor: `python3 lib/sentinel.py langs | diff - skills/language-guardrails/references/languages.md` differs (28 lines against 926). Only `langs --markdown` matches (`lib/sentinel.py:462`). `CONNECTIONS.md` edge row 6 has the same error.
2. **"Code file" has 2 meanings.** For the tester of C1: feed `pre-edit` a Write of `notes.md` with content `"a\r\n\n\n\n\n\nb"`. The hook returns `"a\n\n\nb\n"`. C1 says the hook "changes nothing in a file that is not code". Cleanup runs on any profiled file (`lib/sentinel.py:299`); `is_code` excludes Markdown (`lib/sentinel.py:245-247`).
3. **The 2 `goal()` functions read different commands.** For the RECIPIENT who copies the template: put `skills/end-in-mind/assets/GOAL.template.md` at `.sentinel/GOAL.md` and call both. `sentinel.goal` returns `[]` (`lib/sentinel.py:95`); `atlas.goal` returns `['<test command>', '<lint or type-check command>']` (`atlas.py:105-106`). That is the "Broken when" of `CONNECTIONS.md` edge rows 7 and 8. No CRITERION tests it.
4. **Session state loses writes when hooks overlap.** For the RECIPIENT whose Claude edits in parallel: run 40 `post-edit` hooks at once with 1 `session_id`. `status` showed 27 edits; 3 hooks crashed with `FileNotFoundError` on the shared `.tmp` file (`lib/sentinel.py:72-85`). C4 rests on this counter (`lib/sentinel.py:380`).
5. **The Stop timeout does not cover its own work.** For the RECIPIENT: `hooks/hooks.json:14` gives 600 seconds. `stop` runs each `verify:` command in turn at 300 seconds each (`lib/sentinel.py:22`, `379-382`), then the atlas at 60 (`:389`). I ran 3 commands of `sleep 4` with `verify_timeout` 3: 9.2 seconds, so the times add. The plugin's own `.sentinel/GOAL.md:17-18` has 2 commands: 660 seconds. C5 demands an end "within the timeout".
6. **C11 creates state with no name, place or edge.** For the BUILDER: "approved … on this machine" must outlive a session, yet state is keyed by project and session (`lib/sentinel.py:67-69`). `FRAMEWORK.md` parts 3 and 4 and `CONNECTIONS.md` name no approval record. C11 needs new code, and every WORK UNIT reads "built before the run; pending audit" (`FRAMEWORK.md` part 6).
7. **C11's "a pass there approves it" rests on A-4, which the run's evidence qualifies.** `evidence/hooks-reference-excerpts.md:17` says PostToolUse can run after failed calls. `post_bash` never reads `tool_response` (`lib/sentinel.py:338-345`); contract row 1 omits that field. Not reproduced live (A-7).

## What to cut

- `names` from the `languages.json` contract row: 1 of 29 profiles has it, and both readers use `.get` (`lib/sentinel.py:54`, `atlas.py:89`).
- C5's "larger than 5 megabytes": `lib/sentinel.py` holds no size limit.

## What to add

- `CONNECTIONS.md` nodes: the session state file; `CLAUDE_PLUGIN_ROOT`, `CLAUDE_PLUGIN_DATA`, `CLAUDE_PROJECT_DIR`, `SENTINEL_OFF` (`lib/sentinel.py:68`, `410`, `413`).
- `languages.json` contract row: `name`, `proof`, `sources`, and each formatter's `when` (`lib/sentinel.py:358`, `437-438`).
- A map from each CRITERION to a WORK UNIT, and an owner for edges that cross units (atlas → `stop`; `GOAL.md` → both readers). A-11 names the risk; nothing closes it.
- A CRITERION line for edge rows 7 and 8.

## The 1 change this lens insists on

Before C11 is approved, define the approval record: path, key (exact command text plus project), writer, reader. Add it and the session state file to `CONNECTIONS.md` and `FRAMEWORK.md` part 4. Make `post-bash` read the exit code from `tool_response` (evidence line 19) instead of trusting A-4. Give the change a WORK UNIT.

## Checked and found sound

- `languages.json`: 29 profiles; every key the code reads is present and non-empty (script run).
- `languages.md` equals `langs --markdown` (diff run).
- `hooks/hooks.json` binds the 5 subcommands of `HOOKS` (`lib/sentinel.py:405`).
- `plugin.json` name matches `.claude-plugin/marketplace.json:47` and `docs/SKILLS.md:453`.
- `python3 tests/test_sentinel.py`: 33 pass. `atlas.py check .`: exit 0.
- Not run: `claude plugin validate`, `bash scripts/validate.sh`, a live session.

ATTACHMENT:{"url":"https://app.devin.ai/attachments/ea7a48c3-a4de-45d3-84b8-c7e1f5c1dfda/S5-lens-structural-integrity-report.md","fileSize":4400}
