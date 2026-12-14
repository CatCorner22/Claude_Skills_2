# MINDMAP — code-sentinel-skills review

## Hierarchy

- **Goal:** "please debug and review from scratch" and "Please run all Hinshitsu steps." on the plugin `code-sentinel-skills`
  - **C1** pre-edit hook cleans characters and returns the whole input
    - **WU-1** Hook engine
      - **D-1** keep the design, repair faults
      - **D-3** test hooks by event JSON
  - **C2** pre-edit hook refuses secrets, bidi, conflict markers, placeholders
  - **C3** post-edit hook reports syntax errors and new lint findings
  - **C4** stop hook blocks until proof passes
  - **C5** no hook stops the session by its own fault
  - **C6** 29 language profiles; Markdown copy matches
  - **C7** atlas init, refresh, check
    - **WU-2** Atlas generator
  - **C8** every sentence true, every link resolves
    - **WU-3** Words
  - **C9** 6 repository commands pass 2 times
  - **C10** fresh install and real session; README states limits
  - **C11** stop hook runs only approved verify commands
  - **D-2** audit in 3 WORK UNITS unless the USER directs 1 round

## Diagram

```mermaid
graph TD
  G["Goal: debug and review code-sentinel-skills from scratch, with all hinshitsu steps"]
  G --> C1["C1 pre-edit hook cleans characters and returns the whole input"]
  G --> C2["C2 pre-edit hook refuses secrets, bidi, conflict markers, placeholders"]
  G --> C3["C3 post-edit hook reports syntax errors and new lint findings"]
  G --> C4["C4 stop hook blocks until proof passes"]
  G --> C5["C5 no hook stops the session by its own fault"]
  G --> C6["C6 29 language profiles; Markdown copy matches"]
  G --> C7["C7 atlas init, refresh, check"]
  G --> C8["C8 every sentence true, every link resolves"]
  G --> C9["C9 6 repository commands pass 2 times"]
  G --> C10["C10 fresh install and real session; README states limits"]
  G --> C11["C11 stop hook runs only approved verify commands"]
  C1 --> WU1["WU-1 Hook engine"]
  C7 --> WU2["WU-2 Atlas generator"]
  C8 --> WU3["WU-3 Words"]
  WU1 --> D1["D-1 keep the design, repair faults"]
  WU1 --> D3["D-3 test hooks by event JSON"]
  G --> D2["D-2 audit in 3 WORK UNITS unless the USER directs 1 round"]
```

## Node check

| Kind | Count in `AUDIT-LOG.md` | Count in this map |
|---|---|---|
| CRITERIA | 11 | 11 |
| WORK UNITS | 3 | 3 |
| Decisions | 3 | 3 |
| FINDINGS | 0 | 0 |

