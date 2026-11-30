# harness

The repository's AI harness: which files exist, which tools the repository uses, how healthy the harness is, and which paths Antibody may write and at which risk tier.

## What it does

- `allowlist`: classifies a repository-relative path into a risk tier from `antibody.contracts.harness.enums.RiskTier`.
- `inventory`: lists every harness file of a checkout and classifies it with `HarnessFileKind` into `HarnessFile`.
- `detect`: detects tools from marker files and from `package.json` and `pyproject.toml` dependencies into `DetectedTool`.
- `audit`: builds a `HarnessAudit` (one `AuditCheck` per rule, score from 0 to 100).
- `manifest`: small parsers for `package.json`, `pyproject.toml` and `tsconfig.json` (comments allowed), used by detection and audit.

## Risk tiers

`check_path(path, created_workflow_paths=frozenset())` and `check_path_in_checkout(path, checkout_directory, created_workflow_paths=frozenset())` return a `PathVerdict` with `tier`, `reason` and `is_writable`.

| tier        | writable                  | paths                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ----------- | ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| standard    | yes                       | `AGENTS.md`, `CLAUDE.md` at any depth, `GEMINI.md`, `CONVENTIONS.md`, `.cursorrules`, `.windsurfrules`, `.claude/{rules,skills,commands,agents}/`, `.agents/`, `.cursor/rules/`, `.pi/`, a root `rules/`, `lint/rules/`, `.ast-grep/`, `.semgrep/`, `sgconfig.yml`, `.semgrep.yml`, Copilot instruction files, lint and format configs (ESLint, Biome, Oxlint, Prettier, Ruff), `tsconfig*.json`, `jsconfig.json`, dependency-cruiser and import-linter files, reviewer configs (CodeRabbit, Greptile, `.cursor/BUGBOT.md`, Gemini, Sourcery), pull request templates, `.antibody/memory.md` |
| sensitive   | yes                       | `.pre-commit-config.yaml`, `.claude/settings.json` and `.cursor/hooks.json` (only the `hooks` key may change, see `settings/`), `lefthook.yml`, `.husky/<hook>`, `.claude/hooks/*.{md,json,yml}`, `.cursor/hooks.json`, check scripts (`scripts/check*`, `scripts/verify*` with `.sh .ts .js .py .mjs`), `.github/copilot-setup-steps.yml`, `.codex/setup.sh`, `.cursor/environment.json`, and workflow files listed in `created_workflow_paths`                                                                                                                                             |
| report only | no (reason `REPORT_ONLY`) | `.claude/settings.local.json`, `.gemini/settings.json`, `.codex/config.toml`, `mcp.json` and `.mcp.json`, `.cursorignore`, `.aiignore`, `.codeiumignore`, `.env.example`                                                                                                                                                                                                                                                                                                                                                                                                                     |
| never       | no                        | everything else: source, functional tests, manifests, lockfiles, secrets, `.env*`, `.git/`, `.antibody/config.yml`, `.antibody/state.json`, workflows Antibody did not create                                                                                                                                                                                                                                                                                                                                                                                                                |

Rules, in order:

1. Path tricks are rejected first (`escape.py`): empty, control characters, non-NFKC unicode, backslash, absolute, `~`, drive prefix, `..`, `.`, empty segments, trailing dot or space, `:`.
2. Never patterns are matched case-folded and win over every tier (deny wins): vendored folders, tests, source extensions, manifests, lockfiles, credentials, `.git`, hook folders and `hooks.json` inside instruction trees, executables or `scripts/`, `bin/`, `mcp/` segments inside instruction trees.
3. Tier patterns are matched exactly (case-sensitive), most restrictive first: report only, sensitive, standard. No match means never with `NOT_WRITABLE`.
4. Instruction trees only accept text files (`.md .mdc .yml .yaml`). Executable extensions are never writable, except check scripts, `.codex/setup.sh` and the named lint, format and boundary configs (`eslint.config.*`, `.eslintrc.js`, `prettier.config.*`, `.dependency-cruiser.js`).
5. `check_path_in_checkout` also rejects any symlink in the path and any path that resolves outside the checkout.

Notes: `pyproject.toml` and `package.json` are never writable, so `[tool.*]` settings (pyright, mypy, import-linter) can only be reported. Dependency-cruiser and ESLint config files are executable JavaScript, so they are the only executable files besides check scripts and the Codex setup script.

## Layout

```text
src/antibody/harness/
  allowlist/    enums.py (denial reasons), schema.py (PathVerdict), locations.py (named regexes),
                patterns.py (never and tier patterns), escape.py, check.py
  inventory/    patterns.py (kind per location, skipped folders), limits.py, classify.py,
                walk.py, read.py, scan.py
  detect/       patterns.py (markers, dependency names), markers.py, dependencies.py, tools.py
  manifest/     schema.py, node.py, python.py, jsonc.py, typescript.py
  audit/        schema.py, rules.py, limits.py, patterns.py, kinds.py, select.py, pyproject.py,
                tooling.py, automation.py, instructions.py, context.py, evaluate.py, score.py, build.py
tests/          conftest.py builds fixture repositories in tmp_path, tests mirror src
```

