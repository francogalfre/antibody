# Plan

How Antibody gets built, in waves. Each wave ends with every check passing and one pull request to `main`. Rules for the code are in [code.md](./code.md), layout in [engineering.md](./engineering.md).

## Wave 0: scaffold

Branch `feature/foundation`. Done on 2026-11-16.

- Root tooling for both languages, `packages/configuration`, the vendored anti-slop plugin.
- Documentation: context, engineering, code, agent, security, workflow, this plan.
- Agent harness: `.agents/AGENTS.md`, `.agents/rules/`, `.claude/CLAUDE.md`, skills from skills.sh.
- GitHub: CI workflow, pull request template, issue templates, CODEOWNERS, Dependabot.
- One README per planned app and package. No product code.

## Wave 1: contracts

Branch `feature/contracts`. Owner: lead.

- `packages/contracts`: the models listed in [engineering.md](./engineering.md), the JSON Schema export and the Zod generation.
- Done when the schemas and Zod files regenerate with no diff and the contract tests pass.

## Wave 2: packages in parallel

One branch and one subagent per row. A subagent edits only the paths it owns and reports contract or config needs back to the lead.

| branch | owns | done when |
| --- | --- | --- |
| `feature/collection` | `packages/github`, `packages/sources` | collection works against a real public repo with a token; each parser has anonymized fixture tests; pagination and rate limits handled |
| `feature/harness-memory` | `packages/harness`, `packages/memory` | allowlist tested for `..`, symlinks, absolute paths and every forbidden path; inventory works; memory read, section edit and line budget tested; skills.sh lookup behind a `SkillRegistry` protocol with a fake |
| `feature/agent` | `packages/agent` | loop, critic, tools and model presets implemented; `prompt.md` holds the write rules; tests pass with `TestModel` and no network |
| `feature/action` | `apps/action`, `.github/workflows/` | `scan` prints the ranked report end to end; `pipeline.py` wires the packages; `action.yml`, `Dockerfile` and the three-job workflow template exist |

## Wave 3: integration and review

- The lead merges, runs the full suite from the root and fixes failures.
- A fresh subagent audits the repo against [code.md](./code.md), [agent.md](./agent.md) and [security.md](./security.md) and reports findings. The lead fixes them.

## Later

- `apps/web`: landing, guided setup, dashboard.
- The sandbox trial, billing, the database package.
