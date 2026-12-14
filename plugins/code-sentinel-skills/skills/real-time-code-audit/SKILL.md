---
name: real-time-code-audit
description: >-
  Explains and tunes the Code Sentinel hook loop that audits code as it is written: a pre-write
  pass that strips stray whitespace and invisible characters and blocks secrets, placeholder code,
  and conflict markers; a post-write pass that checks syntax and lint and reports only new
  problems; and a Stop gate that formats, re-checks, and runs the proof commands. Also sets the
  style bar for code written under it. Use when a hook blocks an edit, when configuring or
  switching off the sentinel, or when the user wants defects caught as code is written instead of
  later. Triggers: audit code in real time, fix as you go, hook blocked my edit, code sentinel,
  trailing whitespace, why can't Claude stop, sentinel config, self-audit, catch bugs while writing.
metadata:
  version: "0.1.0"
---

# Real-time code audit

## When to use
- A `[code-sentinel]` message appears and you need to act on it.
- You want to check, tune, or switch off the hooks for a project.
- You are writing code and want the style bar the hooks hold you to.
- Not for: writing the goal → see `code-sentinel-skills:end-in-mind`.
  Per-language rules → see `code-sentinel-skills:language-guardrails`.
  Deciding whether code should exist at all → see `full-stack-dev-skills:lean-code-principles`.

## Do it
1. **Know the loop.** The hooks run by themselves; you do not call them.

   | When | What runs | What you see |
   |---|---|---|
   | Session start, and after compaction | Loads GOAL.md, open findings, atlas pointer | A context note |
   | Before Write or Edit | Cleans characters outside strings; blocks secrets, placeholders, conflict markers, bidi controls | A cleaned write, or a deny with the reason |
   | After Write or Edit | Syntax check and linter on that file; new problems only | Nothing, or a block listing the problems |
   | After Bash | Records a proof command that passed in the foreground; any other command makes proof stale | Nothing |
   | Stop | Re-checks touched files, proves the proof commands, refreshes the atlas. In a trusted project it also formats and runs the proofs itself | Nothing, or a block listing what failed |

2. **When a write is denied,** write the real, complete content and retry. Do not split a secret
   or reword a placeholder to slip past the check. Load a secret from the environment instead.
3. **When an edit is blocked,** fix the listed problems in that file first. Then go on.
4. **When Stop is blocked,** read the failing output, fix the cause, and finish again. Do not
   edit the proof command to pass. If the check itself is wrong, tell the user.
   - "proof not run" means the project is not trusted. Run each named command with the Bash
     tool, alone, unchanged, in the foreground. Only the user can trust a project, with
     `/code-sentinel-skills:trust`. Do not run the trust command yourself.
   - If you cannot go on without the user's answer, end your message with a line that starts
     `WAITING ON USER:` and the question. The gate lets that turn end and tells the user `NOT DONE`.
5. **Hold the style bar** while you write, so the hooks have nothing to say:
   - Every character earns its place. No trailing spaces, no doubled blank lines, no dead code.
   - No comment that restates the code. No commented-out code. No debug prints.
   - One name per idea. Names say what a thing is, not how it is built.
   - Small functions with one job. Order a file top-down: public first, helpers below.
   - Match the file's existing style before your own taste.
   - Write the whole thing. Never leave "rest of code here".
6. **Tune it** with `.sentinel/config.json` in the project. `references/hooks-and-config.md` lists
   every key, each check, and the off switch.
7. **Check state** at any time (Claude Code only):
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" status
   ```

## Why / learn
A fix costs least at the moment the defect is written. The same context is still loaded and
nothing else depends on the bad line yet. A review pass at the end pays for that context twice
and makes the user wait. So the loop puts each check at the earliest point that can run it.

Three layers, cheapest first:
- **Before the write:** pure text checks, a few milliseconds. The bad character never reaches disk,
  so the file never disagrees with what Claude believes it wrote.
- **After the write:** real parsers and linters on one file. Fast enough to run on every edit.
- **At stop:** the slow, whole-project truth: formatters and the proof commands.

The post-write check compares against the file's lint state from before your first edit. Old
problems in a legacy file do not block you. Only what you added does.

The hooks fix only what cannot change meaning. Whitespace and invisible characters qualify. Logic
does not. For logic, the hook reports and Claude fixes, because a silent rewrite of logic is its
own defect source.

The Stop gate gives up after three identical blocks and tells the user "NOT DONE". A gate that
loops forever wastes more time than the defect it guards.

## Common mistakes
- Treating a block as noise and moving on → the next edit builds on a broken file. Fix first.
- Expecting the formatter to run in a project with no formatter config → it will not. The hook
  formats only where the project opted in: the formatter's config file, or for Go, Rust, and Dart
  the project file (`go.mod`, `Cargo.toml`, `pubspec.yaml`), because those toolchains have one format.
- Expecting lint findings with no linter installed → the hook uses what is on PATH. Install the
  tools named in `code-sentinel-skills:language-guardrails`.
- Trailing spaces "missing" from Markdown fixes → Markdown is exempt: two trailing spaces mean a line break.
- Proof takes minutes at every stop → narrow the proof command, or run it by Bash once after
  the last edit: a fresh pass counts until the next edit or other Bash command.
- Running a proof command in the background, or with extra flags → it does not count. Run the
  exact `verify:` text in the foreground.

## Tailor to your environment
Record your team's config and house style in `references/your-environment.md`.

**Keep your filled-in copy outside the plugin.** This file ships as a *template* and lives inside
the installed plugin, where a `/plugin marketplace update` can overwrite it or refuse to run against
a dirty tree. Copy it into your own project (`.claude/skills-env/real-time-code-audit.private.md` works well), fill it in
there, and point this skill at that copy. Your specifics then survive updates and stay somewhere you
own rather than in a cache you may not realise is disposable.

## References
- references/hooks-and-config.md: every hook, check, pattern, config key, and limit
- references/your-environment.md: your config and house style (fill in)
