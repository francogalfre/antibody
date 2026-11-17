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
    prompt/      prompt.md (write rules), critic.md (checklist), load.py, render.py (quotes comments as data)
    tools/       schema.py (dependencies and Protocols), read.py, memory.py, search.py, propose.py (path check)
    outcome/     schema.py: NoChangeNeeded, PatchReady, PatchDropped, BudgetExceeded
    loop/        schema.py, budgeted.py (one budgeted agent call), propose.py (proposing agent), run.py (propose, review, one revision, path re-check), reasons.py, limits.py
    critic/      schema.py (verdict), review.py (the critic agent)
    preset/      schema.py, models.py (economy, balanced, max per provider), select.py
    budget/      schema.py, limits.py, track.py (dollars), usage.py (UsageLimits from dollars)
    errors/      exceptions.py
  tests/         mirrors src, fakes live in conftest.py, TestModel and FunctionModel only
```

## Depends on

- `antibody.contracts` only. The `SkillRegistry`, `HarnessReader`, `MemoryReader` and `PathPolicy` protocols live in `tools/schema.py`; the action injects real implementations.
- Pydantic AI, the single external library, wrapped by `loop` and `critic`. Tests use `TestModel` and `FunctionModel` with no network.

## Done when

Loop, critic, tools and model presets are implemented; `prompt.md` holds the write rules; tests pass with `TestModel` and no network. See [plan.md](../../documentation/plan.md).
