# harness

The repository's AI harness: which files exist, how good they are, and which of them Antibody may write.

## Responsibilities

- Inventory of harness files: instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `.pi/`, `.github/copilot-instructions.md`), rules, repository skills, hooks, lint and format configuration, type configuration, CI workflows, reviewer bot configuration.
- Tool detection: which reviewers (CodeRabbit, Greptile, Copilot) and which linters (ESLint, Biome, Oxlint, Prettier, Ruff) the repository uses.
- Audit and score: what a repository has, what it lacks, and the free diagnosis shown in the web app.
- The write allowlist with risk tiers: standard, sensitive, report only, never. Checks for `..`, symlinks and absolute paths.
- The only place that decides which paths are writable.

## Never

- Write files itself. It only answers whether a path may be written, and at which tier.
- Allow source code, tests, lockfiles, dependencies, secrets, `.env`, MCP and permission configuration, or `.antibody/config.yml`.
- Look up skills in third-party registries. Antibody writes its own repository skills.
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
      enums.py            risk tiers
      schema.py           verdict model
      patterns.py         patterns per tier
      check.py            is a path writable, and at which tier
      escape.py           reject .., absolute paths and symlinks
    inventory/
      __init__.py
      schema.py           inventory models
      patterns.py         known harness file locations
      scan.py             list harness files in a checkout
    detect/
      __init__.py
      schema.py           detected tools
      patterns.py         marker files per tool
      tools.py            detect reviewers and linters
    audit/
      __init__.py
      schema.py           audit and score models
      rules.py            what a healthy harness has
      score.py            score a repository
  tests/
    allowlist/check.py
    allowlist/escape.py
    inventory/scan.py
    detect/tools.py
    audit/score.py
```

## Depends on

- `antibody.contracts`.
- The standard library only.

## Done when

The allowlist is tested for `..`, symlinks, absolute paths and every forbidden path at every tier; inventory, detection and audit work against fixture repositories. See [plan.md](../../documentation/plan.md).
