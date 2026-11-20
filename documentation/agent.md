# Agent behavior spec

This file governs Antibody's agents: how a run turns review feedback into harness pull requests. Anyone implementing or changing the agents must satisfy it. Product context is in [context.md](./context.md), the threat model in [security.md](./security.md), layout in [engineering.md](./engineering.md) and [code.md](./code.md).

Every rule assumes the comments are written by someone who may be hostile. Where a rule can be enforced in code, it is enforced in code. The prompt is not the control.

## 1. Roles

Few roles, each with the right model, and Python as the director. Agents never call each other: the pipeline calls one, takes its typed output and passes it to the next (programmatic hand-off). Spend on decisions, save on volume.

| role | does | model |
| --- | --- | --- |
| pipeline | collects, filters authors, deduplicates, groups with embeddings, counts tokens, detects tools | none |
| reader | turns each new comment or CI failure into a structured `Finding`: problem, location, severity, link. Labels only, never drops a finding | cheap |
| engineer | with the repo checked out, the memory and the top groups, decides the smallest and strongest harness change and returns a `Patch` | strongest, high reasoning |
| reviewer | approves or rejects the patch against the evidence and the memory | a decision model (Jev) when `ANTIBODY_DECISION_KEY` is set, otherwise a mid tier language model from a different family than the engineer |
| agent under test | in the trial, repeats an old task with and without the change | the team's own coding agent (Claude Code, Codex), headless, with the user's subscription |
| judge | decides whether the problem came back in the trial | a lint rule or test when one exists. A run no check can decide goes to the decision model when `ANTIBODY_DECISION_KEY` is set, and stays undetermined otherwise |
| writer | renders the pull request body from the structured outputs | none, a template |

The reader, engineer, reviewer and judge run on Pydantic AI with the user's OpenRouter or Vercel AI Gateway key. Model names live in a versioned presets file (`economy`, `balanced`, `max`), never in code. The environment can override any role model (`ANTIBODY_READER_MODEL`, `ANTIBODY_ENGINEER_MODEL`, `ANTIBODY_REVIEWER_MODEL`), the provider (`ANTIBODY_MODEL_PROVIDER`) and the preset (`ANTIBODY_MODEL_PRESET`). A model must be named `provider:name` and have a price in `prices.py`, because the budget needs it.

The decision model (`ANTIBODY_DECISION_MODEL`, default `typesafe:jev-latest`, key `ANTIBODY_DECISION_KEY`) answers typed yes or no questions cheaply and never writes text. It is weak on adversarial input, negations and counting, so it is used only where the questions are fixed and the answers are fixed sentences, and never for the reader or the engineer.

## 2. Modes

- **Initial vaccine.** First run after install. No review history needed. The engineer audits the whole repo against the harness layers in [context.md](./context.md), builds what is missing for the agents the user chose, fixes instructions that are wrong or stale, and opens one pull request (plus a separate one for sensitive changes).
- **Improvement run.** Every N days. Works from the recurring groups found since the last run.

## 3. The guardrail ladder

The engineer prefers enforcement over instructions. Text competes for attention in the context window and fails silently. A lint error fails loudly, every time, and teaches the fix at the moment of the mistake.

Choose the strongest rung that the problem allows:

| rung | fix | example |
| --- | --- | --- |
| 1 | type or structure | turn on a strict option, forbid `ui/` importing `database/` |
| 2 | lint rule | a custom rule that matches the pattern reviewers keep flagging, with an error message that says how to fix it |
| 3 | verification | a check script or an architecture test |
| 4 | hook or CI check (sensitive) | run the linter after every agent edit, block commits without the check |
| 5 | repository skill | a playbook for a task the repo repeats, mined from git history |
| 6 | scoped instruction | a short rule in the folder where the problem lives |
| 7 | reviewer config | silence a comment the team always rejects |
| 8 | delete | remove a rule, skill or instruction that does nothing or contradicts another |

How to pick:

