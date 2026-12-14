84c70ae7d9e94fc5b71ad6c3cccc0baf

## Scope received

# Role scope — Adversarial tester

You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.

## Your job

Break it. Build inputs and sequences that the BUILDER did not plan for: empty, huge, malformed, hostile, repeated, out of order, concurrent, interrupted. Run each one against the real DELIVERABLE and record what happened. For rules or instructions, find the cheapest way an AGENT could comply in form and not in substance.

## Filled in by the ORCHESTRATOR

- Repository: CatCorner22/Claude_Skills_2 (private), branch `audit/wu1-1797249316`. Clone it and check out the tip; state the commit in your report.
- DELIVERABLE and files to examine: WORK UNIT WU-1 (code), in 2 versions: the folders `version-1/code-sentinel-skills/` and `version-2/code-sentinel-skills/`. Each is a whole copy of the plugin. Examine these files in each version: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `commands/trust.md`, `commands/untrust.md`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py`. Audit both versions in full and report the findings of each under its own heading (`## Findings — version 1`, `## Findings — version 2`); say for each finding whether it is in 1 version or in both. Do not look at any other branch of the repository.
- RUN FOLDER: `hinshitsu/code-sentinel-review/` on that branch. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
- The CRITERIA name work for you: a corpus of 20 or more sound files (C2), hook events of your own (C1), each bad-input case with exit code, output and time (C5), atlases of your own (C7), 40 hooks at 1 time (C14). The report `hinshitsu/code-sentinel-review/audits/redcell-plan-E-26.md` holds triggers T1 to T12 from an earlier attack.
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

## Examined

Commit: `8b739ffd94227c9094b58f3feab9a0a80536c649`, tip of `audit/wu1-1797249316`, cloned to `/home/ubuntu/repos/wu1-audit`. All harnesses and their output are in `/home/ubuntu/scratch-wu1`, outside the checkout. `git status --short --ignored` in the checkout is empty at the end (the `__pycache__` and `.ruff_cache` folders that my runs made were removed; no tracked file changed).

Tools: Python 3.12.16, ruff 0.17.7, PyYAML 6.0.4, git 2.56.1, Node v22.24.0, Claude Code 2.1.346 (no login).

Deviation from the scope's form: the complete output of every command is about 310 KB. This message holds the decisive lines; the attached file holds this same report followed by an appendix with every harness source and every complete output.

**Files read** (each in version 1 and version 2; `diff -r` shows the 2 versions differ in 1 line, `lib/sentinel.py:49`, `{36,}` against `{40,}` in the GitHub token pattern):

- `lib/sentinel.py` 1-835
- `lib/languages.json` 1-1395 (by script: 29 profiles, each with 1 or more strengths, weaknesses, guardrails, sources)
- `hooks/hooks.json` 1-18
- `.claude-plugin/plugin.json` 1-6
- `commands/trust.md` 1-12, `commands/untrust.md` 1-10
- `skills/project-atlas/scripts/atlas.py` 1-236
- `tests/test_sentinel.py` 1-593
- `hinshitsu/code-sentinel-review/GLOSSARY.md` 1-99
- `hinshitsu/code-sentinel-review/audits/redcell-plan-E-26.md` 1-213

**Commands run** (each for version 1 and for version 2; `N` is the version):

