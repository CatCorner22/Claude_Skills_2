# Living reference

The single source of truth for how Code Sentinel is built and why. Update it in the same change as the code.

## Contents

- [Goal and deliverable](#goal-and-deliverable)
- [What the user asked for, and where it lives](#what-the-user-asked-for-and-where-it-lives)
- [Architecture](#architecture)
- [Research: what the evidence says](#research-what-the-evidence-says)
- [Research: similar plugins](#research-similar-plugins)
- [Decisions](#decisions)
- [Constraints and risks](#constraints-and-risks)
- [How it was tested](#how-it-was-tested)
- [Glossary](#glossary)
- [Sources](#sources)

## Goal and deliverable

Code Sentinel cleans supported text before edits, denies known risky patterns, checks syntax and new lint findings, and gates Stop on project proof commands. A trusted Stop runs outstanding proofs, eligible formatters, and project-local checks when their conditions and time budget allow. In an untrusted project, Claude can run proofs with Bash under normal tool permissions; the hooks do not auto-run the project's proof commands. The hooks do not detect arbitrary logic errors or repair code; Claude reviews logic, and project proofs exercise behavior. The checks are in [`.sentinel/GOAL.md`](../../.sentinel/GOAL.md).

At session start, the `session-start` hook gives Claude a goal excerpt in a trusted project. In
an untrusted project it points Claude to `.sentinel/GOAL.md` as project data.

The Stop gate blocks for three same-reason responses by default. The next same-reason attempt
releases with `[code-sentinel] NOT DONE`; a valid final `WAITING ON USER:` question also releases
Stop with that notice.

## What the user asked for, and where it lives

| Request | Where |
|---|---|
| Clean safe characters before supported edits | `pre-edit` hook: cleans `Write`, `Edit`, and `MultiEdit` outside protected strings |
| Refuse patterns in notebooks without cleanup | `pre-edit` hook: applies pattern denials to `NotebookEdit` |
| Check each supported edit | `post-edit` hook: all syntax errors and lint findings new since the file's first edit in the session |
| Keep the forest and the end state in view | `end-in-mind` skill, `.sentinel/GOAL.md`, `session-start` hook, `stop` hook |
| Keep actions tied to the goal | Step 6 of `end-in-mind`; the Stop gate checks project proofs |
| Consistent code quality | Claude's advisory style review; eligible formatters at Stop |
| All relevant languages, pros and cons, guardrails | `lib/languages.json`, `language-guardrails` skill, 29 profiles |
| Mind map, living reference, index per project | `project-atlas` skill and `atlas.py` |
| Deep research and similar plugins | This document |

## Architecture

| Part | Owns | Talks to |
|---|---|---|
| [`hooks/hooks.json`](../../hooks/hooks.json) | Which event calls which handler | Claude Code |
| [`lib/sentinel.py`](../../lib/sentinel.py) | Seven handlers, character cleanup, denials, checks, and state | `languages.json`, `atlas.py`, linters on PATH |
| [`lib/languages.json`](../../lib/languages.json) | 29 language profiles: strengths, weaknesses, guardrails, checks, formatters, proof commands, sources | read by `sentinel.py`, `atlas.py`, tests |
| [`skills/project-atlas/scripts/atlas.py`](../../skills/project-atlas/scripts/atlas.py) | Mind map, index, supported local-link and footnote checks | the project's `docs/atlas/` |
| [`skills/`](../../skills) | Claude's instructions and their rationale | Claude |
| [`tests/test_sentinel.py`](../../tests/test_sentinel.py) | Hook contracts and atlas behavior | everything above |

Five workflow phases are session-start, pre-edit, post-edit, Bash, and Stop. Seven registered
handlers implement them: `session-start`, `pre-edit`, `pre-bash`, `post-edit`, `post-bash`,
`bash-failed`, and `stop`.

```mermaid
flowchart TD
  S[SessionStart] -->|trusted: goal excerpt; untrusted: goal pointer, open findings| C((Claude))
  C -->|Write, Edit, or MultiEdit| P[pre-edit: cleanup and patterns]
  C -->|NotebookEdit| P
  P -->|deny: secret, placeholder, conflict, bidi| C
  P -->|clean text as updatedInput| D[(file on disk)]
  D --> Q[post-edit: all syntax errors, new lint findings]
  Q -->|block with findings| C
  C -->|counted foreground verify command| B[post-bash: record proof]
  C -->|other Bash command| X[post-bash: proof is stale]
  C -->|Bash failure event| X
  C -->|requests Stop| T[stop: re-check, prove, refresh atlas]
  T -->|block with failures| C
  T -->|all pass| E([done])
  T -->|next same-reason attempt after 3 blocks, or valid WAITING ON USER question| N([NOT DONE shown to the user])
  U((User)) -->|/code-sentinel-skills:trust| R[(trust record outside the project)]
  R -->|trusted session: Stop runs proofs; formatters need autoformat and eligibility| T
```

## Research: what the evidence says

1. **Check at the edit, not at the end.** SWE-agent put a linter inside its edit command and discarded edits that failed. Its authors report that this guardrail stops one bad edit from cascading into later errors.[^swe-agent] Their documentation lists it first among the features that helped most.[^swe-aci]
2. **Report only new problems.** SWE-agent's first linter blocked edits to any file that already had lint errors. Users could not edit legacy files at all, and the project fixed it by filtering out errors that were there before the edit.[^swe-560] Code Sentinel takes a lint baseline before the session's first edit to a file.
3. **LLM code has repeatable defect types.** Studies find that generated code passes tests yet carries bugs, security flaws, and code smells that static analysis detects,[^sonar] and that models invent APIs and contradict their own context.[^halluc] One large study of bug types found most are logic and API misuse, not syntax.[^dou] Syntax checks alone are not enough; a trusted Stop can run project proofs, while Claude can run a foreground Bash proof with normal permissions in an untrusted session.
4. **AI-written debt persists.** A study of AI-generated code in real repositories asks whether its quality issues get fixed or pile up as debt.[^debt] This supports blocking at write time.
5. **Hooks are the enforcement point.** Claude Code runs `PreToolUse` before a tool call and can deny it or replace its input. `PostToolUse` can feed a reason back to Claude. `Stop` can refuse to end the turn.[^hooks] The hooks guide recommends fast checks after edits and heavier checks at stop.[^hooks-guide]
6. **A goal needs proof.** Claude Code's own `/goal` keeps a session working toward a condition, but its evaluator judges the conversation and does not run commands.[^goal] A trusted Stop hook can run the command; in an untrusted session Claude runs it with Bash under the user's normal permission rules.
7. **Invisible characters are an attack surface.** Bidirectional controls U+202A–U+202E and U+2066–U+2069 can make code read differently from how it compiles.[^trojan] The pre-edit hook denies those ranges.

## Research: similar plugins

Each repository was cloned and its hooks read. The last column says what Code Sentinel took or changed.

| Plugin | What it does | Taken or changed |
|---|---|---|
| Bully[^bully] | Lint and semantic rules after each edit; session rules at stop | Took the edit-then-stop split |
| Plankton[^plankton] | Format, lint, then a Claude subprocess fixes what remains; guards linter config | Left out the subprocess: it adds latency and a second model's guesses |
| guardrails[^guardrails] | Checks before the write for security and style | Took the before-write layer |
| agentlint[^agentlint] | Policy checks before and after tools; denies and explains, never rewrites | Took "deny with a reason"; added safe rewrites for whitespace only |
| DoD-Guard[^dod] | Executable definition of done enforced at stop | Took the idea; GOAL.md `verify:` lines are the simpler form |
| cc-loopkit[^loopkit] | Goal prompt plus stop checks in a loop | Took the goal-plus-gate pairing |
| claude-review-loop[^review-loop] | A second reviewer at stop | Left out: review after the fact is the wait the user wants gone |
| Superpowers[^superpowers] | Skills for verification before completion and test-first work | Kept as skills; added hooks so the rule is enforced |
| security-guidance[^official] | Pattern warnings on edit; model review at stop | Took the pattern check; made secrets a hard deny |
| Loupe[^loupe] | Secret scan, fast per-edit checks, autofix and slow lint at stop | Took "format at stop, not per edit" |
| claude-standards[^standards] | Session guidance plus enforced format and protected files | Took session-start guidance |
| claude-code-quality-hook[^quality-hook] | Lint after edit with model-driven fixes | Left out model-driven fixes |
| TypeScript hooks[^ts-hooks] | Project-aware TypeScript checks after edit | Took "use the project's own tool from `node_modules`" |
| oh-my-mermaid[^omm] | Architecture diagrams generated from code | Took generated diagrams; added the citation and footnote index |
| session-map[^session-map], archmap[^archmap] | Maps of a session or a codebase | Took the mind-map form |
| CodeRabbit[^coderabbit] | Hosted AI review, callable from Claude Code | Out of scope: needs an outside service |

What none of them combine: character cleaning before the write, a new-problems-only lint baseline, a proof-running Stop gate, per-language guardrail cards, and a generated citation index.

## Decisions

| Date | Decision | Why | Source |
|---|---|---|---|
| 2026-12-11 | Clean characters in `PreToolUse` with `updatedInput`, not by rewriting the file after | The file never differs from what Claude believes it wrote, so the next Edit does not fail on a stale read | [^hooks] |
| 2026-12-11 | Fix only what cannot change meaning | A silent logic rewrite is a new defect source | [^agentlint] |
| 2026-12-11 | Lint baseline per file; report new problems only | Legacy files must stay editable | [^swe-560] |
| 2026-12-11 | Formatters run at stop, and only where the project has that formatter's config | A formatter run mid-task changes the file under Claude; a formatter on an unformatted codebase makes a huge diff | [^loupe] |
| 2026-12-11 | A trusted Stop runs the proof commands itself | A claim that tests pass is not proof | [^goal] |
| 2026-12-13 | The hooks execute a project's commands, formatters, and own linters only after the user trusts the project; the record lives outside the project and ends when a proof command changes | A file in a cloned repository is not the user's consent to run it | [^hooks] |
| 2026-12-13 | A matching foreground `verify:` command counts only in the governing project with a response that has no failure signal; other Bash commands and failed Bash events stale earlier proof | A session that edits through Bash must still prove the result | [^hooks] |
| 2026-12-13 | A scanner marks string literals, and cleanup skips them | A character inside a string is data | |
| 2026-12-13 | Claude Code asks the user before Claude edits the goal or config file | The gate's own settings must not be loosened unseen | [^hooks] |
| 2026-12-13 | A line that starts `WAITING ON USER:` lets a turn end with a `NOT DONE` notice | Claude must be able to ask a question | [^hooks] |
| 2026-12-11 | Give up after 3 identical stop blocks, loudly | An endless loop costs more than the defect | [^hooks] |
| 2026-12-11 | Hooks fail open | A bug in the sentinel must not block work | [^hooks] |
| 2026-12-11 | One data file for languages | Generated-reference output and the sync test expose drift from the source data | |
| 2026-12-11 | Hooks use the Python standard library, except YAML syntax checks need optional PyYAML | Only YAML syntax checks need the optional parser | |

## Constraints and risks

- Edits made through Bash are not checked one by one. A counted foreground `verify:` run leaves that proof current; other Bash commands and failed Bash events stale earlier proofs.
- Where the string scanner cannot follow a string form, cleanup changes nothing in that file.
- In a trusted project the Stop hook runs the `verify:` commands without a permission prompt. Trust is the user's act, per project, and ends when a `verify:` line changes.
- The hooks require Python 3.8 or later on PATH and Claude Code's Bash tool. If `python3` is absent, the hooks cannot run and no checks are enforced, regardless of operating system. TOML syntax checks need Python 3.11; YAML syntax checks need optional PyYAML, and the hook reports when PyYAML is unavailable.
- Not yet proven in a real Claude Code session. [LIVE-CHECK.md](../LIVE-CHECK.md) lists the steps.
- Built-in checks need no external tool except PyYAML for YAML syntax. PATH checks run when their executable is available; project-local tools and linters that load project configuration run only in a trusted project. Unavailable and timed-out checks are reported as skipped.
- Claude.ai has no hooks. The skills work there as guidance only.
- The placeholder and secret patterns are narrow by design. They can miss new forms.

## How it was tested

- Results of the checks for each repair batch are in the repository's `hinshitsu/code-sentinel-review/evidence/builder/` folder; the `AUDIT-LOG.md` entry that cites each file names the commit.
- `claude plugin validate`: the manifest, hooks, and skills load.
- A manual run with Ruff installed confirmed that an old unused import is ignored and a new one blocks.
- Not tested: a live Claude Code session. The build machine had no Claude login.

## Glossary

- **Atlas:** the three documents in `docs/atlas/`.
- **Baseline:** a file's lint findings before the session's first edit to it.
- **Goal contract:** `.sentinel/GOAL.md`.
- **Proof command:** a `verify:` line in the goal contract. It must exit 0.
- **Stop gate:** the Stop hook.

## Sources

All read 2026-12-11.

[^swe-agent]: Yang, Jimenez, Wettig, et al., "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering", https://arxiv.org/abs/2405.15793
[^swe-aci]: SWE-agent documentation, "Agent Computer Interface", https://swe-agent.com/0.7/background/aci/
[^swe-560]: SWE-agent issue 560 and its fix, "Linting blocks for existing lint errors", https://github.com/SWE-agent/SWE-agent/pull/593
[^sonar]: Sabra, Schmitt, Tyler, "Assessing the Quality and Security of AI-Generated Code: A Quantitative Analysis", https://arxiv.org/abs/2508.14727
[^halluc]: Liu, Liu, Shi, et al., "Beyond Functional Correctness: Exploring Hallucinations in LLM-Generated Code", https://arxiv.org/abs/2404.00971
[^dou]: Dou, Jia, Wu, et al., "What's Wrong with Your Code Generated by Large Language Models? An Extensive Study", https://arxiv.org/abs/2407.06153
[^debt]: Liu, Widyasari, Zhao, et al., "Debt Behind the AI Boom: A Large-Scale Empirical Study of AI-Generated Code in the Wild", https://arxiv.org/abs/2603.28592
[^hooks]: Anthropic, "Hooks reference", Claude Code documentation, https://code.claude.com/docs/en/hooks
[^hooks-guide]: Anthropic, "Get started with hooks", Claude Code documentation, https://code.claude.com/docs/en/hooks-guide
[^goal]: Anthropic, "Goal", Claude Code documentation, https://code.claude.com/docs/en/goal
[^trojan]: Boucher and Anderson, "Trojan Source: Invisible Vulnerabilities", https://trojansource.codes/
[^bully]: dynamik-dev, Bully, https://github.com/dynamik-dev/bully
[^plankton]: alexfazio, Plankton, https://github.com/alexfazio/plankton
[^guardrails]: thkt, guardrails, https://github.com/thkt/guardrails
[^agentlint]: mauhpr, agentlint-plugin, https://github.com/mauhpr/agentlint-plugin
[^dod]: atoslins, DoD-Guard, https://github.com/atoslins/dod-guard
[^loopkit]: ksed8, cc-loopkit, https://github.com/ksed8/cc-loopkit
[^review-loop]: hamelsmu, claude-review-loop, https://github.com/hamelsmu/claude-review-loop
[^superpowers]: obra, Superpowers, https://github.com/obra/superpowers
[^official]: Anthropic, official Claude Code plugins, https://github.com/anthropics/claude-plugins-official
[^loupe]: buvis, Loupe, https://github.com/buvis/claude-loupe
[^standards]: PlakarKorp, claude-standards, https://github.com/PlakarKorp/claude-standards
[^quality-hook]: dhofheinz, claude-code-quality-hook, https://github.com/dhofheinz/claude-code-quality-hook
[^ts-hooks]: bartolli, claude-code-typescript-hooks, https://github.com/bartolli/claude-code-typescript-hooks
[^omm]: oh-my-mermaid, https://github.com/oh-my-mermaid/oh-my-mermaid
[^session-map]: dan-abreu, session-map, https://github.com/dan-abreu/session-map
[^archmap]: juxstin1, archmap-plugin, https://github.com/juxstin1/archmap-plugin
[^coderabbit]: CodeRabbit, "Claude Code integration", https://docs.coderabbit.ai/cli/claude-code-integration
