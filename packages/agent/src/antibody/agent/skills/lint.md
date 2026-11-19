# Write a custom lint rule

Use this for rung 2 of the ladder: reviewers keep flagging a pattern that a tool can match.

## Pick the tool the repository already runs

- ESLint: a local plugin with a rule module, or `no-restricted-syntax` and `no-restricted-imports` for simple cases.
- Oxlint: its JS plugin API, or `no-restricted-imports` style configuration. Check the version in the lockfile before using a plugin feature.
- Biome: `noRestrictedImports`, `noRestrictedGlobals` and GritQL plugins for custom patterns.
- Ruff: configuration only. Use `banned-api`, `flake8-tidy-imports`, `per-file-ignores` and selected rule sets. Ruff has no custom rule plugins.
- ast-grep: a YAML rule in `sgconfig.yml` with `rule`, `message` and `fix`. Use it when the language has no plugin story or the pattern is structural.

Never add a new tool when the repository already runs one that can express the rule.

## The rule

1. Match the exact pattern from the evidence, nothing wider. A rule that flags good code gets switched off.
2. Scope it to the folder where the problem lives.
3. Add a test or a fixture file that shows one failing and one passing example, when the tool supports it.
4. Add the rule to the existing configuration. Edit before adding files.

## The error message teaches

The message appears in the agent's context at the moment of the mistake. It must say:

- what is wrong, in one clause
- why the repository forbids it
- what to write instead, with a short example

Good: `Do not import the database from ui code. The ui layer must stay renderable without a connection. Call a loader in app/data and pass the result in as a prop.`

Bad: `Invalid import.`

## Check it

Stage the files, then call `run_check` with `lint`. The agent job refuses to run repository code, so expect a refusal and say in the summary that the rule was not run. Keep the rule narrow so it cannot fire on existing code. Never fix existing code to satisfy the rule: product code is outside your write set.
