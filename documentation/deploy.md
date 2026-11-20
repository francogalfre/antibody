# Deploy

How to publish Antibody: the GitHub App, the database, the root key, the diagnosis service, the Action image and the web app. Do the steps in order. Security rules are in [security.md](./security.md), variables in `apps/web/README.md`.

## 1. GitHub App

Antibody needs one GitHub App. It signs users in, reads the repositories they install it on, and opens the setup pull request. Create **two**: one for development and one for production, so a leaked development key never reaches real repositories.

### Create it

1. On GitHub open Settings, Developer settings, GitHub Apps, **New GitHub App**. For an organization use the organization's settings instead of your own.
2. Fill the form. The name must be unique across GitHub, so use a handle in it:

| field | development | production |
| --- | --- | --- |
| GitHub App name | `antibody-dev-<your handle>` | `antibody` (the name becomes the slug and the bot login `<slug>[bot]`) |
| Description | what Antibody does, one sentence | same |
| Homepage URL | `http://localhost:3000` | the https origin of the web app |
| Redirect URI | `http://localhost:3000/api/auth/callback/github` | `https://<origin>/api/auth/callback/github` |
| Allow wildcard matching | off, a wildcard could send tokens to paths you do not control | off |
| Expire user authorization tokens | on, Better Auth renews them | on |
| Request user authorization (OAuth) during installation | **off**: when on, GitHub ignores the Setup URL | off |
| Enable Device Flow | off | off |
| Setup URL | `http://localhost:3000/installation/callback` | `https://<origin>/installation/callback` |
| Redirect on update | on | on |
| Webhook, Active | off, no receiver is built yet | off |
| Subscribe to events | none | none |
| Where can this app be installed | Only on this account | Any account |

3. Set the permissions. Anything not listed stays `No access`:

| group | permission | access | why |
| --- | --- | --- | --- |
| Repository | Contents | Read and write | read the harness files, write the setup branch |
| Repository | Pull requests | Read and write | open the setup pull request, list Antibody's pull requests |
| Repository | Workflows | Read and write | the setup pull request adds `.github/workflows/antibody.yml`. GitHub refuses it otherwise |
| Repository | Checks | Read-only | the free diagnosis reads failed checks |
| Repository | Metadata | Read-only | required by GitHub |
| Organization | Members | Read-only | lets the app know which organizations the signed-in user belongs to |
| Account | Email addresses | Read-only | the sign in reads the user's email. Without it the login fails with "email not found" |

4. Press **Create GitHub App**. You land on the app's page.

### Collect the values

All of them are on the app's settings page.

| what | where | variable |
| --- | --- | --- |
| App ID | top of the page, "About" | `GITHUB_APP_ID` |
| slug | the name in the URL `github.com/apps/<slug>` | `GITHUB_APP_SLUG` |
| Client ID | "About" | `GITHUB_CLIENT_ID` |
| Client secret | **Generate a new client secret**, copy it once | `GITHUB_CLIENT_SECRET` |
| Private key | **Generate a private key**. A `.pem` file downloads | `GITHUB_APP_PRIVATE_KEY` |

The private key goes on one line, with the line breaks written as `\n`:

```
awk 'NF {sub(/\r/, ""); printf "%s\\n",$0;}' your-key.pem
```

Paste the output as the value, without quotes. Then delete the `.pem` file or keep it in a password manager. It is never committed.

### Install it on a test repository

Open `https://github.com/apps/<slug>/installations/new`, pick your account and one test repository, and install. GitHub redirects to the setup URL, which stores the installation.

### Test the whole loop in development

`bun dev` is enough to sign in, see the diagnosis and open the setup pull request. The `antibody` workflow, though, runs on GitHub's servers and reports back to the API URL you wrote into it, so `http://localhost:3000` is unreachable from there. To test a real run, expose the web app with a tunnel (`cloudflared tunnel --url http://localhost:3000` or `ngrok http 3000`) and use that https origin as `ANTIBODY_PUBLIC_URL` and in the app's callback and setup URLs. Or deploy a preview on Vercel.

### Before the release

The bot login of the production app is `<slug>[bot]`. Set `GITHUB_APP_BOT_LOGIN` in `packages/github/src/antibody/github/pullrequests/limits.py` to it, so Antibody recognises its own pull requests.

## 2. Database

- Postgres 16 or newer with the `vector` extension (Neon, Supabase or RDS).
- Create an application role that is neither superuser nor `BYPASSRLS`, grant it the tables, and use it in `DATABASE_URL`. Row level security only protects tenants from a role like this.
- Run the migrations with the owner role: `DATABASE_URL=<owner url> bun run --filter @antibody/database migration:migrate`.

## 3. Root key

- Generate a root key once with `openssl rand -base64 32` and store it as `ANTIBODY_ROOT_KEY` in Vercel, marked Sensitive. Keep a copy in a password manager: losing it makes every saved model key unreadable.
- Never reuse the development root key in production.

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