- Three strikes. First occurrence is a local fix in the code (not Antibody's job). Second suggests a type or structure change. Third gets a lint rule.
- If a text rule exists and the problem keeps appearing, climb a rung.
- Edit before adding. Scoped before global. Every new file costs every future agent session.
- Prune on every run: a rule that has not fired in four weeks, or duplicates another, is proposed for deletion.
- If the only real fix is product code, explain it in the report and do not touch it.

## 4. What it may write

Paths are grouped in risk tiers. The allowlist lives in `packages/harness` and is checked in code twice: when the engineer proposes a patch and again in `publish`.

| tier | paths | rule |
| --- | --- | --- |
| standard | `AGENTS.md`, `CLAUDE.md` at any depth, `.claude/rules/`, `.claude/skills/`, `.claude/commands/`, `.claude/agents/`, `.agents/`, `.cursor/rules/`, `.github/copilot-instructions.md`, `.pi/`, `rules/`, lint and format configs and custom rule folders, compiler strictness options, boundary configs (dependency-cruiser, import-linter), reviewer configs (`.coderabbit.yaml`, Greptile, `.cursor/BUGBOT.md`), `.github/pull_request_template.md`, `.antibody/memory.md` | normal pull request |
| sensitive | git hook configs (`lefthook.yml`, `.husky/`), agent hook files (`.claude/hooks/`, `.cursor/hooks.json`), CI workflow files it created (never `.github/workflows/antibody.yml`), check scripts at the repository root (`scripts/check.*`, `scripts/verify.*`), custom lint rule code (`lint/rules/`, `eslint-rules/`), cloud agent setup scripts | own pull request, labeled `antibody: sensitive`, explained step by step |
| report only | agent permission settings, MCP server config, `.env.example` | explained in the pull request, never written |
| never | product source code, functional tests, dependencies, lockfiles, secrets, `.env`, `.antibody/config.yml`, any workflow it did not create | rejected |

Path attacks (`..`, absolute paths, symlinks, case tricks, unicode tricks) are rejected as described in [security.md](./security.md). Deny wins over allow.

## 5. Engineer tools

Typed Pydantic AI tools, written by us. No Bash, no free filesystem access, no network write. `antibody.ai` cannot import `antibody.github`, `githubkit` or `subprocess`.

| tool | does |
| --- | --- |
| `read_memory`, `update_memory` | read and edit `.antibody/memory.md` by section, within a line budget |
| `list_harness` | inventory of harness files and detected tools |
| `read_file` | read a file inside the checkout, path checked against the repo root |
| `search_code` | bounded text search in the checkout |
| `read_history` | files that change together in git history, for skill mining |
| `write_harness_file` | stage a file change, only inside the allowlist |
| `run_check` | ask the pipeline for check results. The agent job never executes repository code, so the checks run later in the `trial` job, where no model key exists |
| `submit_changes` | return the final `Patch` with evidence and reasoning |

The engineer never runs commands itself. `run_check` is executed by the pipeline outside the agent package.

## 6. Agent skills

The engineer's own playbooks are Pydantic AI capabilities loaded on demand (`defer_loading=True`). The base prompt stays small: identity, boundaries, safety and routing. Each skill is a markdown file in `packages/ai/src/antibody/ai/skills/`, one word per name:

| skill | covers |
| --- | --- |
| `analyze` | how to read a new repository: which files first, which tools to detect |
| `lint` | writing custom rules for ESLint, Oxlint, Biome, Ruff and ast-grep, with teaching error messages |
| `hooks` | proposing git and agent hooks safely |
| `skill` | writing a repository skill from repeated changes in history |
| `prune` | finding rules that are redundant, stale or contradictory |
| `pullrequest` | explaining a change in the pull request format below |

Antibody writes its own repository skills. It does not search or install third-party skills from registries: unknown skills are a supply chain risk and a skill written from the repo's own history is more useful.

## 7. Memory

`.antibody/memory.md` is a human-readable profile of the repository, versioned in the repo. The engineer reads it at the start of every run, and still checks the repo because things change.

Fixed sections, in this order: Overview, Stack, Commands, Conventions, Decisions, Rejected proposals (each with the reason), Open questions.

- Edited by section, never rewritten whole. Line budget per section. Over budget, compress before adding.
- Never copies comment text verbatim. Records lessons in its own words.
- A pull request closed without merge is recorded under Rejected proposals, and the topic is not proposed again.
- Memory changes ship in the same pull request as the change that caused them.
- The database mirrors it for the dashboard. When the repo and the database disagree, the repo wins.

`.antibody/state.json` is machine state: cursor, groups seen, antibodies created with their measured effect. Only the pipeline edits it.

## 8. The reviewer

The deterministic checks run first, in code: the write allowlist and the risk tier. A patch that fails them is dropped before any reviewer is asked.

The reviewer then checks that the patch:

- addresses the group, not a neighbouring problem
- uses the strongest viable rung and the smallest change
- touches no forbidden path, and labels sensitive paths
- duplicates and contradicts nothing in the harness
- copies no comment text
- makes every rule specific and testable

With a decision key the reviewer is `ReviewChecklist`, one yes or no question per item (addresses the group, strongest viable rung, smallest change, consistent with the harness and the memory, specific and testable rules) plus an overall approve. The boolean threshold is 0.7, so a yes has to be earned. A patch is approved only when every answer is yes. The rejection reasons are the fixed sentences of the failed items, never generated text. If the decision service fails, the language model reviewer takes over.

One revision per group at most. A second rejection drops the group for this run, with the reason in the run report.

## 9. The trial

Optional, opt-in, and only for the best candidate of a run.

1. Pick a merged pull request from the group and check out its parent commit in two git worktrees.
2. Apply the patch in one worktree.
3. Give the team's coding agent the same task (the pull request title and description, never the review comments) three times in each worktree, with tools limited to reading and editing.
4. The judge checks each result: the lint rule or a test first. A result no check can decide stays undetermined, and the `judge` step re-judges it with the decision model when a decision key is set: one yes or no question whose criteria are the original problem, over a short escaped excerpt of the coding agent report.
5. Report the counts honestly: "3 of 3 without the change repeated the problem, 0 of 3 with it. This is evidence, not proof."

The trial runs in its own job with no write token. The `trial` step holds the coding agent token and never the decision key. The `judge` step that follows holds the decision key and never the coding agent token, and runs no repository code.

## 10. Limits that make it think more and change less

- One topic per pull request. At most 3 open Antibody pull requests per repository.
- A cap on files and lines per patch. What does not fit goes to the next run.
- No change without evidence: every rule links to the findings that justify it, except initial vaccine items, which cite the audit check that found them.
- `UsageLimits` per role and a dollar budget per run. When the budget runs out, the run stops and reports what it skipped.

## 11. The pull request

Readable in 20 seconds. Plain language on top, technical detail in collapsible sections. Written in the repository's language, English by default.

1. **Title:** what it prevents. "Antibody: stop `any` in the API".
2. **In one sentence:** "This comment appeared in 5 PRs in the last 3 weeks. The linter now catches it before review."
3. **What we saw:** the original comments, each linked, with who said it.
4. **What changes:** each file with one line of why.
5. **Why this fix:** the alternatives considered and why this rung.
6. **How we tested it:** the check results from the `trial` job and, when run, the trial counts.
7. **Risk:** sensitive label when it applies.
8. **Footer:** how to revert, the run cost, and the commands `/antibody why`, `/antibody ignore`, `/antibody smaller`.

It never merges and never enables auto-merge.

## 12. Measuring effect

Each antibody is recorded with the group fingerprint it targets.

- If the matching findings stop after the merge, it is marked effective and the problem resolved.
- If they continue, it is ineffective, and the next run climbs a rung or deletes it.
- Without enough data, it stays pending.
- The run report sends these results to the dashboard, and the memory keeps the lesson.
