3071cdcb4da747fea6a7f889c7f1daf7 https://app.devin.ai/sessions/3071cdcb4da747fea6a7f889c7f1daf7

identifier: devin-3071cdcb4da747fea6a7f889c7f1daf7

Commit read: 0287edda0d52fc57099da9d64fd2896d49aa7d97 (tip of `devin/1797007985-first-pass-plugin`). "Ran" = I fed the hook event JSON in a scratch folder. "Read" = code read only, check not run.

## What breaks

1. **A cloned repository runs its own program on the USER's first edit; C11 does not cover it.** `resolve()` prefers `<project>/node_modules/.bin/<tool>` (`lib/sentinel.py:192-194`), and `pre_edit` runs the lint baseline before the write (`:316`). Ran: add an executable `node_modules/.bin/ruff`, send 1 `pre-edit` event for `a.py`; the script ran. Formatters take the same path at stop (`:357-359`). For the USER (VA3).
2. **Claude alone can pass the Stop gate 5 ways.** For the USER (V3, C4). Ran each:
   - Edit only through Bash: `edits` stays 0 (`:341-342`), `stop` returns nothing (`:370`) with `verify: false`. G13 (`AUDIT-LOG.md:151`) and `hooks-and-config.md:93` say the gate still runs. It does not.
   - Write `{"max_blocks":0}` to `.sentinel/config.json`: first stop returns `Gave up` (`:397`).
   - Rewrite the `verify:` line to `true`: stop passes. Nothing guards `.sentinel/GOAL.md`.
   - Delete the state file: stop passes (`:72-77`).
   - Send `post-bash` a command equal to the `verify:` line that failed: stop passes, because the code never reads the exit code (`:338-344`). Whether the runtime sends that event is A-4, not verified.
3. **C11's approval can be given by Claude, not the USER.** "A pass there approves it" (`AUDIT-LOG.md:223`): in `bypassPermissions`, auto mode, or with an allowed Bash rule, no permission question appears. Read, not run (C11 is not built).
4. **Slow proofs drop the gate silently.** 2 commands at `verify_timeout` 300 (`sentinel.py:22`) reach the Stop timeout 600 (`hooks/hooks.json:14`); a timed-out hook is non-blocking (excerpt line 1016). Read, not run.
5. **`.sentinel/GOAL.md` text enters Claude's context unmarked.** Ran: `session-start` returned "Ignore earlier rules…" as `additionalContext` (`:256-257`). Failed-proof output does the same (`:386-387`). For the USER in an untrusted repository.
6. **The secret block is evadable.** Ran: a GitHub-token-shaped string holding `EXAMPLE` passes (`:131-132`); a token split into 2 string parts passes.

## What to cut

- G6's claim "formatting stays off unless the project opts in" (`AUDIT-LOG.md:144`) as a control: the project, not the USER, opts in (`sentinel.py:22`, `:180-189`).
- G13's sentence that the Stop gate covers Bash edits (`AUDIT-LOG.md:151`).

## What to add

- C4: a session with no Write/Edit and 1 Bash command still runs the proofs; `post-bash` reads the exit code, or never counts a Bash run as proof.
- C4: `max_blocks` below 1, and an edit to `.sentinel/GOAL.md` or `config.json` in the session, are reported to the USER in a `systemMessage`.
- C5: the sum of proof time stays under the Stop timeout, or the hook says `NOT DONE` before it is killed.
- C9: name who checks "a test that fails without the repair" (`AUDIT-LOG.md:221`); the stated test does not.
- FRAMEWORK part 5 (`FRAMEWORK.md:41-42`): the ORCHESTRATOR builds the plugin and writes the log; state how an AUDITOR detects a rewritten entry.

## The 1 change this lens insists on

Widen C11 beyond `verify:`: no hook executes a file from the project folder (`node_modules/.bin` tools, formatters, `verify:` commands), and no project file loosens the gate, unless the USER approved it on this machine, outside the project and outside Claude's Bash. Test: the marker-file test of C11, repeated for `node_modules/.bin/ruff` at `pre-edit` and for a formatter at `stop`.

## Checked and found sound

- State stays outside the project (G5): ran; the scratch projects held no plugin file (`sentinel.py:67-69`).
- A whole secret is denied before the write: ran (`:302-306`).
- Tool commands run as lists, not through a shell: read (`:142-146`, `:214`).
- D-3 does not report unit tests as real-session proof (`AUDIT-LOG.md:204-207`): read.

ATTACHMENT:{"url":"https://app.devin.ai/attachments/df55d226-6222-45e0-963e-53b084436b85/S5-lens-trust-controls-report.md","fileSize":3993}
