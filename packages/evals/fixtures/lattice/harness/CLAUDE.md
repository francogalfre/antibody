# CLAUDE.md

Guidance for Claude Code when working with this repository.

## Project Overview

Atmos: Go CLI for cloud infrastructure orchestration via Terraform/Helmfile/Packer with stack-based config, templating, policy validation, vendoring, and terminal UI.

## Git Worktrees (MANDATORY)

This repository uses git worktrees for parallel development. When working in a worktree:

- **ALWAYS stay within the current working directory** - Never escape to parent directories
- **Use relative paths or paths under the current working directory** - Do not hardcode `/home/user/atmos/` paths
- **The worktree IS the repository** - All files, including `pkg/`, `cmd/`, `internal/`, exist within the worktree
- **Never assume the parent directory is the repo** - Worktrees like `.conductor/branch-name/` are complete, independent working copies

**Why this matters:** Searching outside the worktree will find stale code from the main branch instead of the current branch's code. This leads to incorrect analysis and recommendations.

**For Task agents:** When searching for files, always use the current working directory (`.`) or relative paths. Never construct absolute paths that might escape the worktree.

## Concurrent Sessions (MANDATORY)

Multiple Claude sessions may be working on the same branch or worktree simultaneously. To avoid destroying other sessions' work:

- **NEVER delete, reset, or discard files you didn't create** - Other sessions may have created them
- **NEVER run `git reset`, `git checkout --`, or `git clean`** without explicit user approval
- **NEVER run `go clean`**. In particular, `go clean -cache` deletes the shared Go build cache and breaks concurrent builds; it is not an approved troubleshooting step.
- **ALWAYS ask the user before removing untracked files** - They may be work-in-progress from another session
- **When you see unfamiliar files**, assume another session created them - ask the user what to do
- **If pre-commit hooks fail due to files you didn't touch**, ask the user how to proceed rather than trying to fix or remove them

**Why this matters:** The user may have multiple Claude sessions working in parallel on different aspects of a feature. Deleting “unknown” files destroys that work.

## Hourly PR Maintenance Loop (RECOMMENDED)

On a branch with an open PR, use the **`pr-maintenance-loop`** skill (`.claude/skills/pr-maintenance-loop/SKILL.md`) to start an hourly `/loop` that works the PR toward merge-ready: rebases against `main` when behind, checks CI, addresses and resolves unresolved CodeRabbit threads, and runs the patch-scoped `lint`, `test-coverage`, and `code-hygiene` skills. This loop is session-only - it dies with the process and expires after 7 days - so re-invoke the skill each new session; it is not a one-time setup. For a single on-demand pass without starting a recurring loop, invoke the **`fix-all`** skill directly (also mirrored at the CLI as `atmos fix --all`).

## Essential Commands

```bash
# Build & Test
atmos build                  # Build to ./build/atmos
atmos test                   # Run short tests
atmos test --full            # Run full acceptance tests
atmos test --coverage        # Tests with coverage
atmos lint --changed         # golangci-lint on changed files
```

## Architecture

- **`cmd/`** - CLI commands (one per file)
- **`internal/exec/`** - Business logic
- **`pkg/`** - config, stack, component, utils, validate, workflow, hooks, telemetry

**Stack Pipeline**: Load atmos.yaml → process imports/inheritance → apply overrides → render templates → generate config.

**Templates and YAML functions**: Go templates + Gomplate with `atmos.Component()`, `!terraform.state`, `!terraform.output`, store integration.

## Working with Atmos Agents (RECOMMENDED)

Atmos has **specialized domain experts** in `.claude/agents/` for focused subsystems. **Use agents instead of inline work** for their areas of expertise.

**Available Agents:**

- **`@agent-developer`** - Creating/maintaining agents, agent architecture
- **`@tui-expert`** - Terminal UI, theme system, output formatting
- **`@atmos-errors`** - Error handling patterns, error builder usage
- **`@flag-handler`** - CLI commands, flag parsing, CommandProvider pattern
- **`@example-creator`** - Creating examples, mock components, test cases, EmbedFile docs

