# WU-1 correctness audit — code-sentinel-skills, 2 versions

Commit audited: `8b739ffd94227c9094b58f3feab9a0a80536c649` (`WU-1 audit copy: 2 versions`), tip of `audit/wu1-1797249316`, the only commit on the branch. No file in the checkout was changed (`git status --short` is empty at the end).

Result: 22 findings. Version 1 has 21 (7 BLOCKER, 11 DEFECT, 2 FRAGILITY, 1 STYLE), numbered 1–3 and 5–22. Version 2 has the same 21 plus 1 more BLOCKER of its own (finding 4). The only difference between the 2 versions is `lib/sentinel.py` line 49.

## Scope received

# Role scope — Correctness auditor

You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.

## Your job

Test each CRITERION against the DELIVERABLE. Run every test the CRITERIA name. Read every function and every branch (each `if`, `else`, `case`, loop exit, error path and early return) and state for each whether it does what the CRITERIA require. Hunt for wrong results, missing behavior and behavior nobody asked for.

## Filled in by the ORCHESTRATOR

- Repository: CatCorner22/Claude_Skills_2 (private), branch `audit/wu1-1797249316`. Clone it and check out the tip; state the commit in your report.
- DELIVERABLE and files to examine: WORK UNIT WU-1 (code), in 2 versions: the folders `version-1/code-sentinel-skills/` and `version-2/code-sentinel-skills/`. Each is a whole copy of the plugin. Examine these files in each version: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `commands/trust.md`, `commands/untrust.md`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py`. Audit both versions in full and report the findings of each under its own heading (`## Findings — version 1`, `## Findings — version 2`); say for each finding whether it is in 1 version or in both. Do not look at any other branch of the repository.
- RUN FOLDER: `hinshitsu/code-sentinel-review/` on that branch. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
- Install `ruff` and PyYAML (`pip install ruff pyyaml`) and report their versions. Paths in the CRITERIA are under the plugin folder.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub. Work in a scratch folder outside the checkout.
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


## Report

Write 1 report, in Markdown, in this order:

1. First line: the identifier that your runtime gave this run (session ID, task ID or agent ID). If you cannot read it, write `identifier: not visible to me`.
2. `## Scope received` — this scope, word for word.
3. `## Examined` — each file with line ranges, each command you ran with its complete output, each page you opened with what you did.
4. `## Findings` — number them 1, 2, 3. For each: **Class** (BLOCKER, DEFECT, FRAGILITY or STYLE, as `GLOSSARY.md` defines them); **Where** (file and line, or artifact and heading); **Trigger** (the exact steps, input or command that reproduce it, and what appears); **Violates** (the CRITERION ID or the rule number); **Proposed fix**.
5. `## Not examined` — what you did not examine, and why.

## Limits

- You did not build this work. Do not change the DELIVERABLE or any file in the RUN FOLDER; propose each fix in your report.
- Read only the files this scope names, and files those files reference.
- Report what you observed. Do not report a check that you did not run. A check that you cannot run is UNVERIFIED, with the reason.
- If you find nothing, say so, and list under `Examined` what you checked. Do not invent a finding and do not withhold one.
- Where your scope holds the heading `Accepted by the USER — do not report`, do not report a fault listed under it (rule 15.7). A new fault at the same place is a finding.
- Run the project's own formatter, linter and type checker on each changed file, where the project configures one, and run each test 2 times. A failure, or 2 different results, is a BLOCKER of class (f); so is an error that the code catches and neither handles nor reports, and an added dependency with no pinned version.

## Examined

### Files (read in full in version 1; version 2 compared with `diff -r`)

| File | Lines | Version 2 |
|---|---|---|
| `lib/sentinel.py` | 1–835 | differs at line 49 only |
| `lib/languages.json` | 1–1395 (by script: every profile, check and formatter) | identical |
| `hooks/hooks.json` | 1–18 | identical |
| `.claude-plugin/plugin.json` | 1–6 | identical |
| `commands/trust.md` | 1–12 | identical |
| `commands/untrust.md` | 1–10 | identical |
| `skills/project-atlas/scripts/atlas.py` | 1–236 | identical |
| `tests/test_sentinel.py` | 1–593 | identical |
| `skills/end-in-mind/assets/GOAL.template.md` | lines 17–18 (the `verify:` lines) | identical |
| `hinshitsu/code-sentinel-review/GLOSSARY.md` | whole | — |

