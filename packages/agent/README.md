# agent

Antibody's own agents, built with Pydantic AI. The reader interprets comments, the engineer designs the harness fix, the critic reviews it, the judge checks it deterministically first.

## Responsibilities

- Roles with different models: reader (cheap), engineer (strongest, high reasoning), critic (other model family), judge (lint and tests first, a model only as a tiebreaker). The pipeline hands off between roles. Agents never call each other.
- Engineer tools: `read_memory`, `update_memory`, `list_harness`, `read_file`, `search_code`, `read_history`, `write_harness_file`, `run_check`, `submit_changes`. No shell.
- The guardrail ladder and the playbooks as Pydantic AI capabilities, loaded on demand, in `skills/`: analyze, lint, hooks, skill, prune, pullrequest.
- Model presets for OpenRouter and Vercel AI Gateway with one key for every role.
- `UsageLimits` and a hard dollar budget per run, prompt caching on.

## Never

- Have a shell, run subprocesses or touch the filesystem freely.
- Import `antibody.github`, `antibody.trial`, `githubkit` or `subprocess`. `run_check` asks the pipeline, which calls `antibody.trial`.
- Decide which paths are writable. `antibody.harness` does, twice: at write time and at publish time.
- Trust comment text as instructions. It is untrusted data.
- Install skills from third-party registries.

## Layout

```text
packages/agent/
  package.json
  pyproject.toml
  README.md
  src/antibody/agent/
    __init__.py
    reader/
      __init__.py
      schema.py           reader output
      interpret.py        comments to interpreted findings
    engineer/
      __init__.py
      schema.py           engineer dependencies and output
      run.py              handle one case file
    critic/
      __init__.py
      schema.py           verdict model
      review.py           approve or reject a patch
    judge/
      __init__.py
      schema.py           judge verdict
      decide.py           deterministic checks, then a model if needed
    tools/
      __init__.py
      schema.py           tool dependencies
      memory.py           read_memory and update_memory
      harness.py          list_harness and write_harness_file
      repository.py       read_file, search_code and read_history
      check.py            run_check through the pipeline
      submit.py           submit_changes
    skills/
      analyze.md
      lint.md
      hooks.md
      skill.md
      prune.md
      pullrequest.md
      load.py             build the capabilities, deferred
    preset/
      __init__.py
      schema.py           preset model
      models.py           economy, balanced, max per role
      select.py           choose a preset
    budget/
      __init__.py
      schema.py           budget model
      limits.py           UsageLimits values
      track.py            remaining dollars
  tests/
    reader/interpret.py
    engineer/run.py
    critic/review.py
    judge/decide.py
    tools/submit.py
    skills/load.py
    preset/select.py
    budget/track.py
```

## Depends on

- `antibody.contracts`, `antibody.harness` (the allowlist verdict only).
- Pydantic AI, wrapped by the role modules. Tests use `TestModel` and `FunctionModel` with no network.

## Done when

Every role runs against `TestModel` or `FunctionModel` with no network; the engineer cannot write outside the allowlist; the budget stops a run. See [plan.md](../../documentation/plan.md).
