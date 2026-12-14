# CONNECTIONS — code-sentinel-skills review

An edge `A -->|label| B` means B depends on A. The label states what B takes from A.

## Graph

```mermaid
graph LR
  CC["Claude Code hook runtime"] -->|event JSON on standard input| SEN["lib/sentinel.py"]
  HK["hooks/hooks.json"] -->|which command runs on which event| CC
  SEN -->|decision JSON and exit code| CC
  LANG["lib/languages.json"] -->|profiles, checks, formatters| SEN
  LANG -->|file suffix to language name| ATL["skills/project-atlas/scripts/atlas.py"]
  LANG -->|strengths, weaknesses, guardrails| LMD["skills/language-guardrails/references/languages.md"]
  GOAL[".sentinel/GOAL.md"] -->|goal sentence and verify commands| SEN
  GOAL -->|goal sentence and verify commands| ATL
  CFG[".sentinel/config.json"] -->|autoformat, fix_chars, max_blocks, verify_timeout| SEN
  TR["~/.config/code-sentinel/trust.json"] -->|which projects may have their commands run| SEN
  CMD["commands/trust.md and untrust.md"] -->|the USER's trust and untrust| TR
  ST["session state file"] -->|edits, files, proof passed, block count| SEN
  GIT["git"] -->|list of project files| ATL
  ATL -->|exit code of refresh| SEN
  TOOLS["external linters and formatters"] -->|exit code and findings text| SEN
  SEN -->|behavior the tests assert| TST["tests/test_sentinel.py"]
  ATL -->|behavior the tests assert| TST
  SEN -->|behavior the words describe| SK["4 SKILL.md files, README.md, docs/atlas/REFERENCE.md"]
  ATL -->|generated blocks| ADOC["docs/atlas/MINDMAP.md and INDEX.md"]
  PJ[".claude-plugin/plugin.json"] -->|plugin name| MK[".claude-plugin/marketplace.json and docs/SKILLS.md"]
```

## Edge list

| From | To | Label | Broken when |
|---|---|---|---|
| Claude Code hook runtime | lib/sentinel.py | event JSON on standard input | a field the code reads is absent or renamed in the published hook reference |
| hooks/hooks.json | Claude Code hook runtime | which command runs on which event | `claude plugin validate` fails, or a matcher names a tool that does not exist |
| lib/sentinel.py | Claude Code hook runtime | decision JSON and exit code | the output is not 1 JSON object in the form the hook reference gives for that event |
| lib/languages.json | lib/sentinel.py | profiles, checks, formatters | a profile lacks a key the code reads |
| lib/languages.json | skills/project-atlas/scripts/atlas.py | file suffix to language name | `lang_of` returns no name for a suffix a profile lists |
| lib/languages.json | skills/language-guardrails/references/languages.md | strengths, weaknesses, guardrails | `sentinel.py langs` output differs from the file |
| .sentinel/GOAL.md | lib/sentinel.py | goal sentence and verify commands | the 2 `goal()` functions read different commands from 1 file |
| .sentinel/GOAL.md | skills/project-atlas/scripts/atlas.py | goal sentence and verify commands | same as the row above |
| .sentinel/config.json | lib/sentinel.py | autoformat, fix_chars, max_blocks, verify_timeout | an invalid file crashes the hook |
| ~/.config/code-sentinel/trust.json | lib/sentinel.py | which projects may have their commands run | a write reaches it with no prompt to the USER, or a changed `verify:` line keeps trust |
| commands/trust.md and untrust.md | ~/.config/code-sentinel/trust.json | the USER's trust and untrust | Claude can start either command |
| session state file | lib/sentinel.py | edits, files, proof passed, block count | 2 hooks at 1 time lose a count |
| git | skills/project-atlas/scripts/atlas.py | list of project files | git is absent and the script crashes, or git runs a program the project names |
| skills/project-atlas/scripts/atlas.py | lib/sentinel.py | exit code of refresh | refresh exits non-zero on a sound atlas, or 0 on a broken one |
| external linters and formatters | lib/sentinel.py | exit code and findings text | a tool's output form changes so that no line holds a place |
| lib/sentinel.py | tests/test_sentinel.py | behavior the tests assert | a test fails |
| skills/end-in-mind/assets/GOAL.template.md | tests/test_sentinel.py | a template with no proof command that the tests read | the template gains a `verify:` line with a command |
| CLAUDE_PROJECT_DIR, CLAUDE_PLUGIN_DATA, SENTINEL_OFF | lib/sentinel.py | the governing folder, the state folder, the switch | a variable is renamed by Claude Code |
| skills/project-atlas/scripts/atlas.py | tests/test_sentinel.py | behavior the tests assert | a test fails |
| lib/sentinel.py | 4 SKILL.md files, README.md, docs/atlas/REFERENCE.md | behavior the words describe | a sentence states behavior the code does not have |
| skills/project-atlas/scripts/atlas.py | docs/atlas/MINDMAP.md and INDEX.md | generated blocks | `atlas.py check` exits 1 |
| .claude-plugin/plugin.json | .claude-plugin/marketplace.json and docs/SKILLS.md | plugin name | `bash scripts/validate.sh` fails |

## Nodes outside the DELIVERABLE

| Node | Kind | Version or date checked |
|---|---|---|
| Claude Code hook reference (code.claude.com/docs/en/hooks) | document | read 2026-12-11 and 2026-12-13 |
| Python | runtime | 3.8 or later; 3.11 for the TOML check |
| PyYAML | library (optional) | not pinned: the YAML check is skipped without it |
| ruff, node, eslint, shellcheck, gofmt and the other tools in `languages.json` | external tools (optional) | not pinned: a tool that is absent is skipped |
