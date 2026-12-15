---
name: language-guardrails
description: >-
  Gives guidance on strengths, weaknesses, and guardrails for 29 languages and file formats.
  Helps Claude select checks for a project and add proof commands; installed hooks run only checks
  that meet their availability and trust conditions. Use when choosing a language, starting work
  in one, or setting up selected tools. Triggers: help me choose a language, pros and cons of,
  language pitfalls, set up linting, strict mode, type checker, footguns, guardrails for, compare
  languages.
metadata:
  version: "0.1.3"
---

# Language guardrails

## Operating mode

In Claude Code with the plugin installed, hooks run configured checks under their availability
and trust rules. In Claude.ai or without the plugin, these profiles provide guidance only.

## When to use
- Starting work in a language, or adding one to a project.
- Choosing a language for a new piece.
- Setting up the linter, formatter, and type checker so the hooks have something to run.
- Not for: how the hooks run those tools → see `code-sentinel-skills:real-time-code-audit`.

## Do it
1. Find the languages in play:
   ```
   git ls-files | sed 's/.*\.//' | sort | uniq -c | sort -rn | head
   ```
2. Open `references/languages.md` and read the section for each one. Each section separates
   guidance, per-edit checks, formatters, and proof commands.
3. Select the per-edit checks the project will use. Built-in syntax checks have no external
   executable requirement except PyYAML for YAML syntax. PATH tools run when available;
   project-local tools and linters that load project configuration run only in a trusted project.
   Unavailable or timed-out checks are reported as skipped; the hook reports when PyYAML is absent.
4. Configure only the selected checks and their strict settings in the project config.
   For example: `"strict": true` in `tsconfig.json`; `set -euo pipefail` in shell scripts.
5. Run each selected check and confirm its result. Add project proof commands to an existing
   `.sentinel/GOAL.md` without replacing agreed scope or proofs; create a contract only when none
   exists.
6. Write code with the selected guardrails in view. The guardrails are advice: the user's request
   and the file's existing style come first. When a guardrail conflicts with either, follow the
   user and name the guardrail you set aside. In Claude Code the hook shows a profile card the
   first time a supported file type is edited in a session.
7. When selecting a language, use `references/choosing.md`. Default to the language the project
   already uses.

## Why / learn
Each language makes some defects impossible and others easy. Rust rules out data races but lets
`unwrap` crash. Python reads well but checks types only if you ask. A guardrail is a tool setting
or a habit that closes an easy defect. Claude applies habits during review; a selected tool check
runs only when its tool is available and the hook's trust rules permit it.

A strength needs guarding too. TypeScript's types only help while `any` stays out. Go's simple
error values only help if you check them. Claude selects and runs tools; a listed profile check
does not run unless its availability and trust conditions hold.

The profiles are data: `lib/languages.json`. The generator builds `references/languages.md` from
that source, and a synchronization test detects output drift.

## Common mistakes
- Adding a linter with its default, loose config → turn on the strict set named in the guardrails.
- Silencing a finding with an ignore comment → fix it, or record why in the reference document.
- Picking a new language for one small piece → the second toolchain costs more than it saves.
- Applying a guardrail the user did not ask for, such as adding type hints to code the user
  dictated → the user's request comes first. Offer the guardrail; do not apply it unasked.
- Trusting types at the system edge → parse and validate outside data in every language.

## Tailor to your environment
Record your stack, tool versions, and agreed exceptions in `references/your-environment.md`.

**Keep your filled-in copy outside the plugin.** This file ships as a *template* and lives inside
the installed plugin, where a `/plugin marketplace update` can overwrite it or refuse to run against
a dirty tree. Copy it into your own project (`.claude/skills-env/language-guardrails.private.md` works well), fill it in
there, and point this skill at that copy. Your specifics then survive updates and stay somewhere you
own rather than in a cache you may not realise is disposable.

## References
- `references/languages.md`: all 29 profiles with sources (generated from `lib/languages.json`)
- `references/choosing.md`: how to choose a language for a job
- `references/your-environment.md`: your stack and exceptions (fill in)

## Scripts
- (Claude Code only) `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" langs`: lists each language
  and its file types.
- (Claude Code only) `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" langs --markdown`: prints the
  full reference.
