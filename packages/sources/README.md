# sources

Collectors and per-source parsers that turn raw GitHub data into `Finding` objects, plus the grouping of repeated findings.

## Responsibilities

- One parser per source: coderabbit, greptile, copilot, humans, ci.
- Normalize every comment or failure to a `Finding` with a stable fingerprint.
- Drop authors with no relationship to the repository.
- Group repeated findings across pull requests with fastembed embeddings and scikit-learn. No LLM.
- Rank groups by how often they recur.
- Read the repository history signal (reverts, repeated fixes of the same files) as one more source, with no LLM.

## Never

- Call GitHub. Raw data arrives through `antibody.github` in the pipeline.
- Call an LLM or send text over the network.
- Import `antibody.agent`, `antibody.harness` or `antibody.memory`.
- Let a parser share state with another parser.

## Layout

```text
packages/sources/
  package.json
  pyproject.toml
  README.md
  src/antibody/sources/
    __init__.py
    coderabbit/
      schema.py           coderabbit comment markers
      parse.py            comment to Finding
    greptile/
      schema.py
      parse.py
    copilot/
      schema.py
      parse.py
    humans/
      schema.py
      parse.py
    ci/
      schema.py
      parse.py            failed check annotation to Finding
    relationship/
      schema.py           author relationship rules
      filter.py           drop unrelated authors
    fingerprint/
      normalize.py        strip noise from comment text
      compute.py          stable fingerprint
    grouping/
      schema.py           grouping inputs
      limits.py           similarity threshold and minimum group size
      embed.py            fastembed vectors
      cluster.py          scikit-learn clustering
      rank.py             order groups by recurrence
  tests/
    coderabbit/parse.py
    greptile/parse.py
    copilot/parse.py
    humans/parse.py
    ci/parse.py
    relationship/filter.py
    fingerprint/compute.py
    grouping/cluster.py
```

## Depends on

- `antibody.contracts`.
- fastembed (`grouping/embed.py`), scikit-learn (`grouping/cluster.py`). Parsers use only the standard library and contract models.

## Done when

Each parser has anonymized fixture tests, as listed for `feature/collection` in [plan.md](../../documentation/plan.md).
