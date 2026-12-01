# Code style

These rules apply to every line of Python, TypeScript and config in this repo. They are not preferences. Ruff, pyright, Oxlint and the anti-slop plugin enforce some of them; review enforces the rest. Lint passing is the floor, not the ceiling.

The goal: a stranger can read the agent in an afternoon. Long explicit names, small functions with one job, types separated from behavior, no cleverness.

## Language

- Code, identifiers, docs, log messages and commit messages are in English.
- Never use the em dash character, anywhere. Use a comma, a colon, parentheses or two sentences.

## Files and folders

- **Every file and folder name is one lowercase word.** No hyphens, no underscores, no camelCase. Division happens through folders: `allowlist/check.py`, not `allowlist_check.py`.
- The only exceptions are names a tool mandates: `__init__.py`, `package.json`, `pyproject.toml`, `tsconfig.json`, `action.yml`, `Dockerfile`, `SKILL.md`, `README.md`.
- **300 lines per file, maximum. Aim for under 150.** When a file grows, split it into a folder of one-word modules.
- **One concept per module.** `check.py` exports the check and its private helpers, nothing else.
- **Organize by feature, then by role.** A feature is a subfolder. Inside it:
  - `schema.py`: the feature's models, protocols and type aliases. No behavior beyond validation.
  - `enums.py`: the feature's enums, kept out of `schema.py` so the schema stays short.
  - one-word constant modules such as `patterns.py` or `limits.py`: named constants.
  - one module per behavior, named after what it does: `check.py`, `parse.py`, `render.py`.
- Behavior modules never declare models, and schema modules never perform I/O.

## Functions

- **One function does one thing.** If describing it needs "and", split it.
- **Short.** Aim for under 20 lines of body, never over 40. Past that, extract a named step.
- **One dependency per function.** A function talks to at most one collaborator (one client, one file, one library). Orchestration functions call other functions and touch nothing directly.
- **A module wraps at most one external library.** The module that calls githubkit does not also parse YAML.
- Dependencies are passed in, never imported as globals: a function that needs GitHub receives a client typed by a protocol, so tests pass a fake through the same interface.
- More than three parameters become one named input model.
- Early returns over nested conditionals. Maximum two levels of nesting.
- Explicit return types on every function.

## Spacing

Code needs air. Inside a function, one blank line separates each logical step. Never a wall of glued lines.

- A blank line after a guard clause, before and after a `try`, between `except` blocks, between steps (validate, build, call, record) and before the final `return`.
- Lines that belong to one step stay together, for example `usage = run.usage` and the call that uses it.
- No blank line at the start or end of a block, never two blank lines in a row inside a function. Between top-level definitions there are two, which Ruff enforces.
- Ruff does not add these blank lines. Write them by hand.

```python
async def review_patch(request: ReviewRequest) -> ReviewVerdict:
    ensure_budget_remains(request.budget)

    agent = Agent(request.reviewer.model, output_type=ReviewVerdict)

    limits = build_usage_limits(request.budget, request.reviewer.prices)

    try:
        run = await agent.run(render_review_request(request), usage_limits=limits)

    except UsageLimitExceeded as error:
        mark_budget_exhausted(request.budget)
        raise BudgetExhaustedError from error

    usage = run.usage
    record_spend(request.budget, calculate_cost_in_dollars(usage, request.reviewer.prices))

    return run.output
```

## Naming

- **Every name says exactly what the thing is or does.** `remaining_budget_in_dollars`, not `budget`. `is_path_writable`, not `check`. `collect_review_threads`, not `fetch`.
- **Long names beat short names.** No penalty for 40 characters, a real penalty for a name that needs a lookup.
- **No abbreviations.** `configuration`, not `config`. `repository`, not `repo`. `pull_request`, not `pr`. `message`, not `msg`. `error`, not `err` or `e`. `response`, not `resp`. Allowed short forms: `id`, `url`, `api`, `ci`, `llm`, `ai`, `json`, `yaml`, `html`, `sha`.
- **No filler words**: `data`, `info`, `item`, `temp`, `value`, `result`, `object`, `helper`, `util`, `utils`, `manager`, `handler`, `shape`, `stuff`, `thing`, `misc`.
- **Booleans read as questions**: `is_dry_run`, `has_new_findings`, `should_skip_group`.
- **Functions start with a verb.** Boolean functions start with `is`, `has`, `can` or `should`.
- **Collections are plural nouns**: `findings`, `review_threads`. Never `finding_list`.
- **Numbers carry their unit**: `timeout_in_seconds`, `budget_in_dollars`, `lookback_in_days`.
- Python: `snake_case` for functions and variables, `PascalCase` for classes, `SCREAMING_SNAKE_CASE` for module constants. TypeScript: `camelCase`, `PascalCase` for types and components, `SCREAMING_SNAKE_CASE` for module literals.

