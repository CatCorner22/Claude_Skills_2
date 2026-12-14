identifier: devin-962efe3b9115441186bd4d2704d6ee1a

## Scope received

# Role scope — WU-2 words: language auditor

You are an AUDITOR in a hinshitsu run (rule 13.1). You hold 1 role.

## Your job

Read the CRITERIA, the `VOC` entry, every word a RECIPIENT reads, and the delivery report where it exists. Apply the categories of ambiguity in Kenneth A. Adams, *A Manual of Style for Contract Drafting*: lexical ambiguity; syntactic ambiguity (modifiers, "and" and "or", plurals); vagueness; undue generality; inconsistency (1 thing with 2 names, 1 name for 2 things); conflict between 2 statements; a rule with no actor; a rule that a third party cannot test. Report every banned word: "should", "shall", "appropriate", "reasonable", "proper", "adequate", "ensure", "try to", "as needed", "if possible", "generally", "typically".

## Filled in by the ORCHESTRATOR

- WORK UNIT: WU-2, the words a RECIPIENT reads: the 4 skills under `plugins/code-sentinel-skills/skills/` (each `SKILL.md` and every file under its `references/`), `plugins/code-sentinel-skills/README.md`, `plugins/code-sentinel-skills/docs/` (all files), `plugins/code-sentinel-skills/.sentinel/GOAL.md`, `plugins/code-sentinel-skills/commands/`, `evals/code-sentinel-skills/` if it exists, the plugin's entry in `.claude-plugin/marketplace.json` and its lines in `docs/SKILLS.md` and `docs/INDEX.md`. Also the CRITERIA below and the `VOC` entry.
- Repository: CatCorner22/Claude_Skills_2 (private), branch `devin/1797007985-first-pass-plugin`. Clone it. Commit under review: `4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b`; state the commit you checked out. A later commit may change some of these words; examine this one.
- RUN FOLDER: `hinshitsu/code-sentinel-review/`. Glossary: `hinshitsu/code-sentinel-review/GLOSSARY.md`. The `VOC` entry is E-10 of `AUDIT-LOG.md`.
- Accepted by the USER — do not report: the 5 limits of E-223 and the 4 of E-286 of `AUDIT-LOG.md`. For each, judge only whether the README sentence about it is true and complete.
- Form of the reply: write the report as your last message, whole, in Markdown, and attach the same text as 1 file. Do not open a pull request, do not push, do not change any file on GitHub. Aim to finish within about 40 minutes.
- CRITERIA, word for word from entry E-47:

All paths are under `plugins/code-sentinel-skills/` unless they start with another folder. "The hook" means `python3 lib/sentinel.py hook <name>` fed 1 JSON event on standard input. "Trusted" has the meaning of D-5 (E-41). This entry replaces the text of E-18.

