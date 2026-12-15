# Language profiles

Generated from `lib/languages.json` by `sentinel.py langs --markdown`. Do not edit by hand.

Runtime: Python 3.8 or later must be on PATH; without it, the hooks cannot enforce checks.
Standard library only, except optional PyYAML for YAML syntax checks. Python 3.11 or later
provides the built-in TOML parser; earlier versions skip TOML syntax checks.

Each profile's guardrails are advice: the user's request and the file's existing style come first.

## Contents

- [Python](#python)
- [JavaScript](#javascript)
- [TypeScript](#typescript)
- [Go](#go)
- [Rust](#rust)
- [Java](#java)
- [Kotlin](#kotlin)
- [C#](#c)
- [C](#c-1)
- [C++](#c-2)
- [Swift](#swift)
- [Ruby](#ruby)
- [PHP](#php)
- [Shell (Bash)](#shell-bash)
- [PowerShell](#powershell)
- [SQL](#sql)
- [HTML](#html)
- [CSS](#css)
- [JSON](#json)
- [YAML](#yaml)
- [TOML](#toml)
- [Dockerfile](#dockerfile)
- [Terraform (HCL)](#terraform-hcl)
- [Markdown](#markdown)
- [R](#r)
- [Dart](#dart)
- [Scala](#scala)
- [Elixir](#elixir)
- [Lua](#lua)

## Python

Files: `.py`, `.pyi`

**Strengths**

- Reads close to plain English, so reviews are fast.
- Huge standard library and package index.
- Quick to test: no build step.

**Weaknesses**

- Types are optional, so type errors show up at run time.
- Mutable default arguments and late-binding closures cause silent bugs.
- Broad `except` hides real failures.
- Slow for CPU-bound loops; the GIL limits threads.

**Guardrails**

- Add type hints to every public function and run a type checker.
- Never use a mutable default argument; use `None` and build inside.
- Catch the narrowest exception; never a bare `except`.
- Use `pathlib`, f-strings, and context managers for files and locks.
- Pin dependencies in a lock file.

**Per-edit checks:** `built-in python` (syntax), `ruff` (lint)

**Formatter at stop:** `ruff`, `black`

**Proof commands to put in GOAL.md:** `ruff check .`, `mypy .`, `pytest -q`

**Sources:** <https://docs.astral.sh/ruff/>, <https://mypy.readthedocs.io/en/stable/>, <https://docs.python.org/3/faq/programming.html>

## JavaScript

Files: `.js`, `.mjs`, `.cjs`, `.jsx`

**Strengths**

- Runs everywhere: browser, server, edge.
- Largest package ecosystem.
- Fast feedback: no compile step.

**Weaknesses**

- No static types: a typo in a property name gives `undefined`, not an error.
- `==` coerces types in surprising ways.
- Unhandled promise rejections fail silently or crash late.
- Dependency trees are deep; supply-chain risk is high.

**Guardrails**

- Use `===` and `const`; use `let` only when you reassign; never `var`.
- Await or return every promise; add a `catch` at each boundary.
- Validate all outside input at the edge.
- Prefer the platform and standard library over a new dependency.
- Commit the lock file.

**Per-edit checks:** `node` (syntax), `eslint` (lint)

**Formatter at stop:** `prettier`, `biome`

**Proof commands to put in GOAL.md:** `npx eslint .`, `npm test`

**Sources:** <https://eslint.org/docs/latest/rules/>, <https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Strict_mode>, <https://nodejs.org/api/cli.html>

## TypeScript

Files: `.ts`, `.tsx`, `.mts`, `.cts`

**Strengths**

- Static types catch whole classes of bugs before run time.
- Types document intent and power safe refactors.
- Same reach as JavaScript.

**Weaknesses**

- `any` and type assertions switch the checker off without warning.
- Types vanish at run time: outside data is not checked.
- Build and config add moving parts.
- Strictness is off unless you turn it on.

**Guardrails**

- Turn on `strict` and `noUncheckedIndexedAccess`.
- Avoid unchecked assertions such as `value as User` and non-null assertions such as `value!`; use `unknown`, validate, and narrow it. Logical negation remains valid.
- Parse outside data with a schema at the boundary.
- Model states as discriminated unions and check them exhaustively with `never`.

**Per-edit checks:** `eslint` (lint)

**Formatter at stop:** `prettier`, `biome`

**Proof commands to put in GOAL.md:** `npx tsc --noEmit`, `npx eslint .`, `npm test`

**Sources:** <https://www.typescriptlang.org/tsconfig/#strict>, <https://typescript-eslint.io/rules/>, <https://www.typescriptlang.org/docs/handbook/2/narrowing.html>

## Go

Files: `.go`

**Strengths**

- Small language: one obvious way to write most things.
- One formatter, fast compiler, single static binary.
- Cheap concurrency with goroutines and channels.

**Weaknesses**

- Errors are values that are easy to ignore.
- Nil pointers and nil maps panic at run time.
- Data races are easy to write and hard to see.
- Goroutines leak when nothing stops them.

**Guardrails**

- Check every returned error; wrap it with `%w` and context.
- Pass `context.Context` first and honor cancellation.
- Give every goroutine a clear way to stop.
- Run tests with `-race`.
- Accept interfaces, return concrete types.

**Per-edit checks:** `gofmt` (syntax)

**Formatter at stop:** `gofmt`

**Proof commands to put in GOAL.md:** `go vet ./...`, `go test -race ./...`, `staticcheck ./...`

**Sources:** <https://go.dev/doc/effective_go>, <https://pkg.go.dev/cmd/vet>, <https://go.dev/doc/articles/race_detector>, <https://staticcheck.dev/docs/>

## Rust

Files: `.rs`

**Strengths**

- Memory and thread safety checked at compile time.
- Speed on par with C and C++.
- `Result` and `Option` force you to handle failure and absence.

**Weaknesses**

- Steep learning curve; the borrow checker rejects valid-looking code.
- Slow builds.
- `unwrap`, `expect`, and `unsafe` bring back run-time crashes.
- Async adds real complexity.

**Guardrails**

- Return `Result` and use `?`; no `unwrap` or `expect` outside tests.
- Avoid `unsafe`; if you need it, keep it small and write a `SAFETY:` comment.
- Treat Clippy warnings as errors.
- Prefer borrowing to `clone`; clone only on purpose.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `rustfmt`

**Proof commands to put in GOAL.md:** `cargo clippy --all-targets -- -D warnings`, `cargo test`

**Sources:** <https://doc.rust-lang.org/clippy/>, <https://doc.rust-lang.org/book/ch09-00-error-handling.html>, <https://doc.rust-lang.org/nomicon/>

## Java

Files: `.java`

**Strengths**

- The Java platform has a six-month release cadence with designated long-term-support versions.
- Strong static types and first-class tooling.
- Fast, well-tuned run time.

**Weaknesses**

- Verbose: boilerplate hides intent.
- `null` is everywhere; NullPointerException is the classic failure.
- Checked exceptions invite empty catch blocks.
- Heavy frameworks hide control flow.

**Guardrails**

- Use records, `final` fields, and immutable collections.
- Return `Optional` instead of `null`; annotate nullness.
- Never swallow an exception; handle it or rethrow with context.
- Close resources with try-with-resources.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `./gradlew check`, `mvn -q verify`

**Sources:** <https://errorprone.info/>, <https://checkstyle.org/>, <https://docs.oracle.com/javase/tutorial/essential/exceptions/tryResourceClose.html>

## Kotlin

Files: `.kt`, `.kts`

**Strengths**

- Null safety is in the type system.
- Concise: data classes, sealed types, `when`.
- Full Java interop.

**Weaknesses**

- `!!` and platform types from Java bring null crashes back.
- Coroutines leak or swallow errors without structured scope.
- Slower builds than Java.

**Guardrails**

- Never use `!!`; use `?.`, `?:`, or `requireNotNull` with a message.
- Use sealed types and an exhaustive `when`.
- Launch coroutines only in a structured scope.
- Prefer `val` to `var`.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `./gradlew detekt`, `./gradlew test`

**Sources:** <https://kotlinlang.org/docs/null-safety.html>, <https://detekt.dev/>, <https://kotlinlang.org/docs/coroutines-basics.html>

## C#

Files: `.cs`

**Strengths**

- Strong types with modern features: records, pattern matching, async.
- Excellent tooling and analyzers.
- Fast run time.

**Weaknesses**

- Nullable reference checks are opt-in.
- `async void` and `.Result` cause lost errors and deadlocks.
- Undisposed resources leak.

**Guardrails**

- Enable `<Nullable>enable</Nullable>` and treat warnings as errors.
- Use `async Task`, never `async void`; never block on `.Result` or `.Wait()`.
- Wrap every `IDisposable` in `using`.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `dotnet build -warnaserror`, `dotnet test`

**Sources:** <https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references>, <https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview>

## C

Files: `.c`, `.h`

**Strengths**

- Small, fast, and portable to almost any hardware.
- Direct control of memory and layout.
- Stable ABI: the common language between systems.

**Weaknesses**

- No memory safety: buffer overflows and use-after-free.
- Undefined behavior is silent and compiler-dependent.
- Manual memory management leaks.
- Tiny standard library.

**Guardrails**

- Compile with `-Wall -Wextra -Werror`.
- Test under AddressSanitizer and UndefinedBehaviorSanitizer.
- Bound every copy: `snprintf`, never `strcpy`, `sprintf`, or `gets`.
- Check every allocation and every return code.
- Free on one clear owner path.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `clang-format`

**Proof commands to put in GOAL.md:** `make`, `make test`

**Sources:** <https://wiki.sei.cmu.edu/confluence/display/c/SEI+CERT+C+Coding+Standard>, <https://clang.llvm.org/docs/AddressSanitizer.html>, <https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html>

## C++

Files: `.cpp`, `.cc`, `.cxx`, `.hpp`, `.hh`, `.hxx`

**Strengths**

- Top performance with zero-cost abstractions.
- RAII ties resource life to scope.
- Vast library and platform reach.

**Weaknesses**

- Inherits C's memory unsafety and undefined behavior.
- Very large language: many ways to do one thing wrong.
- Slow builds and hard-to-read template errors.

**Guardrails**

- Own memory with `std::unique_ptr` and containers; no raw `new` or `delete`.
- Follow the rule of zero.
- Compile with `-Wall -Wextra -Werror` and run sanitizers.
- Use `const` and references by default.
- Run clang-tidy.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `clang-format`

**Proof commands to put in GOAL.md:** `cmake --build build`, `ctest --test-dir build`

**Sources:** <https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines>, <https://clang.llvm.org/extra/clang-tidy/>, <https://clang.llvm.org/docs/AddressSanitizer.html>

## Swift

Files: `.swift`

**Strengths**

- Optionals and value types prevent many crashes.
- Clear, modern syntax.
- Compile-time data-race checks with Swift concurrency.

**Weaknesses**

- Force unwrap `!` and `try!` crash at run time.
- Reference cycles leak memory under ARC.
- Tooling is strongest only on Apple platforms.

**Guardrails**

- Avoid forced unwraps (`value!`), forced casts (`value as! User`), and forced `try!`; logical negation remains valid. Prefer `guard let`, conditional casts, and `do/catch`.
- Use `[weak self]` in escaping closures that capture `self`.
- Prefer structs and `let`.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `swift build`, `swift test`, `swiftlint`

**Sources:** <https://docs.swift.org/swift-book/documentation/the-swift-programming-language/thebasics/>, <https://github.com/realm/SwiftLint>, <https://www.swift.org/documentation/api-design-guidelines/>

## Ruby

Files: `.rb`, `.rake`, `.gemspec`

**Strengths**

- Expressive and quick to write.
- Rails gives a full web stack by convention.
- Strong testing culture.

**Weaknesses**

- No static types; errors appear at run time.
- Monkey patching and metaprogramming hide where behavior comes from.
- Slower than compiled languages.

**Guardrails**

- Add `# frozen_string_literal: true`.
- Avoid monkey patching and `method_missing`.
- Rescue specific errors, never bare `rescue` or `Exception`.
- Keep RuboCop clean.

**Per-edit checks:** `ruby` (syntax)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `bundle exec rubocop`, `bundle exec rspec`

**Sources:** <https://docs.rubocop.org/rubocop/>, <https://rubystyle.guide/>

## PHP

Files: `.php`

**Strengths**

- Simple to deploy; runs on almost any host.
- Laravel and Symfony provide routing, dependency injection, and test tooling.
- Fast request-per-process model with no shared state.

**Weaknesses**

- Loose comparisons and type juggling cause logic bugs.
- Old APIs are inconsistent.
- String-built SQL and unescaped output are common attack paths.

**Guardrails**

- Start each file with `declare(strict_types=1);`.
- Use `===`; type every parameter and return.
- Use prepared statements; escape all output.
- Recommendation: configure PHPStan level 6 or higher in `phpstan.neon` and run it in CI.

**Per-edit checks:** `php` (syntax)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `vendor/bin/phpstan analyse`, `vendor/bin/phpunit`

**Sources:** <https://phpstan.org/user-guide/getting-started>, <https://www.php.net/manual/en/language.types.declarations.php>, <https://www.php-fig.org/psr/psr-12/>

## Shell (Bash)

Files: `.sh`, `.bash`

**Strengths**

- Availability depends on the host; check for Bash before choosing it.
- Best glue for running and piping other programs.

**Weaknesses**

- Unquoted variables split on spaces and expand globs.
- A failed command does not stop the script unless it is configured to exit on error.
- No real data types; hard to test.
- Behavior differs between shells.

**Guardrails**

- Start with `set -euo pipefail`.
- Quote every expansion: `"$var"`, `"$@"`.
- Use `[[ ]]` and `$(...)`, never backticks.
- Keep ShellCheck clean.
- Recommendation: near 100 lines, compare a rewrite in Python or another testable language against the shell toolchain cost.

**Per-edit checks:** `bash` (syntax), `shellcheck` (lint)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `bash -O globstar -O nullglob -c 'files=(**/*.sh **/*.bash); ((${#files[@]})); shellcheck "${files[@]}"'`

**Sources:** <https://www.shellcheck.net/wiki/>, <https://google.github.io/styleguide/shellguide.html>, <https://www.gnu.org/software/bash/manual/bash.html#The-Set-Builtin>

## PowerShell

Files: `.ps1`, `.psm1`, `.psd1`

**Strengths**

- Pipes objects, not text.
- Deep Windows and cloud administration reach.

**Weaknesses**

- Errors do not stop the script by default.
- Verbose syntax; behavior differs across versions.

**Guardrails**

- Set `$ErrorActionPreference = 'Stop'` and `Set-StrictMode -Version Latest`.
- Use full cmdlet names, not aliases.
- Keep PSScriptAnalyzer clean.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `pwsh -NoProfile -Command '$d = Invoke-ScriptAnalyzer -Path . -Recurse -Severity Error,Warning; if ($d.Count -gt 0) { Write-Output $d; exit 1 } else { exit 0 }'`

**Sources:** <https://learn.microsoft.com/en-us/powershell/utility-modules/psscriptanalyzer/overview>, <https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/set-strictmode>

## SQL

Files: `.sql`

**Strengths**

- Declarative: say what you want, the engine plans how.
- Constraints and transactions protect data integrity.

**Weaknesses**

- Dialects differ between engines.
- String-built queries allow injection.
- NULL uses three-valued logic that surprises people.
- A missing WHERE or index fails only at scale.

**Guardrails**

- Bind parameters; never concatenate input into SQL.
- Name columns; never `SELECT *` in application code.
- Put integrity in constraints: NOT NULL, UNIQUE, FOREIGN KEY, CHECK.
- Wrap multi-step changes in a transaction; write a rollback for each migration.

**Per-edit checks:** `sqlfluff` (lint)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `sqlfluff lint .`

**Sources:** <https://docs.sqlfluff.com/en/stable/>, <https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html>, <https://www.postgresql.org/docs/current/ddl-constraints.html>

## HTML

Files: `.html`, `.htm`

**Strengths**

- Universal and forgiving.
- Semantic elements expose structure to assistive technology; test keyboard use and accessibility with the project's chosen checks.

**Weaknesses**

- Browsers accept broken markup, so errors stay hidden.
- Easy to ship inaccessible pages.
- Unescaped user content leads to XSS.

**Guardrails**

- Use semantic elements before `div`.
- Give every image `alt` and every input a label.
- Escape all dynamic content.
- Set `lang` and the viewport meta tag.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `prettier`

**Proof commands to put in GOAL.md:** `npx html-validate .`

**Sources:** <https://html.spec.whatwg.org/multipage/>, <https://www.w3.org/WAI/WCAG22/quickref/>, <https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html>

## CSS

Files: `.css`, `.scss`, `.less`

**Strengths**

- Declarative layout and style, tuned by the browser.
- Custom properties, grid, and flexbox cover most needs.

**Weaknesses**

- Everything is global; rules collide.
- Specificity fights lead to `!important`.
- Dead rules pile up because nothing flags them.

**Guardrails**

- Scope styles: modules, a naming scheme, or `@layer`.
- Do not use `!important`.
- Use design tokens as custom properties.
- Delete unused rules.

**Per-edit checks:** `stylelint` (lint)

**Formatter at stop:** `prettier`

**Proof commands to put in GOAL.md:** `npx stylelint "**/*.css"`

**Sources:** <https://stylelint.io/>, <https://developer.mozilla.org/en-US/docs/Web/CSS/Specificity>

## JSON

Files: `.json`

**Strengths**

- Simple and universal.
- Strict grammar: a file is valid or it is not.

**Weaknesses**

- No comments and no trailing commas.
- No schema unless you add one.
- Big numbers lose precision in some parsers.

**Guardrails**

- Validate against a JSON Schema where one exists.
- Never store secrets in committed JSON.
- Send large integers as strings.

**Per-edit checks:** `built-in json` (syntax)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `python3 -m json.tool FILE`

**Sources:** <https://www.rfc-editor.org/rfc/rfc8259>, <https://json-schema.org/>

## YAML

Files: `.yaml`, `.yml`

**Strengths**

- Easy to read; supports comments.
- Standard for CI and Kubernetes.

**Weaknesses**

- Indentation is syntax; one space breaks the file.
- Implicit typing: `no`, `on`, and `1.10` turn into booleans or floats.
- Anchors and merges hide what the final value is.

**Guardrails**

- Quote strings that look like booleans, numbers, or dates.
- Indent with two spaces; never tabs.
- Validate against the tool's schema.
- Keep yamllint clean.

**Per-edit checks:** `optional PyYAML` (syntax), `yamllint` (lint)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `yamllint .`

**Sources:** <https://yaml.org/spec/1.2.2/>, <https://yamllint.readthedocs.io/en/stable/>

## TOML

Files: `.toml`

**Strengths**

- Clear types and little ambiguity.
- Standard for Rust and Python project config.

**Weaknesses**

- Deep nesting gets awkward.
- Table order rules trip people up.

**Guardrails**

- Recommendation: agree a maximum table nesting depth and enforce it in project review or lint configuration.
- Define each table once.

**Per-edit checks:** `Python 3.11+ with built-in tomllib` (syntax)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `python3 -c "import tomllib,sys;tomllib.load(open(sys.argv[1],'rb'))" FILE`

**Sources:** <https://toml.io/en/v1.0.0>

## Dockerfile

Files: `.dockerfile`, `Dockerfile(\..+)?`, `Containerfile`

**Strengths**

- Repeatable builds and the same run time everywhere.
- Layer cache speeds rebuilds.

**Weaknesses**

- Unpinned base images and packages break builds later.
- Runs as root by default.
- Secrets in layers stay in the image forever.
- Bad layer order makes images large and slow.

**Guardrails**

- Pin the base image by version or digest; never `latest`.
- Add a non-root `USER`.
- Use multi-stage builds; copy only the artifacts.
- Pass secrets with build secrets, never `ARG` or `ENV`.
- Keep hadolint clean.

**Per-edit checks:** `hadolint` (lint)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `hadolint Dockerfile`

**Sources:** <https://docs.docker.com/build/building/best-practices/>, <https://github.com/hadolint/hadolint>

## Terraform (HCL)

Files: `.tf`, `.tfvars`

**Strengths**

- Infrastructure is declared, reviewed, and versioned.
- `plan` shows the change before it happens.

**Weaknesses**

- State drifts from reality and can hold secrets.
- A small edit can destroy and recreate a resource.
- Provider upgrades change behavior.

**Guardrails**

- Pin provider and module versions.
- Use remote state with locking.
- Read the plan for `destroy` and `replace` before every apply.
- Never commit state or secrets.
- Run `terraform validate` and tflint.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `terraform`

**Proof commands to put in GOAL.md:** `terraform fmt -check -recursive`, `terraform validate`

**Sources:** <https://developer.hashicorp.com/terraform/language/style>, <https://github.com/terraform-linters/tflint>

## Markdown

Files: `.md`, `.mdx`, `.markdown`

**Strengths**

- Plain text that reads well raw and rendered.
- Diffs cleanly in git.

**Weaknesses**

- Many dialects render differently.
- Links and anchors rot without warning.

**Guardrails**

- Use one H1 and do not skip heading levels.
- Use relative links and check that they resolve.
- Tag every code fence with a language.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `npx markdownlint-cli2 "**/*.md"`

**Sources:** <https://spec.commonmark.org/>, <https://github.com/DavidAnson/markdownlint>

## R

Files: `.r`

**Strengths**

- Built for statistics and plotting.
- CRAN packages cover most methods.

**Weaknesses**

- Vector recycling and 1-based indexing cause silent errors.
- Loose types; several object systems.
- Slow loops.

**Guardrails**

- Vectorize instead of looping.
- Check input types and lengths at function entry.
- Pin packages with renv.
- Keep lintr clean.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `Rscript -e 'lintr::lint_dir()'`, `Rscript -e 'testthat::test_local()'`

**Sources:** <https://lintr.r-lib.org/>, <https://style.tidyverse.org/>, <https://rstudio.github.io/renv/>

## Dart

Files: `.dart`

**Strengths**

- Sound null safety.
- One codebase for mobile, web, and desktop with Flutter.
- Built-in formatter and analyzer.

**Weaknesses**

- Small ecosystem outside Flutter.
- Deep widget trees get hard to read.
- `dynamic` and `!` switch safety off.

**Guardrails**

- Avoid `dynamic` and the `!` operator.
- Use `const` constructors where you can.
- Keep `dart analyze` clean.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `dart`

**Proof commands to put in GOAL.md:** `dart analyze`, `dart test`

**Sources:** <https://dart.dev/effective-dart>, <https://dart.dev/null-safety>

## Scala

Files: `.scala`, `.sc`

**Strengths**

- Powerful type system; blends functional and object styles.
- Runs on the JVM with full Java interop.

**Weaknesses**

- Many styles in one language; codebases drift apart.
- Implicits hide behavior.
- Slow builds.

**Guardrails**

- Prefer immutable values and total functions.
- Use `Option` and `Either`, not `null` or exceptions.
- Keep implicits rare and local.
- Format with scalafmt.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `sbt scalafmtCheckAll`, `sbt test`

**Sources:** <https://docs.scala-lang.org/style/>, <https://scalameta.org/scalafmt/>

## Elixir

Files: `.ex`, `.exs`

**Strengths**

- Fault tolerance through supervised processes.
- Immutable data and pattern matching.
- Built-in formatter and test framework.

**Weaknesses**

- Dynamic types; errors show at run time.
- Smaller ecosystem and talent pool.
- Process design mistakes cause bottlenecks.

**Guardrails**

- Pattern match on tagged tuples: `{:ok, v}` and `{:error, e}`.
- Add `@spec` to public functions and run Dialyzer.
- Supervise every long-lived process.
- Keep Credo clean.

**Per-edit checks:** none per file; rely on the proof command

**Formatter at stop:** `mix`

**Proof commands to put in GOAL.md:** `mix format --check-formatted`, `mix credo`, `mix test`

**Sources:** <https://hexdocs.pm/elixir/naming-conventions.html>, <https://hexdocs.pm/credo/overview.html>, <https://hexdocs.pm/dialyxir/readme.html>

## Lua

Files: `.lua`

**Strengths**

- Tiny, fast, and easy to embed.
- Simple core: tables do everything.

**Weaknesses**

- Variables are global unless you write `local`.
- Arrays start at 1; `nil` in a table breaks length.
- Very small standard library.

**Guardrails**

- Declare every variable `local`.
- Never store `nil` inside an array.
- Keep luacheck clean.

**Per-edit checks:** `luac` (syntax), `luacheck` (lint)

**Formatter at stop:** none

**Proof commands to put in GOAL.md:** `luacheck .`

**Sources:** <https://www.lua.org/manual/5.4/>, <https://luacheck.readthedocs.io/en/stable/>
