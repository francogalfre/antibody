# Tools for agents: check script, MCP, shared memory

Use this for rung 3 gaps (agents cannot verify their work), a missing pointer to the memory, and services agents must query. Every command and package you write must be one you saw in a manifest or CI file in this checkout.

## A verify script: `scripts/check.sh`

Write it only when the repository has several separate verify commands (lint, types, tests) and no single entry point that chains them. If a root `check`, `verify` or `validate` script, Makefile target or justfile recipe already exists, do not add a second one: point the instruction file at it.

Rules, enforced by code (a refused file comes back with a fixed sentence):

- Shell only, in `scripts/check.sh` or `scripts/verify.sh`. It is a sensitive change: its own patch, no standard files mixed in.
- Every command is one the manifests already declare: a package script (`bun run lint`, `npm run test`), a Makefile target (`make check`), a justfile recipe (`just test`), or a detected tool (`uv run ruff check .`, `uv run pytest`, `npx vitest run`).
- No network, no `curl`, no `sh -c`, no `eval`, no absolute path, no `..`, no pipe to a shell. Chain with `&&`, `;` or one command per line.
- Copy the commands from `package.json` scripts, the Makefile, the justfile or the CI workflow. Do not add flags you did not see.
- No loops or `if` blocks. A flat list of commands, `set -e` first so the first failure stops it.
- Say how to fix a failure: end with `echo` lines only when a command fails in a way the tool output does not explain. Usually the tool output is enough.

Then stage, in the same patch, the pointer: the one line in the root instruction file that says `Verify with scripts/check.sh`. If that file is standard tier and the script is sensitive, they cannot share a patch: submit the script, and put the pointer in `not_fixed` for the next run.

Shape:

```sh
#!/usr/bin/env bash
set -e
bun run lint
bun run typecheck
bun run test
```

## MCP configuration: report only

`.mcp.json` is report only, you cannot write it. Propose it only when the repository already depends on a service with an official MCP server, and name the exact server in `not_fixed` so the maintainer can add it:

- `@playwright/mcp` when `playwright` or `@playwright/test` is a dependency.
- `@stripe/mcp` when `stripe` is a dependency.
- `@supabase/mcp-server-supabase` when `@supabase/supabase-js` is a dependency.

Check the package with `lookup_latest_version` first. Never propose an MCP server for a service the repository does not use, and never one that needs a secret you would have to invent.

## Shared memory for agents

Antibody keeps `.antibody/memory.md`: stack, commands, decisions, gotchas. The audit rule `shared_memory_referenced` passes when an instruction file mentions `.antibody/memory.md`, or a decision log (`adr/`, `decisions/`) exists.

When the audit fails it, edit the root `AGENTS.md` (or the root instruction file the repository uses) with one line, in the section about commands or conventions: `Read .antibody/memory.md before you start: it holds the stack, the commands and the decisions already made.` Do not copy memory content into the instruction file.

## Skills

Repository skills are in `skill`. A skill file is validated by code: `name` and `description` frontmatter, the name equal to its folder.