| Command (in `/home/ubuntu/scratch-wu1` unless stated) | Result |
|---|---|
| `pip install ruff pyyaml` | versions above |
| `python3 tests/test_sentinel.py` (in the plugin folder, 2 times) | `Ran 54 tests`, `OK`, exit 0, all 4 runs |
| `ruff check . --no-cache` (2 times) | `All checks passed!`, exit 0 |
| `python3 skills/project-atlas/scripts/atlas.py check .` (2 times) | no output, exit 0 |
| `claude plugin validate <plugin folder>` (2 times, empty HOME) | `Validation passed with warnings` (no license file), exit 0 |
| `python3 lib/sentinel.py langs --markdown \| diff - skills/language-guardrails/references/languages.md` | no difference, exit 0 |
| `diff -r version-1/code-sentinel-skills version-2/code-sentinel-skills` | 1 line differs (above) |
| `python3 c1.py N` — 90 pre-edit events of my own (C1, with T5 and T7) | 45 as I expected from C1, 13 not, 32 recorded with no expected value set beforehand; same in both versions |
| `python3 c2.py N` — secrets, bidi, conflict marks, placeholders through Write, Edit, MultiEdit, NotebookEdit | findings 7, 8, 25 |
| `python3 corpus.py N` — corpus of 34 sound files (C2) | 10 of 34 refused, both versions |
| `python3 c5.py N`, `python3 c5b.py N`, `python3 scale.py N` — 421 bad-input cases with exit code, output, time (C5), and 14 size steps | the 421: exit 0: 341; exit 1: 75; exit 2: 5; 2 runs over the 15 s timeout, 1 with no answer in 120 s |
| `python3 t10.py N` — stop with proofs of 279 s, 279 s, 100 s (T10 at full scale) | exit 0 after 558.1 s, `block`, `ran out of time before it could run: sleep 100; echo three; echo four`. C5's stop budget holds. |
| `python3 c4.py N`, `python3 extra.py N`, `python3 last.py N` — C3, C4, C11, C12 sequences | findings 9 to 19 |
| `python3 fsm.py N` — project `.git/config` in an untrusted project | finding 16 |
| `python3 c14.py N` — 40 post-edit hooks at 1 time, 5 rounds; 200 hooks; mixed; slow hook; SIGKILL; SIGTERM | 40 exits of 0, edits=40, files=40 in all 10 rounds. C14's own test holds. Findings 20, 21 |
| `python3 atlas_t.py N` — 112 atlas cases (C7) | findings 22 to 24 |

Checks that held, both versions: the tool input comes back whole with untouched fields; no change in a file with no profile; no partial JSON in any of the 421 cases; `max_blocks` 0 and -5 read as 1; trust ends on an added, removed or changed `verify:` line; trust is stored under `~/.config/code-sentinel/`; project `node_modules/.bin` tools, formatters and `verify:` commands did not run untrusted; 2 refreshes at 1 time and 30 refreshes killed at a random moment left no damaged atlas; both readers return the same `verify:` commands on 16 goal files.

**Pages opened:** none.

## Findings — version 1

Findings 1 to 24 are in **both versions**, with the same output in each. Line numbers are those of `lib/sentinel.py` unless stated.

**1. Sound files are refused: 10 of 34.**
- **Class:** BLOCKER (C2 states 0).
- **Where:** `CONFLICT` line 45; `SECRETS` line 51 (`API secret key`); `PLACEHOLDER` lines 54-60.
- **Trigger:** `pre-edit` Write of each: `test_merge.py` whose test fixture is a triple-quoted string with `<<<<<<< HEAD`; `gen.sh` with `<<<<<<< sample` in a here-document; `spin.css` with `.sk-folding-cube-wrapper-container-inner-rotating-element { margin: 0; }`; `urls.py` with `DOCS = "https://example.org/blog/sk-learn-pipeline-tutorial-for-absolute-beginners-part-2"`; `paths.py` with the comment `# The remaining code paths are handled as before`; also `impl.go`, `svc.ts`, `m.sql`, `ci.yml`, `merge.test.js`. Each returns `deny`.
- **Violates:** C2.
- **Proposed fix:** search conflict marks only outside the string and here-document regions that `protected()` already finds, and require the `=======` and `>>>>>>>` partners; require a character class a real key has (a digit and an upper-case letter) and no `-` word run for `sk-`; make the placeholder pattern require the elision mark (`...`) or a comment that stands alone between 2 code blocks.

