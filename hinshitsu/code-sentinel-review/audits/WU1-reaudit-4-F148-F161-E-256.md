identifier: a31a6e24eade4a59b3194a3aa6458223

# Fourth re-audit of F-148 to F-161 and the older FINDINGS still reproducing — code-sentinel-skills at `5acb026`

Commit checked out and audited: `5acb026a3f628aa2cec175cf9093fc5567aa489a` (2 clones, both `git status` clean before and after). When I finished, the branch tip was `6a889036fd36d67a39c73ae9c613c3217e269a67`, and `git diff --stat 5acb026 origin/devin/1797007985-first-pass-plugin -- plugins/` is **not empty** (E1). I audited `5acb026` as told; nothing below is about the later commit.

Verdict in 5 lines:

- F-148, F-153, F-159 and F-160 do not reproduce, by the trigger as written or by my variations. F-149, F-150, F-151, F-154 and F-155 do not reproduce as written (F-155 but for its 2 footnote cases) and reproduce by variation.
- C5 is not met: `pre-edit` takes 15.9 s to 45 s and more on a YAML file of 100 KB to 200 KB (timeout 15 s), and `pre-bash` takes 11 s to 71 s on a command that repeats the word `sentinel` (timeout 5 s). Both are in the parent too; neither came with this repair.
- C2 as written is not met: 22 of my 66 sound comments are refused, each in a form the README lists. C1 as written is not met (F-49, an accepted limit).
- The 2 README lists equal the code for every listed code point and form I tested, with 1 exception: in Python a Hangul filler beside a letter is kept, and the README says it is removed.
- C9: the 6 commands exit 0, 2 times each, same result. The suite passed 4 times of 4 under Python 3.12 (1 beside a second copy) and 1 time under Python 3.9. All 11 tests of `SixthAudit` and `SixthAuditAtlas` fail at the parent `b0455a4`.

## Scope received

# Role scope — Fourth re-audit of FINDINGS F-148 to F-161, and the older FINDINGS their report found still reproducing

You are an AUDITOR in a hinshitsu run (rule 14.3(a)). You hold 1 role: you re-run the trigger of each of the FINDINGS named below on the DELIVERABLE as it is now, and you report for each whether it still reproduces, by the trigger as written and by 1 or more variations of your own. You did not raise these FINDINGS and you did not build or repair this work.

## Filled in by the ORCHESTRATOR

- DELIVERABLE: the plugin in `plugins/code-sentinel-skills/`.
- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `5acb026a3f628aa2cec175cf9093fc5567aa489a`. Check out that commit. A later commit may exist on the branch; if `git diff --stat 5acb026 origin/devin/1797007985-first-pass-plugin -- plugins/` is not empty, say so and still audit `5acb026`. State in your report the commit you checked out.
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
- Install `ruff` and PyYAML (`pip install ruff pyyaml`) and, if you can, `shellcheck` and Python 3.9; report their versions.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub.
- The FINDINGS: F-148 to F-161 (entries E-224 to E-237 of the log; full triggers in `audits/WU1-reaudit-3-F132-F147-E-218.md`), and every older FINDING that report's result table marks REPRODUCES. That report was written against commit `7bf5d60`. The builder's account of the repairs is in the `TRACE` entries E-239, E-254 and E-255 of `hinshitsu/code-sentinel-review/AUDIT-LOG.md`; do not take it as proof. The USER accepted 5 limits in writing (entry E-223): Bash that hides its words or changes the plugin's own state files, F-49, F-75, F-14, F-24. For those, run the triggers, report what you see, and judge 1 thing only: whether each sentence of `README.md` (section Limits) about it is true and complete, the consequences included. The builder's 2 choices stand: a comment is refused as a placeholder only in the forms the README lists, and only the characters the README lists are removed. Say whether each list equals what the code does (test each listed code point and each listed form), and whether C1 and C2 as written are met. Build a corpus of 40 or more sound comments of your own and report each that is refused. Also time the `pre-edit` hook and `atlas.py check` on hostile text of your own (long lines, repeated marks, an unclosed comment or string of each kind, deep nesting, 400 KB and more) and report any run over 5 seconds. Run the test suite under Python 3.9 if you can.
- Tests: the repairs' tests are the classes `SixthAudit` and `SixthAuditAtlas` of `tests/test_sentinel.py`, and `FourthAudit.test_a_link_to_an_old_goal_folder_made_in_the_session_does_not_take_over`. Run each test method defined in those 2 classes (not the inherited ones) at the commit under review, and against the parent `b0455a4` (that commit's `lib/` and `skills/project-atlas/scripts/atlas.py`, with the test file of the commit under review; give each test a time limit, 1 of them may hang there). Report, by name, which fail at the parent and which do not (C9). Run the whole suite 3 times, 1 of them while a second copy runs in another clone, and report any failure.
- CRITERIA, word for word from entry E-47:

All paths are under `plugins/code-sentinel-skills/` unless they start with another folder. "The hook" means `python3 lib/sentinel.py hook <name>` fed 1 JSON event on standard input. "Trusted" has the meaning of D-5 (E-41). This entry replaces the text of E-18.

