# action

The GitHub Action (Docker image) and the optional Typer CLI. It wires the packages into one run and owns the files users install in their repository.

## Responsibilities

- `pipeline.py` calls the packages top to bottom: load configuration and memory, collect, group, skip unchanged groups, build case files, run the agent and the critic, validate the patch, publish. It holds no logic of its own.
- CLI: `antibody scan` prints a ranked report of recurring problems with no LLM. `antibody run --dry-run` runs the full pipeline and prints the patch without opening pull requests.
- `action.yml` and a multi-stage `Dockerfile` that package the run as a Docker action.
- The user-facing workflow template with jobs `collect` (reads comments, no key, no write), `agent` (has the LLM key, cannot write, returns a patch), `trial` (optional, runs the team's coding agent with no write) and `publish` (no key, never sees raw comments).
- Two modes: the initial vaccine on the first run (audit the harness and propose the base) and the improvement run every N days.
- Reports a `RunReport` to the web app API with the GitHub OIDC token, and fetches the model key the same way when the user stored it there.
- The publish step validates the patch against the write allowlist from `antibody.harness` before opening the pull request.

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
