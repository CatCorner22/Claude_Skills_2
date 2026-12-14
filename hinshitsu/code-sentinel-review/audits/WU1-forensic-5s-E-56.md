identifier: devin-e47f8aacc90d4948b52a2334e230fa96 (Devin session ID)

**Deviation from the requested form:** the attached file is the whole report (87 KB). This message holds the same report, except that the word-for-word scope and the complete command outputs under `## Examined` are in the attachment only, because they are too long to send as chat text.

# Forensic (5S) audit — WU-1, code-sentinel-skills

Commit checked out: `630689a16282e3423167c5124ed6a885521962ea`. Scratch folder outside the checkout; `git status --short` printed nothing at the end. Nothing pushed, no pull request.

Versions: Python 3.12.16, ruff 0.17.7, PyYAML 6.0.4.

## Scope received

In the attachment, quoted from `hinshitsu/code-sentinel-review/prompts/S7-WU1-forensic-5s.md`. I compared its first 600 and last 700 bytes with the message I received; I did not diff the middle byte for byte.

## Examined

Files, all under `plugins/code-sentinel-skills/`:

| File | Lines |
|---|---|
| `lib/sentinel.py` | 1–835 |
| `lib/languages.json` | 1–1395, and every profile field counted by script |
| `hooks/hooks.json` | 1–18 |
| `.claude-plugin/plugin.json` | 1–6 |
| `commands/trust.md` | 1–12 |
| `commands/untrust.md` | 1–10 |
| `skills/project-atlas/scripts/atlas.py` | 1–236 |
| `tests/test_sentinel.py` | 1–593 |
| `README.md` | line 36, plus all links |
| `skills/project-atlas/SKILL.md` | 30–40, plus all links |
| `skills/language-guardrails/references/languages.md` | whole file by `diff`; lines 194, 780 |
| 13 other documents | links and URLs only |
| `GLOSSARY.md` | 53–59, 67 |

Commands (complete output of each is in the attachment, items 1–13):

- `python3 tests/test_sentinel.py`: 54 tests, exit 0, 2 times on 3.12 and once on 3.11; exit 1 on 3.10 and 3.9.
- `ruff check plugins/code-sentinel-skills`: `All checks passed!`
- Extended ruff run: 29 lines, each read.
- `vulture`: `QUOTE`, plus 8 test classes that are not dead.
- `langs_audit.py`: 29 profiles, no empty field.
- `langs --markdown | diff - languages.md`: exit 0.
- Grep for TODO, FIXME, XXX, HACK, `pdb`, `breakpoint(`: no match.
- Trigger scripts A–F, a trust/untrust run, a rustfmt edition check.
- Reference count per tracked file.
- Link check: 16 documents, 64 relative links, 102 outside URLs.

Link-check result (C8):

- **Relative links:** 63 of 64 resolve. The 1 miss, `skills/project-atlas/SKILL.md:37 -> assets/login-fixed.png`, is an example inside an inline code span, not a link. Not reported.
- **Outside URLs:** 0 answered 404 or 410; 0 hosts failed to resolve. 100 answered 200. The W3 WCAG quick reference answered 403 to Python and 200 to `curl`.
- **UNVERIFIED:** `https://www.gnu.org/software/bash/manual/bash.html`. The host resolves, but this machine cannot connect to it (timeout, 4 attempts). The Wayback Machine holds a status-200 capture dated 2026-12-10.

No heading `Accepted by the USER — do not report` is in the scope. No browser page was opened.

## Findings

### 1. A sound atlas with a nested or indented code fence fails `atlas.py check`

- **Class:** BLOCKER (glossary (a): fails C7).
- **Where:** `skills/project-atlas/scripts/atlas.py:25`, the `FENCE` regular expression.
- **Trigger:** Trigger E. In a fresh git folder run `atlas.py init .`. Append to `docs/atlas/REFERENCE.md` a 4-backtick fence holding a 3-backtick fence with `[a](nope-nested.md)`, and a list item with a 3-space-indented fence holding `[b](nope-indented.md) [^nofoot]`. `atlas.py check .` prints `REFERENCE.md: footnote [^nofoot] is used but never defined`, `REFERENCE.md:31: broken link -> nope-nested.md`, `REFERENCE.md:38: broken link -> nope-indented.md`, exit 1. `refresh` also exits 1, so the `stop` hook would block (`lib/sentinel.py:730–732`).
- **Violates:** C7 ("exits 0 otherwise").
- **Proposed fix:** Replace the regular expression with a line scanner: an opening fence is up to 3 spaces, then 3 or more of 1 fence character; it closes only on a line with the same character, at least as many, and nothing else. Add a test with the trigger text.