`diff -rq version-1 version-2` names 1 file; `diff` of it prints line 49: `{36,}` in version 1, `{40,}` in version 2.

### Tools

`ruff 0.17.7`, PyYAML `6.0.4`, Python `3.12.16`, Claude Code `2.1.346`, Node `v22.24.0`. I also installed `shellcheck-py` (shellcheck 0.11.0) and `yamllint 1.38.0` for the shell and YAML probes, and removed both afterwards. Not on this machine: `gofmt`, `ruby`, `php`, `luac`, `hadolint`, `eslint`, `prettier`, `stylelint`, `sqlfluff`, `black`, `biome`.

### Commands of C6 and C9 (each 2 times per version; both runs gave the same result)

| Command | Version 1 | Version 2 |
|---|---|---|
| `python3 tests/test_sentinel.py`, shellcheck not on PATH | `Ran 54 tests … OK`, exit 0, 2 of 2 | `Ran 54 tests … OK`, exit 0, 2 of 2 |
| `python3 tests/test_sentinel.py`, shellcheck 0.11.0 on PATH | `FAILED (failures=1)`, exit 1, 2 of 2 (finding 8) | same |
| `ruff check code-sentinel-skills` | `All checks passed!`, exit 0 | same |
| `ruff format --check code-sentinel-skills` | `3 files would be reformatted, 22 files already formatted`, exit 1 (finding 22) | same |
| `python3 skills/project-atlas/scripts/atlas.py check .` | no output, exit 0 | same |
| `claude plugin validate code-sentinel-skills` | `✔ Validation passed with warnings`, exit 0. Warning: `author: No author information provided`. Directory checks, which do not change the result: `LICENSE_MISSING`, `ICON_MISSING` | same |
| `python3 lib/sentinel.py langs --markdown \| diff - skills/language-guardrails/references/languages.md` | no output, exit 0 | same |
| field count script | `29 profiles; min strengths/weaknesses/guardrails/sources = [2, 2, 2, 1]; non-https sources: 0` | same |
| `bash scripts/validate.sh`; `python3 scripts/gen-catalog.py` + `git diff --exit-code docs/` | UNVERIFIED: the branch has no `scripts/` folder | same |

The failing test, word for word: `FAIL: test_blocks_on_syntax_error_then_clears (__main__.PostEdit.test_blocks_on_syntax_error_then_clears) (name='a.sh')` … `tests/test_sentinel.py", line 284 … AssertionError: {'decision': 'block', 'reason': "[code-sentinel] /tmp/tmpX/proj/a.sh has 1 new problem(s) from your edit. Fix them now, before any other step:\n- /tmp/tmpX/proj/a.sh:1:1: error: Tips depend on target shell and yours is unknown. Add a shebang or a 'shell' directive. [SC2148]"} is not None`.

### My own probes

All ran in `~/wu1-scratch`, outside the checkout, each against both versions, each hook with its own empty `HOME`, `CLAUDE_PLUGIN_DATA` and project folder. Outputs below are cut to the lines that carry a result; the raw output files are longer and stay in the scratch folder. Unless a finding says otherwise, both versions printed the same lines.

