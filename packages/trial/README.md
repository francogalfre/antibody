# trial

The optional sandbox trial. It measures whether a proposed harness patch helps, using the team's own coding agent inside the runner.

## Responsibilities

- Create git worktrees: one with the current harness, one with the patch applied.
- Run the team's coding agent (Claude Code or Codex) headless on old tasks, with tools limited to reading and editing, with the user's own subscription or key.
- Run the repository's own check commands on each result.
- Report honest counts: runs, passes, failures. Three runs per task, never a claim from one run.
- The only package that imports `subprocess`.

## Never

- Write to GitHub or hold a write token.
- Feed review comment text to the coding agent. It sees old task titles only.
- Be imported by `antibody.agent`. The agent asks the pipeline, which calls this package.
- Report an improvement the counts do not show.

## Layout

```text
packages/trial/
  package.json
  pyproject.toml
  README.md
  src/antibody/trial/
    __init__.py
    worktree/
      __init__.py
      schema.py           worktree inputs
      create.py           add and remove a git worktree
    agent/
      __init__.py
      schema.py           coding agent command models
      enums.py            supported coding agents
      run.py              run the coding agent headless
    check/
      __init__.py
      schema.py           check command models
      run.py              run a repository check
    compare/
      __init__.py
      schema.py           before and after counts
      count.py            compare runs honestly
  tests/
    worktree/create.py
    check/run.py
    compare/count.py
```

## Depends on

- `antibody.contracts` (`TrialResult`).
- The standard library (`subprocess`), the only package allowed to use it.

## Done when

Worktrees, the headless coding agent and check running work against a fixture repository, and counts are reported honestly. See [plan.md](../../documentation/plan.md).
