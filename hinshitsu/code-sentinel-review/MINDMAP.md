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
- F-48 `lib/sentinel.py` 235–299 (`protected`), 336–346 (`clean`) (BLOCKER, open)
- F-49 `lib/sentinel.py` 189 (`TEXTUAL`), 250–251, 338 (BLOCKER, open)
- F-50 `lib/sentinel.py` 45 (`CONFLICT`), 51 (`sk-` pattern), 54–61 (`PLACEHOLDER`), 405–414 (`hard_violations`) (BLOCKER, open)
- F-51 `lib/sentinel.py` 47, 406–407 (DEFECT, open)
- F-52 `lib/sentinel.py` 34 (`BUDGET`), 312–374 (`clean`), 441–464 (`builtin_check`, line 455); no line of the file tests a size (BLOCKER, open)
- F-53 `lib/sentinel.py` 38 (`TRUST_CMD`), 583–589 (`gate_file`), 592–624 (`pre_edit`), 627–634 (`pre_bash`) (BLOCKER, open)
- F-54 `tests/test_sentinel.py` 276–284 (BLOCKER, open)
- F-55 `lib/sentinel.py` 121–133 (`locked`, line 130), 765–772 (`hook` holds the lock while the linter runs) (BLOCKER, open)
- F-56 `lib/sentinel.py` 175–176; `skills/project-atlas/scripts/atlas.py` 105–106 (DEFECT, open)
- F-57 `lib/sentinel.py` 729–738 (line 736 hashes the output tail) (DEFECT, open)
- F-58 `lib/sentinel.py` 653–663 (FRAGILITY, open)
- F-59 `lib/sentinel.py` 43 (`MAX_FINDINGS`), 459–460, 505–513, 522–530 (DEFECT, open)
- F-60 `lib/sentinel.py` 75–86 (`config`), 627–634 (`pre_bash`), 684–687 (`stop`) (DEFECT, open)
- F-61 `lib/sentinel.py` 67–70 (the suffix is lower-cased, the list is not); `lib/languages.json` 1195; `skills/language-guardrails/references/languages.md` 780; `tests/test_sentinel.py` 526 (the test lower-cases the extension, so it cannot see this) (DEFECT, open)
- F-62 `lib/sentinel.py` 583–589 (FRAGILITY, open)
- F-63 `skills/project-atlas/scripts/atlas.py` 24–25 (`URL`, `LINK`), 29 (`HEADING`), 138 (`atlas.glob("*.md")`) (DEFECT, open)
- F-64 `skills/project-atlas/scripts/atlas.py` 23 (`FENCE`), 26–27 (`FOOT_DEF`, `FOOT_REF`), 25 (`LINK`), 143–149 (DEFECT, open)
- F-65 `skills/project-atlas/scripts/atlas.py` 139 (the block is cut out before lines are counted), 152, 161 (DEFECT, open)
- F-66 `skills/project-atlas/scripts/atlas.py` 210–222 (the files are written on 211–214, the link test is on 218); 78–84 (`git ls-files` without `-z`) (DEFECT, open)
- F-67 `lib/sentinel.py` 357 (`if whole and full[start:end].strip()`) (DEFECT, open)
- F-68 `lib/sentinel.py`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py` (STYLE, open)
- F-69 `CONFLICT` line 45; `SECRETS` line 51 (`API secret key`); `PLACEHOLDER` lines 54-60. (BLOCKER, open)
- F-70 `protected()` 235-300, `REGIONS`/`HEREDOCS`/`NO_ESCAPE` 184-214. (BLOCKER, open)
- F-71 `INVISIBLE` line 41 and the non-breaking-space handling in `clean()` 312-375. (DEFECT, open)
- F-72 `clean()` 312-375 (the blank-line pass at 349-364 is quadratic); `BUDGET` line 34 is not checked inside it. (BLOCKER, open)
- F-73 `load_state()` 103-109 (types not checked); `goal()` 169-177 and `goal_hash()` 136 (catch only `OSError`); `config()` 75-78 (`RecursionError` not caught); `main()` 815-817. (BLOCKER, open)
- F-74 `main()` 812, 833-834. (FRAGILITY, open)
- F-75 `SECRETS` line 47; `BIDI` line 44; `new_texts()` 575-581. (DEFECT, open)
- F-76 `CONFLICT` line 45; `pre_edit()` 592-625. (DEFECT, open)
- F-77 `post_bash()` 653-664. (BLOCKER, open)
- F-78 `hook()` line 764; `post_bash()` 659. (DEFECT, open)
- F-79 `goal_hash()` 136-138, `trusted()` 153-156. (DEFECT, open)
- F-80 `goal()` 169-177; `atlas.py` 99-107. (DEFECT, open)
- F-81 `stop()` line 736 (the hash covers the proof output). (DEFECT, open)
- F-82 `WAITING` line 37. (DEFECT, open)
- F-83 `gate_file()` 583-590, `pre_edit()`, `TRUST_CMD` line 38. (BLOCKER, open)
- F-84 `skills/project-atlas/scripts/atlas.py` 78; called from `stop()` 729-730. (BLOCKER, open)
- F-85 `gate_file()` 583-590. (DEFECT, open)
- F-86 `TRUST_CMD` line 38, `pre_bash()` 627-634. (DEFECT, open)
- F-87 `MAX_FINDINGS` line 43; `new_findings()` 522-531. (DEFECT, open)
- F-88 `locked()` 121-133 (gives up the lock wait at half the budget, then writes); the checks run under the lock. (DEFECT, open)
- F-89 `run()` 417-438 (`start_new_session`, no signal handler). (FRAGILITY, open)
- F-90 `atlas.py` `LINK` 25, `FOOT_DEF`/`FOOT_REF` 26-27, `scan()` 135-169 (line 138: `atlas.glob("*.md")`). (BLOCKER, open)
- F-91 `atlas.py` `HEADING` 29, `URL` 24, `scan()` 138, 164. (DEFECT, open)
- F-92 `atlas.py` `put()` 187-191, `BLOCK` 28, `LINK` 25. (DEFECT, open)
- F-93 `lib/sentinel.py` `pre_bash()` and `TRUST_CMD` (lines 49-51, 954-978); `stop()` runs proof commands in the stop that first sees the new trust. (BLOCKER, open)
- F-94 `lib/sentinel.py` `project_dir()` (nearest folder with `.sentinel/`), `gate_file()`, `pre_bash()`. (BLOCKER, open)
- F-95 `lib/sentinel.py` `post_bash()` and `FAILED`; `hooks/hooks.json` lines 7, 11; `CONNECTIONS.md` line 60. (FRAGILITY, open)
- F-96 `lib/sentinel.py` `stop()`: `[:6000]` on the block, `ending(p, 400)` and `[:3000]` on the give-up. (FRAGILITY, open)
- F-97 `lib/sentinel.py` `stop()`: `faults` drops every line that starts `atlas: `. (DEFECT, open)
- F-98 `skills/project-atlas/scripts/atlas.py`, link scan. (FRAGILITY, open)
- F-99 `atlas.py` `project_files()`: `git` runs with no time limit. (FRAGILITY, open)
- F-100 `lib/languages.json` rustfmt command (`--edition {edition}`), `rust_edition()`. (FRAGILITY, open)
- F-101 `lib/sentinel.py` `waiting()` and `WAITING`. (FRAGILITY, open)
- F-102 `README.md` lines 37-45. (DEFECT, open)
- F-103 `FRAMEWORK.md` part 4 row 1; `CONNECTIONS.md`. (DEFECT, open)
- F-104 `lib/sentinel.py` 503 (`not any(q in line for q in "\"'`")`) (BLOCKER, open)
- F-105 `lib/sentinel.py` 77 and 596 to 599 (secrets are searched inside strings too); 81 (`sk-` pattern); `tests/test_sentinel.py` 1022 (BLOCKER, open)
- F-106 `lib/sentinel.py` 893 (`key if tool == "Write" else None`), 603 (no mask above `MAX_CLEAN`) (BLOCKER, open)
- F-107 `lib/sentinel.py` 312 (`REGEX_AHEAD`) and its use in `protected()` 360 to 461; `MAX_CLEAN` 72 (BLOCKER, open)
- F-108 `lib/sentinel.py` 315 to 321 (`HEREDOCS`), `protected()` 360 to 461 (BLOCKER, open)
- F-109 `lib/sentinel.py` 856 to 873 (`gate_file`), 1237 to 1247 (`project_dir`) (BLOCKER, open)
- F-110 `lib/sentinel.py` 765 to 766 (`new_findings`: the first run that parses becomes the baseline) (BLOCKER, open)
- F-111 `lib/sentinel.py` 75 (`CONFLICT`), 893 (the check runs before the cleanup) (DEFECT, open)
- F-112 `lib/sentinel.py` 87 to 94 (`PLACEHOLDER`) (DEFECT, open)
- F-113 `lib/sentinel.py` 67 to 70 (`INVISIBLE`, `NO_BREAK`) (DEFECT, open)
- F-114 `lib/sentinel.py` 95 to 99 (`VERIFY`), 248 to 255 (`goal`), 258 to 261 (`unread` tests `"verify:"`) (DEFECT, open)
- F-115 `skills/project-atlas/scripts/atlas.py` 306, 311 (`read_text`), 347 (`write_text`) (BLOCKER, open)
- F-116 `lib/sentinel.py` 1119 to 1121 (`runs`: only files in `state["files"]`, which holds only files with a language profile, matched by name) (DEFECT, open)
- F-117 `lib/sentinel.py` 951 (`READ_ONLY`: `[^;&|<>`$]*` lets a newline through) (DEFECT, open)
- F-118 `lib/sentinel.py` 954 to 977 (`pre_bash`), 1128 (`if not state["edits"]`) (DEFECT, open)
- F-119 `lib/sentinel.py` 113 to 116 (`config`), 248 to 252 (`goal`), 264 to 269 (`digest`) (DEFECT, open)
- F-120 `lib/sentinel.py` 52 to 64 (`FAILED`), 1014 to 1021 (FRAGILITY, open)
- F-121 `lib/sentinel.py` 987 (`setdefault` before the check), 1137 (`Path(p).is_file()`) (FRAGILITY, open)
- F-122 `lib/sentinel.py` 1272 to 1273 (handlers for SIGTERM and SIGINT only) (FRAGILITY, open)
- F-123 `lib/sentinel.py` 671 (`yaml.compose_all` runs inside the hook, outside `run()` and its budget), 723 (FRAGILITY, open)
- F-124 `skills/project-atlas/scripts/atlas.py` 30 to 36 (`LABEL`, `LINK`, `HTML_IMG`), 42 (`INLINE`) (DEFECT, open)
- F-125 `skills/project-atlas/scripts/atlas.py` 36 (`HTML_IMG`: `[^>]*?` after each `<img`), 42 (`INLINE`: `<!--.*?-->`) (DEFECT, open)
- F-126 `lib/sentinel.py` `trusted()`, `first_base()`, the session state under `CLAUDE_PLUGIN_DATA` and the marks under `~/.config/code-sentinel/sessions/`. (BLOCKER, open)
- F-127 `lib/sentinel.py` `project_dir()`, `anchored()`. (DEFECT, open)
- F-128 `lib/sentinel.py`, cleanup of a line with 2 or more quotes;  deviation. (DEFECT, open)
- F-129 `lib/sentinel.py` `fitted()` (head cut at 300 characters; items past the room dropped), `waiting()` (fence lines counted, not paired; `\S` taken as a question). (FRAGILITY, open)
- F-130 `skills/project-atlas/scripts/atlas.py` `project_files()`: `capture_output=True` with a time limit and no size limit; also the link scan for indented code. (FRAGILITY, open)
- F-131 `tests/test_sentinel.py` `ThirdAudit.test_a_hook_ended_by_hangup_ends_its_proof_command` (line 1617: `pgrep -f "^/bin/sh -c sleep 31; touch late.txt"` over the whole machine). (FRAGILITY, open)
- F-132 `lib/sentinel.py`, `PLACEHOLDER` and the scan that applies it to comment text (new in `a3cdc2b`). (BLOCKER, open)
- F-133 `lib/sentinel.py` `protected()`. (BLOCKER, open)
- F-134 `lib/sentinel.py` `PLACEHOLDER`. (BLOCKER, open)
- F-135 `lib/sentinel.py` `CONFLICT`, order of check and cleanup. (DEFECT, open)
- F-136 `PLACEHOLDER`. (DEFECT, open)
- F-137 `INVISIBLE`. (DEFECT, open)
- F-138 `goal()`, `VERIFY`. (DEFECT, open)
- F-139 `proof_files()`. (DEFECT, open)
- F-140 `on_record()` and the trust file; `atlas.py` reading `GOAL.md`. (DEFECT, open)
- F-141 `FAILED`. (FRAGILITY, open)
- F-142 the signal handlers. (FRAGILITY, open)
- F-143 `atlas.py` `HTML_REF`, `RAW`, `LINK`. (DEFECT, open)
- F-144 `atlas.py` `BLOCK` (`.*?` with a back-reference). (DEFECT, open)
- F-145 `FOOT_REF`, the walk over definitions. (DEFECT, open)
- F-146 `atlas.py` `init`. (DEFECT, open)
- F-147 `atlas.py`, indented code. (DEFECT, open)
- F-148 `lib/sentinel.py` `protected()`, the line `i = text.find("*/", i + 2) + 2 or size`. (BLOCKER, open)
- F-149 `lib/sentinel.py` `stubs()` and its block-end test; the Markdown fence scan. (BLOCKER, open)
- F-150 `stubs()`, `REST_OF`, `GO_HERE`, the rule for a comment "that is only an ellipsis at the end of its block". (BLOCKER, open)
- F-151 `README.md`, Limits, the 2 lists. (DEFECT, open)
- F-152 `trusted()`, `first_base()`, the session marks under `~/.config/code-sentinel/sessions/` and `CLAUDE_PLUGIN_DATA`. (BLOCKER, open)
- F-153 `atlas.py` `init`, the check `root not in p.resolve().parents`. (DEFECT, open)
- F-154 `atlas.py`, the scan for `$` and `$$` math. (DEFECT, open)
- F-155 `atlas.py` `HTML_REF`, indented code. (DEFECT, open)
- F-156 `FAILED` and the reading of `tool_response`. (FRAGILITY, open)
- F-157 `INVISIBLE`, `BIDI`, the Markdown and HTML profile, `stubs()`. (DEFECT, open)
- F-158 not stated by the AUDITOR in this finding (DEFECT, open)
- F-159 `stop`, an oversized goal file. (FRAGILITY, open)
- F-160 `tests/test_sentinel.py`, `FourthAudit.test_a_link_to_an_old_goal_folder_made_in_the_session_does_not_take_over`. (STYLE, open)
- F-161 not stated by the AUDITOR in this finding (STYLE, open)
- F-162 `lib/sentinel.py` `protected()`, the block-comment branch: `i = text.find("*/", i + 2) + 2 or size`. (BLOCKER, open)
- F-163 `lib/sentinel.py` `fitted()`: `zip(heads, problems, strict=True)`. (BLOCKER, open)
- F-164 `lib/sentinel.py` `NESTS`, which lacks `$(` and the back quote; `clean()`. (BLOCKER, open)
- F-165 `lib/sentinel.py` `trusted()`, the session state and the marks. (BLOCKER, open)
- F-166 `lib/sentinel.py` `project_dir()`, `anchored()`. (BLOCKER, open)
- F-167 `lib/sentinel.py` `stubs()`, the branch `if not words:` with `mark = ... or not body`. (BLOCKER, open)
- F-168 cleanup of Markdown and markup. (BLOCKER, open)
- F-169 `lib/sentinel.py` `BACKGROUND`, `post_bash()`. (DEFECT, open)
- F-170 `skills/project-atlas/scripts/atlas.py` `check`, footnotes and reference definitions. (FRAGILITY, open)
- F-171 `lib/sentinel.py` `BIDI`. (DEFECT, open)
- F-172 `README.md`, section Limits, the 2 lists. (DEFECT, open)
- F-173 `atlas.py`, the scan for indented code. (FRAGILITY, open)
- F-174 not stated apart by the AUDITOR; see the finding in the report (STYLE, open)
<!-- from the log: end -->
