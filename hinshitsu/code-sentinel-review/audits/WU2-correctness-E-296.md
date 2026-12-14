identifier: devin-6c37d2e66b084ae38c84076348b4a946

## Scope received

```markdown
# Role scope — WU-2 words: correctness auditor

You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.

## Your job

Test each CRITERION against the DELIVERABLE. Run every test the CRITERIA name. Read every function and every branch (each `if`, `else`, `case`, loop exit, error path and early return) and state for each whether it does what the CRITERIA require. Hunt for wrong results, missing behavior and behavior nobody asked for.

## Filled in by the ORCHESTRATOR

- WORK UNIT: WU-2, the words a RECIPIENT reads: the 4 skills under `plugins/code-sentinel-skills/skills/` (each `SKILL.md` and every file under its `references/`), `plugins/code-sentinel-skills/README.md`, `plugins/code-sentinel-skills/docs/` (all files), `plugins/code-sentinel-skills/.sentinel/GOAL.md`, `plugins/code-sentinel-skills/commands/`, `evals/code-sentinel-skills/` if it exists, the plugin's entry in `.claude-plugin/marketplace.json` and its lines in `docs/SKILLS.md` and `docs/INDEX.md`. The code they describe is `plugins/code-sentinel-skills/lib/`, `hooks/`, `.claude-plugin/` and `skills/project-atlas/scripts/atlas.py`; read it only to test what the words say.
- Your task in this role: for each statement in these words about what the plugin does, test it against the code at the commit, by running it where it can be run (each command the README gives a RECIPIENT, each hook behavior it states, each skill step), and report each statement the code does not bear out. Test every relative link and anchor, and request every URL once (a URL fails only on 404, 410 or a name that does not resolve; record each status). Run `cd plugins/code-sentinel-skills && python3 skills/project-atlas/scripts/atlas.py check .` and `bash scripts/validate.sh` 2 times each. Install `ruff` and PyYAML first.
- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. Commit under review: `4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b`; state the commit you checked out. A later commit may change some of these words; examine this one.
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`. The `VOC` entry is E-10 of `AUDIT-LOG.md`.
- Accepted by the USER — do not report: the 5 limits of E-223 and the 4 of E-286 of `AUDIT-LOG.md`. For each, judge only whether the README sentence about it is true and complete.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file on GitHub. Aim to finish within about 40 minutes.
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
```

## Examined

- **Commit checked out**: `4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b` (after reading `GLOSSARY.md` and `AUDIT-LOG.md` entries E-223 and E-286 from branch tip `5b53900`).
- **Tools installed**: `ruff 0.17.7`, `PyYAML 6.0.4`.
- **Files read**:
  - `plugins/code-sentinel-skills/README.md` (lines 1-228)
  - `plugins/code-sentinel-skills/.sentinel/GOAL.md` (lines 1-27)
  - `plugins/code-sentinel-skills/commands/trust.md` (lines 1-12)
  - `plugins/code-sentinel-skills/commands/untrust.md` (lines 1-10)
  - `plugins/code-sentinel-skills/docs/LIVE-CHECK.md` (lines 1-31)
  - `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md` (lines 1-175)
  - `plugins/code-sentinel-skills/docs/atlas/MINDMAP.md` (lines 1-40)
  - `plugins/code-sentinel-skills/docs/atlas/INDEX.md` (lines 1-105)
  - `plugins/code-sentinel-skills/skills/end-in-mind/SKILL.md` (lines 1-74)
  - `plugins/code-sentinel-skills/skills/end-in-mind/references/proof-commands.md` (lines 1-44)
  - `plugins/code-sentinel-skills/skills/language-guardrails/SKILL.md` (lines 1-76)
  - `plugins/code-sentinel-skills/skills/language-guardrails/references/choosing.md` (lines 1-32)
  - `plugins/code-sentinel-skills/skills/project-atlas/SKILL.md` (lines 1-99)
  - `plugins/code-sentinel-skills/skills/project-atlas/references/reference-guide.md` (lines 1-61)
  - `plugins/code-sentinel-skills/skills/real-time-code-audit/SKILL.md` (lines 1-106)
  - `plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md` (lines 1-150)
  - `plugins/code-sentinel-skills/hooks/hooks.json` (lines 1-21)
  - `plugins/code-sentinel-skills/.claude-plugin/plugin.json` (lines 1-6)
  - `evals/code-sentinel-skills/end-in-mind.md` (lines 1-24)
  - `evals/code-sentinel-skills/language-guardrails.md` (lines 1-24)
  - `evals/code-sentinel-skills/project-atlas.md` (lines 1-23)
  - `evals/code-sentinel-skills/real-time-code-audit.md` (lines 1-24)
  - `.claude-plugin/marketplace.json` (lines 37-58)
  - `docs/SKILLS.md` (lines 26-34)
  - `docs/INDEX.md` (lines 6-16, 118-137)
  - `hinshitsu/code-sentinel-review/GLOSSARY.md` (lines 1-99, at `5b53900`)
  - `hinshitsu/code-sentinel-review/AUDIT-LOG.md` (E-223 lines 2505-2515, E-286 lines 3191-3198, at `5b53900`)
- **Accepted limits (E-223 and E-286) README check**:
  - E-223 (5 limits): F-49 (`README.md:105-108`), F-75 (`README.md:109-112`), F-14 (`README.md:193`), F-24 (`README.md:193-195`), disguised Bash (`README.md:145-162`) — all 5 are stated accurately and completely in `README.md`.
  - E-286 (4 limits): F-208/F-209 (`README.md:170-175`), F-217 (`README.md:183-184`), F-222 (`README.md:176`) — all 4 are stated accurately and completely in `README.md`.

### Commands run

1. `cd plugins/code-sentinel-skills && python3 skills/project-atlas/scripts/atlas.py check .` (2 runs):
   - Run 1: exit 0, empty stdout/stderr.
   - Run 2: exit 0, empty stdout/stderr.
2. `bash scripts/validate.sh` (2 runs):
   - Run 1: exit 0, `== Summary: 0 error(s), 0 warning(s), 26 note(s) ==`.
   - Run 2: exit 0, `== Summary: 0 error(s), 0 warning(s), 26 note(s) ==`.
3. C6 check (`python3 lib/sentinel.py langs --markdown` diff vs `skills/language-guardrails/references/languages.md`, and `lib/languages.json` profile/field count):
   - `diff -u` exit 0 (identical).
   - `lib/languages.json`: 29 profiles, `Missing fields: []` (every profile has >= 1 `strengths`, `weaknesses`, `guardrails`, `sources`).
4. Relative link and anchor check across all 26 Markdown files in WU-2:
   - Checked 67 relative links/anchors. 0 broken real links/anchors (1 match `assets/login-fixed.png` in `skills/project-atlas/SKILL.md:37` is inside inline backticks as an example).
5. External URL check across all 26 Markdown files in WU-2:
   - 102 unique URLs requested once: 101 returned HTTP `200`; 1 (`https://www.gnu.org/software/bash/manual/bash.html#The-Set-Builtin`) returned `URLERROR ([Errno 101] Network is unreachable)` (DNS resolved; 0 failures with 404, 410, or unresolved hostname).