## Comments and docstrings

**TypeScript: zero comments.** No line comments, no block comments, no JSDoc, no TODO, no `eslint-disable`, no `@ts-ignore`, no `@ts-expect-error`.

**Python: docstrings on functions only, short and plain.**

- Docstrings go on functions and methods, nowhere else. No module docstrings, no class docstrings, no package docstrings. The name of the file, the folder and the class already say what they are.
- Every public function and method has a Google-style docstring: one summary line, then `Args`, `Returns` and `Raises` when they apply. Keep it short. Say what the caller needs to know, not how the body works.
- No inline `#` comments, no commented-out code, no TODO, no `# noqa`, no `# type: ignore`, no `# pyright: ignore`. The only exception is a one-line "why" where a name cannot carry it.
- If code seems to need a comment, the fix is a better name, a smaller function or a named constant.

```python
def is_path_writable(path: PurePosixPath) -> bool:
    """Tell whether a repository-relative path is inside the write allowlist.

    Args:
        path: Path relative to the repository root.

    Returns:
        True when the path matches a writable pattern and no forbidden one.
    """
```

Vendored code (`tools/`, `.agents/skills/`) is third party and exempt.

## Imports

- **No relative imports.** Python: `from antibody.ai.memory.file.read import read_memory_file`, never `from .read import`. TypeScript: the package name (`@antibody/contracts/finding`) or the app alias (`@/`), never `./`.
- Python groups, sorted by Ruff: standard library, third party, first party (`antibody`).
- TypeScript groups, one blank line between them: Node built-ins, external packages, workspace packages, own package. `import type` for types.
- No barrel files and no re-exports for convenience. `__init__.py` files hold only the package docstring.

## Types

- **Python: pyright strict.** No `Any`, no `cast`, no `# type: ignore`. Ruff bans `typing.Any` and `typing.cast`.
- **TypeScript: strict.** No `any`, no type assertions (`as`, `!`, angle brackets), only `as const`.
- Parse external data at the boundary into a contract model or a Zod schema, then let types carry it. No `isinstance` or `typeof` checks to guess what a value is in the middle of the code.
- Contracts in `packages/contracts` are the source of truth for shared types. Do not redefine them.
- Protocols describe collaborators (`GitHubClient`, `CodingAgent`). Concrete classes satisfy them; tests pass fakes that satisfy them too.

## Anti-slop

Rejected on sight:

- Defensive code with nothing to defend against: `try` around code that cannot raise, fallbacks that hide a missing value.
- Empty or swallowing `except` / `catch` blocks, and bare `except Exception`.
- Premature abstraction: no generic helper or plugin system for one caller. Extract on the third duplicate.
- Dead code, unused parameters, "just in case" branches.
- Magic values. Any number or string with meaning is a named constant.
- `print` and `console.log`. Logs go through structlog with an event name.
- Placeholder implementations, hardcoded fake data, `NotImplementedError` or `throw new Error("not implemented")`. Build the real thing or do not add it.
- **Module mocking.** No `unittest.mock`, no `monkeypatch` of module attributes, no `vi.mock`. Pass a fake through the real interface.

## Tests

- pytest. Test modules mirror the source: `src/antibody/harness/allowlist/check.py` is tested by `tests/allowlist/check.py`.
- Test names describe the behavior: `test_parent_directory_escape_is_rejected`.
- No network in tests. GitHub responses come from recorded, anonymized fixtures. The agent runs against Pydantic AI `TestModel` or `FunctionModel`.
- Test helpers and fakes live in `tests/` and follow the same naming rules.