**When to delegate:**

- TUI/theme changes → `@tui-expert`
- New CLI commands → `@flag-handler`
- Error handling refactoring → `@atmos-errors`
- Creating new agents → `@agent-developer`
- Creating examples/demos → `@example-creator`

**Benefits:** Agents are domain experts with deep knowledge of patterns, PRDs, and subsystem architecture. They ensure consistency and best practices.

See `.claude/agents/README.md` for full list and `docs/prd/claude-agent-architecture.md` for architecture.

## Architectural Patterns (MANDATORY)

### Registry Pattern (MANDATORY)

Use registry pattern for extensibility. Existing implementations:

- **Command Registry**: `cmd/internal/registry.go` - All commands register via `CommandProvider` interface
- **Store Registry**: `pkg/store/registry.go` - Multi-provider store implementations

**New commands MUST use command registry pattern.** See `docs/prd/command-registry-pattern.md`

### Interface-Driven Design (MANDATORY)

- Define interfaces for all major functionality. Use dependency injection for testability
- Generate mocks with `go.uber.org/mock/mockgen`
- Avoid integration tests by mocking external dependencies

### Options Pattern (MANDATORY)

Use functional options pattern for configuration instead of functions with many parameters. Provides defaults, extensible without breaking changes.

### Context Usage (MANDATORY)

Use `context.Context` **only** for:

- Cancellation signals across API boundaries
- Deadlines/timeouts for operation time limits
- Request-scoped values (trace IDs, request IDs - sparingly)

**DO NOT use context for:** Passing configuration (use Options pattern), passing dependencies (use struct fields or DI), or avoiding proper function parameters.

**Context should be first parameter** in functions that accept it.

### I/O and UI Usage (MANDATORY)

Atmos separates I/O (streams) from UI (formatting) for clarity and testability.

**Two-layer architecture:**

- **I/O Layer** (`pkg/io/`) - Stream access (stdout/stderr/stdin), terminal capabilities, masking
- **UI Layer** (`pkg/ui/`) - Formatting (colors, styles, markdown rendering)

**Output functions:**

```go
// Data channel (stdout) - for pipeable output
data.Write/Writef/Writeln("result")
data.WriteJSON/WriteYAML(structData)

// UI channel (stderr) - for human messages
ui.Write/Writef/Writeln("message")      // Plain (no icon, no color)
ui.Success/Error/Warning/Info("status") // With icons and colors
ui.Markdown/MarkdownMessage("text")     // Formatted docs
```

**Anti-patterns (DO NOT use):**

```go
fmt.Fprintf(os.Stdout/Stderr, ...)  // Use data.* or ui.* instead
fmt.Println(...)                     // Use data.Writeln() instead
```

**Zero-Configuration Degradation:** Write code assuming full TTY - system automatically handles color degradation, width adaptation, TTY detection, CI detection, markdown rendering, icon support, secret masking, and format-aware masking.

**Force Flags (for screenshot generation):**

- `--force-tty` / `ATMOS_FORCE_TTY=true` - Force TTY mode
- `--force-color` / `ATMOS_FORCE_COLOR=true` - Force TrueColor output

See `pkg/io/example_test.go` for comprehensive examples.

### Secret Masking with Gitleaks

Atmos uses Gitleaks pattern library (120+ patterns). Disable masking: `atmos terraform plan --mask=false`

### Package Organization (MANDATORY)

- **Avoid utils package bloat** - Don't add new functions to `pkg/utils/`
- **Create purpose-built packages** - New functionality gets its own package in `pkg/`
- Examples: `pkg/store/`, `pkg/git/`, `pkg/pro/`, `pkg/filesystem/`

## Code Patterns & Conventions

### Comment Style (MANDATORY)

All comments must end with periods (enforced by `godot` linter).

### Comment Preservation (MANDATORY)

