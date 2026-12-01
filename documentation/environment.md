# Environment

Every variable Antibody reads, and the one place each belongs. There are four places. A variable lives in exactly one of them.

| place | read by | what it holds |
| --- | --- | --- |
| `apps/web/.env` (Vercel project settings in production) | the web app, and `bun dev` for the diagnosis service | database, authentication, GitHub App, diagnosis secret, root key |
| root `.env` | `antibody scan`, `diagnose`, `run` and `antibody-evals` on your machine | a GitHub token, the model key and the model names, for local tests of the engine |
| repository **Variables** of the user's repo | the `agent` step of the workflow | which models to use |
| repository **Secrets** of the user's repo | the `agent`, `trial` and `judge` steps | the model key, the decision key, the coding agent token |

Real values never go in a file that is committed. `.env*` is ignored by git.

## Where the models go

Models are chosen by the **engine**, not by the web app. The web app never calls a model.

- **Locally**, in the root `.env`, to test `antibody run` or `antibody-evals`.
- **In a user's repository**, as GitHub Actions **Variables** (Settings, Secrets and variables, Actions, Variables tab). The workflow passes them to the `agent` step. A variable left unset means "use the preset".

| variable | example | meaning |
| --- | --- | --- |
| `ANTIBODY_MODEL_PROVIDER` | `openrouter` | `openrouter` or `vercel_ai_gateway` |
| `ANTIBODY_MODEL_PRESET` | `economy` | `economy` (default), `balanced` or `max` |
| `ANTIBODY_READER_MODEL` | `openrouter:deepseek/deepseek-v4.1-flash` | the reader, which labels the findings the parsers could not interpret. Cheap model |
| `ANTIBODY_ENGINEER_MODEL` | `openrouter:z-ai/glm-5.3` | the engineer, which designs the change. Strongest model |
| `ANTIBODY_LIGHT_ENGINEER_MODEL` | `openrouter:deepseek/deepseek-v4.1-flash` | the engineer for revisions of the cheap rungs |
| `ANTIBODY_REVIEWER_MODEL` | `openrouter:qwen/qwen3.8-flash` | the reviewer when no decision key is set. A different family from the engineer |
| `ANTIBODY_DECISION_MODEL` | `typesafe:jev-latest` | the decision model for the reviewer checklist and the judge |

A role model must use the provider prefix of the effective provider and needs a price in `packages/ai/src/antibody/ai/shared/models/prices.py`, because the dollar budget needs it. The decision model must start with `typesafe:`.

## Keys

| variable | where | meaning |
| --- | --- | --- |
| `ANTIBODY_MODEL_KEY` | root `.env` locally, repository **Secret** in a user's repo | the OpenRouter or Vercel AI Gateway key. One key serves the reader, the engineer and the reviewer. Create it with a spending limit |
| `ANTIBODY_DECISION_KEY` | same | the TypeSafe key for Jev. Optional: without it the reviewer uses a language model and the judge leaves unclear runs undetermined |
| `ANTIBODY_CONTEXT7_KEY` | repository **Secret**, exposed to the `agent` job only | optional. Lets the engineer read library documentation through Context7. Without it Context7 is queried with no key |
| `ANTIBODY_CODING_AGENT_TOKEN` | repository **Secret** | only for the optional trial: the token of Claude Code or Codex |
| `GITHUB_TOKEN` | root `.env` locally | for `antibody scan`, a read-only token is enough (`gh auth token`) |

In a user's repository the model key can instead be saved in the web app, which serves it to the `agent` job through the GitHub OIDC token. Then the repository needs no `ANTIBODY_MODEL_KEY` secret.

## Web app

All of these are validated at startup by `apps/web/src/lib/environment/schema.ts`.

| variable | meaning |
| --- | --- |
| `DATABASE_URL` | Postgres with the `vector` extension. The role must not be superuser or `BYPASSRLS` |
| `BETTER_AUTH_SECRET` | 32 characters or more. `openssl rand -base64 48` |
| `BETTER_AUTH_URL` | public origin of the app, `http://localhost:3000` in development |
| `ANTIBODY_ROOT_KEY` | 32 bytes in base64, wraps every saved model key. `openssl rand -base64 32`. Losing it makes saved keys unreadable |
| `GITHUB_APP_ID`, `GITHUB_APP_SLUG`, `GITHUB_APP_PRIVATE_KEY` | from the GitHub App, see [deploy.md](./deploy.md). The private key goes on one line with `\n` for the line breaks |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | the OAuth credentials of the same GitHub App, used to sign users in |
| `ANTIBODY_PUBLIC_URL` | https origin written into the workflow as the API URL. `http://localhost:3000` in development |
| `ANTIBODY_DIAGNOSIS_URL` | the diagnosis service. `http://localhost:8000/diagnosis` in development |
| `ANTIBODY_DIAGNOSIS_SECRET` | 32 characters or more, the same value on the web app and the service |
| `ANTIBODY_ACTION_REFERENCE` | `owner/repository/apps/action@<40 hex sha>`, what the generated workflow `uses:`. In development use the SHA of any commit of the repository |

## Commands

- `bun dev` starts the web app (port 3000) and the diagnosis service (port 8000). The service reads `apps/web/.env`, so the secret is written once.
- `bun run db:migrate` applies the database migrations using `DATABASE_URL` from `apps/web/.env`.
