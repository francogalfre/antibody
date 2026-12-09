# action

The GitHub Action (Docker image) and the optional Typer CLI. It wires the packages into one run and owns the files users install in their repository.

## Responsibilities

- `pipeline.py` calls the packages top to bottom: load configuration and memory, collect, group, skip unchanged groups, build case files, run the agent and the reviewer, validate the patch, publish. It holds no logic of its own.
- CLI: `antibody scan` prints a ranked report of recurring problems with no LLM. `antibody run --dry-run` runs the full pipeline and prints the patch without opening pull requests.
- `action.yml` and a multi-stage `Dockerfile` that package the run as a Docker action.
- The user-facing workflow template with jobs `collect` (reads comments, no key, no write), `agent` (has the LLM key, cannot write, returns a patch), `trial` (optional, two steps: `trial` runs the team's coding agent with its token, then `judge` re-judges the undetermined runs with the decision key, never both in one step) and `publish` (no key, never sees raw comments).
- Two modes: the initial vaccine on the first run (audit the harness and propose the base) and the improvement run every N days.
- Reports a `RunReport` to the web app API with the GitHub OIDC token, and fetches the model key the same way when the user stored it there.
- The publish step validates the patch against the write allowlist from `antibody.harness` before opening the pull request.

## Commands

- `antibody scan --repository owner/name`: ranked recurring problems, no model.
- `antibody diagnose --repository owner/name`: harness audit and top problems as `Diagnosis` JSON, no model.
- `antibody run --dry-run` (default): runs the four jobs locally and prints patches and pull request bodies, never writes to GitHub.
- `antibody step <collect|agent|trial|judge|publish>`: one workflow job or step, the entry point of the Docker image.

## Environment

Optional overrides read by `overrides/` from the step environment (never from files): `ANTIBODY_MODEL_PROVIDER`, `ANTIBODY_MODEL_PRESET`, `ANTIBODY_READER_MODEL`, `ANTIBODY_ENGINEER_MODEL`, `ANTIBODY_LIGHT_ENGINEER_MODEL`, `ANTIBODY_REVIEWER_MODEL` and `ANTIBODY_DECISION_MODEL` (default `typesafe:jev-latest`). Model names are `provider:name`. The preset is `economy` unless configured. Keys: `ANTIBODY_MODEL_KEY`, `ANTIBODY_DECISION_KEY` and the optional `ANTIBODY_CONTEXT7_KEY` (library documentation for the engineer, agent job only). `antibody run`, `scan`, `diagnose` and `antibody-evals` also load a `.env` file from the current directory first, without overriding variables that are already set. `antibody step` never does.

## Diagnosis service

`antibody.action.service.main:app` is an ASGI app (Starlette) with `POST /diagnosis` taking `{"repository": "owner/name", "installationToken": "..."}` and returning `Diagnosis` JSON. Every request needs `Authorization: Bearer <ANTIBODY_DIAGNOSIS_SECRET>` (compared in constant time); without it, or when the variable is not set, the answer is 401. It reads the repository tree through the GitHub API, so it needs no checkout. Deploy it as a container (`uvicorn antibody.action.service.main:app` from the image venv) or as a Vercel Python function exposing `app`. The first request downloads the local embedding model unless `FASTEMBED_CACHE_PATH` points to a warmed cache.

## Build and release

The Docker image builds from the repository root: `docker build -f apps/action/Dockerfile .`. A Docker action built from a subfolder only sees that folder, so the action runs a published image.

- `action.yml` on `main` points at `docker://ghcr.io/francogalfre/antibody-action:edge`, a mutable tag. Never reference `main` from a workflow.
- `.github/workflows/release.yml` (manual, with a version input) builds the image, pushes `:<version>` and `:edge` to GHCR, rewrites the `image:` line of `apps/action/action.yml` to the pushed digest (`docker://ghcr.io/francogalfre/antibody-action@sha256:...`), commits that and pushes only the tag `v<version>`. The tagged commit is the release commit.
- The setup always pins `francogalfre/antibody/apps/action@<release commit sha>`, whose `action.yml` carries the digest. That is the only supported way to run the action.

## Jobs and what they hold

- `collect`: GitHub token, read only. Parses comments, never runs repository code.
- `agent`: the model key and an OIDC token. It never executes repository code: `run_check` is not offered here and the engineer says the change was not checked. Its read tools refuse credential files.
- `trial`: only the coding agent token, no model key. It runs the repository's own lint or test command inside throwaway worktrees and judges by exit status. A run with no matching check is undetermined and is not counted. The trial needs the coding agent CLI (`claude` or `codex`) available inside the action container. The image does not ship it, so the trial is reported as unavailable ("coding agent not installed") in the run report until a custom image adds it.
- `publish`: the write token. It validates every path again, one risk tier per pull request, and opens pull requests against the repository default branch read from the API.

## Never

- Contain pipeline logic beyond calling one package function per step.
- Trigger on `pull_request_target`. The template only uses `schedule` and `workflow_dispatch`, with actions pinned by SHA.
- Give one job the LLM key, raw comments and a write token together.
- Hold database credentials. It talks to the web app API only.
- Merge pull requests.

## Layout

```text
apps/action/
  package.json            scripts that call uv run
  pyproject.toml          uv workspace member, entry point antibody
  action.yml              Docker action definition and inputs
  Dockerfile              multi-stage image
  README.md
  workflow/
    template.yml          the workflow users copy
  src/antibody/action/
    __init__.py
    pipeline/
      __init__.py
      schema.py           pipeline inputs and outputs
      run.py              the top to bottom pipeline
    command/
      __init__.py
      schema.py           CLI options
      scan.py             antibody scan
      run.py              antibody run --dry-run
    publish/
      __init__.py
      validate.py         check the patch against the allowlist
      open.py             branches and pull requests through antibody.github
  tests/
    pipeline/run.py
    command/scan.py
    command/run.py
    publish/validate.py
    publish/open.py
```

## Depends on

- Every other Python package: contracts, github, sources, harness, memory, agent, trial.
- Typer (`command`), pydantic-settings for environment (`pipeline`).

## Done when

`scan` prints the ranked report end to end; `pipeline.py` wires the packages; `action.yml`, `Dockerfile` and the job workflow template exist; both modes run in `--dry-run`. See [plan.md](../../documentation/plan.md).
