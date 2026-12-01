# Engineering

Repo-wide architecture and stack. Code-level rules (naming, docstrings, imports, types) live in [code.md](./code.md). Commands, branches and commits live in [workflow.md](./workflow.md). Security boundaries live in [security.md](./security.md).

## Current state of the repo

Updated on 2026-11-24. Every package and app in the layout below exists and passes the full gate:

- Python: `contracts`, `github`, `sources`, `harness`, `memory`, `agent`, `trial` and `apps/action` (pipeline steps, CLI, diagnosis service, Docker image).
- TypeScript: `packages/database` (Drizzle, row level security, encrypted keys) and `apps/web` (sign in, diagnosis, setup pull request, run API, dashboard).
- `packages/skills` (the setup skill) and `packages/ai/evals` (fixtures and measurements).
- Engine v2 (2026-11-24): the reader only sees findings the parsers could not interpret, failure cause hints and rung table, a revision loop with a deterministic recheck, research tools (Context7 and package registries), open-weight presets with a light engineer, language packs for every mainstream language, the `.claude/settings.json` content guard and harness coverage by embeddings.
- Not done yet: the final logo files, the deploy (GitHub App, database, Vercel, the published Action image) and the uninstall webhook.

[plan.md](./plan.md) lists what gets built next and in which order.

## Stack

| layer | choice |
| --- | --- |
| Python runtime | Python 3.13, uv workspace |
| Python quality | Ruff (lint and format, `D` docstring rules), pyright strict, pytest, import-linter |
| agent | Pydantic AI: typed tools, dependency injection, structured output, `UsageLimits`, `TestModel` and `FunctionModel` in tests |
| GitHub | githubkit (typed, async, GraphQL, GitHub App auth) |
| CLI | Typer |
| configuration | pydantic-settings for environment, ruamel.yaml for `.antibody/config.yml` and for YAML syntax validation of patches in `antibody.ai` |
| HTTP | httpx with tenacity retries. `antibody.ai` also uses httpx for the research tools, to fixed hosts only |
| logs | structlog |
| grouping | fastembed (local ONNX embeddings) and scikit-learn |
| models | OpenRouter or Vercel AI Gateway through Pydantic AI, one key for every role |
| trial | the team's coding agent (Claude Code or Codex) headless, in git worktrees inside the runner |
| TypeScript runtime | Bun, Turborepo, TypeScript strict |
| TypeScript quality | Oxlint with `--deny-warnings`, Oxfmt, the anti-slop plugin |
| git hooks | Lefthook, commitlint |
| web | Next.js App Router, Tailwind v4, shadcn/ui, Better Auth with GitHub, Drizzle with Postgres and pgvector, deployed on Vercel |

Versions are pinned exactly. Bun refuses packages younger than 7 days (`minimumReleaseAge = 604800` in `bunfig.toml`) and uv refuses anything published after `exclude-newer` in the root `pyproject.toml`. Move `exclude-newer` forward on purpose, never to a date less than 7 days ago.

## Layout

