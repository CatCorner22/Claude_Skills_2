---
name: real-time-code-audit
description: >-
  Explains Code Sentinel's supported character cleanup, pattern denials, syntax checks, new lint
  findings, and project proof gate. The hooks do not detect arbitrary logic errors or repair code.
  Claude reviews code style as advice; installed hooks enforce only their listed checks. Use when
  a hook blocks an edit, when configuring or switching off the sentinel, or when the user wants
  checks during coding. Triggers: audit code in real time, fix as you go, hook blocked my edit,
  code sentinel, trailing whitespace, why can't Claude stop, sentinel config, self-audit, catch
  bugs while writing.
metadata:
  version: "0.1.2"
---

# Real-time code audit

## Operating mode

In Claude Code with the plugin installed, hooks run the checks below. In Claude.ai or without the
plugin, these steps are guidance only; no hook runs.

## When to use
- A `[code-sentinel]` message appears and you need to act on it.
- You want to check, tune, or switch off the hooks for a project.
- You are writing code and want the style bar the hooks hold you to.
- Not for: deciding whether the task needs the code at all → see `full-stack-dev-skills:lean-code-principles`.
- Not for: writing the goal → see `code-sentinel-skills:end-in-mind`.
  Per-language rules → see `code-sentinel-skills:language-guardrails`.

## Do it
1. **Know the loop.** In Claude Code the hooks run by themselves; in other modes, use this as a review checklist.

   | When | What runs | What you see |
   |---|---|---|
   | Session start, and after compaction | `session-start` loads up to 2,000 characters of `.sentinel/GOAL.md` for Claude in a trusted project; otherwise, it points Claude to the file as project data and tells Claude to run each `verify:` proof with Bash after its last code edit. It reports open findings and atlas path | A context note |
   | Before `Write`, `Edit`, or `MultiEdit` | Cleans eligible characters outside protected strings; blocks secrets, placeholders, conflict markers, bidi controls, and Hangul fillers in code outside strings, comments, and recognized JSX text-child spans | A cleaned write, or a deny with the reason |
   | Before `NotebookEdit` | Applies pattern denials without character cleanup | A deny with the reason, or no change |
   | After `Write`, `Edit`, `MultiEdit`, or `NotebookEdit` | Checks all syntax errors and lint findings new since the file's first edit in the session | Nothing, or a block listing the problems |
   | After Bash | Counts only a foreground `verify:` match after trimming, with no failure signal and the governing project as cwd; a matching but uncounted event leaves proof unchanged, while another Bash command makes earlier proof stale | Nothing, or a stale-proof state |
   | Bash failure | Marks earlier proof stale | Nothing |
   | Stop | In a trusted project, re-checks touched files, runs eligible formatters and proofs, and refreshes the atlas within the time budget; otherwise names proofs for Claude to run | Nothing, a proof notice, or a block listing failures |

2. **When a write is denied,** write the real, complete content and retry. Do not split a secret
   or reword a placeholder to slip past the check. Load a secret from the environment instead.
3. **When an edit is blocked,** fix the listed problems in that file first. Then go on.
4. **When Stop is blocked,** read the failing output, fix the cause, and finish again. Do not
   edit the proof command to pass. If the check itself is wrong, tell the user.
   - `proof not run` means the project was untrusted for this session. Run each named command with the Bash
     tool, alone, unchanged, in the foreground. To avoid this block, run each `verify:` command that way
     after your last code edit, before you finish. Only the user can trust a project, with
     `/code-sentinel-skills:trust`. Do not run the trust command yourself.
   - If a trusted Stop skips a proof because its time budget expired, the hook names that command.
   - If you cannot go on without the user's answer, end your message with a line that starts
     `WAITING ON USER:` and the question. The gate lets that turn end and tells the user `NOT DONE`.
5. **Claude applies the advisory style bar** while writing:
   - Claude reviews characters, unused code, and blank-line style as advisory guidance; hooks enforce only their listed checks.
   - No comment that restates the code. No commented-out code. No debug prints.
   - One name per idea. Names say what a thing is, not how it is built.
   - Small functions with one job. Order a file top-down: public first, helpers below.
   - Match the file's existing style before your own taste.
   - Write the whole thing. Never leave "rest of code here".
6. **Tune it** with `.sentinel/config.json` in the project (Claude Code only). The
   `references/hooks-and-config.md` file lists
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

The hooks clean supported characters and deny listed patterns. Syntax errors, new lint findings,
and failing project proofs produce reports. They do not detect arbitrary logic errors or repair
code. Claude reviews logic and style as advice, and project proofs exercise behavior.

The Stop gate releases after the next same-reason attempt once the configured `max_blocks`
threshold is reached (default 3), and shows the user `NOT DONE`. A valid final
`WAITING ON USER:` question also releases Stop with that notice.

## Common mistakes
- Treating a block as noise and moving on → the next edit builds on a broken file. Fix first.
- Expecting the formatter to run just because a config file exists → Stop also needs a trusted
  project, `autoformat: true`, a touched file inside the project, an available formatter, and
  enough time. Config files select formatters; Go, Rust, and Dart use their project files
  (`go.mod`, `Cargo.toml`, `pubspec.yaml`).
- Expecting lint findings with no linter installed → the hook uses what is on PATH. Install the
  tools named in `code-sentinel-skills:language-guardrails`.
- Trailing spaces "missing" from Markdown fixes → Markdown is exempt: two trailing spaces mean a line break.
- Proof takes minutes at every stop → narrow the proof command, or run the exact `verify:` text
  in the foreground after the last edit. Other Bash commands and failed Bash events stale proof.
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
- `references/hooks-and-config.md`: every hook, check, pattern, config key, and limit
- `references/your-environment.md`: your config and house style (fill in)
