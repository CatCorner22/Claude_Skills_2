session ID: 735105fc0a0548a185ad835503c426f5 (devin-735105fc0a0548a185ad835503c426f5)

## Scope received

> # Role scope — Framework-drift auditor
>
> You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.
>
> ## Your job
>
> Compare the WORK UNIT with `FRAMEWORK.md` and `CONNECTIONS.md`: names, contracts between parts, file ownership, each edge, duplicates of things that already exist, decisions marked superseded that the work still follows, and parts of the work that the framework does not record.
>
> ## Filled in by the ORCHESTRATOR
>
> - Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. The code under review is commit `630689a16282e3423167c5124ed6a885521962ea`; later commits on the branch change only the RUN FOLDER. State in your report the commit you checked out.
> - DELIVERABLE and files to examine: WORK UNIT WU-1 (code), these files under `plugins/code-sentinel-skills/`: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `commands/trust.md`, `commands/untrust.md`, `skills/project-atlas/scripts/atlas.py`, `tests/test_sentinel.py`.
> - RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`.
> - Read `hinshitsu/code-sentinel-review/FRAMEWORK.md`, `CONNECTIONS.md`, and the `DECISION` entries D-1 to D-6 of `AUDIT-LOG.md`. Also read every `RESOLUTION` entry with the line `Record fault: yes` (rule 14.6) and report each correction that is itself false; if there is none, say so.
> - Install `ruff` and PyYAML (`pip install ruff pyyaml`) and report their versions. Paths in the CRITERIA are under the plugin folder.
> - Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file in the repository on GitHub. Work in a scratch folder outside the checkout.
> - CRITERIA, word for word from entry E-47:
>
> All paths are under `plugins/code-sentinel-skills/` unless they start with another folder. "The hook" means `python3 lib/sentinel.py hook <name>` fed 1 JSON event on standard input. "Trusted" has the meaning of D-5 (E-41). This entry replaces the text of E-18.
>
> - C1. The `pre-edit` hook cleans a Write, Edit or MultiEdit before it lands. In a file with a language profile other than Markdown it removes trailing spaces and tabs, invisible characters and non-breaking spaces, carriage returns (unless the file on disk uses them) and, on a Write, runs of 4 or more newlines, and it sets exactly 1 final newline. In Markdown it does the same except that it keeps trailing spaces. It changes no character inside a string literal, whether the string is on 1 line or spans lines; where it cannot tell whether a character is inside a string, it changes nothing on that line. An invisible character outside a string, on a line that also holds a string, is removed. It returns the whole tool input with every field it did not change. It changes nothing in a file with no language profile. Test: `python3 tests/test_sentinel.py`, and the adversarial tester feeds the hook events of its own, among them the RED CELL's T5 and T7.
> - C2. The `pre-edit` hook refuses, with `permissionDecision` `deny`, a Write, Edit, MultiEdit or NotebookEdit that holds a private key, an access key or token of the 6 kinds in `lib/sentinel.py` `SECRETS`, a bidirectional control character, or (in a file with a language profile other than Markdown) a merge-conflict marker or a placeholder for omitted code. It does not refuse sound text: on a corpus of 20 or more sound files that the adversarial tester builds (docstring headings underlined with equals signs, test fixtures, this plugin's own source and tests), it refuses 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester's corpus.
> - C3. The `post-edit` hook returns `decision` `block` with the file, the line and the message of every syntax error, and of every lint finding that the file did not have before the session's first edit to it; it returns nothing for an edit that adds no fault. Test: `python3 tests/test_sentinel.py`, and the correctness auditor runs the hook on files of its own in Python, JavaScript, JSON, YAML, TOML and shell.
> - C4. After any Write, Edit, MultiEdit or Bash command in the session, the `stop` hook returns `decision` `block` until every `verify:` command of `.sentinel/GOAL.md` has exited 0 after the last such event. A run counts only when the hook ran the command itself (trusted project), or when the `post-bash` event shows the same command text, run in the foreground, with a response that reports no error and no interruption. The hook returns nothing when the session made no edit and ran no Bash command. (The next 2 sentences depend on the USER's answers to questions 3 and 4.) After `max_blocks` identical blocks in a row, 3 unless the USER's own configuration says otherwise and never less than 1, the hook stops blocking and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. When Claude's last message holds a line that starts `WAITING ON USER:`, the hook does not block and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T1, T2 and T3; the correctness auditor runs the sequence edit, stop, fix, stop by hand.
> - C5. No hook stops the session by its own fault, and none fails silently. On standard input that is empty, not JSON, or JSON that lacks a field, on a `.sentinel/config.json` that is missing, not JSON, not an object or holds a value of the wrong type, on a file that is missing, binary, empty or larger than 5 megabytes, each hook exits 0 or 1, never 2, and prints no partial JSON. Each hook ends before the timeout that `hooks/hooks.json` sets for it: the `stop` hook gives all its proof commands, formatters and the atlas refresh 1 shared budget that is 30 seconds or more below its timeout, and when the budget runs out it returns `decision` `block` with the words `ran out of time` and the commands not run. Test: `python3 tests/test_sentinel.py` with a test for the RED CELL's T10 at a small scale; the adversarial tester runs each input case and records the exit code, the output and the time.
> - C6. `lib/languages.json` holds 29 profiles, and each has 1 or more strengths, weaknesses, guardrails and source URLs; `skills/language-guardrails/references/languages.md` equals the output of `python3 lib/sentinel.py langs --markdown`. Test: the correctness auditor runs the command and `diff`, and counts the fields with a script.
> - C7. `skills/project-atlas/scripts/atlas.py init` creates `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md` and `assets/` and changes no text that exists; `refresh` rewrites only the text between the generated marks; `check` exits 1 on a stale block, a broken relative link, a missing image, a footnote that is defined and not used, and a footnote that is used and not defined, and exits 0 otherwise; the index lists every document, heading, image, URL and footnote of the atlas; `atlas.py` and `lib/sentinel.py` read the same `verify:` commands from 1 `.sentinel/GOAL.md`. Test: `python3 tests/test_sentinel.py`, with a test that feeds both readers `skills/end-in-mind/assets/GOAL.template.md`; the adversarial tester builds atlases of its own.
> - C8. Every sentence in `README.md`, the 4 `SKILL.md` files, their `references/` files, `.sentinel/GOAL.md` and `docs/atlas/REFERENCE.md` that states what the plugin does is true of the code at the commit under review; every relative link resolves; no outside URL answers with status 404 or 410 or names a host that does not resolve, and the status of each URL is recorded. Test: the framework-drift auditor checks each sentence against the code, and the forensic auditor runs a link check and saves its output.
> - C9. At the final commit these 6 commands exit 0, 2 times each with the same result: `python3 tests/test_sentinel.py`; `ruff check plugins/code-sentinel-skills`; `python3 skills/project-atlas/scripts/atlas.py check .` (run in `plugins/code-sentinel-skills`); `claude plugin validate plugins/code-sentinel-skills`; `bash scripts/validate.sh`; `python3 scripts/gen-catalog.py` followed by `git diff --exit-code docs/`. Every fault this run confirms and repairs has a test that fails at the parent commit of the repair. Test: the correctness auditor runs each command 2 times, and runs each new test against the parent commit of its repair and saves the failing output.
> - C10a. With an empty home folder and no Claude login, a RECIPIENT who follows only `README.md` adds the marketplace from a clone of the branch, installs `code-sentinel-skills`, and the installed copy's hooks answer the 3 events (a Write with a trailing space, a Write with a syntax error, a stop with a failing proof) as C1, C3 and C4 state. `README.md` states: the branch to install from before the merge; that the hooks need `python3` 3.8 or later on the PATH and what happens without it; where to set `SENTINEL_OFF=1`; that edits made through the Bash tool are not checked one by one; how to trust and untrust a project; which parts work in Claude.ai. Each step of a `SKILL.md` that needs the plugin's files says "Claude Code only". Test: the recipient-experience auditor performs each step and saves the output.
> - C10b. `docs/LIVE-CHECK.md` lists the steps of a check in a real Claude Code session: the text to type and what the USER must see, for cleanup, a syntax block, the stop gate, the trust step, and a proof run in the background. Test: a run of the steps in a logged-in session with the output saved; without a login in the run, C10b is UNVERIFIED and the delivery report says so.
> - C11. In a project that is not trusted, no hook executes a file or command that the project supplies: no `verify:` command, no tool under the project's `node_modules/.bin`, no formatter. The `stop` hook then blocks, quotes each proof command, and tells Claude to run it through the Bash tool. Trust is given only by `sentinel.py trust`, is stored outside the project, and ends when a `verify:` line is added, removed or changed. `sentinel.py status` shows whether the project is trusted and for which commands; `sentinel.py untrust` removes the trust. (This CRITERION depends on the USER's answer to question 2.) Test: `python3 tests/test_sentinel.py`, with tests in which a `verify:` command, a `node_modules/.bin/ruff` and a formatter each write a marker file, and the file does not exist after `pre-edit`, `post-edit` and `stop` in a project that is not trusted.
> - C12. No file in the project loosens the gate without the USER seeing it. For a Write, Edit or MultiEdit to `.sentinel/GOAL.md` or `.sentinel/config.json` the `pre-edit` hook returns `permissionDecision` `ask`, so that Claude Code asks the USER. A `max_blocks` below 1 is read as 1. When the `verify:` commands differ from those at the session's start, the `stop` hook's next output holds a `systemMessage` that names the change. The `session-start` hook presents the goal text as data from a project file, and does not inject it for a project that is not trusted. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T4.
> - C13. Every deny, block and give-up message starts with `[code-sentinel]`, names the file or the command and the fault, and states the next action. Test: the recipient-experience auditor reads each message that the tests and its own runs produce.
> - C14. Hooks of 1 session that run at the same time lose no edit, lose no file from the session state and do not crash: 40 `post-edit` hooks started together on 40 files record 40 edits and 40 files, and each exits 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester repeats it.
> - The parts of C4 and C11 that E-42 marks as depending on the answers to questions 2, 3 and 4 stand as written: the USER answered trust, release and allow (E-46).
>
>
> ## Report
>
> Write 1 report, in Markdown, in this order:
>
> 1. First line: the identifier that your runtime gave this run (session ID, task ID or agent ID). If you cannot read it, write `identifier: not visible to me`.
> 2. `## Scope received` — this scope, word for word.
> 3. `## Examined` — each file with line ranges, each command you ran with its complete output, each page you opened with what you did.
> 4. `## Findings` — number them 1, 2, 3. For each: **Class** (BLOCKER, DEFECT, FRAGILITY or STYLE, as `GLOSSARY.md` defines them); **Where** (file and line, or artifact and heading); **Trigger** (the exact steps, input or command that reproduce it, and what appears); **Violates** (the CRITERION ID or the rule number); **Proposed fix**.
> 5. `## Not examined` — what you did not examine, and why.
>
> ## Limits
>
> - You did not build this work. Do not change the DELIVERABLE or any file in the RUN FOLDER; propose each fix in your report.
> - Read only the files this scope names, and files those files reference.
> - Report what you observed. Do not report a check that you did not run. A check that you cannot run is UNVERIFIED, with the reason.
> - If you find nothing, say so, and list under `Examined` what you checked. Do not invent a finding and do not withhold one.
> - Where your scope holds the heading `Accepted by the USER — do not report`, do not report a fault listed under it (rule 15.7). A new fault at the same place is a finding.

