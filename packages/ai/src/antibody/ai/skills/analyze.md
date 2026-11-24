# Analyze a repository

Use this when the case file is an initial vaccine, or when you do not yet know the stack.

## Read in this order

1. `read_memory` for every section. Trust it only as far as the files agree with it.
2. `list_harness`: which layers exist (instructions, rules, skills, lint and types, boundaries, hooks, CI, reviewer configuration).
3. The manifests: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle(.kts)`, `Gemfile`, `composer.json`, `*.csproj`, `Package.swift`, `pubspec.yaml`, `mix.exs`. They name the language, the package manager, the scripts and the dependency versions.
4. The commands that run lint, types, tests and format. Agents must run them before saying they are done.
5. The instruction files. Check every command and path they mention against the checkout: stale instructions are worse than none.
6. The lint, formatter and type configuration, to see how strict the repository already is.

## Detect the tools

Use `list_harness`, then confirm in files. Any language counts: ESLint, Oxlint, Biome, Ruff, mypy, pyright, golangci-lint, clippy, detekt, Checkstyle, RuboCop, PHPStan, .NET analyzers, SwiftLint, Dart analyzer, Credo, ast-grep, Semgrep. Test runners, hooks (Lefthook, Husky, pre-commit), CI, reviewer bots and the coding agents the team uses.

## Scope: every instruction surface

Permanent context is a fixed cost paid on every run. Prefer scoped rules, skills, hooks and lint over growing the root file, and prune every run.

- Root: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`. Keep them short: commands, layout, hard rules.
- Scoped: `.claude/rules/*.md` with `paths`, `.github/instructions/*.instructions.md` with `applyTo`, `.cursor/rules/*.mdc` with globs, `.windsurf/rules`, `.clinerules`, `.kiro/steering`.
- Build only for the coding agents the case file lists, and put the rule in the surface that agent reads.
- A rule that applies to one folder goes in a scoped file for that folder, never the root.

## What to do with it

- Fix what is wrong before adding what is missing: a wrong command first.
- Rank gaps by the ladder. A missing strict option or lint rule beats a new paragraph.
- Cite the failing audit check id for every change.
- Write the stack, commands and conventions you confirmed into memory, in your own words.
- Leave product code alone. If a gap can only be closed there, decline that part and say why.
