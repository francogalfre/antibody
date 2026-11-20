# GitHub App

Antibody uses one GitHub App to sign users in, read the repositories they install it on, and open the setup pull request. Create two: one for development, one for production. A key that leaks from development then never reaches a real repository.

The variables it produces are listed in [environment.md](./environment.md). The rest of the launch is in [deploy.md](./deploy.md).

## The description

Paste this into the description box of both apps. It is what people read before they install.

```markdown
Antibody keeps your repository ready for AI coding agents.

Every few days it reads the review comments and CI failures your team keeps repeating, groups the ones that come back, and opens a small pull request that improves the harness: lint rules, types, hooks, skills and agent instructions. The same comment stops coming back.

**Reads** pull request reviews, comments and failed checks. Comments from people with no relationship to the repository are ignored.

**Writes** only through pull requests: agent instructions, lint and type configuration, repository skills, hooks and reviewer configuration. Hooks and CI changes always arrive in their own labeled pull request.

**Never** merges, and never touches product code, tests, dependencies, lockfiles or secrets.

Your source code is not stored by Antibody. The engine runs in your own CI.
```

## Permissions, and why

Anything not listed stays `No access`. Each row is what you will be asked to approve at install time.

| group | permission | access | why Antibody needs it |
| --- | --- | --- | --- |
| Repository | Contents | Read and write | reads the harness files and writes the setup branch |
| Repository | Pull requests | Read and write | opens the setup pull request and lists Antibody's own |
| Repository | Workflows | Read and write | the setup pull request adds `.github/workflows/antibody.yml`. GitHub refuses it otherwise |
| Repository | Checks | Read-only | the free diagnosis reads failed checks |
| Repository | Metadata | Read-only | required by GitHub, selected for you |
| Organization | Members | Read-only | tells the app which organizations the signed-in user belongs to |
| Account | Email addresses | Read-only | the sign in reads the user's email. Without it the login fails with "email not found" |

Subscribe to no events. The three that appear (Installation target, Meta, Security advisory) are informational and there is no webhook to receive them.

## Development app

Create it at GitHub, Settings, Developer settings, GitHub Apps, **New GitHub App**.

| field | value |
| --- | --- |
| GitHub App name | `antibody-dev-<your handle>`. It must be unique across GitHub, and the name becomes the slug |
| Description | the text above |
| Homepage URL | `http://localhost:3000` |
| Redirect URI | `http://localhost:3000/api/auth/callback/github` |
| Allow wildcard matching | off, a wildcard could send tokens to paths you do not control |
| User-to-server token expiration (tab Optional features) | on, which is the default. Better Auth renews the tokens. Older forms showed it as "Expire user authorization tokens" |
| Request user authorization (OAuth) during installation | **off**. When on, GitHub ignores the Setup URL, and the Setup URL is what stores the installation |
| Enable Device Flow | off |
| Setup URL | `http://localhost:3000/installation/callback` |
| Redirect on update | on, so adding or removing repositories also updates the installation |
| Webhook, Active | off, no receiver is built yet. Then no URL or secret is asked |
| Permissions | the table above |
| Where can this app be installed | Only on this account |

## Production app

The same form, with these changes:

| field | value |
| --- | --- |
| GitHub App name | `antibody`. The bot login becomes `antibody[bot]` |
| Homepage URL | the https origin of the web app, for example `https://antibody.dev` |
| Redirect URI | `https://<origin>/api/auth/callback/github` |
| Setup URL | `https://<origin>/installation/callback` |
| Where can this app be installed | **Any account** |

Use a new client secret and a new private key. Never reuse the development ones. If you change the domain later, update the Redirect URI and the Setup URL on the app.

For an organization, create the app from the organization's settings instead of your own, so it does not depend on one person's account.

## Collect the values

On the app's settings page, after creating it:

| what | where | variable |
| --- | --- | --- |
| App ID | top of the page, "About" | `GITHUB_APP_ID` |
| slug | the app name in lowercase with hyphens. Confirm it with the **Public page** link in the left sidebar: it is the last part of `github.com/apps/<slug>`. A private app returns 404 there when you are signed out | `GITHUB_APP_SLUG` |
| Client ID | "About" | `GITHUB_CLIENT_ID` |
| Client secret | General tab, section **Client secrets**, between "About" and "Basic information". **Generate a new client secret**. It is shown once | `GITHUB_CLIENT_SECRET` |
| Private key | General tab, section **Private keys**, at the very bottom after "IP allow list". **Generate a private key**. A `.pem` file downloads and GitHub keeps no copy | `GITHUB_APP_PRIVATE_KEY` |
| Permissions | the **Permissions & events** tab in the left sidebar | check them against the table above |

The private key goes on one line, with the line breaks written as `\n`:

```bash
awk 'NF {sub(/\r/, ""); printf "%s\\n",$0;}' your-key.pem
```

Paste the output as the value, without quotes. Then move the `.pem` file to a password manager and delete it from Downloads. It is never committed.

The development values go in `apps/web/.env`. The production values go in the Vercel project settings, marked Sensitive.

## Install it on a test repository

Open `https://github.com/apps/<slug>/installations/new`, choose your account and one test repository, and install. GitHub sends you to the Setup URL, which stores the installation.

## Check that it works

1. `bun dev`, then open `http://localhost:3000` and sign in with GitHub. You land on the repositories page.
2. The test repository is listed. If the list is empty, the installation was not stored: open the install link again.
3. Open the repository, then its diagnosis page. It shows a score from the free harness audit.
4. Press **Add Antibody**, fill the form and open the setup pull request. It appears in the test repository with `.github/workflows/antibody.yml` and `.antibody/config.yml`. Read it before you merge anything.

## If something fails

| symptom | cause |
| --- | --- |
| "redirect_uri is not associated with this application" | the Redirect URI on the app is not exactly `<BETTER_AUTH_URL>/api/auth/callback/github` |
| sign in fails with "email not found" | the Email addresses account permission is missing |
| the repositories page is empty after installing | the Setup URL is wrong, or "Request user authorization during installation" is on |
| the setup pull request fails with a 403 or 404 | the Workflows permission is missing. After changing permissions the installer must accept the new ones on the installation page |
| a 422 when the diagnosis loads | the Checks permission is missing |
| `GITHUB_APP_PRIVATE_KEY` is rejected | it is not one line with `\n`, or the quotes were pasted with it |

## Before the first release

The bot login of the production app is `<slug>[bot]`. Set `GITHUB_APP_BOT_LOGIN` in `packages/github/src/antibody/github/pullrequests/limits.py` to it, so Antibody recognises its own pull requests.

A run in development cannot reach `http://localhost:3000` from GitHub's servers. To test a real workflow run, expose the web app with a tunnel (`cloudflared tunnel --url http://localhost:3000` or `ngrok http 3000`) and use that https origin as `ANTIBODY_PUBLIC_URL`, in the Redirect URI and in the Setup URL. Or deploy a preview on Vercel.