```text
apps/
  action/          GitHub Action (Docker image) and the optional CLI, Python
  web/             Next.js on Vercel: app/(marketing) and app/(dashboard) route groups with their own components, lib/ by domain, utils/, styles/
packages/
  contracts/       Pydantic models, exported JSON Schema, generated Zod types
  github/          GitHub client: GraphQL collection, branches, pull requests
  sources/         collectors and parsers: coderabbit, greptile, copilot, humans, ci
  harness/         harness inventory, tool detection, audit and score, write allowlist with risk tiers
  ai/              Pydantic AI agents, one folder each (reader, engineer, reviewer, judge), plus shared/ (models, budget, safety, loop, clock, syntax, cause) and memory/. evals/ is a nested workspace package
  trial/           sandbox trial: git worktrees, headless coding agent, run checks
  database/        Drizzle schema, migrations and row level security (web phase)
  configuration/   shared tsconfig, Oxlint, Oxfmt, commitlint config
  ui/              @antibody/ui: shadcn and Animate UI primitives, design tokens, one component per file
  skills/          the setup-antibody skill for coding agents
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
2. `antibody.ai`.
3. `antibody.sources`, `antibody.harness`, independent of each other.
4. `antibody.github`, `antibody.trial`.
5. `antibody.contracts`, which imports nothing from the repo.

Extra rules:

- `antibody.ai` never imports `antibody.github`, `antibody.trial`, `githubkit` or `subprocess`. The agent cannot write to GitHub or run commands. Its `run_check` tool asks the pipeline, and the pipeline never executes repository code in the agent job. See [security.md](./security.md).
- Only `antibody.trial` imports `subprocess`, and only to run git, the repo's own check commands and the coding agent CLI inside the runner.
- Only `antibody.github` imports `githubkit`. Only `antibody.sources` parses comment bodies. Only `antibody.harness` decides which paths are writable. One place owns each concept.
- A module wraps at most one external library. If a feature needs two (an HTTP call and YAML parsing), it is two modules.

## Contracts

Pydantic models in `packages/contracts` are the single source of truth for every type that crosses a package or job boundary: `Finding`, `FindingSource`, `Group`, `CaseFile`, `HarnessFile`, `Patch`, `PatchFile`, `MemoryFile`, `StateFile`, `AntibodyConfiguration`, `RunReport`, plus `HarnessAudit`, `Diagnosis` and `TrialResult`.

- Models are frozen and reject unknown fields.
- They are exported to JSON Schema, then to Zod for TypeScript. CI regenerates both and fails on `git diff --exit-code`.
- Generated files are never edited by hand and are excluded from lint and format.
- Cross-field rules (for example a deleted file must not carry content) are enforced only by the Python models. The generated Zod describes shape, not those rules, so TypeScript code never treats a Zod parse as proof of a valid patch. Validation that matters runs in Python.
- A package that needs a new field asks for a contract change. It never defines a parallel type.

## The pipeline

`apps/action/src/antibody/action/pipeline.py` is a short file that calls the packages in order and reads top to bottom: load configuration and memory, collect, group, skip unchanged groups, build case files, run the reader, the engineer and the reviewer, optionally run the trial, validate the patch, publish, report. Each step is one function call into a package. No logic lives in the pipeline file itself.

The run is split into GitHub Actions jobs (`collect`, `agent`, optional `trial`, `publish`) with different permissions. The split is described in [security.md](./security.md).

## Locked decisions

Do not reopen these. Extend what exists.

- **2026-11-16. Polyglot monorepo with one Turborepo graph.** Python for the agent and the Action, TypeScript for the web app, as described above.
- **2026-11-16. Pydantic AI, not the Claude Agent SDK.** (Extended on 2026-11-18, see below.) The agent uses Pydantic AI with our own tools, so it has no shell and no free filesystem access by construction, and runs on any provider Pydantic AI supports.
- **2026-11-16. Agent files live in dot folders.** `.agents/AGENTS.md` is the shared entry point and `.claude/CLAUDE.md` imports it. Shared rules live in `.agents/rules/` and `.claude/rules/` holds symlinks to them. Installed skills live in `.agents/skills/` and `.claude/skills/` holds symlinks to them.
- **2026-11-16. Root stays minimal.** Only files a tool requires at the root: `package.json`, `bun.lock`, `bunfig.toml`, `turbo.json`, `pyproject.toml`, `uv.lock`, `lefthook.yml`, `skills-lock.json`, `.gitignore`, and the open source files `README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`. Oxlint, Oxfmt and commitlint configs live in `packages/configuration` and are passed with `--config`. Lefthook stays at the root because version 2.2.2 only reads another path through the `LEFTHOOK_CONFIG` environment variable, which does not survive into git hooks.
- **2026-11-16. Lint and format run on `apps` and `packages` only.** Oxlint resolves `ignorePatterns` inside the config folder and rejects `..`, so the root scripts pass the source folders explicitly instead of ignoring the rest.
- **2026-11-16. The anti-slop plugin is vendored from yunta, not tulocal.** tulocal's copy imports `.js` files that do not exist and never loaded. yunta's copy imports `.ts` and was verified to report errors on this repo.
- **2026-11-16. Python tool config lives in the root `pyproject.toml`.** It is required at the root for the uv workspace anyway, and every Python tool discovers it there.
- **2026-11-16. Python test files are one word and mirror the source.** pytest collects every `*.py` under `tests/` with `--import-mode=importlib`, so two packages can both have `tests/check.py`.
- **2026-11-16. `apps/web` has no workspace entry yet.** Superseded on 2026-11-19: the workspace exists.
- **2026-11-16. Everything code-related lives in `packages/`.** The setup skill is `packages/skills` and the agent fixtures are `packages/ai/evals`, so the root has no extra top-level folders.
- **2026-11-16. Docstrings only on functions.** No module, class or package docstrings, so files stay short and the names carry the meaning. Ruff ignores `D100`, `D101`, `D104`, `D105`, `D106` and `D107`. This replaces the three-part module docstring from the first plan.
- **2026-11-16. Enums live in `enums.py`.** Each feature keeps its enums next to `schema.py`, never inside it.
- **2026-11-16. No pull requests before the user reviews the code.** An agent finishes the work, runs the checks, and stops. It opens a pull request only after the user has read the code and said yes.
- **2026-11-18. The product scope is the whole harness, not only instruction files.** Lint, types, boundaries, verification, hooks and CI checks are in scope, ordered by the guardrail ladder in [agent.md](./agent.md). Hooks and CI ship in separate sensitive pull requests. Product code never.
- **2026-11-18. Roles with different models.** Reader (cheap), engineer (strongest), reviewer (different family), judge (deterministic first). Programmatic hand-off from the pipeline, agents never call each other. Models come from OpenRouter or Vercel AI Gateway with the user's key.
- **2026-11-18. The team's coding agent is used only as the agent under test.** Claude Code or Codex run headless in `antibody.trial`, with the user's subscription, tools limited to read and edit. The thinking roles stay on Pydantic AI.
- **2026-11-18. No third-party skill registries.** Antibody writes its own repository skills from the repo's history. skills.sh lookup is removed.
- **2026-11-18. Agent skills are Pydantic AI capabilities.** Markdown playbooks in `packages/ai/src/antibody/ai/engineer/skills/`, loaded on demand with `defer_loading=True`.
- **2026-11-18. The engine runs in the user's CI.** Source code never reaches Antibody servers. The one exception is the free diagnosis, which reads harness files, manifests and review comments through the GitHub API on Antibody's diagnosis service and stores none of them. A managed plan that runs on Antibody infrastructure is a later option.
- **2026-11-18. The repository is the source of truth.** Harness and memory live in the repo. The database is a mirror for the dashboard and can be rebuilt. When they disagree, the repo wins.
- **2026-11-18. The web app is part of the MVP.** GitHub sign in, repository list with detection, free diagnosis, the "Add Antibody" button that opens the setup pull request, a simple dashboard and API keys. Its workspace is created in the web phase of [plan.md](./plan.md).
- **2026-11-18. The logo is the antibody Y.** It replaces the chevron of 2026-11-16. The mood is dark and cinematic, with a hooded figure as the recurring character. See [design.md](./design.md).
- **2026-11-18. Typography shortlist.** Display Geist Serif or Mona Sans, text Hanken Grotesk or Geist Sans, evidence Geist Mono. The final pick is made on a specimen page next to the logo.
- **2026-11-16. Code spacing.** A blank line separates each logical step inside a function, as shown in `code.md`. Ruff does not enforce it, review does.
- **2026-11-16. import-linter runs without cache.** The root `lint` script runs `lint-imports --no-cache`, so no `.import_linter_cache` folder is created.
- **2026-11-16. Worktrees are temporary.** Remove them when the work is done (`git worktree remove`, then `git worktree prune`). Always run the final checks from the main checkout.
- **2026-11-17. Ruff excludes are anchored to the root.** `extend-exclude` uses `./.agents`, `./.claude` and `./tools`. A bare `tools` would also skip every package folder named `tools`.
- **2026-11-19. Repository code never runs where a secret lives.** The `agent` job holds the model key and an OIDC token, so it never executes repository code: `run_check` returns a refusal there. Checks run only in the `trial` job, which holds the coding agent token alone. A malicious lint config proposed by a hijacked agent therefore cannot read the key.
- **2026-11-19. The trial judge is deterministic.** It uses lint or test results only. A run without a deterministic signal is reported as undetermined and never counted as fixed or repeated. The model key never reaches the trial job.
- **2026-11-19. Antibody never edits its own workflow.** `.github/workflows/antibody.yml` is in the never tier, whatever Antibody created before.
- **2026-11-19. The Action ships as an image pinned by digest.** The release workflow builds the image from the repository root, pushes it to GHCR and writes the digest into `action.yml` on a tagged release commit. Users pin that commit by full SHA.
- **2026-11-19. Shared fakes live in `testing` modules inside `src`.** pytest runs with `--import-mode=importlib`, so one package's tests cannot import another package's `tests/`. Fakes other packages reuse live in a `testing/` folder (or a `fake.py` module) of the package that owns the Protocol, and never ship behavior.
- **2026-11-19. Grouping threshold 0.30.** Chosen from the threshold sweep in `packages/evals/README.md`: 0.25 found almost nothing on real review bodies, 0.35 and above chain everything into one group.
- **2026-11-19. UI primitives live in `packages/ui`.** `apps/web` imports only `@antibody/ui/<component>` for primitives. shadcn registry files (and Animate UI ones, `@animate-ui/primitives-*`) are adapted on install: one component per one-word file, no comments, no assertions, tokens instead of defaults, `MotionConfig reducedMotion="user"`. Web code is grouped by route group (`(marketing)`, `(dashboard)`) with private `components/` and `lib/`, and server features under `src/lib/<domain>/`.
- **2026-11-20. No AWS: the root key lives in Vercel.** Everything deploys on Vercel, so saved model keys are wrapped by a root key from the `ANTIBODY_ROOT_KEY` Sensitive variable instead of AWS KMS. Each key still has its own data key bound to its organization and provider. The `KeyWrapper` interface stays, so a managed key service can be added later without migrating rows.
- **2026-11-19. `antibody.agent` is now `antibody.ai`.** Each role (reader, engineer, reviewer, judge) lives in its own folder with its prompt, schema and agent. Shared code is at the top: `models`, `budget`, `safety`, `skills`, `loop`. The critic is renamed reviewer. The import-linter contracts name `antibody.ai`.
- **2026-11-19. Jev is for fixed questions only.** The reviewer checklist and the judge question run on the decision model when `ANTIBODY_DECISION_KEY` is set. Rejection reasons and judge explanations are fixed sentences. Never the reader or the engineer, because they write text and Jev is weak on adversarial input, negations and counting.
- **2026-11-19. The decision key never meets the coding agent.** The `trial` job has two steps: `trial` (coding agent token) and `judge` (decision key). The trial step refuses to run with the decision key in its environment.
- **2026-11-19. Environment overrides win over the preset.** `ANTIBODY_MODEL_PROVIDER`, `ANTIBODY_MODEL_PRESET`, `ANTIBODY_READER_MODEL`, `ANTIBODY_ENGINEER_MODEL`, `ANTIBODY_REVIEWER_MODEL`, `ANTIBODY_DECISION_MODEL`. Only `apps/action` reads them, from an injected mapping. Local commands load `.env` from the current directory with a small parser of ours, the Action never loads files.
- **2026-11-21. Typography is Mona Sans, Inter and Geist Mono.** Mona Sans (the wordmark at width 125) for display, Inter for text, Geist Mono for evidence. Gravure, Geist Serif and Hanken Grotesk are dropped. Red is also the landing accent: footer, card backgrounds and small marks, see [design.md](./design.md).
- **2026-11-24. Language packs are data.** Each language is one file in `packages/harness/src/antibody/harness/language/packs/` (manifest markers, extensions, tools, strictness and boundary signals). Detection, tool detection, the audit and the allowlist read the same registry. Adding a language is adding a pack.
- **2026-11-24. The economy preset is the default.** Presets use open-weight models through OpenRouter or Vercel AI Gateway (gateway ids `zai/`, `alibaba/`, `spacexai/`). Each preset has a `light_engineer` for revisions of the cheap rungs. `balanced` and `max` are opt in.
- **2026-11-24. Research tools reach fixed hosts only.** `read_library_docs` and `lookup_latest_version` talk to Context7 and the package registries, with names restricted to dependencies parsed from the repository manifests, capped output, no redirects and 6 calls per run. The Context7 key lives only in the agent job.
- **2026-11-24. `.claude/settings.json` has a content guard.** It and `.cursor/hooks.json` are sensitive, and only the `hooks` key may change. Unsafe hook commands (network, shell strings, paths outside the repository) are refused in `antibody.harness.settings`. `.claude/settings.local.json`, `.gemini/settings.json` and `.codex/` stay report only.
- **2026-11-24. Python `package.json` files declare workspace dependencies.** Each one lists the `@antibody/*` packages the Python project imports, so Turborepo invalidates dependents when a dependency changes. Without it a stale cache gave a false green.
- **2026-11-24. The coverage ignore is anchored.** `.gitignore` uses `/coverage`, `apps/*/coverage/` and `packages/*/coverage/`. A bare `coverage` silently dropped the source folder `apps/action/src/antibody/action/coverage`.
- **2026-11-24. Harness coverage lives in `apps/action` for now.** Comparing groups with harness files by embeddings needs the embedder of `antibody.sources` and the files of `antibody.harness`, which are independent layers, so only `apps/action` can wire both. Moving it to a package is a later decision.
- **2026-11-24. The audit gained `structural_rules_configured` (weight 3).** A structural rule engine (ast-grep or Semgrep) is configured. Strict types and the linter weigh 12 each, the formatter 5.
- **2026-12-01. `antibody.ai` is organized as agents plus shared code.** Each agent folder (`reader`, `engineer`, `reviewer`, `judge`) owns its prompt, schema, tools and skills: `research` and `skills` live in `engineer/`. Code several agents use lives in `shared/` (`models`, `budget`, `clock`, `safety`, `loop`, `syntax`, `cause`). `antibody.memory` is now `antibody.ai.memory` and its import-linter layer is gone. `packages/evals` is now `packages/ai/evals`, still the module `antibody.evals`, a uv and Bun workspace member whose scripts run `uv run --project ../../..` because uv does not discover a workspace from inside another project. Its tests live in `packages/ai/tests/evals` and `antibody-evals` is a dev dependency of `antibody-ai`, with `packages/ai/turbo.json` hashing the evals sources. `antibody.trial` stays a separate package because `antibody.ai` may not import `subprocess`.
