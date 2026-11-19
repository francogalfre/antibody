# Propose hooks safely

Use this for rung 4: a hook or CI check that makes the right behavior automatic. Hooks and check scripts are sensitive. They ship in their own pull request, labeled `antibody: sensitive`, and the pull request must explain every step.

## When a hook is the right rung

- A lint rule or a type option cannot catch it, and
- the problem is "the agent forgot to run the check" or "a commit skipped the check".

If a lint rule can do it, use the lint rule.

## Git hooks (Lefthook, Husky)

- Extend the hook tool the repository already uses. Never add a second one.
- Run the repository's own commands (the scripts in the manifest). Do not invent commands.
- Keep it fast: format and lint on staged files in pre-commit, heavier checks in pre-push or CI.
- Never use `--no-verify` tricks, `curl`, `eval`, downloads or network calls in a hook.
- Never write secrets, tokens or absolute paths.

## Agent hooks

- Only after-edit hooks that run the repository's linter or formatter on the changed file are in scope.
- Agent permission settings and MCP configuration are report only. Describe them in the pull request notes. You cannot write them.

## CI workflows

You may only touch a workflow file Antibody created itself. For any other workflow, describe the change as a note and do not write it. Never add `pull_request_target`, never interpolate untrusted values into `run:` steps, pin actions by full commit SHA.

## Explain it

In the summary, list each hook step in plain language: when it runs, what it runs, what happens when it fails, and how to turn it off. Stage a hook change on its own: the code refuses to mix it with standard files.
