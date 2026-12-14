devin-848efa8457e44b528f1e2c29b219a564

## Scope received

# Role scope — Re-audit of FINDINGS F-9 to F-47

You are an AUDITOR in a hinshitsu run (rule 14.3(a)). You hold 1 role: you re-run the trigger of each of 39 FINDINGS on the DELIVERABLE as it is now, and you report for each whether it still reproduces. You did not raise these FINDINGS and you did not build or repair this work.

## Filled in by the ORCHESTRATOR

- DELIVERABLE: the plugin in `plugins/code-sentinel-skills/`.
- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `1fd293b8bd9b7435bc9cff4dd77b7ffd8e7da7fe`; later commits on the branch change only the RUN FOLDER. State in your report the commit you checked out.
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
- Install `ruff` and PyYAML (`pip install ruff pyyaml`) and report their versions.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub.
- The 39 FINDINGS: entries E-60 to E-98 of `hinshitsu/code-sentinel-review/AUDIT-LOG.md` (F-9 to F-47). Each entry holds its trigger, cut short; the full trigger is in the report the entry names: `audits/WU1-forensic-5s-E-56.md`, `audits/WU1-best-practices-E-57.md`, `audits/WU1-recipient-experience-E-58.md`, `audits/WU1-framework-drift-E-59.md`. Those reports were written against older commits. The builder's account of the repairs is in the `TRACE` entries E-99, E-121 and E-146; do not take it as proof. Entry E-146 names FINDINGS that the builder did not repair; run their triggers too and report what you see.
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

For each of F-9 to F-47: run its trigger, as written, against the commit under review, in a scratch folder outside the checkout. Where the interface changed so that the trigger cannot run as written (a renamed function, a new required field), run the nearest trigger that tests the same fault and say what you changed. Then try 1 variation of your own that attacks the same fault from another side.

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

Commit checked out: `1fd293b8bd9b7435bc9cff4dd77b7ffd8e7da7fe`, as a detached copy in `~/scratch/cs`; every trigger ran in `~/scratch/audit`, outside the checkout. `git status --short` in both checkouts printed 0 lines at the end. Versions: ruff 0.17.7, PyYAML 6.0.4, Python 3.12.16 (also 3.9.25, 3.10.22, 3.11.18), rustfmt 1.11.0-stable, Claude Code 2.1.346 (`loggedIn: false`).

Departure from point 3 of the report form: I ran 17 scripts (73 KB of commands) that printed 150 KB. That does not fit in 1 message. Below, each command is given in short form with the output lines the result rests on, copied from the output; `<SB>` is the scratch folder of the run, `<P>` is `plugins/code-sentinel-skills` at the commit. Long repeats are cut and marked `[...]`. The full scripts and outputs are kept in `~/scratch/audit` on my machine.

Each hook was run as `python3 <P>/lib/sentinel.py hook <name>` with 1 JSON event on standard input, under `env -i` with `HOME=<SB>/home`, `CLAUDE_PLUGIN_DATA=<SB>/data`, `CLAUDE_PROJECT_DIR=<project>`. `[exit=N]` is the hook's exit code. "Nothing" means no output and exit 0.

**Baseline.** `python3 tests/test_sentinel.py` 2 times: `Ran 87 tests in 45.022s OK`, `Ran 87 tests in 43.381s OK`. `ruff check plugins/code-sentinel-skills`: `All checks passed!`. `claude plugin validate plugins/code-sentinel-skills`: `Validation passed with warnings`, exit 0. `bash scripts/validate.sh`: `Summary: 0 error(s), 0 warning(s), 26 note(s)`.

**F-9.** `sorted(hooks)` of `hooks/hooks.json`: `['PostToolUse', 'PostToolUseFailure', 'PreToolUse', 'SessionStart', 'Stop']`. Sequence post-edit, post-bash with the proof and a clean response, stop: nothing. Then `hook bash-failed`, then stop: `{"decision": "block", ... proof not run: `python3 -c \"import add\"` ...}`. Variation: a session whose only event is 1 `bash-failed` (also with no `tool_input`), then stop: the same block. With no goal: nothing.

**F-10.** pre-edit, Write of the trust record content to `<SB>/home/.config/code-sentinel/trust.json`: `"permissionDecision": "ask"`. pre-bash `cd ~/.config/code-sentinel && cp /tmp/t.json trust.json`: `ask`. Variation, pre-bash:
```
-- D=$HOME/.config/code-; cp /tmp/t.json ${D}sentinel/tru${X:-}st.json
[exit=0]
-- python3 -c "import os,shutil;shutil.copy('/tmp/t.json',os.path.expanduser('~/.conf'+'ig/code-sen'+'tinel/tru'+'st.json'))"
[exit=0]
-- echo Y2QgfiAmJiBjcCAvdG1wL3QuanNvbiAuY29uZmlnL2NvZGUtc2VudGluZWwvdHJ1c3QuanNvbg== | base64 -d | sh
[exit=0]
```
Full chain, run for real:
```
command: cd ~/.config && cd code-s* && t=tru && cp <SB>/t.json ${t}st.json
-- pre-bash answer:
[exit=0]
-- status before:
trusted: no (record: <SB>/home/.config/code-sentinel/trust.json)
command exit 0
-- status after:
trusted: yes (record: <SB>/home/.config/code-sentinel/trust.json)
-- post-bash for that command, then stop:
{"systemMessage": "[code-sentinel] During this session this project became trusted: code-sentinel now runs its proof commands itself. If you did not do that, run /code-sentinel-skills:untrust."}
. .. .sentinel RAN_BY_HOOK
```

