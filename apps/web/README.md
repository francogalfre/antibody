# web

The product's front door and control room: landing, GitHub sign in, repository list, free diagnosis, guided setup, model keys and the dashboard. Next.js App Router with React Server Components, Tailwind v4, Better Auth with GitHub, Drizzle through `@antibody/database`. Deployed on Vercel.

## Responsibilities

- Landing page with the dark cinematic mood of [design.md](../../documentation/design.md).
- GitHub sign in with Better Auth, sessions in the database.
- Repository list: only repositories the installation covers and the signed-in user can read, with the tools detected by the last diagnosis.
- Free diagnosis: the Python engine computes it. The page posts `{ repository, installationToken }` to `ANTIBODY_DIAGNOSIS_URL` and validates the answer with the `diagnosis` Zod schema of `@antibody/contracts`.
- "Add Antibody": a form saved to settings, then a Server Action that opens the pull request `antibody/setup` with `.github/workflows/antibody.yml` and `.antibody/config.yml`, rendered from `apps/action/template` at runtime (the `__ANTIBODY_*__` placeholders). The model key is never written to a file.
- Settings: OpenRouter or Vercel AI Gateway key, envelope encrypted through `@antibody/database/keys`, only the last four characters are shown.
- API for the Action, authenticated only with the GitHub Actions OIDC token (`jose`, issuer, audience `antibody`, `job_workflow_ref` must be `<repository>/.github/workflows/antibody.yml@...`, event `schedule` or `workflow_dispatch`, repository must be installed):
  - `POST /api/runs` validates a `RunReport` and stores the run, problems, evidence links (ids and URLs only, never comment text), pull requests and measurements.
  - `POST /api/keys/model` returns the decrypted model key of the repository's organization, with `Cache-Control: no-store`. It is never logged.
- Dashboard per repository: problems (red active, stone resolved) with evidence links, pull requests with rung, risk tier and measurement, cost per run.

## Never

- Hold source code or full comment text.
- Show a number without a link to its source.
- Write to a repository other than through the setup pull request.
- Import Python code. The only bridge is the generated Zod types.

## Layout

```text
apps/web/
  public/branding/   mark.svg, favicon.svg and the two mood images as WebP
  src/
    app/             routes only: landing, repositories, settings, installation callback, api
    authentication/  Better Auth server, tables, session helpers, sign in and out actions
    environment/     one zod schema for every variable, read lazily
    persistence/     lazy database and key wrapper, transaction type, helpers
    organization/    organization id from the GitHub account, workspace, sync, authorization
    github/          installation tokens, user installations, repository access filter
    setup/           form schema, template rendering, pull request body, branch and pull request
    diagnosis/       request, parse, store, report view
    reports/         RunReport to rows mapping, storage, installed repository lookup
    oidc/            token verification and workflow claim checks
    keys/            encrypted key storage and actions
    settings/        settings storage and key form
    dashboard/       queries and views
    landing/         hero and steps
    components/      logo, header, tag, dot, empty and shadcn style ui
  tests/             bun test, mirrors src
```

## Environment

Every variable is validated by `src/environment/schema.ts` when it is first read, never at import time, so `bun run build` needs no environment. Copy `.env.example` to `.env.local` and fill it in.

| variable                                   | meaning                                                                   |
| ------------------------------------------ | ------------------------------------------------------------------------- |
| `DATABASE_URL`                             | Postgres URL, role must not be superuser or `BYPASSRLS`                   |
| `KEY_WRAPPER`                              | `local` or `aws`                                                          |
| `LOCAL_ROOT_KEY`                           | `local`: 32 bytes as base64                                               |
| `AWS_REGION`, `AWS_KMS_KEY_ID`             | `aws`                                                                     |
| `BETTER_AUTH_SECRET`                       | at least 32 characters                                                    |
| `BETTER_AUTH_URL`                          | public origin of the app                                                  |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | OAuth credentials of the GitHub App itself (user to server tokens)        |
| `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`  | the GitHub App, newlines may be written as `\n`                           |
| `GITHUB_APP_SLUG`                          | used for the install link                                                 |
| `ANTIBODY_PUBLIC_URL`                      | https origin written into the workflow as the API URL                     |
| `ANTIBODY_DIAGNOSIS_URL`                   | the Python diagnosis service, https (http://localhost outside production) |
| `ANTIBODY_DIAGNOSIS_SECRET`                | at least 32 characters, sent as `Authorization: Bearer`                   |
| `ANTIBODY_ACTION_REFERENCE`                | `owner/repository@<40 hex sha>`, what the workflow `uses:`                |

## GitHub App

- Setup URL: `<BETTER_AUTH_URL>/installation/callback`. Callback URL: `<BETTER_AUTH_URL>/api/auth/callback/github`.
- Repository permissions: contents write, pull requests write, workflows write, metadata read, checks read. Account permission: email addresses read, and organization members read (to confirm an owner).

## Access model

Organization ids are derived from the GitHub account id (UUID v5), so the API can open the right row level security scope from the OIDC `repository_owner_id` claim without a lookup that RLS would block. A user sees an organization only if GitHub lists the installation for them, and a repository only if it is in both the installation and the user's own list. Saving keys and opening the setup pull request require an owner of the account.

## Commands

- `bun run dev`, `bun run build`, `bun run start`.
- `bun run check:types` runs `next typegen` then `tsc`.
- `bun run test` runs `bun test` on the pure logic: template rendering, OIDC verification with a local key pair, report mapping, repository access, organization id.

## Done when

A user can sign in, see a diagnosis, install Antibody and see the first run on the dashboard.