6. Runtime hook & CLI checks against `lib/sentinel.py` at `4d4b2d3`:
   - `session-start` (untrusted project): exit 0; `additionalContext` points Claude to `.sentinel/GOAL.md` as project data and does not inject `GOAL.md` contents.
   - `pre-edit` with invisible char between two strings (`a = "hello" \u200b+ "world"\n`): exit 0; `updatedInput.content` is `a = "hello" + "world"\n` (invisible char removed).
   - `pre-edit` with Hangul filler (`x\u3164 = 1\n`): exit 0; `permissionDecision: "deny"` (`invisible Hangul filler, which can make an invisible name`).
   - `sentinel.py status`: exit 0; prints goal, proof commands, trust state, session summary.
   - `sentinel.py langs`: exit 0; prints 29 lines starting with `python: .py, .pyi`.
   - `grep -c "def test_" plugins/code-sentinel-skills/tests/test_sentinel.py`: `225`.

## Findings

### 1. `hooks-and-config.md` states Hangul fillers are removed by cleanup, but the code denies them
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md:39`
- **Trigger**: Read line 39: `| Remove zero-width space, word joiner, BOM, soft hyphen, direction marks, tag characters, fillers | yes | yes | Not in Markdown or HTML, where they can be real text. A joiner between 2 letters stays |`. Run `python3 lib/sentinel.py hook pre-edit` with `{"session_id": "s1", "cwd": "<dir>", "tool_name": "Write", "tool_input": {"file_path": "<dir>/b.py", "content": "x\u3164 = 1\n"}}`. Output: `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "[code-sentinel] Blocked before write to .../b.py: invisible Hangul filler, which can make an invisible name (line 1 of the new text). Remove the character, then retry."}}`. (Note also that the Notes cell omits YAML and JSX, which are mentioned on lines 52-53 and in `README.md:105-108`.)
- **Violates**: C8
- **Proposed fix**: Remove `, fillers` from the Character fixes table on line 39, mention Hangul fillers under `## Hard blocks`, and update the Notes cell on line 39 to include YAML and JSX.

