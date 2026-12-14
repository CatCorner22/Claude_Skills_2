# Proof commands by stack

Put these in `.sentinel/GOAL.md` as `- verify: \`command\`` lines. Each must exit 0.

## Keep proof fast

- Run the narrowest test target that covers the change.
- Put the full suite in CI and name it in the delivery note.
- Commands in this table are examples, not installed checks. Confirm the executable, select the
  checks for the project, and run each selected command before adding it to the goal.
- `verify_timeout` in `.sentinel/config.json` sets the seconds allowed per command (default 300).
  All commands together must fit in the Stop hook's 560 seconds.

## Commands

| Language | Proof commands |
|---|---|
| Python | `ruff check .`, `mypy .`, `pytest -q` |
| JavaScript | `npx eslint .`, `npm test` |
| TypeScript | `npx tsc --noEmit`, `npx eslint .`, `npm test` |
| Go | `go vet ./...`, `go test -race ./...`, `staticcheck ./...` |
| Rust | `cargo clippy --all-targets -- -D warnings`, `cargo test` |
| Java | `./gradlew check`, `mvn -q verify` |
| Kotlin | `./gradlew detekt`, `./gradlew test` |
| C# | `dotnet build -warnaserror`, `dotnet test` |
| C | `make`, `make test` |
| C++ | `cmake --build build`, `ctest --test-dir build` |
| Swift | `swift build`, `swift test`, `swiftlint` |
| Ruby | `bundle exec rubocop`, `bundle exec rspec` |
| PHP | `vendor/bin/phpstan analyse`, `vendor/bin/phpunit` |
| Shell (Bash) | `bash -O globstar -O nullglob -c 'files=(**/*.sh **/*.bash); ((${#files[@]})); shellcheck "${files[@]}"'` |
| PowerShell | `pwsh -NoProfile -Command '$d = Invoke-ScriptAnalyzer -Path . -Recurse -Severity Error,Warning; if ($d.Count -gt 0) { Write-Output $d; exit 1 } else { exit 0 }'` |
| SQL | `sqlfluff lint .` |
| HTML | `npx html-validate .` |
| CSS | `npx stylelint "**/*.css"` |
| JSON | `python3 -m json.tool FILE` |
| YAML | `yamllint .` |
| TOML | `python3 -c "import tomllib,sys;tomllib.load(open(sys.argv[1],'rb'))" FILE` |
| Dockerfile | `hadolint Dockerfile` |
| Terraform (HCL) | `terraform fmt -check -recursive`, `terraform validate` |
| Markdown | `npx markdownlint-cli2 "**/*.md"` |
| R | `Rscript -e 'lintr::lint_dir()'`, `Rscript -e 'testthat::test_local()'` |
| Dart | `dart analyze`, `dart test` |
| Scala | `sbt scalafmtCheckAll`, `sbt test` |
| Elixir | `mix format --check-formatted`, `mix credo`, `mix test` |
| Lua | `luacheck .` |
