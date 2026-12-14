96d165d3e0864ed8a9525ff325520e1c https://app.devin.ai/sessions/96d165d3e0864ed8a9525ff325520e1c

identifier: devin-96d165d3e0864ed8a9525ff325520e1c

Commit read: `0287edda0d52fc57099da9d64fd2896d49aa7d97`, the tip of `devin/1797007985-first-pass-plugin`. Paths are under `plugins/code-sentinel-skills/`. Every check ran unless marked "read, not run".

## What breaks

1. **USER, install before merge.** <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/README.md" lines="26-27" live="true"/> installs from the default branch. `git show origin/main:.claude-plugin/marketplace.json | grep -c sentinel` prints 0 (also on `origin/HEAD`); 2 on the tip. C10 names no branch, so the USER cannot try it before merging (E-10).
2. **Claude, under C11.** A proof counts only on exact command text (<ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/lib/sentinel.py" lines="340-340" live="true"/>). Reproduce: `verify: X` in GOAL.md, feed `post-bash` the command `cd <dir> && X`, run `sentinel.py status`: `verified []`. Under C11 `stop` will not run a new X itself, so Claude draws `max_blocks` blocks and `NOT DONE` on a proof that passes.
3. **USER, under C11 (read, not run).** "A pass there approves it" shows the USER no list of approved commands and no way to revoke. With a Bash allow rule Claude Code asks nothing, so approval happens without the USER.
4. **USER, silent unproven stop.** <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/hooks/hooks.json" lines="15-15" live="true"/> allows 600 s; `verify_timeout` is 300 (<ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/lib/sentinel.py" lines="22-22" live="true"/>). 2 hung commands use all 600. Scaled run: `verify_timeout` 3, 2 `sleep` lines, `timeout 5 … hook stop`: exit 124, no output, no `NOT DONE`. C4 and C5 do not cover it.
5. **USER without `python3` (A-5, G3).** `env PATH=/nonexistent sh -c 'python3 x hook stop'` exits 127; nothing tells the USER that no check ran. G3 promises a README line; <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/README.md" lines="30-30" live="true"/> lacks it.
6. **USER, off switch (read, not run).** <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/README.md" lines="38-38" live="true"/> does not say where to set `SENTINEL_OFF=1`. The hook reads its own environment (<ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/lib/sentinel.py" lines="410-410" live="true"/>).
7. **USER in Claude.ai.** <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/README.md" lines="42-42" live="true"/> says to upload each skill folder. <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/skills/end-in-mind/SKILL.md" lines="29-29" live="true"/> copies from `${CLAUDE_PLUGIN_ROOT}`; with it unset, `ls` finds no file. <ref_snippet file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/skills/real-time-code-audit/SKILL.md" lines="53-53" live="true"/> and `skills/language-guardrails/SKILL.md:73-74` call <ref_file file="/home/ubuntu/repos/Claude-Skills-2/plugins/code-sentinel-skills/lib/sentinel.py" live="true"/>, which no upload holds.

## What to cut

- G11's "5 minutes": nothing in E-18 makes the steps exist.
- C10's "performs each step" for the 3 live steps: A-7 makes them UNVERIFIED before the audit starts.

## What to add

- A CRITERION for G9; C2 covers only "names the fault". Every deny, block and give-up message starts `[code-sentinel]`, names the file and the fault, and states the next action.
- C11: the block quotes the exact command and says to run it alone, unchanged; `sentinel.py status` lists approved commands; 1 documented step revokes them.
- C4: `stop` ends before its own timeout and says `NOT DONE` when proof ran out of time.
- C10: README states the `python3` and Windows limit (G3), where to set `SENTINEL_OFF`, and the branch to install from before merge.
- C10: each `SKILL.md` step works, or says "Claude Code only", when its folder is uploaded alone.

## The 1 change this lens insists on

Split C10.

- **C10a, proven without a login.** In an empty HOME: `claude plugin marketplace add <clone at the tip>`, `claude plugin install code-sentinel-skills@treasury-analyst-skills`, then feed the installed copy's hooks the 3 events. I ran this; it works.
- **C10b, the USER's live check.** 1 file in the plugin lists each step, the text to type, and what the USER must see. The PR reports C10b as UNVERIFIED and links the file.

## Checked and found sound

- A-6 holds: the branch checks out.
- Install from a clone of the tip in an empty HOME succeeds (Claude Code 2.1.346).
- C1: a Write of `x = 1   \n` returns `updatedInput` `x = 1\n`, `file_path` kept.
- C3: `def f(:` draws `[code-sentinel] … a.py:1: invalid syntax`.
- C4: a failing `verify:` blocks 3 times, then `systemMessage` says `NOT DONE`.
- `SENTINEL_OFF=1` exits 0 on broken JSON.
- `atlas.py init` works from the `project-atlas` folder alone.

ATTACHMENT:{"url":"https://app.devin.ai/attachments/825784ae-3e01-4b9e-8362-e6832f12c1b1/lens-recipient-experience-plan.md","fileSize":3876}