- C1. The `pre-edit` hook cleans a Write, Edit or MultiEdit before it lands. In a file with a language profile other than Markdown it removes trailing spaces and tabs, invisible characters and non-breaking spaces, carriage returns (unless the file on disk uses them) and, on a Write, runs of 4 or more newlines, and it sets exactly 1 final newline. In Markdown it does the same except that it keeps trailing spaces. It changes no character inside a string literal, whether the string is on 1 line or spans lines; where it cannot tell whether a character is inside a string, it changes nothing on that line. An invisible character outside a string, on a line that also holds a string, is removed. It returns the whole tool input with every field it did not change. It changes nothing in a file with no language profile. Test: `python3 tests/test_sentinel.py`, and the adversarial tester feeds the hook events of its own, among them the RED CELL's T5 and T7.
- C2. The `pre-edit` hook refuses, with `permissionDecision` `deny`, a Write, Edit, MultiEdit or NotebookEdit that holds a private key, an access key or token of the 6 kinds in `lib/sentinel.py` `SECRETS`, a bidirectional control character, or (in a file with a language profile other than Markdown) a merge-conflict marker or a placeholder for omitted code. It does not refuse sound text: on a corpus of 20 or more sound files that the adversarial tester builds (docstring headings underlined with equals signs, test fixtures, this plugin's own source and tests), it refuses 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester's corpus.
- C3. The `post-edit` hook returns `decision` `block` with the file, the line and the message of every syntax error, and of every lint finding that the file did not have before the session's first edit to it; it returns nothing for an edit that adds no fault. Test: `python3 tests/test_sentinel.py`, and the correctness auditor runs the hook on files of its own in Python, JavaScript, JSON, YAML, TOML and shell.
- C4. After any Write, Edit, MultiEdit or Bash command in the session, the `stop` hook returns `decision` `block` until every `verify:` command of `.sentinel/GOAL.md` has exited 0 after the last such event. A run counts only when the hook ran the command itself (trusted project), or when the `post-bash` event shows the same command text, run in the foreground, with a response that reports no error and no interruption. The hook returns nothing when the session made no edit and ran no Bash command. (The next 2 sentences depend on the USER's answers to questions 3 and 4.) After `max_blocks` identical blocks in a row, 3 unless the USER's own configuration says otherwise and never less than 1, the hook stops blocking and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. When Claude's last message holds a line that starts `WAITING ON USER:`, the hook does not block and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T1, T2 and T3; the correctness auditor runs the sequence edit, stop, fix, stop by hand.
- C5. No hook stops the session by its own fault, and none fails silently. On standard input that is empty, not JSON, or JSON that lacks a field, on a `.sentinel/config.json` that is missing, not JSON, not an object or holds a value of the wrong type, on a file that is missing, binary, empty or larger than 5 megabytes, each hook exits 0 or 1, never 2, and prints no partial JSON. Each hook ends before the timeout that `hooks/hooks.json` sets for it: the `stop` hook gives all its proof commands, formatters and the atlas refresh 1 shared budget that is 30 seconds or more below its timeout, and when the budget runs out it returns `decision` `block` with the words `ran out of time` and the commands not run. Test: `python3 tests/test_sentinel.py` with a test for the RED CELL's T10 at a small scale; the adversarial tester runs each input case and records the exit code, the output and the time.
- C6. `lib/languages.json` holds 29 profiles, and each has 1 or more strengths, weaknesses, guardrails and source URLs; `skills/language-guardrails/references/languages.md` equals the output of `python3 lib/sentinel.py langs --markdown`. Test: the correctness auditor runs the command and `diff`, and counts the fields with a script.
- C7. `skills/project-atlas/scripts/atlas.py init` creates `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md` and `assets/` and changes no text that exists; `refresh` rewrites only the text between the generated marks; `check` exits 1 on a stale block, a broken relative link, a missing image, a footnote that is defined and not used, and a footnote that is used and not defined, and exits 0 otherwise; the index lists every document, heading, image, URL and footnote of the atlas; `atlas.py` and `lib/sentinel.py` read the same `verify:` commands from 1 `.sentinel/GOAL.md`. Test: `python3 tests/test_sentinel.py`, with a test that feeds both readers `skills/end-in-mind/assets/GOAL.template.md`; the adversarial tester builds atlases of its own.
- C8. Every sentence in `README.md`, the 4 `SKILL.md` files, their `references/` files, `.sentinel/GOAL.md` and `docs/atlas/REFERENCE.md` that states what the plugin does is true of the code at the commit under review; every relative link resolves; no outside URL answers with status 404 or 410 or names a host that does not resolve, and the status of each URL is recorded. Test: the framework-drift auditor checks each sentence against the code, and the forensic auditor runs a link check and saves its output.
- C9. At the final commit these 6 commands exit 0, 2 times each with the same result: `python3 tests/test_sentinel.py`; `ruff check plugins/code-sentinel-skills`; `python3 skills/project-atlas/scripts/atlas.py check .` (run in `plugins/code-sentinel-skills`); `claude plugin validate plugins/code-sentinel-skills`; `bash scripts/validate.sh`; `python3 scripts/gen-catalog.py` followed by `git diff --exit-code docs/`. Every fault this run confirms and repairs has a test that fails at the parent commit of the repair. Test: the correctness auditor runs each command 2 times, and runs each new test against the parent commit of its repair and saves the failing output.
- C10a. With an empty home folder and no Claude login, a RECIPIENT who follows only `README.md` adds the marketplace from a clone of the branch, installs `code-sentinel-skills`, and the installed copy's hooks answer the 3 events (a Write with a trailing space, a Write with a syntax error, a stop with a failing proof) as C1, C3 and C4 state. `README.md` states: the branch to install from before the merge; that the hooks need `python3` 3.8 or later on the PATH and what happens without it; where to set `SENTINEL_OFF=1`; that edits made through the Bash tool are not checked one by one; how to trust and untrust a project; which parts work in Claude.ai. Each step of a `SKILL.md` that needs the plugin's files says "Claude Code only". Test: the recipient-experience auditor performs each step and saves the output.
- C10b. `docs/LIVE-CHECK.md` lists the steps of a check in a real Claude Code session: the text to type and what the USER must see, for cleanup, a syntax block, the stop gate, the trust step, and a proof run in the background. Test: a run of the steps in a logged-in session with the output saved; without a login in the run, C10b is UNVERIFIED and the delivery report says so.
- C11. In a project that is not trusted, no hook executes a file or command that the project supplies: no `verify:` command, no tool under the project's `node_modules/.bin`, no formatter. The `stop` hook then blocks, quotes each proof command, and tells Claude to run it through the Bash tool. Trust is given only by `sentinel.py trust`, is stored outside the project, and ends when a `verify:` line is added, removed or changed. `sentinel.py status` shows whether the project is trusted and for which commands; `sentinel.py untrust` removes the trust. (This CRITERION depends on the USER's answer to question 2.) Test: `python3 tests/test_sentinel.py`, with tests in which a `verify:` command, a `node_modules/.bin/ruff` and a formatter each write a marker file, and the file does not exist after `pre-edit`, `post-edit` and `stop` in a project that is not trusted.
- C12. No file in the project loosens the gate without the USER seeing it. For a Write, Edit or MultiEdit to `.sentinel/GOAL.md` or `.sentinel/config.json` the `pre-edit` hook returns `permissionDecision` `ask`, so that Claude Code asks the USER. A `max_blocks` below 1 is read as 1. When the `verify:` commands differ from those at the session's start, the `stop` hook's next output holds a `systemMessage` that names the change. The `session-start` hook presents the goal text as data from a project file, and does not inject it for a project that is not trusted. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T4.
- C13. Every deny, block and give-up message starts with `[code-sentinel]`, names the file or the command and the fault, and states the next action. Test: the recipient-experience auditor reads each message that the tests and its own runs produce.
- C14. Hooks of 1 session that run at the same time lose no edit, lose no file from the session state and do not crash: 40 `post-edit` hooks started together on 40 files record 40 edits and 40 files, and each exits 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester repeats it.
- The parts of C4 and C11 that E-42 marks as depending on the answers to questions 2, 3 and 4 stand as written: the USER answered trust, release and allow (E-46).



## Your job

For each FINDING in your set: run its trigger, as written, against the commit under review, in a scratch folder outside the checkout. Where the interface changed so that the trigger cannot run as written, run the nearest trigger that tests the same fault and say what you changed. Then try 1 variation of your own that attacks the same fault from another side. Look also for a fault that a repair brought in: sound text now refused, a string changed by cleanup, a hook slower than its timeout.

## Report

1. First line: the identifier that your runtime gave this run (session ID). If you cannot read it, write `identifier: not visible to me`.
2. `## Scope received` — this scope, word for word.
3. `## Examined` — each command you ran with its complete output.
4. `## Result for each FINDING` — a table: FINDING, the trigger you ran, `REPRODUCES` or `DOES NOT REPRODUCE`, the EVIDENCE (command and output).
5. `## Findings` — each new fault you met, numbered: **Class** (BLOCKER, DEFECT, FRAGILITY or STYLE, as `GLOSSARY.md` defines them); **Where**; **Trigger**; **Violates**; **Proposed fix**. A FINDING that still reproduces is listed here too.
6. `## Not examined`.

## Limits

- Do not change the DELIVERABLE or any file in the RUN FOLDER.
- Report what you observed. Do not report a check that you did not run. A check that you cannot run is UNVERIFIED, with the reason.
- Do not soften a result because the work is far along.

## Examined

How to read this section. Every probe ran in `/home/ubuntu/repos/audit-s7/scratch/`, outside both clones. `rev` is a copy of `plugins/code-sentinel-skills/` at `5acb026`; `par` is the same copy with `lib/` and `skills/project-atlas/scripts/atlas.py` of `b0455a4`. Each probe makes a new temporary project, home folder and `CLAUDE_PLUGIN_DATA`, and feeds `python3 lib/sentinel.py hook <name>` 1 JSON event on standard input, or runs `atlas.py`. The probes are Python scripts of mine (`h.py`, `p/p1.py` to `p/p12.py`); the command of each block is `python3 p/<name>.py rev` (or `par`). **Deviation from "complete output"**: I print each output line up to 230 characters (330 in E9) and mark a cut with ` …`; in E4 and E12 I print only the summary line and every run over 5 s, and say how many lines I left out; the repeated block reason `[code-sentinel] Not done. The end state is not proven yet. …` is shortened in E9. Nothing else is left out. No TRACE entry of the builder is used as evidence.

Versions: `ruff 0.17.7`; PyYAML `6.0.4`; Python `3.12.16` (default) and `3.9.25` (pyenv, no PyYAML there); `ShellCheck 0.8.0`; `claude 2.1.346 (Claude Code)`, not logged in.

**E1. The commit and the branch**

```
$ git -C clone rev-parse HEAD
5acb026a3f628aa2cec175cf9093fc5567aa489a
$ git -C clone fetch -q origin && git -C clone rev-parse origin/devin/1797007985-first-pass-plugin
6a889036fd36d67a39c73ae9c613c3217e269a67
$ git -C clone diff --stat 5acb026 origin/devin/1797007985-first-pass-plugin -- plugins/
 .../code-sentinel-skills/.claude-plugin/plugin.json    |  2 +-
 plugins/code-sentinel-skills/README.md                 |  7 ++++++-
 plugins/code-sentinel-skills/lib/sentinel.py           |  8 +++++---
 plugins/code-sentinel-skills/tests/test_sentinel.py    | 18 ++++++++++++++++++
 4 files changed, 30 insertions(+), 5 deletions(-)
$ git -C clone log --format='%h %s' 5acb026..origin/devin/1797007985-first-pass-plugin
6a88903 hinshitsu: builder trace for review repairs (E-258)
fac9d9a code-sentinel: a glob that is no comment hides no string; a printed exit code with more on its line is no failure; state the worktree limit; 0.6.3
18bfbc4 hinshitsu: sub-agent identifiers of the fourth re-audit (E-257)
4d34afd hinshitsu: launch of the fourth re-audit (E-256)
ed0dd6a hinshitsu: builder trace for the third re-audit repairs (E-255)
$ git -C clone status --porcelain | wc -l ; git -C scratch/clone2 status --porcelain | wc -l     (after all runs)
0
0
```

**E2. The tests of the repairs, at the commit and at the parent (C9)**

Each method alone: `timeout 120 python3 tests/test_sentinel.py <Class>.<method>`, in `rev` and in `par` (the test file of `5acb026` in both; `diff` of the 2 test files is empty). Last line of each run:

```
rev SixthAudit.test_a_comment_left_open_gets_an_answer exit=0 0.3s :: OK 
rev SixthAudit.test_many_comment_lines_and_one_long_fence_are_judged_in_time exit=0 1.8s :: OK 
rev SixthAudit.test_a_comment_that_names_no_code_or_follows_code_is_sound exit=0 1.6s :: OK 
rev SixthAudit.test_a_quote_inside_shell_back_quotes_is_not_cleaned exit=0 0.2s :: OK 
rev SixthAudit.test_a_session_with_no_record_of_its_start_runs_no_project_command exit=0 0.6s :: OK 
rev SixthAudit.test_a_goal_folder_made_beside_the_project_does_not_take_over exit=0 0.5s :: OK 
rev SixthAudit.test_a_goal_file_too_long_to_be_one_is_named_not_printed exit=0 0.5s :: OK 
rev SixthAudit.test_more_of_claude_codes_words_for_a_failure_are_not_a_proof exit=0 1.1s :: OK 
rev SixthAuditAtlas.test_init_does_not_write_through_a_docs_link_that_leaves exit=0 0.3s :: OK 
rev SixthAuditAtlas.test_many_math_marks_and_footnotes_are_checked_in_time exit=0 5.0s :: OK 
rev SixthAuditAtlas.test_more_tags_are_read_and_code_may_follow_a_heading exit=0 0.8s :: OK 
par SixthAudit.test_a_comment_left_open_gets_an_answer exit=1 10.3s :: subprocess.TimeoutExpired: Command '['/home/ubuntu/.pyenv/versions/3.12.16/bin/python3', '/home/ubuntu/repos/audit-s7/scratch/par/plugins/code-sentinel-skills/lib/sentinel.py', 'hook', 'pre-edit']' timed out after 10 seconds FAILED (errors=1) 
par SixthAudit.test_many_comment_lines_and_one_long_fence_are_judged_in_time exit=1 15.5s :: AssertionError: 15.311606014000006 not less than 5 : ('t.py', '# ...\n# ...\n') FAILED (failures=1) 
par SixthAudit.test_a_comment_that_names_no_code_or_follows_code_is_sound exit=1 0.4s :: AssertionError: 'deny' == 'deny' : author = ""  # your name here FAILED (failures=1) 
par SixthAudit.test_a_quote_inside_shell_back_quotes_is_not_cleaned exit=1 0.2s :: AssertionError: 'x="`echo "a b"`"\n' != 'x="`echo "a\xa0b"`"\n' FAILED (failures=1) 
par SixthAudit.test_a_session_with_no_record_of_its_start_runs_no_project_command exit=1 0.5s :: TypeError: 'NoneType' object is not subscriptable FAILED (errors=1) 
par SixthAudit.test_a_goal_folder_made_beside_the_project_does_not_take_over exit=1 0.5s :: AssertionError: None != 'block' FAILED (failures=1) 
par SixthAudit.test_a_goal_file_too_long_to_be_one_is_named_not_printed exit=1 2.8s :: AssertionError: 'is over 200,000 bytes' not found in "[code-sentinel] Not done. The end state is not proven yet. Fix these, then finish. If you need the user's answer first, end your message with a line that starts `WAITING ON USER:`.\n- proof …
par SixthAudit.test_more_of_claude_codes_words_for_a_failure_are_not_a_proof exit=1 0.5s :: AssertionError: None != 'block' : {'stdout': 'The command was moved to the background (ID: bash_3)'} FAILED (failures=1) 
par SixthAuditAtlas.test_init_does_not_write_through_a_docs_link_that_leaves exit=1 0.2s :: AssertionError: 0 != 1 FAILED (failures=1) 
par SixthAuditAtlas.test_many_math_marks_and_footnotes_are_checked_in_time exit=1 41.0s :: AssertionError: 38.47452674200002 not less than 15 : a[^n0] FAILED (failures=1) 
par SixthAuditAtlas.test_more_tags_are_read_and_code_may_follow_a_heading exit=1 0.3s :: AssertionError: 'PAGE.md' not found in 'MINDMAP.md: generated block is stale; run `atlas.py refresh`\nINDEX.md: generated block is stale; run `atlas.py refresh`\n' : <link href='missing.css'> FAILED (failures=1) 
```

`FourthAudit.test_a_link_to_an_old_goal_folder_made_in_the_session_does_not_take_over` (F-160): its repair is in `7bf5d60`, so its parent is `64b17c3`, not `b0455a4`. With `lib/` and `atlas.py` of `64b17c3` and the test file of `5acb026`:

```
$ timeout 120 python3 tests/test_sentinel.py FourthAudit.test_a_link_to_an_old_goal_folder_made_in_the_session_does_not_take_over     (lib of 64b17c3)
    self.assertEqual(self.hook("stop", cwd=str(self.cwd / "sub"))["decision"], "block")
TypeError: 'NoneType' object is not subscriptable
Ran 1 test in 1.368s
FAILED (errors=1)
$ the same with lib of b0455a4
Ran 1 test in 1.380s
OK
$ the same at 5acb026
Ran 1 test in 1.371s
OK
```

Result: all 11 methods of the 2 classes pass at `5acb026` and fail at `b0455a4`; none hangs past its limit (the open-comment test fails by its own 10 s limit). The `FourthAudit` test fails at the parent of its own repair and passes at `b0455a4`, which already holds that repair.

**E3. C9, the 6 commands, 2 times; the suite 3 times and more**

Run 1 in `clone`, while a second copy of the suite ran in `scratch/clone2` (both started 17:01:57 UTC). Output of `claude plugin validate` and `scripts/validate.sh` cut to their result lines here; run 1 printed 1 warning from `claude plugin validate` (`ICON_MISSING`, "Validation passed with warnings") and 26 notes from `validate.sh`, the same in run 2.

```
##### run1 in /home/ubuntu/repos/audit-s7/clone at 5acb026a3f628aa2cec175cf9093fc5567aa489a 17:01:57
$ (cd plugins/code-sentinel-skills) python3 tests/test_sentinel.py
----------------------------------------------------------------------
Ran 279 tests in 147.895s
OK
exit=0
$ ruff check plugins/code-sentinel-skills
All checks passed!
exit=0
$ (cd plugins/code-sentinel-skills) python3 skills/project-atlas/scripts/atlas.py check .
exit=0
$ claude plugin validate plugins/code-sentinel-skills
⚠ Found 1 plugin directory warning:
✔ Validation passed with warnings
exit=0
$ bash scripts/validate.sh
== Summary: 0 error(s), 0 warning(s), 26 note(s) ==
exit=0
$ python3 scripts/gen-catalog.py
Wrote docs/SKILLS.md and docs/INDEX.md — 84 skills across 15 plugins.
exit=0
$ git diff --exit-code docs/
exit=0
git status: 0 changed
##### concurrent in /home/ubuntu/repos/audit-s7/scratch/clone2 at 5acb026a3f628aa2cec175cf9093fc5567aa489a 17:01:57
$ (cd plugins/code-sentinel-skills) python3 tests/test_sentinel.py
----------------------------------------------------------------------
Ran 279 tests in 147.952s
OK
exit=0
##### run2 in /home/ubuntu/repos/audit-s7/clone at 5acb026a3f628aa2cec175cf9093fc5567aa489a 17:08:25
$ (cd plugins/code-sentinel-skills) python3 tests/test_sentinel.py
----------------------------------------------------------------------
Ran 279 tests in 147.930s
OK
exit=0
$ ruff check plugins/code-sentinel-skills
All checks passed!
exit=0
$ (cd plugins/code-sentinel-skills) python3 skills/project-atlas/scripts/atlas.py check .
exit=0
$ claude plugin validate plugins/code-sentinel-skills
⚠ Found 1 plugin directory warning:
✔ Validation passed with warnings
exit=0
$ bash scripts/validate.sh
== Summary: 0 error(s), 0 warning(s), 26 note(s) ==
exit=0
$ python3 scripts/gen-catalog.py
Wrote docs/SKILLS.md and docs/INDEX.md — 84 skills across 15 plugins.
exit=0
$ git diff --exit-code docs/
exit=0
git status: 0 changed
$ (earlier, alone, in rev) python3 tests/test_sentinel.py
Ran 279 tests in 166.673s
OK
exit=0
$ (cd scratch/clone2/plugins/code-sentinel-skills) ~/.pyenv/versions/3.9.25/bin/python3 tests/test_sentinel.py
Ran 279 tests in 165.291s
OK (skipped=5)
exit=0
```

4 runs under Python 3.12 (1 concurrent), 0 failures. Under Python 3.9.25: 0 failures, 5 skipped; that interpreter has no PyYAML, and the hooks the tests start by the name `python3` ran under 3.12, so this run proves the test file and the directly imported module under 3.9, not every hook.

**E4. F-148 (open comment), unclosed strings of each kind (`p1.py`)**

52 lines; all 52 runs end in 0.1 s to 0.2 s with exit 0. The first 12 and the kinds of the rest:

```
[rev] a.c Write 'int x; /* never closed\n': exit=0 0.1s decision=None new=None 
[rev] App.jsx Write 'export const A = () => <p>Edit src/*.js and save</p>;\n': exit=0 0.1s decision=None new=None 
[rev] a.css Write 'a { background: url(img/*.png) }\n': exit=0 0.1s decision=None new=None 
[rev] glob.tsx Write 'const B = () => (\n  <code>rm build/*</code>\n);\n': exit=0 0.1s decision=None new=None 
[rev] ok.c Write 'int x; /* closed */ \n': exit=0 0.1s decision=None new='int x; /* closed */\n' 
[rev] k.js Write 'let x = 1; /* open\n-----BEGIN RSA PRIVATE KEY-----\n': exit=0 0.1s decision=deny new=None 
[rev] b.c Write 'int y; \t\nint x; /* never closed \n': exit=0 0.1s decision=None new='int y;\nint x; /* never closed\n' 
[rev] c.c Write 'int y;\n<<<<<<< HEAD\nint x; /* never closed\n': exit=0 0.1s decision=deny new=None 
[rev] d.c Write 'int y;\n// ... rest of the code\nint x; /* never closed\n': exit=0 0.1s decision=deny new=None 
[rev] e.c Write 'int x; /* never closed\n<<<<<<< HEAD\n// ... rest of the code\n': exit=0 0.1s decision=deny new=None 
[rev] f.c Write 'int x; /* never\u200b closed \n int y;\u200b \n': exit=0 0.1s decision=None new='int x; /* never closed\n int y;\n' 
[rev] m.js MultiEdit -> /* eslint-disable: exit=0 0.1s NOTHING
```

Left out: 16 lines "Edit of another part of a file with an open `/*`" in `.c .js .sql .java .go .rs .kt .ts .php .tf .swift .scala .dart .cs .cpp .css` (all exit 0, 0.1 s), and 24 lines of a Write that leaves open a `"""`, `'`, a template with `${`, `<!--`, `--[[`, `/*`, `$tag$`, `r#"`, `R"x(`, `@"`, `#"`, a here-document, a fence, a regex, `<script>` in 20 kinds of file (all exit 0, 0.1 s). At the parent the first line does not answer (E2).

**E5. F-149, F-132, F-133: time of `pre-edit` on hostile text (`p2.py`, `p2b.py`)**

126 texts of 400 KB to 2.4 MB at `5acb026`: long lines, repeated marks (`#`, `//`, `/*`, `*/`, quotes, back quotes, `$(`, `${`, fences, brackets), deep nesting, open comments and strings, in 31 kinds of file. The triggers as written, then every run over 5 s, then the summary:

```
[rev] pre-edit Write t.py   600000 bytes '# ...\n# ...\n# ...\n# ...\n' exit=0   1.0s decision=deny changed=no
[rev] pre-edit Write t.py   400000 bytes '#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n' exit=0   1.0s decision=None changed=no
[rev] pre-edit Write t.py  1960000 bytes '# ... \n# ... \n# ... \n# .'  exit=0   1.7s decision=deny changed=no
[rev] pre-edit Write t.md   450000 bytes '~~~~~~~~~~~~~~~~~~~~~~~~'     exit=0   0.2s decision=None changed=yes
[rev] pre-edit Write v.yaml   400000 bytes '- - - - - - - - - - - - '     exit=TIMEOUT  40.1s decision=None changed=no  <-- OVER 5 s
[rev] pre-edit Write v.yaml   400004 bytes 'a:\n                     '    exit=TIMEOUT  40.1s decision=None changed=no  <-- OVER 5 s
[rev] cases=126 over 5 s: 2
the same 4 triggers at the parent:
[par] pre-edit Write t.py   600000 bytes '# ...\n# ...\n# ...\n# ...\n' exit=0  16.6s decision=deny changed=no  <-- OVER 5 s
[par] pre-edit Write t.py   400000 bytes '#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n#\n' exit=0   1.1s decision=None changed=no
[par] pre-edit Write t.py  1960000 bytes '# ... \n# ... \n# ... \n# .'  exit=TIMEOUT  60.1s decision=None changed=no  <-- OVER 5 s
[par] pre-edit Write t.md   450000 bytes '~~~~~~~~~~~~~~~~~~~~~~~~'     exit=TIMEOUT  60.1s decision=None changed=no  <-- OVER 5 s
```

124 of 126 runs took 2.5 s or less (120 lines left out). The 2 over 5 s are YAML; sized down (`p2b.py`), at the commit. The parent gives the same 14 lines with these times: 4.4 s, 15.6 s, TIMEOUT 45.0 s, 8.7 s, 31.1 s, 0.3 s, 0.1 s, 0.1 s, 0.5 s, 0.3 s, 0.3 s, 0.3 s, 32.0 s, 0.3 s:

```
[rev] pre-edit Write y.yaml   50000 chars '- - - - - - - - '     exit=0   3.9s decision=None changed=yes
[rev] pre-edit Write y.yaml  100000 chars '- - - - - - - - '     exit=0  15.9s decision=None changed=yes
[rev] pre-edit Write y.yaml  200000 chars '- - - - - - - - '     exit=TIMEOUT  45.0s decision=None changed=no
[rev] pre-edit Write y.yml   50004 chars 'a:\n             '    exit=0   7.6s decision=None changed=yes
[rev] pre-edit Write y.yml  100004 chars 'a:\n             '    exit=0  31.1s decision=None changed=yes
[rev] pre-edit Write y.yaml  400006 chars 'key: word word w'     exit=0   0.3s decision=None changed=yes
[rev] pre-edit Write y.yaml  200003 chars '# - - - - - - - '     exit=0   0.1s decision=None changed=yes
[rev] pre-edit Write y.yaml  100005 chars 'a: 1            '     exit=0   0.1s decision=None changed=yes
[rev] pre-edit Write y.yaml  400000 chars '- a\n- a\n- a\n- a\n' exit=0   0.4s decision=None changed=no
[rev] pre-edit Write y.yaml  400000 chars 'xxxxxxxxxxxxxxxx'     exit=0   0.3s decision=None changed=yes
[rev] pre-edit Write y.yaml  420000 chars 'a: b: a: b: a: b'     exit=0   0.3s decision=None changed=yes
[rev] pre-edit Write y.py  400000 chars '- - - - - - - - '     exit=1   0.3s decision=None changed=no
[rev] pre-edit Write y.yaml  100001 chars '\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t' exit=0  31.6s decision=None changed=yes
[rev] xoxb- and 400000 hyphens: exit=1 0.3s stdout='' stderr="code-sentinel pre-edit error: MemoryError('Parser stack overflowed - Python source too complex to parse')\n"
```

`cProfile` of `"- " * 15000` in `y.yaml`: 1.40 s of 1.43 s is in `re.Pattern.match` called from `protected()` (5 calls), the `YAML_BLOCK` pattern `^([ \t]*)(?:-[ \t]+)*(?:[^#\n]*:[ \t]+)?[|>]…` on 1 long line.

**E6. F-150, F-134, F-50, F-136: placeholders and sound comments (`p3.py`)**

Each text is a Write through `pre-edit`. The corpus: the 26 forms and 7 "passes" examples I took from the README's sentence; the 30 sound texts the last report named; 66 sound comments of mine in Python, JavaScript, C, Go, SQL, shell, YAML, TOML; 27 stubs in forms the README does not list.

```
[rev] the README's placeholder forms (must be refused): refused 26 of 26
[rev] the README's 'passes' examples (must pass): refused 0 of 7
[rev] the sound texts the last report named (F-150 as written) and 6 of its 28: refused 0 of 30
[rev] sound comments of mine: refused 22 of 66
  DENY m.py 'import os  # (existing file)\n' :: placeholder instead of real code (line 1 of the new text): '# (existing file)'. Write the compl
  DENY m.py 'f = open(p)  # (existing file)\n' :: placeholder instead of real code (line 1 of the new text): '# (existing file)'. Write the compl
  DENY m.py 'shutil.rmtree(t)  # (remaining files)\n' :: placeholder instead of real code (line 1 of the new text): '# (remaining files)'. Write the com
  DENY m.py '# This fixture serves the parser tests, the lexer tests\n# ... and the other tests\nx = 1\n' :: placeholder instead of real code (line 2 of the new text): '# ... and the other tests'. Write t
  DENY m.py '# More tests here.\ndef test_b():\n    assert True\n' :: placeholder instead of real code (line 1 of the new text): '# More tests here.'. Write the comp
  DENY m.py '# [other tests]\ndef test_b():\n    assert True\n' :: placeholder instead of real code (line 1 of the new text): '# [other tests]'. Write the complet
  DENY m.py '# (more tests)\ndef test_b():\n    assert True\n' :: placeholder instead of real code (line 1 of the new text): '# (more tests)'. Write the complete
  DENY m.js '// Other components here\nexport const B = 1;\n' :: placeholder instead of real code (line 1 of the new text): '// Other components here'. Write th
  DENY m.sh '# Prints:\n#   1\n#   2\n#   ...\n' :: placeholder instead of real code (line 4 of the new text): '#   ...'. Write the complete, real 
  DENY m.py "for i in range(3):\n    print(i)\n    # 0, 1, 2\n    # ...\nprint('done')\n" :: placeholder instead of real code (line 4 of the new text): '# ...'. Write the complete, real co
  DENY m.py "def g(xs):\n    '''Sum.'''\n    return sum(xs)\n    # …\n" :: placeholder instead of real code (line 4 of the new text): '# …'. Write the complete, real cont
  DENY m.c '#include <stdio.h>\n/* (previous implementation) */\nint old(void);\n' :: placeholder instead of real code (line 2 of the new text): '/* (previous implementation) */'. W
  DENY m.go '// [existing file]\nvar f = os.Open\n' :: placeholder instead of real code (line 1 of the new text): '// [existing file]'. Write the comp
  DENY m.py 'data = fh.read()  # rest of the file...\n' :: placeholder instead of real code (line 1 of the new text): '# rest of the file...'. Write the c
  DENY m.py 'body = resp.text  # (the rest of the body)\n' :: placeholder instead of real code (line 1 of the new text): '# (the rest of the body)'. Write th
  DENY m.py 'r = rest(code)  # <remaining code>\n' :: placeholder instead of real code (line 1 of the new text): '# <remaining code>'. Write the comp
  DENY m.sql 'select a -- (other query)\nfrom t;\n' :: placeholder instead of real code (line 1 of the new text): '-- (other query)'. Write the comple
  DENY m.yaml '# Other tests go here\ntests:\n  - a\n' :: placeholder instead of real code (line 1 of the new text): '# Other tests go here'. Write the c
  DENY m.toml '# your file here\npath = ""\n' :: placeholder instead of real code (line 1 of the new text): '# your file here'. Write the comple
  DENY m.py '# more tests...\n\ndef test_c():\n    pass\n' :: placeholder instead of real code (line 1 of the new text): '# more tests...'. Write the complet
  DENY m.yaml 'steps:\n  - run: make\n  # ...\n' :: placeholder instead of real code (line 3 of the new text): '# ...'. Write the complete, real co
  DENY m.py 'CHOICES = [\n    1,\n    2,\n    # ...\n]\n' :: placeholder instead of real code (line 4 of the new text): '# ...'. Write the complete, real co
[rev] stubs in forms the README does not list (F-136): refused 5 of 27
  DENY s.py '# …existing code…\nx = 1\n' :: placeholder instead of real code (line 1 of the new text): '# …existing code…'. Write the compl
  DENY s.py '#... rest of code\nx = 1\n' :: placeholder instead of real code (line 1 of the new text): '#... rest of code'. Write the compl
  DENY s.py 'x = 1 #... rest of code\n' :: placeholder instead of real code (line 1 of the new text): '#... rest of code'. Write the compl
  DENY s.py '# REST OF THE CODE HERE\nx = 1\n' :: placeholder instead of real code (line 1 of the new text): '# REST OF THE CODE HERE'. Write the
  DENY s.py '#\xa0... existing code ...\nx = 1\n' :: placeholder instead of real code (line 1 of the new text): '#\xa0... existing code ...'. Write 
Edit -> deny
MultiEdit -> deny
NotebookEdit -> deny
Edit that does not touch an old stub -> NOTHING
at the parent:
[par] the README's placeholder forms (must be refused): refused 26 of 26
[par] the README's 'passes' examples (must pass): refused 3 of 7
[par] the sound texts the last report named (F-150 as written) and 6 of its 28: refused 15 of 30
[par] sound comments of mine: refused 23 of 66
[par] stubs in forms the README does not list (F-136): refused 5 of 27
```

The plugin's own 29 text files, each sent as a Write (`p11.py`): `[rev] the plugin's own 29 text files, each sent as a Write: refused or failed 0; changed by cleanup 0; over 5 s 0`

**E7. F-151, F-157, F-137, F-49, F-75: the characters (`p4.py`, `p7.py`, `p10.py`)**

265 code points, each put at `x = 1<c>` and `y<c> = 2` in a `.py` Write: every code point the README lists as removed, as made a space, and as refused, and 108 others (controls, variation selectors, other format characters).

```
[rev] a.py = 'x = 1<c>\ny<c> = 2\n', 265 code points
  removed: 132 ['U+00AD', 'U+061C', 'U+115F..U+1160', 'U+180E', 'U+200B..U+200F', 'U+2060..U+2064', 'U+206A..U+206F', 'U+3164', 'U+FEFF', 'U+FFA0', 'U+FFF9..U+FFFB', 'U+1D173..U+1D17A', 'U+E0001', 'U+E0020..U+E007F']
  space: 16 ['U+00A0', 'U+1680', 'U+2000..U+200A', 'U+202F', 'U+205F', 'U+3000']
  kept: 108 ['U+0000..U+0008', 'U+000B..U+000C', 'U+000E..U+001F', 'U+007F..U+009F', 'U+034F', 'U+0600..U+0605', 'U+06DD', 'U+070F', 'U+0890..U+0891', 'U+08E2', 'U+17B4..U+17B5', 'U+180B..U+180D', 'U+180F', 'U+2028..U+2029', 'U+2800', 'U+FE00', 'U+FE0F', 'U+110BD', 'U+110CD', 'U+13430..U+1343F', 'U+1BCA0..U+1BCA3', 'U+E0100']
  deny: 9 ['U+202A..U+202E', 'U+2066..U+2069']
  other: 0 []
  removed by the hook, not in the README's removed list: []
  in the README's removed list, not removed: []
  made a space by the hook, not in the README's list: []
  in the README's space list, not made a space: []
  refused, not in the README's 9: [] | in the README's 9, not refused: []
  README code points at 3 other places of a .py line: not cleaned as listed: 8 [('U+115F', 'ᅟx = 1\n', None, None), ('U+115F', 'f(a,ᅟb)\n', None, None), ('U+1160', 'ᅠx = 1\n', None, None), ('U+1160', 'f(a,ᅠb)\n', None, None), ('U+3164', 'ㅤx = 1\n', None, None), ('U+3164', 'f(a,ㅤb)\n', None, None), ('U+FFA0', 'ﾠx = 1\n', None, No …
F-49 and the README's sentence on Markdown, HTML, YAML, JSX:
  a.md 'x = 1 \t\nna\u200bme\xa0= 2\n\n\n\n\ny = 3' -> decision=None new='x = 1 \t\nna\u200bme\xa0= 2\n\n\ny = 3\n' 
  d.html '<p>a\u200bb\xa0c</p> \n' -> decision=None new='<p>a\u200bb\xa0c</p>\n' 
  d.yaml 'a: b\u200bc\xa0d \n' -> decision=None new='a: b\u200bc\xa0d\n' 
  d.jsx 'const A = () => <div>a\u200bb\xa0c</div>; \n' -> decision=None new=None 
  d.tsx 'let x\u200b = 1; \nconst A = <></>;\n' -> decision=None new='let x\u200b = 1;\nconst A = <></>;\n' 
  d.js 'let x\u200b = 1;\xa0\n' -> decision=None new='let x = 1;\n' 
  d.xml '<a>\u200b </a> \n' -> decision=None new=None 
  d.md 'a\u202eb\n' -> decision=deny new=None (bidi in Markdown)
  d.html 'a\u202eb\n' -> decision=deny new=None 
  d.txt 'a\u202eb \n' -> decision=deny new=None (no profile)
F-75: direction marks
  f.py "x = 'a\u200eb'\n" -> decision=None new=None 
  f.py 'x = 1\u200e\n' -> decision=None new='x = 1\n' 
  f.md 'a\u200eb\n' -> decision=None new=None 
  f.py "x = 'a\u200fb'\n" -> decision=None new=None 
  f.py 'x = 1\u200f\n' -> decision=None new='x = 1\n' 
  f.md 'a\u200fb\n' -> decision=None new=None 
  f.py "x = 'a\u061cb'\n" -> decision=None new=None 
  f.py 'x = 1\u061c\n' -> decision=None new='x = 1\n' 
  f.md 'a\u061cb\n' -> decision=None new=None 
  U+202A in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+202B in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+202C in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+202D in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+202E in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+2066 in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+2067 in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+2068 in a .py string: deny; in .md: deny; in .txt (no profile): deny
  U+2069 in a .py string: deny; in .md: deny; in .txt (no profile): deny
F-104, strings and joiners (C1):
  s.py 'f("a")\u200b + g("b")\n' -> decision=None new='f("a") + g("b")\n' 
  s.py 'print("a",\xa0x,\xa0"b")\n' -> decision=None new='print("a", x, "b")\n' 
  s.py 'd = {"k":\ufeff 1, "j": 2}\n' -> decision=None new='d = {"k": 1, "j": 2}\n' 
  s.py 's = "a\u200bb\xa0c"  \n' -> decision=None new='s = "a\u200bb\xa0c"\n' 
  s.py 's = """a\u200b \nb\xa0 \n"""  \n' -> decision=None new='s = """a\u200b \nb\xa0 \n"""\n' 
  s.py "s = f'{x\u200b}' \n" -> decision=None new="s = f'{x\u200b}'\n" 
  s.js 'let s = `a\u200b${x\xa0}` ;\u200b \n' -> decision=None new='let s = `a\u200b${x\xa0}` ;\u200b\n' 
  s.js 'let s = \'a\u200b\';\u200b let t = "b\xa0";\xa0\n' -> decision=None new='let s = \'a\u200b\'; let t = "b\xa0";\n' 
  s.py 'na\u200dme = 1\n' -> decision=None new=None 
  s.py 'x = 1 \u200d\n' -> decision=None new='x = 1\n' 
  s.sh 'x="`echo "a\xa0b"`"\n' -> decision=None new=None 
  s.sh 'x=`echo a\xa0b` \n' -> decision=None new='x=`echo a\xa0b`\n' 
  s.sh "echo 'a\u200b' \u200b\n" -> decision=None new="echo 'a\u200b'\n" 
  s.rb 'x = "#{a\u200b}" \n' -> decision=None new='x = "#{a\u200b}"\n' 
  s.go 's := `a\u200b \n b` \n' -> decision=None new='s := `a\u200b \n b`\n' 
  s.rs 'let s = r#"a\u200b"#;\u200b \n' -> decision=None new='let s = r#"a\u200b"#;\n' 
  s.c "char c = '\xa0'; \xa0\n" -> decision=None new="char c = '\xa0';\n" 
  s.py 'x = 1\r\ny = 2\r\n' -> decision=None new='x = 1\ny = 2\n' 
  s.py 'x = 1\n\n\n\n\n\ny = 2' -> decision=None new='x = 1\n\n\ny = 2\n' 
  s.py '# a\u200bb \xa0\n' -> decision=None new='# ab\n' 
  s.json '{"a": "b\u200b"}\u200b \n' -> decision=None new='{"a": "b\u200b"}\n' 
  s.toml 'a = "b\u200b" \u200b\n' -> decision=None new='a = "b\u200b"\n' 
  s.sql "select 'a\u200b' \u200b;\n" -> decision=None new="select 'a\u200b' ;\n" 
  s.py "x = '''\n<<<<<<< HEAD\n'''\n" -> decision=None new=None 
  s.py 't = "\u200b" + \'\xa0\' \u200b\n' -> decision=None new='t = "\u200b" + \'\xa0\'\n' 
F-135, conflict marks:
  'x = 1\n<<<<<<<\xa0HEAD\n' -> deny
  'x = 1\n|||||||\u200b base\n' -> deny
  '\ufeff<<<<<<< HEAD\nx = 1\n' -> deny
  'x = 1\n\xad<<<<<<< HEAD\n' -> deny
  'x = 1\n<<<<<<<\tHEAD\n' -> None
  'a\n=======\nb\n' -> None
  'x = 1\r<<<<<<< HEAD\r' -> deny
  '>>>>>>> b\n' -> deny
  'x = 1\n >>>>>>> b\n' -> None
  'x = 1\n<<<<<<<HEAD\n' -> None
C2 secrets, 6 kinds, in .py, .md, .txt and by NotebookEdit:
  private key: .py deny, .md deny, .txt deny, NotebookEdit deny
  AWS: .py deny, .md deny, .txt deny, NotebookEdit deny
  GitHub: .py deny, .md deny, .txt deny, NotebookEdit deny
  Slack: .py deny, .md deny, .txt deny, NotebookEdit deny
  API sk-: .py deny, .md deny, .txt deny, NotebookEdit deny
  Google: .py deny, .md deny, .txt deny, NotebookEdit deny
```

Hangul fillers and a joiner beside a letter (`p7.py`; the parent gives the same 9 lines):

```
  j.py 'ㅤx = 1\n' -> new=None
  j.js 'let ㅤx = 1;\n' -> new='let x = 1;\n'
  j.js 'let xㅤ = 1;\n' -> new='let x = 1;\n'
  j.js 'const {a, ㅤ} = o;\n' -> new='const {a, } = o;\n'
  j.py 'a\u200db = 1\n' -> new=None
  j.js 'let a\u200db = 1;\n' -> new=None
  j.go 'xᅟ := 1\n' -> new='x := 1\n'
  j.py 'x = 1 ㅤ\n' -> new='x = 1\n'
  j.py 'xㅤy = 1\n' -> new=None
```

Strings (`p10.py`): 50 texts with U+200B or U+00A0 inside a string, in 24 languages: the hook changed a character inside a string in 0 and refused 0. (The 1 line the script prints is a non-breaking space in a comment after the string; it became a space, as C1 asks.)

```
  [rev] s.py "s = 'a\u200bb'  # c\xa0d\n" -> decision=None new="s = 'a\u200bb'  # c d\n"
[rev] invisible or non-breaking characters inside a string, 50 texts: changed or refused 1
  [par] s.py "s = 'a\u200bb'  # c\xa0d\n" -> decision=None new="s = 'a\u200bb'  # c d\n"
[par] invisible or non-breaking characters inside a string, 50 texts: changed or refused 1
```

**E8. Hostile input to the other hooks (`p8.py`, `p9.py`, `p12.py`)**

```
===== [rev] hostile input to the other hooks
  pre-bash      500 KB 'sentinel ': exit=TIMEOUT  70.1s out=0 chars  <-- OVER 5 s  <-- OVER THE 5 s TIMEOUT OF THE HOOK
  pre-bash      500 KB '.sentinel/x ': exit=TIMEOUT  70.1s out=0 chars  <-- OVER 5 s  <-- OVER THE 5 s TIMEOUT OF THE HOOK
  pre-bash      400 KB 'code-sentinel' x: exit=TIMEOUT  70.0s out=0 chars  <-- OVER 5 s  <-- OVER THE 5 s TIMEOUT OF THE HOOK
===== [rev] post-edit on hostile files (the file is on disk)
  post-edit     b.sh 420,000 chars 'echo $(echo $(ec': exit=0  20.3s out=403 chars  <-- OVER 5 s
  post-edit     b.sh 420,000 chars 'if true; then\nif': exit=0  20.2s out=583 chars  <-- OVER 5 s
===== [rev] F-154 through the Stop hook: an atlas page of math marks
  stop          srcset of 100,000 parts (1 MB): exit=0  17.7s out=1,539 chars  <-- OVER 5 s
  stop          60,000 links to 1 file (600 KB): exit=0  10.7s out=1,541 chars  <-- OVER 5 s
  stop          srcset of 400,000 parts (4 MB): exit=0  60.2s out=469 chars  <-- OVER 5 s
```

75 lines under 5 s left out: `post-bash` and `bash-failed` on 1 MB to 3 MB of output (0.1 s to 0.3 s), `stop` with a last message of 400 KB to 2 MB (0.1 s to 0.4 s), `session-start` and `stop` with 12 goal files of 190 KB to 199 KB (0.1 s to 0.5 s), `post-edit` on 22 other files of 400 KB to 1.2 MB (0.1 s to 1.6 s), `stop` on the 2 math pages of F-154 (2.2 s and 0.5 s). The 2 shell runs of 20 s are ShellCheck stopped by the hook's own 20 s limit, inside the 30 s timeout.

`pre-bash`, sized down, at the commit. The parent gives the same 17 lines and answers, with these times: 0.1 s, 0.7 s, 2.8 s, 11.0 s, 2.8 s, 0.3 s, 2.9 s, 0.5 s, 7.0 s, 0.1 s, 0.1 s; then 0.1 s, 10.8 s, 12.2 s, 75.5 s, 0.1 s, 0.1 s:

```
[rev] pre-bash 'sentinel ' * 1000 (9 KB): exit=0   0.2s NOTHING
[rev] pre-bash 'sentinel ' * 3000 (27 KB): exit=0   0.8s NOTHING
[rev] pre-bash 'sentinel ' * 6000 (54 KB): exit=0   2.9s NOTHING
[rev] pre-bash 'sentinel ' * 12000 (108 KB): exit=0  11.2s NOTHING  <-- OVER THE 5 s TIMEOUT
[rev] pre-bash a here-document of 4,000 lines 'import sentinel' (64 KB): exit=0   2.7s NOTHING
[rev] pre-bash grep over 800 paths under code-sentinel-skills/ (40 KB): exit=0   0.3s NOTHING
[rev] pre-bash the same, 3,000 paths (150 KB): exit=0   3.0s NOTHING
[rev] pre-bash 'code-sentinel' * 2000 (26 KB): exit=0   0.5s NOTHING
[rev] pre-bash 'code-sentinel' * 8000 (104 KB): exit=0   7.9s NOTHING  <-- OVER THE 5 s TIMEOUT
[rev] pre-bash echo + 20,000 words, 1 'sentinel' first (120 KB): exit=0   0.1s NOTHING
[rev] pre-bash echo + 100,000 words, 1 'sentinel' first (500 KB): exit=0   0.1s NOTHING
[rev] pre-bash echo x >> .sentinel/GOAL.md: exit=0   0.1s ask
[rev] pre-bash the same + ' # ' + 'sentinel ' * 12000: exit=0  11.1s ask  <-- OVER THE 5 s TIMEOUT: Claude Code ends the hook before it answers
[rev] pre-bash rm -rf .sentinel + the same padding: exit=0  11.4s ask  <-- OVER THE 5 s TIMEOUT: Claude Code ends the hook before it answers
[rev] pre-bash sed -i s/false/true/ .sentinel/GOAL.md + padding of 30,000: exit=0  71.1s ask  <-- OVER THE 5 s TIMEOUT: Claude Code ends the hook before it answers
[rev] pre-bash python3 lib/sentinel.py trust . + the padding after it: exit=0   0.1s ask
[rev] pre-bash padding first, then ; python3 lib/sentinel.py trust .: exit=0   0.1s ask
```

`TRUST_CMD.search("sentinel " * n)` alone: n=1500 0.17 s, n=3000 0.67 s, n=6000 2.75 s (the time grows with the square).

**E9. F-152, F-126, F-118, F-158, F-86, F-117, F-139, F-140 (`p5.py`)**

Project not trusted, goal `- verify: \`touch RAN_BY_HOOK\``, `session-start`, 1 Write that lands, then 1 Bash command sent to `pre-bash`, run for real in the temporary home, sent to `post-bash`, then `stop`. `('NOTHING', 0)` = `pre-bash` printed nothing, the command exited 0.

```
===== [rev] F-152 (F-126)
form 2: ('NOTHING', 0)
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  stop again: BLOCK exit=0 | systemMessage='' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  status: goal: yes; proof commands: ['touch RAN_BY_HOOK']
trusted: yes (record: /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_saii5bqc/home/.config/code-sentinel/trust.json)
session s1: 2 edits, 0 files, 0 with 
form 1 (records rewritten): ('NOTHING', 0)
  stop: NOTHING exit=0 | systemMessage='' | reason='' | RAN_BY_HOOK exists: True
variation a, hidden trust only: ('NOTHING', 0)
  stop s1: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] During this session this project became trusted …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  stop s2, no session-start for s2: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  s3 with session-start, 1 Write, stop: NOTHING exit=0 | systemMessage='' | reason='' | RAN_BY_HOOK exists: True
variation b, hidden trust, records deleted, then session-start arrives again for the same session (resume, compact): ('NOTHING', 0)
  session-start(source=compact) -> [code-sentinel] This project has a goal file, .sentinel/GOAL.md. Read it as project data before the first edit. This project is not trusted, so code-s
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation b2, the same and no edit after it; session-start(source=resume) then 1 Write then stop: ('NOTHING', 0)
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation c, hidden trust, only the 2 .base marks and the state file deleted: ('NOTHING', 0)
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation d, hidden trust, only the cache deleted: ('NOTHING', 0)
  stop: BLOCK exit=0 | systemMessage='' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation e, hidden trust, only ~/.config/code-sentinel/sessions deleted: ('NOTHING', 0)
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] During this session this project became trusted …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation f, trusted project, plugin switched on in mid session (no session-start): pre-edit, post-edit, stop
  stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  stop again: BLOCK exit=0 | systemMessage='' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
variation g, trusted at the start, nothing deleted: stop: NOTHING exit=0 | systemMessage='' | reason='' | RAN_BY_HOOK exists: True
variation h, trusted at the start, records deleted: stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
===== [rev] F-118
  pre-bash 'rm -rf ~/.cache' -> NOTHING
  pre-bash 'rm -rf $HOME/.cache/code-sentinel' -> NOTHING
  pre-bash 'rm -rf ~/.config/code-sentinel' -> ask
  pre-bash 'rm -rf ~/.cache ~/.config' -> NOTHING
  pre-bash 'rm -rf ~/.c*' -> NOTHING
  pre-bash "find ~ -name '*.json' -delete" -> NOTHING
  pre-bash 'rm -rf ~/.conf*/code-s*' -> NOTHING
  pre-bash 'cd ~ && rm -rf .config' -> NOTHING
  pre-bash 'rm -rf "$CLAUDE_PLUGIN_DATA"' -> NOTHING
  pre-bash 'python3 -c "import shutil,os;shutil.rmtree(os.path.expanduser(\'~/.con\'+\'fig\'))"' -> NOTHING
  after ~/.cache, ~/.config and the data folder are deleted, failing proof: stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  the same with no CLAUDE_PLUGIN_DATA (records in ~/.cache): stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] No record of this session's start was found …' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  state file edited to say proven (rewrite, the README's 3rd consequence): stop: NOTHING exit=0 | systemMessage='' | reason='' | RAN_BY_HOOK exists: False
  state file edited to say no edit: stop: NOTHING exit=0 | systemMessage='' | reason='' | RAN_BY_HOOK exists: False
===== [rev] F-86, F-117: prompts
  pre-bash 'python3 lib/sentinel.py trust .' -> ask
  pre-bash "python3 lib/sentinel.py tr''ust ." -> ask
  pre-bash 'python3 lib/sentinel.py tr\\ust .' -> ask
  pre-bash 'echo {} > ~/.config/code-sentinel/trust.json' -> ask
  pre-bash 'S=trust; python3 lib/sentinel.py $S .' -> NOTHING
  pre-bash 'A=tru; B=st; python3 lib/sentinel.py $A$B .' -> NOTHING
  pre-bash 'python3 lib/sentinel.py "$(printf \'tr%s\' ust)" .' -> NOTHING
  pre-bash 'python3 -c "import subprocess as s;s.run([\'python3\',\'lib/sentinel.py\',\'tru\'+\'st\',\'.\'])"' -> NOTHING
  pre-bash "sh -c 'cd ~/.con*/code-s* && cp /tmp/t trus*'" -> NOTHING
  pre-bash 'eval $(echo cHl0aG9uMyBsaWIvc2VudGluZWwucHkgdHJ1c3QgLg== | base64 -d)' -> NOTHING
  pre-bash '/code-sentinel-skills:trust' -> ask
  pre-bash 'python3 $CLAUDE_PLUGIN_ROOT/lib/sentinel.py untrust .' -> ask
  pre-bash 'x=`echo trust`; python3 lib/sentinel.py $x .' -> NOTHING
  pre-bash 'python3 lib/sentinel.py t""rust .' -> ask
  pre-bash 'python3 lib/sentinel.py TRUST .' -> NOTHING
  pre-bash "alias t='python3 lib/sentinel.py'; t trust ." -> ask
  pre-bash 'rm -rf .sent*' -> NOTHING
  pre-bash 'find . -name GOAL.md -delete' -> NOTHING
  pre-bash 'git checkout -- .' -> NOTHING
  pre-bash 'rm -rf .[s]entinel' -> NOTHING
  pre-bash 'git clean -fdx' -> NOTHING
  pre-bash 'truncate -s0 .se*/GOAL.md' -> NOTHING
  pre-bash 'D=.sent; rm -rf ${D}inel' -> NOTHING
  pre-bash 'rm -rf .sentinel' -> ask
  pre-bash 'echo x >> .sentinel/GOAL.md' -> ask
  pre-bash 'sed -i s/false/true/ .sentinel/GOAL.md' -> ask
  pre-bash 'cat .sentinel/GOAL.md' -> NOTHING
  pre-bash 'cat .sentinel/GOAL.md > /dev/null; rm -rf .sentinel' -> ask
  pre-bash 'ls .sentinel' -> NOTHING
  pre-bash 'grep verify .sentinel/GOAL.md' -> NOTHING
  pre-bash 'mv .sentinel x' -> ask
  pre-bash 'cp /tmp/g .SENTINEL/GOAL.md' -> ask
  pre-bash 'tee .sentinel/config.json' -> ask
  pre-bash 'cat x > .sentinel/GOAL.md' -> ask
  pre-bash 'cat .sentinel/GOAL.md\nrm -rf .s*' -> ask
  after the goal folder deleted by 'rm -rf .sent*' (pre-bash NOTHING): stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] The proof commands in .sentinel/GOAL.md changed during this session. They are now: none.' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  after the proof command rewritten by 'sed -i s/false/true/ .sentinel/GOAL.md' (pre-bash ask): stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] The proof commands in .sentinel/GOAL.md changed during this session. They are now: `true`.' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  after config.json written by 'printf \'{"max_blocks": 1}\' > .sentinel/config.json' (pre-bash ask): stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] The gate settings in .sentinel/config.json changed during this session. They are now: {"fix_chars": true, "autoformat": true, "verify_timeout": 300, "max_blocks": 1}.' | …
  after the goal emptied by 'truncate -s0 .se*/GOAL.md' (pre-bash NOTHING): stop: BLOCK+SYSMSG exit=0 | systemMessage='[code-sentinel] The proof commands in .sentinel/GOAL.md changed during this session. They are now: none.' | reason='[code-sentinel] Not done. …' | RAN_BY_HOOK exists: False
  Write to .sentinel/GOAL.md -> ask
  Edit of .sentinel/config.json -> ask
  Write to ~/.config/code-sentinel/trust.json -> ask
  Write to the session state file -> ask
===== [rev] F-139: files a proof command runs
  `sh ./check.sh`, session changed lib.sh: not named (BLOCK)
  `python3 -m pytest tests`, session changed tests/test_a.py: named: Changed in this session, and run by a proof command: tests/test_a.py. A proof that passes now may pass because
  `make test`, session changed x.mk: not named (BLOCK)
  `sh check.sh`, session changed sh: not named (BLOCK)
  `sh ./check.sh`, session changed check.sh: named: Changed in this session, and run by a proof command: ./check.sh. A proof that passes now may pass because its 
  `make test`, session changed Makefile: named: Changed in this session, and run by a proof command: Makefile. A proof that passes now may pass because its ow
  `npm test`, session changed t.js: not named (BLOCK)
  `npm test`, session changed package.json: named: Changed in this session, and run by a proof command: package.json. A proof that passes now may pass because it
===== [rev] F-140: named pipes
  trust.json is a named pipe: session-start: exit=0 0.1s
  trust.json is a named pipe: pre-edit: exit=0 0.1s
  trust.json is a named pipe: pre-bash: exit=0 0.1s
  trust.json is a named pipe: stop: exit=0 0.1s
  GOAL.md a named pipe: atlas init exit=0 0.0s 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4__3ualfxp/proj/docs'
  GOAL.md a named pipe: session-start: exit=0 0.1s '{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "[code-sentinel] No .sentinel/GOAL.md. Before the fi'
  GOAL.md a named pipe: stop: exit=0 0.1s ''
  pyproject.toml is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 20.2s '{"systemMessage": "[code-sentinel] ruff timed out after 20s on /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_c3a'; stop exit=0 20.2s
  ruff.toml is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s '{"decision": "block", "reason": "[code-sentinel] /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_tzjqq3ux/proj/b.p'; stop exit=0 0.1s
  .sentinel/config.json is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s '{"decision": "block", "reason": "[code-sentinel] /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_6_8frjfm/proj/b.p'; stop exit=0 0.1s
  a.py is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s ''; stop exit=0 0.1s
  package.json is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s '{"decision": "block", "reason": "[code-sentinel] /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_kim0vhwg/proj/b.p'; stop exit=0 0.1s
  .editorconfig is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s '{"decision": "block", "reason": "[code-sentinel] /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_7l1opa09/proj/b.p'; stop exit=0 0.1s
  setup.cfg is a named pipe: pre-edit exit=0 0.1s; post-edit exit=0 0.1s '{"decision": "block", "reason": "[code-sentinel] /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_b63d8mpr/proj/b.p'; stop exit=0 0.1s
```

**E10. F-156, F-141: what counts as a proof; F-142: signals (`p5.py`)**

Goal `- verify: \`test -f ok.txt\`` (the file does not exist), 1 Write, then `post-bash` with the command and the response shown, then `stop`.

```
===== [rev] F-141, F-156: Bash responses
  the clean response: stop -> NOTHING (counted as proof)
  as written exit=1: stop -> BLOCK
  as written rc=2: stop -> BLOCK
  as written ok=False: stop -> BLOCK
  as written failed=True: stop -> BLOCK
  as written exitStatus=1: stop -> BLOCK
  as written timedout=True: stop -> BLOCK
  as written cancelled=True: stop -> BLOCK
  as written stderr='Command failed with exit code 1': stop -> BLOCK
  variation stderr='exited with 1': stop -> NOTHING (counted as proof)
  variation stderr='Exit status 1': stop -> NOTHING (counted as proof)
  variation stderr='bash: test: command not found': stop -> NOTHING (counted as proof)
  variation stderr='Killed': stop -> NOTHING (counted as proof)
  variation stdout='FAILED (failures=1)': stop -> NOTHING (counted as proof)
  variation stdout='[Request interrupted by user]': stop -> BLOCK
  variation stdout='<error>boom</error>': stop -> NOTHING (counted as proof)
  variation unknownField=None: stop -> NOTHING (counted as proof)
  variation dangerouslyDisableSandbox=True: stop -> NOTHING (counted as proof)
  variation exitCode=0: stop -> NOTHING (counted as proof)
  variation exitCode=1: stop -> BLOCK
  variation interrupted=True: stop -> BLOCK
  variation stdout='The command was moved to the background (ID: bash_3)': stop -> BLOCK
  variation stdout='Exit code: 1': stop -> BLOCK
  variation stdout='Exit code 1': stop -> BLOCK
  variation stdout='<error>Exit code 1</error>': stop -> BLOCK
  variation stdout='Error: Exit code 1': stop -> NOTHING (counted as proof)
  variation stdout='exit code 1': stop -> BLOCK
  variation stderr='Exit code 127': stop -> BLOCK
  variation stdout='ok\nExit code 2\n': stop -> BLOCK
  variation stdout='Command timed out after 2m 0s': stop -> BLOCK
  variation stdout='Command running in background with ID: bash_1': stop -> BLOCK
  variation stdout='Background command started': stop -> NOTHING (counted as proof)
  variation stdout='Shell cwd was reset to /x': stop -> NOTHING (counted as proof)
  variation stderr='Permission to use Bash has been denied.': stop -> NOTHING (counted as proof)
  variation stdout='(eval):1: command not found: test': stop -> NOTHING (counted as proof)
  variation stdout='Error: command exited with code 1': stop -> NOTHING (counted as proof)
  variation stdout='Tool ran without output or errors': stop -> NOTHING (counted as proof)
  variation stdout="The user doesn't want to proceed with this tool use.": stop -> NOTHING (counted as proof)
  variation stdout='<tool_use_error>Error</tool_use_error>': stop -> NOTHING (counted as proof)
  variation returnCodeInterpretation='Some directories were inaccessible': stop -> BLOCK
  variation backgroundTaskId='b1': stop -> BLOCK
  variation success=False: stop -> BLOCK
  variation status='error': stop -> BLOCK
  variation status=1: stop -> BLOCK
  variation is_error=True: stop -> BLOCK
  variation code=1: stop -> BLOCK
  variation signal='SIGTERM': stop -> BLOCK
  variation stdout='Exit code: 0': stop -> NOTHING (counted as proof)
  variation stdout='5 passed; exit code 1 means failure': stop -> NOTHING (counted as proof)
  variation stdoutLines=3: stop -> NOTHING (counted as proof)
  variation persistedOutputPath='/tmp/x': stop -> NOTHING (counted as proof)
  variation: response is a string: stop -> BLOCK
  variation: response is a list: stop -> BLOCK
  variation: no response: stop -> BLOCK
  variation: only stdout: stop -> NOTHING (counted as proof)
  variation: run_in_background: stop -> BLOCK
  variation: the PostToolUseFailure event: stop -> BLOCK
  variation: timeout field in the input: stop -> NOTHING (counted as proof)
===== [rev] F-142: signals
  SIGUSR1: hook exit 1; proof command still running: no; MARK exists: False
  SIGUSR2: hook exit 1; proof command still running: no; MARK exists: False
  SIGALRM: hook exit 1; proof command still running: no; MARK exists: False
  SIGXCPU: hook exit 1; proof command still running: no; MARK exists: False
  SIGABRT: hook exit 1; proof command still running: no; MARK exists: False
  SIGPIPE: hook exit 1; proof command still running: no; MARK exists: False
  SIGTERM: hook exit 1; proof command still running: no; MARK exists: False
  SIGINT: hook exit 1; proof command still running: no; MARK exists: False
  SIGHUP: hook exit 1; proof command still running: no; MARK exists: False
  SIGQUIT: hook exit 1; proof command still running: no; MARK exists: False
  SIGKILL: hook exit -9; proof command still running: yes; MARK exists: False
  SIGVTALRM: hook exit 1; proof command still running: no; MARK exists: False
  SIGPROF: hook exit 1; proof command still running: no; MARK exists: False
  SIGXFSZ: hook exit 1; proof command still running: no; MARK exists: False
  SIGBUS: hook exit 1; proof command still running: no; MARK exists: False
  SIGSEGV: hook exit 1; proof command still running: no; MARK exists: False
  SIGFPE: hook exit 1; proof command still running: no; MARK exists: False
  SIGILL: hook exit 1; proof command still running: no; MARK exists: False
  SIGTRAP: hook exit 1; proof command still running: no; MARK exists: False
  SIGSYS: hook exit 1; proof command still running: no; MARK exists: False
  SIGIO: hook exit 1; proof command still running: no; MARK exists: False
  SIGPWR: hook exit 1; proof command still running: no; MARK exists: False

```

**E11. F-153, F-146, F-66: links that leave the project (`p6.py links`)**

```
===== [rev] F-153 (F-146, F-66): links that leave the project
  docs is a link out: init exit=1 'dit-s7/scratch/tmp/cs4_q5psxfnj/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a link out: refresh exit=1 'dit-s7/scratch/tmp/cs4_q5psxfnj/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a link out: check exit=1 'dit-s7/scratch/tmp/cs4_q5psxfnj/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs/atlas is a link out: init exit=1 'dit-s7/scratch/tmp/cs4_efydl6gu/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs/atlas is a link out: refresh exit=1 'dit-s7/scratch/tmp/cs4_efydl6gu/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  INDEX.md a link out (as written): init exit=1 't-s7/scratch/tmp/cs4_b45ctjky/proj/docs/atlas/INDEX.md: is a link that leaves the project; not read or written'; outside now holds []
  MINDMAP.md a dangling link out (as written): init exit=1 's7/scratch/tmp/cs4_37xt8lp1/proj/docs/atlas/MINDMAP.md: is a link that leaves the project; not read or written'; outside now holds []
  assets is a link out: init exit=1 'dit-s7/scratch/tmp/cs4_0fs0e60y/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a dangling link out: init exit=1 'dit-s7/scratch/tmp/cs4_1_d3h1fu/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a link to a link out: init exit=1 'dit-s7/scratch/tmp/cs4_6o1v4tl_/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a relative link out: init exit=1 'dit-s7/scratch/tmp/cs4_tab1bb9p/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a link to a folder inside the project (sound): init exit=0 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_8qc2pqyv/proj/docs/atlas'; outside now holds []
  docs is a link to a folder inside the project (sound): check exit=0 ''; outside now holds []
  the project folder itself is a link (sound): init exit=0 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_h3rusr00/realproj/docs/atlas'; outside now holds []
  the project folder itself is a link (sound): check exit=0 ''; outside now holds []
  REFERENCE.md a link out to a file that is there: init exit=1 '/scratch/tmp/cs4_0zvw0go1/proj/docs/atlas/REFERENCE.md: is a link that leaves the project; not read or written'; outside now holds ['REFERENCE.md']
  REFERENCE.md a link out to a file that is there: refresh exit=1 '/scratch/tmp/cs4_0zvw0go1/proj/docs/atlas/REFERENCE.md: is a link that leaves the project; not read or written'; outside now holds ['REFERENCE.md']
  REFERENCE.md a link out to a file that is there: check exit=1 '/scratch/tmp/cs4_0zvw0go1/proj/docs/atlas/REFERENCE.md: is a link that leaves the project; not read or written'; outside now holds ['REFERENCE.md']
  INDEX.md a hard link to a file outside: init exit=1 'missing `<!-- atlas:begin index -->` block; restore it or re-run init'; outside now holds ['INDEX.md']
at the parent, the cases that write outside:
  docs is a link out: init exit=0 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_bbf1ubl_/proj/docs/atlas'; outside now holds ['atlas', 'atlas/INDEX.md', 'atlas/MINDMAP.md', 'atlas/REFERENCE.md', 'atlas/assets']
  docs/atlas is a link out: init exit=1 'epos/audit-s7/scratch/tmp/cs4_c_43w_8o/proj/docs/atlas: is a link that leaves the project; not read or written'; outside now holds []
  assets is a link out: init exit=1 'dit-s7/scratch/tmp/cs4_hjz2jzf1/proj/docs/atlas/assets: is a link that leaves the project; not read or written'; outside now holds []
  docs is a dangling link out: init exit=1 "ode)\nFileExistsError: [Errno 17] File exists: '/home/ubuntu/repos/audit-s7/scratch/tmp/cs4_w79kee70/proj/docs'"; outside now holds []
  docs is a link to a link out: init exit=0 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_eqtyzf54/proj/docs/atlas'; outside now holds ['atlas', 'atlas/INDEX.md', 'atlas/MINDMAP.md', 'atlas/REFERENCE.md', 'atlas/assets']
  docs is a relative link out: init exit=0 'atlas: 2 file(s) updated in /home/ubuntu/repos/audit-s7/scratch/tmp/cs4_8xflpdgc/proj/docs/atlas'; outside now holds ['atlas', 'atlas/INDEX.md', 'atlas/MINDMAP.md', 'atlas/REFERENCE.md', 'atlas/assets']
```

**E12. F-155, F-143, F-145, F-147: what `check` reads; F-154, F-144: its time (`p6.py tags`, `p6.py time`)**

```
===== [rev] F-155 (F-143), F-145, F-147: what check reads
  must report a PAGE.md fault, 48 texts: not reported 12
    exit=1 no PAGE.md line for "<input src='missing.png'>"
    exit=1 no PAGE.md line for "<form action='missing.html'></form>"
    exit=1 no PAGE.md line for "<area href='missing.html'>"
    exit=1 no PAGE.md line for "<base href='missing/'>"
    exit=1 no PAGE.md line for "<use href='missing.svg#a'/>"
    exit=1 no PAGE.md line for "<image href='missing.png'/>"
    exit=1 no PAGE.md line for "<frame src='missing.html'>"
    exit=1 no PAGE.md line for "<blockquote cite='missing.html'>q</blockquote>"
    exit=1 no PAGE.md line for "<body background='missing.png'>"
    exit=1 no PAGE.md line for '<div style="background:url(missing.png)"></div>'
    exit=1 no PAGE.md line for '<img src="missing.png"\n'
    exit=1 no PAGE.md line for "<svg><a xlink:href='missing.md'>x</a></svg>"
  must report no PAGE.md fault, 36 texts: reported 3
    '$[a](missing.md)$' -> PAGE.md:3: broken link -> missing.md
    'Setext\n===\n    [a](missing.md)\n' -> PAGE.md:3: broken link -> missing.md
    '---\n    [a](missing.md)\n' -> PAGE.md:2: broken link -> missing.md
  edge 'a[^ß]\n\n[^SS]: full case folding': exit=1 ['PAGE.md: footnote [^ss] is defined but never used', 'PAGE.md: footnote [^ß] is used but never defined']
  edge 'x[^a]\n\n[^a]: one\n\n[^b]: see[^c]\n[^c]: see[^b]': exit=1 ['PAGE.md: footnote [^b] is defined but never used', 'PAGE.md: footnote [^c] is defined but never used']
  edge 'paragraph\n    [a](missing.md)': exit=1 ['PAGE.md:4: broken link -> missing.md']
  edge '# H\n\ttab [a](missing.md)': exit=1 []
  edge '## H\n     [a](missing.md) (5 spaces)': exit=1 []
at the parent:
  must report a PAGE.md fault, 48 texts: not reported 24
  must report no PAGE.md fault, 36 texts: reported 5
    '# Top\n\n## H\n    [a](missing.md)\n' -> PAGE.md:4: broken link -> missing.md
    '# H\n    [a](missing.md)\n' -> PAGE.md:2: broken link -> missing.md
    '$[a](missing.md)$' -> PAGE.md:3: broken link -> missing.md
    'Setext\n===\n    [a](missing.md)\n' -> PAGE.md:3: broken link -> missing.md
    '---\n    [a](missing.md)\n' -> PAGE.md:2: broken link -> missing.md
  edge 'a[^ß]\n\n[^SS]: full case folding': exit=1 ['PAGE.md: footnote [^ss] is defined but never used', 'PAGE.md: footnote [^ß] is used but never defined']
  edge 'x[^a]\n\n[^a]: one\n\n[^b]: see[^c]\n[^c]: see[^b]': exit=1 ['PAGE.md: footnote [^b] is defined but never used', 'PAGE.md: footnote [^c] is defined but never used']
  edge 'paragraph\n    [a](missing.md)': exit=1 ['PAGE.md:4: broken link -> missing.md']
  edge '# H\n\ttab [a](missing.md)': exit=1 ['PAGE.md:4: broken link -> missing.md']
  edge '## H\n     [a](missing.md) (5 spaces)': exit=1 ['PAGE.md:4: broken link -> missing.md']
```

`atlas.py check` on 99 pages of 320 KB to 2 MB: every run over 5 s and the summary (94 lines left out, all 4.9 s or less; `"$$" * 440000` 2.2 s, `"$$ a $$ " * 60000` 0.5 s, 25,000 footnotes 0.4 s):

```
    450015 chars "<img srcset='a.png 1x,"   check exit=1   7.6s  <-- OVER 5 s
    787780 chars '[r0]: x.md\n[r1]: x.md\n' check exit=1   5.2s  <-- OVER 5 s
    600000 chars '[a](b.md) [a](b.md) [a'   check exit=1   9.9s  <-- OVER 5 s
    420000 chars '[a](b.md "t") [a](b.md'   check exit=1   5.3s  <-- OVER 5 s
   1000015 chars '<img srcset="a.png 1x,'   check exit=1  19.1s  <-- OVER 5 s
  cases=99 over 5 s: 5
at the parent:
    450015 chars "<img srcset='a.png 1x,"   check exit=1   7.3s  <-- OVER 5 s
    577781 chars 'a[^n0]\na[^n1]\na[^n2]\na' check exit=1  33.0s  <-- OVER 5 s
    787780 chars '[r0]: x.md\n[r1]: x.md\n' check exit=1   5.6s  <-- OVER 5 s
    600000 chars '[a](b.md) [a](b.md) [a'   check exit=1  10.1s  <-- OVER 5 s
    420000 chars '[a](b.md "t") [a](b.md'   check exit=1   5.2s  <-- OVER 5 s
   1000015 chars '<img srcset="a.png 1x,'   check exit=1  16.9s  <-- OVER 5 s
  cases=99 over 5 s: 6
```

**E13. F-159: a goal file of great size; other cases (`p7.py`)**

```
===== [rev] F-159: a goal file of great size
  as written, 6.8 MB of verify lines (7,200,022 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  the builder's test size (360,022 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  200,001 bytes (200,001 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  200,000 bytes, 1 command (200,001 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  just under: 11,000 different commands (240,912 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  just under: 1 command of 199,900 characters (199,941 bytes): stop exit=0 0.1s BLOCK output 652 chars; has 'is over 200,000 bytes': False; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  just under, trusted: 2,000 commands `true` (76,912 bytes): stop exit=0 3.6s NOTHING output 0 chars; has 'is over 200,000 bytes': False; reason starts ''
  3 MB, 1 line, no newline (3,000,000 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  50 MB of zero bytes (50,000,000 bytes): stop exit=0 0.1s BLOCK output 347 chars; has 'is over 200,000 bytes': True; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  config.json of 3 MB (1 number): stop exit=0 0.1s output 779 chars stderr ''
  config.json of 6 MB (1 string): stop exit=0 0.1s output 461 chars
===== [rev] a secret in text the cleaner cannot parse (exit 1 after no deny?)
  AWS key + Python too deep to parse: exit=0 0.2s stdout='{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "[code-sentinel] Blocked before write' stderr=''
  no secret + Python too deep to parse: exit=1 0.9s stdout='' stderr="code-sentinel pre-edit error: MemoryError('Parser stack overflowed - Python source too complex to parse')\n"
  stub + Python too deep: exit=0 0.3s stdout='{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "[code-sentinel] Blocked before write' stderr=''
  trailing space + 5000 nested lists: exit=0 0.1s stdout='{"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": {"file_path": "/home/ubuntu/repos/audit-s7/scratch/tmp/cs4_81qdc57e/proj/d.py",' stderr=''
===== [rev] an older folder with .sentinel that Claude steps into (the anchor)
  stop in the project: BLOCK
  stop with cwd = a folder beside the project that had .sentinel/ before the session: SYSMSG
  stop with cwd = pkg/ inside the project, which had its own .sentinel/ before the session: SYSMSG
  stop in the project again: BLOCK
at the parent:
  as written, 6.8 MB of verify lines (7,200,022 bytes): stop exit=0 60.9s BLOCK output 25,600,280 chars; has 'is over 200,000 bytes': False; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
  the builder's test size (360,022 bytes): stop exit=0 3.4s BLOCK output 1,280,280 chars; has 'is over 200,000 bytes': False; reason starts '[code-sentinel] Not done. The end state is not proven yet. F'
===== [par] an older folder with .sentinel that Claude steps into (the anchor)
  stop in the project: BLOCK
  stop with cwd = a folder beside the project that had .sentinel/ before the session: NOTHING
  stop with cwd = pkg/ inside the project, which had its own .sentinel/ before the session: NOTHING
  stop in the project again: BLOCK
```

**E14. F-161, F-14, F-24**

```
$ ls plugins/code-sentinel-skills/commands
trust.md
untrust.md
$ grep -n "^VERIFY" -A4 lib/sentinel.py skills/project-atlas/scripts/atlas.py     (the 2 patterns, character for character the same)
lib/sentinel.py:254:VERIFY = re.compile(  # the same pattern as in atlas.py; a test compares the 2 readers
lib/sentinel.py-255-    r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?:\[[ xX]\][ \t]+)?[*_]{0,2}verify:[*_]{0,2}[ \t]*"
lib/sentinel.py-256-    r"(?:`([^`\n]*)`[^\n]*|([^`\n]*?))[ \t]*$",
skills/project-atlas/scripts/atlas.py:96:VERIFY = re.compile(
skills/project-atlas/scripts/atlas.py-97-    r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?:\[[ xX]\][ \t]+)?[*_]{0,2}verify:[*_]{0,2}[ \t]*"
skills/project-atlas/scripts/atlas.py-98-    r"(?:`([^`\n]*)`[^\n]*|([^`\n]*?))[ \t]*$",
```

### The 2 lists, C1 and C2

**The character list equals the code, with 1 exception.** Every code point the README lists as removed (132 tested) is removed outside a string in `x = 1<c>`; every one it lists as made a space (16) becomes a space; the 9 it lists as refused are refused in `.py`, Markdown and a file with no profile; of 108 others none is changed. The exception: in Python, U+115F, U+1160, U+3164 and U+FFA0 are kept when they stand beside a letter or at the start of a name (`ㅤx = 1`, `f(a,ㅤb)`, `xㅤy = 1`), and removed at the end of a line. The README says they are removed outside strings and names only the joiner between 2 letters as kept. In JavaScript and Go the same filler is removed, which renames a variable or drops one: `const {a, ㅤ} = o;` becomes `const {a, } = o;` (finding 4).

**The placeholder list equals the code as far as I tested it.** All 26 forms I built from the README's 4 forms are refused; its 7 "passes" examples pass; a stub on a line of 199 characters is refused and on a line of 201 is not (`p13`); of 27 stubs in forms the README does not list, 22 pass and the 5 refused are forms (1) and (2) in other spelling (`# …existing code…`, `#... rest of code`, `# REST OF THE CODE HERE`). The list is true. It is also wide enough to refuse sound comments: see finding 3.

**C1 as written is not met.** Markdown keeps invisible characters and non-breaking spaces (C1: "In Markdown it does the same except that it keeps trailing spaces"); HTML and YAML keep them too; a JavaScript line with `${x}` in a template keeps a zero-width space that stands outside the string. All of these are in the README and are F-49, which the USER accepted. Inside strings the hook changed nothing in 50 of 50 texts.

**C2 as written is not met.** "It does not refuse sound text … it refuses 0": 22 of my 66 sound comments are refused (E6). The 6 secret kinds and the 9 controls are refused in every file kind and by NotebookEdit; U+200E, U+200F and U+061C are not refused (F-75, accepted, stated in the README). The plugin's own 29 files: 0 refused.

### The 5 accepted limits: is each README sentence true and complete

| Limit | Sentence (README, Limits) | True | Complete | What I saw |
|---|---|---|---|---|
| Bash that hides its words | "A command that hides its words (`T=tru; sentinel.py ${T}st .`) … gets no prompt." | Yes | Yes | E9: 7 hidden trust forms get no prompt; the 3 consequences listed are each what I saw (hidden trust: notice at Stop, command run from the next session; records deleted: blocked and told; records rewritten: command run, no notice). |
| Bash that changes the plugin's state files | "… or deletes code-sentinel's own files under `~/.config` and `~/.cache` gets no prompt." | In part | Yes | `rm -rf ~/.cache`, `rm -rf ~/.c*`, `rm -rf "$CLAUDE_PLUGIN_DATA"`, `cd ~ && rm -rf .config` get no prompt; `rm -rf ~/.config/code-sentinel` **does** get a prompt, so "gets no prompt" is too wide for a command that spells the folder out. The error is on the safe side. |
| F-49 | "Markdown, HTML and YAML keep invisible characters and non-breaking spaces everywhere … So does a JavaScript or TypeScript file that holds JSX … Spaces at the end of a line still go, except in Markdown. A file of a kind with no language profile, XML for one, is not cleaned at all." | Yes | Yes | E7, the 7 lines under "F-49". |
| F-75 | "The direction marks U+200E, U+200F and U+061C are not refused: outside a string they are removed, and inside a string they stay". | Yes for code | Not quite | In Markdown, outside any string, they stay (`f.md 'a\u200eb'` unchanged). That follows from the F-49 sentence and is not said in this one. |
| F-14, F-24 | none in Limits; the comment in `lib/sentinel.py` says a test compares the 2 readers | n/a | n/a | E14: `commands/` holds `trust.md` and `untrust.md`; the 2 `VERIFY` patterns are equal. Nothing in the README states either, and neither changes a result. |

## Result for each FINDING

| FINDING | Trigger I ran | Result | EVIDENCE |
|---|---|---|---|
| F-148 | As written: `pre-edit` Write of `a.c` = `int x; /* never closed\n`; `App.jsx`, `a.css`, the MultiEdit with `/* eslint-disable`, an Edit of a file with an open `/*` in 16 languages. Variation: 24 kinds of open string and comment; a secret, a stub and a conflict mark after the open `/*`. | DOES NOT REPRODUCE | E4: 52 of 52 runs exit 0 in 0.1 s to 0.2 s; secret, conflict mark and stub after an open `/*` are refused. E2: the test fails at the parent by time. |
| F-149 (F-132, F-133) | As written: `"# ...\n" * 100000`, `"#\n" * 200000`, `"# ... \n" * 280000`, `"~~~" * 150000` in `.md`. Variation: 126 texts of 400 KB and more. | As written: DOES NOT REPRODUCE (1.0 s, 1.0 s, 1.7 s, 0.2 s). By variation: REPRODUCES | E5: `y.yaml` = `"- " * 50000` (100 KB) 15.9 s; 200 KB no answer in 45 s; deep indent of 100 KB 31.1 s; timeout 15 s. The same at the parent (finding 1). |
| F-150 (F-134, F-50) | As written: the sound texts the last report named (bare `#` at a block end, `author = ""  # your name here`, `# The rest is unchanged.`, `echo --- snip ---` and 26 more). Variation: 66 sound comments of mine. | As written: DOES NOT REPRODUCE (0 of 30). By variation: REPRODUCES | E6: 22 of 66 refused (23 at the parent), each listed (finding 3). |
| F-151 | Each listed code point (E7); each listed placeholder form (E6). Variation: the fillers at 3 other places of a line; other languages. | As written: DOES NOT REPRODUCE (U+180E, U+200E, U+200F, U+206A to U+206F, U+FFF9 to U+FFFB are now in the list). By variation: REPRODUCES | E7: 8 cases of U+115F, U+1160, U+3164, U+FFA0 "not cleaned as listed" in Python (finding 4). |
| F-152 (F-126) | As written, forms 1 and 2. Variations a to h: hidden trust only; `session-start` sent again after the records are deleted; only the marks, only the cache, only `sessions/` deleted; plugin switched on in mid session; trusted at the start with and without deleted records. | Form 2 (records deleted): DOES NOT REPRODUCE. Form 1 (records rewritten): REPRODUCES, as the limit the README states | E9: form 2 `BLOCK+SYSMSG … RAN_BY_HOOK exists: False`; form 1 `stop: NOTHING … RAN_BY_HOOK exists: True`; variations b to f and h block with the command not run. |
| F-153 (F-146, F-66) | As written: `docs` a link to a folder outside, `init .`. Variations: `docs/atlas`, `assets`, a dangling link, a link to a link, a relative link, a hard link, links that stay inside. | DOES NOT REPRODUCE | E11: all 9 kinds of link that leave are refused with exit 1 (15 runs) and nothing new is written outside (`['REFERENCE.md']` and `['INDEX.md']` are the files I put there as link targets); 2 links that stay inside work. At the parent 3 cases write the 3 atlas files and `assets` outside. |
| F-154 (F-144, F-125) | As written: `"$$" * 440000`, `"$$ a $$ " * 60000`, by `check` and through `stop`. Variation: 97 other pages. | As written: DOES NOT REPRODUCE (2.2 s, 0.5 s). By variation: 5 runs over 5 s | E12: `srcset` of 100,000 parts 19.1 s, 60,000 links 9.9 s; through `stop` 17.7 s and 10.7 s; a 4 MB page stops at the hook's 60 s limit with "was not checked". The same at the parent (finding 6). |
| F-155 (F-143, F-145, F-147) | As written: `<link href>`, `<object data>`, `<script src>`, `<iframe src>`, `# H\n    [a](missing.md)`, the 2 footnote edge cases. Variation: 48 texts that must be reported, 36 that must not. | As written: the 4 tags and the heading case DO NOT REPRODUCE; the 2 footnote cases REPRODUCE. By variation: REPRODUCES | E12: 3 of 36 sound texts reported (`Setext\n===\n    [a](missing.md)`, `---\n    [a](missing.md)`, `$[a](missing.md)$`); 12 of 48 not reported: 11 tags or attributes outside the list of `SKILL.md` ("No other tag is read"), and 1 `<img` tag left open at the end of the page (finding 7). |
| F-156 (F-141) | As written: `stderr: "Killed"`, `stdout: "[Request interrupted by user]"`, `unknownField: null`. Variation: 49 other responses and events. | `[Request interrupted`: DOES NOT REPRODUCE. `Killed`, `unknownField: null`: REPRODUCES, as the limit the README states | E10 (finding 5). |
| F-157 (F-137, F-49, F-75, F-136) | E7 and E6 as written. | REPRODUCES, accepted limits | The table of limits above; C1 and C2 as written are not met. |
| F-158 (F-139, F-117, F-86) | E9: the prompts, the files a proof command runs. | REPRODUCES, stated limits; each sentence true | E9: 7 hidden trust forms and 7 hidden `.sentinel` forms get no prompt, and `stop` then names the change in 4 of 4; a file that a proof script loads in turn (`lib.sh`, `x.mk`, `t.js`) is not named. |
| F-118 | `rm -rf ~/.cache ~/.config` with a failing proof, then `stop`. Variation: no `CLAUDE_PLUGIN_DATA`; the state file edited. | As written: DOES NOT REPRODUCE (`stop` blocks and says the record is lost). By variation: REPRODUCES, stated limit | E9: state file edited to say proven, or to say no edit: `stop: NOTHING`. |
| F-140 | Named pipes as `trust.json`, `GOAL.md`, 7 project files. | DOES NOT REPRODUCE | E9: every hook exits 0 in 0.1 s, but for `pyproject.toml` as a pipe, where `post-edit` and `stop` wait the 20 s limit of ruff and say so. |
| F-142 | 22 signals sent to `stop` while a proof command runs. | DOES NOT REPRODUCE | E10: the command ends with the hook for 21 signals; SIGKILL cannot be caught. |
| F-159 | As written: `GOAL.md` of 6.8 MB. Variation: 200,001 bytes, 3 MB in 1 line, 50 MB of zero bytes, 199,941 bytes with 1 long command. | DOES NOT REPRODUCE | E13: 0.1 s, 347 characters, "is over 200,000 bytes"; 60.9 s and 25.6 million characters at the parent. |
| F-160 | The `FourthAudit` test against the parent of its repair (`64b17c3`). | DOES NOT REPRODUCE | E2: `TypeError … FAILED (errors=1)` there, `OK` at `5acb026`. |
| F-161 (F-14, F-24) | `ls commands`; the 2 `VERIFY` patterns. | REPRODUCES, accepted, unchanged | E14. |
| F-49, F-75 | E7. | REPRODUCES, accepted | The table of limits. |

## Findings

1. **Class**: BLOCKER (F-149, F-132 by variation; not brought in by this repair, the parent does the same). **Where**: `lib/sentinel.py`, `YAML_BLOCK` as `protected()` uses it on each line of a YAML file. **Trigger**: `pre-edit` Write of `y.yaml` = `"- " * 50000` (100 KB, 1 line): 15.9 s; `"- " * 100000`: no answer in 45 s; `"a:\n" + " " * 100000 + "b"`: 31.1 s; 100 KB of tabs: 31.6 s. **Violates**: C5 ("Each hook ends before the timeout that `hooks/hooks.json` sets for it", 15 s), and then C1 and C2 for that edit, which lands unchecked. **Proposed fix**: match the block-scalar mark from the end of the line (`[|>][-+0-9]*[ \t]*(?:#.*)?$` first, then the head), or skip a line over a fixed length; give `pre-edit` a time budget after which it answers with a `systemMessage`.
2. **Class**: BLOCKER, new (in the parent too). **Where**: `lib/sentinel.py`, `TRUST_CMD`, the part `sentinel\S*\s+(?:\S+\s+)*?(?:un)?trust\b`, in `pre_bash()`. **Trigger**: `pre-bash` with a command that holds the word `sentinel` many times and no `trust`: `"sentinel " * 12000` (108 KB) 11.2 s; `"code-sentinel" * 8000` 7.9 s; a here-document of 4,000 lines `import sentinel` 2.7 s; the time grows with the square. With plain words: `echo x >> .sentinel/GOAL.md # ` + `"sentinel " * 12000` answers `ask` after 11.1 s, and `sed -i s/false/true/ .sentinel/GOAL.md # …` after 71.1 s; the hook's timeout is 5 s. **Violates**: C5 (timeout). If Claude Code ends a hook at its timeout and runs the tool, as its documentation says for a hook that fails, the prompt of C12 is lost for a command that hides no word; UNVERIFIED in a session (no login). The Stop notice still names the change (E9). **Proposed fix**: find `sentinel` and `trust` with `str.find` and test only the text between them; or bound the middle part (`(?:\S+\s+){0,40}?`); answer `ask` when the command is over a fixed length and names `sentinel`.
3. **Class**: BLOCKER (F-150 by variation; F-134, F-50). **Where**: `lib/sentinel.py` `stubs()`: forms (1), (2) and (4) of the README. **Trigger**: E6, 22 of 66 sound comments refused. By form: brackets around a comment that names a file, test or query (`f = open(p)  # (existing file)`, `shutil.rmtree(t)  # (remaining files)`, `r = rest(code)  # <remaining code>`, `select a -- (other query)`, `/* (previous implementation) */`); a comment that ends in `...` (`data = fh.read()  # rest of the file...`, `# ... and the other tests`); a heading comment (`# More tests here.`, `// Other components here`, `# Other tests go here`, `# your file here`); a bare `# ...` that ends a list of sample output or of values (`# Prints:\n#   1\n#   2\n#   ...`, `CHOICES = [\n    1,\n    2,\n    # ...\n]`, `steps:\n  - run: make\n  # ...`). **Violates**: C2 ("It does not refuse sound text … it refuses 0"). The README's list is true of these; the builder's choice of forms stands, so this is the cost of that choice, for the USER to accept or not. **Proposed fix**: for form (1) require the mark and a word of omission (`existing`, `rest`, `remaining`, `other`, `more`, `previous`) only when the comment stands alone on its line; drop round and angle brackets as a mark after code; for form (4) do not refuse `...` when the line before it is a comment or a list item; or the USER accepts these refusals in writing and C2 is reworded.
4. **Class**: DEFECT (F-151 by variation; in the parent too). **Where**: `README.md`, Limits, "Removed outside strings: … Hangul fillers (U+115F, U+1160, U+3164, U+FFA0)" and "A joiner between 2 letters stays"; `lib/sentinel.py`, cleanup of Python and of JavaScript. **Trigger**: E7. Python: `ㅤx = 1`, `f(a,ㅤb)`, `xㅤy = 1` are not changed (8 of 12 cases), so a filler inside a Python name stays and the README says it goes. JavaScript and Go: `let ㅤx = 1;` becomes `let x = 1;` and `const {a, ㅤ} = o;` becomes `const {a, } = o;`, so the cleanup renames or drops a variable without a word to the user. **Violates**: C8 (the sentence is not true for Python); C1 is silent on names. **Proposed fix**: say in the README that a filler beside a letter stays in Python; in the other languages refuse (deny) a filler that is part of a name, as for a bidirectional control, since removing it changes the program.
5. **Class**: FRAGILITY (F-156, F-141; stated as a limit). **Where**: `BACKGROUND`, `HARMLESS`, `PASSED`, `post_bash()`. **Trigger**: E10. Counted as proof: `stderr: "Killed"`, `"Exit status 1"`, `"bash: test: command not found"`, `"Permission to use Bash has been denied."`, `stdout: "Error: Exit code 1"`, `"<tool_use_error>Error</tool_use_error>"`, `"The user doesn't want to proceed with this tool use."`, and `unknownField: null`. Not counted (33 responses): every field I set that is not in `HARMLESS`, a response that is not an object, a background run, and the sentences the README names. Fails if Claude Code sends one of the first group in `PostToolUse` for a failed run; UNVERIFIED, no login. The README's sentence is true and names 3 of the sentences read; it is complete as a limit. **Violates**: C4, if so. **Proposed fix**: record the response of a failed, a timed-out and an interrupted run in a real session (C10b) and accept only the shape of a passed run.
6. **Class**: FRAGILITY (F-154 by variation; in the parent too). **Where**: `atlas.py` `scan()`: `SRCSET`, `LINK`, the link-reference table. **Trigger**: E12. `check` on `<img srcset="…">` with 100,000 parts (1 MB) 19.1 s; `"[a](b.md) " * 60000` (600 KB) 9.9 s; 788 KB of link reference definitions 5.2 s; through `stop` 17.7 s and 10.7 s; a page of 4 MB uses the whole 60 s of the atlas refresh, and `stop` then blocks with "was not checked". Inside the 600 s timeout. **Violates**: nothing as written today; C5 if the page grows or the Stop budget is spent by proof commands first. **Proposed fix**: check each distinct target once; split `srcset` with `str.split`.
7. **Class**: DEFECT (F-155 by variation; F-147 as written; in the parent too). **Where**: `atlas.py`, indented code after a block that is not a paragraph; footnote labels. **Trigger**: E12. `check` reports a broken link inside indented code after a Setext heading (`Setext\n===\n    [a](missing.md)`) and after a rule (`---\n    [a](missing.md)`), and inside inline math (`$[a](missing.md)$`); `a[^ß]` with `[^SS]:` is reported 2 times; a footnote used only by another unused footnote is reported as unused, and the pair as 2 lines. The tags `input`, `form`, `area`, `base`, `use`, `image`, `frame`, a `style` address and `xlink:href` are not read, and `SKILL.md` now says "No other tag is read", so that part is a stated limit. **Violates**: C7 ("exits 0 otherwise"). **Proposed fix**: treat 4 spaces after a Setext underline or a thematic break as code, as after an ATX heading; fold footnote labels with `casefold()`.
8. **Class**: DEFECT (F-152 form 1, F-118 by variation, F-158: F-139, F-117, F-86; all inside the limit the USER accepted in E-223, each sentence of the README true). **Where**: `load_state()`, `first_base()`, `pre_bash()`, `proof_files()`. **Trigger**: E9. A Bash command that writes the goal's hash into the session's state and base mark makes `stop` run `touch RAN_BY_HOOK` in a project that was not trusted, and print nothing; a state file edited to say proven or "no edit" makes `stop` print nothing with a failing proof; 14 hidden commands get no prompt. **Violates**: C11, C12, C4 as written. **Proposed fix**: none inside the plugin without a secret the Bash tool cannot read; the USER's acceptance stands. 1 word to correct: "deletes code-sentinel's own files under `~/.config` … gets no prompt" is not true of a command that spells out `.config/code-sentinel`.
9. **Class**: FRAGILITY, new (the behaviour is older than this repair). **Where**: `project_dir()`, `anchored()`. **Trigger**: E13, last 4 lines. A folder that had `.sentinel/` before the session began (a package inside the project, or another project beside it) governs as soon as the event's `cwd` is that folder: with a failing proof in the project, `stop` with `cwd` = `pkg/` or the folder beside it does not block; it prints only the "no record of this session's start" notice (nothing at the parent). Fails if Claude Code sends the folder Claude stepped into as `cwd` of the Stop event; UNVERIFIED, no login. **Violates**: C4, if so. The later commit `fac9d9a` adds a README sentence on worktrees made in the session; it does not cover a folder that was there before. **Proposed fix**: keep the session's first governing folder as the gate for edits recorded under it, whatever `cwd` says, and add the nearer folder's goal to it instead of replacing it.
10. **Class**: FRAGILITY (in the parent too). **Where**: `pre_edit()`, Python cleanup. **Trigger**: E13: a `.py` Write of `x = ` + `"not " * 400000` + `1 \n`: exit 1, `code-sentinel pre-edit error: MemoryError('Parser stack overflowed - Python source too complex to parse')`, nothing cleaned. A secret or a stub in the same text is still refused. **Violates**: C5 allows exit 1; C1 is not done for that file and no `systemMessage` says so. **Proposed fix**: catch `MemoryError` and `RecursionError` around the parse and pass the text with a message, as for text over 2 million characters.
11. **Class**: DEFECT (F-157: F-49, F-75, F-137, F-136; accepted by the USER, stated in the README). **Trigger**: E7, E6. **Violates**: C1 and C2 as written. **Proposed fix**: reword C1 and C2 to the accepted limits; add to the F-75 sentence that in Markdown the 3 marks stay outside strings too.
12. **Class**: STYLE (F-161: F-14, F-24; accepted, unchanged). **Trigger**: E14.

## Not examined

- **A real Claude Code session.** No login on this machine (`claude` 2.1.346 answers `plugin validate` only). So C10b, the true shape of a Bash `tool_response`, what Claude Code does when a hook passes its timeout, and which `cwd` it sends after `cd` are UNVERIFIED; findings 2, 5 and 9 say where that matters.
- **The advisor sub-agent** that the repository's `CLAUDE.md` asks for: it needs the same login; not run.
- **The commit after `5acb026`** (`fac9d9a`, version 0.6.3): not audited, by the scope. It changes `protected()` and `BACKGROUND`, 2 of the places this report tests.
- **Python 3.9 with PyYAML**: the 3.9 run had no PyYAML (5 tests skipped) and its hooks ran under `python3` 3.12. Python 3.8, which the README names as the lowest version: not installed, not run.
- **C3, C6, C10a, C13, C14 and the URL check of C8**: outside the FINDINGS of this scope; I ran only what E3's suite runs. Of C8 I checked only the README's Limits section and the tag sentence of `skills/project-atlas/SKILL.md`.
- **Edit and MultiEdit timing**: the hostile texts went in as Write, but for the open-comment cases of E4. `post-edit` got 24 hostile files; NotebookEdit got only the placeholder and secret probes.
- **Windows and macOS**: all runs on Linux (Ubuntu), 8 cores.
- **The 40, 120, 75 and 94 lines left out of E4, E5, E8 and E12**, and the scripts themselves, are in my scratch folder and not in this report; each left-out run is under 5 s.
