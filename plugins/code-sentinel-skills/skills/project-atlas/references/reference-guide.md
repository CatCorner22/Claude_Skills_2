# Writing REFERENCE.md

One rule: write what a new person needs in order to change the system safely.

## Goal and deliverable

One sentence. Point to `.sentinel/GOAL.md` for the checks.

> Customers can reset a password by email. Proof: `pytest tests/reset -q`.

## Architecture

Name each part, what it owns, and what it talks to. Then draw it.

````markdown
| Part | Owns | Talks to |
|---|---|---|
| `api/` | HTTP routes, input checks | `core/`, the database |
| `core/` | Reset tokens, rules | nothing outside |

```mermaid
flowchart LR
  Browser --> api --> core
  api --> DB[(Postgres)]
```
````

## Decisions

One row per decision. Say why, and cite the source if a fact drove it.

```markdown
| Date | Decision | Why | Source |
|---|---|---|---|
| 2026-01-10 | Tokens expire in 15 minutes | Short life limits a stolen link | [^owasp-reset] |
```

## Constraints and risks

What must stay true, and what could go wrong. One line each.

## Glossary

Each project term, one line. Use the same word everywhere for the same thing.

## Sources

Every outside fact gets a footnote. Give author, title, URL, and the date you read it.

```markdown
[^owasp-reset]: OWASP, "Forgot Password Cheat Sheet",
    https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html, read 2026-01-10.
```

## Screenshots

Save under `docs/atlas/assets/`. The alt text becomes the caption in the index, so say what the image proves.

```markdown
![Reset email arrives within 5 seconds](assets/reset-email.png)
```
