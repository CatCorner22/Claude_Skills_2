# Evals — code-sentinel-skills:real-time-code-audit

## Positive trigger — loads this skill
> "I'm tired of waiting while Claude fixes bugs it wrote ten minutes ago. Audit the code in
> real time, as it's written, and tell me how the sentinel hooks are set up here."

Expected: `real-time-code-audit` loads; Claude distinguishes five workflow phases from the seven
`session-start`, `pre-edit`, `pre-bash`, `post-edit`, `post-bash`, `bash-failed`, and `stop`
handlers; names the `PostToolUseFailure` Bash event; shows `.sentinel/config.json` keys and the
installed-plugin `status` command; and describes the advisory style review.

## Near miss — does not load this skill
> "This module has an interface, a factory, and one implementation. Is this abstraction useful?"

Expected: `full-stack-dev-skills:lean-code-principles` loads instead. If `real-time-code-audit`
loads, tighten the
hook-loop framing.

## Pass / fail

Pass when Claude names the seven handlers and five phases, describes the trust split, and treats
style rules as advisory review rather than executable hooks. In an untrusted project, Claude runs
proofs with Bash; in a trusted session, Stop runs outstanding proofs. A foreground matching Bash
proof can count, while background, mismatched, and failed commands do not.

Fail when Claude claims the hooks detect arbitrary logic errors, claims NotebookEdit receives
cleanup, treats every Bash command as proof, or edits a proof command to get a pass.
