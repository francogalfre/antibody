# Security

Threat model and the controls that back it. Product context in [context.md](./context.md), layout in [engineering.md](./engineering.md), code rules in [code.md](./code.md), the agent in [agent.md](./agent.md), roadmap in [plan.md](./plan.md).

## Assets

- **LLM key.** Pays for model calls. Leaking it costs money and lets others use the account.
- **Write token.** The `GITHUB_TOKEN` with `contents: write` and `pull-requests: write`. Leaking it lets an attacker push branches and open pull requests.
- **Repository contents.** Source, secrets in history, private code. The engine runs in the user's CI, so source code never reaches Antibody servers. The free diagnosis is the one exception: the diagnosis service reads harness files, manifests and review comments through the GitHub API with a read-only installation token scoped to one repository, and stores none of them.
- **Stored API keys.** OpenRouter or Vercel AI Gateway keys saved in the web app. A breach would expose every customer at once.
- **The database.** Problem names, counts, links, run costs and embeddings for every connected repository.

## Adversaries

- Anyone who can comment on a pull request or open a CI failure with crafted log output.
- A malicious bot that posts review comments written to steer the agent.
- A compromised dependency or a compromised third-party action.

## Core rule

PR comments are untrusted text. No single job combines all three of: reading untrusted text, holding the LLM key, and being able to write. An attacker who controls a comment must never be able to turn it into a write.

## The jobs

| job       | reads                    | has LLM key | can write | permissions                                    |
| --------- | ------------------------ | ----------- | --------- | ---------------------------------------------- |
| `collect` | comments, CI logs        | no          | no        | `contents: read`, `pull-requests: read`, `checks: read`, `actions: read` |
| `agent`   | collected findings, library documentation and registry versions | yes | no | `contents: read`, `id-token: write`, environment `antibody-agent` |
| `trial`   | the patch, old PR titles | no (coding agent token in the `trial` step, decision key in the `judge` step, never both) | no | `contents: read`                     |
| `publish` | the patch artifact only  | no          | yes       | `contents: write`, `pull-requests: write`, `id-token: write` |

- **`collect`** fetches comments and CI failures, drops authors with no relationship to the repo, groups findings with local embeddings, and uploads the result as an artifact. No key, no write.
- **`agent`** downloads the findings, runs the Pydantic AI agent with the LLM key, and uploads a patch as an artifact. It holds the optional decision key and the optional Context7 key (`ANTIBODY_CONTEXT7_KEY`) next to the model key. It cannot write to GitHub and never executes repository code. Its only outbound network access, besides the model provider, is HTTPS to Context7 and the package registries listed in [agent.md](./agent.md) section 5. Its `id-token` permission exists only to fetch the model key from the Antibody API, which serves it only to the `antibody-agent` environment of the default branch. Users restrict that environment to the default branch.
- **`trial`** is optional. It runs the team's coding agent headless on old tasks, with tools limited to reading and editing, never on review comment text. It runs the repository checks and judges with their results only. It holds the coding agent token and nothing else, and cannot write to GitHub. A second step of the same job, `judge`, holds the decision key only: it reads `trial.json`, asks the decision model one fixed yes or no question per undetermined run over an escaped excerpt of the coding agent report, and rewrites the counts. It runs no repository code and no text of a model reaches the pull request. The `trial` step refuses to start when `ANTIBODY_DECISION_KEY` is in its environment, and the coding agent only receives its own token.
- **`publish`** has no key and never sees raw comments. It downloads the patch, validates it against the write allowlist, recomputes the risk tier, and opens the pull request. Evidence links are built from comment ids, not comment text. Every model-written string in the pull request is neutralized: HTML escaped, links outside this repository removed, mentions broken. Its `id-token` permission only posts the run report.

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

- import-linter forbids `antibody.ai` from importing `antibody.github`, `githubkit` or `subprocess` (see the root `pyproject.toml`). The contract runs in CI through `lint-imports` from the first Python package on (see [plan.md](./plan.md)).
- The agent returns a `Patch`. It never applies it.

