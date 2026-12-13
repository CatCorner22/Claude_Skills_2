# FRAMEWORK — code-sentinel-skills review

Form of section 7. A superseded line is marked `(superseded <date> → <ID>)` and stays. IDs are assigned once.

## 1. CRITERIA

See `AUDIT-LOG.md` entry E-18 (`CRITERIA`, PROPOSED) and each later `CRITERIA` and `CRITERIA-CHANGE` entry. Those entries control.

## 2. Architecture decisions

| ID | Decision | Log entry |
|---|---|---|
| D-1 | Keep the design as built; repair confirmed faults inside it | E-15 |
| D-2 | Audit the plugin in 3 WORK UNITS unless the USER directs 1 round; the ORCHESTRATOR builds and audits none | E-16 |
| D-3 | Test hooks by event JSON; a real-session check is not proven without a login | E-17 |

## 3. Naming conventions

- Plugin: `code-sentinel-skills`, in `plugins/code-sentinel-skills/`.
- Hook subcommands of `lib/sentinel.py`: `hook session-start`, `hook pre-edit`, `hook post-edit`, `hook post-bash`, `hook stop`.
- Project files the plugin reads: `.sentinel/GOAL.md` (lines `verify: <command>`), `.sentinel/config.json`.
- Atlas files: `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md`, `assets/`.
- Run IDs: entry `E-<n>`, CRITERION `C<n>`, gap `G<n>`, PREMISE `A-<n>`, decision `D-<n>`, WORK UNIT `WU-<n>`, FINDING `F-<n>`.

## 4. Contracts

| Provider | Consumer | What is promised |
|---|---|---|
| Claude Code hook runtime | `lib/sentinel.py` | 1 JSON event on standard input with `session_id`, `cwd`, `tool_name`, `tool_input`, `stop_hook_active` |
| `lib/sentinel.py` | Claude Code hook runtime | exit 0 with 1 JSON object on standard output, or no output; exit 1 on a crash |
| `hooks/hooks.json` | Claude Code hook runtime | the 5 event bindings and their timeouts |
| `lib/languages.json` | `lib/sentinel.py`, `atlas.py`, `languages.md` | 29 profiles: `exts`, `names`, `checks`, `format`, strengths, weaknesses, guardrails |
| `.sentinel/GOAL.md` | `sentinel.py` `goal()`, `atlas.py` `goal()` | the goal sentence and the `verify:` commands |
| `atlas.py` | `sentinel.py` `stop()` | `refresh <dir>` exits 0 when the atlas has no broken link, image or footnote |
| the 4 `SKILL.md` files | Claude (the model) | when to use each skill and the steps |

## 5. File ownership

| Path | BUILDER | AUDITORS |
|---|---|---|
| `plugins/code-sentinel-skills/**`, `evals/code-sentinel-skills/**`, marketplace and catalog lines for the plugin | ORCHESTRATOR (this session) | the 8 roles of the swarm, each a child session |
| `hinshitsu/code-sentinel-review/**` | ORCHESTRATOR | framework-drift auditor, final AUDITOR |

## 6. WORK UNITS

| ID | Content | Status | LENS memo | Swarm reports |
|---|---|---|---|---|
| WU-1 | Hook engine: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `tests/test_sentinel.py` (hook tests) | built before the run; pending audit | — | — |
| WU-2 | Atlas generator: `skills/project-atlas/scripts/atlas.py` and its tests | built before the run; pending audit | — | — |
| WU-3 | Words: the 4 skills and their references, `README.md`, `docs/atlas/`, `.sentinel/GOAL.md`, `evals/code-sentinel-skills/`, marketplace and catalog lines | built before the run; pending audit | — | — |

## 7. Existing implementations checked

| Looked for | Where | Result |
|---|---|---|
| an earlier hinshitsu RUN FOLDER for this plugin | `ls -d hinshitsu/*` at the repository root | not found: only `hinshitsu/code-sentinel-review` |
| a hinshitsu skill inside this repository | `git ls-files \| grep -ci hinshitsu` | 5 tracked paths, all inside `hinshitsu/code-sentinel-review` |

<!-- from the log: start -->
Rebuilt by `scripts/hinshitsu_log.py state`. Do not edit between the marks.
- Newest CRITERIA entry: E-18 (PROPOSED)
<!-- from the log: end -->
