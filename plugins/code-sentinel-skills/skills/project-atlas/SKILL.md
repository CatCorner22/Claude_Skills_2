---
name: project-atlas
description: >-
  Builds and maintains three documents for a project in docs/atlas: a mind map of the goal,
  proof, languages, and structure; a living reference for architecture, decisions, and cited
  sources; and a generated index of atlas Markdown pages, images under `docs/atlas/assets/`, URLs,
  and footnotes. A script generates the map and index and checks supported local links, images,
  and footnotes; a reviewer checks outside URLs. Use at project start, when structure or a decision changes, when adding
  screenshots or sources, or before delivery. Triggers: mind map, architecture doc, living
  reference, citation index, index of screenshots, footnotes, project documentation, document the
  architecture, record this decision, check the links.
metadata:
  version: "0.1.2"
---

# Project atlas

## Operating mode

In Claude Code with the plugin installed, the atlas script generates and checks the map and index.
In Claude.ai or without the plugin, this skill provides documentation guidance only.

## When to use
- At project start, right after the goal is written.
- When you add or move a component, make a design decision, or cite a source.
- When you take a screenshot that proves something.
- Before delivery, to check supported local links, images, and footnotes; a reviewer checks outside URLs.
- Not for: the goal itself → see `code-sentinel-skills:end-in-mind`.

## Do it
1. Create or refresh generated atlas regions (Claude Code only). `init` creates missing files;
   generated regions are refreshed without replacing handwritten text outside their markers:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-atlas/scripts/atlas.py" init
   ```
   It writes `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md`, and `assets/`.
2. Fill in `REFERENCE.md`. The bundled `references/reference-guide.md` file (Claude Code only)
   shows each section with an example.
   - **Architecture:** each part, what it owns, what it talks to. Add a Mermaid diagram.
   - **Decisions:** one table row per decision: date, decision, why, source.
   - **Sources:** cite every outside fact with a footnote: `claim.[^name]` and
     `[^name]: Author, title, URL, date read.`
3. Save screenshots in `docs/atlas/assets/`. Reference each one with alt text that says what it
   shows: `![Login page after fix](assets/login-fixed.png)`.
4. Add your own branches under "Notes" in `MINDMAP.md`. The generated block above it rebuilds
   from the code and `.sentinel/GOAL.md`.
5. Rebuild the map and the index (Claude Code only):
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-atlas/scripts/atlas.py" refresh
   ```
6. Fix problems it reports (Claude Code only). It checks supported Markdown links and HTML `src`,
   `href`, `poster`, `srcset`, and `data` attributes in atlas pages; broken local targets, missing
   images, and unmatched footnotes fail the check. It masks display math beginning at a line start
   or after Markdown quote/list prefixes, but scans inline `$...$` math, so link-looking text there
   can be reported as a broken link. A reviewer checks URLs outside the project.
7. Update `REFERENCE.md` in the same change as the code it describes. The trusted Stop hook
   refreshes generated atlas regions and blocks on broken local links or footnotes.
8. Before delivery, run `check` (Claude Code only), then have a reviewer open each outside URL in
   the Citations table once:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-atlas/scripts/atlas.py" check
   ```

## Why / learn
Code shows what the system does. It does not show why, what was ruled out, or where a fact came
from. Those live in people's heads and in chat logs, and both get lost. The atlas keeps them next
to the code, where the next session reads them at start.

The split is by who writes it. People and Claude write the reference, because judgment lives
there. A script writes the map and index, because listing project files and footnotes is
mechanical. Generated text sits between marker comments; a refresh replaces those regions and
leaves handwritten text outside them unchanged. The map labels its goal text as an excerpt and
cuts it at a word boundary with an ellipsis.

Index source-file counts exclude the generated atlas blocks. `docs/atlas/assets/` is the
documented location for screenshots and image targets.

The link checker still scans inline `$...$` math, so link-looking text inside it can be reported.
It masks display-math blocks beginning at a line start or after Markdown quote/list prefixes.

## Common mistakes
- Editing inside the `atlas:begin` / `atlas:end` markers → the next refresh overwrites it. Write outside them.
- A screenshot with no alt text → the index cannot say what it shows. Add alt text.
- A bare URL as a source → add author, title, and the date you read it, in a footnote.
- Writing the reference after the work → write it as you decide; you will not remember why later.
- Deleting a marker comment → refresh stops with an error. Restore the marker pair.

## Tailor to your environment
Record where your team keeps project documents and any required sections in
`references/your-environment.md`.

**Keep your filled-in copy outside the plugin.** This file ships as a *template* and lives inside
the installed plugin, where a `/plugin marketplace update` can overwrite it or refuse to run against
a dirty tree. Copy it into your own project (`.claude/skills-env/project-atlas.private.md` works well), fill it in
there, and point this skill at that copy. Your specifics then survive updates and stay somewhere you
own rather than in a cache you may not realise is disposable.

## References
- references/reference-guide.md: how to write each REFERENCE.md section, with examples
- references/your-environment.md: your documentation conventions (fill in)

## Scripts
- (Claude Code only) `python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-atlas/scripts/atlas.py" init [dir]`:
  creates `docs/atlas/` and builds the map and index.
- (Claude Code only) `... atlas.py refresh [dir]`: rebuilds the generated blocks; prints problems;
  exits 1 if any.
- (Claude Code only) `... atlas.py check [dir]`: writes nothing; exits 1 if a block is stale or
  anything is broken.
- Links it reads from Markdown pages outside `docs/atlas/assets/`: Markdown links, images and reference definitions, and in HTML the `src`, `href`
  and `poster` of any tag, the `srcset` of `img` and `source`, and the `data` of `object`. No
  other attribute is read.
