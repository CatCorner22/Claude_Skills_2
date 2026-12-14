# Goal

Claude Code catches and fixes its own code defects while it writes, keeps the project's end state in view, and is sent back to work until proof commands pass, or until the same failure repeats 3 times and the user is told NOT DONE.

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

- Rewriting logic for Claude. The hooks report logic problems; Claude fixes them.
- Cleaning notebook edits, and checking edits made through Bash one by one.

## Forest

The hooks run inside Claude Code's hook lifecycle. They must fail open: a sentinel bug may never block a session.
