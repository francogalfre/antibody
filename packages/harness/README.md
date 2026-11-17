# harness

The repository's AI harness: which files exist, which of them Antibody may write, and where skills come from.

## Responsibilities

- Inventory of AI files: `AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, `.claude/skills/`, `.agents/`, `.cursor/rules/`, `.github/copilot-instructions.md` and reviewer bot config.
- The write allowlist: writable patterns, forbidden patterns, and checks for `..`, symlinks and absolute paths.
- skills.sh lookup behind a `SkillRegistry` protocol, with a fake for tests.
- The only place that decides which paths are writable.

## Never

- Write files itself. It only answers whether a path may be written.
- Allow source code, tests, CI workflows, lockfiles, dependencies, secrets, `.env`, hooks, MCP config or `.antibody/config.yml`.
- Import `antibody.agent`, `antibody.sources`, `antibody.memory` or `antibody.github`.

## Layout

```text
packages/harness/
  package.json
  pyproject.toml
  README.md
  src/antibody/harness/
    __init__.py
    allowlist/
      __init__.py
      schema.py           verdict model
      patterns.py         writable and forbidden patterns
      check.py            is a path writable
      escape.py           reject .., absolute paths and symlinks
    inventory/
      __init__.py
      schema.py           inventory inputs
      patterns.py         known harness file locations
      scan.py             list harness files in a checkout
    skills/
      __init__.py
      schema.py           SkillRegistry protocol and skill model
      lookup.py           find a skill by topic
      registry.py         skills.sh client
  tests/
    allowlist/check.py
    allowlist/escape.py
    inventory/scan.py
    skills/lookup.py
    skills/fake.py        in memory SkillRegistry for tests
```

## Depends on

- `antibody.contracts`.
- httpx (`skills/registry.py`). The allowlist and inventory use only the standard library.

## Done when

The allowlist is tested for `..`, symlinks, absolute paths and every forbidden path; the inventory works; skills.sh lookup sits behind `SkillRegistry` with a fake. See [plan.md](../../documentation/plan.md).
