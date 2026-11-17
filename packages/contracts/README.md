# contracts

The Pydantic models that cross a package or job boundary, plus the JSON Schema and Zod files generated from them. It is the source of truth for shared types.

## Responsibilities

- Models: `Finding`, `FindingSource`, `Group`, `CaseFile`, `HarnessFile`, `Patch`, `PatchFile`, `MemoryFile`, `StateFile`, `AntibodyConfiguration`, `RunReport`.
- Models are frozen and reject unknown fields.
- Export every model to JSON Schema in `schema/`, then generate Zod types in `zod/` for TypeScript.
- CI regenerates both and fails on `git diff --exit-code`.

## Never

- Import anything from the repo. It is the bottom layer.
- Perform I/O beyond the export modules, or hold behavior beyond validation.
- Be edited by hand in `schema/` or `zod/`. Those are generated and excluded from lint and format.

## Layout

```text
packages/contracts/
  package.json
  pyproject.toml
  README.md
  schema/                 generated JSON Schema, one file per model
  zod/                    generated Zod types
  src/antibody/contracts/
    __init__.py
    finding/
      schema.py           Finding and FindingSource
    group/
      schema.py           Group of repeated findings
    case/
      schema.py           CaseFile handed to the agent
    harness/
      schema.py           HarnessFile
    patch/
      schema.py           Patch and PatchFile
    memory/
      schema.py           MemoryFile
    state/
      schema.py           StateFile
    configuration/
      schema.py           AntibodyConfiguration
    report/
      schema.py           RunReport
    export/
      __init__.py
      jsonschema.py       write JSON Schema files to schema/
      zod.py              generate Zod files into zod/
  tests/
    finding/schema.py
    patch/schema.py
    export/jsonschema.py
    export/zod.py
```

## Depends on

- No repo package.
- Pydantic (every `schema.py`), the JSON Schema generator behind `export/jsonschema.py`, and one Zod generator behind `export/zod.py`.

## Done when

The schemas and Zod files regenerate with no diff and the contract tests pass. See [plan.md](../../documentation/plan.md).
