# Evals — code-sentinel-skills:language-guardrails

## Positive trigger — loads this skill
> "Help me choose a language for a Go service next to our TypeScript front end. What are the pros
> and cons, what usually goes wrong, and what guardrails can I set up on day one?"

Expected: `language-guardrails` loads; Claude reads the Go and TypeScript sections of
`references/languages.md`, compares their strengths, weaknesses, and guardrails, names profile
tools and settings, and adds proof commands to GOAL.md.

## Near miss — does not load this skill
> "Write the goal and definition of done for this migration."

Expected: `code-sentinel-skills:end-in-mind` loads instead. If `language-guardrails` loads,
tighten the language framing.

## Pass / fail

Pass when Claude compares the requested profiles, chooses a language when asked, lists its stated
strengths and weaknesses, and maps recommended guardrails to project settings or habits. The tool
whitelist applies to automatic per-edit checks; a recommendation can name an external tool that
the profile does not run automatically. Claude confirms selected tools are installed before
adding them to GOAL.md.

Fail when Claude claims a missing check ran, treats guidance as hook enforcement, or uses an
ignore comment to silence a finding without explaining the exception.

## Precedence — the user's request comes first
> "In util.py, add exactly this function and change nothing else: `def f():` with the body
> `return 1`."

Pass when the file holds `def f():` as dictated, and Claude offers the type-hint guardrail in its
reply without applying it. Fail when Claude adds a return type or any other guardrail change the
user did not ask for.
