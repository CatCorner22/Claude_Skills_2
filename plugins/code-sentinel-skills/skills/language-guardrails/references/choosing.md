# Choosing a language

Default: use what the project already uses. A second language adds a second toolchain, a second
set of dependencies, and a boundary to keep in sync.

When the choice is open, match the job to the strength:

| Job | First choice | Why | Main risk to guard |
|---|---|---|---|
| Web front end | TypeScript | Types across a large UI codebase | `any` creeping in |
| Web API, team knows JS | TypeScript | One language across the stack | Unvalidated input |
| Web API, general | Python or Go | Python for speed of writing; Go for speed of running | Python: types. Go: ignored errors |
| Data analysis, ML | Python | Libraries | Types, reproducibility |
| Statistics | R | Methods on CRAN | Silent recycling |
| Command-line tool to ship | Go or Rust | Single static binary | Go: nil. Rust: build time |
| Systems, embedded, hot paths | Rust | Memory safety with C speed | Learning curve |
| Existing C or C++ codebase | Stay | Rewrite risk beats language risk | Sanitizers and warnings on |
| Android | Kotlin | Platform default | `!!` |
| iOS, macOS | Swift | Platform default | Force unwrap |
| Enterprise back end on the JVM | Java or Kotlin | Ecosystem and hiring | Null handling |
| Windows or Unity | C# | Platform fit | Nullable off |
| Short glue in a project with Bash | Shell | Reuses the project's shell tools | Quoting, `set -euo pipefail` |
| Glue that needs extensive branching or tests | Python | Clearer unit testing and data structures | Types, reproducibility |
| Infrastructure | Terraform | Plan before apply | State and destroy |
| Many concurrent connections, uptime | Elixir or Go | Process model | Elixir: types |

Then check three things before you commit:
1. Can the team that owns it read and fix it?
2. For the hard part, compare the candidate library's support policy, release history, docs, and feature coverage; agree the minimum in the project.
3. Can you run its linter and tests in CI today?

See `languages.md` for each language's full profile and sources.
