---
description: TypeScript rules for generated contracts, config and the future web app
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript

Full rules: `documentation/code.md`. The ones broken most often:

- Zero comments of any kind.
- No `any`, no type assertions (`as`, `!`), only `as const`.
- Top-level functions use `function`. Named exports only.
- Imports through the package name or `@/`, never `./`. `import type` for types.
- Parameters typed by a named type, never an inline object literal.
- One word per file and folder. Split by folder, not by file name.
- Files under `packages/contracts/zod/` are generated. Regenerate with `bun run generate`, never edit them.
