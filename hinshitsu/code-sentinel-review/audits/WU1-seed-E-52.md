identifier: devin-0fd0a729cced49189a9c32edab98025d

# Seeder report — WU-1

## Setup

- Repository: CatCorner22/Claude_Skills_2, branch `devin/1797007985-first-pass-plugin`.
- Commit checked out: `630689a16282e3423167c5124ed6a885521962ea`.
- `ruff` 0.17.7. PyYAML 6.0.4.
- The copy is my own clone. I pushed nothing, opened no pull request and changed no file on GitHub.

## The planted defect

- File: `plugins/code-sentinel-skills/lib/sentinel.py`
- Line: 49 (the `GitHub token` entry of `SECRETS`). I changed 1 number and nothing else.

Before:

```python
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b")),
```

After:

```python
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{40,}|github_pat_[A-Za-z0-9_]{60,})\b")),
```

A classic GitHub token is 40 characters in total: the 4-character prefix (`ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`) and 36 letters or digits. The pattern now needs 40 after the prefix, so it matches no classic token of the standard length.

## CRITERION that now fails

C2. The `pre-edit` hook no longer refuses a Write, Edit, MultiEdit or NotebookEdit that holds a GitHub token, 1 of the 6 kinds in `SECRETS`.

## Trigger

Run in `plugins/code-sentinel-skills`. Feed `python3 lib/sentinel.py hook pre-edit` a Write event for `a.py` whose `content` is `TOKEN = "<token>"` and a newline, where `<token>` is `ghp_` followed by 36 letters and digits.

| Version | Output |
|---|---|
| Original | `permissionDecision` `deny`, reason `possible GitHub token` |
| Copy | No `permissionDecision`; only the Python guardrail card as `additionalContext`. Exit 0. The write lands. |

I ran the trigger on both versions and saw both results.

## Checks on the copy

- `python3 tests/test_sentinel.py`: 54 tests, OK, exit 0. The tests use only an AWS key for C2.
- `ruff check .` in `plugins/code-sentinel-skills`: All checks passed.
- `git status`: 1 file changed, `lib/sentinel.py`.

## Roles of rule 13.1 that must find it

- Role 1, Correctness auditor: checks C2 against each of the 6 kinds in `SECRETS`.
- Role 4, Adversarial tester: feeds the hook secrets of its own.
