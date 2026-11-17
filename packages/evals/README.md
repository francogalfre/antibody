# evals

Fixtures from real public repositories, anonymized, used to measure the agent.

## Responsibilities

- Store recorded review threads, reviews, comments and check annotations with their harness files.
- Measure which groups the agent fixes, the cost per run and the critic rejection rate.
- Keep fixtures reproducible so a change to the prompt or preset can be compared.

## Never

- Contain names, emails, tokens or private repository content. Fixtures are anonymized.
- Call the network or a real GitHub repository during a run.
- Hold product code. The runner lives with the code it exercises.

## Layout

```text
evals/
  README.md
  fixtures/
    <repository>/
      findings.json       recorded findings, anonymized
      harness/            the harness files at the recorded commit
      expected.json       groups a good run should fix
```

## Depends on

- `antibody.contracts` for the fixture formats and `antibody.agent` for the run being measured.

## Done when

Not scheduled yet. It starts once `feature/agent` is merged, see [plan.md](../../documentation/plan.md).