## Research tools

The engineer can read library documentation (Context7) and look up the latest package version. They are the only network access of `antibody.ai`, so they are built to not leak and not be steered:

- Hosts are fixed in code: `context7.com`, `registry.npmjs.org`, `pypi.org`, `crates.io`, `proxy.golang.org`, `search.maven.org`, `rubygems.org`, `repo.packagist.org`, `api.nuget.org`. HTTPS only, redirects are not followed.
- Names are restricted to dependencies parsed from the repository manifests. A comment or a log cannot make the agent send an arbitrary name to a registry.
- The topic is at most 100 characters from a safe character set, so no repository content or secret fits in a request.
- At most 6 network calls per run, a timeout and a response size cap. Output is capped and treated as untrusted data, never as instructions.
- The Context7 key lives only in the `agent` job, as an environment variable on the step. It never reaches `collect`, `trial` or `publish`, and it is never logged.

## Write allowlist

The set of paths Antibody may write is defined once in `packages/harness` and described in [agent.md](./agent.md). It is enforced twice:

1. In `packages/harness`, when the agent proposes a patch.
2. Again in `publish`, on the artifact, before any file is touched. `publish` trusts nothing from the previous job.

Risk tiers (standard, sensitive, report only, never) are defined in [agent.md](./agent.md) section 4. Never writable: product source code, functional tests, dependencies, lockfiles, secrets, `.env` files, `.antibody/config.yml`, and any workflow Antibody did not create. Sensitive paths (hooks, CI checks, setup scripts) are allowed only in their own labeled pull request. `.claude/settings.json` and `.cursor/hooks.json` are sensitive, but only a change to the `hooks` key passes, and a new hook command is refused when it uses the network, a shell string or a path outside the repository (content guard in `antibody.harness.settings`). Other agent settings (`.claude/settings.local.json`, `.gemini/settings.json`, `.codex/`) and MCP config are report only. `.pre-commit-config.yaml` is sensitive. New manifests, lockfiles and source files of any language are never writable.

### Path attacks the validator rejects

- `..` segments, in any position and after normalization.
- Absolute paths and drive prefixes.
- Symlinks, both as the target and as any parent directory.
- Case tricks such as `.GitHub/Workflows/` or `Claude.md` on case-insensitive filesystems: matching is done on a case-folded path.
- Settings content: any key other than `hooks` in an agent settings file, and unsafe hook commands, even when the path is allowed.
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

## The web app and the database

- Sign in with GitHub through Better Auth. Repository access mirrors GitHub: a user sees a repository only while GitHub says they can read it.
- Tenant isolation by organization with Postgres row level security, tested in CI.
- API keys use envelope encryption: each key has its own AES-256-GCM data key, bound to its organization and provider, and the data key is wrapped by a root key that lives only in a Vercel Sensitive environment variable (`ANTIBODY_ROOT_KEY`). A stolen database is useless without that variable. Plain keys never reach logs, the frontend (last 4 characters only) or the database.
- The Action fetches the key at run time from the Antibody API, authenticated with the GitHub OIDC token of that repository and workflow, uses it and discards it. Users can instead keep the key as a GitHub secret.
- The Action never holds database credentials. It posts a `RunReport` to the API, authenticated with OIDC, and the API validates it against the contract.
- Users are told to create keys with a spending limit.
- Uninstalling the GitHub App deletes the organization's rows, including embeddings.

## Data collection and consent

- Source code and full comment text are not stored by default.
- Aggregated, anonymous statistics across repositories require an explicit opt-in checkbox at install time, separate from the terms of service.
- A statistic is published only when it aggregates at least 20 repositories. Private repository names never appear.
- Public repositories can be analyzed from their public comments.

## Reporting vulnerabilities

Do not open a public issue. Follow [SECURITY.md](../SECURITY.md).
