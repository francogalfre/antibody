# Antibody memory

## Overview
- Repository francogalfre/antibody.
- Written in javascript, python, sql, typescript.
- 88 harness files existed when Antibody first ran.

## Stack
- Language: javascript.
- Language: python.
- Language: sql.
- Language: typescript.
- Tool: claude_code (coding_agent), seen in .claude/CLAUDE.md.
- Tool: codex (coding_agent), seen in .agents/AGENTS.md.
- Tool: github_actions (continuous_integration), seen in .github/workflows/check.yml.
- Tool: import_linter (boundary_checker), seen in pyproject.toml.
- Tool: lefthook (git_hooks), seen in lefthook.yml.
- Tool: oxlint (linter), seen in packages/configuration/oxlint.json.
- Tool: pyright (type_checker), seen in pyproject.toml.
- Tool: pytest (test_runner), seen in pyproject.toml.

## Commands
- `dev` runs `turbo run dev` (package.json script).
- `lint` runs `oxlint --config packages/configuration/oxlint.json --deny-warnings apps packages` (package.json script).
- `format` runs `oxfmt --config packages/configuration/oxfmt.json --write apps packages && turbo ` (package.json script).
- `test` runs `turbo run test` (package.json script).
- `check:types` runs `turbo run check:types` (package.json script).
- `check:format` runs `oxfmt --config packages/configuration/oxfmt.json --check apps packages && turbo ` (package.json script).

## Conventions
- Root AGENTS.md is an agent entry point (codex, pi): it only points at .agents/AGENTS.md, which together with documentation/ holds every rule.

## Decisions

## Rejected proposals

## Open questions