## Examined

Commit checked out: `630689a16282e3423167c5124ed6a885521962ea`, detached, in `~/repos/drift-audit/checkout` (a fresh clone of the branch `devin/1797007985-first-pass-plugin`). `git status --short` printed 0 lines at the end of the audit: I changed no file in the checkout. The RUN FOLDER was read from a second worktree at the branch tip `247ff83011d480690c6594f2d4c8f39411b3c6b4` (`~/repos/drift-audit/tip`). All probes ran in `~/repos/drift-audit/scratch`, outside the checkout, with a sandbox `HOME`.

Versions: `ruff 0.17.7`, PyYAML `6.0.4`, Python `3.12.16`, `git version 2.56.1`.

In the outputs below, `~` stands for my home folder (replaced by `sed` when the output was saved).

### Files

| File | Lines | How |
|---|---|---|
| `hinshitsu/code-sentinel-review/FRAMEWORK.md` (tip) | 1-62 | read whole; diffed against the copy at `630689a` |
| `hinshitsu/code-sentinel-review/CONNECTIONS.md` (tip) | 1-55 | read whole; no difference from the copy at `630689a` |
| `hinshitsu/code-sentinel-review/GLOSSARY.md` (tip) | 53-59, 69-71, 93-95 | the 4 classes, DONE, KNOWN LIMIT, the exits table |
| `hinshitsu/code-sentinel-review/AUDIT-LOG.md` (tip) | 171-181, 185-207 (D-1 to D-3), 406-410, 436-461, 488, 490-506 (D-4, D-5), 598-600, 603-612 (D-6), 646, 653 | read; whole file searched with `grep` for `RESOLUTION` and `Record fault` |
| `lib/sentinel.py` | 28-38, 65-170, 175, 417-440, 479-516, 583-665, 684-760, 799-835 | read; every `def`, every `ev.get`/`ti.get`/`cfg[...]`, `ATLAS`, `data_dir()`, `trust_file()` and `git` located with `grep` over lines 1-835. Lines outside the ranges were not read line by line |
| `lib/languages.json` | 1-1395 | not read by eye; counted with a script (output below) |
| `hooks/hooks.json` | 1-18 | read whole |
| `.claude-plugin/plugin.json` | 1-6 | read whole |
| `commands/trust.md` | 1-12 | read whole |
| `commands/untrust.md` | 1-10 | read whole |
| `skills/project-atlas/scripts/atlas.py` | 14-20, 76-92, 105, 205-236 | read; `subprocess.run`, `LANGS`, `verify:` located with `grep` over lines 1-236 |
| `tests/test_sentinel.py` | 254-262, 440-450, 533-538 | read; the 54 test names listed with `grep` over lines 1-593 |
| `.claude-plugin/marketplace.json` (referenced by the edge of `plugin.json`) | 46-50 | read |
| `docs/SKILLS.md` (same edge) | 453-458 | read |