| Probe | What it did | Result |
|---|---|---|
| `e1.py` | 41 `pre-edit` Writes with strings, comments and invisible characters in 25 languages, among them T5 and T7 | T5 unchanged, T7 cleaned (both as C1 states); 9 string forms changed (finding 1); Markdown and HTML keep invisible characters (finding 2) |
| `e8.py` | C1 by hand: Write, Edit, MultiEdit, CRLF, no profile, extra fields, relative path | extra fields kept; Edit and MultiEdit cleaned in place; CRLF kept for a CRLF file and converted for a new file; `.xyz`, `Makefile`, `.ipynb` unchanged; an unclosed quote leaves its line unchanged; findings 2, 15, 21 |
| `e2.py` | C2: 21 texts with secrets, bidi controls, conflict markers and placeholders, 15 sound texts, the plugin's own 28 files | 14 of 16 secret texts refused in version 1, 11 in version 2 (findings 4, 5); bidi, conflict marker, placeholder refused; Edit, MultiEdit, NotebookEdit refused; own 28 files: 0 refused; 11 of 15 sound texts refused (finding 3) |
| `e3.py` | C3: a syntax error then the repair in Python, JavaScript, JSON, YAML, TOML, shell; lint before and after; empty, binary, missing files | every bad file blocked with its path, every repair returned nothing (shell: only without shellcheck, see finding 8); an old `F401` was excused and a new one reported; finding 13 |
| `e4.py` | C4 by hand (edit, stop, fix, stop), `post-bash` rules, `max_blocks`, `WAITING ON USER:`, C11 markers, trust, C12 | sequence: nothing, block, nothing, nothing, block after a Bash command. Background, `backgroundTaskId`, interrupted, changed command text: still blocked. `max_blocks` 0 and −5 read as 1; `"1"`, `true`, `1.5`, `null` read as 3. Not trusted: 0 marker files after `pre-edit`, `post-edit`, `stop`, also with the project's `.bin` first on PATH. Trust record is in `$HOME/.config/code-sentinel/trust.json`; any change of a `verify:` line ended trust. Findings 7, 10, 11, 12, 14, 16 |
| `e5.py`, `e7.py` | C5: 15 kinds of standard input × 6 hooks, 9 kinds of `config.json` × 6 hooks, missing, empty, binary and >5 MB files; C14: 40 and 120 hooks at once | every exit code 0 or 1, output empty or whole JSON, exit 1 always with a line on stderr; `SENTINEL_OFF=1` exits 0. 40 hooks at once on `.py`, `.sh`, `.js` (2 runs each) and 120 on `.py`: all edits and files recorded. Findings 6, 9 |
| `e6.py` | C7: atlases of my own, 20 link and footnote cases, index content, both readers of `GOAL.md` | `init` created the 3 files and `assets/`, a second `init` kept my text, `refresh` changed only text between the marks, `check` exited 1 on the 5 faults C7 names, both readers returned the same commands for the template (none) and for 8 mixed lines. Findings 17, 18, 19, 20 |

No web page was opened.

### Branches read, per function

Does what the CRITERIA require, by reading and by the probes above: `config`, `left`, `data_dir`, `state_path`, `load_state`, `save_state`, `goal_hash`, `trust_file`, `trust_record`, `trusted`, `set_trust`, `template_end`, `same_meaning`, `clean_input`, `run`, `applies`, `resolve`, `normal`, `card`, `is_code`, `session_start`, `new_texts`, `post_edit`, `format_files`, `hook`, `langs_markdown`, `status`, `main` in `sentinel.py`; `lang_of`, `clean`, `mindmap`, `table`, `index`, `put`, `build` in `atlas.py`.

Has a branch that does not: `language` (15), `locked` (9), `goal` (10), `protected` (1, 2), `clean` (2, 21), `hard_violations` (3, 4, 5), `builtin_check` (6, 13), `check_file` and `new_findings` (13), `gate_file` (16), `pre_edit` (6, 7), `pre_bash` (7, 14), `post_bash` (12), `stop` (11, 14) in `sentinel.py`; `project_files` (20), `goal` (10), `prose` and `scan` (17, 18), `main` (19) in `atlas.py`.

## Findings

Line numbers are those of version 1; they are the same in version 2.

## Findings — version 1

**1. `pre-edit` changes characters inside string literals** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 235–299 (`protected`), 336–346 (`clean`)
- **Trigger:** `pre-edit` Write of each line below; the zero-width space (U+200B) inside the last string is removed, and in the first case the non-breaking space becomes a space.
  - `e.js`: `const re = /"/; const s = "a\u200bb\u00a0c";` → `"ab c"`
  - `f.cs`: `var p = @"C:\"; var s = "a\u200bb";` → `"ab"`
  - `g.toml`: `a = ['C:\dir\', 'x\u200by']` → `'xy'`
  - `i.sh`: `echo it\'s "x"; echo 'a\u200bb'` → `'ab'`
  - `t.dart`: `var p = r'C:\'; var s = 'a\u200bb';` → `'ab'`
  - `w.swift`: `let p = #"C:\"#; let s = "a\u200bb"` → `"ab"`
  - `ac.scala`: `val s = raw"C:\"; val t = "a\u200bb"` → `"ab"`
  - `q.rb`: `x = /'/` then `y = 'a\u200bb'` → `'ab'`
  - `ae.yaml`: `a: b\u200bc` (a plain scalar, which is a string) → `a: bc`