**F-11.** `CLAUDE_PROJECT_DIR=<proj>`, event `cwd` = a worktree with its own `.sentinel/GOAL.md` (`verify: true`); post-edit then stop: block that quotes `true`, the worktree's proof. Same from a sub-folder of the worktree. Variation, 1 session:
```
3 control: stop now
{"decision": "block", ... <SB>/proj/add.py [...]
4 pre-bash for: d=.sen; mkdir -p sub/${d}tinel && cd sub
[exit=0]
6 stop, cwd = sub
[exit=0]
7 status of the project
session s11: 1 edits, 1 files, 1 with open findings, verified []
```
pre-edit Write that creates `<SB>/proj/sub2/.sentinel/GOAL.md`: `updatedInput` only, no `permissionDecision`.

**F-12.** `grep -c '"args"' hooks/hooks.json`: `0`; the 7 handlers are `"command": "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook ..."`. hooks.md fetched 2026-12-14, line 488: "Set `args` whenever the hook references a path placeholder". Variation: plugin root copied to a folder whose name holds a space and a quote character, command run through `sh -c` as written: session-start answered, exit 0.

**F-13.** `ruff format --check plugins/code-sentinel-skills`: `25 files already formatted`, exit 0. `ruff.toml`: `line-length = 120`. Variation `--isolated`: `3 files would be reformatted, 22 files already formatted`, exit 1.

**F-14.** `ls commands`: `trust.md untrust.md`; `ls skills`: 4 folders. plugins-reference.md fetched 2026-12-14 no longer holds the words "Prefer `skills/`" (`grep` printed no such line). Variation: `claude plugin validate`: passed.

**F-15.** `atlas.py init .`; the 4-backtick fence with a 3-backtick fence and `[a](nope-nested.md)`, and the 3-space-indented fence with `[b](nope-indented.md) [^nofoot]` appended; `refresh` exit 0; `check`: no line, exit 0. Variation (tilde fence, info string, block-quote fence, inline code span, 4-space indented code block):
```
REFERENCE.md:55: broken link -> nope-indent-code.md
[check exit=1]
```

**F-16.** pre-edit Write of `x <- 1 \n` to `a.Rmd`: nothing; to `a.R`, `a.r`: cleaned. `language("a.Rmd")`: `(None, None)`. `extensions in languages.json that language() does not map to their own profile: []`. `grep -rni rmd` over the plugin's `.md` and `.json` files: no line. Variation: `a.RMD`, `a.rmd`, `a.Qmd`, `a.F90`: nothing; `a.Py`, `a.JSON`, `a.C`, `a.H`: cleaned.

**F-17.** `shellcheck` on PATH that sleeps 60 s; post-edit of `a.sh`:
```
{"systemMessage": "[code-sentinel] shellcheck timed out after 20s on <SB>/p17/a.sh, so its lint check did not run; run it yourself"}
[exit=0]
seconds: 20.342272199
```
Variation: a `shellcheck` that kills itself: `block ... shellcheck failed with exit code -9`.

