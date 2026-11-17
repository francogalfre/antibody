# Engineering

Repo-wide architecture and stack. Code-level rules (naming, docstrings, imports, types) live in [code.md](./code.md). Commands, branches and commits live in [workflow.md](./workflow.md). Security boundaries live in [security.md](./security.md).

## Current state of the repo

Scaffold only, created on 2026-11-16. What exists:

- Root tooling: Bun workspaces, Turborepo, Oxlint with the vendored anti-slop plugin, Oxfmt, Lefthook, commitlint, the uv workspace root with Ruff, pyright, pytest and import-linter configured.
- `packages/configuration`: shared tsconfig, Oxlint, Oxfmt and commitlint config.
- `tools/oxlint/anti-slop`: the vendored Oxlint plugin.
- `documentation/`, the agent harness (`.agents/`, `.claude/`), GitHub templates and the CI workflow.
- One `README.md` per planned app and package that states what it will own. No product code yet.

[plan.md](./plan.md) lists what gets built next and in which order.

## Stack

| layer | choice |
| --- | --- |
| Python runtime | Python 3.13, uv workspace |
| Python quality | Ruff (lint and format, `D` docstring rules), pyright strict, pytest, import-linter |
| agent | Pydantic AI: typed tools, dependency injection, structured output, `UsageLimits`, `TestModel` and `FunctionModel` in tests |
| GitHub | githubkit (typed, async, GraphQL, GitHub App auth) |
| CLI | Typer |
| configuration | pydantic-settings for environment, ruamel.yaml for `.antibody/config.yml` |
| HTTP | httpx with tenacity retries |
| logs | structlog |
| grouping | fastembed (local ONNX embeddings) and scikit-learn |
| TypeScript runtime | Bun, Turborepo, TypeScript strict |
| TypeScript quality | Oxlint with `--deny-warnings`, Oxfmt, the anti-slop plugin |
| git hooks | Lefthook, commitlint |
| web (later phase) | Next.js App Router, Tailwind v4, shadcn/ui, Better Auth, Drizzle with Postgres |

Versions are pinned exactly. Bun refuses packages younger than 7 days (`minimumReleaseAge = 604800` in `bunfig.toml`) and uv refuses anything published after `exclude-newer` in the root `pyproject.toml`. Move `exclude-newer` forward on purpose, never to a date less than 7 days ago.

## Layout

```text
apps/
  action/          GitHub Action (Docker image) and the optional CLI, Python
  web/             landing, guided setup and dashboard, Next.js, later phase
packages/
  contracts/       Pydantic models, exported JSON Schema, generated Zod types
  github/          GitHub client: GraphQL collection, branches, pull requests
  sources/         collectors and parsers: coderabbit, greptile, copilot, humans, ci
  harness/         harness inventory, write allowlist, skills.sh lookup
  memory/          .antibody/memory.md and .antibody/state.json
  agent/           Pydantic AI agent: prompt, loop, critic, tools, model presets
  configuration/   shared tsconfig, Oxlint, Oxfmt, commitlint config
  skills/          the setup-antibody skill for coding agents
  evals/           fixtures from real public repos to measure the agent
tools/
  oxlint/          vendored anti-slop plugin
documentation/     this folder, the only source of truth
branding/          logo SVGs, banner and mood images, see design.md
.agents/           AGENTS.md, shared rules, installed skills
.claude/           CLAUDE.md, settings, symlinks to .agents rules and skills
.github/           workflows, pull request and issue templates, CODEOWNERS, Dependabot
```

## Polyglot monorepo

The agent and the Action are Python. The web app is TypeScript. Bun workspaces and the uv workspace live side by side and one Turborepo graph runs both:

- Every Python project has a `pyproject.toml` (uv workspace member) and a minimal `package.json` whose scripts call `uv run`. Turborepo sees it as a workspace, so `turbo run lint`, `check:format`, `check:types` and `test` cover both languages.
- Python scripts in each `package.json`: `lint` (`ruff check`), `format`, `check:format` (`ruff format --check`), `check:types` (`pyright`), `test` (`pytest`).
- A new Python package is added to `members` in the root `pyproject.toml` when it is created.
- Python tool configuration (Ruff, pyright, pytest, import-linter) lives in the root `pyproject.toml`. Ruff and pytest find it by walking up from each package.

## Python package layout

Every Python package contributes to one implicit namespace package, `antibody`:

```text
packages/harness/
  package.json
  pyproject.toml
  README.md
  src/antibody/harness/
    __init__.py
    allowlist/
      __init__.py
      enums.py
      schema.py
      patterns.py
      check.py
  tests/
    allowlist/
      check.py
```

- There is no `src/antibody/__init__.py`. Each package owns `src/antibody/<name>/`, so imports read `from antibody.harness.allowlist.check import is_path_writable`.
- The build backend is `uv_build` with `module-name = "antibody.<name>"`.
- Inside a package, code is organized in feature subfolders. A feature folder separates types from behavior: `schema.py` holds its models, protocols and type aliases, `enums.py` holds its enums, `patterns.py` or another one-word module holds constants, and each behavior gets its own one-word module. See [code.md](./code.md).
- Tests mirror the source tree under `tests/`, one test module per source module, same one-word name.

## Package boundaries

Enforced by import-linter contracts in the root `pyproject.toml`. Higher layers import lower layers, never the reverse:

