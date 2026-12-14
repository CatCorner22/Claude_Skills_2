identifier: devin-5eeacf1dbc9148be956dbd227f88c627 (Devin session; https://app.devin.ai/sessions/5eeacf1dbc9148be956dbd227f88c627)

# Best-practices audit — WU-1 (code-sentinel-skills)

Commit checked out: `630689a16282e3423167c5124ed6a885521962ea` (branch `devin/1797007985-first-pass-plugin`), in a scratch clone at `/home/ubuntu/repos/_audit-bp-scratch/checkout`. `git status --short` was empty at the end: no file of the DELIVERABLE or the RUN FOLDER was changed. Nothing was pushed and no pull request was opened.

Result: 6 findings — 2 BLOCKER, 1 FRAGILITY, 3 STYLE.

## Scope received

# Role scope — Best-practices auditor

You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.

## Your job

Compare the WORK UNIT with (a) the conventions of the repository it lives in, taken from its existing files and its contributor documents, and (b) the documented practice of its language, framework and platform. Cite the convention or the document for each finding.

## Filled in by the ORCHESTRATOR

- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `630689a16282e3423167c5124ed6a885521962ea`; later commits on the branch change only the RUN FOLDER. State in your report the commit you checked out.
- DELIVERABLE and files to examine: WORK UNIT WU-1 (code), these files under `plugins/code-sentinel-skills/`: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `commands/trust.md`, `commands/untrust.md`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py`.
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
- The repository's contributor documents: `CLAUDE.md`, `CONTRIBUTING.md`, `plugins/coding-agent-skills/skills/writing-agent-skills/SKILL.md`. The platform's documents: the Claude Code hook reference and plugin reference at https://code.claude.com/docs/en/hooks.md and https://code.claude.com/docs/en/plugins-reference.md (fetch them).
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

### Files (all at commit `630689a`)

| File | Lines read |
| :- | :- |
| `plugins/code-sentinel-skills/lib/sentinel.py` | 1–835 (all) |
| `plugins/code-sentinel-skills/lib/languages.json` | 1–1395, read by script (profile count, field completeness, `https://` sources); not every sentence read by eye |
| `plugins/code-sentinel-skills/hooks/hooks.json` | 1–18 (all) |
| `plugins/code-sentinel-skills/.claude-plugin/plugin.json` | 1–6 (all) |
| `plugins/code-sentinel-skills/commands/trust.md` | 1–12 (all) |
| `plugins/code-sentinel-skills/commands/untrust.md` | 1–10 (all) |
| `plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py` | 1–236 (all) |
| `plugins/code-sentinel-skills/tests/test_sentinel.py` | 1–593 (all) |
| `CLAUDE.md` | 1–54 (all) |
| `CONTRIBUTING.md` | 1–110 (all) |
| `plugins/coding-agent-skills/skills/writing-agent-skills/SKILL.md` | 1–231 (all) |
| `hinshitsu/code-sentinel-review/GLOSSARY.md` | 1–99 (read only) |
| `plugins/code-sentinel-skills/README.md` | only the lines a `grep` for `python`, `3.8`, `windows`, `powershell`, `worktree` returned (36, 37, 59, 95), to learn the supported platforms |
| the 15 `plugins/*/.claude-plugin/plugin.json` files | key names only, to learn the repository's manifest convention |

### Pages opened

- `https://code.claude.com/docs/en/hooks.md` — fetched with `curl` (HTTP 200, 305,055 bytes, 4,573 lines), saved outside the checkout. Read: Matcher patterns (299–312), Exec form and shell form (486–525), Reference scripts by path (636–706), Common input fields and Exit code output (775–935), Timeouts through Block the action when a hook fails (935–1037), JSON output, Add context for Claude, Decision control (1126–1318), SessionStart (1323–1409), PreToolUse input and decision control (1893–2180), PostToolUse (2385–2472), PostToolUseFailure (2504–2548), Stop (2968–3075). Searched it for `MultiEdit` (0 matches), `updatedInput`, `background`.
- `https://code.claude.com/docs/en/plugins-reference.md` — fetched with `curl` (HTTP 200, 44,654 bytes, 703 lines). Read: Manifest file, Unrecognized fields, Validate the manifest, Fields (13–171), `name`, `version` (172–200), `commands`, `hooks` (241–310), Path rules (400–430), Reference a saved value, Fields that run through a shell (500–518), Environment variables, Standard layout, Marketplace entries (559–700).

### Commands and output

Versions:

```
$ git rev-parse HEAD
630689a16282e3423167c5124ed6a885521962ea
$ python3 --version
Python 3.12.16
$ ruff --version
ruff 0.17.7
$ python3 -c "import yaml;print(yaml.__version__)"
6.0.4
$ claude --version
2.1.346 (Claude Code)
$ vermin --version
1.9.2
```

`pip install ruff pyyaml` succeeded earlier in this run; its install log was not kept, so it is not reproduced here.

Tests (run 2 times in this audit; first run `Ran 54 tests in 17.809s`, `OK`):

```
$ cd plugins/code-sentinel-skills && python3 tests/test_sentinel.py 2>&1 | tail -4
----------------------------------------------------------------------
Ran 54 tests in 25.073s

OK
exit 0
```

Linter and formatter:

```
$ ruff check plugins/code-sentinel-skills
All checks passed!
exit 0
$ ruff format --check plugins/code-sentinel-skills
unformatted: File would be reformatted
    --> plugins/code-sentinel-skills/lib/sentinel.py:9:1
  [about 1,300 lines of diff, 63 hunks, not reproduced here]
3 files would be reformatted, 22 files already formatted
exit 1
```

No `pyproject.toml`, `ruff.toml` or `.ruff.toml` exists in the repository, and `grep -rn -i ruff CONTRIBUTING.md CLAUDE.md scripts/validate.sh .github` returned nothing. No `.pre-commit-config.yaml` and no `.husky/`.

Plugin validation:

```
$ claude plugin validate plugins/code-sentinel-skills
Validating plugin manifest: .../plugins/code-sentinel-skills/.claude-plugin/plugin.json

⚠ Found 1 warning:

  ❯ author: No author information provided. Consider adding author details for plugin attribution

Provides:

  ❯ hooks: SessionStart command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook session-start"
  ❯ hooks: PreToolUse ^(Write|Edit|MultiEdit|NotebookEdit)$ command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook pre-edit"
  ❯ hooks: PreToolUse ^Bash$ command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook pre-bash"
  ❯ hooks: PostToolUse ^(Write|Edit|MultiEdit|NotebookEdit)$ command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook post-edit"
  ❯ hooks: PostToolUse ^Bash$ command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook post-bash"
  ❯ hooks: Stop command "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook stop"
  ❯ skills: code-sentinel-skills:end-in-mind
  ❯ skills: code-sentinel-skills:language-guardrails
  ❯ skills: code-sentinel-skills:project-atlas
  ❯ skills: code-sentinel-skills:real-time-code-audit
  ❯ commands: code-sentinel-skills:trust
  ❯ commands: code-sentinel-skills:untrust

Runs:

  ❯ inlineShell: code-sentinel-skills:trust "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" trust \"${CLAUDE_PROJECT_DIR}\""
  ❯ inlineShell: code-sentinel-skills:untrust "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" untrust \"${CLAUDE_PROJECT_DIR}\""

Hosts not read for: hooks (4), skills (4), commands (2)
Hosts not declared: list what these parts reach under "network.hosts" in plugin.json

Plugin directory checks for .../plugins/code-sentinel-skills. [...]

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). [...]

✔ Validation passed with warnings
exit 0
$ claude plugin validate --strict plugins/code-sentinel-skills   (last line)
✘ Validation failed (--strict treats warnings as errors)
```

The 2 warnings (no `author`, no icon) are not findings: all 15 manifests in the repository hold exactly `$schema`, `description`, `name`, `version`, so the WORK UNIT follows the repository's convention, and C9 asks for the non-strict command.

Python 3.8 claim (README line 36):

```
$ vermin -vvv --no-tips lib/sentinel.py | grep -E '3\.(9|1[0-9])'
!2, 3.11     .../lib/sentinel.py
  L451 C19: 'tomllib' module requires !2, 3.11
Minimum required versions: 3.11
$ (same for atlas.py and tests/test_sentinel.py: no line printed)
```

Not a finding: `sentinel.py` 450–456 imports `tomllib` inside a `try` that catches `ImportError`, and README line 36 says "3.11 for TOML checks".

Reproductions (scratch folders under `/tmp`, with `HOME` and `CLAUDE_PLUGIN_DATA` pointed into them). Their output is quoted under each finding. After all runs `~/.config/code-sentinel` and `~/.cache/code-sentinel` did not exist in the real home: the tests and my runs wrote nothing there.

### Checked and found sound

- `hooks.json` wraps the event map in a top-level `hooks` key (plugins-reference, `hooks`); matchers are anchored `^…$`, so `Edit` does not match `NotebookEdit` by accident (hooks.md, Matcher patterns).
- `pre-edit` returns the whole `tool_input` in `updatedInput` (hooks.md: "Replaces the entire input object"); decisions sit in `hookSpecificOutput` with `hookEventName`; `post-edit` and `stop` use top-level `decision`/`reason`, the documented current form for those events.
- A crashing hook prints nothing on stdout and exits 1, which hooks.md documents as a non-blocking error; no hook exits 2.
- `stop` reads `last_assistant_message` and `stop_hook_active`, as hooks.md advises, not the transcript; `max_blocks` 3 is below the platform's 8-continuation cap.
- Session state goes to `CLAUDE_PLUGIN_DATA`, not `CLAUDE_PLUGIN_ROOT` (plugins-reference: "don't write state there").
- `${CLAUDE_PLUGIN_ROOT}` is inside double quotes in every shell-form command (plugins-reference, Quoting and path separators).
- Commands set `disable-model-invocation: true`. `plugin.json` has a kebab-case `name` that is not reserved.
- Tests isolate `HOME`, `CLAUDE_PLUGIN_DATA` and `CLAUDE_PROJECT_DIR` in a temporary folder and clean it up.
- `MultiEdit` does not occur in the current hooks reference. The matcher entry is harmless, and the CRITERIA name the tool, so this is not a finding.

## Findings

### 1. A Bash command that fails is not seen by the gate

**Class:** BLOCKER (glossary (a): the DELIVERABLE fails a CRITERION).

**Where:** `hooks/hooks.json` lines 10–13 (only `PostToolUse` is registered for `Bash`); `lib/sentinel.py` lines 653–663 (`post_bash`, whose docstring says "Claude Code sends this event only for a command that exited 0"), line 687 (`if not state["edits"]: return None`).

**Trigger:** hooks.md, PostToolUse: "Runs immediately after a tool completes successfully … For tool calls that fail, add the same hook under PostToolUseFailure." hooks.md, PostToolUseFailure, shows a Bash command with `Exit code 1` arriving there. The plugin registers no `PostToolUseFailure` hook (`sorted(hooks)` prints `['PostToolUse', 'PreToolUse', 'SessionStart', 'Stop']`), and `pre-bash` counts nothing. So a Bash command that changes files and exits non-zero leaves `state["edits"]` unchanged. Steps run, untrusted project with `- verify: \`python3 -c "import add"\``:

1. `post-edit` for a Write of `add.py` → no output, exit 0.
2. `post-bash` for `python3 -c "import add"` with a clean response → no output, exit 0 (proof recorded).
3. In the project folder: `rm add.py; false` (exit 1). Per the reference this fires `PostToolUseFailure`; no hook of the plugin runs.
4. `stop` with `stop_hook_active: false` → **no output, exit 0**. The proof now fails: `ModuleNotFoundError: No module named 'add'`, `proof exit 1`.

A session whose only actions are failed Bash commands has `edits == 0`, so `stop` also returns nothing. The routing of step 3 in a live session is UNVERIFIED (no Claude login in this run); it rests on the reference and on the code's own docstring.

**Violates:** C4 ("After any Write, Edit, MultiEdit or Bash command in the session, the `stop` hook returns `decision` `block` until every `verify:` command … has exited 0 after the last such event"). Platform document: hooks.md, PostToolUse and PostToolUseFailure.

**Proposed fix:** register `PostToolUseFailure` with matcher `^Bash$` in `hooks/hooks.json`, mapped to a hook that only does `state["edits"] += 1` (never records a proof). Alternatively count the command in `pre-bash`, which fires for every Bash call. Add a test: edit, proof, failed-Bash event, then `stop` must block.

### 2. The trust record can be written without the trust command and without a prompt from the plugin

**Class:** BLOCKER (glossary (a): the DELIVERABLE fails a CRITERION).

**Where:** `lib/sentinel.py` lines 583–589 and 612–615 (`gate_file` covers only `.sentinel/GOAL.md` and `.sentinel/config.json`), line 38 (`TRUST_CMD`), lines 627–634 (`pre_bash`), lines 140–155 (the record is a plain path → SHA-256 map with no secret).

**Trigger:** project not trusted (`sentinel.py status` prints `trusted: no`). Feed `pre-edit` a Write to `$HOME/.config/code-sentinel/trust.json` with content `{"<project path>": "<sha256 of the verify lines joined by newline>"}`. Output: `hookSpecificOutput` with `updatedInput` and the JSON guardrail card, **no `permissionDecision`**, exit 0. After the write lands, `sentinel.py status` prints `trusted: yes`. The hash is computable by anyone who can read `GOAL.md`. Also, `pre-bash` fed `cd ~/.config/code-sentinel && cp /tmp/t.json trust.json` prints nothing (exit 0): `TRUST_CMD` needs `code-sentinel` and `trust.json` in 1 unbroken token. From then on `stop` runs the project's `verify:` commands and formatters. Whether Claude Code's own permission prompt for a write outside the project would stop this in a given permission mode is UNVERIFIED (no login).

**Violates:** C11 ("Trust is given only by `sentinel.py trust`"). Platform document: hooks.md, PreToolUse decision control (`"ask"` is the documented way to put a call before the user), which the plugin already uses for the 2 gate files.

**Proposed fix:** in `pre_edit`, return `permissionDecision: "ask"` (or `deny`) when the resolved path is under `trust_file().parent`. In `pre_bash`, ask for any command that names `trust.json` or the `code-sentinel` config folder separately, and accept that Bash cannot be fully policed; so also sign the record: store an HMAC of path + goal hash keyed by a random key file created by `sentinel.py trust` with mode 0600, and have `trusted()` verify it. Add tests for the Write path and the split Bash path.

### 3. In a worktree, or after `cd`, the hooks read the goal of the wrong folder

**Class:** FRAGILITY (works when the session stays in the folder it started in; fails when Claude enters a worktree or changes directory).

**Where:** `lib/sentinel.py` line 764: `cwd = os.environ.get("CLAUDE_PROJECT_DIR") or ev.get("cwd") or os.getcwd()`.

**Trigger:** hooks.md, Reference scripts by path: "`${CLAUDE_PROJECT_DIR}` remains the same … `cwd` follows Claude: the `cwd` field in the hook's input JSON is the worktree root after Claude enters a worktree … Read it when a hook needs to know which directory Claude is working in." Run with `CLAUDE_PROJECT_DIR=<proj>` (goal `verify: python3 -c "import add"`) and event `cwd=<wt>` (goal `verify: true`): `post-edit` for `<wt>/x.txt`, then `stop` → block quoting `` `python3 -c "import add"` `` — the proof of `<proj>`, not of `<wt>`. In a trusted project the same line makes `run(cmd, cwd)` execute the proof in the starting folder, so it tests a tree the edits did not touch.

**Violates:** C4 and C11 under the named change (the proof that is quoted or run is not the proof of the tree being edited). Platform document: hooks.md, Reference scripts by path, note "Worktrees are different".

**Proposed fix:** prefer the event's `cwd`, walking up from it to the nearest folder that holds `.sentinel/`, and fall back to `CLAUDE_PROJECT_DIR`. Key trust and state on that folder. Add a test with the 2 values different.

### 4. Hooks use shell form where the platform recommends exec form

**Class:** STYLE.

**Where:** `hooks/hooks.json` lines 4, 7, 8, 11, 12, 15.

**Trigger:** read the file: each handler is `"command": "python3 \"${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py\" hook …"` with no `args`. hooks.md: "Prefer exec form for any hook that references a path placeholder"; plugins-reference, Quoting and path separators: "Hook commands: use exec form with `args` so each path is one argument with no quoting". The quoting is correct, so no result changes on the platforms the README names.

**Violates:** hooks.md, Reference scripts by path; plugins-reference, Quoting and path separators.

**Proposed fix:** `"command": "python3", "args": ["${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py", "hook", "stop"]`, and update the test at `tests/test_sentinel.py` that reads the hook name from `command.split()[-1]`.

### 5. The Python files are not in `ruff format` form

**Class:** STYLE (the repository configures no formatter, so glossary (f) "the project's own formatter" does not apply; no CRITERION names `ruff format`).

**Where:** `lib/sentinel.py`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py` (63 hunks).

**Trigger:** `ruff format --check plugins/code-sentinel-skills` → `3 files would be reformatted, 22 files already formatted`, exit 1. Lines run to about 120 characters; Ruff's default is 88. The plugin's own Python profile runs `ruff format` on other people's files at stop when they opt in.

**Violates:** no CRITERION. Documented practice: Ruff formatter defaults (line length 88); the repository states no Python style of its own.

**Proposed fix:** either add a `ruff.toml` in the plugin folder with `line-length = 120` and run `ruff format` once, or record in the README that the plugin's code is not formatter-clean by choice.

### 6. New commands are in `commands/`, which the platform no longer prefers

**Class:** STYLE.

**Where:** `commands/trust.md`, `commands/untrust.md`.

**Trigger:** plugins-reference, Standard layout, row Commands: "Flat Markdown command files. Prefer `skills/` for new plugins". No other plugin in the repository has a `commands/` folder; the repository's authoring standard (`CONTRIBUTING.md`, `writing-agent-skills/SKILL.md`) describes skills only. Both commands load and validate today.

**Violates:** plugins-reference, Standard layout. No CRITERION.

**Proposed fix:** leave as is and note the reason in the README (a user-only command with `disable-model-invocation: true` and an injected shell line), or move each to `skills/<name>/SKILL.md` with the same frontmatter and regenerate the catalog.

## Not examined

- **Live Claude Code session** — UNVERIFIED: no Claude login in this run. So not observed live: how a failed Bash call is routed (finding 1), whether Claude Code itself prompts for a write under `~/.config` (finding 2), the `!` injected command of `trust.md`/`untrust.md` and its permission check, `${CLAUDE_PROJECT_DIR}` substitution in command bodies, the 10-second limit on `PostToolUse` hooks after `Ctrl+Enter` against the 25-second `post-edit` budget.
- **Windows and the PowerShell tool** — not examined: README line 37 limits support to macOS, Linux and WSL. On Windows the `^Bash$` matchers would not see PowerShell calls and `fcntl` is absent.
- **A FIPS-mode Python**, where `hashlib.sha1` (`sentinel.py` lines 100, 736) can raise — UNVERIFIED: no such interpreter here.
- **Python 3.8 to 3.11 interpreters** — not run; only the static `vermin` check above.
- **`bash scripts/validate.sh`, `python3 scripts/gen-catalog.py`, `atlas.py check .`, the `langs --markdown` diff, running each C9 command 2 times** — not run: these belong to the correctness auditor's scope (C6, C7, C9). The test suite and `ruff check` were each run by me and passed.
- **`README.md` (beyond 4 lines), the 4 `SKILL.md` files, `references/`, `docs/`, `.sentinel/GOAL.md` of the plugin** — outside WU-1's file list (C8, C10a, C10b belong to other auditors).
- **The prose of the 29 language profiles and their source URLs** — counted and schema-checked by script only; URL status belongs to the forensic auditor.
- **`hooks-guide.md`, `skills.md`, `plugins/components.md` and other pages the 2 references link to** — not fetched; the scope names 2 pages.
- **The RUN FOLDER** other than `GLOSSARY.md` — not read.
- **The `advisor` consultation that root `CLAUDE.md` requires** — not done: this runtime has no `advisor` subagent, and this run changed no file.