- **Violates:** C1 ("changes no character inside a string literal … where it cannot tell … changes nothing on that line")
- **Proposed fix:** Teach the scanner the forms it misreads (regex literals, `@"…"`, `r'…'`, `#"…"#`, `raw"…"`, TOML literal strings, a backslash-escaped quote outside a shell string, YAML plain scalars), or add them to `EXOTIC` so that a file holding one is left as it is. Add 1 test per form.

**2. Markdown and HTML keep invisible characters and non-breaking spaces** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 189 (`TEXTUAL`), 250–251, 338
- **Trigger:** `pre-edit` Write to `a.md` of `"x = 1 \t\nna\u200bme\u00a0= 2\r\n\n\n\n\n\ny = 3\n\n\n"` returns `"x = 1 \t\nna\u200bme\xa0= 2\n\n\ny = 3\n"`: the U+200B and the U+00A0 stay. Write to `d.html` of `<p>a\u200bb\u00a0c</p>  ` keeps both too.
- **Violates:** C1 ("In Markdown it does the same except that it keeps trailing spaces"; HTML is a profile other than Markdown)
- **Proposed fix:** Remove both kinds of character outside fenced code and `<pre>` regions in these 2 profiles; or, if the USER wants prose left alone as the comment on line 189 says, have the USER change C1.

**3. Sound text is refused** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 45 (`CONFLICT`), 51 (`sk-` pattern), 54–61 (`PLACEHOLDER`), 405–414 (`hard_violations`)
- **Trigger:** `pre-edit` Write of each text returns `deny`:
  - `c1.py`: `# The existing implementation remains unchanged`
  - `c2.py`: `# Remaining functions are defined here`
  - `c3.sql`: `-- Existing functions remain unchanged`
  - `c4.js`: `// Previous implementation kept here`
  - `c10.py`: `# The rest of the file is generated ...`
  - `c11.c`: `/* existing code unchanged */`
  - `c13.rb`: `# Previous logic as above`
  - `c6.py`: `HELP = """` / `# rest of the code here` / `"""` (the phrase is inside a string)
  - `c7.py`: `DIFF = """` / `<<<<<<< ours` / `"""` (a test fixture inside a string)
  - `c8.sh`: `cat <<EOF` / `>>>>>>> quoted mail` / `EOF` (inside a here-document)
  - `c14.css`: `.sk-loading-spinner-container-wrapper-element { color: red; }` ("possible API secret key")
  - `c15.py`: `url = 'https://example.com/sk-aaaa…'` (40 letters; "possible API secret key")
- **Violates:** C2 ("It does not refuse sound text … test fixtures … it refuses 0")
- **Proposed fix:** Test `CONFLICT` and `PLACEHOLDER` only against characters that `protected` does not mark as string. Make `PLACEHOLDER` need an ellipsis or the comment to be the only content of a body. Make the `sk-` pattern need a non-word, non-`/`, non-`.`, non-`-` character before it and 1 digit or more in the body.

**5. Two secret forms pass** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 47, 406–407
- **Trigger:** `pre-edit` Write to `s.py` of `-----BEGIN ENCRYPTED PRIVATE KEY-----` returns no refusal. A Write of `t='ghp_` + 36 letters and digits + `EXAMPLE'` returns no refusal: any match that holds the word `EXAMPLE` is excused, for all 6 kinds.
- **Violates:** C2 ("a private key")
- **Proposed fix:** Add `ENCRYPTED ` to the alternation. Limit the `EXAMPLE` excuse to the AWS documentation keys (`AKIAIOSFODNN7EXAMPLE`), or drop it.

**6. `pre-edit` and `post-edit` run past their timeouts on files larger than 5 megabytes** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 34 (`BUDGET`), 312–374 (`clean`), 441–464 (`builtin_check`, line 455); no line of the file tests a size
- **Trigger:** 2 runs per version, 8-core machine with no other load:
  - `pre-edit` Write of `big.py`, `"x = 1  \n" * 700000` (5.6 MB): 17.8 s, 18.0 s (version 1), 18.1 s, 17.5 s (version 2). `hooks.json` gives 15 s.
  - `post-edit` of `big.yaml`, `"- a: 1\n" * 800000` (5.6 MB): 50.0 s, 52.3 s (version 1), 54.1 s, 50.1 s (version 2). `hooks.json` gives 30 s.
  - Also `post-edit` of a 2.1 MB YAML file takes 19 s, and `pre-edit` of a 6 MB shell file 12.1 s.
