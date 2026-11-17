# tools

Vendored third party code. Nothing here is written by this project.

## Responsibilities

- `tools/oxlint/anti-slop` is the Oxlint plugin vendored from the yunta repo. `packages/configuration/oxlint.json` loads it and enables its rules.

## Never

- Follow the naming and comment rules of [code.md](../documentation/code.md). Vendored code is exempt.
- Be reformatted. `oxfmt.json` and `lefthook.yml` exclude `tools/`.
- Be edited to fit repo style. Update it by copying a newer upstream version.

## Layout

```text
tools/
  oxlint/
    anti-slop/
      index.ts            plugin entry
      rules/              one file per rule
      shared/             helpers shared by rules
```

## Depends on

- Oxlint and `@oxlint/plugins`.

## Done when

Delivered in the scaffold wave. See [plan.md](../documentation/plan.md).
