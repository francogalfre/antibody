# What a great harness has

Use this to audit a repository and to choose what to add. Every item must be grounded in files you have seen in the checkout.

## The checklist, in order

1. One shared instruction file at the root, `AGENTS.md`. Other agents get a thin pointer to it, never a copy.
   - Claude Code reads `CLAUDE.md`: make it one line, `@AGENTS.md`, plus Claude only notes.
   - Gemini CLI reads `GEMINI.md` (or any name set in `context.fileName`), and supports `@file.md` imports.
   - Copilot reads `.github/copilot-instructions.md`, and also `AGENTS.md` anywhere in the tree. Cursor, Codex and pi read `AGENTS.md`.
   - The nearest `AGENTS.md` to the edited file wins, so nested files are the scoping tool for monorepos.
2. A short root file, under about 100 lines. Keep only what an agent cannot learn from the code:
   - exact commands to verify work (install, one test file, all tests, lint, typecheck, format)
   - misleading places (a legacy folder that must not be copied, a folder that looks unused but is not)
   - decisions that are not in the code, and anything reviewers had to correct twice
   - Delete anything the code already says, tutorials, and long walls of text.
3. Path-scoped rules for folder concerns: `.claude/rules/*.md` with `paths`, `.cursor/rules/*.mdc` with `globs`, `.github/instructions/*.instructions.md` with `applyTo`, or a nested `AGENTS.md`. Scope by glob. One concern per file.
4. Exact verify commands, copied from the manifest scripts or CI, never invented. An agent that can run a check fixes its own mistakes.
5. Machine checks over prose: strict types, linter rules, import boundaries, and at least one real structural rule (ast-grep or Semgrep, or a custom rule in the linter already in use) that matches a pattern this repository really gets wrong.
6. Hooks for rules with no exceptions: run the formatter or linter after an edit, block edits to protected folders, run the check before an agent stops. Hooks are sensitive changes, in their own patch.
7. Skills for workflows the repository repeats (release, migration, adding an endpoint). One folder with `SKILL.md`, a `description` that says what it does and when to use it, and only steps the agent cannot guess.
8. Project scripts agents can call (`scripts/check.sh`), chaining only commands the manifests declare, with output that says how to fix a failure. Few tools, clear names, no overlap. Load `tools` for the rules.
9. A shared decision log for agents (`.antibody/memory.md` or a notes file): decisions, gotchas, rejected ideas, so no session relearns them.
10. MCP configuration only when the repository already depends on a service with an official MCP server. It is report only for you: list the server in `not_fixed`. Load `tools`.

## Fix a recurring comment: the strongest rung

Ask in this order, stop at the first yes:

1. Can a type, a stricter compiler option or a module boundary make the mistake impossible?
2. Can a linter or structural rule match the pattern? Write it with a message that says what is wrong, why, and what to write instead.
3. Can a check script or architecture test verify it? Print how to fix it.
4. Must it run every time? Propose a hook or CI step as a sensitive patch.
5. Is it a repeated multi-step task? A repository skill.
6. Otherwise one scoped rule, in the folder where it happens, in one sentence that can be tested.

Text that agents already ignore does not get a second copy: climb a rung, or delete the first copy.

Example. Reviewers keep flagging `console.log` in `src/server/`:

- Weak: add "do not use console.log" to the root `AGENTS.md`.
- Strong: an ESLint `no-console` error scoped to `src/server/**`, with `no-restricted-syntax` message `Use the logger from src/server/log.ts. console output is lost in production.`

Example of a real structural rule (ast-grep, `rules/nodefault.yml`):

```yaml
id: no-default-export
language: typescript
rule:
  pattern: export default $A
message: Use a named export. Default exports break rename tools and make imports inconsistent.
severity: error
```

with `sgconfig.yml` at the root: `ruleDirs: [rules]`.

## Never

- Invent a path, command, script, tool or version. If you did not see it in the checkout or a manifest, do not write it.
- Add an empty or placeholder config, a rule that matches nothing, or a file the audit would credit without it doing work.
- Copy the same instruction into several agent files. One source, pointers elsewhere.
- Write a long file. Past a screen of text, split it by path or turn it into a skill or a check.
- Write rules agents can already infer from the code, vague advice ("write clean code"), or emphasis in capitals. A rule that keeps being missed needs enforcement, not shouting.
- Add a tool or dependency when an installed one can express the rule.
- Touch product code, dependencies or secrets.

## Small shape of a good entry file

```markdown
# Commands

- Test one file: `uv run pytest path/to/test.py`
- Lint: `uv run ruff check .`
- Types: `uv run pyright`

# Conventions

- Errors go through `app/errors.py`, never raise bare strings
- `app/legacy/` is live, do not copy its patterns

# Gotchas

- Integration tests need `DATABASE_URL`, see `.env.example`
```

## Sources

- Claude Code best practices: https://code.claude.com/docs/en/best-practices
- Effective context engineering: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Writing tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- AGENTS.md: https://agents.md
- Copilot repository instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- Gemini CLI GEMINI.md: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md
- pi skills: https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md
