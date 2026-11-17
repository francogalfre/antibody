# configuration

Shared TypeScript tooling configuration. It has a `package.json` (`@antibody/configuration`, private) and no source code.

## Responsibilities

- `tsconfig.base.json`: strict TypeScript with target and module `ESNext`, `moduleResolution` `bundler`, `verbatimModuleSyntax`, `noUncheckedIndexedAccess`, unused locals and parameters errors, `noEmit`, `types: ["node"]`. Exported as `@antibody/configuration/tsconfig.base.json`.
- `oxlint.json`: plugins typescript, unicorn, oxc, import and node; correctness, suspicious and perf as errors; bans `any`, non-null assertions, type assertions, ts-comment directives, `console`, warning comments, relative imports and default exports (off for `*.ts`); loads the vendored anti-slop plugin from `tools/oxlint/anti-slop/index.ts` and enables its 15 rules.
- `oxfmt.json`: ignores `.agents`, `.claude`, `documentation`, `tools`, `skills`, `evals` (inside `packages`), generated `zod` and `schema` folders and `skills-lock.json`.
- `commitlint.ts`: conventional commits with types feat, fix, refactor, docs, style, test, chore, perf, ci, build and revert; subject case unchecked; body and footer must be empty.

## Never

- Hold product code or Python tool configuration. Ruff, pyright, pytest and import-linter live in the root `pyproject.toml`.
- Be duplicated at the repo root. Tools receive these files through `--config`.

## Layout

```text
packages/configuration/
  package.json            name and exports
  README.md
  tsconfig.base.json      shared compiler options
  oxlint.json             lint rules and anti-slop plugin
  oxfmt.json              format ignore patterns
  commitlint.ts           commit message rules
```

How they are used:

- Root scripts: `oxlint --config packages/configuration/oxlint.json --deny-warnings apps packages` and `oxfmt --config packages/configuration/oxfmt.json` on the same folders.
- `lefthook.yml`: `commitlint --config packages/configuration/commitlint.ts --edit {1}` on commit, and the same oxlint and oxfmt configs on staged files.
- Packages extend `@antibody/configuration/tsconfig.base.json`.

## Depends on

- `tools/oxlint/anti-slop` for the plugin, oxlint, oxfmt and commitlint as root dev dependencies.

## Done when

Delivered in the scaffold wave. See [plan.md](../../documentation/plan.md).
