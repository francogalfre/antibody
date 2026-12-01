# AGENTS.md (pacquet)

Guidance for AI coding agents working in `pnpm/`.

**Read [`../AGENTS.md`](../AGENTS.md) first.** It covers the conventions that apply across the whole monorepo - GitHub PR workflow, signing agent-authored content, conventional commit messages, code-reuse philosophy, "never ignore test failures," and the PR-conflict resolution script. This file specializes those rules for pacquet's Rust code and adds pacquet-only ones.

## What this project is

`pacquet` is pnpm v12, implemented in Rust and the target for new feature
development. The TypeScript CLI under `../pnpm11/` is pnpm v11, which is
maintained for bug fixes. New features are developed only in pacquet.

## Version policy

**Implement new features only in pnpm v12. Do not add them to pnpm v11.** A
new command, flag, behavior, or format introduced in pacquet does not need a
TypeScript implementation.

Bug fixes follow the affected versions. If a bug is present in both pnpm v11
and v12, fix and test it in both implementations. If it is present in only one
version, fix only that version. The repo-wide policy lives in
[`../AGENTS.md`](../AGENTS.md#pnpm-v12-and-v11-development-policy); this section
is the pacquet-side detail.

Working rules:

1. **Classify the change before editing v11.** New features and v12-only bug
   fixes stay in pacquet. Only edit `../pnpm11/` when fixing a bug that is also
   present in v11 or when doing work explicitly requested for v11.
2. **Fix shared bugs in both versions.** For a bug present in both releases,
   find the counterpart under `../pnpm11/` and make both implementations agree
   on logic, edge cases, config resolution, error messages, and file/lockfile
   formats affected by the fix.
3. **Match observable behavior, not structure.** Structural similarity (similar
   function decomposition and names) is a convenience for cross-referencing, not
   a requirement. What must match is what a user or a downstream tool can
   observe for the shared bug fix.
4. **Keep version-specific behavior deliberate.** A new v12 feature is an
   intentional difference, not something to backport to v11. Do not introduce
   unrelated differences while implementing a shared bug fix.
5. **Log emissions are part of shared bug-fix behavior.** When a shared fix
   changes a function that fires `pnpm:<channel>` events through the reporter,
   keep the call site, payload, and ordering consistent in both stacks so
   `@pnpm/cli.default-reporter` parses pacquet's NDJSON the same way it parses
   the TypeScript CLI's. See
   [Reporter / log events](./CODE_STYLE_GUIDE.md#reporter--log-events)
   in the style guide for the convention (channel mapping, threading
   `R: Reporter`, emit-site placement, recording-fake tests).
6. **Prefer real fixtures; reach for the dependency-injection seam
   only when they can't cover the branch.** Most happy paths and
   error paths should be tested with a `tempfile::TempDir`, the
   mocked registry, or an integration test that spawns the actual
   binary. Use the DI seam - a capability trait on the `Host`
   provider, threaded as `Sys: <Bounds>` - only for branches a real
   fixture can't reach portably: filesystem error kinds
   (`PermissionDenied`, `ENOSPC`, and so on), deterministic time, shared
   process-global state a test would otherwise mutate
   (`env::set_var`, `set_current_dir`, the umask, and so on), or the
   external-service happy paths in features like `pnpm login` (2FA)
   and `pnpm publish` (OIDC / provenance) when those land. See
   [Dependency injection for tests](./CODE_STYLE_GUIDE.md#dependency-injection-for-tests)
   in the style guide for the gating rule, the names (`Sys`, `Host`,
   `Fs*`, `Clock`, `EnvVar`, and so on), the eight principles, and the
   `modules-yaml` worked example.

If the intended behavior is unclear or looks wrong, stop and ask the user
rather than guessing.

## Modeling branded string types

TypeScript pnpm leans on _branded_ string types. A branded string is a
plain string narrowed by a phantom property (for example,
`type PkgName = string & { __brand: 'PkgName' }`), so the type system can
track intent that the runtime cannot see. Some brands are stamped through
a validating constructor. Others are minted with a bare `as` type assertion and
have no runtime check at all. Both stacks must preserve that distinction,
because it is part of the public contract pnpm exposes through manifest,
lockfile, state, and config files. The TypeScript brand and the Rust newtype
must agree on validation policy.

Rules for a Rust newtype standing in for a branded string type ("the
TypeScript side" below is its TypeScript counterpart):

1. **Declare a newtype wrapper.** Do not collapse the brand into a plain
   `String` or `&str`. Give the type its own struct so misuse is a type
   error in pacquet too.
2. **If upstream always validates before construction, validate too.**
   When every brand site in pnpm runs through a checking factory, pacquet's
   wrapper must construct only via `TryFrom<String>` and/or `FromStr`. Do
   not provide an infallible public constructor that takes an arbitrary
   string.
3. **If upstream never validates, just brand for type-safety.** Some
   upstream brands exist purely to keep the type system from confusing
   one string slot with another. For example, a brand may exist to prevent
   a `PkgId` from being passed where a `PkgName` is expected, even though
   the value is never validated at runtime. In that case the Rust wrapper
   should expose an infallible `From<String>` (and `From<&str>` when
   convenient). The type-safety win is the whole point, and no validator
   is needed.
4. **If upstream occasionally constructs without validation, expose
   `from_str_unchecked`.** When pnpm sometimes mints the brand via a bare
   `as` assertion, skipping its validator, add a `from_str_unchecked` (or
   similarly named) constructor on the Rust side so callers can opt into
   the same unchecked path explicitly. Keep the validating constructor as
   well. `from_str_unchecked` is the escape hatch, not the default.
5. **Match upstream serde behavior.** If the branded type crosses a
   JSON, YAML, or INI boundary (manifest files, lockfiles, state files,
   config files, and similar), wire the wrapper into serde so the
   validation policy survives serialization:
   - `#[serde(try_from = "String")]` for deserialization, so
     deserialized values go through the validator.
   - `#[serde(into = "String")]` for serialization.
     Use both when the type is round-tripped.
6. **Derive simple conversions with `derive_more`.** When the conversion
   impls implied by the rules above are mechanical (a one-liner that
   wraps or unwraps the inner field), use `#[derive(derive_more::From)]`
   and `#[derive(derive_more::Into)]` rather than handwriting an `impl`
   block. Fall back to a manual `impl` only when the conversion needs
   custom logic, such as validation or normalization. `derive_more` is
   already a workspace dependency.
7. **String-literal unions become `enum`s.** If upstream uses a string
   literal type or a union of string literals (for example,
   `'auto' | 'always' | 'never'`), model it as a Rust `enum`, not a
   newtype wrapper. The set of valid values is closed, so encode that.
8. **Template literal types are branded strings.** If upstream uses a
   string template literal type (for example,
   `` `${string}@${string}` ``), treat it the same as a branded string
   type. Use a newtype wrapper with the validation discipline from rules
   2 through 5 above.

## Follow the project guides

1. Follow the contributing guide in [`CONTRIBUTING.md`](./CONTRIBUTING.md), and **ALWAYS** double-check before committing. It covers commit message format, writing style, setup, and the automated checks to run before committing.
2. Follow the code style guide in [`CODE_STYLE_GUIDE.md`](./CODE_STYLE_GUIDE.md), and **ALWAYS** double-check before committing. It covers code-level conventions not enforced by tooling: imports, modules, naming, ownership and borrowing, parameter type selection, trait bounds, pattern matching, `pipe-trait`, error handling, test layout, logging during tests, and cloning of `Arc` and `Rc`.

## Repo layout (inside `pnpm/`)

- `crates/` - library and binary crates that make up pacquet.
  - `cli`, `package-manager`, `package-manifest`, `lockfile`, `store-dir`,
    `tarball`, `registry`, `network`, `npmrc`, `fs`, `executor`,
    `diagnostics`, `testing-utils`.
- `tasks/` - developer tooling: `integrated-benchmark`, `micro-benchmark`,
  `registry-mock`.
- `CONTRIBUTING.md` - commit-message format, writing style, setup, and the
  automated checks to run before submitting. Read it before submitting code.
- `CODE_STYLE_GUIDE.md` - manual code-style conventions beyond what `cargo
  fmt`, `taplo`, and clippy enforce: imports, modules, naming, ownership
  and borrowing, trait bounds, pattern matching, `pipe-trait`, error
  handling, test layout, and `Arc`/`Rc` cloning. Read it before submitting
  code.

The Rust workspace (`Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`,
`justfile`, `.cargo/`, `.taplo.toml`, etc.) lives at the **repo root**, not
inside `pnpm/`. Run `cargo` and `just` from the repo root.

## Commands

Build, check, lint, and test through the root `package.json` scripts, not by
calling `cargo` or `just` yourself. Each script wraps the `just` recipe or
node script it is listed with below and passes its arguments through. Going
through `pnpm` is what lets a task concurrency group (`concurrencyGroups`
in `pnpm-workspace.yaml`) hold the builds and test runs of every worktree on
a machine to a limit it can carry; a bare `cargo` slips past it. Drop down to `cargo` / `taplo` / etc. only for a
one-off that no script covers.

- `pnpm ready:rust` (`just ready`) - run the same checks CI runs (typos, fmt,
  check, test, lint). It runs all ~11,000 tests in the workspace. CI already
  does that on three platforms for every pull request, so run it locally only
  when a change reaches past the crates you can name (see
  [`CONTRIBUTING.md`](./CONTRIBUTING.md#automated-checks)).
- `pnpm test:rust-affected` (`just test-affected`) - the tests of the crates
  the working tree changes, plus the smoke profile when unselected crates
  depend on them. The default way to test a change; `--help` lists its flags.
- `pnpm test:rust -p <crate>` (`node pnpm/scripts/run-rust-tests.mjs`) - one
  crate's tests, with the sanitized environment `just test` uses.
  `-E '<filterset>'` narrows further: `test(<substring>)` for one test. Prefer
  `-p` over a `package()` filterset when picking crates by hand: `-p`
  restricts what cargo builds, a filterset only selects among what was built.
  Reach for `rdeps()` only at the edge of the dependency graph - for a core
  crate it selects most of the workspace. The
  [`testing-changes`](../.agents/skills/testing-changes/SKILL.md) skill has the
  measured fan-out and how to pick a selection.
- `pnpm test:rust-smoke` (`just smoke`) - one end-to-end test per area of CLI
  behavior, listed in the `smoke` profile in `.config/nextest.toml`.
  `test:rust-affected` runs it automatically when unselected crates depend on
  what changed, standing in for their full test sets; this runs it on its own.
- `pnpm test:rust` (`just test`) - `cargo nextest run` over the whole workspace.
- `pnpm ci:rust-test` / `pnpm ci:pnpr-test` (`just test-pacquet` /
  `just test-pnpr`) - one product's crates.
- `pnpm lint:rust` (`just lint`) - `cargo clippy --locked --workspace --all-targets -- --deny warnings`.
- `pnpm check:rust` (`just check`) - `cargo check --locked --workspace --all-targets`.
- `pnpm build:pnpm` - `cargo build --release --bin pnpm`.
- `just fmt` - the pinned fork (`node pnpm/scripts/rustfmt.mjs --all`) + `taplo format`.
- `just cli -- <args>` - run the pacquet binary.
- `just registry-mock <args>` - manage the mock registry used by tests.
- `just integrated-benchmark <args>` - compare revisions or compare ag