**NEVER delete existing comments without a very strong reason.** Preserve helpful comments explaining why/how/what/where. Update comments to match code when refactoring.

### Import Organization (MANDATORY)

Three groups separated by blank lines, sorted alphabetically:

1. Go stdlib
2. 3rd-party (NOT acme/lattice)
3. Atmos packages

Maintain aliases: `cfg`, `log`, `u`, `errUtils`

### Go Formatting (MANDATORY)

Use `gofumpt`, not `gofmt`, when formatting Go files. The repository enables `gofumpt` and `gci` in `.golangci.yml`; using plain `gofmt` can leave files inconsistent with CI.

### Performance Tracking (MANDATORY)

Add `defer perf.Track(atmosConfig, "pkg.FuncName")()` + blank line to all public functions. Use `nil` if no atmosConfig param.

**Exceptions (do NOT add perf.Track):**

- Trivial getters/setters (e.g., `GetName()`, `SetValue()`)
- Command constructor functions (e.g., `DescribeCommand()`, `ListCommand()`)
- Simple factory functions that just return structs
- Functions that only delegate to another tracked function
- Pure validation/lookup functions with no I/O (e.g., `ValidateCloudEnvironment()`, `ResolveDestination()`)

### Configuration Loading

Precedence: CLI flags → ENV vars → config files → defaults (use Viper)

### Flag Handling (MANDATORY)

**CRITICAL: Unified flag parsing infrastructure is FULLY IMPLEMENTED in `pkg/flags/`.**

- Commands MUST use `flags.NewStandardParser()` for command-specific flags
- **NEVER call `viper.BindEnv()` or `viper.BindPFlag()` directly** - Forbidigo enforces this
- See `cmd/version/version.go` for reference implementation
- Consult flag-handler agent for all flag-related work

### Error Handling (MANDATORY)

- **All errors MUST be wrapped using static errors defined in `errors/errors.go`**
- **Use `errors.Join` for combining multiple errors** - preserves all error chains
- **Use `fmt.Errorf` with `%w` for adding string context**
- **Use error builder for complex errors** - adds hints, context, and exit codes
- **Use `errors.Is()` for error checking** - robust against wrapping
- **NEVER use dynamic errors directly** - triggers linting warnings
- **See `docs/errors.md`** for complete developer guide

### Testing Strategy (MANDATORY)

- **Prefer unit tests with mocks** over integration tests
- Use interfaces + dependency injection for testability
- Generate mocks with `go.uber.org/mock/mockgen`
- Table-driven tests for comprehensive coverage
- Target 90% patch coverage on new and changed lines

### Test Isolation (MANDATORY)

ALWAYS use `cmd.NewTestKit(t)` for cmd tests. Auto-cleans RootCmd state (flags, args).

### Test Quality (MANDATORY)

- Test behavior, not implementation
- Never test stub functions - either implement or remove
- Avoid tautological tests
- Make code testable via DI
- No coverage theater
- Remove always-skipped tests
- Use `errors.Is()` for error checking
- **For aliasing/isolation tests, verify BOTH directions:** after a merge, mutate the result and confirm the original inputs are unchanged (result→src isolation); also mutate a source map before the merge and confirm the result is unaffected (src→result isolation).
- **For slice-result tests, assert element contents, not just length:** `require.Len` alone allows regressions that drop or corrupt contents. Assert at least the first and last element by value.
- **Never use platform-specific binaries in tests** (e.g., `false`, `true`, `sh` on Unix): these don't exist on Windows. Use Go-native test helpers: subprocess via `os.Executable()` + `TestMain`, temp files with cross-platform scripts, or DI to inject a fake command runner.
- **Safety guards must fail loudly:** any check that counts fixture files or validates test preconditions must use `require.Positive` (or equivalent) - never `if count > 0 { ... }` which silently disables the check when misconfigured.
- **Use absolute paths for fixture counting:** any `filepath.WalkDir` or file-count assertion must use an already-r
