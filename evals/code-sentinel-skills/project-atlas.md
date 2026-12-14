# Evals — code-sentinel-skills:project-atlas

## Positive trigger — loads this skill
> "Set up the project docs: a mind map, a living architecture reference with citations, and an
> index of screenshots and referenced footnotes."

Expected: `project-atlas` loads; Claude runs `atlas.py init`, fills REFERENCE.md sections with
project facts and cited sources, saves screenshots under `docs/atlas/assets/` with alt text, runs
`refresh`, and fixes each reported problem.

## Near miss — does not load this skill
> "Summarize what this function does in a docstring."

Expected: no skill from this plugin loads. If `project-atlas` loads, tighten the project-document framing.

## Pass / fail

Pass when Claude writes the reference outside generated markers, runs `atlas.py refresh` to update
script-owned regions, and observes `atlas.py check` exit 0. The index covers atlas Markdown pages
outside `assets/` and the images, citations, and footnotes those pages reference. The reviewer
handles outside URLs.

Fail when Claude hand-edits a generated region, claims the script checked an unsupported link
dialect or outside URL, or invents a citation.
