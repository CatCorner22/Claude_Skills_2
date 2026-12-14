# Goal

<One sentence: the end state, in terms a user can observe.>

## Deliverable

<The thing you hand over: a file, a command, a page, a PR.>

## Done when

- <A check a stranger can run and see pass or fail.>

## Proof

Every command must exit 0. A trusted Claude Code Stop can run each command within its time budget.
In an untrusted session, Claude runs each command with Bash under normal tool permissions; the
hooks do not run the project's proof commands. A foreground Bash run counts only when its trimmed command
matches a `verify:` line, its cwd is the governing project, and the response has no failure signal.

- verify: `<test command>`
- verify: `<lint or type-check command>`

## Out of scope

- <What this work will not touch.>

## Forest

<How this piece fits the whole: what calls it, what it calls, what must not break.>
