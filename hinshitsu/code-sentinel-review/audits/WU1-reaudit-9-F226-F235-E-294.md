identifier: devin-0c48d22f17b6472ca2963f12c53ea1ee

## Scope received

# Role scope — Ninth re-audit of FINDINGS F-226 to F-235

You are an AUDITOR in a hinshitsu run (rule 14.3(a)). You hold 1 role: you re-run the trigger of each of the FINDINGS named below on the DELIVERABLE as it is now, and you report for each whether it still reproduces, by the trigger as written and by 1 or more variations of your own. You did not raise these FINDINGS and you did not build or repair this work.

## Filled in by the ORCHESTRATOR

- DELIVERABLE: the plugin in `plugins/code-sentinel-skills/`.
- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `afa3b3b96a93700bcc5a478870655e3304a2f039`. Check out that commit and state it in your report. The repairs are in `e02f495` (parent `7e9f544`) and `afa3b3b` (parent `fe30d21`; its code parent is `e02f495`).
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`. Read entries E-290 to E-293 of `AUDIT-LOG.md`. The triggers of F-230 to F-235 are in `audits/WU1-reaudit-8-F210-F225-E-289.md` (sections Findings and Examined). The triggers of F-226 to F-228 are in E-290 (Cursor Security Reviewer comments on PR #69: `gh api repos/CatCorner22/Claude_Skills_2/pulls/comments/<id>` for 4919069356, 4919069334, 4919069350).
- Install `ruff` and PyYAML (`pip install ruff pyyaml`), and if you can `shellcheck` and Node; report their versions.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub. Aim to finish within about 45 minutes; stay in scope.
- The FINDINGS: F-226, F-227, F-228 (E-290) and F-230 to F-235 (E-292). The builder's plans are the `TRACE` entries E-291 and E-293; do not take them as proof.
- Accepted by the USER — do not report: the 5 limits of E-223 (Bash that hides its words or changes the plugin's own state files, among them F-229; F-49, F-75, F-14, F-24) and the 4 of E-286 (F-208 and F-209, placeholder forms that pass; F-217, inline `$...$` math; F-222, a bare `# ...` comment is refused). For each, judge only whether the README sentence about it is true and complete.
- Attack each repair for a fault it brought in: secrets split by each `INVISIBLE` character and by several at once, in strings and comments, and a sound text with an invisible character next to a word that looks like a key prefix (must not be refused); formatters at Stop on symlinks that point out of the project and on paths with `..`; a `.sentinel/` owned by this user above the project (still governs) and the `os.lstat` error path; the parser-memory fallback (trailing spaces inside a multi-line string must stay; CRLF files; a Python Edit, not only a Write); Hangul fillers next to Hangul letters used as identifiers in Python and JavaScript (`안\u3164 = 1`), fillers in JSX attributes and text, and `</` in JavaScript that is a real regex or division; lone carriage returns in each code profile, inside strings, comments and uncertain spans, and in a CRLF file; atlas links with `..` after existing, missing and symlinked folders, URL-encoded and with a fragment, and the speed of `check` on 40,000 such links. Time the `pre-edit` hook on 400 KB and more of hostile text and report any run over 5 seconds.
- Tests: the tests that `e02f495` and `afa3b3b` added or changed in `tests/test_sentinel.py` (classes `NinthAudit`, `TenthAudit`, `DocsAudit`, and the changes to `EighthAudit`). Run each at the commit under review and against its parent code (that commit's parent `lib/` and `skills/project-atlas/scripts/atlas.py`, or for `DocsAudit` the parent of each doc repair as the test names it, with the test file under review; give each test a time limit). Report by name which fail at the parent and which do not (C9). Run the whole suite 2 times.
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

The deliverable was checked in scratch checkout `/home/ubuntu/audit9/wt`, detached at commit `afa3b3b96a93700bcc5a478870655e3304a2f039`. The repository checkout and run folder were not modified. Full command logs are saved beside this report under `/home/ubuntu/audit9/`; very long repeated outputs are trimmed below with the log named.

### Repository, versions, and source evidence

```text
$ git -C /home/ubuntu/audit9/wt rev-parse HEAD
afa3b3b96a93700bcc5a478870655e3304a2f039
$ python3 --version
Python 3.12.16
$ node --version
v22.24.0
$ ruff --version
ruff 0.17.7
$ python3 -c 'import yaml; print(yaml.__version__)'
6.0.4
$ shellcheck --version
ShellCheck - 0.11.0
$ claude --version
2.1.346 (Claude Code)
```

Installed `ruff`, PyYAML was already installed, and installed `shellcheck-py`. The three requested comments were fetched with:

```text
timeout 15s gh api repos/CatCorner22/Claude_Skills_2/pulls/comments/4919069356 --jq ...
4919069356
plugins/code-sentinel-skills/lib/sentinel.py
[secret split by invisible character; cleanup lands the secret]
RC=0
timeout 15s gh api repos/CatCorner22/Claude_Skills_2/pulls/comments/4919069334 --jq ...
4919069334
plugins/code-sentinel-skills/lib/sentinel.py
[absolute/out-of-project path is formatted at Stop]
RC=0
timeout 15s gh api repos/CatCorner22/Claude_Skills_2/pulls/comments/4919069350 --jq ...
4919069350
plugins/code-sentinel-skills/lib/sentinel.py
[parent .sentinel from another user governs and can supply proofs]
RC=0
```
The complete filtered comment outputs are in `metadata.log`.

The scope sources were read: `GLOSSARY.md`, E-290 through E-293 in `AUDIT-LOG.md`, and the findings/examined sections of `audits/WU1-reaudit-8-F210-F225-E-289.md`. The three comment IDs above are the E-290 sources. The relevant code read in full included `clean`, `same_meaning`, `protected`, `hard_violations`, `format_files`, `project_dir`, `atlas.scan`, and the changed test classes.

### Tests and C9

The complete parent/commit named-test matrix is `matrix.log`. The reviewed commit results were all zero:

```text
afa3b3b:
NinthAudit.test_secret_split_by_zero_width_space_is_denied RC=0
NinthAudit.test_stop_does_not_format_files_outside_the_project RC=0
NinthAudit.test_foreign_owned_sentinel_folder_does_not_govern RC=0
TenthAudit parser-memory, Hangul, regex/string, lone-CR, and atlas tests: RC=0
SeventhAudit.test_python_parser_memory_error_keeps_only_safe_whitespace_cleanup RC=0
DocsAudit F216, F218, F219, F223 tests: RC=0
```

C9 parent runs, using the under-review test file against each parent code tree, gave the required red/green evidence:

```text
7e9f544: EighthAudit stop-path RC=0; EighthAudit JSX filler RC=1
fe30d21: EighthAudit stop-path RC=0; EighthAudit JSX filler RC=1
fe30d21: all five TenthAudit tests RC=1; SeventhAudit parser-memory RC=1
d3bb719 (parent of the documentation repair): DocsAudit F216, F218, F219, F223 RC=1
0655a47 (parent of the hooks-reference repair): DocsAudit E287 RC=1
```
The exact failure traces and commands, each bounded by a 30-second timeout, are in `matrix.log`. The stop-path test passing at the parent is correctly reported as not a newly introduced fault.

The whole suite was run twice, each under `timeout 400s`:

```text
=== 1 timeout 400s python3 tests/test_sentinel.py ===
Ran 361 tests in 196.392s
OK
RC=0
=== 2 timeout 400s python3 tests/test_sentinel.py ===
Ran 361 tests in 200.140s
OK
RC=0
```

The six C9 command groups were each run twice with a 120-second timeout per command:

```text
ruff check plugins/code-sentinel-skills                 RC=0 (both)
atlas.py check .                                       RC=0 (both)
claude plugin validate plugins/code-sentinel-skills    RC=0 (both; 1 author warning)
bash scripts/validate.sh                               RC=0 (both)
python3 scripts/gen-catalog.py && git diff --exit-code docs/ RC=0 (both)
```
Ruff printed `All checks passed!`. Claude printed `✔ Validation passed with warnings` and one author-information warning. The validator printed `== Summary: 0 error(s), 0 warning(s), 26 note(s) ==`. Catalog generation printed `Wrote docs/SKILLS.md and docs/INDEX.md — 84 skills across 15 plugins.` Full output is `c9.log`.

### Trigger and variation replays

The exact triggers and variations were run by `replay.py`, `corroborate.py` and `extra.py`, each command bounded by 60–240 seconds. Full outputs are `replay.log`, `corroborate.log`, and `extra.log`.

- F-226: split `AKIA\u200bABCDEFGHIJKLMNOP` in Python code and comment was denied. A matrix of every character in `INVISIBLE` (and all invisible characters together), in both comments and strings, also produced the secret violation. A benign `AKIA\u200b` short label was cleaned without denial.
- F-227: exact outside-project file was unchanged. Symlink alias and `sub/../local.py` in-project paths were positive controls; `format_files` dispatched only in-project candidates. An outside symlink target and an outside `.. ` path were skipped.
- F-228: foreign-owned parent `.sentinel` was ignored; a same-user parent `.sentinel` governed. The injected `os.lstat` permission-error path was executed and retained the existing governing-folder behavior.
- F-230: 1.12 MB, 1.44 MB and 1.60 MB hostile Python writes, multiline-string trailing spaces, CRLF, and Python Edit all completed in 0.86–1.21 seconds; trailing spaces outside strings were removed and string contents stayed. Context said the parser-memory fallback was used.
- F-231: Hangul JSX text adjacent to Hangul letters, nested TSX text, and quoted JSX attributes were accepted; ordinary filler identifiers were denied. Variations `안\u3164 = 1`, `let 안\u3164 = 1`, and JSX text `안 \u3164 하`/ `a\u3164b` were denied or accepted as recorded below.
- F-232: the exact regex and string-plus-regex cases were accepted and `node --check -` exited 0. A real `</\u3164/` regex form was denied although Node syntax check exited 0.
- F-233: a lone CR between ordinary JavaScript statements converted, CRLF disk style was preserved, Go raw-string CR and uncertain-span CR stayed. A CR in a comment caused a later NBSP inside a JavaScript string to become ASCII space; Python comment CR was left unchanged.
- F-234: `gone/../x.md` was rejected by both refresh and check. Encoded missing folders and dangling symlink cases were rejected. Existing-folder, encoded-existing-folder, and in-project symlink cases passed. 40,000 distinct links completed refresh in 4.270 seconds and reported broken links; check was then run and rejected the broken set.
- Pre-edit timing on hostile 420 KB, 840 KB and 425 KB texts was 0.153–0.914 seconds, all below 5 seconds. The 1.60 MB parser-memory trigger was 1.205 seconds.
- The atlas 40,000-link run did not exceed the requested timing observation; the recorded refresh was 4.270 seconds and returned the expected broken-link diagnostics.

### README and accepted-limit checks

The README wording for accepted E-223/E-286 limits was read and exercised where practical. Markdown/HTML invisible data, direction marks in comments/strings, TODO and ordinary prose comments passed; bare `# ...` was denied; inline `/* ... */` after code passed. The relevant output is in `extra.log`. The scope-required advisor consultation was attempted, but Claude reported exactly `Not logged in · Please run /login`; no advisor verdict was available.

## Result for each FINDING

| FINDING | Trigger run | Result | EVIDENCE |
|---|---|---|---|
| F-226 | Split `AKIA\u200bABCDEFGHIJKLMNOP` in Python string and comment | DOES NOT REPRODUCE | `replay.log`: both `permissionDecision=deny`; invisible-character matrix in `controls.log` denied every split-secret case. |
| F-227 | Trusted Stop with an absolute outside-project file in touched state | DOES NOT REPRODUCE | NinthAudit test RC=0; `NinthAudit.test_stop_does_not_format_files_outside_the_project`; boundary variations in `extra.log` left outside bytes `x=1\\n`. |
| F-228 | Parent foreign-owned `.sentinel` governs a child checkout | DOES NOT REPRODUCE | NinthAudit test RC=0; foreign owner is skipped. Same-user parent governs as intended; lstat error path was observed in `corroborate.log`. |
| F-230 | Large hostile Python text with trailing spaces/tabs, parser-memory fallback | DOES NOT REPRODUCE | TenthAudit and SeventhAudit RC=0; replay outputs show `expected text equal: True` for 1.12–1.60 MB, multiline, CRLF, and Edit. |
| F-231 | JSX/TSX text and attribute fillers; Python/JavaScript filler identifier | REPRODUCES (variation) | Exact text/attribute and ordinary identifier cases pass, but `replay.log` shows `안\\u3164 = 1` and `let 안\\u3164 = 1` with `decision: None`; JSX text `안 \\u3164 하` and `a\\u3164b` are denied. |
| F-232 | Filler in JavaScript regex and string on regex line | REPRODUCES (variation) | Exact cases pass, but `extra.log` shows `const less = 1</\\u3164/.test("x");` denied while `node --check -` exits 0. |
| F-233 | Lone CR in ordinary code, strings, comments, uncertain spans, and CRLF file | REPRODUCES (variation) | Ordinary/CRLF/raw/uncertain exact cases pass. `replay.log` shows Python comment CR unchanged and JavaScript comment CR changing the NBSP inside a later string to ASCII space; code-point Node outputs were `[97, 160, 98]` before and `[97, 32, 98]` after the cleaned output. |
| F-234 | Missing directory followed by `.. ` to an existing atlas target | DOES NOT REPRODUCE | Refresh/check both exit 1 with `PAGE.md:1: broken link -> gone/../x.md`; encoded missing and dangling symlink variations also fail as broken. |
| F-235 | Parent-failing tests for F-216/F-218/F-219/F-223 and E-287 documentation repairs | DOES NOT REPRODUCE | DocsAudit tests all RC=0 at afa3b3b; corresponding parent runs RC=1 in `matrix.log`. |

## Findings

1. **Class: BLOCKER. Where:** `plugins/code-sentinel-skills/lib/sentinel.py`, `hard_violations` Hangul filler adjacency condition. **Trigger:** Write Python `안\\u3164 = 1\\n` or JavaScript `let 안\\u3164 = 1;\\n`. Both parse (Python AST and Node syntax check), but pre-edit returns no denial. A second variation is JSX text `<p>안 \\u3164 하</p>` or `<p>a\\u3164b</p>`, which is denied despite being text. **Violates:** C2 sound-text requirement and the requested Hangul identifier/text behavior. **Proposed fix:** distinguish an identifier containing Hangul letters plus a filler from prose/JSX text; never exempt a filler merely because a neighboring character is Hangul. Keep JSX text and attributes data, while denying filler in identifier tokens. Add tests that fail at `afa3b3b` for both identifier forms and benign JSX text.

2. **Class: BLOCKER. Where:** `plugins/code-sentinel-skills/lib/sentinel.py`, JavaScript regex recognition/protection. **Trigger:** Write `const less = 1</\\u3164/.test("x");\\n`; Node `--check -` exits 0, but pre-edit denies it as an invisible Hangul filler. **Violates:** C2 (does not refuse sound text) and the explicit `</` real-regex requirement. **Proposed fix:** handle `/` that is a regex literal after a comparison expression, including the `</` adjacency, without treating the regex body as an identifier. Add a regression test with Node syntax evidence.

3. **Class: BLOCKER. Where:** `plugins/code-sentinel-skills/lib/sentinel.py`, lone-CR conversion before comment/string masking. **Trigger:** Write JavaScript `// comment\\rconst label = "a\\u00a0b";\\n`. The hook converts CR but also changes NBSP code point 160 inside the string to space 32. A Python variation `# comment\\rlabel = "a\\u00a0b"  \\n` leaves the lone CR and trailing spaces unchanged. **Violates:** C1 (string contents must not change; lone CR outside strings must be handled). **Proposed fix:** treat CR as a line boundary when building comment/string protection, then convert only the unprotected CR; preserve protected NBSP and perform trailing-space cleanup according to the profile. Add JavaScript and Python comment-CR tests.

4. **Class: BLOCKER. Where:** `plugins/code-sentinel-skills/tests/test_sentinel.py` and C9 evidence. **Trigger:** The repaired tests do not cover the three variations above, so the under-review suite is green while these sound-text and string-corruption cases fail. **Violates:** C9’s requirement that every confirmed repaired fault has a parent-failing test, and leaves the new regressions unguarded. **Proposed fix:** add parent-failing tests for Hangul-letter identifiers and JSX prose, `</` regex, and CR-in-comment preservation/conversion; rerun the parent matrix and both suites.

## Not examined

- **UNVERIFIED — live C10b:** Claude was not logged in; advisor/interactive live-session output could not be obtained. The CLI hook commands and `docs/LIVE-CHECK.md` were read, but no logged-in Claude Code session was run.
- **UNVERIFIED — full C8 prose/URL audit:** only the findings’ README/accepted-limit text and touched documentation were checked, not every sentence and external URL.
- **UNVERIFIED — C14 concurrent 40-hook stress:** the full suite ran, but I did not separately launch the requested independent 40-process stress run.
- **UNVERIFIED — every malformed input/config case in C5 and every C3 language correctness case:** outside this re-audit’s named trigger/variation work.
- **UNVERIFIED — shellcheck on every shell artifact:** ShellCheck was installed and its version recorded; no repository-wide ShellCheck command was specified in the scope and none was run.
- **UNVERIFIED — advisor verdict:** the consultation command returned `Not logged in · Please run /login`.
- No files in the deliverable, GitHub repository, or run folder were modified. The only created files are scratch logs, scripts, and this report under `/home/ubuntu/audit9`. No commit, push, or pull request was made.
