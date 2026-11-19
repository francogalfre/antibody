# Agent Guide to pnpm Repository

This document provides context and instructions for AI agents working on the pnpm codebase.

The repository contains these products:

- The **TypeScript pnpm v11 CLI** - `pnpm11/`.
- The **Rust pnpm v12 CLI (pacquet)** - `pnpm/`. pnpm v12 is the target for new feature development. See [`pnpm/AGENTS.md`](./pnpm/AGENTS.md) for pacquet-specific rules; it adds to (and never contradicts) the conventions below.
- The **Rust pnpr registry server** - `pnpr/`. See [`pnpr/AGENTS.md`](./pnpr/AGENTS.md) for pnpr-specific rules; it adds to (and never contradicts) the conventions below.
- The **get-pnpm installer** - `pnpm/npm/get-pnpm`, the `get-pnpm` npm package. The pnpm v12 npm package bundles it to download its native binary. It is released apart from the CLIs.

Sections below marked "(TypeScript only)" apply to TypeScript code only; they do not apply to Rust code in `pnpm/` or `pnpr/`. Everything else applies repo-wide unless a nested `AGENTS.md` specializes it.

## Project philosophy

Apply [PHILOSOPHY.md](./PHILOSOPHY.md) when implementing, triaging, or reviewing
changes. It defines the core requirements and the approach to existing
capabilities, abstractions, compatibility, and releases.

## pnpm v12 and v11 development policy

pnpm v12, implemented in Rust under `pnpm/`, is the target for new development. pnpm v11, implemented in TypeScript under `pnpm11/`, is maintained for bug fixes.

**Implement new features only in pnpm v12. Do not add them to pnpm v11.** A feature that intentionally exists only in v12 is not a parity gap.

For bug fixes, first determine which versions contain the bug. If the bug is present in both v11 and v12, implement and test the fix in both stacks. Keep their observable behavior aligned for the affected functionality, including command-line flags and defaults, environment-variable handling, lockfile/manifest/state-file formats, error codes and messages, log emissions parsed by `@pnpm/cli.default-reporter`, store layout, and hook semantics. If the bug exists in only one version, fix only that version.

When a shared bug fix cannot be completed in both stacks in the same PR, call out the missing implementation in the PR description so it can be added before the PR lands.