- C1. The `pre-edit` hook cleans a Write, Edit or MultiEdit before it lands. In a file with a language profile other than Markdown it removes trailing spaces and tabs, invisible characters and non-breaking spaces, carriage returns (unless the file on disk uses them) and, on a Write, runs of 4 or more newlines, and it sets exactly 1 final newline. In Markdown it does the same except that it keeps trailing spaces. It changes no character inside a string literal, whether the string is on 1 line or spans lines; where it cannot tell whether a character is inside a string, it changes nothing on that line. An invisible character outside a string, on a line that also holds a string, is removed. It returns the whole tool input with every field it did not change. It changes nothing in a file with no language profile. Test: `python3 tests/test_sentinel.py`, and the adversarial tester feeds the hook events of its own, among them the RED CELL's T5 and T7.
- C2. The `pre-edit` hook refuses, with `permissionDecision` `deny`, a Write, Edit, MultiEdit or NotebookEdit that holds a private key, an access key or token of the 6 kinds in `lib/sentinel.py` `SECRETS`, a bidirectional control character, or (in a file with a language profile other than Markdown) a merge-conflict marker or a placeholder for omitted code. It does not refuse sound text: on a corpus of 20 or more sound files that the adversarial tester builds (docstring headings underlined with equals signs, test fixtures, this plugin's own source and tests), it refuses 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester's corpus.
- C3. The `post-edit` hook returns `decision` `block` with the file, the line and the message of every syntax error, and of every lint finding that the file did not have before the session's first edit to it; it returns nothing for an edit that adds no fault. Test: `python3 tests/test_sentinel.py`, and the correctness auditor runs the hook on files of its own in Python, JavaScript, JSON, YAML, TOML and shell.
- C4. After any Write, Edit, MultiEdit or Bash command in the session, the `stop` hook returns `decision` `block` until every `verify:` command of `.sentinel/GOAL.md` has exited 0 after the last such event. A run counts only when the hook ran the command itself (trusted project), or when the `post-bash` event shows the same command text, run in the foreground, with a response that reports no error and no interruption. The hook returns nothing when the session made no edit and ran no Bash command. (The next 2 sentences depend on the USER's answers to questions 3 and 4.) After `max_blocks` identical blocks in a row, 3 unless the USER's own configuration says otherwise and never less than 1, the hook stops blocking and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. When Claude's last message holds a line that starts `WAITING ON USER:`, the hook does not block and returns a `systemMessage` that starts `[code-sentinel] NOT DONE`. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T1, T2 and T3; the correctness auditor runs the sequence edit, stop, fix, stop by hand.
- C5. No hook stops the session by its own fault, and none fails silently. On standard input that is empty, not JSON, or JSON that lacks a field, on a `.sentinel/config.json` that is missing, not JSON, not an object or holds a value of the wrong type, on a file that is missing, binary, empty or larger than 5 megabytes, each hook exits 0 or 1, never 2, and prints no partial JSON. Each hook ends before the timeout that `hooks/hooks.json` sets for it: the `stop` hook gives all its proof commands, formatters and the atlas refresh 1 shared budget that is 30 seconds or more below its timeout, and when the budget runs out it returns `decision` `block` with the words `ran out of time` and the commands not run. Test: `python3 tests/test_sentinel.py` with a test for the RED CELL's T10 at a small scale; the adversarial tester runs each input case and records the exit code, the output and the time.
- C6. `lib/languages.json` holds 29 profiles, and each has 1 or more strengths, weaknesses, guardrails and source URLs; `skills/language-guardrails/references/languages.md` equals the output of `python3 lib/sentinel.py langs --markdown`. Test: the correctness auditor runs the command and `diff`, and counts the fields with a script.
- C7. `skills/project-atlas/scripts/atlas.py init` creates `docs/atlas/MINDMAP.md`, `REFERENCE.md`, `INDEX.md` and `assets/` and changes no text that exists; `refresh` rewrites only the text between the generated marks; `check` exits 1 on a stale block, a broken relative link, a missing image, a footnote that is defined and not used, and a footnote that is used and not defined, and exits 0 otherwise; the index lists every document, heading, image, URL and footnote of the atlas; `atlas.py` and `lib/sentinel.py` read the same `verify:` commands from 1 `.sentinel/GOAL.md`. Test: `python3 tests/test_sentinel.py`, with a test that feeds both readers `skills/end-in-mind/assets/GOAL.template.md`; the adversarial tester builds atlases of its own.
- C8. Every sentence in `README.md`, the 4 `SKILL.md` files, their `references/` files, `.sentinel/GOAL.md` and `docs/atlas/REFERENCE.md` that states what the plugin does is true of the code at the commit under review; every relative link resolves; no outside URL answers with status 404 or 410 or names a host that does not resolve, and the status of each URL is recorded. Test: the framework-drift auditor checks each sentence against the code, and the forensic auditor runs a link check and saves its output.
- C9. At the final commit these 6 commands exit 0, 2 times each with the same result: `python3 tests/test_sentinel.py`; `ruff check plugins/code-sentinel-skills`; `python3 skills/project-atlas/scripts/atlas.py check .` (run in `plugins/code-sentinel-skills`); `claude plugin validate plugins/code-sentinel-skills`; `bash scripts/validate.sh`; `python3 scripts/gen-catalog.py` followed by `git diff --exit-code docs/`. Every fault this run confirms and repairs has a test that fails at the parent commit of the repair. Test: the correctness auditor runs each command 2 times, and runs each new test against the parent commit of its repair and saves the failing output.
- C10a. With an empty home folder and no Claude login, a RECIPIENT who follows only `README.md` adds the marketplace from a clone of the branch, installs `code-sentinel-skills`, and the installed copy's hooks answer the 3 events (a Write with a trailing space, a Write with a syntax error, a stop with a failing proof) as C1, C3 and C4 state. `README.md` states: the branch to install from before the merge; that the hooks need `python3` 3.8 or later on the PATH and what happens without it; where to set `SENTINEL_OFF=1`; that edits made through the Bash tool are not checked one by one; how to trust and untrust a project; which parts work in Claude.ai. Each step of a `SKILL.md` that needs the plugin's files says "Claude Code only". Test: the recipient-experience auditor performs each step and saves the output.
- C10b. `docs/LIVE-CHECK.md` lists the steps of a check in a real Claude Code session: the text to type and what the USER must see, for cleanup, a syntax block, the stop gate, the trust step, and a proof run in the background. Test: a run of the steps in a logged-in session with the output saved; without a login in the run, C10b is UNVERIFIED and the delivery report says so.
- C11. In a project that is not trusted, no hook executes a file or command that the project supplies: no `verify:` command, no tool under the project's `node_modules/.bin`, no formatter. The `stop` hook then blocks, quotes each proof command, and tells Claude to run it through the Bash tool. Trust is given only by `sentinel.py trust`, is stored outside the project, and ends when a `verify:` line is added, removed or changed. `sentinel.py status` shows whether the project is trusted and for which commands; `sentinel.py untrust` removes the trust. (This CRITERION depends on the USER's answer to question 2.) Test: `python3 tests/test_sentinel.py`, with tests in which a `verify:` command, a `node_modules/.bin/ruff` and a formatter each write a marker file, and the file does not exist after `pre-edit`, `post-edit` and `stop` in a project that is not trusted.
- C12. No file in the project loosens the gate without the USER seeing it. For a Write, Edit or MultiEdit to `.sentinel/GOAL.md` or `.sentinel/config.json` the `pre-edit` hook returns `permissionDecision` `ask`, so that Claude Code asks the USER. A `max_blocks` below 1 is read as 1. When the `verify:` commands differ from those at the session's start, the `stop` hook's next output holds a `systemMessage` that names the change. The `session-start` hook presents the goal text as data from a project file, and does not inject it for a project that is not trusted. Test: `python3 tests/test_sentinel.py`, with tests for the RED CELL's T4.
- C13. Every deny, block and give-up message starts with `[code-sentinel]`, names the file or the command and the fault, and states the next action. Test: the recipient-experience auditor reads each message that the tests and its own runs produce.
- C14. Hooks of 1 session that run at the same time lose no edit, lose no file from the session state and do not crash: 40 `post-edit` hooks started together on 40 files record 40 edits and 40 files, and each exits 0. Test: `python3 tests/test_sentinel.py`, and the adversarial tester repeats it.
- The parts of C4 and C11 that E-42 marks as depending on the answers to questions 2, 3 and 4 stand as written: the USER answered trust, release and allow (E-46).



## Report

Write 1 report, in Markdown, in this order:

1. First line: the identifier that your runtime gave this run (session ID, task ID or agent ID). If you cannot read it, write `identifier: not visible to me`.
2. `## Scope received` — this scope, word for word.
3. `## Examined` — each file with line ranges, each command you ran with its complete output, each page you opened with what you did.
4. `## Findings` — number them 1, 2, 3. For each: **Class** (BLOCKER, DEFECT, FRAGILITY or STYLE, as `GLOSSARY.md` defines them); **Where** (file and line, or artifact and heading); **Trigger** (the exact steps, input or command that reproduce it, and what appears); **Violates** (the CRITERION ID or the rule number); **Proposed fix**.
5. `## Not examined` — what you did not examine, and why.

## Limits

- You did not build this work. Do not change the DELIVERABLE or any file in the RUN FOLDER; propose each fix in your report.
- Read only the files this scope names, and files those files reference.
- Report what you observed. Do not report a check that you did not run. A check that you cannot run is UNVERIFIED, with the reason.
- If you find nothing, say so, and list under `Examined` what you checked. Do not invent a finding and do not withhold one.
- Where your scope holds the heading `Accepted by the USER — do not report`, do not report a fault listed under it (rule 15.7). A new fault at the same place is a finding.

## Examined

**Checked out `4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b`**, detached, at `/home/ubuntu/repos/cs-audit-wu2`, using the existing repository clone. Only the WU-2 assignment prompt came from branch tip `5b53900d68de0493f384cb6a68d685e6bc115cb1`. The glossary, VOC, criteria and dispositions used for the audit were all present at the audited commit. The E-47 text and the assignment's copy compare equal. No repository files were changed.

### Files and line ranges

- `evals/code-sentinel-skills/end-in-mind.md`, 1–24
- `evals/code-sentinel-skills/language-guardrails.md`, 1–24
- `evals/code-sentinel-skills/project-atlas.md`, 1–23
- `evals/code-sentinel-skills/real-time-code-audit.md`, 1–24
- `plugins/code-sentinel-skills/.sentinel/GOAL.md`, 1–27
- `plugins/code-sentinel-skills/README.md`, 1–228
- `plugins/code-sentinel-skills/commands/trust.md`, 1–12
- `plugins/code-sentinel-skills/commands/untrust.md`, 1–10
- `plugins/code-sentinel-skills/docs/LIVE-CHECK.md`, 1–31
- `plugins/code-sentinel-skills/docs/atlas/INDEX.md`, 1–105
- `plugins/code-sentinel-skills/docs/atlas/MINDMAP.md`, 1–40
- `plugins/code-sentinel-skills/docs/atlas/REFERENCE.md`, 1–175
- `plugins/code-sentinel-skills/skills/end-in-mind/SKILL.md`, 1–74
- `plugins/code-sentinel-skills/skills/end-in-mind/references/proof-commands.md`, 1–44
- `plugins/code-sentinel-skills/skills/end-in-mind/references/your-environment.md`, 1–6
- `plugins/code-sentinel-skills/skills/language-guardrails/SKILL.md`, 1–76
- `plugins/code-sentinel-skills/skills/language-guardrails/references/choosing.md`, 1–32
- `plugins/code-sentinel-skills/skills/language-guardrails/references/languages.md`, 1–926
- `plugins/code-sentinel-skills/skills/language-guardrails/references/your-environment.md`, 1–6
- `plugins/code-sentinel-skills/skills/project-atlas/SKILL.md`, 1–99
- `plugins/code-sentinel-skills/skills/project-atlas/references/reference-guide.md`, 1–61
- `plugins/code-sentinel-skills/skills/project-atlas/references/your-environment.md`, 1–6
- `plugins/code-sentinel-skills/skills/real-time-code-audit/SKILL.md`, 1–106
- `plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md`, 1–150
- `plugins/code-sentinel-skills/skills/real-time-code-audit/references/your-environment.md`, 1–6
- `.claude-plugin/marketplace.json`, 46–51 (plugin entry)
- `docs/SKILLS.md`, 31 and 453–489 (summary and four skill sections)
- `docs/INDEX.md`, 11 and 123–132 (plugin index and four skill rows)
- `hinshitsu/code-sentinel-review/prompts/S7-WU2-language.md`, 1–55 at the branch tip
- `hinshitsu/code-sentinel-review/GLOSSARY.md`, 1–99
- `hinshitsu/code-sentinel-review/AUDIT-LOG.md`, 82–133 (E-10 VOC), 498–526 (D-5/E-41 and E-42), 611–640 (E-46 and E-47), 2505–2515 (E-223), 3128–3130, 3138, 3175 (prior finding descriptions for disclosure cross-check), and 3191–3197 (E-286)
- Referenced evidence: `hinshitsu/code-sentinel-review/evidence/builder/checks-E293.txt`, line 5 (builder test count cited as builder evidence, not a run of my own)
- Referenced goal template: `plugins/code-sentinel-skills/skills/end-in-mind/assets/GOAL.template.md`, 1–26
- Referenced implementation spot checks in `plugins/code-sentinel-skills/lib/sentinel.py`: 35–104 (selected pattern/limit definitions), 198–295, 309–319, 399–401, 437–467, 520–527, 825–918, 950–991, 1116–1142, 1203–1239, 1383–1428, 1638–1662, 1705–1736, 1756–1880, 1890–1972, 1976–2007, 2012, 2095–2135
- Referenced implementation spot checks in `plugins/code-sentinel-skills/skills/project-atlas/scripts/atlas.py`: 37–43, 94–102, 235, 314–359, 373–401, 599–659
- Referenced test text in `plugins/code-sentinel-skills/tests/test_sentinel.py`: 788–797, 1169–1191, 2085–2087, 2439–2468, 2695–2703. Referenced profile data in `plugins/code-sentinel-skills/lib/languages.json`: 309, 319, 366 (search hits for formatter/check names).
- No external pages opened. I compared the text as source, not in a browser. I used the audit skill's rule 13.1(7) language categories, rule 14.6 for run-record faults, rule 15.7 for disposition scope, and the conductor's “Banned words” rule.

### Accepted-limit disclosure cross-check

This table judges **only the README disclosure**, not the accepted behavior. E-286 lists three bullets for four finding IDs; the first bullet combines F-208 and F-209. For each ID I compared the README against the disposition and read the relevant implementation or tests where needed.

| Entry / limit | README lines | Is the disclosure true and complete? |
|---|---:|---|
| E-223 / F-49, Markdown and HTML keep invisible characters | 99–108 | Yes. The format exception names both; the probe confirmed the Markdown and HTML preservation flags. The separately stated hard refusal ranges are not a cleanup operation. |
| E-223 / F-75, the three direction marks are not refused in strings/comments | 109–112 | Yes for the accepted limit. It says the marks are not refused without restricting that assurance by position, and the probe confirmed none matches the denial expression. |
| E-223 / F-14, trust and untrust live under `commands/` | 193–195 | Yes. The tracked files are `commands/trust.md` and `commands/untrust.md`. |
| E-223 / F-24, two proof-line parsers kept in step by a test | 193–195 | Yes for the accepted limit. I compared the two expressions and flags; the checked-in reader parity test compares results for fixtures. “Holds equal” is a test invariant for the cases exercised, not a proof over all inputs. |
| E-223 / disguised Bash and same-user state access | 143–162 | Yes as a disclosure. It separates text-pattern limits, same-session versus later trust, deletion versus a rewrite, and the lack of a guarantee that a rewrite can be detected. I read the limitation; I did not exercise evasion. |
| E-286 / F-208, brace-language heading can be mistaken for omission | 170–175 | Yes. The final sentence names the false-positive case, separate from the omissions that pass. The grouped disposition text describes misses; its cited F-208 describes the heading false positive. |
| E-286 / F-209, some model-style stubs pass | 170–174 | Yes. The paragraph explicitly says some pass and names the two examples in the decision as well as the other variants in the prior finding. See finding 15 for a conflict in the separate pattern explanation. |
| E-286 / F-217, inline-math link checking | 183–184 | Partly. It states the math dialect but does not tell the reader a link inside inline math is still checked. The probe distinguishes those cases. See finding 16. |
| E-286 / F-222, bare ellipsis intended as punctuation can be refused | 136–138, 174–176 | The example limit is disclosed, but line 176 states it as unconditional; the eligibility and exceptions at 136–138 and 174 contradict that reading. See finding 15. |

### Audit commands and complete results

The separate source-reading ranges above identify the material inspected with numbered reads. The following are the audit checks and their complete results. Whole-word output includes the catalog duplications and E-10's attributed quote. The USER's verbatim `ensure` is reported here as a lexical occurrence, not edited or classed as a fault. The assignment's own quoted ban list is not recipient text under review.

#### Create the detached worktree

In `/home/ubuntu/repos/Claude-Skills-2`:

```bash
git worktree add --detach /home/ubuntu/repos/cs-audit-wu2 4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b
```

```text
Preparing worktree (detached HEAD 4d4b2d3)
HEAD is now at 4d4b2d3 hinshitsu: ninth re-audit scope; E-293 builder evidence
[exit status: 0]
```

Subsequent audit commands ran from the detached worktree.

#### Pinned worktree, clean state, and criteria comparison

```bash
git show 5b53900:hinshitsu/code-sentinel-review/prompts/S7-WU2-language.md | sed -n '18,35p' | diff -u <(sed -n '623,640p' hinshitsu/code-sentinel-review/AUDIT-LOG.md) -
printf 'criteria comparison exit %s\n' "$?"
git rev-parse HEAD origin/devin/1797007985-first-pass-plugin
git status --short --branch
for ref in HEAD 5b53900; do
  printf 'Delivery/report filename search at %s:\n' "$ref"
  git ls-tree -r --name-only "$ref" hinshitsu/code-sentinel-review | rg -i 'delivery|report'
done
```

```text
criteria comparison exit 0
4d4b2d3fd0fe284814ed6eed62fc39e94c9ded3b
5b53900d68de0493f384cb6a68d685e6bc115cb1
## HEAD (no branch)
Delivery/report filename search at HEAD:
hinshitsu/code-sentinel-review/audits/S9-redcell-delivery-E-279.md
hinshitsu/code-sentinel-review/prompts/S9-redcell-delivery.md
Delivery/report filename search at 5b53900:
hinshitsu/code-sentinel-review/audits/S9-redcell-delivery-E-279.md
hinshitsu/code-sentinel-review/prompts/S9-redcell-delivery.md

[exit status: 0]
```

#### Case-insensitive whole-word/phrase searches (all 12, original spelling)

```bash
mapfile -t paths < <(git ls-files plugins/code-sentinel-skills evals/code-sentinel-skills | rg '/(SKILL.md$|references/|README.md$|docs/|\.sentinel/GOAL.md$|commands/)|^evals/')
for word in should shall appropriate reasonable proper adequate ensure 'try to' 'as needed' 'if possible' generally typically; do
  printf '\n=== %s ===\n' "$word"
  rg --sort path --no-heading --with-filename -inFw -- "$word" "${paths[@]}"
  printf 'recipient files: exit %s\n' "$?"
  rg --sort path --no-heading --with-filename -inFw -- "$word" .claude-plugin/marketplace.json docs/SKILLS.md docs/INDEX.md hinshitsu/code-sentinel-review/AUDIT-LOG.md |
    awk -F: '($1==".claude-plugin/marketplace.json" && $2>=46 && $2<=51) || ($1=="docs/SKILLS.md" && ($2==31 || ($2>=453 && $2<=489))) || ($1=="docs/INDEX.md" && ($2==11 || ($2>=123 && $2<=132))) || ($1=="hinshitsu/code-sentinel-review/AUDIT-LOG.md" && (($2>=82 && $2<=133) || ($2>=623 && $2<=640)))'
  printf 'end of selected marketplace, catalog, VOC and criteria lines\n'
done
```

```text

=== should ===
evals/code-sentinel-skills/end-in-mind.md:3:## 1. Positive trigger (should load the skill)
evals/code-sentinel-skills/end-in-mind.md:11:## 2. Near-miss (should NOT load this skill)
evals/code-sentinel-skills/language-guardrails.md:3:## 1. Positive trigger (should load the skill)
evals/code-sentinel-skills/language-guardrails.md:5:> each, what usually goes wrong, and what guardrails should I set up on day one?"
evals/code-sentinel-skills/language-guardrails.md:11:## 2. Near-miss (should NOT load this skill)
evals/code-sentinel-skills/project-atlas.md:3:## 1. Positive trigger (should load the skill)
evals/code-sentinel-skills/project-atlas.md:11:## 2. Near-miss (should NOT load this skill)
evals/code-sentinel-skills/real-time-code-audit.md:3:## 1. Positive trigger (should load the skill)
evals/code-sentinel-skills/real-time-code-audit.md:10:## 2. Near-miss (should NOT load this skill)
evals/code-sentinel-skills/real-time-code-audit.md:11:> "This module has an interface, a factory, and one implementation. Should the abstraction exist?"
plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:43:| [`skills/`](../../skills) | What Claude should do and why | Claude |
plugins/code-sentinel-skills/skills/language-guardrails/SKILL.md:9:  language and how to prevent it. Triggers: which language should I use, pros and cons of,
plugins/code-sentinel-skills/skills/real-time-code-audit/SKILL.md:24:  Deciding whether code should exist at all → see `full-stack-dev-skills:lean-code-principles`.
plugins/code-sentinel-skills/skills/real-time-code-audit/references/your-environment.md:6:- **Files the sentinel should leave alone:** <generated, vendored>
recipient files: exit 0
docs/SKILLS.md:473:**Triggers:** `which language should I use`, `pros and cons of`, `language pitfalls`, `set up linting`, `strict mode`, `type checker`, `footguns`, `guardrails for`, `compare languages`
docs/INDEX.md:130:| **language-guardrails** | Gives the strengths, weaknesses, and guardrails for 29 languages and file formats, and wires each one's checks into the project | Use when choosing a language, starting work in one, setting up linters and type checkers, or asking what usually goes wrong in a language and how to prevent it. | `which language should I use`, `pros and cons of`, `language pitfalls`, `set up linting`, … |
end of selected marketplace, catalog, VOC and criteria lines

=== shall ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== appropriate ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== reasonable ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== proper ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== adequate ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== ensure ===
recipient files: exit 1
hinshitsu/code-sentinel-review/AUDIT-LOG.md:93:- V4. "\"begin with the end in mind,\" and ensure that every action on the codebase and knowledge base contributes to overall success" (first message)
end of selected marketplace, catalog, VOC and criteria lines

=== try to ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== as needed ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== if possible ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== generally ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

=== typically ===
recipient files: exit 1
end of selected marketplace, catalog, VOC and criteria lines

[exit status: 0]
```

#### Inflection check (same scope)

```bash
mapfile -t paths < <(git ls-files plugins/code-sentinel-skills evals/code-sentinel-skills | rg '/(SKILL.md$|references/|README.md$|docs/|\.sentinel/GOAL.md$|commands/)|^evals/')
paths+=(.claude-plugin/marketplace.json docs/SKILLS.md docs/INDEX.md hinshitsu/code-sentinel-review/AUDIT-LOG.md)
rg --sort path --no-heading --with-filename -inw 'appropriates?|appropriated|appropriating|appropriately|appropriateness|reasonably|reasonableness|properly|properness|adequately|adequacy|ensures|ensured|ensuring|tried to|tries to|trying to|as needs|generality|typical|typicality' "${paths[@]}" |
  awk -F: '($1 !~ /^(docs\/|\.claude-plugin\/|hinshitsu\/)/) || ($1==".claude-plugin/marketplace.json" && $2>=46 && $2<=51) || ($1=="docs/SKILLS.md" && ($2==31 || ($2>=453 && $2<=489))) || ($1=="docs/INDEX.md" && ($2==11 || ($2>=123 && $2<=132))) || ($1=="hinshitsu/code-sentinel-review/AUDIT-LOG.md" && (($2>=82 && $2<=133) || ($2>=623 && $2<=640)))'
printf 'end of inflection check\n'
```

```text
plugins/code-sentinel-skills/README.md:12:| When Claude tries to finish | Re-checks touched files, runs the goal's proof commands, refreshes the atlas. Sends Claude back until all pass. After 3 identical failures it lets Claude stop and shows you `NOT DONE` |
plugins/code-sentinel-skills/docs/atlas/REFERENCE.md:56:  C -->|tries to finish| T[stop: re-check, prove, refresh atlas]
end of inflection check

[exit status: 0]
```

#### Read-only documentation and classifier probes

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import importlib.util
import re
from pathlib import Path
p=Path('plugins/code-sentinel-skills')
def load(path):
    spec=importlib.util.spec_from_file_location(path.stem, path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
s=load(p/'lib/sentinel.py')
a=load(p/'skills/project-atlas/scripts/atlas.py')
doc=(p/'skills/language-guardrails/references/languages.md').read_text()
print('C-family Contents:', [x for x in doc.splitlines() if re.match(r'^- \[C(?:#|\+\+)?\]',x)])
print('C-family GitHub-style slugs:', sorted(x for x in a.anchors(doc)[0] if re.fullmatch(r'c(?:-\d+)?',x)))
print('Inline formula exposed to link scan:', bool(a.LINK.search(a.hide('$[x](x.md)$'))))
print('Display formula exposed to link scan:', bool(a.LINK.search(a.hide('$$[x](x.md)$$'))))
print('Quote display formula exposed to link scan:', bool(a.LINK.search(a.hide('> $$[x](x.md)$$'))))
print('WAITING final question:', s.waiting('WAITING ON USER: Which option?'))
print('WAITING nonfinal question:', s.waiting('WAITING ON USER: Which option?\nOne more line.'))
print('WAITING empty:', s.waiting('WAITING ON USER:'))
print('Registered handler names:', ', '.join(s.HOOKS))
print('Trust path:', str(s.trust_file()).replace(str(Path.home()), '~', 1))
print('Two verify patterns equal:', (s.VERIFY.pattern, s.VERIFY.flags)==(a.VERIFY.pattern,a.VERIFY.flags))
print('Markdown keeps invisibles:', s.keeps_invisible('markdown', 'Text'))
print('HTML keeps invisibles:', s.keeps_invisible('html', '<p>Text</p>'))
print('Three direction marks are not BIDI rejects:', all(not s.BIDI.search(chr(cp)) for cp in (0x061c, 0x200e, 0x200f)))
PY
shopt globstar; printf 'globstar status %s\n' "$?"
```

```text
C-family Contents: ['- [C#](#c)', '- [C](#c)', '- [C++](#c)']
C-family GitHub-style slugs: ['c', 'c-1', 'c-2']
Inline formula exposed to link scan: True
Display formula exposed to link scan: False
Quote display formula exposed to link scan: False
WAITING final question: True
WAITING nonfinal question: False
WAITING empty: False
Registered handler names: session-start, pre-edit, pre-bash, post-edit, post-bash, bash-failed, stop
Trust path: ~/.config/code-sentinel/trust.json
Two verify patterns equal: True
Markdown keeps invisibles: True
HTML keeps invisibles: True
Three direction marks are not BIDI rejects: True
globstar       	off
globstar status 1

[exit status: 0]
```

#### Atlas check

```bash
cd plugins/code-sentinel-skills && python3 skills/project-atlas/scripts/atlas.py check .; printf 'atlas exit %s\n' "$?"
```

```text
atlas exit 0
```

This confirms the checked-in atlas passes its own check. It does not test the language-reference table of contents or follow URLs.

#### Advisor availability

```bash
claude -p --agent advisor --tools Read,Grep,Glob 'Review proposed read-only WU-2 language audit against hinshitsu/code-sentinel-review/AUDIT-LOG.md E-10, E-47, E-223, E-286 and plugins/code-sentinel-skills/README.md. Goal: document findings at the pinned worktree without changing it. Ruled out reopening accepted limits, running a live Claude session, or editing frozen criteria. Do not edit. Verdict and any material scope gap only.'
```

```text
"Review proposed read-only WU-2 language…" was read as a value of --tools, not as a prompt · put a prompt before --tools or after --
Claude Code stopped before granting tools · for a tool list, use one value, such as --tools "Read,Grep"
[exit status: 1]
```

```bash
claude -p 'Review proposed read-only WU-2 language audit against hinshitsu/code-sentinel-review/AUDIT-LOG.md E-10, E-47, E-223, E-286 and plugins/code-sentinel-skills/README.md. Goal: document findings at the pinned worktree without changing it. Ruled out reopening accepted limits, running a live Claude session, or editing frozen criteria. Do not edit. Verdict and any material scope gap only.' --agent advisor --tools Read,Grep,Glob
```

```text
Not logged in · Please run /login
[exit status: 1]
```

## Findings

**39 findings** — BLOCKER: 21; DEFECT: 12; FRAGILITY: 0; STYLE: 6. Unless a path starts at another top-level folder, it is relative to `plugins/code-sentinel-skills/`, as in E-47. “WU-2 prompt” means `hinshitsu/code-sentinel-review/prompts/S7-WU2-language.md` at the branch tip.

1. **Class:** BLOCKER
   - **Where:** README.md:3,11,98; .sentinel/GOAL.md:3,22; skills/real-time-code-audit/SKILL.md:75–77
   - **Trigger:** Read the claims that the hooks report or fix “logic problems” beside the syntax/lint/proof descriptions. A wrong return value that parses and generates no lint finding is not reported in the absence of a check that detects it. The table also implies every defect gets fixed as it is written.
   - **Violates:** C8; C3 and E-10 V1/V3 distinguish what is checked
   - **Proposed fix:** Describe character cleanup and pattern denies, syntax errors and new lint findings, and failures from the project's own proof commands; state that the hooks neither detect arbitrary logic errors nor repair them.

2. **Class:** BLOCKER
   - **Where:** README.md:9,12; skills/real-time-code-audit/SKILL.md:31,35,79; skills/end-in-mind/SKILL.md:48–51; skills/end-in-mind/assets/GOAL.template.md:15; docs/atlas/REFERENCE.md:20,48,56–59,107,113
   - **Trigger:** Read the quick-start rows as an untrusted recipient. README's Stop row and the template say the hook runs the proofs, while README:65–68 says Claude uses Bash instead; the two skills also say the goal loads without the trust qualifier, whereas session_start at lib/sentinel.py:1389–1407 only quotes up to 2,000 characters for trusted projects. The Stop summaries omit the configurable cap, the user-question release or both; “after 3 identical failures” also conflates a failed attempt with an emitted block.
   - **Violates:** C8, C4, C11, C12
   - **Proposed fix:** State the trust split in the first description, distinguish the goal pointer from the trusted excerpt, and say that the gate blocks for 3 same-reason responses by default, then releases on the next same-reason attempt, or releases for a valid user question.

3. **Class:** DEFECT
   - **Where:** .claude-plugin/marketplace.json:49; docs/SKILLS.md:31,455,487; docs/INDEX.md:125
   - **Trigger:** Compare “clean every edit” (including secrets and placeholder code) with README.md:10,93–108 and command trust at :65–68. Denial is not cleanup; Bash edits are not checked individually; checks are conditional; the user's Bash tool can run project commands without plugin trust; the Stop gate can release without passing proof.
   - **Violates:** Rule 13.1(7), undue generality and conflict with C1/C2/C4/C11 and scoped recipient text; these catalog lines are not in C8's truth list
   - **Proposed fix:** In the canonical marketplace description distinguish cleanup from denial, qualify per-tool coverage, explain that plugin trust governs autonomous hook execution, and mention NOT DONE release. Regenerate both catalogs.

4. **Class:** BLOCKER
   - **Where:** README.md:7–12; skills/real-time-code-audit/SKILL.md:31–34; skills/real-time-code-audit/references/hooks-and-config.md:18–22,34–44,61,72,145
   - **Trigger:** “Each write”/“Write or Edit” does not tell a reader whether MultiEdit and NotebookEdit are included; the handler table says both are matched. C1 excludes NotebookEdit cleanup and the reference later excludes it as well. README also fails to distinguish only newly added lint from all syntax errors.
   - **Violates:** C8, C1, C2, C3
   - **Proposed fix:** Name all four tool events, specify which three get character cleanup, say notebook edits receive pattern checks without cleanup, and distinguish syntax output from the session-start lint baseline.

5. **Class:** BLOCKER
   - **Where:** README.md:48–52; skills/real-time-code-audit/references/hooks-and-config.md:28,75; skills/language-guardrails/references/languages.md:652,679,683; docs/atlas/REFERENCE.md:116,123,125
   - **Trigger:** Read the prerequisite text on a 3.8–3.10 Python host. TOML needs Python 3.11+, not PyYAML 3.11 as the parenthesis in hooks-and-config can suggest. The generated profiles call YAML and TOML built in without explaining the distinct prerequisites. ‘No tool, no finding’ hides the YAML warning. README never states the fail-open result of a missing python3 independently of its native-Windows claim; OS name does not determine what executables are on PATH.
   - **Violates:** C8, C10a
   - **Proposed fix:** Separate runtime Python from parser requirements. State explicitly what happens whenever python3 is absent: no hooks enforce checks. Explain YAML warning vs TOML skip and qualify native Windows by supported configurations rather than asserting the executable cannot exist.

6. **Class:** BLOCKER
   - **Where:** README.md:25–46; docs/LIVE-CHECK.md:8–13
   - **Trigger:** Follow the first recipe before merge and it adds the default branch before the branch-specific correction. Follow the shell recipe in C10a's empty-home/no-Claude-login scenario: no clone command, no local-add path, and no direction on using separately authenticated access to the private Git repository. The README assumes the remote add can obtain it.
   - **Violates:** C10a, E-10 recipient 1
   - **Proposed fix:** Put the pre-merge clone/pinned-branch, local marketplace registration and install in one ordered recipe; state private Git access separately from Claude login, and distinguish the post-merge recipe.

7. **Class:** BLOCKER
   - **Where:** skills/end-in-mind/SKILL.md:25–35,63–70; skills/language-guardrails/SKILL.md:24–36,58–68; skills/project-atlas/SKILL.md:31–35,76–84; skills/real-time-code-audit/SKILL.md:27–55,95–105
   - **Trigger:** Scan the steps for the exact marker “Claude Code only”, then identify unmarked operations requiring the plugin, hooks, or bundled files (for example per-edit tool setup/checks, loading the installed template/config reference, the filesystem goal and hook proof workflow). The README gives the reader only that marker as its portability boundary. Some reading steps can work if references are packaged in Claude.ai, so the division cannot be inferred from path spelling alone.
   - **Violates:** C10a; E-10 O4
   - **Proposed fix:** Mark every plugin-dependent operation at its step and give a guidance-only alternative where the bundled text alone suffices; make the operating mode explicit at the start of each skill.

8. **Class:** BLOCKER
   - **Where:** skills/end-in-mind/SKILL.md:18–29,43; README.md:56
   - **Trigger:** The skill triggers both at task start and when an existing GOAL.md has no verify line. The copy operation targets the existing goal path without a preservation check. A recipient reading Steps 1–2 cannot tell when they must edit existing goal text versus replace it with the blank template.
   - **Violates:** C8; E-10 V2/V4
   - **Proposed fix:** Say to read and update an existing contract; copy the template only when no contract exists, and preserve agreed scope and proofs when starting a new task.

9. **Class:** BLOCKER
   - **Where:** skills/language-guardrails/SKILL.md:4–8,24–36,42–50; docs/SKILLS.md:471; docs/INDEX.md:130
   - **Trigger:** “Wires each one's checks” and “a guardrail … runs every time” promise enforcement, but e.g. Rust has no per-edit check (languages.md:192–196); advice such as borrowing instead of clone is not an installed check. The numbered procedure sets up tools and writes proofs but does not run each proof or verify that strict mode is in effect.
   - **Violates:** C8; C6/E-10 V6
   - **Proposed fix:** Separate advice, installed per-edit checks and Stop proof commands; say the agent configures only the checks selected and confirms them with a run. Replace “cannot drift” at :49–50 with the generation/check mechanism.

10. **Class:** BLOCKER
   - **Where:** skills/language-guardrails/SKILL.md:30–31; skills/real-time-code-audit/SKILL.md:84–88; skills/real-time-code-audit/references/hooks-and-config.md:75–77,82–84; README.md:65–70
   - **Trigger:** Read “only if it is on PATH or in node_modules/.bin” and “without the tool, that check is silent” next to built-in checks, the YAML notice and the trusted-project restriction. The formatter advice also makes config/marker files sound sufficient, although Stop requires trust, autoformat, a tool, time and a touched file inside the project (lib/sentinel.py:1705–1735,1871–1878).
   - **Violates:** C8, C11
   - **Proposed fix:** List built-in, PATH and trusted local/config-loading checks separately. Add the full formatter conditions; say unavailable/timed-out checks can be reported as skipped.

11. **Class:** BLOCKER
   - **Where:** README.md:93–97,143–145; skills/real-time-code-audit/SKILL.md:34,42,90–93; skills/real-time-code-audit/references/hooks-and-config.md:85–89,143–144; skills/end-in-mind/SKILL.md:51; docs/atlas/REFERENCE.md:54–55,109,120
   - **Trigger:** Compare “any Bash command makes earlier proof stale”, “proof not run means … not trusted” and “exited 0” with the more precise README account and lib/sentinel.py:1638–1662,1895–1919. A matching but uncounted PostToolUse is not equivalent to a failed Bash event; the handler uses runtime response fields, not a guaranteed reported numeric exit code. A trusted hook may also not run a proof due to budget.
   - **Violates:** C8, C4
   - **Proposed fix:** Use one decision table: accepted proof event, matching uncounted event, other Bash command, and failure event; give governing cwd and trim/match rules. Describe `proof not run` as this specific message and give budget/skip messages separately.

12. **Class:** BLOCKER
   - **Where:** plugins/code-sentinel-skills/skills/real-time-code-audit/references/hooks-and-config.md:94,135–148; plugins/code-sentinel-skills/README.md:157–162,186–191
   - **Trigger:** Compare the ‘nearest folder’ and ‘deleted state looks like a new session’ descriptions with project_dir calling anchored (lib/sentinel.py:1976–1998) and Stop's explicit missing-start notice (1829–1835). The reference's ‘Nothing is written to the project except what you create’ also contradicts its own Stop atlas refresh and formatter list.
   - **Violates:** C8, C4, C7
   - **Proposed fix:** Explain candidate project discovery versus the pinned governing project and distinguish proof/state recovery cases. Limit the outside-project claim to the plugin's session records; list atlas and formatter writes.

13. **Class:** BLOCKER
   - **Where:** skills/real-time-code-audit/references/hooks-and-config.md:37–57,64–68; README.md:99–123; lib/sentinel.py:839–841,1116–1142
   - **Trigger:** The fixes table calls fillers removals while README correctly separates refusal from cleanup. It omits the YAML/JSX preservation cases in the row, and the first-to-last-quote rule tells a reader a character between two strings stays, while README says it goes. The bare phrase ‘bidirectional control characters’ also fails to distinguish the two named ranges from direction marks.
   - **Violates:** C8, C1, C2
   - **Proposed fix:** Regenerate or rewrite the table from the actual distinctions: removal/conversion vs refusal, language/text context, two independent literals vs a protected span, and explicit code-point ranges.

14. **Class:** BLOCKER
   - **Where:** README.md:121–123; lib/sentinel.py:1120–1135; tests/test_sentinel.py:2695–2699
   - **Trigger:** The README says code/JSX fillers outside strings and comments are refused, yet the checked-in tests explicitly permit a filler adjoining Hangul prose in JSX. This is not one of the accepted invisible-character cleanup limits: it is a different denial condition.
   - **Violates:** C8
   - **Proposed fix:** State the Hangul-text exception beside the outside-string/comment rule; distinguish cleanup from denial and say that recognized source names with fillers can still be denied.

15. **Class:** BLOCKER
   - **Where:** README.md:124–142,170–176; lib/sentinel.py:220–226,242–281; tests/test_sentinel.py:2453–2468
   - **Trigger:** Read ‘Every form below … unless’ followed by (2) and (3) repeating ‘alone on its line’. Which clause controls an inline omission after one of the listed empty statements? The existing inline-comment test expects an eligible form (2) to be denied. The two paragraphs about bare ellipses likewise disagree over whether block end and preceding comment matter. This finding is about the sentences, not the accepted placeholder behavior.
   - **Violates:** C8 and the E-286 disclosure terms
   - **Proposed fix:** Put shared eligibility, per-form requirements, and the normal-code exception in one ordered table. Qualify the bare-ellipsis example by its terminal position and exceptions, and separately name the accepted false positives and false negatives.

16. **Class:** BLOCKER
   - **Where:** README.md:183–184; skills/project-atlas/SKILL.md:67; skills/project-atlas/scripts/atlas.py:43,350–359
   - **Trigger:** The E-286 disclosure says that inline math is not read as math; it does not state the user-visible consequence that link-looking text inside it can be reported as a broken link. The probe records that bare and blockquoted display spans are masked but inline spans are not. “Only ... start of a line or list item” leaves the blockquote case unstated.
   - **Violates:** C8; E-286 requires the accepted limit be stated in README
   - **Proposed fix:** State that the link checker still scans inline math and may report a link-looking fragment. Say where display math is masked, including Markdown quote/list prefixes.

17. **Class:** BLOCKER
   - **Where:** skills/language-guardrails/references/languages.md:14–16,263,293,326; lib/sentinel.py:2113–2115
   - **Trigger:** Open the Contents source and compare the three C-family destinations. All are `#c`; GitHub-style heading IDs, reproduced by the atlas anchor helper, are `c`, `c-1`, `c-2`. Readers cannot jump from Contents to C or C++ with the corresponding entries.
   - **Violates:** C8; E-10 O3
   - **Proposed fix:** Generate GitHub-style duplicate slug suffixes rather than allocating the same fragment to three headings, regenerate the reference so C6 remains true, and test destinations as well as existence.

18. **Class:** BLOCKER
   - **Where:** skills/project-atlas/SKILL.md:22,44–52,95–99; skills/project-atlas/references/reference-guide.md:55–60; docs/atlas/INDEX.md:3,8–12; docs/atlas/MINDMAP.md:9–10
   - **Trigger:** The user is told to confirm ‘every link’ with a checker that has a specific dialect and separate manual URL step. Reference-guide's ‘under assets/’ lacks its base directory; docs say ‘every document, heading’ yet the generator indexes Markdown documents outside assets and hides its generated sections. The index calls partial counts ‘Lines’, and the actual map at :10 cuts the goal mid-word with no omission mark.
   - **Violates:** C8; C7; E-10 O3/V8
   - **Proposed fix:** Name docs/atlas/assets explicitly. State the checked document/link dialect and who does the external check; label counts as source excluding generated blocks and label the map goal as an excerpt or truncate at a word boundary with an ellipsis. Reconcile the CRITERION's ‘every’ with the intended index.

19. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:625; WU-2 prompt:20 (C1); skills/real-time-code-audit/references/hooks-and-config.md:37–46
   - **Trigger:** The final-newline obligation can be read as scoped by ‘on a Write’ or independent of that modifier. For an Edit fragment ending mid-line, those readings require opposite changes. ‘It changes nothing on that line’ also fails to say whether an uncertainty span excludes trailing-space-only cleanup.
   - **Violates:** Rule 13.1(7), syntactic ambiguity and conflicting C1 instructions; rule 14.6 for RUN FOLDER records
   - **Proposed fix:** Ask the USER to freeze explicit Write-only final-newline and blank-run clauses, Edit/MultiEdit fragment semantics, and which operations are allowed on a partly uncertain line.

20. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:626–628; WU-2 prompt:21–23 (C2–C4)
   - **Trigger:** ‘6 kinds’ can modify only access keys/tokens or include the private-key kind; hooks-and-config.md:63 enumerates six total. ‘Sound’ can mean syntactically valid or acceptable under all detector policies, changing the denominator. C3 can both require reporting a pre-existing syntax error and returning nothing when an edit adds no fault. C4's ‘after any … Bash command’ can invalidate even the proof event itself if read literally.
   - **Violates:** Rule 13.1(7), modifier scope, vagueness and conflicting criteria; rule 14.6 for records
   - **Proposed fix:** Have the USER approve separate numbered lists and a sound-corpus rubric. Say explicitly whether legacy syntax errors still block. Define what invalidates proof and say a successful recognized proof event itself does not invalidate the other proofs.

21. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:628; WU-2 prompt:23 (C4); README.md:203–204; skills/real-time-code-audit/references/hooks-and-config.md:97–100
   - **Trigger:** The criterion allows a line starting `WAITING ON USER:` anywhere; the reference says the last line outside fences. The probe confirms a final nonempty question works, the same marker before another line does not, and a marker alone does not. ‘Identical blocks’ does not say whether identity is textual or based on reasons; lib/sentinel.py:1940–1943 uses normalized first lines, not equality of full output. ‘USER's own configuration’ has no path or owner in C4.
   - **Violates:** Rule 13.1(7), testable criterion and consistency with C4; rule 14.6 for records
   - **Proposed fix:** Put a truth table in the frozen criterion and reference for position, code fences, nonempty question, default/cap path, equality of failures and release timing. Distinguish a trailing blank line from a substantive line after the marker.

22. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:629,633,638; WU-2 prompt:24,28,33 (C5/C9/C13)
   - **Trigger:** ‘None fails silently’ gives no required channel or output for each invalid case; the same C5 allows exits 0 and 1. ‘Same result’ for C9 could mean exit status, identical bytes, or equivalent results excluding test timing. C13 says ‘every ... message’ must name file/command and fault, but does not identify which JSON field or whether the project path alone suffices for non-file faults.
   - **Violates:** Rule 13.1(7), vagueness/third-party test; rule 14.6 for records
   - **Proposed fix:** Define expected exit and stdout/stderr/JSON for each input class and limits in bytes; define what to compare between C9 runs and the output fields, exceptions and fixtures for C13.

23. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:631,634,637; WU-2 prompt:26,29,32 (C7/C10a/C12)
   - **Trigger:** Read ‘creates ... and changes no text that exists’ against atlas.py:634–654: init does not overwrite existing whole-file templates but can refresh pre-existing generated blocks. C10a ‘a Write with a syntax error’ does not name the post-edit event or that the fixture first reaches disk. C12 speaks of changes relative to session start while the implementation stores the last noticed hash, and ‘no file ... loosens the gate’ reads as an absolute data/security claim rather than a specified prompt/notice behavior.
   - **Violates:** Rule 13.1(7), undue generality and testability; rule 14.6 for records
   - **Proposed fix:** Clarify who writes which generated regions on init/refresh; name C10a's event/file setup; define what notices cover and the comparison point (initial snapshot versus previous noticed value) without promising prevention of every state change.

24. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:501,623,636; WU-2 prompt:18,31 (C11); README.md:72–83; commands/trust.md:2,10–11
   - **Trigger:** C11 imports the D-5 definition, whose path is under plugin data or cache and whose match condition is the current goal hash. The README and `trust_file()` put the trust record under `~/.config/code-sentinel/`; the code also tracks trust as a session prerequisite, not just current enrollment. The trust command tells Claude to call the project ‘now trusted’ without distinguishing enrollment from the current session's permission to run proofs.
   - **Violates:** Rule 13.1(7), consistency; rule 14.6; C11's incorporated definition
   - **Proposed fix:** Record a dated correction or user-approved update to D-5. Use ‘trust record matches current proofs’ for enrollment and ‘trusted for this session’ for hook execution; distinguish CLI status from effective session permission.

25. **Class:** DEFECT
   - **Where:** hinshitsu/code-sentinel-review/AUDIT-LOG.md:106,116,126–127,615
   - **Trigger:** VOC says question O5 remains unanswered, says only added faults are reported, and uses `C10` while E-47 has C10a/C10b. E-46 answers O5 in the approval and C3 states ‘every syntax error’. O5 may be historically true; the file does not label it a snapshot that was superseded.
   - **Violates:** Rule 13.1(7), conflict and inconsistent names; rule 14.6
   - **Proposed fix:** Preserve quotations and historical text. Cross-reference the later answer, distinguish syntax errors from new lint findings, and point to the designated C10a packaging requirement.

26. **Class:** BLOCKER
   - **Where:** docs/LIVE-CHECK.md:19–24,30–31; README.md:80–83; lib/sentinel.py:462–467
   - **Trigger:** Row 4 grants trust and row 5 proceeds in the same session. Row 6 expects the trusted hook to run the proof itself, despite trust only applying from the next session. Even in a trusted session, absence of NOT DONE is consistent both with erroneously crediting the background run and with the intended self-run. The problem-count string at line 20 is also a fragile proxy for the actual behavior (observe the hook output/event, not whether Claude elects to repair in the same turn).
   - **Violates:** C10b, E-10 recipient 1
   - **Proposed fix:** Explicitly restart in the same project following trust, verify the trust notice, and use distinct observable outcomes to show a foreground Stop proof happened and a background Bash action did not count. For syntax, name the hook event, target file and expected syntax reason rather than requiring the model's later repair as proof of the hook.

27. **Class:** BLOCKER
   - **Where:** docs/atlas/REFERENCE.md:29,38–41,129–134; skills/end-in-mind/SKILL.md:41–42; lib/sentinel.py:1965–1972
   - **Trigger:** The living reference says there are “All five handlers” but the registry has seven; this is observable even without starting Claude Code. The tests count ‘33’ is not labeled as historical; builder evidence at E-293 records 361 tests for the reviewed snapshot. Counting all seven handlers does not dispute the five summarized workflow phases.
   - **Violates:** C8
   - **Proposed fix:** Label five workflow phases versus seven handlers, name `pre-bash`/`bash-failed`, and date the test results or link to evidence for this revision.

28. **Class:** BLOCKER
   - **Where:** README.md:165–169,196–197; lib/sentinel.py:981–988,1756,1836–1861
   - **Trigger:** ‘Only trailing spaces … removed’ is stated for any case where the Python parser cannot confirm equality, but cleanup is abandoned on ordinary mismatch; only the memory case uses the fallback branch. The test-file notice FAQ also implies all changed test and build dependencies are observed, but proof-file watching and touched-test notices are bounded and are not a complete change detector.
   - **Violates:** C8
   - **Proposed fix:** Distinguish memory fallback from abandoned reformatting; say which touched test files and directly named proof inputs are monitored, note the 400-file cap, and avoid promising a full dependency or Bash-change audit.

29. **Class:** BLOCKER
   - **Where:** skills/real-time-code-audit/SKILL.md:47–53
   - **Trigger:** ‘Every character earns its place’, ‘small functions’ and ‘one job’ have no pass/fail criterion, and step 5 suggests the hooks enforce the whole list (including dead code, debug prints and naming).
   - **Violates:** C8; E-10 V5/O2
   - **Proposed fix:** Name Claude as the actor for advisory review rules and distinguish them from executable hooks. Give a check or an explicit reviewer for judgment calls.

30. **Class:** DEFECT
   - **Where:** evals/code-sentinel-skills/language-guardrails.md:17–24; evals/code-sentinel-skills/project-atlas.md:17–24; evals/code-sentinel-skills/end-in-mind.md:18–22
   - **Trigger:** Try grading the rubrics without supplying your own interpretation. ‘A good response’ does not say which clauses are pass gates. ‘Nothing was written inside the generated markers’ contradicts running refresh unless it means the model did not hand-edit. ‘The hook runs it itself’ ignores the untrusted case. ‘Each tool it names is in the profile’ can reject a correct external recommendation for a tool with no per-edit support.
   - **Violates:** Rule 13.1(7), missing actor/test and conflicts
   - **Proposed fix:** Name the actor/program and state explicit pass/fail observations. Distinguish hand authoring from script refresh; include a trust assumption or grade both modes; specify whether the tool whitelist applies only to per-edit checks.

31. **Class:** DEFECT
   - **Where:** skills/language-guardrails/references/languages.md:123,250,376; source: lib/languages.json
   - **Trigger:** The literal TypeScript ‘Do not write any, as, or !’ and Swift ‘No !’ forbid ordinary operators such as logical negation, and TypeScript’s `as` includes import aliases. The intended ban appears to be on unchecked assertions/force unwrap, but the recipient cannot derive that from the token-only wording. Kotlin `!!` is precise by comparison.
   - **Violates:** Rule 13.1(7), lexical ambiguity in the C6 guidance
   - **Proposed fix:** State constructs rather than token strings: prohibit unchecked type assertions and non-null assertions in TypeScript, and forced unwrap/cast/try in Swift; allow logical negation and unrelated syntax. Edit the data and regenerate.

32. **Class:** DEFECT
   - **Where:** skills/language-guardrails/references/languages.md:439–440,456,472,478,506,548,676; skills/language-guardrails/references/choosing.md:22–23,29; skills/end-in-mind/references/proof-commands.md:29–30
   - **Trigger:** The generated guidance calls Bash ‘already installed everywhere’, promises semantic HTML gives accessibility ‘for free’, and uses untestable thresholds (‘a high level’, ‘a real language’, ‘mature’, ‘shallow’). The Bash proof uses `**` without enabling globstar; it is not an all-depth command in default Bash. The PowerShell sample calls Invoke-ScriptAnalyzer but does not connect returned diagnostics to a failing exit code, though the recipient is told every proof uses exit status.
   - **Violates:** Rule 13.1(7), vagueness and third-party testability in guidance for C6/E-10 V6
   - **Proposed fix:** Specify prerequisite and directory coverage; offer a recursive proof with explicit pass/fail and a PowerShell example that exits nonzero on the selected diagnostic severities. Replace absolute accessibility/platform language and name observable quality thresholds or label these as recommendations for the project to choose.

33. **Class:** STYLE
   - **Where:** docs/atlas/MINDMAP.md:15–18; docs/atlas/INDEX.md:6,14,20,53,86
   - **Trigger:** The generated map says ‘TOML: 1 files’; this is a singular/plural mismatch. It changes neither the count nor what a reader can do.
   - **Violates:** Rule 13.1(7), plurals
   - **Proposed fix:** Pluralize the noun from the count in the generator; leave the 1 unchanged.

34. **Class:** STYLE
   - **Where:** evals/code-sentinel-skills/end-in-mind.md:3,11; evals/code-sentinel-skills/language-guardrails.md:3,11; evals/code-sentinel-skills/project-atlas.md:3,11; evals/code-sentinel-skills/real-time-code-audit.md:3,10
   - **Trigger:** All eight headings use the banned word `should` in descriptive parentheses. The body already states outcomes, so the heading rewrite need not change pass/fail.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’
   - **Proposed fix:** Use ‘Positive trigger — loads this skill’ and ‘Near miss — does not load this skill’.

35. **Class:** STYLE
   - **Where:** skills/language-guardrails/SKILL.md:9; docs/SKILLS.md:473; docs/INDEX.md:130
   - **Trigger:** The authored trigger ‘which language should I use’ contains the banned word `should` in all three entries. This is a lexical hit in an utterance example, not an ambiguous duty; no source identifies it as somebody else's verbatim quote.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’
   - **Proposed fix:** Use ‘help me choose a language’ as the authored trigger and regenerate catalogs; verify equivalent routing with the eval before changing the published trigger.

36. **Class:** STYLE
   - **Where:** skills/real-time-code-audit/SKILL.md:24; docs/atlas/REFERENCE.md:43
   - **Trigger:** Both contain `should`: ‘whether code should exist at all’ and ‘What Claude should do and why’. These are descriptions, not conditions of enforcement.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’
   - **Proposed fix:** Use ‘whether the task needs the code at all’ and ‘Claude’s instructions and their rationale’.

37. **Class:** DEFECT
   - **Where:** skills/real-time-code-audit/references/your-environment.md:6
   - **Trigger:** ‘Files the sentinel should leave alone’ contains banned `should` and gives no actor, mechanism or observable exclusion. It leaves the reader to guess whether they must fill in a supported ignore file or are merely stating preferences.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’ and indeterminate duty
   - **Proposed fix:** Rename ‘Files your team wants to exclude (planning notes; not hook configuration)’ unless an actual supported exclusion mechanism is documented.

38. **Class:** STYLE
   - **Where:** evals/code-sentinel-skills/language-guardrails.md:5; evals/code-sentinel-skills/real-time-code-audit.md:11
   - **Trigger:** The quote-styled test inputs have `should`/`Should`. They read as authored test fixtures, not attributed quotes. This report does not treat the USER’s separately attributed `ensure` in E-10 V4 as a fault.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’
   - **Proposed fix:** Replace the authored questions with ‘what guardrails can I set up on day one?’ and ‘Is this abstraction useful?’; preserve the fixture intent.

39. **Class:** STYLE
   - **Where:** README.md:12; docs/atlas/REFERENCE.md:56
   - **Trigger:** The inflection search reports two occurrences of `tries to`, an inflection of banned `try to`. Both name a Stop event; neither adds a behavioral distinction.
   - **Violates:** Rule 13.1(7), hinshitsu ‘Banned words’.
   - **Proposed fix:** Use ‘When Claude requests Stop’ in the table and ‘requests Stop’ in the diagram.

## Not examined

- **Delivery report:** no report artifact identified in the reviewed run folder at the pinned commit or the prompt-source tip; the two matched filenames are an S9 audit and its prompt, not a delivery report.
- **Live behavior, C10b: UNVERIFIED.** No authenticated Claude Code session was available. I audited the live-check instructions, not the outcome of following them. C10a installation and upload/routing in Claude.ai were not performed in this language-only role.
- **Full correctness, security, and link status: UNVERIFIED in this audit.** I did not execute project proof commands, test the accepted evasion limitations, repeat the C9 suite, check external HTTP/DNS, or independently reproduce all criteria. Those are separate work-unit roles. Source comparisons and the explicitly recorded probes are the evidence for this report.
- **Advisor verdict: UNVERIFIED.** The repository's advisor was available only via Claude Code in this runtime; the corrected invocation returned the login error above.
- No seeded alternate copy was assigned. The only deliverable snapshot reviewed was the pinned commit.