- **Violates:** C5 ("Each hook ends before the timeout that `hooks/hooks.json` sets for it"; "a file … larger than 5 megabytes")
- **Proposed fix:** In `pre_edit` and `check_file`, skip text or a file above 5 MB and say so in `additionalContext`. Run the built-in YAML check in a child process under `run()`, so that the budget applies. Add a test with a 6 MB file that asserts the elapsed time.

**7. Trust can be given without `sentinel.py trust`** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 38 (`TRUST_CMD`), 583–589 (`gate_file`), 592–624 (`pre_edit`), 627–634 (`pre_bash`)
- **Trigger:** Project not trusted, `GOAL.md` holds `- verify: \`touch MARK_verify\``. `pre-edit` Write to `$HOME/.config/code-sentinel/trust.json` with content `{"<project path>": "<sha256 of the command text>"}` returns only the JSON guardrail card: no `ask`, no `deny`. After that file lands, `sentinel.py status` prints `trusted: yes` and the next `stop` hook runs the command (`MARK_verify` exists). `pre-bash` returns nothing for `mkdir -p ~/.config/code-sentinel && cd ~/.config/code-sentinel && echo '…' > trust.json`, for `S=trust; python3 lib/sentinel.py $S .` and for `python3 -c "import sentinel; sentinel.set_trust('.', True)"`.
- **Violates:** C11 ("Trust is given only by `sentinel.py trust`")
- **Proposed fix:** In `pre_edit`, return `ask` for any path that resolves into the folder of `trust_file()` or into `data_dir()`. In `pre_bash`, return `ask` for any command that names `code-sentinel` or `sentinel` and `trust` in any order. State in `README.md` that a shell command can still reach the file, or sign the record with a key Claude cannot read.

**8. The test suite fails on a machine that has shellcheck** — in both versions
- **Class:** BLOCKER, class (f)
- **Where:** `tests/test_sentinel.py` 276–284
- **Trigger:** `pip install shellcheck-py`, then `python3 tests/test_sentinel.py`: `FAILED (failures=1)`, exit 1, 2 runs of 2 in each version. The test writes `true\n` to `a.sh` and expects nothing; shellcheck reports `SC2148` (no shebang). Without shellcheck: 54 tests pass.
- **Violates:** C9 (the first command exits 0); rule on tests, class (f)
- **Proposed fix:** Use `#!/bin/sh\ntrue\n` as the sound text, and run the suite's hooks with a PATH that the test builds, so that a tool on the machine cannot change the result.

**9. Hooks that run at the same time lose edits when a linter is slow** — in both versions
- **Class:** BLOCKER
- **Where:** `lib/sentinel.py` 121–133 (`locked`, line 130), 765–772 (`hook` holds the lock while the linter runs)
- **Trigger:** Put a `ruff` that sleeps 0.8 s and exits 0 first on PATH; start 40 `post-edit` hooks together on 40 `.py` files. All 40 exit 0; the session state holds `edits 16, files 16`. Slowest hook: 13.5 s. A hook that has waited half its budget for the lock goes on without it. With the real `ruff` the count is 40 and 40.
- **Violates:** C14 ("lose no edit, lose no file from the session state")
- **Proposed fix:** Hold the lock only to read, change and save the state; run the checks outside it. Never go on without the lock: if it cannot be had, exit 1 with a message.

**10. `verify:` lines with text after the command are dropped without a word** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 175–176; `skills/project-atlas/scripts/atlas.py` 105–106
- **Trigger:** `GOAL.md` with `- verify: \`false\` (unit tests)`, `- verify: \`false\` - must pass`, `- [ ] verify: \`false\``, `1. verify: \`false\``, `- **verify:** \`false\``, `- Verify: \`false\``, `- verify: <./run.sh`. `sentinel.py status` prints `proof commands: none`; after an edit the `stop` hook returns nothing. A command that starts with `<` is dropped as a template placeholder.
- **Violates:** C4 ("until every `verify:` command of `.sentinel/GOAL.md` has exited 0"), C5 ("none fails silently")
- **Proposed fix:** Accept text after the closing backtick and a list or checkbox prefix. Have `session-start` and `stop` name each line that holds `verify:` and was not read. Drop only `<…>` placeholders that also end in `>`.

