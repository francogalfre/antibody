# memory

The repository memory and the machine state kept between runs.

## Responsibilities

- Read `.antibody/memory.md`, the human-readable profile of the repository. The repository is the source of truth: the web database only mirrors it for the dashboard.
- Edit it by section within a line budget.
- Never copy comment text verbatim into memory.
- Read and write `.antibody/state.json`: cursor, groups seen, `is_vaccinated`, remembered findings (bounded), tracked rules with rung, pull request url and measured effect (bounded).
- Record a rejected proposal under Rejected proposals in Antibody's own words from a closed pull request title and a reason, dropping the oldest line when the section is full, and tell whether a topic was rejected before.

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
      schema.py           SectionEdit input
      defaults.py         file path, headings
      limits.py           line budget per section and in total
      errors.py           typed errors
      parse.py            parse memory.md text
      render.py           render memory.md text
      read.py             read memory.md through a file system
      write.py            write memory.md through a file system
      edit.py             replace, append, remove lines of one section
      guard.py            refuse verbatim copies of comment text
    state/
      __init__.py
      schema.py           GroupRecording input
      defaults.py         file paths
      read.py             load state.json
      write.py            save state.json atomically
      update.py           has seen group, record group, advance cursor
      limits.py           bounds for remembered findings and tracked rules
      vaccinate.py        mark_vaccinated
      remember.py         remember_findings_in_state
      track.py            track_rule and apply_measurements
    rejected/
      schema.py           RejectedProposal input
      defaults.py         title prefix, separator, length limits
      topic.py            extract and normalize a topic
      record.py           record_rejected_proposal within the budget
      check.py            was_topic_rejected
    storage/
      __init__.py
      schema.py           TextFileSystem protocol
      local.py            real file system
      fake.py             in memory file system for tests
  tests/
    file/read.py
    file/edit.py
    state/write.py
```

## Depends on

- `antibody.contracts` (`MemoryFile`, `StateFile`).
- Standard library only for file access and JSON, through the `TextFileSystem` protocol.

## Done when

Memory read, section edit and line budget are tested, as listed for `feature/memory` in [plan.md](../../documentation/plan.md).
