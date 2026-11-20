# Product context

One-line pitch: Antibody keeps your repository ready for AI coding agents. Every few days it reads what reviewers and CI keep complaining about, and opens a small pull request that improves the harness (lint rules, hooks, skills, `AGENTS.md`, `CLAUDE.md`) so the same problem does not come back.

Read this before any product decision. The agent is specified in [agent.md](./agent.md), the stack and layout in [engineering.md](./engineering.md), the threat model in [security.md](./security.md), the look and voice in [design.md](./design.md), the build order in [plan.md](./plan.md).

## The problem

Teams now write most code with agents (Claude Code, Codex, Cursor, pi, Copilot) and review it with bots (CodeRabbit, Greptile, Copilot) and people. The same comments keep coming back: "use the logger", "this belongs in the service layer", "missing validation". The code gets fixed in one PR, but nothing changes for the next one, because the harness the agent works inside never learns.

Nobody has time to maintain the harness. When someone does, they usually add more text to `AGENTS.md`, which is the weakest fix: research on context files found they often lower agent success and raise cost. What works is guardrails: lint rules, types, boundaries, hooks and checks that fail loudly when the agent slips.

## What Antibody is

A product with two parts:

- **The web app.** Sign in with GitHub, see your repositories, get a free diagnosis of each one, and add Antibody with one button. The dashboard shows every recurring problem, what Antibody did about it, why, and whether it worked.
- **The engine.** A GitHub Action that runs in the user's own CI every N days, analyzes the repo and its review history, and opens harness pull requests. It never merges.

## The user journey

1. Sign in with GitHub and install the Antibody GitHub App on chosen repositories.
2. The repository list shows what was detected in each repo: reviewers (CodeRabbit, Greptile, Copilot), linters and formatters (ESLint, Biome, Oxlint, Prettier, Ruff), type checking, tests, CI, and agent files (`AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.pi/`, `.agents/`).
3. Inside a repo, a free diagnosis before anything is installed: a harness score, what is missing, and the five problems reviewers repeated most in the last 90 days, with links.
4. "Add Antibody": pick the agents to support, the frequency, a model preset and an API key (organization default or per repository).
5. Antibody opens a setup pull request with the workflow and `.antibody/config.yml`. The user merges it.
6. The first run is the initial vaccine: one pull request that builds or fixes the harness for the chosen agents.
7. Every N days, small improvement pull requests, one topic each, with evidence and reasoning.
8. The dashboard and a weekly email or Slack digest show what changed.

## What counts as harness

Ordered from strongest to weakest. The agent prefers the strongest layer that solves the problem.

| layer | includes | risk tier |
| --- | --- | --- |
| types and structure | strict compiler options, package and folder boundaries | standard |
| lint and format | ESLint, Oxlint, Biome, Ruff, Prettier, custom rules with ast-grep or Semgrep | standard |
| verification | one check command, test and type scripts, architecture tests | standard |
| hooks and CI | git hooks (Lefthook, Husky), agent hooks (Claude Code, Cursor), CI checks | sensitive |
| skills and commands | repository skills, slash commands, subagent definitions | standard |
| instructions | `AGENTS.md`, `CLAUDE.md` at any depth, `.cursor/rules`, `copilot-instructions.md`, `.pi/`, `rules/` | standard |
| permissions and context | agent permission settings, MCP config, agent ignore files | report only |
| environment | setup scripts for cloud agents, `.env.example`, tool version files | sensitive |
| reviewers | `.coderabbit.yaml`, Greptile config, `.cursor/BUGBOT.md`, pull request template | standard |
| memory | `.antibody/memory.md` | standard |

Risk tiers are defined in [agent.md](./agent.md). Sensitive changes always ship in their own pull request with a visible label. Report-only items are explained in the pull request and never written.

## What it explicitly is NOT

- Not a code reviewer. It reads the reviews others already wrote.
- Never writes product code, functional tests, dependencies, lockfiles, secrets or `.env` files.
- Never merges and never enables auto-merge.
- Never writes its own `.antibody/config.yml`. Only a human changes it.
- Does not keep the harness or the memory only in its own database. The repository is the source of truth.

## Sources it reads

From the last cursor:

| source | what is read |
| --- | --- |
| bot reviews | CodeRabbit, Greptile, Copilot, Claude and other review bots |
| human reviews | review threads and submitted reviews |
| PR comments | general comments on the pull request |
| CI failures | failed checks with their logs and annotations |
| the repository | the harness files, configs and git history (for skills mined from repeated changes) |

Comments from authors with no relationship to the repo are ignored. Everything read from a PR is untrusted text, see [security.md](./security.md).

## The run, start to finish

1. **Collect.** New comments, reviews and CI failures since the last cursor. No LLM.
2. **Read.** A cheap model turns each new comment into a structured finding. Each comment is read once.
3. **Group.** Local embeddings cluster repeated findings. No LLM.
4. **Engineer.** The strongest model, with the repo checked out, the memory and the top groups, decides the smallest, strongest harness change.
5. **Reviewer.** A model from a different family approves or rejects the change.
6. **Trial (optional).** The team's own coding agent repeats an old task in the runner, with and without the change, to see whether the problem comes back.
7. **Publish.** One pull request per topic, validated against the write allowlist again.
8. **Measure.** Later runs check whether the problem stopped, and propose removing rules that do nothing.

Details are in [agent.md](./agent.md).

## Cost model

- The user brings an OpenRouter or Vercel AI Gateway key, so each role can use a different model with one key.
- Collect and group use no LLM. A run with no new PRs costs zero.
- Each comment is read once. An unchanged group is never sent to the expensive model again.
- Only the top groups per run reach the engineer.
- Prompt caching for the instructions that repeat.
- A hard budget in dollars per run, the cost shown in every pull request, and an estimate before spending.
- The trial uses the user's own coding agent subscription.

## Data and privacy

- No source code is stored on Antibody servers. The engine runs in the user's CI.
- The database stores problem names written by the agent, counts, links to GitHub, run costs and embeddings. Never full comment text by default.
- Anonymous, aggregated statistics across repositories (for example "the most common agent mistakes this month") are collected only with an explicit, separate opt-in at install time, and a statistic is only published when it aggregates at least 20 repositories. Public repositories can be analyzed from their public comments.

## Glossary

| term | meaning |
| --- | --- |
| harness | everything around the model that shapes how agents work in the repo, see the table above |
| finding | one normalized problem from one comment, review or CI failure |
| group | findings that describe the same recurring problem across PRs |
| problem | a group as shown to users in the dashboard, with a status: active or resolved |
| antibody | one harness change made to stop a problem |
| initial vaccine | the first pull request, which builds or fixes the whole harness |
| diagnosis | the free report shown before Antibody is installed |
| fingerprint | stable hash of a group's content, used to skip unchanged groups |
| case file | the input the engineer receives for one group |
| patch | the engineer's output: file changes inside the allowlist |
| trial | the before and after test of a change with the team's coding agent |
| memory | `.antibody/memory.md`, a human-readable profile of the repo |
| state | `.antibody/state.json`, machine state between runs |
