# memory

The repository memory and the machine state kept between runs.

## Responsibilities

- Read `.antibody/memory.md`, the human-readable profile of the repository. The repository is the source of truth: the web database only mirrors it for the dashboard.
- Edit it by section within a line budget.
- Never copy comment text verbatim into memory.
- Read and write `.antibody/state.json`: cursor, groups seen, tracked rules and their measured effect.

## Never

- Store raw comments, secrets or personal data.
- Exceed the line budget or rewrite sections it was not asked to edit.
- Decide whether a path is writable. `.antibody/memory.md` is allowed by `antibody.harness`.
- Import `antibody.agent`, `antibody.sources`, `antibody.harness` or `antibody.github`.

## Layout

```text
packages/memory/
  package.json
  pyproject.toml
  README.md
  src/antibody/memory/
    __init__.py
    file/
      __init__.py
      schema.py           sections of memory.md
      limits.py           line budget per section
      read.py             parse memory.md
      edit.py             replace one section
      render.py           write memory.md text
    state/
      __init__.py
      schema.py           state inputs
      read.py             load state.json
      write.py            save state.json
  tests/
    file/read.py
    file/edit.py
    file/render.py
    state/read.py
    state/write.py
```

## Depends on

- `antibody.contracts` (`MemoryFile`, `StateFile`).
- Standard library only for file access and JSON.

## Done when

Memory read, section edit and line budget are tested, as listed for `feature/memory` in [plan.md](../../documentation/plan.md).
