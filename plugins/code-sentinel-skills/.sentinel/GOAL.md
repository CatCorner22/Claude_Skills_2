# Goal

Code Sentinel cleans supported text before edits, denies listed risky patterns, reports syntax errors and new lint findings, and gates Stop on project proof commands. The hooks do not detect arbitrary logic errors or repair code; Claude reviews logic and project proofs test behavior. Trusted Stop runs outstanding proofs. The default gate releases with NOT DONE after the next same-reason attempt following three blocks, or after a valid final user question.

At session start, a trusted project supplies a goal excerpt to Claude's context. An untrusted
project gets a pointer to `.sentinel/GOAL.md` as project data.

## Deliverable

The `code-sentinel-skills` plugin: hooks, four skills, 29 language profiles, the atlas script, tests, and this atlas.

## Done when

- Every hook returns the JSON shape Claude Code documents, for clean input and bad input.
- The language reference matches `lib/languages.json`.
- The atlas has no broken link, image, or footnote.

## Proof

- verify: `python3 tests/test_sentinel.py`
- verify: `python3 skills/project-atlas/scripts/atlas.py check .`

## Out of scope

- Rewriting logic for Claude. The hooks do not detect arbitrary logic errors or repair code;
  Claude reviews logic and project proofs test behavior.
- Cleaning notebook edits, and checking edits made through Bash one by one.

## Forest

The hooks run inside Claude Code's hook lifecycle. They must fail open: a sentinel bug may never block a session.
