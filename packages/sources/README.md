# sources

Per-source parsers that turn raw GitHub models into `Finding` objects, plus the grouping of repeated findings.

## Responsibilities

- One parser per source: coderabbit, greptile, copilot, bot (any other review bot), humans, ci.
- Strip bot boilerplate (collapsed details, badges, signatures) so the body is the actual complaint.
- Drop humans with no relationship to the repository and authors listed in `ignored_authors`.
- Group repeated findings across pull requests with fastembed embeddings and scikit-learn clustering. No LLM.
- Embed the reader's words (`interpretation.problem`) when a finding has them, the cleaned body otherwise. A group is labeled with its most central problem.
- Rank groups by recurrence, then recency, and select the top `groups_per_run`, leaving out fingerprints already seen unchanged in state.
- Remember interpreted findings for state (never the comment body) and merge them with new findings inside the lookback window.
- Measure tracked rules: effective, ineffective or pending, from the findings that kept coming after the merge.
- Read the repository history signal (reverts, repeated fixes of the same files) as one more source, with no LLM.

## Never

- Call GitHub. Raw data arrives through `antibody.github` models in the pipeline.
- Call an LLM or send text over the network (the embedding model is downloaded once, then runs locally).
- Import `antibody.agent`, `antibody.harness` or `antibody.memory`.
- Let a parser share state with another parser.

## Layout

```text
packages/sources/
  package.json
  pyproject.toml
  README.md
  src/antibody/sources/
    candidate/
      schema.py           Candidate: one comment, review or failure in a common shape
      thread.py           review threads to candidates (first comment of the thread)
      review.py           reviews to candidates
      comment.py          issue comments to candidates
      annotation.py       failed check runs to candidates
      actor.py            is the author a bot
      limits.py           log excerpt length
    identify/
      logins.py           known reviewer logins
      classify.py         candidate to FindingSource
    relationship/
      associations.py     author associations that count as unrelated
      filter.py           unrelated authors and ignored_authors
    boilerplate/
      patterns.py         regular expressions for details, badges, signatures
      limits.py           body length bounds
      strip.py            strip_boilerplate and trim_body
    finding/
      build.py            candidate and cleaned body to Finding
    fingerprint/
      compute.py          stable finding id and group fingerprint
    coderabbit/  greptile/  copilot/  bot/  humans/  ci/
      parse.py            candidate to Finding (patterns.py when the source has its own noise)
    dispatch/
      registry.py         source to parser
      parse.py            parse_candidates with the configuration applied
    grouping/
      schema.py           Embedder protocol and clustering model protocols
      limits.py           model name, cosine distance threshold, label length
      embed.py            fastembed vectors
      cluster.py          scikit-learn average-linkage clustering
      central.py          most central finding of a cluster
      label.py            first sentence label
      partition.py        positions by cluster label
      group.py            group_findings: embed, cluster, keep recurring groups
      rank.py             order groups by recurrence, then recency
      select.py           top groups for the engineer, minus seen fingerprints
      words.py            select_embedding_text: interpretation first
    remember/
      schema.py           MergeRequest
      defaults.py         author and origin given to restored findings
      convert.py          findings to RememberedFinding, no body
      restore.py          RememberedFinding back to a Finding
      merge.py            merge remembered findings inside the lookback window
    measure/
      limits.py           days to judge, ineffective threshold
      decide.py           decide_effect
      count.py            findings after the merge
      build.py            measure_rules into AntibodyMeasurement
  tests/                  mirrors src, JSON fixtures next to the tests
```

## Policy

- Bots are accepted whatever their author association: GitHub reports `NONE` for review apps such as CodeRabbit and Copilot, so the relationship filter applies to humans only.
- CodeRabbit, Greptile, Copilot and other bots produce findings from inline review threads only. Walkthroughs, summaries and review wrappers are not findings.
- Humans produce findings from thread roots, reviews and issue comments, minus one-liners and bot summon commands.

## Depends on

- `antibody.contracts` and the raw models of `antibody.github`.
- fastembed (`grouping/embed.py`), scikit-learn (`grouping/cluster.py`). Parsers use only the standard library and contract models.

## Done when

Each parser has anonymized fixture tests, as listed for `feature/collection` in [plan.md](../../documentation/plan.md).
