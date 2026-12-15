---
name: end-in-mind
description: >-
  Writes the goal contract that the Code Sentinel hooks enforce: one sentence for the end state,
  the deliverable, done-when checks, runnable proof commands, what is out of scope, and how the
  piece fits the whole system. Use at the start of any coding task, when a task drifts, when the
  user says to begin with the end in mind, or when the session start note says no GOAL.md exists.
  Tests each planned action against the goal and drops the ones that do not serve it. Triggers:
  begin with the end in mind, define the goal, what does done look like, definition of done,
  goal contract, write GOAL.md, keep the end state in view, forest not trees, are we on track.
metadata:
  version: "0.1.3"
---

# End in mind

## Operating mode

In Claude Code with the plugin installed, the hooks can load `.sentinel/GOAL.md` and enforce
proofs in a trusted session. In Claude.ai or without the plugin, this skill is guidance only.

## When to use
- Before the first code edit of a task.
- When the session start note says `.sentinel/GOAL.md` is missing or has no `verify:` line.
- When work drifts, or the user asks "are we on track?"
- Not for: the per-edit checks → see `code-sentinel-skills:real-time-code-audit`.
  Project documents → see `code-sentinel-skills:project-atlas`.

## Do it
1. Read the request and the code it touches. Read an existing `.sentinel/GOAL.md` and preserve
   its agreed scope and proof commands. If `docs/atlas/REFERENCE.md` exists, read it.
2. If no `.sentinel/GOAL.md` exists, create it from the template (Claude Code only):
   ```
   mkdir -p .sentinel
   cp "${CLAUDE_PLUGIN_ROOT}/skills/end-in-mind/assets/GOAL.template.md" .sentinel/GOAL.md
   ```
   For an existing contract, update its relevant lines without replacing agreed scope or proofs.
3. Fill in every section. Follow these rules:
   - **Goal:** one sentence a user could check by looking.
   - **Done when:** each line is a pass or fail check. Cut any line that needs a judgment call.
   - **Proof:** at least one `- verify: \`command\`` line. Use the project's real test, lint,
     and type-check commands. `references/proof-commands.md` lists good ones per stack.
   - **Out of scope:** name what you will leave alone.
   - **Forest:** name the callers, the callees, and what must not break.
4. Run each proof command once now. Record which ones already fail, so you know your start line.
5. Show the user the goal in five lines or fewer. Ask only if two readings of the request lead to
   different work.
6. Before each action, ask one question: "Does this move a done-when line toward pass?" If not,
   drop it or write it under "Also noticed" for later.
7. When the request changes, update the existing GOAL.md first, then the code.

## Why / learn
A model writes one token at a time. It sees the line in front of it well and the end state poorly.
A written goal with runnable proof gives the end state the same weight as the current line, on
every turn. At session start, a trusted Claude Code session receives an excerpt from GOAL.md;
an untrusted session receives a pointer to `.sentinel/GOAL.md` as project data, and an instruction
to run each `verify:` command with Bash after the last code edit. Trust added during
a session applies to the next session. A trusted Stop can run outstanding proofs within its time
budget. In an untrusted session, Claude runs proofs with Bash under normal tool permissions; the
hooks do not run the project's proof commands. A foreground Bash run updates proof state only when its trimmed
command matches a `verify:` line, its cwd is the governing project, and the response has no failure signal.

A proof command beats a prose rule. "Tests pass" is a claim. `pytest -q` exiting 0 is a fact.

## Common mistakes
- A goal that describes activity ("refactor auth") → state the end state ("login works with SSO").
- A done-when line nobody can run → turn it into a command or delete it.
- A proof command that is slow → keep all proof under 5 minutes in total. The Stop hook has 560
  seconds for everything, and blocks with "ran out of time" past that.
- Editing a proof command to make it pass → fix the code; tell the user if the check is wrong.
- Replacing an existing goal with a blank template → update the existing contract and preserve its
  agreed scope and proof commands.
- Leaving GOAL.md stale after the request changes → update it first.

## Tailor to your environment
Record your usual proof commands and done-when lines in `references/your-environment.md`.

**Keep your filled-in copy outside the plugin.** This file ships as a *template* and lives inside
the installed plugin, where a `/plugin marketplace update` can overwrite it or refuse to run against
a dirty tree. Copy it into your own project (`.claude/skills-env/end-in-mind.private.md` works well), fill it in
there, and point this skill at that copy. Your specifics then survive updates and stay somewhere you
own rather than in a cache you may not realise is disposable.

## References
- references/proof-commands.md: proof commands by stack, and how to keep them fast
- references/your-environment.md: your usual goals and proof commands (fill in)