### 2. The R profile advertises `.Rmd`, and no `.Rmd` file ever gets the profile

- **Class:** BLOCKER (glossary (a): a sentence in a C8 file is false; C1 cleanup does not happen for a file type the plugin says it covers).
- **Where:** `lib/languages.json:1193–1195`; `lib/sentinel.py:68–70` (lowercased suffix compared with the raw list); `skills/language-guardrails/references/languages.md:780`.
- **Trigger:** Trigger A. A `pre-edit` Write of `x <- 1   \n` to `a.Rmd` prints nothing; the same Write to `a.R` and `a.r` returns `updatedInput` with `x <- 1\n`. `sentinel.language("a.Rmd")` returns `None`. `.R` is a dead entry for the same reason.
- **Violates:** C8, and C1 for that file type.
- **Proposed fix:** Remove `.R` and `.Rmd` from the profile and regenerate `languages.md`. If R Markdown must be covered, add `.rmd` to the Markdown profile. Add a test that every `exts` entry is lowercase and maps back to its own profile.

### 3. A linter or syntax tool that times out is treated as "no finding", with no message

- **Class:** DEFECT. C5 says no hook "fails silently", but its listed cases do not name a hung tool, so I do not class it BLOCKER; the ORCHESTRATOR may read C5 or C3 more strictly.
- **Where:** `lib/sentinel.py:417–438` (`run` returns `(None, "timed out …")`), `489–514` (`check_file` tests `if code:`), and the same pattern for the atlas refresh at `730–731`.
- **Trigger:** Trigger F. With a `shellcheck` on PATH that sleeps 60 seconds, `post-edit` for `a.sh` holding `echo $1` runs 20.179 s, exits 0 and prints nothing; `status` then shows `0 with open findings`.
- **Violates:** C5 first sentence; C3 for the check that never ran.
- **Proposed fix:** In `check_file`, tell a timeout apart from `tool not found` and return a `systemMessage` such as `[code-sentinel] shellcheck timed out after 20s on a.sh; lint was not checked. Run it yourself.` Do the same for the atlas refresh. Add a test with a sleeping fake tool.

### 4. The test suite fails on Python 3.9 and 3.10, which the README says are supported

- **Class:** FRAGILITY (change: a machine whose `python3` is older than 3.11).
- **Where:** `tests/test_sentinel.py:275–281`, sub-test `a.toml`; `lib/sentinel.py:451–452`; `README.md:36`.
- **Trigger:** `python3.10 tests/test_sentinel.py` and `python3.9 tests/test_sentinel.py`: `ERROR … (name='a.toml') … TypeError: 'NoneType' object is not subscriptable`, `FAILED (errors=1)`, exit 1. The README does state "3.11 for TOML checks"; the test is not guarded.
- **Violates:** C9 on such a machine.
- **Proposed fix:** Skip the TOML sub-test below 3.11, and the YAML one when PyYAML is absent, with `self.skipTest` and the reason.

### 5. `atlas.py` crashes with a traceback when `git` is not on PATH

- **Class:** FRAGILITY (change: a machine or container without git).
- **Where:** `skills/project-atlas/scripts/atlas.py:77–84`, `project_files`.
- **Trigger:** Trigger B. `PATH=/nonexistent python3 atlas.py check <folder>` ends `FileNotFoundError: [Errno 2] No such file or directory: 'git'`, exit 1.
- **Violates:** C7 ("exits 0 otherwise") on such a machine.
- **Proposed fix:** Wrap the call in `try/except OSError` and fall through to the existing `rglob` branch. Add a test that patches `subprocess.run` to raise `FileNotFoundError`.

### 6. The Rust formatter hardcodes `--edition 2021`