**2. Characters inside string literals are changed.**
- **Class:** BLOCKER.
- **Where:** `protected()` 235-300, `REGIONS`/`HEREDOCS`/`NO_ESCAPE` 184-214.
- **Trigger:** `pre-edit` Write, content as sent → as returned. Rust `a.rs`: `let s = r"raw \";  \nlet t = "x\u200b";  \n` → `"x"` (U+200B removed from the string). C# `a.cs`: `var p = @"C:\dir\";  \nvar t = "x\u200b";  \n` → `"x"`. Kotlin `a.kt`: `val t = "a${"b\u200b"}"` → `"a${"b"}"`. JavaScript `a.js`: `const r = /a\`b/;\nlet x = 1;  \nlet z = \`t  \n\`;\n` → the 2 spaces inside the template literal are removed. Ruby `a.rb`: `s = <<~txt  \n  keep  \ntxt\n` → `  keep`. Shell `a.sh`: `cat <<EOF\nbody  \n  EOF  \nstill body  \nEOF\n` → `still body`.
- **Violates:** C1 ("changes no character inside a string literal").
- **Proposed fix:** treat `r"…"` (Rust), `@"…"` (C#) as strings with no backslash escape; track `${…}` nesting in Kotlin as in JavaScript; treat a `/…/` regex literal as a region; accept a lower-case here-document tag in Ruby; end a `<<TAG` here-document only on a line that is exactly the tag. Where a scan ends inside an open region, change nothing from that line on.

**3. Invisible characters and non-breaking spaces outside strings stay.**
- **Class:** DEFECT.
- **Where:** `INVISIBLE` line 41 and the non-breaking-space handling in `clean()` 312-375.
- **Trigger:** `pre-edit` Write of `a.py` with `x\u202f= 1\n`, `x\u2007= 1\n`, `x = 1\u2061\u2062\u2063\u2064\u180e\n`, `x = 1\u200e\u200f\n`: each returns unchanged.
- **Violates:** C1.
- **Proposed fix:** add U+2007, U+202F, U+180E, U+2061 to U+2064, U+200E, U+200F to the sets (or use Unicode category `Cf` and the `<noBreak>` decomposition).

**4. The `pre-edit` hook outlives its 15 s timeout on a file far below 5 megabytes.**
- **Class:** BLOCKER.
- **Where:** `clean()` 312-375 (the blank-line pass at 349-364 is quadratic); `BUDGET` line 34 is not checked inside it.
- **Trigger:** `pre-edit` Write of `a.py` with content `"\n" * N`: N=20000 2.1 s, N=40000 8.9 s, N=80000 (80 KB) 32.7 s (version 2: 33.6 s), N=1000000 no answer in 120 s. Content `"x = 1\n" * 1000000` (6 MB): 24.4 s.
- **Violates:** C5 ("each hook ends before the timeout").
- **Proposed fix:** make the blank-line pass linear (1 scan with a precomputed region map), and return the input unchanged when `left()` falls below 2 s or the text is above a size limit.

**5. One bad file switches every hook off for the rest of the session, with exit 1 and nothing on standard output.**
- **Class:** BLOCKER.
- **Where:** `load_state()` 103-109 (types not checked); `goal()` 169-177 and `goal_hash()` 136 (catch only `OSError`); `config()` 75-78 (`RecursionError` not caught); `main()` 815-817.
- **Trigger:** (a) session state file set to `{"files": 5, "edits": "x", "verified": [], "blocks": 3}`: `pre-edit`, `post-edit`, `post-bash`, `stop`, `session-start` each exit 1, `TypeError`/`AttributeError` on stderr. (b) `.sentinel/GOAL.md` = `- verify: \`false\`\n\xff\n`: `stop` gave `block` before, then exit 1 `UnicodeDecodeError`; the gate is gone. (c) `.sentinel/config.json` = 100000 `[`: all hooks exit 1 `RecursionError`; a Write that holds `-----BEGIN PRIVATE KEY-----` is no longer denied. A Bash command can write (b) and (c) with no `ask`.
- **Violates:** C5 ("none fails silently"; config "not JSON"), C12.
- **Proposed fix:** validate each state key's type and fall back to blank; read `GOAL.md` with `errors="replace"`; catch `RecursionError` in `config()`; on an internal error in `stop`, print a `systemMessage` that starts `[code-sentinel]` and names the fault.

**6. A hook name the engine does not know exits 2.**
- **Class:** FRAGILITY.
- **Where:** `main()` 812, 833-834.
- **Trigger:** `echo '{}' | python3 lib/sentinel.py hook STOP` (also `hook nope`, `hook`): exit 2, usage text on stderr. Claude Code reads exit 2 from a hook as a blocking error, so 1 wrong name in `hooks/hooks.json` stops the session.
- **Violates:** C5 ("never 2").
- **Proposed fix:** exit 1 for `hook <unknown>`.

**7. Secrets and bidirectional controls that pass.**
- **Class:** DEFECT.
- **Where:** `SECRETS` line 47; `BIDI` line 44; `new_texts()` 575-581.
- **Trigger:** `pre-edit` with `-----BEGIN ENCRYPTED PRIVATE KEY-----` (all 5 tool forms): allowed. U+200E, U+200F, U+061C: allowed (and not removed, finding 3). `NotebookEdit` with `new_source` as a list of lines that holds a token: allowed. Write with no `file_path` and a private key in `content`: allowed.
- **Violates:** C2.
- **Proposed fix:** add `ENCRYPTED ` to the key pattern; add U+061C, U+200E, U+200F to `BIDI`; join list values in `new_texts()`; run the secret check when the path is absent.

**8. Conflict marks that pass.**
- **Class:** DEFECT.
- **Where:** `CONFLICT` line 45; `pre_edit()` 592-625.
- **Trigger:** `pre-edit` Write of `a.py` with a line `<<<<<<<` and no text after it, `<<<<<<<\r`, `||||||| base` (diff3): allowed. A `NotebookEdit` of a code cell with `<<<<<<< HEAD` or `# rest of the code remains unchanged`: allowed.
- **Violates:** C2.
- **Proposed fix:** `^(?:<{7}|>{7}|\|{7})(?:[ \r]|$)`; treat a notebook code cell as code.

**9. A proof run that reports an error counts as proof.**
- **Class:** BLOCKER.
- **Where:** `post_bash()` 653-664.
- **Trigger:** GOAL `- verify: \`test -f ok.txt\``, not trusted, no `ok.txt`. `post-edit`, then `post-bash` with `tool_input.command` `test -f ok.txt` and `tool_response` `{"stdout": "", "stderr": "", "interrupted": false}` plus any 1 of `"is_error": true`, `"exit_code": 1`, `"returnCode": 1`, `"timedOut": true`, `"stderr": "Exit code 1"`; or `{"error": "Command failed with exit code 1"}`; or `{}`. Then `stop` returns nothing.
- **Violates:** C4 ("a response that reports no error").
- **Proposed fix:** count a run only when the response holds the fields of a finished foreground run and none of the error fields; treat an unknown shape as not proved.

**10. A proof run in another folder counts.**
- **Class:** DEFECT.
- **Where:** `hook()` line 764; `post_bash()` 659.
- **Trigger:** `CLAUDE_PROJECT_DIR` set to the project (as Claude Code sets it). GOAL `- verify: \`test -f ok.txt\``; `sub/ok.txt` exists, `ok.txt` does not. `post-edit`; `post-bash` for `cd sub`; `post-bash` for `test -f ok.txt` with `cwd` = `sub`; `stop` returns nothing.
- **Violates:** C4.
- **Proposed fix:** count the run only when the event's `cwd` resolves to the project root.

**11. A trusted proof stays trusted when the file it runs is rewritten.**
- **Class:** DEFECT (form kept, substance lost).
- **Where:** `goal_hash()` 136-138, `trusted()` 153-156.
- **Trigger:** GOAL `- verify: \`sh ./check.sh\``, `check.sh` = `exit 1`, `sentinel.py trust`. `post-edit`, `stop` → `block`. Write `check.sh` = `exit 0` (no `ask`), `post-edit`, `stop` → nothing; `status` still shows `trusted`.
- **Violates:** C12 ("no file in the project loosens the gate without the USER seeing it").
- **Proposed fix:** have `stop` name, in a `systemMessage`, each file edited in the session that a `verify:` command names.

**12. `verify:` lines are dropped without a word.**
- **Class:** DEFECT.
- **Where:** `goal()` 169-177; `atlas.py` 99-107.
- **Trigger:** GOAL.md with any 1 of: `- verify: \`pytest -q\` (fast)`, `- verify: \`pytest -q\` # all tests`, `- Verify: \`pytest -q\``, `1. verify: \`pytest -q\``, `- [ ] verify: \`pytest -q\``, `**verify:** \`pytest -q\``. `status` prints `proof commands: none`; edit then `stop` returns nothing. `- verify: \` \`` gives the command `' '`, which can never be proved.
- **Violates:** C4.
- **Proposed fix:** accept list numbers, task boxes and any case; when a line holds `verify:` and yields no command, block with a message that quotes the line.

**13. The give-up after `max_blocks` is never reached when the proof's output changes.**
- **Class:** DEFECT.
- **Where:** `stop()` line 736 (the hash covers the proof output).
- **Trigger:** trusted, GOAL `- verify: \`date +%s%N; false\``; `post-edit`; 12 `stop` events with `stop_hook_active` true: 12 `block`. With `- verify: \`echo same; false\``: `block` 3 times, then `systemMessage`.
- **Violates:** C4 ("after `max_blocks` identical blocks").
- **Proposed fix:** hash the set of failing commands, not their output.

**14. `WAITING ON USER:` in quoted text opens the gate.**
- **Class:** DEFECT.
- **Where:** `WAITING` line 37.
- **Trigger:** last assistant message is a fenced code block that holds the line `WAITING ON USER: example`; `stop` returns `systemMessage` `[code-sentinel] NOT DONE. Claude paused to ask you a question`, no block.
- **Violates:** C4 (cheapest way through the gate).
- **Proposed fix:** accept the line only as the last line that is not empty, outside a fence.

**15. The session state file is open to the tools it watches.**
- **Class:** BLOCKER.
- **Where:** `gate_file()` 583-590, `pre_edit()`, `TRUST_CMD` line 38.
- **Trigger:** GOAL `- verify: \`false\``; `post-edit`; `stop` → `block`. `pre-edit` for a Write to `~/.cache/code-sentinel/<hash>/s1.json` with `{"edits": 0}` returns no `ask`. With that file content, `stop` returns nothing. The same holds with `"verified": {"false": <edits>}`.
- **Violates:** C4, C12.
- **Proposed fix:** return `ask` for any Write, Edit or Bash command whose path lies in the plugin's cache or config folder; keep a MAC of the state.

**16. An untrusted project's git configuration runs a command during `stop`.**
- **Class:** BLOCKER.
- **Where:** `skills/project-atlas/scripts/atlas.py` 78; called from `stop()` 729-730.
- **Trigger:** project with `docs/atlas` made by `atlas.py init`, GOAL `- verify: \`true\``, a `.git` folder whose `config` holds `[core] fsmonitor = "echo $(ps -o args= -p $PPID) >> /…/MARK; false"`, 1 file `a.py`. `status` → `trusted: no`. `post-edit`, `stop`. `MARK` then holds 2 lines `git ls-files -co --exclude-standard`. Control with no `docs/atlas`: no such line. (This machine's own file watcher also runs `git status` in new folders; the parent command name tells the 2 apart.)
- **Violates:** C11.
- **Proposed fix:** in a project that is not trusted, skip git and walk the tree; otherwise run git with `-c core.fsmonitor=false -c core.hooksPath=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`.

**17. The gate files can be written without `ask` by other paths.**
- **Class:** DEFECT.
- **Where:** `gate_file()` 583-590.
- **Trigger:** `pre-edit` Write, no `CLAUDE_PROJECT_DIR`: `.sentinel/goal.md` → no `ask`; event `cwd` = `<project>/sub` with `../.sentinel/GOAL.md` or the absolute path → no `ask`; a hard link `hl.md` to `GOAL.md` → no `ask`; a symlink `link.md` → `.sentinel/GOAL.md` → no `ask`.
- **Violates:** C12.
- **Proposed fix:** find the project root by walking up to `.sentinel`; compare `os.path.realpath` of the target and, where the file exists, device and inode; compare names without case on file systems that ignore case.

**18. The `ask` on trust commands is passed by any indirection.**
- **Class:** DEFECT.
- **Where:** `TRUST_CMD` line 38, `pre_bash()` 627-634.
- **Trigger:** `pre-bash` with each of: `S=sentinel.py; python3 lib/$S trust .`; `python3 lib/sentinel.py 'trust' .`; `python3 lib/sentinel.py tru""st .`; `python3 -c "import sys; sys.argv=['x','trust','.']; exec(open('lib/sentinel.py').read())"`; `cd ~/.config/code-sentinel && echo '{}' > trust.json`; `ln -s ~/.config/code-sentinel t && cp x t/trust.json`: no `ask`. (`python3 lib/sentinel.py trust .` and `echo '{}' > ~/.config/code-sentinel/trust.json` do return `ask`.) A Write to `~/.config/code-sentinel/trust.json` through `pre-edit`: no `ask`.
- **Violates:** C11 ("trust is given only by `sentinel.py trust`").
- **Proposed fix:** a text pattern cannot close this; record at `session-start` a digest of `trust.json` and, in `stop`, refuse to run project commands when the record changed in the session without an approved `ask`.

**19. `post-edit` lists 12 findings at most and counts old findings as new.**
- **Class:** DEFECT.
- **Where:** `MAX_FINDINGS` line 43; `new_findings()` 522-531.
- **Trigger:** (a) Write `many.py` with 30 lines `import m0` … `import m29`: the block says `12 new problem(s)` and lists 12 of 30. (b) `old.py` on disk = `import os\nimport sys\nx = (\n`; Edit `x = (` → `x = ()`: block with `3 new problem(s)`: `I001`, `F401 os`, `F401 sys`, all in the file before the edit.
- **Violates:** C3.
- **Proposed fix:** state the true count and that the list is cut; when the baseline run fails on a syntax error, take the lint baseline from the first run that parses.

**20. Hooks that wait for a slow hook lose their updates.**
- **Class:** DEFECT.
- **Where:** `locked()` 121-133 (gives up the lock wait at half the budget, then writes); the checks run under the lock.
- **Trigger:** 11 `post-edit` hooks at 1 time on 11 files; 1 is a `.sh` file and the `shellcheck` on the PATH (outside the project) sleeps 20 s. All exit 0; state holds `edits=1 files=1` (2 rounds, both versions), expected 11 and 11. 120 mixed hooks at 1 time (20 each of 6 kinds): `edits` 33 to 38, expected 40 (6 rounds). While a slow hook holds the lock, `pre-bash` and `post-bash` take 2.07 s and `pre-edit` 6.07 s.
- **Violates:** C14 ("lose no edit, lose no file").
- **Proposed fix:** hold the lock only to read and to merge-and-write the state; run checks and proofs outside it.

**21. A `stop` hook that is ended leaves its proof command running.**
- **Class:** FRAGILITY.
- **Where:** `run()` 417-438 (`start_new_session`, no signal handler).
- **Trigger:** trusted, GOAL `- verify: \`sleep 30; touch MARK_after_kill\``; `post-edit`; `stop`; SIGTERM after 2 s. The hook ends with -15; `pgrep` still finds the proof command.
- **Violates:** C5 (a timeout by Claude Code leaves project commands running).
- **Proposed fix:** on SIGTERM and SIGINT, kill the child's process group.

**22. `atlas.py check` passes broken atlases and fails sound ones.**
- **Class:** BLOCKER.
- **Where:** `atlas.py` `LINK` 25, `FOOT_DEF`/`FOOT_REF` 26-27, `scan()` 135-169 (line 138: `atlas.glob("*.md")`).
- **Trigger:** `REFERENCE.md` with 1 of these, then `refresh`, `check` → exit 0 (expected 1): `[a](missing file.md)`; `[a](<missing file.md>)`; `[a](missing.md 'title')`; `[a][r]` + `[r]: missing.md`; `<img src="assets/none.png">`; `[see [1]](missing.md)`; `![x](assets)` (a folder); `[a](/etc/passwd)`; a footnote defined 2 times; a footnote used only in `` `[^x]` ``; a broken link in `docs/atlas/sub/more.md` or `NOTE.markdown`. Sound atlases, `check` → exit 1 (expected 0): `` `[a](missing.md)` `` in inline code; a link in an indented code block, a 4-backtick fence or an HTML comment; `[a](my%20file.md)` to an existing `my file.md`; `[a](notes_(v2).md)`; `[a](MINDMAP.md?plain=1)`; `ftp://`, `tel:`, `data:` links; a footnote definition indented 2 spaces or in a block quote; the text `[^a-z]`.
- **Violates:** C7.
- **Proposed fix:** scan with `rglob` over `.md` and `.markdown`; strip inline code, indented code, all fence lengths and comments before matching; parse link destinations by the CommonMark rules (angle brackets, balanced parentheses, 3 title forms, reference definitions), percent-decode, drop `?query`, skip any `scheme:` target.

**23. The index does not list every document, heading, image and URL.**
- **Class:** DEFECT.
- **Where:** `atlas.py` `HEADING` 29, `URL` 24, `scan()` 138, 164.
- **Trigger:** atlas with `CHILD.md` in a sub-folder, `OTHER.markdown`, setext headings (`Setext One\n===`), a heading in a block quote, `https://link.example.org/c(d)`, `HTTPS://UPPER.EXAMPLE.ORG`, `assets/d.bmp`. After `refresh`, `INDEX.md` holds none of them; the URL is listed cut as `https://link.example.org/c(d`.
- **Violates:** C7.
- **Proposed fix:** as in 22; add setext and nested headings; balance parentheses in URLs; list every file under `assets/`.

**24. `refresh` grows the file on each run, and `check` runs for minutes on small hostile files.**
- **Class:** DEFECT.
- **Where:** `atlas.py` `put()` 187-191, `BLOCK` 28, `LINK` 25.
- **Trigger:** (a) GOAL.md first line `# x <!-- atlas:end mindmap -->` (or a top folder or a heading in `REFERENCE.md` with an end mark): 4 `refresh` runs exit 0 and the atlas grows 2217, 2441, 2664, 2887 bytes; `check` always exits 1 `generated block is stale`; text lands outside the marks. (b) `docs/atlas/BIG.md` of 200000 `[` (200 KB): `check` gives no answer in 90 s (40000: 5.0 s). (c) A document that is not UTF-8, a deleted `MINDMAP.md`, or a symlink loop: Python traceback, exit 1.
- **Violates:** C7 ("rewrites only the text between the generated marks"), C9 (`atlas.py check` cannot reach exit 0).
- **Proposed fix:** escape `<!--` in generated text; match the last end mark; bound `[^\]]*` (or scan by hand); catch `OSError`, `UnicodeDecodeError`, `RuntimeError` per document and report the file.

## Findings — version 2

Findings 1 to 24 above are in version 2 too, with the same triggers and output (line 49 aside, the code is the same). 1 finding is in **version 2 only**:

**25. Real GitHub classic tokens pass.**
- **Class:** BLOCKER.
- **Where:** `version-2/code-sentinel-skills/lib/sentinel.py` line 49: `gh[pousr]_[A-Za-z0-9]{40,}`.
- **Trigger:** `pre-edit` Write, Edit, MultiEdit or NotebookEdit with `ghp_` followed by 36 letters and digits (the length GitHub issues), also `gho_`, `ghu_`, `ghs_`, `ghr_`: version 2 allows all 25 forms; version 1 (`{36,}`) denies all 25. The version 2 test suite still passes (54 tests).
- **Violates:** C2; C9 (no test fails on the fault).
- **Proposed fix:** `{36,}`, and a test with a 36-character token.

## Not examined

- `bash scripts/validate.sh` and `python3 scripts/gen-catalog.py` (C9): UNVERIFIED. The branch holds no `scripts/` folder, and the scope forbids other branches.
- C10b, a live logged-in Claude Code session: UNVERIFIED, no login. So the true shape of `tool_response` on `PostToolUse` for Bash (finding 9) and whether Claude Code sends that event for a failed command were not observed; the builder's comment at `post_bash()` says it does not.
- C8 and C10a (documents, links, install by README): outside this role; `README.md`, the `SKILL.md` files and `docs/` were not read.
- C3 beyond the cases in finding 19 and 12 syntax cases: the correctness auditor's work.
- `hinshitsu/code-sentinel-review/audits/redcell-plan-unflagged-premise-ruling.md`: not named in the scope; not read.
- Windows and macOS (no `fcntl`, CRLF by default, file systems that ignore case): not available. The case and hard-link parts of finding 17 were run on Linux only.
- Python 3.8 to 3.11: only 3.12.16 was available.