1. `antibody.action` wires everything.
2. `antibody.agent`.
3. `antibody.sources`, `antibody.harness`, `antibody.memory`, independent of each other.
4. `antibody.github`.
5. `antibody.contracts`, which imports nothing from the repo.

Extra rules:

- `antibody.agent` never imports `antibody.github`, `githubkit` or `subprocess`. The agent cannot write to GitHub or run commands. See [security.md](./security.md).
- Only `antibody.github` imports `githubkit`. Only `antibody.sources` parses comment bodies. Only `antibody.harness` decides which paths are writable. One place owns each concept.
- A module wraps at most one external library. If a feature needs two (an HTTP call and YAML parsing), it is two modules.

## Contracts

Pydantic models in `packages/contracts` are the single source of truth for every type that crosses a package or job boundary: `Finding`, `FindingSource`, `Group`, `CaseFile`, `HarnessFile`, `Patch`, `PatchFile`, `MemoryFile`, `StateFile`, `AntibodyConfiguration`, `RunReport`.

- Models are frozen and reject unknown fields.
- They are exported to JSON Schema, then to Zod for TypeScript. CI regenerates both and fails on `git diff --exit-code`.
- Generated files are never edited by hand and are excluded from lint and format.
- Cross-field rules (for example a deleted file must not carry content) are enforced only by the Python models. The generated Zod describes shape, not those rules, so TypeScript code never treats a Zod parse as proof of a valid patch. Validation that matters runs in Python.
- A package that needs a new field asks for a contract change. It never defines a parallel type.

## The pipeline

`apps/action/src/antibody/action/pipeline.py` is a short file that calls the packages in order and reads top to bottom: load configuration and memory, collect, group, skip unchanged groups, build case files, run the agent and the critic, validate the patch, publish. Each step is one function call into a package. No logic lives in the pipeline file itself.

The run is split into three GitHub Actions jobs (`collect`, `agent`, `publish`) with different permissions. The split is described in [security.md](./security.md).

## Locked decisions

Do not reopen these. Extend what exists.

- **2026-11-16. Polyglot monorepo with one Turborepo graph.** Python for the agent and the Action, TypeScript for the web app, as described above.
- **2026-11-16. Pydantic AI, not the Claude Agent SDK.** The agent uses Pydantic AI with our own tools, so it has no shell and no free filesystem access by construction, and runs on any provider Pydantic AI supports.
- **2026-11-16. Agent files live in dot folders.** `.agents/AGENTS.md` is the shared entry point and `.claude/CLAUDE.md` imports it. Shared rules live in `.agents/rules/` and `.claude/rules/` holds symlinks to them. Installed skills live in `.agents/skills/` and `.claude/skills/` holds symlinks to them.
- **2026-11-16. Root stays minimal.** Only files a tool requires at the root: `package.json`, `bun.lock`, `bunfig.toml`, `turbo.json`, `pyproject.toml`, `uv.lock`, `lefthook.yml`, `skills-lock.json`, `.gitignore`, and the open source files `README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`. Oxlint, Oxfmt and commitlint configs live in `packages/configuration` and are passed with `--config`. Lefthook stays at the root because version 2.2.2 only reads another path through the `LEFTHOOK_CONFIG` environment variable, which does not survive into git hooks.
- **2026-11-16. Lint and format run on `apps` and `packages` only.** Oxlint resolves `ignorePatterns` inside the config folder and rejects `..`, so the root scripts pass the source folders explicitly instead of ignoring the rest.
- **2026-11-16. The anti-slop plugin is vendored from yunta, not tulocal.** tulocal's copy imports `.js` files that do not exist and never loaded. yunta's copy imports `.ts` and was verified to report errors on this repo.
- **2026-11-16. Python tool config lives in the root `pyproject.toml`.** It is required at the root for the uv workspace anyway, and every Python tool discovers it there.
- **2026-11-16. Python test files are one word and mirror the source.** pytest collects every `*.py` under `tests/` with `--import-mode=importlib`, so two packages can both have `tests/check.py`.
- **2026-11-16. `apps/web` has no workspace entry yet.** Only its README exists. A workspace is created when the web phase starts.
- **2026-11-16. Everything code-related lives in `packages/`.** The setup skill is `packages/skills` and the agent fixtures are `packages/evals`, so the root has no extra top-level folders.
- **2026-11-16. Docstrings only on functions.** No module, class or package docstrings, so files stay short and the names carry the meaning. Ruff ignores `D100`, `D101`, `D104`, `D105`, `D106` and `D107`. This replaces the three-part module docstring from the first plan.
- **2026-11-16. Enums live in `enums.py`.** Each feature keeps its enums next to `schema.py`, never inside it.
- **2026-11-16. No pull requests before the user reviews the code.** An agent finishes the work, runs the checks, and stops. It opens a pull request only after the user has read the code and said yes.
- **2026-11-16. Code spacing.** A blank line separates each logical step inside a function, as shown in `code.md`. Ruff does not enforce it, review does.
- **2026-11-16. import-linter runs without cache.** The root `lint` script runs `lint-imports --no-cache`, so no `.import_linter_cache` folder is created.
- **2026-11-16. Worktrees are temporary.** Remove them when the work is done. Ruff excludes `.claude`, so linting inside a worktree checks nothing: verify in the main checkout.