- **Class:** FRAGILITY (change: a project whose `Cargo.toml` sets another edition).
- **Where:** `lib/languages.json:365–369`.
- **Trigger:** A file that `rustfmt --edition 2024 --check` wants as `use m::{x2, x10};` passes `rustfmt --edition 2021 --check` as `use m::{x10, x2};`. In a trusted edition-2024 crate the stop-time formatter would rewrite a correct file into a form `cargo fmt --check` rejects. Shown with rustfmt 1.11.0 directly, not through the `stop` hook.
- **Violates:** No CRITERION; the scope's "hardcoded values".
- **Proposed fix:** Run `cargo fmt -- {file}` when `Cargo.toml` exists, or read `edition` from `Cargo.toml`.

### 7. Dead names in `lib/sentinel.py`

- **Class:** STYLE.
- **Where:** `lib/sentinel.py:42` (`QUOTE`) and `lib/sentinel.py:104` (`"tree": None` in the blank session state).
- **Trigger:** `grep -n -w -E 'QUOTE|"tree"' lib/sentinel.py` prints only lines 42 and 104; vulture reports `unused variable 'QUOTE'`.
- **Violates:** The scope's "dead code, unused … variables".
- **Proposed fix:** Delete both.

### 8. `new_texts(tool, ti)` never uses `tool`

- **Class:** STYLE.
- **Where:** `lib/sentinel.py:575–580`.
- **Trigger:** The extended ruff run prints `sentinel.py:575:15: ARG001 Unused function parameter: tool`. This helper is not called through the hooks' shared signature.
- **Violates:** The scope's "unused … variables".
- **Proposed fix:** Drop the parameter and update its callers.

### 9. The stop message labels every atlas failure "has broken links or footnotes"

- **Class:** STYLE (the real cause follows on the next line).
- **Where:** `lib/sentinel.py:732`.
- **Trigger:** Trigger D. Delete the `<!-- atlas:begin index -->` line from `docs/atlas/INDEX.md` and run `stop`; the reason reads `project atlas (docs/atlas) has broken links or footnotes:` followed by `missing <!-- atlas:begin index --> block; restore it or re-run init`.
- **Violates:** The scope's "names that do not match what the thing does".
- **Proposed fix:** Change the label to `project atlas (docs/atlas) check failed:`.

### 10. The `verify:` pattern exists as 2 copies

- **Class:** STYLE (identical today; `tests/test_sentinel.py:441–448` compares both readers).
- **Where:** `lib/sentinel.py:175–176` and `skills/project-atlas/scripts/atlas.py:105–106`.
- **Trigger:** `grep -n 'verify:'` on both files prints the same regular expression, each followed by the same `not c.startswith("<")` filter.
- **Violates:** The scope's "copy-paste drift" (risk only; no drift observed).
- **Proposed fix:** Keep the copy, since `atlas.py` must run when copied out of the plugin, and add a comment at each place naming the other and the test.

Checked and found clean: no TODO, FIXME, XXX, HACK, `pdb` or `breakpoint(`; no sample or placeholder data in `languages.json`; no duplicate extension across profiles; every language name in the scanner tables is a profile key; `languages.md` equals `langs --markdown`; the `stop` budget (560 s) is 40 s below its timeout (600 s); every tracked plugin file is named by another file or loaded by Claude Code by convention.

## Not examined

- **C1–C5, C11, C12, C14 beyond my triggers:** other roles' checks; I ran the test suite and 6 triggers only.
- **C8 sentence-by-sentence truth:** the framework-drift auditor's check.
- **GNU Bash manual URL live status:** UNVERIFIED, this machine cannot connect to www.gnu.org.
- **`claude plugin validate`, `bash scripts/validate.sh`, `python3 scripts/gen-catalog.py`:** not in my role's scope; not run.
- **C10a, C10b:** no Claude login here.
- **Python 3.8:** not installed here.
- **Linters and formatters absent here** (all in `languages.json` except `ruff`, `node`, `rustfmt`): command lines read, not executed.
- **Findings 5 and 6 through the `stop` hook:** shown at script and tool level only.
- **The RUN FOLDER** other than `GLOSSARY.md` lines 53–67 and the scope file.