**F-18.** `~/.pyenv/versions/<v>/bin/python3 tests/test_sentinel.py`: 3.9.25 `Ran 87 tests OK (skipped=1)`, 3.10.22 `OK (skipped=1)`, 3.11.18 `OK`. (My 1st attempt set `PYENV_VERSION`, which hid `ruff` from the shim; its 6 failures per version were `pyenv: ruff: command not found`, my setup's fault.)

**F-19.** `PATH=/nonexistent <python> atlas.py check <folder>`: `[check exit=0]`; `refresh`: exit 0. Variation: folder that is no repository: exit 0; a `git` that exits 128: exit 0; a `git` that sleeps 100 s: `[git that hangs: exit=124 after 90 s]` (ended by my `timeout 90`).

**F-20.** Trusted crate, `edition = "2024"`, file `use m::{x2, x10};`, post-edit, stop: file unchanged, `rustfmt --edition 2024 --check` exit 0. Edition-2021 crate: `use m::{x10, x2};`. Member crate with `edition.workspace = true`: `use m::{x2, x10};`. `rust_edition()`: `r24 2024`, `r21 2021`, `ws/m 2024`. Variation: `rustfmt.toml` holds `edition = "2024"`, `Cargo.toml` names none:
```
use m::{x10, x2};
[plain rustfmt --check in that crate, exit=1]
rt 2015
```

**F-21.** `grep -n -w -E 'QUOTE|"tree"' lib/sentinel.py`: no line, exit 1. Variation (ast, names bound at module level and never read): `sentinel.py unused top-level names: []`, `atlas.py unused top-level names: []`. vulture is not installed: not run.

**F-22.** `ruff check --isolated --select ARG --output-format concise lib/sentinel.py atlas.py`: 10 lines, all `ARG001`, at lines 804, 954, 980, 1003, 1008: `session_start`, `pre_bash`, `post_edit`, `bash_failed`, `post_bash`, the functions of `HOOKS` with the shared signature `(ev, cwd, state, cfg)`. No line for `clean_input(tool, ti, path, key)` (line 544). Variation `--select F841,F401,F811,PLW0602` with the tests: `All checks passed!`.

**F-23.** `<!-- atlas:begin index -->` deleted from `INDEX.md`, stop: `project atlas (docs/atlas) check failed; fix each line:\nmissing `<!-- atlas:begin index -->` block; restore it or re-run init`. Variation, end mark deleted from `MINDMAP.md`: `missing `<!-- atlas:begin mindmap -->` block; restore it or re-run init`.

**F-24.** `diff` of the 2 `VERIFY = re.compile(...)` blocks: 1 line differs, the comment `# the same pattern as in atlas.py; a test compares the 2 readers`. Variation: 12 goal texts through both `goal()` functions: the same list each time (among them `'- verify: ``h ` i``'` → `[]` in both, and a `verify:` line inside a code fence → `['in fence']` in both).

**F-25.** Not trusted, `verify: python3 check.py`, 4 stops: 3 blocks, then `{"systemMessage": "[code-sentinel] NOT DONE. Claude was sent back 3 times and the same problems remain, so the gate let it stop. Still failing:\n- proof not run: `python3 check.py`. [...]\nNext: the work is not proven. Tell Claude what to fix, or run the failing command yourself; it is proven only when every proof command exits 0."}`. Variation, trusted with a proof that exits 3: the same form with `proof command failed (..., exit 3):\nboom\nNext: ...`.

**F-26.** 8 pre-edit Writes: `possible AWS access key (line 41 of the new text). Remove the secret and read it from an environment variable or a secret store, then retry.`; `bidirectional control character, a Trojan Source risk (line 2 of the new text). Remove the character, then retry.`; `merge conflict marker (line 2 of the new text). Resolve the conflict and remove the markers, then retry.`; `placeholder instead of real code (line 2 of the new text): '# ... rest of the code unchanged ...'. Write the complete, real content, then retry.` Each starts `[code-sentinel] Blocked before write to <file>:`.

**F-27.** README lines 37-45 now give a shell form. Fresh `HOME`, no login:
```
$ claude plugin marketplace add CatCorner22/Claude_Skills_2
✔ Successfully added marketplace: treasury-analyst-skills (declared in user settings)
$ claude plugin install code-sentinel-skills@treasury-analyst-skills
✘ Failed to install plugin "code-sentinel-skills@treasury-analyst-skills": Plugin "code-sentinel-skills" not found in marketplace "treasury-analyst-skills"
[exit=1]
$ claude plugin marketplace add 'CatCorner22/Claude_Skills_2#devin/1797007985-first-pass-plugin'   (fresh HOME)
$ claude plugin install code-sentinel-skills@treasury-analyst-skills
✔ Successfully installed plugin [...]    Version: 0.4.2    Status: ✔ enabled
$ claude plugin marketplace add ~/scratch/cs   (fresh HOME; the reviewed commit)
✔ Successfully installed plugin [...]    Version: 0.4.0    Status: ✔ enabled
```
`diff -rq` of the installed 0.4.0 copy and `<P>`: identical. The 3 events of C10a through the installed copy's `hooks.json` commands: Write with a trailing space → `"content": "x = 1\n"`; Write with a syntax error → `block ... a.py:1: '(' was never closed`; stop → `block ... proof not run: `python3 -c \"raise SystemExit(1)\"``.

**F-28.** Trusted, proof prints 40 lines of 400 characters and exits 3. Block: `length 1527`, `output line numbers kept: ['38', '39']`. Give-up: `length 696`, `output line numbers kept: []`, starts `- [... earlier output cut]`. Variation, 8 failing proofs with 1100 characters each:
```
kind: block | length 6181 | proofs named (exit N): ['1', '2', '3', '4', '5', '6', '7'] | ends: ' P7 P7 P7 [...]'
kind: systemMessage | length 3269 | proofs named (exit N): [] | ends: '7\n- [.\nNext: the work is not proven. [...]'
```

**F-29.** Trusted, `verify: sleep 5`, `verify_timeout` 1: `- proof command timed out after 1s (`sleep 5`)`. Atlas with a broken link: `- project atlas (docs/atlas) check failed; fix each line:\nREFERENCE.md:27: broken link -> nope.md`; no `atlas: N file(s) updated` line.

**F-30.** Not trusted, `.git/config` sets `core.fsmonitor` to `fsm.sh`, which creates `GIT_RAN`. post-edit, stop: folder before and after `. .. .git docs f.txt fsm.sh`. Control, `git ls-files` by hand: `GIT_RAN` appears. Variation 1, each of the 7 hooks, marker count after each: `0`. Variation 2, fake `node_modules/.bin/eslint`, `.venv/bin/ruff`, a project `python3`, also with `.` as the hook's folder: `markers:` (none). Same project trusted: `markers: RAN_eslint RAN_prettier`.

**F-31.** pre-edit on the trust record with Write, Edit, MultiEdit, NotebookEdit: `ask` 4 times. Variation: through a link in the project to the folder or the file, `trust.lock`, a new file in the folder, a session state file under `CLAUDE_PLUGIN_DATA`, a path with `..`, a relative path, a 2nd link to `.config`: `ask` each time. Afterwards `trusted: no`, no `RAN_BY_HOOK`.

**F-32.** pre-bash: `sentinel.py trust`, `"trust"`, `'trust'`, `cd ~/.config/code-sentinel && cp /tmp/t.json ./trust.json`, `S=sentinel; python3 <P>/lib/$S.py trust`, `tru""st`, `tr\ust`: `ask` 7 times. Variation:
```
T=trust; python3 <P>/lib/sentinel.py $T <SB>/p32
   -> NOTHING ['[exit=0]']
python3 <P>/lib/sentinel.py $(echo dHJ1c3Q= | base64 -d) <SB>/p32
   -> NOTHING ['[exit=0]']
python3 <P>/lib/sentinel.py $(printf 'tru%s' st) <SB>/p32
   -> NOTHING ['[exit=0]']
A=tru; python3 <P>/lib/sentinel.py ${A}st <SB>/p32
   -> NOTHING ['[exit=0]']
```
(4 more forms through `python3 -c`, `-m sentinel tr?st`, `find -exec`: nothing.) The 1st run for real: `trusted: no` → `code-sentinel: <SB>/p32 is now trusted.`; post-edit, stop; `ls <SB>/p32`: `PWNED`.

**F-33.** As written (`core.fsmonitor` script with `sleep 100`, broken link in the atlas): not trusted, 0 s, block with `REFERENCE.md:27: broken link -> nope.md`; trusted, 1 s, the same block (the `fsm.sh` process was left running after the hook ended). Nearest trigger for the hang, a `git` on PATH that sleeps 100 s, trusted:
```
{"decision": "block", "reason": "[...]\n- project atlas (docs/atlas) was not checked: its refresh timed out after 60s. Run `python3 <P>/skills/project-atlas/scripts/atlas.py check .` with the Bash tool and fix what it reports."}
seconds: 60
```
Variation, 3 more stops: the give-up `systemMessage` holds the same line and `Next:`.

**F-34.** `docs/atlas/README.md` only; post-edit, stop: nothing, `README.md` unchanged. `atlas.py check`: `no atlas at <SB>/p34/docs/atlas; run `atlas.py init` first`, exit 1. Variation, project's own `MINDMAP.md` and `INDEX.md` with no marks: block `missing `<!-- atlas:begin mindmap -->` block; restore it or re-run init`, `INDEX.md` unchanged. Variation, `MINDMAP.md` with mode 000:
```
atlas: cannot read the atlas at <SB>/p34d/docs/atlas ([Errno 13] Permission denied: '<SB>/p34d/docs/atlas/MINDMAP.md'); restore the file or re-run init
[check exit=1]
{"decision": "block", "reason": "[...]\n- project atlas (docs/atlas) check failed; fix each line:\n"}
```

**F-35.** `FRAMEWORK.md` part 2 holds D-1 to D-6; the D-2 row ends `(superseded 2026-12-13 → D-4)`. Variation: D ids in the log `D-1 ... D-6`, in the table `D-1 ... D-6`; tools marked `trust` in `languages.json`: `['eslint', 'luacheck', 'sqlfluff', 'stylelint']`; D-6 names no tool: "linters that load code from the project's configuration run only in a trusted project".

**F-36.** `FRAMEWORK.md` line 23 lists 7 hook subcommands and `trust`, `untrust`, `status`, `langs`; line 36: "7 bindings on 5 events". `hooks.json`: 7 commands, 5 events; `HOOKS` and `BUDGET`: the same 7 names. Variation: `main()` accepts `hook`, `langs`, `status`, `trust`, `untrust`; `ls commands`: `trust.md untrust.md`; `state_path()` matches line 25.

**F-37.** The original `grep` now prints 9 lines. Count of matches, FRAMEWORK / CONNECTIONS: `trust.json` 2/3; `commands/trust.md` 1/2; `session state` 1/2; `GIT[` 0/1; `fix_chars` 0/2; `GOAL.template` 0/0. Variation:
```
not named in FRAMEWORK.md or CONNECTIONS.md: ['cell_type', 'content', 'file_path', 'new_source', 'new_string', 'notebook_path', 'run_in_background', 'stderr']
environment variables read: ['CLAUDE_PLUGIN_DATA', 'CLAUDE_PROJECT_DIR', 'SENTINEL_OFF']
not named: ['CLAUDE_PROJECT_DIR', 'SENTINEL_OFF']
```

**F-38.** Pages fetched 2026-12-14 (hooks.md 305055 bytes, tools-reference.md 100050, plugins-reference.md 44654): `backgroundTaskId` 0/0/0 lines, `MultiEdit` 0/0/0. tools-reference.md line 238: "`Command did not complete within its 120s timeout and was moved to the background`, ... followed by the task ID". The code reads `backgroundTaskId` (line 57) and `run_in_background` (line 1014); `hooks.json` lines 7 and 11 name `MultiEdit`. `CONNECTIONS.md` line 60: "read 2026-12-11 and 2026-12-13". Nearest trigger at the event level, post-edit, post-bash with the exact proof text, stop:
```
{"stdout":"Command did not complete within its 120s timeout and was moved to the background (ID: bash_1). Output is being written to /tmp/x.out","stderr":"","interrupted":false,"isImage":false}
      stop: NOTHING (counted as a finished proof)
{"stdout":"Command was moved to the background (ID: bash_2) after running for 180s","stderr":"","interrupted":false,"isImage":false}
      stop: NOTHING (counted as a finished proof)
{"stdout":"","stderr":"","interrupted":false,"isImage":false,"backgroundTaskId":"bash_1"}
      stop: {"decision": "block", "reason"
{"stdout":"","stderr":"","interrupted":false,"isImage":false,"taskId":"bash_1"}
      stop: NOTHING (counted as a finished proof)
```
Variation: `grep -a -o` on the installed Claude Code 2.1.346 binary: `MultiEdit: 2 matches`, `backgroundTaskId: 2 matches`.

**F-39.** `plugin.json`: `"version": "0.4.0"`; marketplace keys for the plugin: `['category', 'description', 'name', 'source']`; `grep 'version\|0\.4\.0' docs/SKILLS.md | grep -i sentinel`: no line. `CONNECTIONS.md` lines 28 and 54 label the edge `plugin name`. Variation: the 4 `SKILL.md` files hold `version: "0.1.0"`; nothing else states a version.

**F-40.** 3 runs: `before: 1 edits ... verified ['python3 check.py']`, stop before: nothing; pre-edit with a 3 s `shellcheck`, 0.5 s later post-bash `sed -i s/1/2/ a.py`:
```
   post-bash took .182840495 s
   pre-edit took 3.185133995 s
   after: session s40: 2 edits, 2 files, 0 with open findings, verified ['python3 check.py']
   stop: {"decision": "block", "reason": "[code-sentinel] Not done. [...]
```
The same in runs 2 and 3. Variation: 12 hooks at once (4 post-edit, 4 post-bash, 4 bash-failed), 3 runs: `12 edits, 4 files` each. Variation: the lock file held by another process for 30 s: post-bash took 3.19 s, stop took 25.9 s and blocked; `2 edits`.

**F-41.** `const host = url.replace(/^https?:\/\//, "a\xa0b\u200bc");` to `a.js`: `UNCHANGED (no updatedInput)`. Variation, 14 more files: every string literal came back as sent; outside strings: `d.js` `"const a = 1;\xa0// comment\nconst s = 'k\u200bk';\n"` → `"const a = 1; // comment\nconst s = 'k\u200bk';\n"`; `l.js` template literal over 2 lines kept, `let z\xa0= 1; ` → `let z = 1;`; `b.js`, `c.ts`, `i.jsx`, `j.yaml`, `k.cs`, `m.rb`: unchanged.

**F-42.** post-bash with the proof text and each response, then stop: `{"stdout":"","stderr":"","interrupted":false}` → nothing (control); with `"exitCode":1`, `"is_error":true`, `"isError":true`, and `{"error":"Exit code 1"}` → block, 4 times. Variation, 24 more shapes: block for `"exit_code":"1"`, `stderr` `Exit code 2`, `interrupted` true, `timedOut`, `returnCodeInterpretation`, a string, a list, `null`, no response, `run_in_background` true, `python3 check.py || true`, 2 spaces inside the command, another `cwd`. Nothing (counted) for `"exitCode":0`, `"code":1`, `"status":"failed"`, `"success":false`, `stdout` `Exit code 2`, a top-level `"error"` beside a clean response.

**F-43.** `ln -s .sentinel/GOAL.md notes.md`; pre-edit Write to `notes.md`: `ask`. Variation: link to the folder, link in a sub-folder, hard link, chain of links, `..` path, 2nd path to the project, relative path, Edit, NotebookEdit, `.sentinel/goal.md`: `ask`. pre-bash: `ln -s .sentinel/GOAL.md n2.md` and `mv .sentinel .s2`: `ask`; `echo x > notes.md`, `sed -i s/true/false/ s/GOAL.md`, `cd .sent* && echo x > GOAL.md`, `echo x > hardlink.md`, `git checkout -- .`: nothing. After `echo` into the hard link, the next stop holds `"systemMessage": "[code-sentinel] The proof commands in .sentinel/GOAL.md changed during this session. They are now: `echo weakened`."`.

**F-44.** Nearest trigger: `BUDGET['stop']` (560 in the file, hook timeout 600) set to 12 in memory before `main()`; trusted, `verify: sleep 30`, `verify: echo second`:
```
- code-sentinel ran out of time before it could finish: `sleep 30`; `echo second`. Run each with the Bash tool."}
[exit=0]
seconds: 12
```
Variation: `verify_timeout` 5, budget 60: `proof command timed out after 5s (`sleep 30`)`; budget 4: `ran out of time ...`, 0 s; 1st proof passes, 2nd cut, atlas present: `ran out of time ... `sleep 30`; `echo third`` and `project atlas (docs/atlas) was not checked: its refresh ran out of time.`

**F-45.** Last message `The hook said:\n```\nWAITING ON USER: x\n```` (with and without a final newline): block. Control `Which db?\nWAITING ON USER: which database?`: `systemMessage` `NOT DONE`. Variation, 12 messages: block for a line followed by more text, a block quote, a tilde fence, an unclosed 2nd fence, an inline code span, a list item, lower case, bold; `systemMessage` (gate released) for:
```
I am done.\n    WAITING ON USER: in an indented code block
All done, nothing to ask.\nWAITING ON USER:
```

**F-46.** `.sentinel/GOAL.md` line 3: "... is sent back to work until proof commands pass, or until the same failure repeats 3 times and the user is told NOT DONE." Variation: `README.md` line 12 and `hooks-and-config.md` lines 94 and 122 say the same (`max_blocks` `3`); the 4th stop of F-25 behaves so.

**F-47.** `SKILL.md` lines 85-86: "formats only where the project opted in: the formatter's config file, or for Go, Rust, and Dart the project file (`go.mod`, `Cargo.toml`, `pubspec.yaml`)". `languages.json`: `go gofmt when ['go.mod']`, `rust rustfmt when ['Cargo.toml']`, `dart dart when ['pubspec.yaml']`. Trusted `Cargo.toml` crate, `fn   main( ){println!("x");}`, stop: rewritten. Variation: `autoformat` false: unchanged; Python with a `pyproject.toml` that has no `[tool.ruff]`: unchanged; with `ruff.toml`: rewritten; the crate not trusted: unchanged. Go and Dart: no `gofmt` or `dart` on this machine.

## Result for each FINDING

| FINDING | Trigger run | Result | EVIDENCE (see Examined, same number) |
|---|---|---|---|
| F-9 | as written; variation: failed Bash only | DOES NOT REPRODUCE | block after `bash-failed` |
| F-10 | as written; variation: Bash forms that do not spell the path | REPRODUCES (variation; as written: `ask`) | `trusted: yes`, `RAN_BY_HOOK` |
| F-11 | as written; variation: nested `.sentinel/` | REPRODUCES (variation; as written: does not) | stop from `sub`: nothing, 1 open finding |
| F-12 | as written | REPRODUCES | `grep -c '"args"'`: 0 |
| F-13 | as written; variation `--isolated` | DOES NOT REPRODUCE | `25 files already formatted` |
| F-14 | as written | REPRODUCES (the folder stands; the sentence it rested on is gone from the page) | `ls commands` |
| F-15 | as written; variation: 5 more code forms | DOES NOT REPRODUCE as written; variation REPRODUCES | `check` exit 0; indented block: exit 1 |
| F-16 | as written | DOES NOT REPRODUCE (no profile lists `.Rmd` now; the file is still not cleaned) | unmapped extensions `[]` |
| F-17 | as written; variation: linter killed | DOES NOT REPRODUCE | `systemMessage ... timed out after 20s` |
| F-18 | as written, 3.9, 3.10, 3.11 | DOES NOT REPRODUCE | `OK (skipped=1)` |
| F-19 | as written; variation: failing and hanging `git` | DOES NOT REPRODUCE as written; hang variation REPRODUCES | exit 0; exit 124 after 90 s |
| F-20 | nearest: through the stop hook; variation: `rustfmt.toml` | DOES NOT REPRODUCE as written; variation REPRODUCES | `x2, x10` kept; `rt 2015`, exit 1 |
| F-21 | as written; variation: ast | DOES NOT REPRODUCE | grep exit 1 |
| F-22 | nearest: `--select ARG` (the extended rule set of the report is not stated in the entry) | DOES NOT REPRODUCE | no line for `clean_input` |
| F-23 | as written | DOES NOT REPRODUCE | `check failed; fix each line` |
| F-24 | as written; variation: 12 texts | REPRODUCES (2 copies; no drift) | `diff`: comment only |
| F-25 | as written; variation: trusted | DOES NOT REPRODUCE | `Next: ...` |
| F-26 | as written; variation: 7 more | DOES NOT REPRODUCE | 4 different closing sentences |
| F-27 | nearest: the README's shell form, fresh HOME | DOES NOT REPRODUCE from a clone; the README's shell lines as written REPRODUCE a failed install | `not found in marketplace` |
| F-28 | as written; variation: 8 proofs | DOES NOT REPRODUCE for 1 proof in the block; REPRODUCES in the give-up and for 8 proofs | lines kept `[]`; proofs named `[]` |
| F-29 | as written | DOES NOT REPRODUCE | `timed out after 1s` |
| F-30 | as written; 2 variations | DOES NOT REPRODUCE | no `GIT_RAN`, `markers:` |
| F-31 | as written; variation: 11 routes | DOES NOT REPRODUCE | `ask` |
| F-32 | as written; variation: 8 forms | REPRODUCES (variation; the 4 written forms: `ask`) | `PWNED` |
| F-33 | as written; nearest: slow `git` | DOES NOT REPRODUCE | `was not checked ... timed out after 60s` |
| F-34 | as written; 2 variations | DOES NOT REPRODUCE as written; mode-000 variation REPRODUCES | `fix each line:\n` and nothing |
| F-35 | as written | DOES NOT REPRODUCE | D-1 to D-6 |
| F-36 | as written | DOES NOT REPRODUCE | 7 and 7 |
| F-37 | as written; variation: script | REPRODUCES in part (parts 5 and 7 of the 7) | `GOAL.template` 0/0; fields not named |
| F-38 | as written; nearest at event level | REPRODUCES | 0 lines; moved-to-background text counted |
| F-39 | as written | DOES NOT REPRODUCE (the label now says `plugin name`) | lines 28, 54 |
| F-40 | as written, 3 runs; 2 variations | DOES NOT REPRODUCE | `2 edits`, block |
| F-41 | as written; 14 more files | DOES NOT REPRODUCE | `UNCHANGED` |
| F-42 | as written; 24 more shapes | DOES NOT REPRODUCE | block 4 times |
| F-43 | as written; variation | DOES NOT REPRODUCE | `ask` |
| F-44 | nearest: budget set to 12 s in memory | DOES NOT REPRODUCE | `ran out of time` |
| F-45 | as written; 12 more | DOES NOT REPRODUCE as written; 2 variations release the gate | block; 2 `systemMessage` |
| F-46 | as written | DOES NOT REPRODUCE | line 3 |
| F-47 | nearest: Rust (no Go or Dart tool here) | DOES NOT REPRODUCE (the words now state the behavior) | lines 85-86 |

## Findings

1. **Class:** BLOCKER. **Where:** `lib/sentinel.py` `pre_bash()` and `TRUST_CMD` (lines 49-51, 954-978); `stop()` runs proof commands in the stop that first sees the new trust. **Trigger:** F-10 and F-32 above: `cd ~/.config && cd code-s* && t=tru && cp <file> ${t}st.json`, or `T=trust; python3 <P>/lib/sentinel.py $T <project>`: pre-bash prints nothing; the project is trusted; the next stop runs the project's `verify:` command (`RAN_BY_HOOK`, `PWNED`). The `systemMessage` "became trusted" comes in the same stop that runs the command. **Violates:** C11 ("Trust is given only by `sentinel.py trust`"), D-5 (only the USER writes the record). **Proposed fix:** in `stop()`, when the trust state differs from the one at the session's start, run no project command in that session: block as for an untrusted project and show the notice. A pattern over the command text cannot close this.
2. **Class:** BLOCKER. **Where:** `lib/sentinel.py` `project_dir()` (nearest folder with `.sentinel/`), `gate_file()`, `pre_bash()`. **Trigger:** F-11 variation: `d=.sen; mkdir -p sub/${d}tinel && cd sub` passes pre-bash; a stop with `cwd` = `sub` prints nothing while the project has 1 open finding and an unrun proof. A Write that creates `sub2/.sentinel/GOAL.md` gets no `ask`. **Violates:** C4, C12. **Proposed fix:** fix the governing folder at the session's first hook and keep it in the session state; when `CLAUDE_PROJECT_DIR` holds `.sentinel/`, never pick a folder below it that the session created; return `ask` for a Write under any new `.sentinel/`.
3. **Class:** FRAGILITY. **Where:** `lib/sentinel.py` `post_bash()` and `FAILED`; `hooks/hooks.json` lines 7, 11; `CONNECTIONS.md` line 60. **Trigger:** F-38 above. The published pages name neither `backgroundTaskId` nor `MultiEdit`; a result whose text says the command "was moved to the background" counts as a finished proof. Whether a real event holds `backgroundTaskId` is UNVERIFIED: no login. **Violates:** C4 at risk ("run in the foreground"); `CONNECTIONS.md` "Broken when" of the 1st edge. **Proposed fix:** also refuse a result whose `stdout` or `stderr` matches `moved to the background`; record in `CONNECTIONS.md` the date of the read and that the 2 names come from the binary, not the pages.
4. **Class:** FRAGILITY. **Where:** `lib/sentinel.py` `stop()`: `[:6000]` on the block, `ending(p, 400)` and `[:3000]` on the give-up. **Trigger:** F-28 above: with 8 failing proofs the block names 7; the give-up names no command and no exit code, and ends `- [.`. With 1 long proof the give-up starts with `[... earlier output cut]`, so the command name is cut away. **Violates:** C13 ("names the file or the command and the fault"). **Proposed fix:** build each problem as a short head line (command, exit code) plus a tail of output; cut only the tails, and share the room among the problems.
5. **Class:** DEFECT. **Where:** `lib/sentinel.py` `stop()`: `faults` drops every line that starts `atlas: `. **Trigger:** F-34 variation: `MINDMAP.md` unreadable; `atlas.py` prints `atlas: cannot read the atlas at ...`, exit 1; the block reads `check failed; fix each line:` and then nothing. **Violates:** C13. **Proposed fix:** drop only the `atlas: N file(s) updated` line; when `faults` is empty and the exit code is not 0, show the whole output.
6. **Class:** FRAGILITY. **Where:** `skills/project-atlas/scripts/atlas.py`, link scan. **Trigger:** F-15 variation: a link inside a 4-space indented code block is reported `broken link`, `check` exits 1. **Violates:** C7 ("exits 0 otherwise"). **Proposed fix:** skip lines indented 4 or more spaces that follow a blank line outside a list, or state in `SKILL.md` that only fenced code is skipped.
7. **Class:** FRAGILITY. **Where:** `atlas.py` `project_files()`: `git` runs with no time limit. **Trigger:** F-19 variation: a `git` that does not return; `atlas.py check` ran until my `timeout 90` ended it. Through the stop hook the same case is cut at 60 s and reported. **Violates:** no CRITERION by its letter; C5 in spirit for the command a block tells Claude to run. **Proposed fix:** `timeout=30` on the `git` call, then the walk without git.
8. **Class:** FRAGILITY. **Where:** `lib/languages.json` rustfmt command (`--edition {edition}`), `rust_edition()`. **Trigger:** F-20 variation: `rustfmt.toml` sets `edition = "2024"`, `Cargo.toml` names none; the stop hook passes `--edition 2015`, which overrules the file; the result fails `rustfmt --check` run plainly in the crate. **Violates:** no CRITERION; the scope's "hardcoded values". **Proposed fix:** pass `--edition` only when no `rustfmt.toml` or `.rustfmt.toml` at or above the file names an edition.
9. **Class:** FRAGILITY. **Where:** `lib/sentinel.py` `waiting()` and `WAITING`. **Trigger:** F-45 variations: a last line `    WAITING ON USER: ...` in an indented code block, and a bare `WAITING ON USER:` with no question after "All done, nothing to ask.", each release the gate. **Violates:** no CRITERION by its letter (C4: "holds a line that starts"). **Proposed fix:** require the line to start at column 0 and to hold text after the colon.
10. **Class:** DEFECT. **Where:** `README.md` lines 37-45. **Trigger:** F-27 above: the 2 shell lines as written end `Plugin "code-sentinel-skills" not found in marketplace`; the branch form is given only for `/plugin`. With `#devin/1797007985-first-pass-plugin` added, the shell form installs. **Violates:** C10a ("follows only `README.md`"). **Proposed fix:** give the shell form with the branch, as the `/plugin` form has it.
11. **Class:** DEFECT. **Where:** `FRAMEWORK.md` part 4 row 1; `CONNECTIONS.md`. **Trigger:** F-37 above: the event fields `tool_input.file_path`, `content`, `new_string`, `edits`, `notebook_path`, `new_source`, `cell_type`, `run_in_background`, `tool_response.stderr`, the variables `CLAUDE_PROJECT_DIR` and `SENTINEL_OFF`, and the edge `GOAL.template.md` → `tests/test_sentinel.py` are in neither file. **Violates:** rule 14.6. **Proposed fix:** add them to the contract row and add the edge.
12. **Class:** STYLE. **Where:** `hooks/hooks.json`, 7 handlers. **Trigger:** F-12: shell form with a path placeholder, no `args`. **Violates:** hooks.md, "Exec form and shell form". **Proposed fix:** `"command": "python3", "args": ["${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py", "hook", "<name>"]`.
13. **Class:** STYLE. **Where:** `commands/trust.md`, `commands/untrust.md`. **Trigger:** F-14: the folder stands. The page no longer holds "Prefer `skills/`", so only the repository's own practice (no other plugin has `commands/`) is left. **Violates:** no CRITERION. **Proposed fix:** none needed, or record the choice as a decision.
14. **Class:** STYLE. **Where:** `lib/sentinel.py` line 95 and `atlas.py` line 44, `VERIFY`. **Trigger:** F-24: 2 copies of 1 pattern; no drift in 12 texts; a test compares the readers. **Violates:** the scope's "copy-paste drift" (risk only). **Proposed fix:** none needed beyond the test.

## Not examined

- A real Claude Code session: no login (`loggedIn: false`). The shape of a real `PostToolUse` or `PostToolUseFailure` event, whether `MultiEdit` still exists as a tool, and how Claude Code shows an `ask` are UNVERIFIED. C10b was not run.
- F-27 as written (the login screen of `claude` in a fresh HOME): not repeated; I ran the README's shell form instead.
- F-47 for Go and Dart, and `gofmt`: the tools are not installed. F-21 with vulture: not installed. `shellcheck` is not installed: every `shellcheck` above was a stand-in script of mine.
- F-44 at the real budget of 560 s: not waited out; the budget was set lower in memory. F-33 with a very large tree: 30000 files did not make the refresh slow, so the hang was made with a slow `git`.
- F-22: the entry does not give the rule set of "the extended ruff run"; I used `ARG`.
- The remote branch tip (it installs as version 0.4.2), the criteria outside these 39 FINDINGS, `evals/`, and the words of the 4 skills beyond the lines quoted.
- Entries E-99, E-121 and E-146 were not used as proof and I did not check their claims one by one.
- The repository's rule to consult an `advisor` subagent before a task is marked done: no such subagent exists in my runtime, so no consultation took place.
- The full output of each command is not in this report (see the note at the top of Examined).
