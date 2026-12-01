# Plan

How Antibody gets built, in phases. Each phase ends with every check passing and one pull request per branch to `main`. Rules for the code are in [code.md](./code.md), layout in [engineering.md](./engineering.md), the product in [context.md](./context.md).

Phases follow the features of the product, in the order a user meets them. A subagent edits only the paths it owns and reports contract or configuration needs back to the lead.

## Phase 0: scaffold

Done on 2026-11-16. Root tooling for both languages, `packages/configuration`, the vendored anti-slop plugin, the documentation, the agent harness (`.agents/`, `.claude/`), GitHub templates and the CI workflow, one README per planned app and package. No product code.

## Phase 1: contracts

Branch `feature/contracts`. Owner: lead.

- `packages/contracts`: the models listed in [engineering.md](./engineering.md), the JSON Schema export and the Zod generation. Adds the models the full product needs: `HarnessAudit`, `Diagnosis`, `TrialResult` and the roles' structured outputs.
- Done when the schemas and Zod files regenerate with no diff and the contract tests pass.

## Phase 2: collection and reading

Parallel branches, one subagent each.

| branch | owns | done when |
| --- | --- | --- |
| `feature/collection` | `packages/github`, `packages/sources` | collection works against a real public repo with a token; each parser has anonymized fixture tests; pagination and rate limits handled |
| `feature/harness` | `packages/harness` | inventory and tool detection work; audit and score work; the allowlist with risk tiers is tested for `..`, symlinks, absolute paths and every forbidden path |
| `feature/memory` | `packages/ai/src/antibody/ai/memory` | memory read, section edit and line budget tested; state read and write tested |

## Phase 3: the agent

Branch `feature/ai`. Owner: one subagent for `packages/ai`.

- Roles: reader, engineer, reviewer, judge, with presets for OpenRouter and Vercel AI Gateway.
- Engineer tools and the skills as Pydantic AI capabilities, as in [agent.md](./agent.md).
- Limits: `UsageLimits` and a hard dollar budget per run.
- Done when every role runs against `TestModel` or `FunctionModel` with no network, and the engineer cannot write outside the allowlist.

## Phase 4: the engine in CI

Parallel branches.

| branch | owns | done when |
| --- | --- | --- |
| `feature/action` | `apps/action`, `.github/workflows/` | `scan` prints the ranked report; `pipeline.py` wires the packages; `action.yml`, `Dockerfile` and the job workflow template exist; the initial vaccine and the improvement run both work in `--dry-run` |
| `feature/trial` | `packages/trial` | worktrees, headless coding agent and check running work against a fixture repository; counts are reported honestly |
| `feature/skills` | `packages/skills` | the `setup-antibody` skill opens a valid setup pull request |

## Phase 5: the web app

Branches `feature/database` and `feature/web`.

- `packages/database`: Drizzle schema, migrations, row level security and the encrypted key storage described in [security.md](./security.md).
- `apps/web`: GitHub sign in, repository list with tool detection, free diagnosis, the "Add Antibody" button that opens the setup pull request, a simple dashboard, API key settings. Adds the workspace entry and the API the Action reports to.
- Done when a user can sign in, see a diagnosis, install Antibody and see the first run on the dashboard.

## Phase 6: measurement and evals

- `packages/ai/evals`: fixtures from real public repositories, the run measuring fixed groups, cost and reviewer rejections.
- The measure step of the run: did a comment stop coming back. Shown on the dashboard.

## Phase 7: integration, review, launch

- The lead merges, runs the full suite from the root and fixes failures.
- A fresh subagent audits the repository against [code.md](./code.md), [agent.md](./agent.md) and [security.md](./security.md). The lead fixes the findings.
- Deploy the web app on Vercel, publish the Action, run Antibody on its own repository and on a few public ones.

## Engine v2

Done on 2026-11-24, branch `feature/engine-v2`. The reader only sees what the parsers could not interpret, failure cause hints and the cause to rung table, the revision loop with a deterministic recheck (up to 3 revisions, light engineer), research tools (Context7 and package registries), the `economy` open-weight preset as the default, language packs for every mainstream language, the full set of agent surfaces in the write allowlist, the `.claude/settings.json` content guard and the `structural_rules_configured` audit rule. Described in [agent.md](./agent.md) and [security.md](./security.md).

Next:

1. Real runs on public repositories in several languages with the `economy` preset. Read the pull requests as a user would, measure cost per run and rejection rate.
2. Deploy, following [deploy.md](./deploy.md).

## Later

- The managed plan that runs on Antibody infrastructure.
- Aggregated anonymous statistics, only with explicit opt-in.
- Paid typefaces and the full Geist Serif family when they exist.