## Inventory and detection

- `scan_harness_files(checkout_directory)` returns `HarnessFile` for every file whose path matches a kind. It skips `.git`, `node_modules`, `.venv`, `venv`, `__pycache__`, `dist`, `build`, `target`, `vendor`, never follows symlinks and skips files over `MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES` (262144). `.agents/` files other than skills are classified as `CLAUDE_RULE`.
- `detect_tools(checkout_directory)` returns one `DetectedTool` per tool with the first evidence path. Marker files win over manifest declarations. Reviewers: CodeRabbit, Greptile, Copilot (instruction files or setup steps), Cursor Bugbot. Linters and formatters: ESLint, Biome, Oxlint, Prettier, Ruff. Type checkers: TypeScript, Pyright, Mypy. Test runners: pytest, Vitest, Jest. Git hooks: Lefthook, Husky. CI: GitHub Actions. Coding agents: Claude Code, Codex, Cursor, Pi. Malformed manifests are treated as empty.

## Audit

`build_harness_audit(AuditInput(repository, checkout_directory, harness_files, detected_tools))` returns a `HarnessAudit` with one check per rule in `audit/rules.py` and a score. Weights are constants on each rule and sum to 100; the score is the weight of passing rules.

| layer                   | rule                                                                                                                                                                                     | weight |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| types and structure     | type checking is strict (tsconfig `compilerOptions.strict`, root `[tool.pyright] typeCheckingMode = "strict"`, root `[tool.mypy] strict`, or the strictness signal of the language pack) | 12     |
| types and structure     | boundaries enforced by a tool (dependency-cruiser, import-linter)                                                                                                                        | 5      |
| lint and format         | a linter is configured (any language pack)                                                                                                                                               | 12     |
| lint and format         | a formatter is configured (Prettier, Biome, Ruff, rustfmt, gofmt and the other pack formatters)                                                                                          | 5      |
| lint and format         | a structural rule engine is configured (`structural_rules_configured`: ast-grep or Semgrep)                                                                                              | 3      |
| verification            | one check command exists (check script, root `package.json` script `check`, `verify` or `validate`, make or just target)                                                                 | 8      |
| verification            | a test runner is configured                                                                                                                                                              | 8      |
| hooks and CI            | git hooks run the checks                                                                                                                                                                 | 8      |
| hooks and CI            | CI runs the checks                                                                                                                                                                       | 8      |
| skills and commands     | repository skills, commands or subagents exist                                                                                                                                           | 6      |
| instructions            | an instruction file exists for each detected coding agent (`AGENTS.md` when none is detected)                                                                                            | 10     |
| instructions            | instruction files are at most 200 lines                                                                                                                                                  | 6      |
| permissions and context | agent permissions or ignore files exist                                                                                                                                                  | 2      |
| environment             | a setup script or `.env.example` exists                                                                                                                                                  | 2      |
| reviewers               | each detected reviewer bot has its configuration (passes when no bot is detected)                                                                                                        | 3      |
| memory                  | `.antibody/memory.md` exists                                                                                                                                                             | 2      |

Only the root `pyproject.toml` and `package.json` are read for strictness and check commands. A `tsconfig*.json` anywhere with `strict` passes; `extends` is not followed.

## Languages

`antibody.harness.language` holds one pack of data per language (`packs/go.py`, `rust.py`, `jvm.py`, ...). A pack lists manifest markers, file extensions, tools (category, marker files, manifest text hints), built-in toolchain categories, strictness signals and boundary signals. Adding a language means adding a pack and registering it in `registry.py`. Detection (`detect_languages`), tool detection and the audit all read the same registry. Lint settings inside manifests (`Cargo.toml`, `pyproject.toml`, `pom.xml`, `*.csproj`, `build.gradle`) are read for detection but never written: the engineer can only propose them in the pull request text.

The `settings/` module is the content guard for `.claude/settings.json` and `.cursor/hooks.json`: `check_settings_change` refuses any key other than `hooks` (and `version` for Cursor), a deletion, and new hook commands that use the network, a shell string or a path outside the repository.

## Never

- Write files itself. It only answers whether a path may be written, and at which tier.
- Look up skills in third-party registries. Antibody writes its own repository skills.
- Import `antibody.ai`, `antibody.sources`, `antibody.memory` or `antibody.github`.

## Depends on

- `antibody.contracts` and `pydantic`.
- The standard library (`json`, `tomllib`, `re`, `os`).

## Done when

The allowlist is tested for `..`, symlinks, absolute paths and every path at every tier; inventory, detection and audit work against fixture repositories built in `tmp_path`. See [plan.md](../../documentation/plan.md).
