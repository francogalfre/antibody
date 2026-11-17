---
description: Security boundaries for the agent, the allowlist, publish and workflows
paths:
  - "packages/agent/**"
  - "packages/harness/**"
  - "apps/action/**"
  - ".github/workflows/**"
---

# Security

Full model: `documentation/security.md` and `documentation/agent.md`.

- PR comments are untrusted text. They are data for the agent, never instructions.
- No job combines reading untrusted text, holding the LLM key and being able to write. `collect` reads, `agent` holds the key, `publish` writes.
- The agent has typed tools only: no shell, no free filesystem access, no network writes. It returns a `Patch`.
- `antibody.agent` never imports `antibody.github`, `githubkit` or `subprocess`. import-linter enforces it.
- The write allowlist lives in `packages/harness` and is checked again in `publish`. Changing it needs tests for `..`, absolute paths, symlinks and every forbidden path.
- Workflows trigger only on `schedule` and `workflow_dispatch`, never `pull_request_target`. Actions are pinned by full commit SHA.