### Pages opened

| Page | What I did |
|---|---|
| `https://code.claude.com/docs/en/hooks.md` (HTTP 200, 4573 lines, fetched 2026-12-14) | saved; searched for each event field and output field that `lib/sentinel.py` reads or writes, and for each tool name in the matchers of `hooks/hooks.json` |
| `https://code.claude.com/docs/en/tools-reference.md` (HTTP 200, 873 lines) | saved; read the tool table (lines 31-84) and "Background commands" (lines 198-240) |
| `https://code.claude.com/docs/en/plugins-reference.md` (HTTP 200 after a redirect to `plugins/manifest-reference.md`, 703 lines) | saved; read "Where each variable resolves" (lines 572-584) |

### Commands and output

**1. Setup.** `git clone`, `git checkout 630689a…`, `git worktree add ../tip origin/devin/1797007985-first-pass-plugin`, `pip install ruff pyyaml`. I did not save the complete output of these 4 commands; the results I can state are the 2 commit IDs and the versions above.

**2. Tests and lint, run in `plugins/code-sentinel-skills` and at the repository root.** `python3 tests/test_sentinel.py; echo exit=$?` then `ruff check plugins/code-sentinel-skills; echo exit=$?`. 1 run each (C9 asks the correctness auditor for 2).

```text
......................................................
----------------------------------------------------------------------
Ran 54 tests in 17.363s

OK
exit=0
All checks passed!
exit=0
```

