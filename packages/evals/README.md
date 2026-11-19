# evals

Fixtures from real public repositories, anonymized, used to measure grouping and the agent.

## Responsibilities

- Store recorded review comments with their harness files and the problems a human expects.
- Measure how well the grouping finds those problems (precision and recall of finding pairs).
- Run the engineer and the critic on the top groups with a real model and report groups fixed, dropped, no change needed, budget exceeded, cost and patch paths with risk tiers.
- Keep fixtures reproducible so a change to the prompt, the threshold or the preset can be compared.

## Never

- Contain names, emails, tokens or private repository content. Fixtures are anonymized.
- Call the network or a real GitHub repository during a run.
- Hold product code. The runner lives with the code it exercises.

## Layout

```text
evals/
  fixtures/
    <word>/
      findings.json       recorded findings, anonymized, as contracts Finding
      harness/            the harness files at the recorded commit
      expected.json       recurring problems a human expects, with finding ids
  src/antibody/evals/
    fixture/              schema, load, names
    measure/              pairs and score
    run/                  grouping, agent, summary
    report/               plain text table and JSON
    cli/                  antibody-evals
```

## Fixtures

| fixture   | source                                        | findings | pull requests | expected problems |
| --------- | --------------------------------------------- | -------- | ------------- | ----------------- |
| `compass` | a public package manager monorepo, CodeRabbit | 96       | 23            | 6                 |
| `lattice` | a public Go CLI, CodeRabbit                   | 130      | 8             | 10                |
| `beacon`  | a public TypeScript app, CodeRabbit           | 147      | 25            | 6                 |

Repository names became `acme/<word>`, logins became `reviewer-one`, mentions became `@user`, emails and home folders were removed. Finding ids are `finding-NNN`. The captured bodies are public review text with the bot boilerplate stripped.

## Commands

```text
antibody-evals grouping [--fixtures-directory DIR] [--output report.json]
ANTIBODY_MODEL_KEY=... antibody-evals agent --budget-in-dollars 2 [--model-provider openrouter] [--model-preset economy] [--output report.json]
```

`grouping` calls no model. `agent` refuses to run without `--budget-in-dollars`, and the budget applies to each fixture. The first run downloads the embedding model (set `FASTEMBED_CACHE_PATH` to choose where).

## Measured grouping

Real fastembed (`BAAI/bge-small-en-v1.5`), cosine distance threshold 0.25, groups kept when they span at least 3 pull requests. Measured on 2026-11-19.

| fixture | findings | groups | expected | precision | recall |
| ------- | -------- | ------ | -------- | --------- | ------ |
| beacon  | 147      | 0      | 6        | 0.00      | 0.00   |
| compass | 96       | 4      | 6        | 0.56      | 0.09   |
| lattice | 130      | 1      | 10       | 0.20      | 0.03   |

Pairs are every two findings of one group. Precision is the share of predicted pairs a human expects. Recall is the share of expected pairs the grouping found. The expected problems are wider themes than the threshold groups, so low recall mostly says the threshold is strict for these bodies. The numbers are the baseline to beat.

## Depends on

- `antibody.contracts`, `antibody.sources`, `antibody.harness`, `antibody.agent` and `antibody.action` (it reuses the action's case builders and tools wiring).