The pacquet-side version policy is in [`pnpm/AGENTS.md`](./pnpm/AGENTS.md#version-policy).

## Website documentation

User documentation lives in `pnpm/docs/` for v12, `pnpm11/docs/` for v11,
and `pnpr/docs/` for the registry. Update
the affected version's docs and sidebar in the same PR as a behavior change.
See [DOCUMENTATION.md](./DOCUMENTATION.md) for local previews and release publishing.
The blog and website application remain in acme/compass.io.

## Repository Structure

The pnpm codebase is a monorepo managed by pnpm itself. The root contains functional directories organized by domain:

### TypeScript pnpm v11 Core Directories

- `pnpm11/pnpm/`: The CLI entry point and main package.
- `pnpm11/installing/`: Core package management logic (installation, linking, etc.).
- `pnpm11/bins/`: Linking and removing package bins.
- `pnpm11/resolving/`: Dependency resolution logic (resolvers for npm, tarballs, git, etc.).
- `pnpm11/fetching/`: Package fetching logic.
- `pnpm11/store/`: Store management logic (content-addressable storage).
- `pnpm11/lockfile/`: Lockfile handling, parsing, and utilities.

### CLI & Configuration

- `pnpm11/cli/`: CLI command implementations and infrastructure.
- `pnpm11/config/`: Configuration management and parsing.
- `pnpm11/hooks/`: pnpm hooks (readPackage, etc.).
- `pnpm11/cli/commands/src/completion/`: Shell completion support.

### Other Functional Directories

- `pnpm11/network/`: Network-related utilities (proxy, fetch, auth).
- `pnpm11/workspace/`: Workspace-related utilities.
- `pnpm11/exec/`: Execution-related commands (run, exec, dlx).
- `pnpm11/engine/runtime/commands/`: Node.js environment management.
- `pnpm11/cache/`: Cache-related commands and utilities.
- `pnpm11/patching/`: Package patching functionality.
- `pnpm11/releasing/`: Release and publishing utilities.

### Shared Utilities

- `pnpm11/fs/`: Filesystem utilities.
- `pnpm11/crypto/`: Cryptographic utilities.
- `pnpm11/text/`: Text processing utilities.

### Rust Projects

- `pnpm/`: The Rust pnpm v12 CLI. Self-contained sub-project with its own crates, tests, and tooling - see [`pnpm/AGENTS.md`](./pnpm/AGENTS.md).
- `pnpr/`: The pnpm-compatible npm registry server. Self-contained sub-project with its own crates, tests, and tooling - see [`pnpr/AGENTS.md`](./pnpr/AGENTS.md).

## Setup & Build (TypeScript only)

To set up the environment and build the project:

```bash
pnpm install
pnpm run compile
```

To compile a specific package:

```bash
pnpm --filter <package_name> run compile
```

**Important:** The TypeScript pnpm v11 CLI e2e tests (in `pnpm11/pnpm/test/`) use the **bundled** `pnpm11/pnpm/dist/pnpm.mjs`, not the individual package `lib/` outputs. After changing any TypeScript package, you must rebuild the bundle before running e2e tests:

```bash
pnpm --filter pnpm run compile
```

This runs `tsc --build`, linting, and `pnpm run bundle` (which bundles all TypeScript packages into `pnpm11/pnpm/dist/pnpm.mjs`). Without this step, e2e tests will use a stale bundle and your changes won't be tested.

## Testing

Run the selection that covers what you changed, not the whole repository: the
full suite takes a lot of time. This applies to every product here, TypeScript
and Rust alike. Let CI run the rest - it runs the full Rust suite on
Linux, macOS, and Windows and the full TypeScript suite for every pull request.
The [`testing-changes`](./.agents/skills/testing-changes/SKILL.md) skill covers
how to derive that selection from the diff in each product, and
[`pnpm/CONTRIBUTING.md`](./pnpm/CONTRIBUTING.md#automated-checks) has the Rust
workspace's checks, including the one case that does call for a full local run:
a change whose affected set cannot be named, such as the workspace manifest,
the lockfile, or the toolchain.

The rest of this section is TypeScript only.

Run tests for a specific project instead:

```bash
# From the project directory
pnpm test

# From the root, filtering by package name
pnpm --filter <package_name> test
```

Or better yet, run tests for a specific file:

```bash
pnpm --filter <package_name> test <file_path>
```

Or a specific test case in a specific file:

```bash
pnpm --filter <package_name> test <file_path> -t <test_name_pattern>
```

## Linting (TypeScript only)

To run all linting checks:

```bash
pnpm run lint
```

## Never ignore test failures

Do not dismiss a failing test as a "pre-existing" failure that is unrelated to your changes. Every test failure must be investigated and fixed. If a test was already broken before your changes, fix it as part of your work - do not silently skip it or treat it as acceptable.

## AI Review Guidance

The repository's review framework lives in **[review-code review guide](./.agents/skills/review-code/references/REVIEW_GUIDE.md)** - how changes are accepted or rejected, the security-first / performance-second priorities, the security checklist and advisory regression themes, and the test/changeset/version-coverage expectations. Apply it when reviewing pull requests. (TypeScript-specific code style and engineering conventions for the CLI are documented in the "Code Style" section of this file; pacquet and pnpr follow their own `AGENTS.md` and style guides.)

Security is the first review priority and performance the second. Surface only issues tied to the changed code, and explain the exploit path, impact, or hot path affected. See the guide's Security and Performance review sections for the full checklist.

## Code Reuse and Avoiding Duplication

**Before writing new code, always analyze the existing codebase for similar functionality.** This is a large monorepo with many shared utilities - duplication is a real risk.

- **Search before you write.** Before implementing any non-trivial logic, search the codebase for existing functions, utilities, or patterns that do the same or similar thing. Check `pnpm11/fs/`, `pnpm11/crypto/`, `pnpm11/text/`, `pnpm11/object/`, and other shared directories first.
- **Extract shared code.** If you find that the logic you need already exists in another package but is not exported or reusable, refactor it into a shared package rather than duplicating it. If you are adding new code that is similar to code that already exists elsewhere in the repo, move the common parts into a shared package that both locations can use.
- **Prefer open source packages over custom implementations.** Do not reimplement functionality that is already available as a well-maintained open source package. Use established libraries for common tasks (e.g., path manipulation, string utilities, data structures, schema validation). Only write custom code when no suitable package exists or when the existing packages are too heavy or unmaintained.
- **Keep the dependency on the right level.** When adding a new open source dependency, add it to the most specific package that needs it, not to the root or to a shared package unless multiple packages depend on it.

## Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification.

- `feat`: a new feature
- `fix`: a bug fix
- `docs`: documentation only changes
- `style`: formatting, missing semi-colons, etc.
- `refactor`: code change that neither fixes a bug nor adds a feature
- `perf`: a code change that improves performance
- `test`: adding missing tests
- `chore`: changes to build process or auxiliary tools

### Install the git hooks before committing

The git hooks in `.config/husky/` (including the `commit-msg` check described below) only run once husky has wired them into git. A fresh clone does **not** have them active until installed. **Before making any commit, ensure the hooks are installed** by running one of:

```bash
pnpm install      # runs the "prepare": "husky .config/husky" script as part of install
# or, if dependencies are already installed, register the hooks on their own:
pnpm exec husky .config/husky
```

You can confirm the hooks are active with `git config core.hooksPath` (it should point at husky's directory) and by checking that `.config/husky/_/` exists. Do not commit with hooks uninstalled - that silently skips every check, including the bare `#NNN` rejection below.

### Never use bare `#NNN` issue/PR references

**Do not write a bare `#NNN` (a `#` followed by digits) anywhere in a commit message.** A `commit-msg` hook (`.config/husky/reject-bare-issue-refs.mjs`) rejects them.

GitHub turns any `#NNN` into a link to issue/PR `NNN` of _this_ repo, which is almost never what a bare reference means. This is a frequent AI mistake, in these forms:

- Using `#1`, `#2`, `#3`, and so on to enumerate items in a list. GitHub instead links them to unrelated issues `#1`, `#2`, `#3` of this repo. **Fix:** don't use `#` for enumeration - write `item 1`, `(1)`, `1.`, or rephrase.
- Referring to issue `#NNN` of a _different_ repository. GitHub instead links it to issue `NNN` of this repo. **Fix:** use qualified syntax `owner/repo#NNN` or an absolute URL `https://github.com/owner/repo/issues/NNN`.

For references to issues/PRs in **this** repo, also use the qualified form `acme/compass#NNN` or the absolute URL `https://github.com/acme/compass/issues/NNN`. Qualified syntax and absolute URLs are always unambiguous, so this rule is applied to every `#NNN` without exception.

**Address the root cause when the hook fires.** Rewrite the reference into the correct unambiguous form. Never bypass the check with `git commit --no-verify`, by editing or deleting the hook, or with any suppression file.

### Never use a bare `@mention`

*_Do not write a bare `@name` (an `@` followed by a username-like token) anywhere in a commit message._
