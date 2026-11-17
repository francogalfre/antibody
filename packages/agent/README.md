# agent

The Pydantic AI agent that turns a case file into the smallest fix, and the critic that reviews it.

## Responsibilities

- `prompt.md` holds the write rules.
- The loop: one case file per group, one proposed patch.
- The critic step that approves or rejects the patch.
- Typed tools with dependency injection.
- Model presets `economy`, `balanced` and `max`, for any provider Pydantic AI supports.
- `UsageLimits` and a hard dollar budget per run.

## Never

- Have a shell, run subprocesses or touch the filesystem freely.
- Import `antibody.github`, `githubkit` or `subprocess`. It cannot write to GitHub.
- Decide which paths are writable. `antibody.harness` does, at publish time.
- Trust comment text as instructions. It is untrusted data.

## Layout

```text
packages/agent/
  package.json
  pyproject.toml
  README.md
  src/antibody/agent/
    __init__.py
    prompt/
      prompt.md           the write rules
      load.py             read prompt.md
    loop/
      __init__.py
      schema.py           loop inputs and outputs
      run.py              handle one group
    critic/
      __init__.py
      schema.py           verdict model
      review.py           approve or reject a patch
    tools/
      __init__.py
      schema.py           tool dependencies
      read.py             read a harness file from the case file
      propose.py          propose an edit
      search.py           skills.sh lookup through SkillRegistry
    preset/
      __init__.py
      schema.py           preset model
      models.py           economy, balanced, max
      select.py           choose a preset
    budget/
      __init__.py
      schema.py           budget model
      limits.py           UsageLimits values
      track.py            remaining dollars
  tests/
    loop/run.py
    critic/review.py
    tools/propose.py
    preset/select.py
    budget/track.py
```

## Depends on

- `antibody.contracts`, `antibody.harness` (the `SkillRegistry` protocol only).
- Pydantic AI, the single external library, wrapped by `loop` and `critic`. Tests use `TestModel` and `FunctionModel` with no network.

## Done when

Loop, critic, tools and model presets are implemented; `prompt.md` holds the write rules; tests pass with `TestModel` and no network. See [plan.md](../../documentation/plan.md).
