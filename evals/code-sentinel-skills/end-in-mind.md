# Evals — code-sentinel-skills:end-in-mind

## Positive trigger — loads this skill
> "Before you touch anything: begin with the end in mind. What does done look like for this
> CSV export feature, and how will we prove it?"

Expected: `end-in-mind` loads; Claude reads the request and code, then writes `.sentinel/GOAL.md` from the
template with a one-sentence end state, pass-or-fail done-when lines, at least one real
`verify:` command, out-of-scope items, and the forest; runs each proof command once.

## Near miss — does not load this skill
> "The hook just blocked my edit with a ruff error. What do I do?"

Expected: `code-sentinel-skills:real-time-code-audit` loads instead. If `end-in-mind` loads, tighten the
goal-writing framing.

## Pass / fail

Pass when Claude creates `.sentinel/GOAL.md` with the requested scope, one-sentence end state,
testable done-when checks, and real proof commands it has run once. If a goal already exists,
Claude updates it without discarding agreed scope or proofs.

Fail when Claude leaves a placeholder proof, changes a proof command to obtain a pass, or replaces
an existing goal with a blank template.
