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

Real fastembed (`BAAI/bge-small-en-v1.5`), groups kept when they span at least 3 pull requests, raw review bodies (no reader interpretation). Measured on 2026-11-19 across the cosine distance thresholds below. 0.30 is the threshold in use.

| threshold | beacon precision / recall | compass precision / recall | lattice precision / recall |
| --------- | ------------------------- | -------------------------- | -------------------------- |
| 0.25      | 0.00 / 0.00               | 0.56 / 0.09                | 0.20 / 0.03                |
| 0.30      | 0.59 / 0.28               | 0.22 / 0.42                | 0.09 / 0.12                |
| 0.35      | 0.04 / 0.44               | 0.05 / 0.49                | 0.04 / 0.82                |
| 0.40      | 0.02 / 0.74               | 0.04 / 1.00                | 0.01 / 0.93                |

Pairs are every two findings of one group. Precision is the share of predicted pairs a human expects. Recall is the share of expected pairs the grouping found. From 0.35 up, average linkage chains most findings into one large group, so precision collapses. The fixtures carry raw bodies: in a real run the reader rewrites each comment as a short problem statement first, which should lift both numbers. Measuring that needs a model key (`antibody-evals agent`).

## Depends on

- `antibody.contracts`, `antibody.sources`, `antibody.harness`, `antibody.agent` and `antibody.action` (it reuses the action's case builders and tools wiring).
