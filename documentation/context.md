# Product context

One-line pitch: Antibody is a GitHub Action that reads your pull request reviews every few days and opens pull requests that improve your repository's AI harness, so the same review comment stops coming back.

Read this before touching product code. For the agent's behavior see [agent.md](./agent.md). For the stack and layout see [engineering.md](./engineering.md). For the threat model see [security.md](./security.md).

## The problem

The same review comments keep coming back. A bot says "use the logger, not print" on one PR, then on the next, then on the next. A human reviewer repeats "this belongs in the service layer" every week. CI fails the same way on three branches. Nobody updates `AGENTS.md`, so the coding agents keep making the same mistake and the reviewers keep writing the same comment.

Fixing the code in one PR does not help the next PR. The fix has to land in the harness: the rules, skills and configs the agents read before they write code.

## What Antibody is

A scheduled GitHub Action. The user picks the frequency. Each run:

- Collects new review feedback since the last run.
- Finds the problems that repeat across several PRs.
- Picks the smallest harness change that would stop each one.
- Opens one pull request per topic, with the original comments linked as evidence.

It never merges. A human reviews and merges every PR. In later runs it checks whether the comment stopped appearing.

## What it explicitly is NOT

- Not a code reviewer bot. It does not review your PRs. It reads the reviews other people and bots already wrote.
- Does not merge anything.
- Does not write source code, tests, CI workflows, lockfiles, dependencies, secrets, `.env` files, hooks or MCP server config.
- Does not write its own `.antibody/config.yml`. Only a human changes it.
- Not a chat assistant. There is no conversation, only a run and a PR.

If you find yourself letting the agent edit application code or run commands, stop and check. That is out of scope by design. The limits are enforced in code, see [agent.md](./agent.md) section 3.

## Who it is for

Teams that already use AI coding agents (Claude Code, Cursor, Copilot, Codex) and AI or human review on their PRs, and want the lessons from those reviews to stick. Maintainers of open source repositories with many contributors are the main case.

## Sources it reads

From the last cursor:

| source | what is read |
| --- | --- |
| bot reviews | CodeRabbit, Greptile, Copilot and other review bots |
| human reviews | review threads and submitted reviews |
| PR comments | general comments on the pull request |
| CI failures | failed checks with their logs and annotations |

Comments from authors with no relationship to the repo are ignored. Everything read from a PR is untrusted text, see [security.md](./security.md).

## The run, start to finish

1. **Collect.** Read everything new since the last cursor. No LLM.
2. **Group.** Cluster repeated problems using local embeddings. No LLM.
3. **Read the harness.** Inventory the current AI files and `.antibody/memory.md`.
4. **Agent.** For each group, build a small case file. The agent picks the smallest fix and returns a patch.
5. **Critic.** A second check rejects patches that are too big, duplicated or out of bounds.
6. **Publish.** One PR per topic, with links to the original comments. The patch is validated against the write allowlist again before anything is written.
7. **Measure.** Later runs check whether the comments behind earlier fixes stopped appearing.

Details of steps 4 to 7 are in [agent.md](./agent.md). Commands and checks are in [workflow.md](./workflow.md). What gets built next is in [plan.md](./plan.md).

## Cost model

- Collect and group use no LLM.
- A run with no new PRs costs zero.
- A group that did not change is not paid for twice.
- The agent gets a small case file per group, not the whole repo.
- Model presets: `economy`, `balanced`, `max`, on any provider Pydantic AI supports.
- A hard budget in dollars per run. When it is spent, the run stops and reports what it skipped.

## Setup

Three paths, all ending in the same setup PR (the workflow plus `.antibody/config.yml`):

1. **Web app.** The main path. Later phase.
2. **`setup-antibody` skill.** For coding agents. Lives in `packages/skills/setup/`.
3. **Optional CLI.** `uvx antibody scan` prints a ranked report of recurring problems. `uvx antibody run --dry-run` runs the full pipeline without opening PRs.

## Glossary

| term | meaning |
| --- | --- |
| finding | one normalized problem taken from one comment, review or CI failure |
| group | findings that describe the same recurring problem across PRs |
| fingerprint | stable hash of a group's content, used to skip unchanged groups |
| harness | the files that steer AI agents and reviewers: rules, skills, `AGENTS.md`, reviewer bot configs |
| case file | the small input the agent receives for one group: the group, the relevant harness files, the memory |
| patch | the agent's output: a set of file changes inside the allowlist |
| memory | `.antibody/memory.md`, a human-readable profile of the repo |
| state | `.antibody/state.json`, machine state between runs |
| cursor | the point in time (inside state) from which the next run collects |
