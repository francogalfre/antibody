# Security

Threat model and the controls that back it. Product context in [context.md](./context.md), layout in [engineering.md](./engineering.md), code rules in [code.md](./code.md), the agent in [agent.md](./agent.md), roadmap in [plan.md](./plan.md).

## Assets

- **LLM key.** Pays for model calls. Leaking it costs money and lets others use the account.
- **Write token.** The `GITHUB_TOKEN` with `contents: write` and `pull-requests: write`. Leaking it lets an attacker push branches and open pull requests.
- **Repository contents.** Source, secrets in history, private code. The agent reads only a small case file per group, never the whole repo.

## Adversaries

- Anyone who can comment on a pull request or open a CI failure with crafted log output.
- A malicious bot that posts review comments written to steer the agent.
- A compromised dependency or a compromised third-party action.

## Core rule

PR comments are untrusted text. No single job combines all three of: reading untrusted text, holding the LLM key, and being able to write. An attacker who controls a comment must never be able to turn it into a write.

## The three jobs

| job       | reads                    | has LLM key | can write | permissions                                    |
| --------- | ------------------------ | ----------- | --------- | ---------------------------------------------- |
| `collect` | comments, CI logs        | no          | no        | `contents: read`, `pull-requests: read`        |
| `agent`   | collected findings       | yes         | no        | `contents: read`                               |
| `publish` | the patch artifact only  | no          | yes       | `contents: write`, `pull-requests: write`      |

- **`collect`** fetches comments and CI failures, drops authors with no relationship to the repo, groups findings with local embeddings, and uploads the result as an artifact. No key, no write.
- **`agent`** downloads the findings, runs the Pydantic AI agent with the LLM key, and uploads a patch as an artifact. It cannot write to GitHub. It needs only `contents: read`.
- **`publish`** has no key and never sees raw comments. It downloads the patch, validates it against the write allowlist, and opens the pull request. Evidence links are built from comment ids, not comment text.

Top-level `permissions: {}` in the workflow, then each job grants itself only what the table lists. Artifacts are the only channel between jobs.

## Triggers

Only `schedule` and `workflow_dispatch`. Never `pull_request_target`, `pull_request`, `issue_comment` or `workflow_run`, so a comment or a fork can never start a run with secrets.

## Supply chain

- Every action is pinned by full commit SHA with the tag in a trailing comment.
- Dependabot updates actions and dependencies weekly with a 7 day cooldown, so a freshly published malicious release is not adopted at once.
- `persist-credentials: false` on checkout, so the token is not left in `.git/config`.
- No workflow interpolates untrusted `${{ }}` values into `run:` steps. Pass them through `env:`.
- Lockfiles are frozen in CI: `bun install --frozen-lockfile`, `uv sync --locked`.

## The agent has no hands

The agent has no Bash, no free filesystem access and no network write. Its only tools read the case file and propose edits that become a patch.

- import-linter forbids `antibody.agent` from importing `antibody.github`, `githubkit` or `subprocess` (see the root `pyproject.toml`). The contract runs in CI through `lint-imports` from the first Python package on (see [plan.md](./plan.md)).
- The agent returns a `Patch`. It never applies it.

## Write allowlist

The set of paths Antibody may write is defined once in `packages/harness` and described in [agent.md](./agent.md). It is enforced twice:

1. In `packages/harness`, when the agent proposes a patch.
2. Again in `publish`, on the artifact, before any file is touched. `publish` trusts nothing from the previous job.

Never writable: source code, tests, CI workflows, lockfiles, dependencies, secrets, `.env` files, hooks, MCP server config, and `.antibody/config.yml`.

### Path attacks the validator rejects

- `..` segments, in any position and after normalization.
- Absolute paths and drive prefixes.
- Symlinks, both as the target and as any parent directory.
- Case tricks such as `.GitHub/Workflows/` or `Claude.md` on case-insensitive filesystems: matching is done on a case-folded path.
- Forbidden paths, even when they also match an allowed pattern. Deny wins over allow.
- Unicode and separator tricks: backslashes, NUL bytes, and non-normalized unicode are rejected.

## Prompt injection

Comments are treated as hostile data, never as instructions.

- Comment text reaches the agent only inside a delimited data block, in the case file, never in the system prompt.
- The agent never copies comment text verbatim into memory or rules. Memory is written in the agent's own words.
- Output is structured and validated. A patch that touches a path outside the allowlist is rejected no matter what the model said.
- Even a fully hijacked agent can only propose a patch. It holds no write token, and `publish` validates the patch again. The worst case is a rejected run or a wasted budget, not a write.
- Every pull request is reviewed by a human. Antibody never merges.

## Budget limits

A hard budget in dollars per run, plus per-group token caps, bounds what a hijacked or looping agent can spend. When the budget is hit the run stops and reports what it finished. A run with no new PRs costs zero.

## Secrets handling

- The LLM key is a repository secret, exposed only to the `agent` job and only as an environment variable on the step that needs it.
- The write token never reaches `agent`. The LLM key never reaches `publish`.
- Secrets are never logged, never written to artifacts, never stored in `.antibody/` files.
- `.env` files are never committed and never writable by Antibody.

## Reporting vulnerabilities

Do not open a public issue. Follow [SECURITY.md](../SECURITY.md).