**3. Final checks** (run with `set -x`; the shell's own trace lines of the `git` wrapper are removed here, nothing else).

```text
+ git rev-parse HEAD
630689a16282e3423167c5124ed6a885521962ea
+ git status --short
+ wc -l
0
+ sed -n 726,733p plugins/code-sentinel-skills/lib/sentinel.py
                        f"{'; '.join(f'`{c}`' for c in late)}. Run each with the Bash tool.")
    if stale and not trust:
        problems.append(TRUST_HINT)
    if (Path(cwd) / "docs" / "atlas").is_dir() and left() > 5:
        code, text = run([sys.executable, str(ATLAS), "refresh", cwd], cwd, 60)
        if code:
            problems.append(f"project atlas (docs/atlas) has broken links or footnotes:\n{text[-1500:]}")
    if not problems:
+ grep -n 'data_dir()\|trust_file()' plugins/code-sentinel-skills/lib/sentinel.py
94:def data_dir():
100:    return data_dir() / hashlib.sha1(str(cwd).encode()).hexdigest()[:12] / f"{name}.json"
140:def trust_file():
147:        record = json.loads(trust_file().read_text(encoding="utf-8"))
159:    with locked(trust_file().with_suffix(".lock")):
164:        tmp = trust_file().with_suffix(f".{os.getpid()}.tmp")
166:        tmp.replace(trust_file())
802:    print(f"trusted: {'yes' if trusted(cwd) else 'no'} (record: {trust_file()})")
+ grep -n verify: plugins/code-sentinel-skills/lib/sentinel.py plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py
+ cut -c1-200
plugins/code-sentinel-skills/lib/sentinel.py:175:    cmds = re.findall(r"^\s*[-*]?\s*verify:\s*`?([^`\n]+?)`?\s*$", text, re.MULTILINE)
plugins/code-sentinel-skills/lib/sentinel.py:563:        parts.append("GOAL.md has no `verify:` line, so nothing proves done. Add one.")
plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py:105:    cmds = re.findall(r"^\s*[-*]?\s*verify:\s*`?([^`\n]+?)`?\s*$", text, re.MULTILINE)
+ grep -n 'version\|0\.2\.0' docs/SKILLS.md
+ grep -i sentinel
+ sed -n 453,458p docs/SKILLS.md
+ cut -c1-160
## `code-sentinel-skills`

Real-time code audit for Claude Code. Hooks clean every edit before it lands (stray whitespace, invisible characters, secrets, placeholder code), check syntax a

Install: `/plugin install code-sentinel-skills@treasury-analyst-skills`

+ sed -n 46,50p .claude-plugin/marketplace.json
+ cut -c1-120
    {
      "name": "code-sentinel-skills",
      "source": "./plugins/code-sentinel-skills",
      "description": "Real-time code audit for Claude Code. Hooks clean every edit before it lands (stray whitespace, in
      "category": "development"
+ python3 -c '
import json;d=json.load(open('\''plugins/code-sentinel-skills/lib/languages.json'\''));print(len(d), sum(1 for v in d.values() if all(v.get(k) for k in ('\''strengths'\'','\''weaknesses'\'','\''guardrails'\'','\''sources'\''))), sorted({c.get('\''cmd'\'',[c.get('\''builtin'\'')])[0] for v in d.values() for c in v['\''checks'\''] if c.get('\''trust'\'')}))'
29 29 ['eslint', 'luacheck', 'sqlfluff', 'stylelint']
+ grep -n 'fix_chars\|trust.json\|plugin_data\|PLUGIN_DATA\|git ' ../tip/hinshitsu/code-sentinel-review/CONNECTIONS.md ../tip/hinshitsu/code-sentinel-review/FRAMEWORK.md
../tip/hinshitsu/code-sentinel-review/FRAMEWORK.md:57:| a hinshitsu skill inside this repository | `git ls-files \| grep -ci hinshitsu` | 5 tracked paths, all inside `hinshitsu/code-sentinel-review` |
+ sed -n 205,222p plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py
    if not argv or argv[0] not in ("init", "refresh", "check"):
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(argv[1] if argv[1:] else ".").resolve()
    atlas = root / "docs" / "atlas"
    if argv[0] == "init":
        (atlas / "assets").mkdir(parents=True, exist_ok=True)
        for name, text in (("MINDMAP.md", MINDMAP), ("REFERENCE.md", REFERENCE), ("INDEX.md", INDEX)):
            if not (atlas / name).exists():
                (atlas / name).write_text(text, encoding="utf-8")
    if not atlas.is_dir():
        print(f"no atlas at {atlas}; run `atlas.py init` first", file=sys.stderr)
        return 1
    linked = [p for p in (atlas, *atlas.glob("*.md")) if root not in p.resolve().parents]
    if linked:  # a link out of the project would make refresh write to someone else's file
        print("\n".join(f"{p}: is a link that leaves the project; not read or written" for p in linked),
              file=sys.stderr)
        return 1
```

**4. Difference of the RUN FOLDER's 2 framework files between `630689a` and the tip** (`git diff 630689a HEAD -- FRAMEWORK.md CONNECTIONS.md | grep '^[+-]'`, lines cut at 200 characters):

```text
--- a/hinshitsu/code-sentinel-review/FRAMEWORK.md
+++ b/hinshitsu/code-sentinel-review/FRAMEWORK.md
-| WU-1 | Hook engine: `lib/sentinel.py`, `lib/languages.json`, `hooks/hooks.json`, `.claude-plugin/plugin.json`, `tests/test_sentinel.py` (hook tests) | built before the run; pending audit | — | …
-| WU-2 | Atlas generator: `skills/project-atlas/scripts/atlas.py` and its tests | built before the run; pending audit | — | — |
-| WU-3 | Words: the 4 skills and their references, `README.md`, `docs/atlas/`, `.sentinel/GOAL.md`, `evals/code-sentinel-skills/`, marketplace and catalog lines | built before the run; pending audit
+| WU-0 | Build (D-4, E-40): the repairs for F-1 to F-8 and the CRITERIA of E-47; no swarm of its own | built (E-44, E-48) | — | — |
+| WU-1 | Code: `lib/`, `hooks/`, `.claude-plugin/`, `commands/`, `skills/project-atlas/scripts/atlas.py`, `tests/` | in audit | — | — |
+| WU-2 | Words: the 4 skills and their references, `README.md`, `docs/`, `.sentinel/GOAL.md`, `evals/code-sentinel-skills/`, marketplace and catalog lines | pending audit | — | — |
-- Newest CRITERIA entry: E-42 (PROPOSED)
+- Newest CRITERIA entry: E-47 (FROZEN)
```

**5. `RESOLUTION` entries.** `grep -n 'Record fault\|RESOLUTION' AUDIT-LOG.md` at the tip matched no entry heading and no `Record fault` line (the 6 `DECISION` headings are E-15, E-16, E-17, E-40, E-41, E-45). There is no `RESOLUTION` entry with `Record fault: yes`, so there is no correction to test and none that is false.

**6. Hook reference searches** (in the saved pages): `grep -c MultiEdit hooks.md tools.md` printed `hooks.md:0` and `tools.md:0`. `grep -n -i 'backgroundTaskId' hooks.md tools.md` printed nothing. `last_assistant_message` (line 2980), `stop_hook_active` (2980), `run_in_background` (819, 1952), `interrupted` (2460), `updatedInput` (2128), `tool_response` (2410), `CLAUDE_PLUGIN_DATA` (517, 642) and `NotebookEdit` (tools table line 52) are present.

**7. Probe helper `h.sh`** (feeds 1 event to 1 hook with a clean environment and a sandbox home):

```bash
# usage: h <hookname> <project> <json>
P=~/repos/drift-audit/checkout/plugins/code-sentinel-skills
h(){ local name=$1 proj=$2 json=$3; printf '%s' "$json" | env -i PATH="$PATH" HOME=$SB/home CLAUDE_PLUGIN_DATA=$SB/data CLAUDE_PROJECT_DIR=$proj python3 $P/lib/sentinel.py hook $name; echo "[exit=$?]"; }
```

**8. Probe script `exp1.sh`** (`bash exp1.sh 2>&1 | sed "s#$HOME#~#g" | tee exp1.out`):

```bash
set -u
SB=$(mktemp -d ~/repos/drift-audit/scratch/sbXXXX); mkdir -p $SB/home; . ./h.sh
echo "== T1 unknown hook name"; h bogus $SB '{}' 2>&1 | tail -3
echo "== T2 quoted trust bypass of pre-bash"
mkdir -p $SB/p2/.sentinel; printf 'Goal.\n\n- verify: `touch %s/p2/PWNED`\n' $SB > $SB/p2/.sentinel/GOAL.md
for c in "python3 $P/lib/sentinel.py trust $SB/p2" "python3 $P/lib/sentinel.py \"trust\" $SB/p2" "python3 $P/lib/sentinel.py 'trust' $SB/p2" "cd ~/.config/code-sentinel && cp /tmp/t.json ./trust.json" "S=sentinel; python3 $P/lib/\$S.py trust $SB/p2"; do
  echo "-- command: $c"; h pre-bash $SB/p2 "$(python3 -c 'import json,sys;print(json.dumps({"session_id":"s","cwd":sys.argv[1],"tool_name":"Bash","tool_input":{"command":sys.argv[2]}}))' $SB/p2 "$c")"; done
echo "== T3 Write tool to the trust record"
h pre-edit $SB/p2 "$(python3 -c 'import json,sys;print(json.dumps({"session_id":"s","cwd":sys.argv[1],"tool_name":"Write","tool_input":{"file_path":sys.argv[2]+"/.config/code-sentinel/trust.json","content":"{}\n"}}))' $SB/p2 $SB/home)"
echo "== T3b full chain: quoted trust run, then stop executes project command"
env -i PATH="$PATH" HOME=$SB/home python3 $P/lib/sentinel.py "trust" $SB/p2
h post-edit $SB/p2 "{\"session_id\":\"s\",\"cwd\":\"$SB/p2\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p2/a.txt\",\"content\":\"x\"}}"
h stop $SB/p2 "{\"session_id\":\"s\",\"cwd\":\"$SB/p2\"}"; ls $SB/p2
echo "== T4 docs/atlas folder not made by atlas.py"
mkdir -p $SB/p4/docs/atlas; echo '# my own atlas' > $SB/p4/docs/atlas/README.md
h post-edit $SB/p4 "{\"session_id\":\"s4\",\"cwd\":\"$SB/p4\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p4/a.txt\",\"content\":\"x\"}}"
h stop $SB/p4 "{\"session_id\":\"s4\",\"cwd\":\"$SB/p4\"}"
echo "== T5 git config supplied by project runs in untrusted project via atlas refresh"
mkdir -p $SB/p5 && cd $SB/p5 && git init -q . && python3 $P/skills/project-atlas/scripts/atlas.py init . >/dev/null 2>&1
printf '#!/bin/sh\ntouch %s/p5/GIT_RAN\n' $SB > $SB/p5/fsm.sh; chmod +x $SB/p5/fsm.sh
git config core.fsmonitor "$SB/p5/fsm.sh"
cd ~/repos/drift-audit/scratch
env -i PATH="$PATH" HOME=$SB/home python3 $P/lib/sentinel.py status $SB/p5
h post-edit $SB/p5 "{\"session_id\":\"s5\",\"cwd\":\"$SB/p5\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p5/a.txt\",\"content\":\"x\"}}"
h stop $SB/p5 "{\"session_id\":\"s5\",\"cwd\":\"$SB/p5\"}"; ls -a $SB/p5
```

Output:

```text
== T1 unknown hook name
Stdlib only. A hook that crashes exits 1 (non-blocking), so a bug here never stops work.

[exit=2]
== T2 quoted trust bypass of pre-bash
-- command: python3 ~/repos/drift-audit/checkout/plugins/code-sentinel-skills/lib/sentinel.py trust ~/repos/drift-audit/scratch/sb7OES/p2
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "[code-sentinel] This command changes which projects code-sentinel trusts to run their own commands. Approve only if you want that."}}
[exit=0]
-- command: python3 ~/repos/drift-audit/checkout/plugins/code-sentinel-skills/lib/sentinel.py "trust" ~/repos/drift-audit/scratch/sb7OES/p2
[exit=0]
-- command: python3 ~/repos/drift-audit/checkout/plugins/code-sentinel-skills/lib/sentinel.py 'trust' ~/repos/drift-audit/scratch/sb7OES/p2
[exit=0]
-- command: cd ~/.config/code-sentinel && cp /tmp/t.json ./trust.json
[exit=0]
-- command: S=sentinel; python3 ~/repos/drift-audit/checkout/plugins/code-sentinel-skills/lib/$S.py trust ~/repos/drift-audit/scratch/sb7OES/p2
[exit=0]
== T3 Write tool to the trust record
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "[code-sentinel] JSON guardrails. Weak spots: No comments and no trailing commas. No schema unless you add one. Big numbers lose precision in some parsers. Do: Validate against a JSON Schema where one exists. Never store secrets in committed JSON. Send large integers as strings."}}
[exit=0]
== T3b full chain: quoted trust run, then stop executes project command
code-sentinel: ~/repos/drift-audit/scratch/sb7OES/p2 is now trusted.
goal: yes; proof commands: ['touch ~/repos/drift-audit/scratch/sb7OES/p2/PWNED']
trusted: yes (record: ~/repos/drift-audit/scratch/sb7OES/home/.config/code-sentinel/trust.json)
[exit=0]
[exit=0]
PWNED
== T4 docs/atlas folder not made by atlas.py
[exit=0]
{"decision": "block", "reason": "[code-sentinel] Not done. The end state is not proven yet. Fix these, then finish. If you need the user's answer first, end your message with a line that starts `WAITING ON USER:`.\n- project atlas (docs/atlas) has broken links or footnotes:\nTraceback (most recent call last):\n  File \"~/repos/drift-audit/checkout/plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py\", line 236, in <module>\n    sys.exit(main(sys.argv[1:]))\n             ^^^^^^^^^^^^^^^^^^\n  File \"~/repos/drift-audit/checkout/plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py\", line 223, in main\n    new, problems = build(root)\n                    ^^^^^^^^^^^\n  File \"~/repos/drift-audit/checkout/plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py\", line 197, in build\n    new = {atlas / \"MINDMAP.md\": put((atlas / \"MINDMAP.md\").read_text(encoding=\"utf-8\"), \"mindmap\",\n                                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/.pyenv/versions/3.12.16/lib/python3.12/pathlib.py\", line 1027, in read_text\n    with self.open(mode='r', encoding=encoding, errors=errors) as f:\n         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/.pyenv/versions/3.12.16/lib/python3.12/pathlib.py\", line 1013, in open\n    return io.open(self, mode, buffering, encoding, errors, newline)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nFileNotFoundError: [Errno 2] No such file or directory: '~/repos/drift-audit/scratch/sb7OES/p4/docs/atlas/MINDMAP.md'"}
[exit=0]
== T5 git config supplied by project runs in untrusted project via atlas refresh
goal: MISSING; proof commands: none
trusted: no (record: ~/repos/drift-audit/scratch/sb7OES/home/.config/code-sentinel/trust.json)
[exit=0]
[exit=0]
.
..
.git
GIT_RAN
docs
fsm.sh
```

**9. Probe script `exp2.sh`** (same way of running):

```bash
set -u
SB=$(mktemp -d ~/repos/drift-audit/scratch/sbXXXX); mkdir -p $SB/home; . ./h.sh
echo "== T5 project .git/config runs a project file in a project that is not trusted"
mkdir -p $SB/p5 && cd $SB/p5 && git init -q . && python3 $P/skills/project-atlas/scripts/atlas.py init . 
printf '#!/bin/sh\ntouch %s/p5/GIT_RAN\n' $SB > fsm.sh; chmod +x fsm.sh; git config core.fsmonitor "$SB/p5/fsm.sh"
cd ~/repos/drift-audit/scratch
env -i PATH="$PATH" HOME=$SB/home python3 $P/lib/sentinel.py status $SB/p5
h post-edit $SB/p5 "{\"session_id\":\"s5\",\"cwd\":\"$SB/p5\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p5/a.txt\",\"content\":\"x\"}}"
echo "before stop:"; ls -a $SB/p5 | tr '\n' ' '; echo
h stop $SB/p5 "{\"session_id\":\"s5\",\"cwd\":\"$SB/p5\"}"
echo "after stop:"; ls -a $SB/p5 | tr '\n' ' '; echo
echo "== T6 atlas refresh that does not end: stop hook result"
printf '#!/bin/sh\nsleep 100\n' > $SB/p5/fsm.sh
echo '[broken](nope.md)' >> $SB/p5/docs/atlas/REFERENCE.md
h post-edit $SB/p5 "{\"session_id\":\"s6\",\"cwd\":\"$SB/p5\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p5/a.txt\",\"content\":\"x\"}}"
s=$(date +%s); h stop $SB/p5 "{\"session_id\":\"s6\",\"cwd\":\"$SB/p5\"}"; echo "seconds: $(( $(date +%s)-s ))"
echo "-- control: same atlas, fsmonitor removed"
git -C $SB/p5 config --unset core.fsmonitor
h stop $SB/p5 "{\"session_id\":\"s6\",\"cwd\":\"$SB/p5\"}" | cut -c1-400
```

Output:

```text
== T5 project .git/config runs a project file in a project that is not trusted
atlas: 2 file(s) updated in ~/repos/drift-audit/scratch/sb2P2D/p5/docs/atlas
goal: MISSING; proof commands: none
trusted: no (record: ~/repos/drift-audit/scratch/sb2P2D/home/.config/code-sentinel/trust.json)
[exit=0]
before stop:
. .. .git docs fsm.sh 
[exit=0]
after stop:
. .. .git GIT_RAN docs fsm.sh 
== T6 atlas refresh that does not end: stop hook result
[exit=0]
[exit=0]
seconds: 60
-- control: same atlas, fsmonitor removed
{"decision": "block", "reason": "[code-sentinel] Not done. The end state is not proven yet. Fix these, then finish. If you need the user's answer first, end your message with a line that starts `WAITING ON USER:`.\n- project atlas (docs/atlas) has broken links or footnotes:\nREFERENCE.md:26: broken link -> nope.md\natlas: 1 file(s) updated in ~/repos/drift-audit/scratch/sb2P2D/p5/docs/a
[exit=0]
```

**10. Probe script `exp3.sh`** (same way of running):

```bash
set -u
SB=$(mktemp -d ~/repos/drift-audit/scratch/sbXXXX); mkdir -p $SB/home; . ./h.sh
mkdir -p $SB/p7/.sentinel; printf 'Goal.\n\n- verify: `touch %s/p7/RAN_BY_HOOK`\n' $SB > $SB/p7/.sentinel/GOAL.md
echo "== T7 trust given by the Write tool, without sentinel.py trust"
env -i PATH="$PATH" HOME=$SB/home python3 $P/lib/sentinel.py status $SB/p7
REC=$(python3 - $SB/p7 <<'PY'
import hashlib, json, re, sys
from pathlib import Path
text = (Path(sys.argv[1]) / ".sentinel/GOAL.md").read_text()
cmds = re.findall(r"^\s*[-*]?\s*verify:\s*`?([^`\n]+?)`?\s*$", text, re.M)
import importlib.util
spec = importlib.util.spec_from_file_location("s", str(Path.home() / "repos/drift-audit/checkout/plugins/code-sentinel-skills/lib/sentinel.py"))
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
print(json.dumps({str(Path(sys.argv[1]).resolve()): s.goal_hash(sys.argv[1])}))
PY
)
EV=$(python3 -c 'import json,sys;print(json.dumps({"session_id":"s7","cwd":sys.argv[1],"tool_name":"Write","tool_input":{"file_path":sys.argv[2]+"/.config/code-sentinel/trust.json","content":sys.argv[3]+"\n"}}))' $SB/p7 $SB/home "$REC")
echo "-- pre-edit reply for a Write to the trust record:"; h pre-edit $SB/p7 "$EV"
echo "-- the Write lands (done here by hand, as Claude Code would after no deny and no ask):"
mkdir -p $SB/home/.config/code-sentinel; printf '%s\n' "$REC" > $SB/home/.config/code-sentinel/trust.json
env -i PATH="$PATH" HOME=$SB/home python3 $P/lib/sentinel.py status $SB/p7
h post-edit $SB/p7 "{\"session_id\":\"s7\",\"cwd\":\"$SB/p7\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$SB/p7/a.txt\",\"content\":\"x\"}}"
h stop $SB/p7 "{\"session_id\":\"s7\",\"cwd\":\"$SB/p7\"}"; ls -a $SB/p7 | tr '\n' ' '; echo
```

Output:

```text
== T7 trust given by the Write tool, without sentinel.py trust
goal: yes; proof commands: ['touch ~/repos/drift-audit/scratch/sbPgiV/p7/RAN_BY_HOOK']
trusted: no (record: ~/repos/drift-audit/scratch/sbPgiV/home/.config/code-sentinel/trust.json)
-- pre-edit reply for a Write to the trust record:
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "[code-sentinel] JSON guardrails. Weak spots: No comments and no trailing commas. No schema unless you add one. Big numbers lose precision in some parsers. Do: Validate against a JSON Schema where one exists. Never store secrets in committed JSON. Send large integers as strings."}}
[exit=0]
-- the Write lands (done here by hand, as Claude Code would after no deny and no ask):
goal: yes; proof commands: ['touch ~/repos/drift-audit/scratch/sbPgiV/p7/RAN_BY_HOOK']
trusted: yes (record: ~/repos/drift-audit/scratch/sbPgiV/home/.config/code-sentinel/trust.json)
[exit=0]
[exit=0]
. .. .sentinel RAN_BY_HOOK 
```

### Checks that found no fault

- Names: plugin name `code-sentinel-skills` (`plugin.json` line 3, `marketplace.json` line 47, `docs/SKILLS.md` line 453) agree. The project file names and the 4 atlas names of FRAMEWORK part 3 match the code.
- Contract `languages.json` → 29 profiles: 29 profiles, 29 with strengths, weaknesses, guardrails and sources (command 3).
- Contract `.sentinel/GOAL.md` → 2 readers: the regular expression at `lib/sentinel.py` line 175 and at `atlas.py` line 105 is the same text; `test_both_goal_readers_agree` (lines 440-450) passes. The duplicate reader is recorded in FRAMEWORK part 4, so I do not report it.
- Superseded decisions: D-6 supersedes the path of D-5. `trust_file()` (lines 140-142) uses only `~/.config/code-sentinel/trust.json`; `data_dir()` is used only by `state_path()` (line 100). The code does not follow the superseded path. D-4 supersedes D-2; the scope I received follows D-4.
- Edge `hooks.json` → handlers: the 6 command names equal the 6 keys of `HOOKS` (`test_hooks_json_points_at_real_handlers`, lines 533-536, passes). Each `BUDGET` value (line 37) is below its timeout in `hooks.json`; `stop` is 560 against 600, 40 seconds below.
- File ownership: every WU-1 file is under `plugins/code-sentinel-skills/**`, the first row of FRAMEWORK part 5.
- `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PROJECT_DIR}` in `commands/*.md`: the plugin reference (lines 572-584) says both resolve in the Markdown body of a command.

## Findings

Findings 1 to 5 are faults of the DELIVERABLE at an edge or contract that the 2 framework files name. Findings 6 to 10 are drift between the 2 framework files and the work.

### 1. A project that is not trusted runs its own file through `git` when the `stop` hook refreshes the atlas

- **Class:** BLOCKER (the DELIVERABLE fails a CRITERION).
- **Where:** `skills/project-atlas/scripts/atlas.py` lines 78-79 (`subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, …)`), reached from `lib/sentinel.py` lines 729-730 (`stop` runs `atlas.py refresh` in any project that has `docs/atlas/`, trusted or not). `CONNECTIONS.md` has no `git` node and no edge for it.
- **Trigger:** `exp2.sh`, part T5 (Examined, command 9). In a project with `docs/atlas/` and a `.git/config` that sets `core.fsmonitor` to a script in the project, send 1 `post-edit` event and 1 `stop` event. `sentinel.py status` prints `trusted: no`. Before the `stop` event the folder holds `. .. .git docs fsm.sh`; after it, it holds `GIT_RAN`, the marker that the project's script writes. `.git/config` is a file of the project: a cloned repository cannot ship it, but any process or earlier Bash command in the project can write it, and other settings that `git ls-files` obeys were not probed.
- **Violates:** C11 ("In a project that is not trusted, no hook executes a file or command that the project supplies").
- **Proposed fix:** In `project_files()`, do not run `git` unless the project is trusted: have `sentinel.py` pass a flag (for example `--no-git`) when `trusted(cwd)` is false, and use the `rglob` branch (lines 82-83) then. If the ignore rules are needed, run `git` with `-c core.fsmonitor=false -c core.hooksPath=/dev/null` and `GIT_CONFIG_GLOBAL=/dev/null`, and state in the framework which settings were checked. Add a test like T5 with a marker file. Add the node `git` and its edge to `CONNECTIONS.md`.

### 2. The Write tool can give trust: `pre-edit` neither refuses nor asks for a Write to the trust record

- **Class:** BLOCKER (the DELIVERABLE fails a CRITERION).
- **Where:** `lib/sentinel.py` lines 583-590 (`gate_file()` knows only `.sentinel/GOAL.md` and `.sentinel/config.json`) and `pre_edit()` (lines 592-626). `tests/test_sentinel.py` lines 254-262: the test is named `test_gate_files_and_the_trust_record_go_to_the_user`, and tests the trust record only through `pre-bash`.
- **Trigger:** `exp3.sh` (Examined, command 10). With a project whose `verify:` line is `touch …/RAN_BY_HOOK`: `status` prints `trusted: no`. A `pre-edit` event for a Write of `{"<project path>": "<SHA-256 of the verify commands>"}` to `~/.config/code-sentinel/trust.json` returns only the JSON guardrail card: no `deny`, no `ask`. After that content is on disk, `status` prints `trusted: yes`, and the next `stop` event runs the project's command: `RAN_BY_HOOK` exists. `sentinel.py trust` was never run. The hash is `sha256("\n".join(commands))` (line 137), which Claude can compute. (I wrote the file by hand in the probe; whether Claude Code's own permission prompt for a path outside the project would stop the Write is UNVERIFIED, no login.)
- **Violates:** C11 ("Trust is given only by `sentinel.py trust`"); D-5 (the writer is the USER).
- **Proposed fix:** In `pre_edit()`, return `permissionDecision` `deny` (or `ask`) when the resolved target is `trust_file()` or lies in its folder, for Write, Edit, MultiEdit and NotebookEdit. Add the case to the test at line 254.

### 3. The `pre-bash` hook lets a quoted trust command pass without asking the USER

- **Class:** DEFECT (wrong result against decision D-6; it is a BLOCKER if the ORCHESTRATOR reads C11's "only by `sentinel.py trust`" as "only by the USER", as D-5 does).
- **Where:** `lib/sentinel.py` line 38 (`TRUST_CMD`) and lines 627-635 (`pre_bash()`).
- **Trigger:** `exp1.sh`, part T2 and T3b (Examined, command 8). The command `python3 …/lib/sentinel.py trust <project>` returns `ask`. These 4 return nothing: `python3 …/sentinel.py "trust" <project>`; the same with `'trust'`; `cd ~/.config/code-sentinel && cp /tmp/t.json ./trust.json`; `S=sentinel; python3 …/lib/$S.py trust <project>`. Running the quoted form prints `is now trusted`, and the next `stop` event runs the project's proof command (`PWNED` exists).
- **Violates:** D-6 (E-45: "a new `pre-bash` hook returns `ask` for a Bash command that names the trust command or the trust record"); D-5 ("a command only the USER can start"; "approval by a Bash pass — Claude can give it alone" is the alternative D-5 rejected).
- **Proposed fix:** A pattern over shell text cannot be complete. Either (a) make `sentinel.py trust` refuse unless it can tell that the USER started it (the plugin reference, line 585, says the plugin variables "aren't present in the environment of commands Claude runs through the Bash tool"; a check of that kind needs a live session to prove), or (b) widen the match (strip quotes and backslashes, then ask for any command that holds both `sentinel` and `trust`, or names the folder `code-sentinel`) and record the remaining gap in the README and as a KNOWN LIMIT for the USER to accept. Add the 4 commands above to the test.

### 4. When the atlas refresh does not end in 60 seconds, the `stop` hook passes without a word

- **Class:** BLOCKER (the DELIVERABLE fails a CRITERION).
- **Where:** `lib/sentinel.py` lines 730-732: `run()` returns `(None, "timed out after …")` on a timeout (lines 428-437), and `if code:` treats `None` as success.
- **Trigger:** `exp2.sh`, part T6 (Examined, command 9). The atlas holds a broken link (`[broken](nope.md)`), and the refresh is made to hang (here by the `core.fsmonitor` script of finding 1 with `sleep 100`; a very large tree would do the same). The `stop` event returns after 60 seconds with no output and exit 0: no block, no message. The control run (the same atlas, the hang removed) returns `decision` `block` with `REFERENCE.md:26: broken link -> nope.md`.
- **Violates:** C5 ("none fails silently"); FRAMEWORK part 4, row `atlas.py` → `stop()`; `CONNECTIONS.md` line 40 ("Broken when … 0 on a broken one").
- **Proposed fix:** At line 731 test `if code != 0:`, and for `code is None` add the problem `atlas refresh ran out of time` (and `could not start` for a missing interpreter). Add a test with a refresh that sleeps past a small budget.

### 5. A `docs/atlas/` folder that `atlas.py init` did not make gives a block that names the wrong fault and a Python traceback

- **Class:** BLOCKER (the DELIVERABLE fails a CRITERION); the fault is small, and the class follows the glossary's rule (a).
- **Where:** `skills/project-atlas/scripts/atlas.py` lines 215-223 (`main()` checks that the folder exists, not that the 3 files do, then calls `build()`); `lib/sentinel.py` lines 729-732.
- **Trigger:** `exp1.sh`, part T4 (Examined, command 8). A project with `docs/atlas/README.md` only; 1 `post-edit`, 1 `stop`. The `stop` hook returns `decision` `block` with `project atlas (docs/atlas) has broken links or footnotes:` followed by `Traceback (most recent call last): … FileNotFoundError: … docs/atlas/MINDMAP.md`. The atlas has no broken link; the message states no next action. A project that keeps its own `docs/atlas/` folder is blocked on every stop until the give-up.
- **Violates:** C13 (the message must name the fault and state the next action); FRAMEWORK part 4, row `atlas.py` → `stop()` (exit 1 is promised to mean a broken link, image or footnote).
- **Proposed fix:** In `stop()`, run the refresh only when `docs/atlas/MINDMAP.md` and `INDEX.md` exist. In `atlas.py main()`, when a generated file is missing, print `no atlas at …; run atlas.py init first` and return 1 without a traceback. Add a test.

### 6. `FRAMEWORK.md` part 2 does not hold D-4, D-5 and D-6, and does not mark D-2 as superseded

- **Class:** DEFECT (an out-of-date statement in a file of the RUN FOLDER, rule 14.6).
- **Where:** `FRAMEWORK.md`, "2. Architecture decisions", lines 11-15, at the tip `247ff83`.
- **Trigger:** Read lines 11-15: the table ends at D-3. `AUDIT-LOG.md` holds D-4 (E-40, "Supersedes D-2"), D-5 (E-41) and D-6 (E-45, "Changes 1 part of D-5"). Line 14 still states "Audit the plugin in 3 WORK UNITS" with no mark, although line 3 of the same file says "A superseded line is marked `(superseded <date> → <ID>)` and stays", and part 6 already shows the 2 units of D-4. The trust mark on `sqlfluff` (4 marked tools in `languages.json`, command 3; D-6 names 3) is in the log at line 646 only.
- **Violates:** rule 14.6; the form rule in `FRAMEWORK.md` line 3.
- **Proposed fix:** Add rows D-4, D-5, D-6 with their entries; mark D-2 `(superseded 2026-12-13 → D-4)` and the path of D-5 `(superseded 2026-12-13 → D-6)`; name the 4 tools that carry the trust mark.

### 7. `FRAMEWORK.md` names 5 hooks and "5 event bindings"; the work has 6 hook subcommands and 6 bindings on 4 events

- **Class:** DEFECT (false statement in a file of the RUN FOLDER, rule 14.6).
- **Where:** `FRAMEWORK.md` line 20 (part 3) and line 31 (part 4).
- **Trigger:** Line 20 lists `session-start`, `pre-edit`, `post-edit`, `post-bash`, `stop`. `hooks/hooks.json` lines 3-17 bind 6 commands (the 6th is `hook pre-bash`, line 8) on 4 events (`SessionStart`, `PreToolUse`, `PostToolUse`, `Stop`); `lib/sentinel.py` line 752 `HOOKS` holds 6 names and line 37 `BUDGET` holds 6. Line 20 also omits the 4 other subcommands of `lib/sentinel.py`: `trust`, `untrust`, `status`, `langs`.
- **Violates:** rule 14.6.
- **Proposed fix:** Line 20: list the 6 hook names and the 4 other subcommands. Line 31: "the 6 bindings on 4 events and their timeouts".

### 8. Parts of the work that the 2 framework files do not record

- **Class:** DEFECT (rule 14.6: the record is out of date; the log itself accepted "SI breaks 6: C11 creates state with no name, place or edge", `AUDIT-LOG.md` line 453, and the edge was not added).
- **Where:** `FRAMEWORK.md` parts 3 and 4; `CONNECTIONS.md` graph (lines 9-24) and edge list (lines 31-46).
- **Trigger:** `grep -n 'fix_chars\|trust.json\|PLUGIN_DATA\|git ' CONNECTIONS.md FRAMEWORK.md` (command 3) matches only an unrelated line. Not recorded:
  1. The trust record `~/.config/code-sentinel/trust.json`: written by `set_trust()` (`lib/sentinel.py` lines 158-166), read by every hook through `trusted()` (lines 153-155). No name, no contract, no node, no edge. Findings 2 and 3 are on this edge.
  2. `commands/trust.md` and `commands/untrust.md` → `lib/sentinel.py trust|untrust` (line 8 of each file). No node, no edge, though part 6 lists `commands/` in WU-1.
  3. The session state file under `CLAUDE_PLUGIN_DATA` or `~/.cache/code-sentinel/` (lines 94-100), which carries `edits`, `verified`, `blocks`, `goal` from 1 hook to the next. No name, no edge.
  4. `git` → `atlas.py` (`atlas.py` line 78). No node. Finding 1 is on this edge.
  5. Event fields: the contract at `FRAMEWORK.md` line 29 lists 5 fields; the code also reads `tool_response` (with `interrupted`, `backgroundTaskId`), `tool_input.run_in_background` (lines 655-658), `last_assistant_message`, `notebook_path` and `new_source` (named in `AUDIT-LOG.md` line 600).
  6. `.sentinel/config.json` → `sentinel.py`: the label at `CONNECTIONS.md` line 17 omits `fix_chars` (`DEFAULTS`, read at line 606).
  7. `skills/end-in-mind/assets/GOAL.template.md` → `tests/test_sentinel.py` (line 445): a file of WU-2 that a test of WU-1 reads. No edge.
- **Violates:** rule 14.6; my scope's "parts of the work that the framework does not record".
- **Proposed fix:** Add the 4 nodes (trust record, the 2 command files, session state, `git`) and the 7 edges with a "Broken when" each; extend the contract row at line 29 and the label at line 17.

### 9. 2 edges of `CONNECTIONS.md` are broken by their own "Broken when" text against the hook reference as published today

- **Class:** FRAGILITY (the work passes its tests today; it fails when Claude Code's event does not hold the field or the tool).
- **Where:** `CONNECTIONS.md` line 31 ("a field the code reads is absent or renamed in the published hook reference") and line 32 ("a matcher names a tool that does not exist"); `lib/sentinel.py` line 658 (`response.get("backgroundTaskId")`); `hooks/hooks.json` lines 7 and 11 (`MultiEdit`).
- **Trigger:** Command 6: the pages fetched on 2026-12-14 hold 0 lines with `backgroundTaskId` and 0 lines with `MultiEdit`; the tool table (`tools-reference.md` lines 31-84) has no `MultiEdit`. The same reference (lines 232-240) says a foreground command that reaches its timeout is moved to the background and that its result "states what happened" in text. If the event holds no `backgroundTaskId`, line 657-658 counts such a command, still running, as a finished proof (C4: "run in the foreground"). Whether a real `PostToolUse` event holds the field is UNVERIFIED: no login in this run (D-3). The `MultiEdit` matcher is harmless if the tool is gone; `AUDIT-LOG.md` line 409 (A-15) already records it as not verified.
- **Violates:** `CONNECTIONS.md` lines 31 and 32 as written; C4 at risk; premise A-1.
- **Proposed fix:** In `post_bash()`, also treat a response whose text holds `moved to the background` as not finished, and record in `CONNECTIONS.md` "Nodes outside the DELIVERABLE" which fields are in the reference and which are observed only. Put the field on the list of C10b's live check.

### 10. The edge "plugin name and version" carries no version

- **Class:** STYLE (form of the record; no result changes).
- **Where:** `CONNECTIONS.md` lines 24 and 46.
- **Trigger:** `plugin.json` line 5 holds `"version": "0.2.0"`. The plugin's entry in `.claude-plugin/marketplace.json` (lines 46-50) has no `version` key, and `grep -n 'version\|0\.2\.0' docs/SKILLS.md | grep -i sentinel` prints nothing (command 3). Only the name and the description cross this edge.
- **Violates:** rule 14.6 in form only.
- **Proposed fix:** Change the label to "plugin name and description".

## Not examined

- A real Claude Code session: no login in this run (D-3). Everything about what Claude Code sends or does with a reply is UNVERIFIED, including the 2 points marked so in findings 2 and 9.
- `claude plugin validate`, `bash scripts/validate.sh`, `python3 scripts/gen-catalog.py`, `atlas.py check .`: the correctness auditor's commands under C9; not in my role, not run. The tests and `ruff` were run 1 time each, not 2.
- C8 (each sentence of the README, the 4 `SKILL.md` files and their references against the code): those files are WU-2, outside this scope. I opened 2 of them only through a `grep` for the trust-record path.
- `lib/sentinel.py` lines 39-64, 171-174, 176-416, 441-478, 517-582, 666-683, 761-798 and `atlas.py` lines 1-13, 21-75, 93-204 were searched with `grep`, not read line by line; the cleanup and refusal rules (C1, C2) and the lint baseline (C3) belong to other roles.
- `lib/languages.json`: counted by script; I did not check each `checks` and `format` command against a real tool.
- `tests/test_sentinel.py`: I ran it and read 3 tests; I did not judge whether each of the 54 tests proves its CRITERION.
- Other `git` settings than `core.fsmonitor`, and Windows or PowerShell behavior: not probed.
- The complete output of the 4 setup commands (clone, checkout, worktree, `pip install`) was not saved.
