# Deploy

How to publish Antibody: the GitHub App, the database, the key store, the diagnosis service, the Action image and the web app. Do the steps in order. Security rules are in [security.md](./security.md), variables in `apps/web/README.md`.

## 1. GitHub App

Create it at GitHub, Settings, Developer settings, GitHub Apps.

| setting | value |
| --- | --- |
| callback URL | `https://<web origin>/api/auth/callback/github` |
| setup URL | `https://<web origin>/installation/callback` |
| webhook | off (the uninstall webhook is not built yet) |
| repository permissions | Contents: read and write. Pull requests: read and write. Workflows: read and write. Checks: read. Metadata: read |
| organization permissions | Members: read |

- Generate a private key and a client secret. They become `GITHUB_APP_PRIVATE_KEY` and `GITHUB_CLIENT_SECRET`.
- The app's bot login is `<slug>[bot]`. Set `GITHUB_APP_BOT_LOGIN` in `packages/github/src/antibody/github/pullrequests/limits.py` to it before the release, so Antibody recognises its own pull requests.

## 2. Database

- Postgres 16 or newer with the `vector` extension (Neon, Supabase or RDS).
- Create an application role that is neither superuser nor `BYPASSRLS`, grant it the tables, and use it in `DATABASE_URL`. Row level security only protects tenants from a role like this.
- Run the migrations with the owner role: `DATABASE_URL=<owner url> bun run --filter @antibody/database migration:migrate`.

## 3. Key store

- Create an AWS KMS symmetric key. Give the web app's identity `kms:Encrypt` and `kms:Decrypt` on it, ideally with a condition on the `organization_id` encryption context.
- Set `KEY_WRAPPER=aws`, `AWS_REGION` and `AWS_KMS_KEY_ID`. `KEY_WRAPPER=local` is refused in production.

## 4. Action image

- Run the `release` workflow from the Actions tab with a version such as `0.1.0`. It builds `apps/action/Dockerfile`, pushes `ghcr.io/francogalfre/antibody-action`, writes the digest into `apps/action/action.yml` on a release commit and tags `v0.1.0`.
- Make the GHCR package public so user workflows can pull it.
- The Action reference is `francogalfre/antibody/apps/action@<full sha of the release commit>`. It becomes `ANTIBODY_ACTION_REFERENCE`.

## 5. Diagnosis service

- Run `uvicorn antibody.action.service.main:app` from the Action image (any container host), behind https.
- Set `ANTIBODY_DIAGNOSIS_SECRET` (32 characters or more) on the service and on the web app with the same value.
- Point `FASTEMBED_CACHE_PATH` at the cache already warmed in the image, so the first request does not download the model.

## 6. Web app

- Create a Vercel project with root directory `apps/web` and the monorepo installed from the root.
- Set every variable listed in `apps/web/README.md`. `ANTIBODY_PUBLIC_URL` and `BETTER_AUTH_URL` are the https origin of the project.
- Add the domain, then update the GitHub App callback and setup URLs if they changed.

## 7. First run

1. Sign in, install the GitHub App on the Antibody repository itself, and open the diagnosis.
2. Save a model key with a spending limit (OpenRouter or Vercel AI Gateway), or plan to add it as the `ANTIBODY_MODEL_KEY` repository secret. Optionally add a TypeSafe key as the `ANTIBODY_DECISION_KEY` secret: the reviewer and the trial judge then run on the cheap decision model (Jev).
3. Press "Add Antibody" and merge the setup pull request after reading it.
4. In the repository settings, create the `antibody-agent` environment restricted to the default branch.
5. Run the `antibody` workflow by hand once. Read the pull requests it opens as a user would.
6. Repeat on two or three public repositories before announcing.

## Known limits of the first version

- The uninstall webhook that deletes an organization's rows is not built.
- `publish` uses the job's `GITHUB_TOKEN`, which GitHub never allows to change workflow files. A sensitive patch that touches a CI workflow Antibody created will fail to publish until `publish` uses a GitHub App token.
- The trial needs the coding agent CLI (`claude` or `codex`) in the runner. The image does not ship it, so the trial reports that the agent is missing.
- Repository checks never run in the `agent` job, by design. Check results come from the trial.
