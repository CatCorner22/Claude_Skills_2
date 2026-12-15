---
description: Stop trusting this project. code-sentinel then runs none of its commands. Only you can run this.
disable-model-invocation: true
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" untrust)
---

The user ran the untrust command for this project. Its result:

!`python3 "${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py" untrust`

Report the result above to the user in 1 line.
