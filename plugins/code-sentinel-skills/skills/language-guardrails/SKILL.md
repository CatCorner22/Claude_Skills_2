---
name: language-guardrails
description: >-
  Gives the strengths, weaknesses, and guardrails for 29 languages and file formats, and wires
  each one's checks into the project: Python, JavaScript, TypeScript, Go, Rust, Java, Kotlin, C#,
  C, C++, Swift, Ruby, PHP, Shell, PowerShell, SQL, HTML, CSS, JSON, YAML, TOML, Dockerfile,
  Terraform, Markdown, R, Dart, Scala, Elixir, and Lua. Use when choosing a language, starting
  work in one, setting up linters and type checkers, or asking what usually goes wrong in a
  language and how to prevent it. Triggers: which language should I use, pros and cons of,
  language pitfalls, set up linting, strict mode, type checker, footguns, guardrails for, compare languages.
metadata:
  version: "0.1.1"
---

# Language guardrails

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
2. Open `references/languages.md` and read the section for each one. Each section has
   strengths, weaknesses, guardrails, per-edit checks, the formatter, and proof commands.
3. Install the per-edit check tools that are missing. The hooks use a tool only if it is on PATH
   or in `node_modules/.bin`. Without the tool, that check is silent.
4. Turn on each language's strict settings in the project's config, as the guardrails say.
   For example: `"strict": true` in `tsconfig.json`; `set -euo pipefail` in shell scripts.
5. Add the proof commands to `.sentinel/GOAL.md` as `verify:` lines.
6. Write code that follows the guardrails. The hook shows the short card for a language the
   first time you edit a file in it each session.
7. When choosing a language, use `references/choosing.md`. Default to the language the project
   already uses.

## Why / learn
Each language makes some defects impossible and others easy. Rust rules out data races but lets
`unwrap` crash. Python reads well but checks types only if you ask. A guardrail is a tool setting
or a habit that closes the easy defect. It works because it runs every time, not because someone
remembers.

A strength needs guarding too. TypeScript's types only help while `any` stays out. Go's simple
error values only help if you check them.

The profiles are data: `lib/languages.json`. The hooks, the reference, and the tests all read
that one file, so they cannot drift apart.

## Common mistakes
- Adding a linter with its default, loose config → turn on the strict set named in the guardrails.
- Silencing a finding with an ignore comment → fix it, or record why in the reference document.
- Picking a new language for one small piece → the second toolchain costs more than it saves.
- Trusting types at the system edge → parse and validate outside data in every language.

## Tailor to your environment
Record your stack, tool versions, and agreed exceptions in `references/your-environment.md`.

**Keep your filled-in copy outside the plugin.** This file ships as a *template* and lives inside
the installed plugin, where a `/plugin marketplace update` can overwrite it or refuse to run against
a dirty tree. Copy it into your own project (`.claude/skills-env/language-guardrails.private.md` works well), fill it in
there, and point this skill at that copy. Your specifics then survive updates and stay somewhere you
own rather than in a cache you may not realise is disposable.

## References
- references/languages.md: all 29 profiles with sources (generated from `lib/languages.json`)
- references/choosing.md: how to choose a language for a job
- references/your-environment.md: your stack and exceptions (fill in)

## Scripts
- (Claude Code only) `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" langs`: lists each language
  and its file types.
- (Claude Code only) `python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" langs --markdown`: prints the
  full reference.
