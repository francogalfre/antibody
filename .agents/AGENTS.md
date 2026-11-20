# Antibody

Antibody is a GitHub Action that reads the review comments and CI failures a repository keeps getting, groups the ones that repeat, and opens pull requests that improve the repository's AI harness so the same comments stop coming back.

All project documentation lives in `documentation/`. There is no other source of truth: if a rule is not written there, it is not a rule.

| file | what it covers | read it before |
| --- | --- | --- |
| `documentation/context.md` | What Antibody is and is not, sources, the run, cost, setup paths, glossary | any product decision |
| `documentation/engineering.md` | Stack, layout, polyglot monorepo, package boundaries, contracts, locked decisions | creating or moving any file |
| `documentation/code.md` | Naming, one-word files, docstrings, separated schemas, small functions, imports, types, anti-slop | writing any line of code |
| `documentation/agent.md` | Antibody's own agents: inputs, fix ladder, write allowlist, memory, reviewer, skills | touching `packages/ai`, `packages/harness` or `packages/memory` |
| `documentation/security.md` | Threat model, the job split, allowlist enforcement, the web app and database | touching workflows, the agent, publish or secrets |
| `documentation/design.md` | Visual system: palette (red means problem, stone means immunity), typography, components, logo, voice, PR style | any UI, copy, image, README or pull request text |
| `documentation/workflow.md` | Commands, hooks, branches, commits, pull requests, closing out a change | committing or opening a pull request |
| `documentation/environment.md` | Every environment variable and the one place it belongs, where the models go, `bun dev` | adding or changing a variable, or running locally |
| `documentation/github-app.md` | The development and production GitHub Apps: description, form, permissions, values, checks, fixes | creating or changing the GitHub App |
| `documentation/deploy.md` | GitHub App, database, root key, Action release, diagnosis service, web app, first run | deploying or releasing |
| `documentation/plan.md` | Waves, owners, done criteria | starting a new piece of work |

## Rules that apply to every change

- Work on a branch named `<type>/<what-it-does>`, never on `main`. Every change ends in a pull request to `main`.
- Commits are one-line conventional commits. No body, no footer, no co-author line. Pull requests carry no co-author line and no "Generated with Claude Code" attribution.
- No comments in TypeScript. In Python, docstrings only on functions (Google style), never on modules, classes or packages.
- Types live in `schema.py`, enums in `enums.py`, behavior in its own one-word module, one function does one thing.
- Never open a pull request before the user has reviewed the code and approved it.
- Never use the em dash character.
- When a decision is not covered, resolve it from the principles in `documentation/`, then write it down in `engineering.md` under locked decisions with the date.

Path-scoped rules live in `.agents/rules/`. Installed skills live in `.agents/skills/`. Vendored skills are third party: when one disagrees with `documentation/`, `documentation/` wins (for example, skills that suggest mocking or comments).
