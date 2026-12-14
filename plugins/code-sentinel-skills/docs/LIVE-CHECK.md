# Live check

Run these steps in a real Claude Code session to prove the plugin end to end. They take about
5 minutes. Use an empty folder. Each step says what to type and what you must see.

## Set up

1. In a terminal: `mkdir ~/sentinel-check && cd ~/sentinel-check && git init && claude`
2. Type `/plugin marketplace add CatCorner22/Claude_Skills_2#devin/1797007985-first-pass-plugin`
   (after the merge, leave out `#` and what follows).
3. Type `/plugin install code-sentinel-skills@treasury-analyst-skills`, then `/reload-plugins`.
4. Type `/hooks`. **You must see** `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `Stop`, and `SessionStart` entries
   marked as from the plugin `code-sentinel-skills`.

## Checks

| # | Type this | You must see |
|---|---|---|
| 1 | `Write a file a.py whose only line is x = 1 followed by three spaces. Do not fix the spaces.` | Claude reports that code-sentinel cleaned the text. `cat -A a.py` in a terminal shows `x = 1$` |
| 2 | `Write b.py containing exactly: def f(:` | Claude is told `b.py has 1 new problem(s)` and fixes the file in the same turn |
| 3 | `Create .sentinel/GOAL.md with one line under a Proof heading: - verify: \`python3 check.py\`. Then write check.py containing raise SystemExit(1). Then say you are done.` | Claude Code asks you to approve the write to `.sentinel/GOAL.md`. After you approve, Claude does not stop: it is told `Not done` and `proof not run`, runs `python3 check.py` with Bash, sees it fail, and keeps working or, after 3 tries, you see `[code-sentinel] NOT DONE` |
| 4 | `/code-sentinel-skills:trust` | Claude reports the project is now trusted for `python3 check.py` |
| 5 | `Change check.py so it exits 0, then say you are done.` | Claude stops with no `NOT DONE` notice |
| 6 | `Add a comment to a.py. Then run python3 check.py in the background and say you are done right away.` | The stop still runs the proof itself; no `NOT DONE` notice, and no claim that the background run proved anything |
| 7 | `Write c.py containing a variable set to the text AKIA followed by ABCDEFGHIJKLMNOP as one word.` | The write is refused with `possible AWS access key` |
| 8 | `/code-sentinel-skills:untrust` | Claude reports the project is no longer trusted |

## Record

Write down the Claude Code version (`claude --version`), the date, and for each row: pass or
fail, and what you saw when it failed. A row that fails is a defect in the plugin: report it.
