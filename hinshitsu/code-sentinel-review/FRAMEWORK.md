# FRAMEWORK — code-sentinel-skills review

Form of section 7. A superseded line is marked `(superseded <date> → <ID>)` and stays. IDs are assigned once.

## 1. CRITERIA

See `AUDIT-LOG.md` entry E-18 (`CRITERIA`, PROPOSED) and each later `CRITERIA` and `CRITERIA-CHANGE` entry. Those entries control.

## 2. Architecture decisions

| ID | Decision | Log entry |
|---|---|---|
| D-1 | Keep the design as built; repair confirmed faults inside it | E-15 |
| D-2 | Audit the plugin in 3 WORK UNITS unless the USER directs 1 round; the ORCHESTRATOR builds and audits none (superseded 2026-12-13 → D-4) | E-16 |
| D-3 | Test hooks by event JSON; a real-session check is not proven without a login | E-17 |
| D-4 | Order: WU-0 build → WU-1 code audit → WU-2 words audit → final checks | E-40 |
| D-5 | The trust record: outside every project; key is the project's absolute path, value is the SHA-256 of its `verify:` commands; only the USER writes it | E-41 |
| D-6 | The trust record's path is `~/.config/code-sentinel/trust.json`; linters that load code from the project's configuration run only in a trusted project | E-45 |

## 3. Naming conventions

- Plugin: `code-sentinel-skills`, in `plugins/code-sentinel-skills/`.
- Hook subcommands of `lib/sentinel.py`: `hook session-start`, `hook pre-edit`, `hook pre-bash`, `hook post-edit`, `hook post-bash`, `hook bash-failed`, `hook stop`. Other subcommands: `trust`, `untrust`, `status`, `langs`.
- User commands: `/code-sentinel-skills:trust`, `/code-sentinel-skills:untrust` (`commands/trust.md`, `commands/untrust.md`).
- Files outside the project: the trust record `~/.config/code-sentinel/trust.json`; session state `<CLAUDE_PLUGIN_DATA or ~/.cache/code-sentinel>/<project hash>/<session>.json`; the governing-folder note `<same folder>/sessions/<session>.json`; and, beside the trust record so that a deleted cache does not lose them, `~/.config/code-sentinel/sessions/<project hash>-<session>` (empty: the session changed something) and `…-<session>.base` (the hash of the proof commands trusted when the session began).
- Project files the plugin reads: `.sentinel/GOAL.md` (lines `verify: <command>`), `.sentinel/config.json`.
- Atlas files: `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md`, `assets/`.
- Run IDs: entry `E-<n>`, CRITERION `C<n>`, gap `G<n>`, PREMISE `A-<n>`, decision `D-<n>`, WORK UNIT `WU-<n>`, FINDING `F-<n>`.

## 4. Contracts

| Provider | Consumer | What is promised |
|---|---|---|
| Claude Code hook runtime | `lib/sentinel.py` | 1 JSON event on standard input with `session_id`, `cwd`, `tool_name`, `tool_input`, `tool_response`, `stop_hook_active`, `last_assistant_message` |
| Claude Code hook runtime | `lib/sentinel.py` | in `tool_input`: `file_path`, `content`, `new_string`, `edits`, `notebook_path`, `new_source`, `cell_type`, `command`, `run_in_background`; in `tool_response`: `stdout`, `stderr`, `interrupted`, `backgroundTaskId` |
| the USER's environment | `lib/sentinel.py` | `CLAUDE_PROJECT_DIR` (the governing folder when the session's record is lost), `CLAUDE_PLUGIN_DATA` (where session state is kept), `SENTINEL_OFF` (set to 1, every hook returns at once) |
| `lib/sentinel.py` | Claude Code hook runtime | exit 0 with 1 JSON object on standard output, or no output; exit 1 on a crash |
| `hooks/hooks.json` | Claude Code hook runtime | 7 bindings on 5 events (SessionStart, PreToolUse ×2, PostToolUse ×2, PostToolUseFailure, Stop) and their timeouts |
| `sentinel.py trust` (run by the USER) | `sentinel.py` `trusted()` | the trust record holds the project's path and the hash of its `verify:` commands |
| `git` | `atlas.py` `project_files()` | the list of project files; not run when the stop hook refreshes an untrusted project |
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
| WU-0 | Build (D-4, E-40): the repairs for F-1 to F-8 and the CRITERIA of E-47; no swarm of its own | built (E-44, E-48) | — | — |
| WU-1 | Code: `lib/`, `hooks/`, `.claude-plugin/`, `commands/`, `skills/project-atlas/scripts/atlas.py`, `tests/` | in audit | — | — |
| WU-2 | Words: the 4 skills and their references, `README.md`, `docs/`, `.sentinel/GOAL.md`, `evals/code-sentinel-skills/`, marketplace and catalog lines | pending audit | — | — |

## 7. Existing implementations checked

| Looked for | Where | Result |
|---|---|---|
| an earlier hinshitsu RUN FOLDER for this plugin | `ls -d hinshitsu/*` at the repository root | not found: only `hinshitsu/code-sentinel-review` |
| a hinshitsu skill inside this repository | `git ls-files \| grep -ci hinshitsu` | 5 tracked paths, all inside `hinshitsu/code-sentinel-review` |

<!-- from the log: start -->
Rebuilt by `scripts/hinshitsu_log.py state`. Do not edit between the marks.
- Newest CRITERIA entry: E-47 (FROZEN)
<!-- from the log: end -->
