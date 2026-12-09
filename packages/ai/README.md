# ai

Antibody's own agents, built with Pydantic AI. The reader labels comments, the engineer designs the harness fix, the reviewer reviews it, the judge decides deterministically first. The pipeline calls one role, takes its typed output and hands it to the next. Roles never call each other.

## Responsibilities

- Four roles, each in its own folder with its prompt, schema and agent:
  - `reader/`: turns findings into the same findings with `interpretation` set. Cheap language model. Only sees findings the parsers could not interpret. Labels only, never drops a finding, batches up to `FINDINGS_PER_CALL_MAX_COUNT` per call.
  - `engineer/`: one `CaseFile` (improvement or initial vaccine) to a `Patch` or a `NoChangeNeeded`. Strongest language model, high reasoning. Its tools live here too, with no hands. Each one calls a Protocol from `engineer/schema.py` that the action implements with `antibody.harness`, `antibody.ai.memory` and `antibody.trial`.
  - `reviewer/`: approves or rejects a patch against the evidence and the memory. With a decision key it runs on a decision model (Jev) that answers one yes or no question per checklist item, and the rejection reasons are fixed sentences. Without one it runs on a language model of a different family from the engineer.
  - `judge/`: decides if the problem repeated in a trial. A lint rule or test result passed in as a `DeterministicSignal` decides first. Runs no check could decide can go to the decision model, which answers one yes or no question with the original problem as its criteria.
- `shared/loop/`: Python as director for one case file: up to 3 revisions, stopping on approval, budget exhaustion or a proposal identical to the previous one. The deterministic recheck runs in this order: path, tier, settings content guard, failure cause, syntax. Revisions of the cheap rungs use the light engineer.
- `shared/cause/`: the table from each `FailureCause` to the rungs it allows, and the check that rejects a patch whose rung contradicts its cause.
- `shared/syntax/`: parses staged YAML, JSON, TOML and markdown frontmatter before the reviewer sees them.
- `engineer/research/`: `read_library_docs` (Context7) and `lookup_latest_version` (npm, PyPI, crates.io, Go proxy, Maven Central, RubyGems, Packagist, NuGet). Fixed hosts, no redirects, names restricted to manifest dependencies, topic of at most 100 characters, capped untrusted output, 6 network calls per run.
- `shared/models/`: `plans.json` holds the built-in plans, keyed by plan name, with the reader, engineer and reviewer model ids and a rough cost per run. The environment can replace them (`ANTIBODY_MODEL_PLANS`). The gateway renames vendors for Vercel AI Gateway. `ModelOverrides` replaces a role model by name, and `decision` names the decision model. `prices.py` holds the dollars per million tokens of every model. `fake.py` has `ScriptedDecisionModel`, a decision model for tests that needs no network.
- `shared/budget/`: `UsageLimits` per role plus a token limit derived from the remaining dollars, and the hard dollar budget per run (`SequentialBudget`, `run_with_budget`).
- `shared/safety/`: escaping and untrusted blocks. Every comment, file, search result and agent report reaches a model inside an escaped block.
- `engineer/skills/`: playbooks (`analyze`, `lint`, `hooks`, `skill`, `prune`, `pullrequest`) as Pydantic AI capabilities with `defer_loading=True`.

| engineer tool                                | calls                                  | notes                                                                                                                                                              |
| -------------------------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `read_memory`, `update_memory`               | `MemoryStore`                          | a memory edit is staged as `.antibody/memory.md` in the same patch                                                                                                 |
| `list_harness`                               | `HarnessCatalog`                       | files and detected tools                                                                                                                                           |
| `read_file`, `search_code`, `read_history`   | `RepositoryReader`                     | output is escaped, quoted and capped                                                                                                                               |
| `write_harness_file`                         | `PathPolicy`                           | stages only when the policy returns standard or sensitive. Report only and never get a typed refusal. One risk tier per patch (the memory file may join any patch) |
| `run_check`                                  | `CheckRunner`                          | only offered when `CheckRunner.is_available`; the agent job never offers it (no repository code runs with the key)                                                                           |
| `read_library_docs`, `lookup_latest_version` | `DocumentationClient`, `VersionClient` | see `engineer/research/`; the Context7 key exists only in the agent job                                                                                            |
| `submit_changes`, `decline_changes`          | none                                   | output tools. `submit_changes` builds the `Patch` from the staged files, with the highest staged tier, and only accepts evidence that is in the case file          |

## Never

- Have a shell, run subprocesses or touch the filesystem freely.
- Import `antibody.github`, `antibody.trial`, `githubkit` or `subprocess`. import-linter enforces it.
- Decide which paths are writable. `antibody.harness` does, at write time and again at publish time. The agent only asks the injected policy.
- Trust comment text as instructions. It is untrusted data.
- Use the decision model for the reader or the engineer. It never writes text, and it is weak on adversarial input, negations and counting.
- Read `os.environ` or files. Keys and overrides arrive already resolved.
- Install skills from third-party registries.

## Layout

```text
src/antibody/ai/
  reader/     agent.py prompt.md schema.py ...      labels findings
  engineer/   agent.py prompt.md tools.py schema.py the nine tools and their Protocols
  reviewer/   agent.py decision.py prompt.md schema.py checklist.py questions.py
  judge/      agent.py decision.py prompt.md schema.py
  memory/     .antibody/memory.md and state.json
  shared/     models, budget, clock, safety, loop, syntax, cause
  engineer/skills/    six markdown playbooks and load.py
  engineer/research/  library docs and version lookup
evals/        fixtures and the antibody-evals runner (module antibody.evals)
```

## What the action wires

- Implement `PathPolicy`, `MemoryStore`, `HarnessCatalog`, `RepositoryReader` and `CheckRunner`, build `EngineerDependencies`, and call `handle_case_file` with a `CaseRunInput` (the dependencies, `select_role_assignments(ModelSelection(...))` and a `SequentialBudget`).
- Call `interpret_findings` before grouping, and `try_judge_with_decision_model` in the judge step.

## Done when

Every role runs against `TestModel`, `FunctionModel` or `ScriptedDecisionModel` with no network; the engineer cannot write outside the allowlist; the budget stops a run.