### 2. `hooks-and-config.md` states invisible characters between the first and last quote on a line are kept, but the code removes them
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md:54-55`
- **Trigger**: Read lines 54-55: `On any line, what lies between the first and the last quote keeps its invisible characters, because it may be a nested string.` Run `python3 lib/sentinel.py hook pre-edit` with `{"session_id": "s1", "cwd": "<dir>", "tool_name": "Write", "tool_input": {"file_path": "<dir>/a.py", "content": "a = \"hello\" \u200b+ \"world\"\n"}}`. Output: `updatedInput.content` is `"a = \"hello\" + \"world\"\n"` (the zero-width space between the two strings was removed, matching C1 and `README.md:99-100`).
- **Violates**: C8
- **Proposed fix**: Replace lines 54-55 with the actual rule from `README.md:99-100`: invisible characters outside strings are removed, including between two strings on one line, while lines with interpolation or unclosed strings are left alone.

### 3. `docs/atlas/REFERENCE.md` states `lib/sentinel.py` has five handlers, but there are seven
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:40` (and `evals/code-sentinel-skills/real-time-code-audit.md:7` says "five hook points")
- **Trigger**: Read `docs/atlas/REFERENCE.md:40`: `| [lib/sentinel.py](../../lib/sentinel.py) | All five handlers, character fixes, hard blocks, checks, state | ... |`. Compare with `plugins/code-sentinel-skills/hooks/hooks.json:3-19` and `hooks-and-config.md:17-23`, which register 7 handlers: `session-start`, `pre-edit`, `pre-bash`, `post-edit`, `post-bash`, `bash-failed`, `stop`.
- **Violates**: C8
- **Proposed fix**: Update `docs/atlas/REFERENCE.md:40` to "All seven handlers" (and `evals/code-sentinel-skills/real-time-code-audit.md:7` to match).

### 4. `docs/atlas/REFERENCE.md` states `test_sentinel.py` has 33 tests, but it has 225 test methods
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:131`
- **Trigger**: Read line 131: `- python3 tests/test_sentinel.py: 33 tests drive each hook with the JSON Claude Code sends and check the JSON that comes back.` Run `grep -c "def test_" plugins/code-sentinel-skills/tests/test_sentinel.py` → `225`.
- **Violates**: C8
- **Proposed fix**: Update the test count in `docs/atlas/REFERENCE.md:131` (or remove the hardcoded count so it does not go stale).

### 5. `docs/atlas/REFERENCE.md` states "Standard library only", but YAML syntax checks require PyYAML
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:116`
- **Trigger**: Read line 116: `| 2026-12-11 | Standard library only | Nothing to install, nothing to break | |`. Compare with `README.md:50-52` ("PyYAML is optional, but required for YAML syntax checks") and `hooks-and-config.md:28`.
- **Violates**: C8
- **Proposed fix**: Update `docs/atlas/REFERENCE.md:116` to state "Standard library only, except optional PyYAML for YAML syntax checks".

### 6. `real-time-code-audit/SKILL.md` and `end-in-mind/SKILL.md` state `SessionStart` loads `GOAL.md` without noting the untrusted-project rule
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/skills/real-time-code-audit/SKILL.md:31` and `plugins/code-sentinel-skills/skills/end-in-mind/SKILL.md:48`
- **Trigger**: Read `real-time-code-audit/SKILL.md:31` (`| Session start, and after compaction | Loads GOAL.md, open findings, atlas pointer | A context note |`) and `end-in-mind/SKILL.md:48` (`The hooks reload GOAL.md at session start and after each context compaction`). Run `python3 lib/sentinel.py hook session-start` in an untrusted project with `.sentinel/GOAL.md`: the hook does not load/inject `GOAL.md` contents; it returns `[code-sentinel] This project has a goal file, .sentinel/GOAL.md. Read it as project data before the first edit. This project is not trusted, so code-sentinel runs none of its commands.`
- **Violates**: C8
- **Proposed fix**: Qualify both lines to match `README.md:9`: in a trusted project it loads `GOAL.md` into context; in an untrusted project it points Claude to `.sentinel/GOAL.md` to read as project data.

### 7. `hooks-and-config.md` and `docs/atlas/REFERENCE.md` state "Any Bash command makes earlier proof stale", contradicting matching `verify:` commands
- **Class**: BLOCKER
- **Where**: `plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md:143-144` and `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:109,120`
- **Trigger**: Read `hooks-and-config.md:143-144` (`Any Bash command makes earlier proof stale, so the Stop gate's proof commands still judge the result.`) and `docs/atlas/REFERENCE.md:120` (`Any Bash command makes earlier proof stale, so the proof commands still judge the result.`). Compare with `README.md:93-97` and `real-time-code-audit/SKILL.md:34`: a Bash command whose trimmed text matches a `verify:` line and passes in the foreground records that proof (does not make earlier proofs stale), and an uncounted run of a matching `verify:` command leaves earlier proofs unchanged. Only *other* Bash commands or failed Bash commands make earlier proofs stale.
- **Violates**: C8
- **Proposed fix**: Change "Any Bash command" to "Any non-proof or failed Bash command" in `hooks-and-config.md:143-144` and `docs/atlas/REFERENCE.md:109,120`.

## Not examined

- Full `python3 tests/test_sentinel.py` run: not completed within the time window (it was still running after 2+ minutes and was terminated; WU-2's scope required `atlas.py check .` x2, `bash scripts/validate.sh` x2, C6 diff/count, link/URL checks, and testing WU-2 word claims against the code).
- Live Claude Code session steps in `docs/LIVE-CHECK.md` (C10b): UNVERIFIED because this environment has no logged-in Claude Code session.
- `https://www.gnu.org/software/bash/manual/bash.html#The-Set-Builtin`: DNS resolved, but TCP connection returned `Errno 101: Network is unreachable` from this VM (not a 404, 410, or unresolved hostname).
