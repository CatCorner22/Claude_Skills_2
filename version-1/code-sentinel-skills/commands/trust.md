---
description: Trust this project, so code-sentinel may run its proof commands, its formatters and its own linters. Only you can run this.
disable-model-invocation: true
---

The user ran the trust command for this project. Its result:

!`python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" trust "${CLAUDE_PROJECT_DIR}"`

Report the result above to the user in 2 lines: whether the project is now trusted, and the proof
commands it covers. Trust ends on its own when a `verify:` line in `.sentinel/GOAL.md` changes.
Do not run the trust command yourself.