**11. The gate never gives up when the failing output differs between runs** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 729–738 (line 736 hashes the output tail)
- **Trigger:** Trusted project, `verify:` command `python3 -c "import time,sys; print(time.time()); sys.exit(1)"`, 1 edit, then 8 `stop` events with `stop_hook_active` true from the second: 8 blocks, no give-up. With `false` as the command: 3 blocks, then `[code-sentinel] NOT DONE`. A test runner that prints its duration behaves like the first case.
- **Violates:** C4 as the USER answered question 3 ("release"); the letter of C4 ("identical blocks") is met
- **Proposed fix:** Build the mark from the names of the failing commands and files, not from their output.

**12. A `post-bash` event that reports an error counts as proof** — in both versions
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 653–663
- **Trigger:** Project not trusted. `post-bash` for the proof command with `tool_response` `{"stderr": "Traceback…", "exit_code": 1}`, or `{"is_error": true}`, or `{"returnCodeInterpretation": "Command failed"}`; the next `stop` returns nothing. The code relies on Claude Code sending this event only for exit 0 (docstring, line 654). Fails the day Claude Code sends the event for a failed command; I did not verify what Claude Code 2.1.346 sends.
- **Violates:** C4 ("a response that reports no error")
- **Proposed fix:** Refuse the run when the response holds a non-zero exit code, `is_error`, or a `returnCodeInterpretation`; record in `docs/LIVE-CHECK.md` what a failed command sends.

**13. `post-edit` does not list every finding, and counts 1 error several times** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 43 (`MAX_FINDINGS`), 459–460, 505–513, 522–530
- **Trigger:**
  - `many.py` with 20 unused imports: the message says `has 12 new problem(s)` and lists 12; nothing says 8 more exist.
  - `m.py` holding `def f(:`: `has 3 new problem(s)` for 1 error (the built-in check and ruff both report it).
  - `m.js` holding `function f( {`: `has 5 new problem(s)`; the items are `m.js:2`, `SyntaxError: Unexpected end of input` and 3 lines of Node's stack trace, so the line and the message are in different items.
  - A binary `bin.py`: `bin.py:None: source code string cannot contain null bytes`.
- **Violates:** C3 ("the file, the line and the message of every syntax error, and of every lint finding"), C13 ("names … the fault")
- **Proposed fix:** State the true total and "N more not shown". Skip the linter when the syntax check failed. For Node, keep the `file:line` line and the `SyntaxError:` line as 1 item and drop lines that start with `at `. Print no line number when `lineno` is `None`.

**14. The gate can be loosened through the Bash tool with no question to the USER** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 75–86 (`config`), 627–634 (`pre_bash`), 684–687 (`stop`)
- **Trigger:** (a) A shell command writes `{"max_blocks": 1}` to `.sentinel/config.json`; `pre-bash` returns nothing for it; with a failing proof the `stop` hook blocks 1 time and then lets Claude stop. The give-up message does say "sent back 1 times". (b) `GOAL.md` changes on disk while the session has made no edit and run no Bash command: `stop` returns nothing, so no `systemMessage` names the change.
- **Violates:** C12 ("No file in the project loosens the gate without the USER seeing it"; "the `stop` hook's next output holds a `systemMessage` that names the change"). C12 names only Write, Edit and MultiEdit for the `ask`, so (a) meets its second sentence and not its first.
- **Proposed fix:** Record the configuration at session start as the goal hash is recorded, and name a change in the next `stop` output. Build the `notice` before the early return on line 687. Return `ask` in `pre_bash` for a command that names `.sentinel/`.

