# Write a lint rule that teaches

Use this for the enforcement rungs: reviewers keep flagging a pattern a tool can match.

## Use the linter the repository already runs

Never add a new tool when an installed one can express the rule. Read its config and its pinned version first. Check the version with `lookup_latest_version` and the options with `read_library_docs` before using a feature.

- TypeScript and JavaScript: ESLint (`no-restricted-syntax`, `no-restricted-imports`, local plugin), Oxlint (restricted imports, JS plugins), Biome (`noRestrictedImports`, GritQL plugins).
- Python: Ruff, configuration only (`banned-api`, `per-file-ignores`, rule sets). Import boundaries via import-linter contracts.
- Go: golangci-lint with `depguard` (import bans), `forbidigo` (banned identifiers), `revive` rules.
- Rust: clippy lints and the `[lints]` table. Cargo.toml is not writable: propose the table in the summary.
- Kotlin: detekt and ktlint rule sets. Java: Checkstyle, PMD rulesets. ArchUnit tests are product tests and not writable: propose them in the summary.
- Ruby: RuboCop config (`Style/Exclude`, `Naming`), custom cops only when config cannot say it.
- PHP: PHPStan rules, deptrac layers. .NET: analyzer severity in `.editorconfig` (`dotnet_diagnostic.CAxxxx.severity`).
- Swift: SwiftLint `custom_rules` (regex, `message`, `severity`). Dart: `analysis_options.yaml`. Elixir: Credo checks.

## When the linter cannot say it

Use ast-grep, a structural matcher for most languages. Put `sgconfig.yml` at the root with `ruleDirs`, one YAML rule per file with `id`, `language`, `rule`, `message`, `note` and an optional `fix`, and rule tests beside it in a `testDir`. Semgrep is the fallback when the repository already uses it.

## The rule

1. Match the exact pattern in the evidence, nothing wider. A rule that flags good code gets switched off.
2. Scope it to the folder where the problem lives.
   Prefer rules that do not list directory names by hand. Forbid any relative specifier that climbs above the workspace root (a pattern such as `^\.\./\.\./`) or use the tool's own boundary configuration. When the tool cannot express it without a hand-written folder list, say so in the pull request summary.
3. Add a failing and a passing example when the tool supports rule tests.
4. Edit the existing config before adding files.

## The message teaches

It lands in the agent's context at the moment of the mistake. Say what is wrong in one clause, why the repository forbids it, and what to write instead.

Good: `Do not import the database from ui code. The ui layer must render without a connection. Call a loader in app/data and pass the result as a prop.`

Bad: `Invalid import.`

## Check it

Stage the files, call `run_check` with `lint`, expect a refusal and say in the summary the rule was not run. Keep the rule narrow so it cannot fire on existing code. Never touch product code to satisfy it.
