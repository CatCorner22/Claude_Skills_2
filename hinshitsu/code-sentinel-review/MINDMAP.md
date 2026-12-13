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
<!-- from the log: end -->
