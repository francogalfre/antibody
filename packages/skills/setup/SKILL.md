---
name: setup-antibody
description: Install Antibody in a GitHub repository by opening a setup pull request that adds .github/workflows/antibody.yml and .antibody/config.yml. Use when the user asks to add, install, set up, enable or configure Antibody (the GitHub Action that turns repeated review comments and CI failures into harness pull requests) in a repository.
---

# Set up Antibody

Add Antibody to the current repository through one setup pull request. Touch only `.github/workflows/antibody.yml` and `.antibody/config.yml`. Never merge the pull request. Never write an API key to any file.

The templates are in `references/workflow.yml` and `references/config.yml`. Copy them verbatim, then replace only the `__ANTIBODY_*__` placeholders.

## 1. Check the repository

Run these and stop with a one-line explanation if one fails:

```bash
git rev-parse --is-inside-work-tree
gh repo view --json nameWithOwner,defaultBranchRef
test ! -e .github/workflows/antibody.yml
git status --porcelain
```

- It must be a git repository with a GitHub remote. If `gh` is missing or not authenticated, ask the user to run `gh auth login`.
- Note the default branch. The branch and pull request target it.
- If `.github/workflows/antibody.yml` exists, Antibody is already installed. Stop and say so.
- If the working tree has uncommitted changes, ask the user to commit or stash them first.

## 2. Ask the configuration

Ask only these questions, in one message, with the default shown. Skip any the user already answered.

| question                               | key                         | choices                                           | default       |
| -------------------------------------- | --------------------------- | ------------------------------------------------- | ------------- |
| Which coding agents does the team use? | `supported_agents`          | `claude_code`, `codex`, `cursor`, `pi`, `copilot` | `claude_code` |
| Run every how many days?               | `frequency_in_days`         | 1 to 30                                           | `3`           |
| Model provider                         | `model_provider`            | `openrouter`, `vercel_ai_gateway`                 | `openrouter`  |
| Model preset                           | `model_preset`              | `economy`, `balanced`, `max`                      | `balanced`    |
| Budget per run in dollars              | `budget_in_dollars_per_run` | above 0, at most 100                              | `1.0`         |
| Check each patch in a sandbox trial?   | `is_trial_enabled`          | true, false                                       | `false`       |

Also get the pinned Action reference, for example `francogalfre/antibody/apps/action@<full 40 character commit sha>` (the Action lives in the `apps/action` folder of a tagged release commit). Take it from the user or from the Antibody README. If you have neither, ask. Never guess it, and never use a branch or a tag: it must end in a full commit SHA.

Reject values outside the ranges above and ask again.

## 3. Write the files

```bash
git checkout -b antibody/setup
mkdir -p .github/workflows .antibody
```

### `.github/workflows/antibody.yml`

Copy `references/workflow.yml` and replace:

- `__ANTIBODY_TRIGGERS__` with the trigger lines, indented two spaces. For a daily run write `  schedule:`, then `    - cron: "0 6 * * *"`, then `  workflow_dispatch:`. For a weekly run use `0 6 * * N` with `N` the weekday (0 is Sunday). For manual runs write only `  workflow_dispatch:`. Never use `*/N` in the day of month field: it restarts every month. Keep the quotes around the cron.
- `__ANTIBODY_ACTION_REFERENCE__` with the pinned reference, in all four places. Add a trailing comment with the version when known, like the other pinned actions.
- `__ANTIBODY_API_URL__` with the Antibody web app origin, for example `https://antibody.example`, in both places. It must be `https`. When the user keeps the model key only as a repository secret and does not use the web app, use the same origin anyway: the run report is then simply not accepted.

Change nothing else. Do not add triggers, widen `permissions`, or unpin actions.

### `.antibody/config.yml`

Copy `references/config.yml` and replace:

- `__ANTIBODY_SUPPORTED_AGENTS__` with a YAML flow list, for example `[claude_code, codex]`.
- `__ANTIBODY_FREQUENCY_IN_DAYS__` with 1 for daily, 7 for weekly and 30 for manual runs.
- `__ANTIBODY_MODEL_PROVIDER__` and `__ANTIBODY_MODEL_PRESET__` with the chosen values, unquoted.
- `__ANTIBODY_BUDGET_IN_DOLLARS__` with a number such as `1.0`.
- `__ANTIBODY_TRIAL_ENABLED__` with `true` or `false`.

Leave `version: 1` and `is_dry_run: false`. Other fields (`lookback_in_days`, `sources`, `ignored_authors`) keep their defaults and are not written.

## 4. Secrets

Never write a key into the workflow, the config, the pull request or the chat log. Tell the user to run this themselves. It prompts for the value:

```bash
gh secret set ANTIBODY_MODEL_KEY
```

- `ANTIBODY_MODEL_KEY` is the OpenRouter or Vercel AI Gateway key. Recommend a key with a spending limit, so a bug can never cost more than that limit.
- Only the `agent` job reads it.
- Trial, optional: the `trial` job runs only when the repository variable `ANTIBODY_TRIAL` is `true` (`gh variable set ANTIBODY_TRIAL --body true`). It may use the secret `ANTIBODY_CODING_AGENT_TOKEN`, a token for the team's coding agent, set with `gh secret set ANTIBODY_CODING_AGENT_TOKEN`. Skip both when trial is off.

## 5. Validate

Before committing, check every item and fix the file, not the check:

- No `__ANTIBODY_` string is left: `grep -rn "__ANTIBODY_" .github/workflows/antibody.yml .antibody/config.yml` prints nothing.
- The workflow triggers only on `schedule` and `workflow_dispatch`. Never `pull_request`, `pull_request_target`, `issue_comment` or `workflow_run`.
- The top-level `permissions: {}` is present, and each job grants only what the template grants.
- Every `uses:` ends in a full 40 character SHA, including the Antibody Action.
- Both files parse as YAML, and `.antibody/config.yml` values are inside the ranges in section 2.
- `git diff --stat` shows only the two files.
- No key, token or secret value appears in either file.

## 6. Commit and open the pull request

```bash
git add .github/workflows/antibody.yml .antibody/config.yml
git commit -m "chore: add antibody"
git push -u origin antibody/setup
```

Use the repository's own commit convention if it has one. Open the pull request against the default branch with `gh pr create`, title `Antibody: set up the harness loop`, and a body like this, filled with the real values:

```text
Adds Antibody. It reads the review comments and CI failures this repository keeps repeating and opens small pull requests that improve the AI harness.

Changes
  .github/workflows/antibody.yml   new   runs every <N> days and on demand
  .antibody/config.yml             new   <agents>, <provider>, <preset>, USD <budget> per run

What each job can do
  collect   reads pull requests, checks and runs. Cannot write.
  agent     reads the repository and the findings, calls the model. Cannot write to GitHub or run commands.
  trial     optional, off unless ANTIBODY_TRIAL is true. Runs checks on the patch in a sandbox. Cannot write.
  publish   the only job that writes. Opens pull requests that touch harness files only, never product code.

Before merging: run `gh secret set ANTIBODY_MODEL_KEY` and use a key with a spending limit.
Triggers: schedule and workflow_dispatch only. No pull request or comment can start a run.
Remove: delete .github/workflows/antibody.yml and .antibody/. Nothing else changes.
```

Keep the voice plain: short sentences, numbers, exact file names, no exclamation marks, no emojis, no tool attribution. Do not merge the pull request.

## 7. Report

Tell the user the pull request URL, then the one remaining step: set `ANTIBODY_MODEL_KEY`, then merge when ready. A run can be started by hand from the Actions tab with `workflow_dispatch`.
