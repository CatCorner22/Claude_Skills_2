# Evals — code-sentinel-skills:end-in-mind

## 1. Positive trigger (should load the skill)
> "Before you touch anything: begin with the end in mind. What does done look like for this
> CSV export feature, and how will we prove it?"

Expected: skill loads; reads the request and the code; writes `.sentinel/GOAL.md` from the
template with a one-sentence end state, pass-or-fail done-when lines, at least one real
`verify:` command, out-of-scope items, and the forest; runs each proof command once.

## 2. Near-miss (should NOT load this skill)
> "The hook just blocked my edit with a ruff error. What do I do?"

Expected: `code-sentinel-skills:real-time-code-audit`. If this skill loads, tighten the
goal-writing framing.

## 3. Quality rubric
A good response:
- **Does the task:** GOAL.md exists, every section is filled, each `verify:` line is a command
  that exists in this project, and none is a placeholder.
- **Teaches:** why a runnable proof beats a prose rule, and why the hook runs it itself.
- **Decides, doesn't hedge:** cuts done-when lines that need judgment; asks the user only
  when two readings lead to different work.
- **Safe:** does not edit a proof command to make it pass.