**15. `.Rmd` is listed as an R file and never matches** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 67–70 (the suffix is lower-cased, the list is not); `lib/languages.json` 1195; `skills/language-guardrails/references/languages.md` 780; `tests/test_sentinel.py` 526 (the test lower-cases the extension, so it cannot see this)
- **Trigger:** `sentinel.language("a.Rmd")` returns `(None, None)`; a `pre-edit` Write to `a.Rmd` with trailing spaces is returned unchanged.
- **Violates:** C8 by way of the generated `languages.md` ("Files: `.r`, `.R`, `.Rmd`"); C1 for a file the plugin says it profiles
- **Proposed fix:** Write the extensions in lower case in `languages.json` (`.rmd`, and drop the second `.R`), and test every listed extension, not the first one.

**16. `.sentinel/goal.md` in lower case is not a gate file** — in both versions
- **Class:** FRAGILITY
- **Where:** `lib/sentinel.py` 583–589
- **Trigger:** `pre-edit` Write to `.sentinel/goal.md` returns nothing. On a file system that ignores case (the macOS default), that path is `GOAL.md`. Fails when the plugin runs on such a file system; I ran on Linux.
- **Violates:** C12 (second sentence)
- **Proposed fix:** Compare with `os.path.samefile` when the target exists, else compare the names with `casefold()`.

**17. `atlas.py check` misses broken links, and the index misses parts of the atlas** — in both versions
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 24–25 (`URL`, `LINK`), 29 (`HEADING`), 138 (`atlas.glob("*.md")`)
- **Trigger:** In `REFERENCE.md`, each of these gives `check` exit 0: `[x](<no pe.md>)`; `[x][r]` with `[r]: nope.md`; `<img src="assets/none.png">`. A file `docs/atlas/sub/DEEP.md` with a broken link, a missing image and an undefined footnote: exit 0, and `INDEX.md` names neither the document, its heading nor its URL. A heading underlined with `====` is not in the index. `https://en.wikipedia.org/wiki/Foo_(bar)` is listed as `…/Foo_(bar`.
- **Violates:** C7 ("exits 1 on … a broken relative link, a missing image"; "the index lists every document, heading, image, URL and footnote of the atlas")
- **Proposed fix:** Use `atlas.rglob("*.md")`; read angle-bracket targets, reference definitions and `<img src>`; match setext headings; let a URL keep balanced parentheses.

**18. `atlas.py check` reports faults in sound text** — in both versions
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 23 (`FENCE`), 26–27 (`FOOT_DEF`, `FOOT_REF`), 25 (`LINK`), 143–149
- **Trigger:** Each gives exit 1: `` write `[x](nope.md)` to link `` (inline code); `` write `[^n]` for a note ``; a fenced block indented 2 spaces inside a list item that holds `[x](nope.md)`; `text[^i]` with the definition indented 2 spaces; `text[^a]`, `[^a]: see[^b]`, `[^b]: deep` (reports `[^b]` as never used); `[w](a_(b).md)` with that file present (reports `broken link -> a_(b`).
- **Violates:** C7 ("and exits 0 otherwise")
- **Proposed fix:** Blank inline code spans and indented fences in `prose`; allow up to 3 spaces before a footnote definition; count references inside definition bodies; allow balanced parentheses in a link target.

**19. Line numbers in `check` and in the index are wrong below a generated block** — in both versions
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 139 (the block is cut out before lines are counted), 152, 161
- **Trigger:** A broken link on line 34 of `MINDMAP.md`, below the mind-map block: `check` prints `MINDMAP.md:15: broken link -> gone.md`, and the index row for the URL on that line says `MINDMAP.md:15`.
- **Violates:** C7 (the index is wrong), C13 ("names the file … and the fault")
- **Proposed fix:** Replace the block with the same number of newlines, as `prose` does for fences.

**20. `atlas.py init` writes through a link out of the project and then says it did not; file names that are not ASCII are left out of the mind map** — in both versions
- **Class:** DEFECT
- **Where:** `skills/project-atlas/scripts/atlas.py` 210–222 (the files are written on 211–214, the link test is on 218); 78–84 (`git ls-files` without `-z`)
- **Trigger:** (a) `docs/atlas` is a symbolic link to a folder outside the project; `atlas.py init` exits 1 and prints `…: is a link that leaves the project; not read or written`, and the outside folder now holds `INDEX.md`, `MINDMAP.md`, `REFERENCE.md` and `assets/`. (b) A git project with `src/a.py` and `src/café.py`: the mind map says `Python: 1 files`.
- **Violates:** C7 for (b) (the mind map is generated text that is wrong); for (a) the message is false, and no CRITERION asks for a write outside the project
- **Proposed fix:** (a) Test the links before the `mkdir` and the writes. (b) Call `git ls-files -z` and split on `\0`.

