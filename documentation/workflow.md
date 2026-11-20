# Workflow

How to run, check, and ship a change. Architecture lives in [engineering.md](./engineering.md); code rules in [code.md](./code.md); security in [security.md](./security.md); roadmap in [plan.md](./plan.md).

## Commands

Run from the repo root.

| command                | what it does                                                  |
| ---------------------- | ------------------------------------------------------------- |
| `bun install`          | install JS workspaces and the git hooks                       |
| `bun dev`              | start the web app (3000) and the diagnosis service (8000)    |
| `bun run db:migrate`   | apply the database migrations with `apps/web/.env`           |
| `uv sync --all-packages`            | install the Python workspace                                  |
| `bun run lint`         | Oxlint with warnings as errors, then Ruff through Turborepo   |
| `bun run format`       | Oxfmt and Ruff format, write in place                         |
| `bun run check:format` | Oxfmt and Ruff format in check mode                           |
| `bun run check:types`  | TypeScript and Pyright across all workspaces                  |
| `bun run test`         | pytest and TypeScript tests across all workspaces             |
| `bun run generate`     | export contracts to JSON Schema and Zod                       |

Python packages run through Turborepo: each has a minimal `package.json` whose scripts call `uv run`, so one `turbo run` covers both languages.

## Local setup

1. Install Bun 1.4.2.
2. Install uv, then Python 3.13 with `uv python install 3.13`.
3. `bun install`. The `prepare` script runs `lefthook install`, which sets up the git hooks.
4. `uv sync --all-packages`.

## Git hooks

Lefthook runs on every commit and push. Never bypass it with `--no-verify`.

- **pre-commit**: blocks commits on `main`; Oxfmt and Oxlint on staged TS and JS; Ruff format and Ruff check on staged Python; rejects em dashes.
- **commit-msg**: commitlint with `packages/configuration/commitlint.ts`.
- **pre-push**: the branch name must match `<type>/<what-it-does>`.

## Branches

- Every change lives on a new branch named `<type>/<what-it-does>`, lowercase kebab case.
- Types: `feature`, `fix`, `refactor`, `docs`, `chore`, `ci`, `test`, `perf`.
- Examples: `feature/write-allowlist`, `fix/review-thread-pagination`.
- Never commit or push to `main`.
- One branch per feature.
- Delete every worktree as soon as its work is merged or abandoned: `git worktree remove <path>` then `git worktree prune`.
- Open a pull request to `main` only after the user has reviewed the code and approved it. Squash merge with the PR title as the commit. Delete the branch after merge.

## Commits

- One-line conventional commit: `type(scope): summary`.
- Lowercase, imperative, no trailing period. Scope is the package or app: `feat(harness): add write allowlist`.
- No body, no footer, no `Co-Authored-By`. commitlint enforces `body-empty` and `footer-empty`.
- Pull request descriptions follow the same rule: no `Co-Authored-By`, no "Generated with Claude Code" or other tool attribution, even when a tool suggests one.
- Never commit a formatter pass over `documentation/`, `tools/` or `.agents/`.

## Pull requests

- Small, one topic.
- Fill the [template](../.github/pull_request_template.md).
- CI green, at least one review, link the issue.
- The PR title is the squash commit, so it follows the commit format.

## Tests

- pytest. Tests mirror the source tree, one test module per source module.
- No network. Use fixtures and Pydantic AI `TestModel` for agent behavior.
- No module mocking: pass a fake through the real interface.

## Closing out a change

Before reporting a change as done:

1. `bun run lint`, `bun run check:format`, `bun run check:types` and `bun run test` pass from the root.
2. The rules in [code.md](./code.md) that the linter cannot see hold.
3. Documentation is updated.
4. Anything not verified is stated explicitly.
