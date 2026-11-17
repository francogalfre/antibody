@../.agents/AGENTS.md

# Claude Code notes

- Rules in `.claude/rules/` are symlinks to `.agents/rules/`. Edit the files in `.agents/rules/`, never the symlinks. Skills follow the same pattern.
- Read `documentation/context.md`, `agent.md`, `security.md` and `design.md` on demand. They are not imported here to keep context small.
- Subagents get a self-contained brief: owned paths, the docs to read first, done criteria, and the instruction to run format, lint, types and tests before reporting.

@../documentation/code.md
@../documentation/engineering.md
