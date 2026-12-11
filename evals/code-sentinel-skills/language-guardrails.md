# Evals — code-sentinel-skills:language-guardrails

## 1. Positive trigger (should load the skill)
> "We're starting a Go service next to our TypeScript front end. What are the pros and cons of
> each, what usually goes wrong, and what guardrails should I set up on day one?"

Expected: skill loads; reads the Go and TypeScript sections of `references/languages.md`;
gives strengths, weaknesses, guardrails; names the tools to install and the strict settings;
adds proof commands to GOAL.md.

## 2. Near-miss (should NOT load this skill)
> "Write the goal and definition of done for this migration."

Expected: `code-sentinel-skills:end-in-mind`. If this skill loads, tighten the language framing.

## 3. Quality rubric
A good response:
- **Does the task:** every guardrail it names maps to a tool setting or a concrete habit, and
  every tool it names is in the profile.
- **Teaches:** each language makes some defects impossible and others easy; a guardrail works
  because it runs every time.
- **Decides, doesn't hedge:** when asked to choose, picks one language and names the main risk
  to guard; defaults to the language already in the project.
- **Safe:** does not silence findings with ignore comments; says when a check tool is missing.