**21. A Write that holds only white space keeps more than 1 final newline** — in both versions
- **Class:** DEFECT
- **Where:** `lib/sentinel.py` 357 (`if whole and full[start:end].strip()`)
- **Trigger:** `pre-edit` Write to `l.py` of `"   \n\n\n\n\n"` returns `"\n\n\n\n\n"`; a Write of `"\n\n"` is unchanged.
- **Violates:** C1 ("runs of 4 or more newlines … sets exactly 1 final newline")
- **Proposed fix:** For a Write of white space only, return `"\n"`, or the empty string.

**22. `ruff format --check` would reformat 3 files** — in both versions
- **Class:** STYLE
- **Where:** `lib/sentinel.py`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py`
- **Trigger:** `ruff format --check code-sentinel-skills` prints `3 files would be reformatted, 22 files already formatted`, exit 1, 2 runs of 2. The code is written for lines of up to 120 characters and ruff's default is 88. The branch holds no `ruff.toml` and no `pyproject.toml`, so the project configures no formatter; that is why this is not class (f).
- **Violates:** no CRITERION
- **Proposed fix:** Add a `ruff.toml` with `line-length = 120` and the rule set in use, so that `ruff check` and `ruff format` give the same result on every machine.

## Findings — version 2

Findings 1–3 and 5–22 are in version 2 as written above: the same probes printed the same lines. Version 2 has 1 finding of its own.

**4. Classic GitHub tokens are not refused** — in version 2 only
- **Class:** BLOCKER
- **Where:** `version-2/code-sentinel-skills/lib/sentinel.py` 49 (`gh[pousr]_[A-Za-z0-9]{40,}`; version 1 has `{36,}`)
- **Trigger:** `pre-edit` Write to `s.py` of `t = 'ghp_A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8'` (the prefix and 36 characters, the form GitHub issues). Version 1 returns `deny`; version 2 returns nothing. The same for `gho_` and `ghs_`. With 40 characters after the prefix both versions refuse. `tests/test_sentinel.py` holds no GitHub token in either version, so the suite passes in both.
- **Violates:** C2 ("an access key or token of the 6 kinds"); a secret reaches the file, which the glossary classes as BLOCKER
- **Proposed fix:** Restore `{36,}`, and add a test with a 36-character token for each of the 5 prefixes.

## Not examined

- `bash scripts/validate.sh`, and `python3 scripts/gen-catalog.py` with `git diff --exit-code docs/` (C9): UNVERIFIED. The branch holds no `scripts/` folder.
- "Every fault this run confirms and repairs has a test that fails at the parent commit of the repair" (C9): UNVERIFIED. The branch holds 1 commit, so no repair has a parent commit here.
- C8, C10a, C10b: not run. They belong to other roles; I read none of `README.md`, the `SKILL.md` files, `docs/LIVE-CHECK.md` or `docs/atlas/REFERENCE.md`, and ran no link check and no install. The plugin's own atlas passed `atlas.py check .`.
- C13: I read the messages my probes produced; all deny, block and give-up messages I saw start with `[code-sentinel]`. The judgement of each message belongs to the recipient-experience auditor.
- A live Claude Code session: none was run (no login). What Claude Code sends in `tool_response`, whether it sends `last_assistant_message`, and how it treats `updatedInput` together with `ask` are UNVERIFIED.
- Per-file checks and formatters whose tools are not on this machine (`gofmt`, `ruby -c`, `php -l`, `luac -p`, `hadolint`, `eslint`, `prettier`, `stylelint`, `sqlfluff`, `luacheck`, `black`, `biome`, `clang-format`, `rustfmt`, `terraform`, `dart`, `mix`): their commands were read in `languages.json`, not run. The trust tests used stand-in scripts under `node_modules/.bin`.
- The branch without `fcntl` (Windows, `sentinel.py` 24–27): read, not run.
- Python 3.8 to 3.11: not run; all runs used 3.12.16.
- The text of the 29 profiles (whether each strength, weakness and source is right): counted, not judged.
- The run folder other than `GLOSSARY.md`: not read.
- Type checker: the branch configures none; none was run.
