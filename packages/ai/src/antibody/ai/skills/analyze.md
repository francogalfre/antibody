# Analyze a repository

Use this when the case file is an initial vaccine, or when you do not yet know the stack.

## Read in this order

1. `read_memory` for every section. If it is empty, you are the first. If it has content, trust it only as far as the files agree with it.
2. `list_harness`. Note which layers exist: instructions, rules, skills, lint and type configuration, boundary configuration, hooks, CI, reviewer configuration.
3. The package manifest at the root (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`). It names the language, the package manager and the scripts.
4. The scripts that run lint, types, tests and format. These are the commands agents must run before they say they are done.
5. The existing instruction files (`AGENTS.md`, `CLAUDE.md`). Check every command and path they mention against the checkout: stale instructions are worse than none.
6. The lint, formatter and type configuration, to see how strict the repository already is.

## Detect the tools

Use the detected tools from `list_harness`, then confirm in the files:

- Linters: ESLint, Oxlint, Biome, Ruff. Type checkers: TypeScript, pyright, mypy.
- Test runners: pytest, Vitest, Jest.
- Hooks: Lefthook, Husky. CI: GitHub Actions.
- Reviewers: CodeRabbit, Greptile, Copilot, Cursor Bugbot.
- Coding agents: Claude Code, Codex, Cursor, Pi, Copilot.

## What to do with it

- Fix what is wrong before adding what is missing: a wrong command in `AGENTS.md` first.
- Build only for the coding agents the case file lists.
- Rank gaps by the ladder. A missing strict type option or a missing lint rule beats a new paragraph of instructions.
- Cite the failing audit check id for every change.
- Write the stack, commands and conventions you confirmed into memory, in your own words.
- Leave product code alone. If a gap can only be closed there, decline that part and say why.
