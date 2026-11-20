# agent

Antibody's own agents, built with Pydantic AI. The reader labels comments, the engineer designs the harness fix, the reviewer reviews it, the judge decides deterministically first. The pipeline calls one role, takes its typed output and hands it to the next. Roles never call each other.

## Responsibilities

- Four roles, each in its own folder, each with a different model:
  - `reader/`: turns findings into the same findings with `interpretation` set. Cheap model. Labels only, never drops a finding, batches up to `FINDINGS_PER_CALL_MAX_COUNT` per call.
  - `engineer/`: one `CaseFile` (improvement or initial vaccine) to a `Patch` or a `NoChangeNeeded`. Strongest model, high reasoning.
  - `reviewer/`: approves or rejects a patch against the evidence and the memory. A different model family from the engineer in every preset.
  - `judge/`: decides if the problem repeated in a trial. A lint rule or test result passed in as a `DeterministicSignal` decides first. Only without one, a cheap model judges with the original comment as the rubric. Returns a `JudgeVerdict`.
- `loop/`: Python as director for one case file: engineer, reviewer, one revision at most, then a drop with a fixed reason. After approval it re-checks every path and the risk tier against the injected policy.
- Engineer tools in `tools/`, with no hands. Each one calls a Protocol from `tools/schema.py` that the action implements with `antibody.harness`, `antibody.memory` and `antibody.trial`:

| tool                                       | calls              | notes                                                                                                                                                              |
| ------------------------------------------ | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `read_memory`, `update_memory`             | `MemoryStore`      | a memory edit is staged as `.antibody/memory.md` in the same patch                                                                                                 |
| `list_harness`                             | `HarnessCatalog`   | files and detected tools                                                                                                                                           |
| `read_file`, `search_code`, `read_history` | `RepositoryReader` | output is escaped, quoted and capped                                                                                                                               |
| `write_harness_file`                       | `PathPolicy`       | stages only when the policy returns standard or sensitive. Report only and never get a typed refusal. One risk tier per patch (the memory file may join any patch) |
| `run_check`                                | `CheckRunner`      | returns a `CheckOutcome`; the agent job refuses (no repository code runs with the key)                                                                             |
| `submit_changes`, `decline_changes`        | none               | output tools. `submit_changes` builds the `Patch` from the staged files, with the highest staged tier, and only accepts evidence that is in the case file          |

- Playbooks in `skills/` (`analyze`, `lint`, `hooks`, `skill`, `prune`, `pullrequest`) as Pydantic AI capabilities with `defer_loading=True`. The markdown ships inside the package.
- `preset/`: `presets.json` maps `ModelPreset` times role to a model id for OpenRouter and Vercel AI Gateway, both `vendor/model`. `prices.py` holds the dollars per million tokens of every model. Tests fail when a preset model has no price or when the reviewer shares a family with the engineer.
- `budget/`: `UsageLimits` per role (request limit) plus a token limit derived from the remaining dollars, and the hard dollar budget per run (`SequentialBudget`, `run_with_budget`). Prompt caching is on for the engineer and the reviewer through the `Caching` capability.
- `prompt/`: role prompts in markdown and the escaped renderers. Every comment, file and search result reaches a model inside an escaped block.

## Never

- Have a shell, run subprocesses or touch the filesystem freely.
- Import `antibody.github`, `antibody.trial`, `githubkit` or `subprocess`. import-linter enforces it.
- Decide which paths are writable. `antibody.harness` does, at write time and again at publish time. The agent only asks the injected policy.
- Trust comment text as instructions. It is untrusted data.
- Install skills from third-party registries.

## Layout

```text
src/antibody/agent/
  reader/ engineer/ reviewer/ judge/   one role each: schema, build or run, validators
  loop/                              engineer, reviewer, one revision, path re-check
  tools/                             the engineer tools and their Protocols
  skills/                            six markdown playbooks and load.py
  preset/                            presets.json, prices, selection
  budget/                            usage limits, dollars, run_with_budget
  prompt/                            role prompts and escaped renderers
  outcome/                           typed case outcomes
  errors/
```

## What the action wires

- Implement `PathPolicy`, `MemoryStore`, `HarnessCatalog`, `RepositoryReader` and `CheckRunner`, build `EngineerDependencies`, and call `handle_case_file` with a `CaseRunInput` (the dependencies, `select_role_assignments(provider, preset)` and a `SequentialBudget`).
- Call `interpret_findings` before grouping, and `decide_if_problem_repeated` in the trial.

## Done when

Every role runs against `TestModel` or `FunctionModel` with no network; the engineer cannot write outside the allowlist; the budget stops a run.
