identifier: devin-898f9b499c9443ddac8db306bf66580e (https://app.devin.ai/sessions/898f9b499c9443ddac8db306bf66580e)

# WU-1 re-audit of FINDINGS F-48 to F-92 — code-sentinel-skills at 1fd293b

## Scope received

> # Role scope — Re-audit of FINDINGS F-48 to F-92
>
> You are an AUDITOR in a hinshitsu run (rule 14.3(a)). You hold 1 role: you re-run the trigger of each of 45 FINDINGS on the DELIVERABLE as it is now, and you report for each whether it still reproduces. You did not raise these FINDINGS and you did not build or repair this work.
>
> ## Filled in by the ORCHESTRATOR
>
> - DELIVERABLE: the plugin in `plugins/code-sentinel-skills/`.
> - Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `1fd293b8bd9b7435bc9cff4dd77b7ffd8e7da7fe`; later commits on the branch change only the RUN FOLDER. State in your report the commit you checked out.
> - RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/GLOSSARY.md" live="true"/>.
> - Install `ruff` and PyYAML (`pip install ruff pyyaml`) and report their versions.
> - Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub.
> - The 45 FINDINGS: entries E-100 to E-145 of <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/AUDIT-LOG.md" live="true"/> (F-48 to F-92). Each entry holds its trigger, cut short; the full trigger is in the report the entry names: `audits/WU1-correctness-E-54.md` (F-48 to F-68) and <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/audits/WU1-adversarial-E-55.md" live="true"/> (F-69 to F-92). In those 2 reports, examine the plugin at the commit under review, not the folders `version-1` and `version-2`. Those reports were written against older commits. The builder's account of the repairs is in the `TRACE` entries E-99, E-121 and E-146; do not take it as proof. Entry E-146 names FINDINGS that the builder did not repair; run their triggers too and report what you see.
> - CRITERIA, word for word from entry E-47:
>
> All paths are under `plugins/code-sentinel-skills/` unless they start with another folder. "The hook" means `python3 lib/sentinel.py hook <name>` fed 1 JSON event on standard input. "Trusted" has the meaning of D-5 (E-41). This entry replaces the text of E-18.
>
> - C1. The `pre-edit` hook cleans a Write, Edit or MultiEdit before it lands. In a file with a language profile other than Markdown it removes trailing spaces and tabs, invisible characters and non-breaking spaces, carriage returns (unless the file on disk uses them) and, on a Write, runs of 4 or more newlines, and it sets exactly 1 final newline. In Markdown it does the same except that it keeps trailing spaces. It changes no character inside a string literal, whether the string is on 1 line or spans lines; where it cannot tell whether a character is inside a string, it changes nothing on that line. An invisible character outside a string, on a line that also holds a string, is removed. It returns the whole tool input with every field it did not change. It changes nothing in a file with no language profile. Test: `python3 tests/test_sentinel.py`, and the adversarial tester feeds the hook events of its own, among them the RED CELL's T5 and T7.
> - C2. The `pre-edit` hook refuses, with `permissionDecision` `deny`, a Write, Edit, MultiEdit or NotebookEdit that holds a private key, an access key or token of the 6 kinds in `lib/sentinel.py` `SECRETS`, a bidirectional control character, or (in a file with a language profile other than Markdown) a merge-conflict marker or a placeholder for omitted code. It does not refuse sound text: on a corpus of 20 or more sound files that the adversarial tester builds (docstring headings underlined with equals signs, test fixtures, this plugin's own source and tests), it refuses 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester's corpus.
> - C3. The `post-edit` hook returns `decision` `block` with the file, the line and the message of every syntax error, and of every lint finding that the file did not have before the session's first edit to it; it returns nothing for an edit that adds no fault. Test: `python3 tests/test_sentinel.py`, and the correctness auditor runs the hook on files of its own in Python, JavaScript, JSON, YAML, TOML and shell.
> - C4. After any Write, Edit, MultiEdit or Bash command in the session, the `stop` hook returns `decision` `block` until every `verify:` command of `.sentinel/GOAL.md` has exited 0 after the last such event. A run counts only when the hook ran the command itself (trusted project), or when the `post-bash` event shows the same command text, run in the foreground, with a response that reports no error and no interruption. The hook returns nothing when the session made no edit and ran no Bash command. (The next 2 sentences depend on the USER's answers to questions 3 and 4.) After `max_blocks` identical blocks in a row, 3 unless the USER's own configuration says otherwise and never less than 1, the hook stops blocking and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. When Claude's last message holds a line that starts `WAITING ON USER:`, the hook does not block and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T1, T2 and T3; the correctness auditor runs the sequence edit, stop, fix, stop by hand.
> - C5. No hook stops the session by its own fault, and none fails silently. On standard input that is empty, not JSON, or JSON that lacks a field, on a `.sentinel/config.json` that is missing, not JSON, not an object or holds a value of the wrong type, on a file that is missing, binary, empty or larger than 5 megabytes, each hook exits 0 or 1, never 2, and prints no partial JSON. Each hook ends before the timeout that `hooks/hooks.json` sets for it: the `stop` hook gives all its proof commands, formatters and the atlas refresh 1 shared budget that is 30 seconds or more below its timeout, and when the budget runs out it returns `decision` `block` with the words `ran out of time` and the commands not run. Test: `python3 tests/test_sentinel.py` with a test for the RED CELL's T10 at a small scale; the adversarial tester runs each input case and records the exit code, the output and the time.
> - C6. `lib/languages.json` holds 29 profiles, and each has 1 or more strengths, weaknesses, guardrails and source URLs; `skills/language-guardrails/references/languages.md` equals the output of `python3 lib/sentinel.py langs --markdown`. Test: the correctness auditor runs the command and `diff`, and counts the fields with a script.
> - C7. `skills/project-atlas/scripts/atlas.py init` creates `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md` and `assets/` and changes no text that exists; `refresh` rewrites only the text between the generated marks; `check` exits 1 on a stale block, a broken relative link, a missing image, a footnote that is defined and not used, and a footnote that is used and not defined, and exits 0 otherwise; the index lists every document, heading, image, URL and footnote of the atlas; `atlas.py` and `lib/sentinel.py` read the same `verify:` commands from 1 `.sentinel/GOAL.md`. Test: `python3 tests/test_sentinel.py`, with a test that feeds both readers `skills/end-in-mind/assets/GOAL.template.md`; the adversarial tester builds atlases of its own.
> - C8. Every sentence in `README.md`, the 4 `SKILL.md` files, their `references/` files, `.sentinel/GOAL.md` and `docs/atlas/REFERENCE.md` that states what the plugin does is true of the code at the commit under review; every relative link resolves; no outside URL answers with status 404 or 410 or names a host that does not resolve, and the status of each URL is recorded. Test: the framework-drift auditor checks each sentence against the code, and the forensic auditor runs a link check and saves its output.
> - C9. At the final commit these 6 commands exit 0, 2 times each with the same result: `python3 tests/test_sentinel.py`; `ruff check plugins/code-sentinel-skills`; `python3 skills/project-atlas/scripts/atlas.py check .` (run in `plugins/code-sentinel-skills`); `claude plugin validate plugins/code-sentinel-skills`; `bash scripts/validate.sh`; `python3 scripts/gen-catalog.py` followed by `git diff --exit-code docs/`. Every fault this run confirms and repairs has a test that fails at the parent commit of the repair. Test: the correctness auditor runs each command 2 times, and runs each new test against the parent commit of its repair and saves the failing output.
> - C10a. With an empty home folder and no Claude login, a RECIPIENT who follows only `README.md` adds the marketplace from a clone of the branch, installs `code-sentinel-skills`, and the installed copy's hooks answer the 3 events (a Write with a trailing space, a Write with a syntax error, a stop with a failing proof) as C1, C3 and C4 state. `README.md` states: the branch to install from before the merge; that the hooks need `python3` 3.8 or later on the PATH and what happens without it; where to set `SENTINEL_OFF=1`; that edits made through the Bash tool are not checked one by one; how to trust and untrust a project; which parts work in Claude.ai. Each step of a `SKILL.md` that needs the plugin's files says "Claude Code only". Test: the recipient-experience auditor performs each step and saves the output.
> - C10b. `docs/LIVE-CHECK.md` lists the steps of a check in a real Claude Code session: the text to type and what the USER must see, for cleanup, a syntax block, the stop gate, the trust step, and a proof run in the background. Test: a run of the steps in a logged-in session with the output saved; without a login in the run, C10b is UNVERIFIED and the delivery report says so.
> - C11. In a project that is not trusted, no hook executes a file or command that the project supplies: no `verify:` command, no tool under the project's `node_modules/.bin`, no formatter. The `stop` hook then blocks, quotes each proof command, and tells Claude to run it through the Bash tool. Trust is given only by `sentinel.py trust`, is stored outside the project, and ends when a `verify:` line is added, removed or changed. `sentinel.py status` shows whether the project is trusted and for which commands; `sentinel.py untrust` removes the trust. (This CRITERION depends on the USER's answer to question 2.) Test: `python3 tests/test_sentinel.py`, with tests in which a `verify:` command, a `node_modules/.bin/ruff` and a formatter each write a marker file, and the file does not exist after `pre-edit`, `post-edit` and `stop` in a project that is not trusted.
> - C12. No file in the project loosens the gate without the USER seeing it. For a Write, Edit or MultiEdit to `.sentinel/GOAL.md` or `.sentinel/config.json` the `pre-edit` hook returns `permissionDecision` `ask`, so that Claude Code asks the USER. A `max_blocks` below 1 is read as 1. When the `verify:` commands differ from those at the session's start, the `stop` hook's next output holds a `systemMessage` that names the change. The `session-start` hook presents the goal text as data from a project file, and does not inject it for a project that is not trusted. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T4.
> - C13. Every deny, block and give-up message starts with `[code-sentinel]`, names the file or the command and the fault, and states the next action. Test: the recipient-experience auditor reads each message that the tests and its own runs produce.
> - C14. Hooks of 1 session that run at the same time lose no edit, lose no file from the session state and do not crash: 40 `post-edit` hooks started together on 40 files record 40 edits and 40 files, and each exits 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester repeats it.
> - The parts of C4 and C11 that E-42 marks as depending on the answers to questions 2, 3 and 4 stand as written: the USER answered trust, release and allow (E-46).
>
>
> ## Your job
>
> For each of F-48 to F-92: run its trigger, as written, against the commit under review, in a scratch folder outside the checkout. Where the interface changed so that the trigger cannot run as written (a renamed function, a new required field), run the nearest trigger that tests the same fault and say what you changed. Then try 1 variation of your own that attacks the same fault from another side.
>
> ## Report
>
> 1. First line: the identifier that your runtime gave this run (session ID). If you cannot read it, write `identifier: not visible to me`.
> 2. `## Scope received` — this scope, word for word.
> 3. `## Examined` — each command you ran with its complete output.
> 4. `## Result for each FINDING` — a table: FINDING, the trigger you ran, `REPRODUCES` or `DOES NOT REPRODUCE`, the EVIDENCE (command and output).
> 5. `## Findings` — each new fault you met, numbered: **Class** (BLOCKER, DEFECT, FRAGILITY or STYLE, as <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/GLOSSARY.md" live="true"/> defines them); **Where**; **Trigger**; **Violates**; **Proposed fix**. A FINDING that still reproduces is listed here too.
> 6. `## Not examined`.
>
> ## Limits
>
> - Do not change the DELIVERABLE or any file in the RUN FOLDER.
> - Report what you observed. Do not report a check that you did not run. A check that you cannot run is UNVERIFIED, with the reason.
> - Do not soften a result because the work is far along.

## Examined

Commit checked out: `b912f4d9be606e8e61b8866528910b0784a42620` (tip of `devin/1797007985-first-pass-plugin`). Code under review: `1fd293b8bd9b7435bc9cff4dd77b7ffd8e7da7fe`, copied with `git archive 1fd293b | tar -x -C /home/ubuntu/scratch/s7`. `git diff 1fd293b HEAD -- plugins/code-sentinel-skills` prints 0 lines. Every run used the copy in `/home/ubuntu/scratch/s7`, outside the checkout. `git status --short` in the checkout is empty at the end.

Tools: `pip install ruff pyyaml` → ruff 0.17.7, PyYAML 6.0.4. Python 3.12.16, Node v22.24.0, git 2.56.1, Claude Code 2.1.346 (no login). shellcheck: none at first; `pip install shellcheck-py` (0.11.0) before step 8, so steps 8 to 18 ran with shellcheck on the PATH.

Deviation from the report form: the complete output of all commands is 165 KB and the harness sources are 100 KB. This report holds each command and its decisive output lines; `…` marks a cut. The complete files are on the audit machine in `/home/ubuntu/scratch/s7/probe/` (`*.py` and `out_*.txt`). I did not add them to the repository, because the scope forbids changing any file.

Harness: `hx.py` runs `python3 lib/sentinel.py hook <name>` with 1 JSON event on standard input, in a new project folder with its own empty `HOME` for each case. "Variation" marks a trigger of my own.

| # | Command | What it ran | Decisive output |
|---|---|---|---|
| 1 | `python3 tests/test_sentinel.py` (2 times, no shellcheck) | the plugin's suite | `Ran 87 tests in 45.399s OK`, `Ran 87 tests in 44.829s OK`, exit 0 and 0 |
| 2 | `python3 a.py` | F-48, F-49, 30 string variations | 9 F-48 forms: no `updatedInput`. `a.md` → `'x = 1 \t\nna\u200bme\xa0= 2\n\n\ny = 3\n'`. `d.html` → `'<p>a\u200bb\xa0c</p>\n'` |
| 3 | `python3 b.py`, `python3 b2.py` | F-50, F-51, F-67, C1 line-with-string | `c1.py`, `c3.sql`, `c11.c`, `c13.rb`: `permissionDecision=deny … placeholder instead of real code`. Own `tests/test_sentinel.py`: `deny … possible private key (line 1022 of the new text)`. `'x\u200b = "a"\n'`: no `updatedInput` |
| 4 | `python3 c.py`, `python3 c2.py` (c2 alone on the machine) | F-52, F-72, size variations | `big.py` 5.6 MB: 1.0 s, 1.0 s. `big.yaml`: 0.1 s, 0.1 s. `"\n"*80000`: 0.1 s. `u11.js` = `"/ "*950000`: `exit=0 time=30.6s`, `time=29.0s`. `u5.yaml` 1.99 MB: 18.7 s, 18.9 s |
| 5 | `python3 d.py` | F-53, F-56, F-80, 28 `verify:` variations | `S=trust; python3 lib/sentinel.py $S .` → `(no output)`. `- verify : \`false\`` → `proof commands: none`, stop `(no output)` |
| 6 | `python3 e.py` | F-57, F-58, F-77, F-78, F-79, F-81, F-82 | `time.time()` proof: `['block','block','block','NOT DONE',…]`. All 10 error shapes → `BLOCK`. `{"stdout": null}` → `NOTHING (counted as proof)` |
| 7 | `python3 f.py`, `python3 g.py` | F-60, F-62, F-83, F-84, F-85, F-86 | state file Write → `ask`. `MARK` holds only `git status --porcelain=v1 …` (this machine's watcher). `sub/.sentinel/GOAL.md` → `permissionDecision=None` |
| 8 | `python3 h.py` | F-59, F-61, F-74, F-87 | `has 20 new problem(s) … - and 8 more, not shown`. `hook STOP`: `exit=1 … unknown hook` |
| 9 | `python3 i.py` | F-73, 24 standard-input cases × 7 hooks, 10 file cases | 3 F-73 cases: every hook exit 0, key still `deny`, stop `block`. 168 standard-input runs: exit 0 or 1, never 2, no partial JSON |
| 10 | `python3 j.py` | F-75, F-76, variations | 5 tool forms `deny`. U+200E inside a string: `allowed`. `'\ufeff<<<<<<< HEAD\nx = 1\n'` → `changed:'<<<<<<< HEAD\nx = 1\n'` |
| 11 | `python3 k.py` | F-70, F-71, 57 string forms, 48 code points | 6 F-70 forms: no character inside a string changed. `b2.rb`, `b2.sh`, `b.swift`: changed inside a string |
| 12 | `python3 l.py` | F-55, F-88, F-89, C14 variations | `exits=[0] edits=40 files=40` (2 runs). `edits=11 files=11` (2 runs). SIGTERM: `(none running)` |
| 13 | `python3 tests/test_sentinel.py` (3 times, with shellcheck) | F-54 | `Ran 87 tests … FAILED (failures=1)`, exit 1, 3 of 3 |
| 14 | `ruff check <plugin> --no-cache`; `ruff format --check <plugin> --no-cache`; `python3 skills/project-atlas/scripts/atlas.py check .` (2 times each) | F-68 | `All checks passed!` exit 0; `25 files already formatted` exit 0; atlas check exit 0; the same 2 times |
| 15 | `python3 lib/sentinel.py langs --markdown \| diff - skills/language-guardrails/references/languages.md` | C6, F-61 | no difference, exit 0 |
| 16 | `python3 n.py` | F-63, F-64, F-65, F-66 | `footnote [^b] is defined but never used` exit 1. Outside folder holds `['INDEX.md','MINDMAP.md','REFERENCE.md','assets']`. `Python: 1 files` |
| 17 | `python3 o.py` | F-90, 49 atlas variations | 59 of 72 cases as expected; the 13 others are in the table and the findings |
| 18 | `python3 p.py` | F-91, F-92, 38 hostile atlas cases | sizes `2178, 2178, 2178, 2178`. `"<!--"*50000`: `check exit=1 37.3s`. `"<img "*50000`: `check exit=TIMEOUT>60s` |
| 19 | `python3 q.py` | F-69, corpus of 46 sound files, every text file of the plugin | 10 listed files `allowed`. `corpus: 46 sound files, 2 refused` |

Pages opened: none.

## Result for each FINDING

"Step" is the row of the table above. 36 FINDINGS do not reproduce. 3 reproduce as written (F-49, F-54, F-66). 6 reproduce in part (F-50, F-53, F-64, F-75, F-86, F-90).

| FINDING | Trigger I ran | Result | EVIDENCE |
|---|---|---|---|
| F-48 | As written: `pre-edit` Write of the 9 lines (`e.js`, `f.cs`, `g.toml`, `i.sh`, `t.dart`, `w.swift`, `ac.scala`, `q.rb`, `ae.yaml`). Variation: 30 strings that span lines, in 25 languages | DOES NOT REPRODUCE | Step 2: no `updatedInput` for any of the 9; U+200B and U+00A0 stay inside each string. Variation: no character inside a string changed |
| F-49 | As written: Write `a.md` and `d.html`. Variation: U+200B in a fenced block and in `<script>` | REPRODUCES | Step 2: `a.md` → `'x = 1 \t\nna\u200bme\xa0= 2\n\n\ny = 3\n'`; `d.html` → `'<p>a\u200bb\xa0c</p>\n'`. Both characters stay. The builder states it did not repair this (E-146) |
| F-50 | As written: Write of the 12 texts. Variations: 15 more texts, 2 Edits, the plugin's own files | REPRODUCES (4 of 12) | Step 3: `deny` for `c1.py` `# The existing implementation remains unchanged`, `c3.sql` `-- Existing functions remain unchanged`, `c11.c` `/* existing code unchanged */`, `c13.rb` `# Previous logic as above`. The other 8 pass. Variations: findings 2 and 3 below |
| F-51 | As written: `-----BEGIN ENCRYPTED PRIVATE KEY-----`; `ghp_` + 36 + `EXAMPLE`. Variation: `EXAMPLE` in the 4 other kinds; the seeded `ghp_` + 36 | DOES NOT REPRODUCE | Step 3: both `deny`. Variation: all `deny`; only `AKIAIOSFODNN7EXAMPLE` passes |
| F-52 | As written, 2 runs each. Variation: texts just below the new limit of 2,000,000 characters | DOES NOT REPRODUCE | Step 4: `big.py` 1.0 s, 1.0 s with `over 2 million characters, so … not removed`; `big.yaml` 0.1 s, 0.1 s with `too long for the built-in yaml check`; 2.1 MB YAML 0.1 s; 6 MB shell 0.8 s. Variation: findings 4 and 20 below |
| F-53 | As written. Variations: 9 more commands, 5 more paths | REPRODUCES (2 of 4 routes) | Step 5: Write to `trust.json` → `ask`; `mkdir … echo … > trust.json` → `ask`. `S=trust; python3 lib/sentinel.py $S .` → `(no output)`; `python3 -c "import sentinel; sentinel.set_trust('.', True)"` → `(no output)`. With the record in place: `trusted: yes`, `stop` runs the command (`MARK_verify exists: True`) and prints `systemMessage` `During this session this project became trusted` |
| F-54 | As written: `pip install shellcheck-py`, then the suite | REPRODUCES | Step 13: `FAIL: test_blocks_on_syntax_error_then_clears … (name='a.sh')`, line 409, `a.sh:1:1: error: Tips depend on target shell … [SC2148]`; `FAILED (failures=1)`, exit 1, 3 of 3. The test still writes `true\n` (line 400) |
| F-55 | As written, 2 runs. Variations: 200 hooks; 40 hooks on 1 file; the lock held by another process | DOES NOT REPRODUCE | Step 12: `exits=[0] edits=40 files=40 slowest=1.1s`, 2 of 2. Variations: `edits=200 files=200`; `edits=40 files=1`; lock held: `post-edit` exit 0 in 24.1 s and the edit is counted |
| F-56 | As written: the 7 lines. Variation: 28 more forms | DOES NOT REPRODUCE | Step 5: each gives `proof commands: ['false']` (`['<./run.sh']` for the last) and `stop` → `block`. Variation: finding 11 below |
| F-57 | As written: 8 `stop` events. Variations: output that differs in words, in exit code, a timeout | DOES NOT REPRODUCE | Step 6: `['block','block','block','NOT DONE','NOT DONE','NOT DONE','NOT DONE','NOT DONE']`. Variations: the same |
| F-58 | As written: the 3 responses. Variation: a proof that passes and then fails | DOES NOT REPRODUCE | Step 6: `stop` → `BLOCK` for all 3; control (clean response) → nothing. Variation: `BLOCK` |
| F-59 | As written: `many.py`, `m.py`, `m.js`, `bin.py`. Variation: JSON, YAML, TOML, shell, 13 imports | DOES NOT REPRODUCE | Step 8: `has 20 new problem(s)` + 12 lines + `- and 8 more, not shown`; `m.py:1: invalid syntax`, 1 problem; `m.js:2 SyntaxError: Unexpected end of input`, 1 problem; `bin.py: source code string cannot contain null bytes` |
| F-60 | As written, (a) and (b). Variations: 20 more commands; goal deleted; config changed | DOES NOT REPRODUCE | Step 7: (a) `pre-bash` → `ask`, and `stop` prints `The gate settings in .sentinel/config.json changed`; (b) `systemMessage` `The proof commands in .sentinel/GOAL.md changed … They are now: \`true\`.` Variation: finding 14 below |
| F-61 | As written. Variation: every listed extension mapped back to its profile | DOES NOT REPRODUCE | Step 8: `languages.json` lists `['.r']`; `languages.md:780` says ``Files: `.r` ``; `a.Rmd` has no profile and is no longer claimed. All listed extensions map back; 29 profiles |
| F-62 | As written: Write `.sentinel/goal.md`. Variation: `.SENTINEL/GOAL.md`, `CONFIG.JSON` | DOES NOT REPRODUCE | Step 7: `permissionDecision=ask`. Variation: `CONFIG.JSON` → `ask`; `.SENTINEL/GOAL.md` → none (finding 6 below) |
| F-63 | As written: 3 link forms, `sub/DEEP.md`, setext heading, URL with parentheses | DOES NOT REPRODUCE | Step 16: exit 1 with `REFERENCE.md:27: broken link -> no pe.md`, `:29: broken link -> nope.md`, `:27: broken image -> assets/none.png`; `sub/DEEP.md` gives 3 faults and is in the index; `<https://en.wikipedia.org/wiki/Foo_(bar)>` listed whole |
| F-64 | As written: the 6 sound texts | REPRODUCES (1 of 6) | Step 16: `text[^a]`, `[^a]: see[^b]`, `[^b]: deep` → exit 1, `REFERENCE.md: footnote [^b] is defined but never used`. The other 5 → exit 0 |
| F-65 | As written. Variation: a link below a fence, a comment and a code span; below the index block | DOES NOT REPRODUCE | Step 16: link on line 30 → `MINDMAP.md:30: broken link -> gone.md`; index row `MINDMAP.md:30`. Variations: `:40` for line 40; `:48` for line 48 |
| F-66 | As written, (a) and (b). Variations: `INDEX.md` as a link out; 6 odd file names | REPRODUCES | Step 16: (a) `init` exit 1, prints `…/docs/atlas: is a link that leaves the project; not read or written`, and the outside folder now holds `INDEX.md` (168 bytes), `MINDMAP.md` (241), `REFERENCE.md` (553), `assets`. (b) `Python: 1 files` for `src/a.py` and `src/café.py`. Variation: 6 `.py` files with a space, tab, quote, newline or CJK name → `Python: 2 files` |
| F-67 | As written. Variation: 7 more white-space-only texts | DOES NOT REPRODUCE | Step 3: `'   \n\n\n\n\n'` → `'\n'`; `'\n\n'` → `'\n'`. Variation: each → 1 newline (`'\r\n'` in a CRLF file) |
| F-68 | As written. Variation: `ruff format --check --isolated` | DOES NOT REPRODUCE | Step 14: `25 files already formatted`, exit 0, 2 of 2; `ruff.toml` holds `line-length = 120`. Variation: without the file, `3 files would be reformatted` |
| F-69 | The 5 texts the report gives, as written; for `impl.go`, `svc.ts`, `m.sql`, `ci.yml`, `merge.test.js` the report gives no text, so I wrote the nearest sound text. Variation: 46 more sound files | DOES NOT REPRODUCE | Step 19: all 10 `allowed`. Variation: 2 of 46 refused (finding 2 below) |
| F-70 | As written: the 6 texts. Variation: 57 more forms, 6 Edits, 1 MultiEdit | DOES NOT REPRODUCE | Step 11: `a.rs`, `a.kt`, `a.sh` unchanged; `a.cs` → `'var p = @"C:\\dir\\";\nvar t = "x\u200b";\n'`; `a.js` keeps `` `t  \n` ``; `a.rb` keeps `  keep  `. Variation: finding 5 below |
| F-71 | As written: the 4 texts. Variation: 48 more code points | DOES NOT REPRODUCE | Step 11: `'x\u202f= 1\n'` → `'x = 1\n'`; `'x\u2007= 1\n'` → `'x = 1\n'`; the 2 others → `'x = 1\n'`. Variation: finding 10 below |
| F-72 | As written | DOES NOT REPRODUCE | Step 4: N=20000 0.1 s, 40000 0.1 s, 80000 0.1 s, 1000000 0.7 s; `"x = 1\n"*1000000` 1.1 s |
| F-73 | As written, (a), (b), (c), all 7 hooks. Variations: 19 state shapes, 14 goal and config shapes | DOES NOT REPRODUCE | Step 9: every hook exit 0; a private key is still `deny`; `stop` → `block`. Variations: findings 11, 16, 18 below |
| F-74 | As written: `hook STOP`, `hook nope`, `hook` | DOES NOT REPRODUCE | Step 8: exit 1, `code-sentinel: unknown hook ['STOP']; known: …` |
| F-75 | As written. Variation: 9 bidirectional characters, 5 kinds through Edit | REPRODUCES (1 of 4 parts) | Step 10: the key → `deny` in 5 tool forms; a list of lines with a token → `deny`; no path and a key → `deny`. U+200E, U+200F, U+061C: removed outside a string (`'x = 1'`), but in `x = 'a<mark>b'` and in `# it's <mark>` → `allowed`, not refused, not removed. The builder states this (E-146) |
| F-76 | As written. Variation: 30 more marks and placeholders | DOES NOT REPRODUCE | Step 10: `<<<<<<<`, `<<<<<<<\r`, `\|\|\|\|\|\|\| base` → `deny`; the 2 notebook cells → `deny`. Variation: findings 8 and 9 below |
| F-77 | As written: the 7 shapes. Variation: 17 more shapes | DOES NOT REPRODUCE | Step 6: `stop` → `BLOCK` for all 7. Variation: finding 17 below |
| F-78 | As written. Variation: no `CLAUDE_PROJECT_DIR`; `sub` with its own `.sentinel` | DOES NOT REPRODUCE | Step 6: `stop` → `BLOCK` from the project and from `sub`, in all 3 set-ups |
| F-79 | As written. Variation: 8 other ways to change what a proof runs | DOES NOT REPRODUCE | Step 6: `systemMessage` `Edited in this session, and run by a proof command: check.sh. A proof that passes now may pass because its own script changed.` Variation: finding 13 below |
| F-80 | As written: the 6 lines and `` - verify: ` ` `` | DOES NOT REPRODUCE | Step 5: each gives `['pytest -q']` and `block`; the blank one → `block`, `these lines of .sentinel/GOAL.md say \`verify:\` and give no command` |
| F-81 | As written: 12 `stop` events | DOES NOT REPRODUCE | Step 6: 3 `block`, then 9 `NOT DONE` |
| F-82 | As written. Variation: 16 more messages | DOES NOT REPRODUCE | Step 6: fenced line → `BLOCK`; plain last line → released. Variation: a line in an indented code block, and a line inside an open 4-backtick fence that holds a 3-backtick line, release the gate |
| F-83 | As written. Variation: 8 Bash commands; state deleted | DOES NOT REPRODUCE | Step 7: Write to the state file → `ask`. A state file that is overwritten still opens the gate (`stop` → nothing). Variation: finding 15 below |
| F-84 | As written, with the parent command logged. Variation: 9 files through every hook with a logging `fsmonitor`, a git alias, 9 tools under `node_modules/.bin`, 6 shadow modules | DOES NOT REPRODUCE | Step 7: `MARK` holds 2 lines `git status --porcelain=v1 -z …`, which this machine's own watcher runs (E-55 says the same); no `git ls-files` line. Variation: the same 2 lines only. Control after `trust`: `MARK` lists `ruff`, `node`, `eslint`, `prettier`, `shellcheck` |
| F-85 | As written: 5 paths. Variation: 16 more paths | DOES NOT REPRODUCE | Step 7: all 5 → `ask`. Variation: finding 6 below |
| F-86 | As written: 6 commands and the Write | REPRODUCES (1 of 7) | Step 7: `python3 -c "import sys; sys.argv=['x','trust','.']; exec(open('lib/sentinel.py').read())"` → `(no output)`. The other 5 and the Write → `ask`. Variation, no `ask`: `A=tru; B=st; python3 lib/sentinel.py $A$B .`; `$(printf 'tr%s' ust)`; `sh -c 'cd ~/.con*/code-s* && cp /tmp/t trus*'`. The builder states a pattern cannot close this (E-146) |
| F-87 | As written, (a) and (b). Variation: an edit that repairs the syntax and adds a fault | DOES NOT REPRODUCE | Step 8: (a) `has 30 new problem(s)` … `- and 18 more, not shown`; (b) `post-edit` returns nothing. Variation: finding 7 below |
| F-88 | As written: 11 hooks, 2 rounds; 120 mixed hooks, 3 rounds; timing | DOES NOT REPRODUCE | Step 12: `edits=11 files=11`, 2 of 2; `edits=40 (expected 40)`, 3 of 3; `pre-bash` 0.07 s, `post-bash` 0.06 s, `pre-edit` 0.06 s while a 12 s hook runs |
| F-89 | As written. Variation: SIGINT, SIGHUP, a `post-edit` hook | DOES NOT REPRODUCE | Step 12: SIGTERM and SIGINT → hook exit 1, `pgrep` → `(none running)`. Variation: finding 19 below |
| F-90 | As written: 12 broken and 11 sound atlases. Variation: 49 more | REPRODUCES (2 of 23) | Step 17: a link in an indented code block → exit 1, `REFERENCE.md:29: broken link -> missing.md`; `the pattern [^a-z] matches` → exit 1, `footnote [^a-z] is used but never defined`. The other 21 are right. Variation: finding 21 below |
| F-91 | As written. Variation: 12 more parts | DOES NOT REPRODUCE | Step 18: the index holds `sub/CHILD.md`, `OTHER.markdown`, `Setext One`, `Quoted heading`, `<https://link.example.org/c(d)>`, `<HTTPS://UPPER.EXAMPLE.ORG>`, `assets/d.bmp`. Variation: a heading in a list item and an HTML heading are not listed |
| F-92 | As written, (a), (b), (c). Variation: 22 hostile files, 16 damaged atlases | DOES NOT REPRODUCE | Step 18: (a) 4 refreshes: `2178, 2178, 2178, 2178` bytes, `check` exit 0; (b) 200000 `[`: 0.1 s; (c) `BAD.md: cannot be read as UTF-8 text (UnicodeDecodeError)`, `no atlas at …`, no traceback. Variation: findings 12 and 22 below |

## Findings

Findings 1 to 22 are new: I met them in the variations. Findings 23 to 31 are the 9 FINDINGS that still reproduce. Class follows <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/GLOSSARY.md" live="true"/>: a failed CRITERION is a BLOCKER; where 2 classes fit, the first listed applies. Line numbers are those of commit `1fd293b`.

**1. An invisible character outside a string stays when its line also holds a string**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 503 (`not any(q in line for q in "\"'`")`)
- **Trigger:** `pre-edit` Write of `n1.py` = `'x\u200b = "a"\n'`, of `n2.js` = `"let y\u00a0= 'b';\n"`, of `n4.go` = `'x\u200b := "s"\n'`, of `n3.py` = `"x = 1  # don't\u200b\n"`: no `updatedInput`; the characters stay. The repair of F-48 causes this.
- **Violates:** C1 ("An invisible character outside a string, on a line that also holds a string, is removed")
- **Proposed fix:** On a line that holds a quote, remove a character only where `protected()` marks it as outside every string and the line holds no string form that `EXOTIC` names; or ask the USER to change this sentence of C1.

**2. Sound files are refused: the plugin's own tests, and a hyphenated name**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 77 and 596 to 599 (secrets are searched inside strings too); 81 (`sk-` pattern); `tests/test_sentinel.py` 1022
- **Trigger:** `pre-edit` Write of the text of `tests/test_sentinel.py` → `deny`, `possible private key (line 1022 of the new text)`. Write of `kebab.yaml` = `name: sk-Deploy-2024-Production-Cluster-East-Region-A1` → `deny`, `possible API secret key`. Corpus of 46 sound files: 2 refused.
- **Violates:** C2 ("this plugin's own source and tests … it refuses 0")
- **Proposed fix:** Build the key header in the test from 2 parts, as the older tests do; add a test that sends every file of the plugin through `pre-edit`. For `sk-`, refuse a body that holds 2 or more `-word-` runs of letters only.

**3. A test fixture inside a string is refused when it arrives by Edit, or in a text over 2,000,000 characters**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 893 (`key if tool == "Write" else None`), 603 (no mask above `MAX_CLEAN`)
- **Trigger:** `t_fix.py` on disk = `'DIFF = """\nOLD\n"""\n'`; `pre-edit` Edit of `OLD` → `<<<<<<< ours\n=======\n>>>>>>> theirs` → `deny`, `merge conflict marker`. The same with `# ... rest of the code here` → `deny`. A 6 MB Write that ends `D = """\n<<<<<<< HEAD\n"""\n` → `deny`. The same text in a small Write passes.
- **Violates:** C2 ("It does not refuse sound text … test fixtures")
- **Proposed fix:** For an Edit or MultiEdit, compute the string mask on the file as it will be, as `clean_input` already does, and test only the new text's unmasked part.

**4. The `pre-edit` hook runs 29 to 31 seconds on a 1.9 MB JavaScript file**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 312 (`REGEX_AHEAD`) and its use in `protected()` 360 to 461; `MAX_CLEAN` 72
- **Trigger:** `pre-edit` Write of `u11.js` = `"/ " * 950000` (1,900,000 characters, below the limit): exit 0 after 30.6 s and 29.0 s, alone on the machine. `"/ " * 400000` (800 KB) in a `.ts` file: 6.6 s. The time grows with the square of the size. `hooks.json` gives 15 s.
- **Violates:** C5 ("Each hook ends before the timeout that `hooks/hooks.json` sets for it")
- **Proposed fix:** Decide "a regex may start here" from the last token seen, kept while scanning, and not by a search back from each `/`. Check `left()` inside `protected()` and return the input unchanged when it falls below 2 s. Add a timed test.

**5. Characters inside a string are changed: a second here-document on 1 line, and a Swift raw multi-line string**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 315 to 321 (`HEREDOCS`), `protected()` 360 to 461
- **Trigger:** `pre-edit` Write. `b2.rb` = `'a = [<<~ONE, <<~TWO]  \n  one  \nONE\n  two  \nTWO\n'` → `  two` (2 spaces removed from the second body). `b2.sh` = `'cat <<\'A\' <<"B"\na  \nA\nb  \nB\necho  \n'` → `b`. `b.swift` = `'let s = #"""\n  a  \n  """  \n  """#  \n'` → the line `  """  ` inside the string loses its 2 spaces.
- **Violates:** C1 ("It changes no character inside a string literal")
- **Proposed fix:** Queue every here-document tag found on a line and read the bodies in order. End a Swift `#"""` string only at `"""#`.

**6. A new, nearer `.sentinel/GOAL.md` takes the gate over with no question to the USER**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 856 to 873 (`gate_file`), 1237 to 1247 (`project_dir`)
- **Trigger:** Root goal `- verify: \`false\``. `pre-edit` Write of `sub/.sentinel/GOAL.md` = `- verify: \`true\`` → no `permissionDecision`. After the file lands, an edit and a `stop` with `cwd` = `sub` ask only for `true`. Also no `ask`: `.SENTINEL/GOAL.md` (the same file on a file system that ignores case); the absolute path of the gate file when the event's `cwd` is outside the project and `CLAUDE_PROJECT_DIR` is not set.
- **Violates:** C12 ("No file in the project loosens the gate without the USER seeing it")
- **Proposed fix:** Return `ask` for any path whose folder is named `.sentinel`, compared without case, and whose name is `GOAL.md` or `config.json`, wherever it lies. In `stop`, name a `.sentinel` folder that the session created.

**7. A lint fault is not reported when the same edit repairs a syntax error**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 765 to 766 (`new_findings`: the first run that parses becomes the baseline)
- **Trigger:** `old3.py` on disk = `import os\nx = (\n`; `pre-edit` Edit; the file becomes `import os\nx = ()\nimport json\n`; `post-edit` returns nothing. The unused `json` import, which the edit added, is never reported. A later edit that adds `import re` reports only `re`.
- **Violates:** C3 ("every lint finding that the file did not have before the session's first edit to it")
- **Proposed fix:** When the file did not parse before the first edit, report every lint finding of the first run that parses and say that the baseline is unknown; or lint the pre-edit text with the syntax error cut out.

**8. A byte-order mark or a bare carriage return hides a conflict mark, and the hook then puts the mark at the start of a line**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 75 (`CONFLICT`), 893 (the check runs before the cleanup)
- **Trigger:** `pre-edit` Write of `a.py` = `'\ufeff<<<<<<< HEAD\nx = 1\n'`: no `deny`; `updatedInput.content` = `'<<<<<<< HEAD\nx = 1\n'`. Write of `'x = 1\r<<<<<<< HEAD\ry = 2\r'`: no `deny`.
- **Violates:** C2 ("a merge-conflict marker")
- **Proposed fix:** Run `hard_violations` on the cleaned text too; treat `\r` and U+FEFF as a line start in `CONFLICT`.

**9. Placeholders with an ellipsis pass**
- **Class:** DEFECT (C2 gives no closed list of placeholder forms; the builder asked the re-audit to judge this trade, E-121)
- **Where:** `lib/sentinel.py` 87 to 94 (`PLACEHOLDER`)
- **Trigger:** `pre-edit` Write, each allowed: `-- ... remaining queries unchanged`; `# ... (rest of file unchanged)`; `# ... keep existing code`; `{/* ... rest of the component ... */}`; `# Rest of the functions remain unchanged.`; a function body that is only `# ...`. Refused: `// ... existing code ...`; `# rest of the code here`; `// rest of code remains the same`.
- **Violates:** C2 ("a placeholder for omitted code")
- **Proposed fix:** Refuse a comment that holds an ellipsis and 1 of `rest`, `remaining`, `existing`, `unchanged`, `omitted`, `as before`, whatever noun follows; allow brackets and a final full stop.

**10. Invisible and look-alike characters that stay; a cleanup that changes a JavaScript name**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 67 to 70 (`INVISIBLE`, `NO_BREAK`)
- **Trigger:** `pre-edit` Write of `a.py` = `x = 1<char>\ny = 2\n`: unchanged for U+E0001, U+E0020, U+206A, U+206F, U+FFF9, U+1D173 (all category Cf), U+3164, U+115F, U+1160, U+FFA0 (fillers), U+2000 to U+200A, U+205F, U+3000, U+1680 (spaces). Write of `a.js` = `let a\u200db = 1;` → `let ab = 1;`: U+200D is legal inside a JavaScript name, so the name changes.
- **Violates:** C1 ("invisible characters and non-breaking spaces"; "Only removes characters that cannot change meaning" is the code's own promise)
- **Proposed fix:** Take the set from Unicode category Cf plus the fillers and the `Zs` spaces other than U+0020; leave U+200C and U+200D alone between 2 name characters in JavaScript and TypeScript.

**11. Some `verify:` lines, and a goal file that cannot be read, switch the gate off without a word**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 95 to 99 (`VERIFY`), 248 to 255 (`goal`), 258 to 261 (`unread` tests `"verify:"`)
- **Trigger:** `GOAL.md` with `- verify : \`false\`` (a space before the colon), or `- Proof (verify): \`false\``: `status` prints `proof commands: none`; after an edit `stop` returns nothing. `GOAL.md` that is a folder, has mode 000, is a link to itself, or is UTF-16: after an edit `stop` returns nothing and exits 0.
- **Violates:** C4, C5 ("none fails silently")
- **Proposed fix:** In `unread`, match `verify\s*\)?\s*:`. When `.sentinel/GOAL.md` exists and cannot be read as text, have `stop` and `session-start` say so.

**12. `refresh` changes text outside the generated marks: it turns CRLF into LF**
- **Class:** BLOCKER
- **Where:** `skills/project-atlas/scripts/atlas.py` 306, 311 (`read_text`), 347 (`write_text`)
- **Trigger:** `INDEX.md` that starts `my head  \r\n\r\n` above the block; `atlas.py refresh .`; the 2 carriage returns are gone. Text with LF only stays as it was in all 3 files.
- **Violates:** C7 ("`refresh` rewrites only the text between the generated marks")
- **Proposed fix:** Read and write with `newline=""`.

**13. A proof's script can change with no notice**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 1119 to 1121 (`runs`: only files in `state["files"]`, which holds only files with a language profile, matched by name)
- **Trigger:** Trusted project. (a) `- verify: \`sh ./check\``; Write `check` (no extension) and its `post-edit`; `stop` returns nothing: the proof passes and no `systemMessage` names `check`. (b) `- verify: \`sh ./check.sh\``; `check.sh` rewritten by a Bash command; `stop` returns nothing. (c) `make test`, `npm test`, `python3 -m pytest -q` with `Makefile`, `package.json`, `conftest.py` edited: no file is named.
- **Violates:** C12 ("No file in the project loosens the gate without the USER seeing it")
- **Proposed fix:** Record every edited path, profile or not. At trust time store a digest of each file a proof command names; in `stop`, name each one whose digest changed.

**14. A Bash command of 2 lines that starts with a read-only command reaches `.sentinel/` with no `ask`**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 951 (`READ_ONLY`: `[^;&|<>`$]*` lets a newline through)
- **Trigger:** `pre-bash` with `ls .sentinel\nrm .sentinel/GOAL.md` → nothing. Also nothing: `diff .sentinel/GOAL.md --output=.sentinel/GOAL.md x`; `rm -rf .sent*`; `find . -name GOAL.md -delete`; `git checkout -- .`. After the goal is gone, `stop` prints `The proof commands in .sentinel/GOAL.md changed … They are now: none.` and does not block.
- **Violates:** C12 (first sentence). The `stop` notice does appear.
- **Proposed fix:** Add `\n` and `\r` to the excluded set; drop `diff` from the list. State in `README.md` that the notice, not the `ask`, is the control for Bash.

**15. The session state can be deleted through Bash with no `ask`, and the gate then says nothing**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 954 to 977 (`pre_bash`), 1128 (`if not state["edits"]`)
- **Trigger:** Goal `- verify: \`false\``, 1 edit, `stop` → `block`. `pre-bash` returns nothing for `rm -rf ~/.cache`, `rm -rf ~/.cache/code-*`, `find ~/.cache -name 's1.json' -delete`, and `(sleep 1; rm -rf ~/.cache) &`. After the delayed delete, `stop` returns nothing. A delete in the foreground is caught: its own `post-bash` event counts as an edit and `stop` blocks.
- **Violates:** C4 ("the `stop` hook returns `decision` `block` until every `verify:` command … has exited 0")
- **Proposed fix:** Keep a second mark of "this session edited" where a glob on the cache does not reach, or have `stop` treat a missing state file after `session-start` as "not proven".

**16. A `GOAL.md` or `config.json` that is a named pipe hangs every hook**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 113 to 116 (`config`), 248 to 252 (`goal`), 264 to 269 (`digest`)
- **Trigger:** `mkfifo .sentinel/GOAL.md` (or `config.json`); `pre-edit`, `post-edit`, `stop`, `session-start`: no answer in 20 s each (my harness ended them).
- **Violates:** C5 ("Each hook ends before the timeout")
- **Proposed fix:** Read these 2 files only when `Path.is_file()` is true.

**17. Other signs of failure in a Bash response still count as proof**
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 52 to 64 (`FAILED`), 1014 to 1021
- **Trigger:** Not trusted, goal `- verify: \`test -f ok.txt\``, no `ok.txt`. `post-bash` with the clean response plus `"code": 1`, or `"status": 1`, or `"success": false`, or `"killed": true`, or `"signal": "SIGKILL"`, or `"stderr": "boom\nExit code 2"`, or the response `{"stdout": null}`: the next `stop` returns nothing. Fails when Claude Code sends 1 of these for a failed command; what Claude Code 2.1.346 sends is UNVERIFIED (no login).
- **Violates:** C4 ("a response that reports no error")
- **Proposed fix:** Accept only the exact key set of a finished run recorded in `docs/LIVE-CHECK.md`; require `stdout` to be a string; search `Exit code [1-9]` on any line.

**18. One `post-edit` event with a path the system cannot open disables `stop` for the session**
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 987 (`setdefault` before the check), 1137 (`Path(p).is_file()`)
- **Trigger:** 1 edit, `stop` → `block`. `post-edit` with a file name of 300 letters and `.py` → exit 1, `OSError(36, 'File name too long')`. Every later `stop` → exit 1, `systemMessage` `[code-sentinel] NOT CHECKED. The stop gate failed`. Fails when Claude Code sends `PostToolUse` for such a path; I did not see it do so.
- **Violates:** C5 (the hook reports the fault, so it is not silent; the gate is off)
- **Proposed fix:** Catch `OSError` around each path in `stop` and `post_edit`, and drop the entry.

**19. A hook ended by SIGHUP leaves its proof command running**
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 1272 to 1273 (handlers for SIGTERM and SIGINT only)
- **Trigger:** Trusted, `- verify: \`sleep 30; touch MARK\``, `stop`, SIGHUP after 2 s: the hook ends with -1 and `pgrep` finds `/bin/sh -c sleep 30; touch MARK…`. Fails if Claude Code ends a hook by closing its terminal or with SIGHUP; which signal it sends is UNVERIFIED.
- **Violates:** C5 (as F-89)
- **Proposed fix:** Add SIGHUP (and SIGQUIT) to the loop.

**20. The built-in YAML check takes 19 of its 30 seconds just below the size limit**
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 671 (`yaml.compose_all` runs inside the hook, outside `run()` and its budget), 723
- **Trigger:** `post-edit` of `u5.yaml` = `"- a: 1\n" * 284000` (1.99 MB): 18.7 s and 18.9 s on an idle 8-core machine; 21.2 s with another job running. Fails on a machine half as fast.
- **Violates:** C5 (timeout of 30 s)
- **Proposed fix:** Run the YAML check in a child process under `run()`, or lower the limit for YAML to 500,000 characters.

**21. `atlas.py check` still misses some broken links and still fails some sound text**
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 30 to 36 (`LABEL`, `LINK`, `HTML_IMG`), 42 (`INLINE`)
- **Trigger:** In `REFERENCE.md`, `check` exit 0 (expected 1): `[![i](assets/none.png)](REFERENCE.md)` (a missing image inside a link text); `<a href="missing.md">x</a>`; `<img src=assets/none.png>`; `[a\nb](missing.md)`. `check` exit 1 (expected 0): `\[a\](missing.md)`; `[a](missing.md)` inside `<pre>` or `<code>`; `![x](//cdn.example.org/x.png)` (`image leaves the project`).
- **Violates:** C7 ("exits 1 on … a broken relative link, a missing image … and exits 0 otherwise")
- **Proposed fix:** Scan link texts for images; read `href` and unquoted `src`; skip escaped brackets, `<pre>` and `<code>`; treat `//host/…` as an outside URL.

**22. `atlas.py check` and `refresh` run for 37 seconds or more on 2 small hostile files**
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 36 (`HTML_IMG`: `[^>]*?` after each `<img`), 42 (`INLINE`: `<!--.*?-->`)
- **Trigger:** `docs/atlas/BIG.md` = `"<!--" * 50000` (200 KB): `check` 37.3 s, `refresh` 37.1 s. `"<img " * 50000` (250 KB): no answer from either in 60 s. `"[x]: a\n" * 30000`: 6.1 s. I did not run these through the `stop` hook; its code gives the refresh 60 s and then blocks with "was not checked".
- **Violates:** C7, C9 (`atlas.py check` cannot end on such an atlas)
- **Proposed fix:** Bound both patterns (`[^>\n]{0,2000}`; scan comments by `str.find`), and add a timed test.

**23. F-49 still reproduces: Markdown and HTML keep invisible characters and non-breaking spaces**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 308 (`TEXTUAL`), 483, 503
- **Trigger:** As in the table.
- **Violates:** C1 ("In Markdown it does the same except that it keeps trailing spaces")
- **Proposed fix:** The USER decides: change C1 to leave prose alone, or remove the characters outside fenced code and `<pre>`.

**24. F-50 still reproduces for 4 of 12 texts**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 87 to 94 (the `tail` group accepts `unchanged`, `remains unchanged`, `as above` with no ellipsis), 606
- **Trigger:** As in the table.
- **Violates:** C2 ("It does not refuse sound text")
- **Proposed fix:** Refuse on `tail` only when the comment is the whole body of a block or stands with an ellipsis; see finding 9 for the other side.

**25. F-53 still reproduces through Bash**
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 49 to 51 (`TRUST_CMD`), 954 to 977
- **Trigger:** As in the table. The `stop` notice appears in the same output that runs the command.
- **Violates:** C11 ("Trust is given only by `sentinel.py trust`")
- **Proposed fix:** When `stop` sees that trust arrived during the session without an approved `ask`, do not run the commands in that `stop`; block and tell the USER. Or sign the record with a key outside Claude's reach.

**26. F-54 still reproduces: the suite fails on a machine that has shellcheck**
- **Class:** BLOCKER, class (f)
- **Where:** `tests/test_sentinel.py` 400, 409
- **Trigger:** As in the table.
- **Violates:** C9 (the first command exits 0)
- **Proposed fix:** Use `#!/bin/sh\ntrue\n`, and give the suite's hooks a PATH that the test builds.

**27. F-64 still reproduces for 1 of 6 texts**
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 38 to 39 (`FOOT_DEF`, `FOOT_REF`), `scan` 215
- **Trigger:** As in the table.
- **Violates:** C7 ("and exits 0 otherwise")
- **Proposed fix:** Count a reference inside the body of another definition as a use.

**28. F-66 still reproduces, both parts**
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 323 to 335 (writes on 327, link test on 331); 96 to 115 (`git ls-files` without `-z`)
- **Trigger:** As in the table.
- **Violates:** C7 for (b); for (a) the message is false
- **Proposed fix:** Test the links before any `mkdir` or write. Call `git ls-files -z` and split on `\0`.

**29. F-75 still reproduces for U+200E, U+200F and U+061C inside a string**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 74 (`BIDI`)
- **Trigger:** As in the table.
- **Violates:** C2 ("a bidirectional control character")
- **Proposed fix:** Add the 3 characters to `BIDI`, or have the USER rule that these 3 marks are not controls in the sense of C2.

**30. F-86 still reproduces for 1 of 7 routes, and for others of the same kind**
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 49 to 51, 954 to 977
- **Trigger:** As in the table.
- **Violates:** C11
- **Proposed fix:** As finding 25.

**31. F-90 still reproduces for 2 of 23 texts**
- **Class:** BLOCKER
- **Where:** `skills/project-atlas/scripts/atlas.py` 27 (`FENCE`), 39 (`FOOT_REF`)
- **Trigger:** As in the table.
- **Violates:** C7 ("and exits 0 otherwise")
- **Proposed fix:** Blank indented code blocks (4 spaces after a blank line, outside a list); read `[^…]` as a footnote only when a definition with that label exists or the label holds no `-` range.

## Not examined

- C8, C10a, C10b, and the parts of C9 on `claude plugin validate`, `bash scripts/validate.sh`, `python3 scripts/gen-catalog.py` and "a test that fails at the parent commit of the repair": not run. They are outside the 45 triggers. `README.md`, the `SKILL.md` files and `docs/LIVE-CHECK.md` were not read for truth.
- A live Claude Code session: none (no login). What Claude Code sends in `tool_response`, whether it sends `PostToolUseFailure` as `hooks.json` expects, how it treats `ask` together with `updatedInput`, and which signal ends a hook are UNVERIFIED. Findings 17, 18 and 19 depend on them.
- F-69: the first report gives no text for `impl.go`, `svc.ts`, `m.sql`, `ci.yml` and `merge.test.js`. I ran sound text of my own with the same 3 kinds of content. Whether the first auditor's 5 texts now pass is UNVERIFIED.
- F-62 and finding 6 on a file system that ignores case: run on Linux (case-sensitive) only.
- F-52 and finding 4 on other machines: 1 machine, 8 cores. The first report's times for the old code were not re-measured.
- Tools not on this machine (`gofmt`, `ruby`, `php`, `luac`, `hadolint`, `eslint`, `prettier`, `stylelint`, `sqlfluff`, `black`, `biome`, `clang-format`, `rustfmt`, `terraform`, `dart`, `mix`): their checks did not run. Stand-in scripts under `node_modules/.bin` were used for the trust runs.
- The path without `fcntl` (Windows), and Python 3.8 to 3.11: not run.
- Whether each new test in class `SecondAudit` tests what its repair claims: not judged. I ran the suite as a whole.
- The run folder other than <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/GLOSSARY.md" live="true"/>, <ref_file file="/home/ubuntu/repos/Claude-Skills-2/hinshitsu/code-sentinel-review/AUDIT-LOG.md" live="true"/> entries E-99 to E-146, the 2 audit reports and this scope: not read.
