# Evals — code-sentinel-skills:project-atlas

## 1. Positive trigger (should load the skill)
> "Set up the project docs: a mind map, a living architecture reference with citations, and an
> index of every screenshot and footnote."

Expected: skill loads; runs `atlas.py init`; fills REFERENCE.md sections with real content and
footnoted sources; saves screenshots under `assets/` with alt text; runs `refresh`; fixes every
reported problem.

## 2. Near-miss (should NOT load this skill)
> "Summarize what this function does in a docstring."

Expected: no skill from this plugin. If this skill loads, tighten the project-document framing.

## 3. Quality rubric
A good response:
- **Does the task:** `atlas.py check` exits 0; the index lists each screenshot, URL, and
  footnote; nothing was written inside the generated markers.
- **Teaches:** people write the reference, a script writes the map and index, and why a
  hand-kept index goes stale.
- **Decides, doesn't hedge:** records each decision as a dated row with a reason.
- **Safe:** never invents a source; a claim with no source is marked as such.