<!-- from the log: start -->
Rebuilt by `scripts/hinshitsu_log.py state`. Do not edit between the marks.
- F-1 `plugins/code-sentinel-skills/lib/sentinel.py` lines 338-345 (BLOCKER, open)
- F-2 `lib/sentinel.py` lines 341 and 370 (BLOCKER, open)
- F-3 `lib/sentinel.py` lines 397-399; `README.md` "Blocks until all pass"; `.sentinel/GOAL.md` line 3 (BLOCKER, open)
- F-4 `lib/sentinel.py` lines 285-320 and 59-64 (BLOCKER, open)
- F-5 `lib/sentinel.py` lines 111-125 (BLOCKER, open)
- F-6 `lib/sentinel.py` lines 72-85 (BLOCKER, open)
- F-7 `hooks/hooks.json` Stop timeout 600; `lib/sentinel.py` lines 22 and 379-391 (BLOCKER, open)
- F-8 `lib/languages.json` go and terraform `format[].when: []`; `skills/real-time-code-audit/references/hooks-and-config.md` line 62 (BLOCKER, open)
- F-9 `hooks/hooks.json` lines 10–13 (only `PostToolUse` is registered for `Bash`); `lib/sentinel.py` lines 653–663 (`post_bash`, whose docstring says "Claude Code sends this event only for a command that exited 0"), line 687 (`if not state["edits"]: return None`). (BLOCKER, open)
- F-10 `lib/sentinel.py` lines 583–589 and 612–615 (`gate_file` covers only `.sentinel/GOAL.md` and `.sentinel/config.json`), line 38 (`TRUST_CMD`), lines 627–634 (`pre_bash`), lines 140–155 (the record is a plain path → SHA-256 map with no secret). (BLOCKER, open)
- F-11 `lib/sentinel.py` line 764: `cwd = os.environ.get("CLAUDE_PROJECT_DIR") or ev.get("cwd") or os.getcwd()`. (FRAGILITY, open)
- F-12 `hooks/hooks.json` lines 4, 7, 8, 11, 12, 15. (STYLE, open)
- F-13 `lib/sentinel.py`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py` (63 hunks). (STYLE, open)
- F-14 `commands/trust.md`, `commands/untrust.md`. (STYLE, open)
- F-15 `skills/project-atlas/scripts/atlas.py:25`, the `FENCE` regular expression. (BLOCKER, open)
- F-16 `lib/languages.json:1193–1195`; `lib/sentinel.py:68–70` (lowercased suffix compared with the raw list); `skills/language-guardrails/references/languages.md:780`. (BLOCKER, open)
- F-17 `lib/sentinel.py:417–438` (`run` returns `(None, "timed out …")`), `489–514` (`check_file` tests `if code:`), and the same pattern for the atlas refresh at `730–731`. (DEFECT, open)
- F-18 `tests/test_sentinel.py:275–281`, sub-test `a.toml`; `lib/sentinel.py:451–452`; `README.md:36`. (FRAGILITY, open)
- F-19 `skills/project-atlas/scripts/atlas.py:77–84`, `project_files`. (FRAGILITY, open)
- F-20 `lib/languages.json:365–369`. (FRAGILITY, open)
- F-21 `lib/sentinel.py:42` (`QUOTE`) and `lib/sentinel.py:104` (`"tree": None` in the blank session state). (STYLE, open)
- F-22 `lib/sentinel.py:575–580`. (STYLE, open)
- F-23 `lib/sentinel.py:732`. (STYLE, open)
- F-24 `lib/sentinel.py:175–176` and `skills/project-atlas/scripts/atlas.py:105–106`. (STYLE, open)
- F-25 `plugins/code-sentinel-skills/lib/sentinel.py` lines 739–741 (`stop`, the `max_blocks` branch). (BLOCKER, open)
- F-26 `plugins/code-sentinel-skills/lib/sentinel.py` lines 603–604 (`pre_edit`). (DEFECT, open)
- F-27 `plugins/code-sentinel-skills/README.md` lines 23–34, heading `Install`. (BLOCKER, open)
- F-28 `plugins/code-sentinel-skills/lib/sentinel.py` line 722 (last 25 lines kept), line 741 (`[:1500]`), line 746 (`[:6000]`). (FRAGILITY, open)
- F-29 `plugins/code-sentinel-skills/lib/sentinel.py` line 723 with line 437; line 732. (STYLE, open)
- F-30 `skills/project-atlas/scripts/atlas.py` lines 78-79 (`subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, …)`), reached from `lib/sentinel.py` lines 729-730 (`stop` runs `atlas.py refresh` in any project that has `docs/atlas/`, trusted or not). `CONNECTIONS.md` has no `git` node and no edge for it. (BLOCKER, open)
- F-31 `lib/sentinel.py` lines 583-590 (`gate_file()` knows only `.sentinel/GOAL.md` and `.sentinel/config.json`) and `pre_edit()` (lines 592-626). `tests/test_sentinel.py` lines 254-262: the test is named `test_gate_files_and_the_trust_record_go_to_the_user`, and tests the trust record only through `pre-bash`. (BLOCKER, open)
- F-32 `lib/sentinel.py` line 38 (`TRUST_CMD`) and lines 627-635 (`pre_bash()`). (DEFECT, open)
- F-33 `lib/sentinel.py` lines 730-732: `run()` returns `(None, "timed out after …")` on a timeout (lines 428-437), and `if code:` treats `None` as success. (BLOCKER, open)
- F-34 `skills/project-atlas/scripts/atlas.py` lines 215-223 (`main()` checks that the folder exists, not that the 3 files do, then calls `build()`); `lib/sentinel.py` lines 729-732. (BLOCKER, open)
- F-35 `FRAMEWORK.md`, "2. Architecture decisions", lines 11-15, at the tip `247ff83`. (DEFECT, open)
- F-36 `FRAMEWORK.md` line 20 (part 3) and line 31 (part 4). (DEFECT, open)
- F-37 `FRAMEWORK.md` parts 3 and 4; `CONNECTIONS.md` graph (lines 9-24) and edge list (lines 31-46). (DEFECT, open)
- F-38 `CONNECTIONS.md` line 31 ("a field the code reads is absent or renamed in the published hook reference") and line 32 ("a matcher names a tool that does not exist"); `lib/sentinel.py` line 658 (`response.get("backgroundTaskId")`); `hooks/hooks.json` lines 7 and 11 (`MultiEdit`). (FRAGILITY, open)
- F-39 `CONNECTIONS.md` lines 24 and 46. (STYLE, open)
- F-40 `lib/sentinel.py`, `locked()` (gives up the wait after half the hook's budget and continues without the lock) and the hooks that hold the lock while a linter runs. (BLOCKER, open)
- F-41 `lib/sentinel.py`, the string scanner used by `clean_input`. (BLOCKER, open)
- F-42 `lib/sentinel.py`, `post_bash()`, the `finished` test. (DEFECT, open)
- F-43 `lib/sentinel.py`, `gate_file()` line 583: it resolves the parent folder but tests the name of the path as given. (DEFECT, open)
- F-44 `lib/sentinel.py`, `stop()`. (DEFECT, open)
- F-45 `lib/sentinel.py`, `WAITING` (`^\s*WAITING ON USER:` over the whole last message). (FRAGILITY, open)
- F-46 `.sentinel/GOAL.md` line 3: "is sent back to work until proof commands pass". (DEFECT, open)
- F-47 `lib/languages.json`: `gofmt` runs when `go.mod` exists, `rustfmt` when `Cargo.toml` exists, `dart` when `pubspec.yaml` exists; `skills/real-time-code-audit/SKILL.md` lines 84 to 85 and `references/hooks-and-config.md` line 73. (DEFECT, open)
<!-- from the log: end -->
