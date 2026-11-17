# contracts

The Pydantic models that cross a package or job boundary, plus the JSON Schema and Zod files generated from them. It is the source of truth for shared types.

## Responsibilities

- Models: `Finding`, `FindingSource`, `Group`, `CaseFile`, `HarnessFile`, `Patch`, `PatchFile`, `MemoryFile`, `StateFile`, `AntibodyConfiguration`, `RunReport`.
- Models are frozen and reject unknown fields.
- Export every model to JSON Schema in `schema/` with `uv run python -m antibody.contracts.export.run`, then generate Zod types in `zod/` with `bun generate.ts`. Both run through `bun run generate`.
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
  tsconfig.json
  generate.ts             reads schema/, writes zod/ with json-schema-to-zod
  README.md
  schema/                 generated JSON Schema, one file per model
  zod/                    generated Zod types
  src/antibody/contracts/
    __init__.py
    base/
      model.py            ContractModel: frozen, rejects unknown fields
      patterns.py         shared regular expressions
    finding/
      schema.py           Finding
      enums.py            FindingSource, FindingOrigin
    group/schema.py       Group of repeated findings
    case/schema.py        CaseFile handed to the agent
    harness/
      schema.py           HarnessFile
      enums.py            HarnessFileKind
    patch/
      schema.py           Patch, PatchFile
      enums.py            PatchAction, FixKind
      limits.py           title length limit
      messages.py         validation error messages
    memory/
      schema.py           MemoryFile, MemorySection
      enums.py            MemorySectionName
    state/schema.py       StateFile, SeenGroup, TrackedRule
    configuration/
      schema.py           AntibodyConfiguration
      enums.py            ModelPreset
      defaults.py         defaults and bounds
    report/schema.py      RunReport
    export/
      registry.py         the exported models by file name
      inline.py           inline $ref and $defs so each schema is self-contained
      build.py            build one model's schema
      write.py            write every schema file to a directory
      run.py              entry point that writes to schema/
  tests/                  mirrors src, for example tests/patch/schema.py
```

## Depends on

- No repo package.
- Pydantic (every `schema.py`) and Pydantic's JSON Schema export (`export/`). `generate.ts` uses `json-schema-to-zod` to produce Zod.

## Done when

The schemas and Zod files regenerate with no diff and the contract tests pass. See [plan.md](../../documentation/plan.md).
