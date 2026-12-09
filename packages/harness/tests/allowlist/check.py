import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path
from antibody.harness.allowlist.enums import PathDenialReason

STANDARD_PATHS = [
    "AGENTS.md",
    "CLAUDE.md",
    ".claude/CLAUDE.md",
    "packages/api/AGENTS.md",
    "apps/web/CLAUDE.md",
    "GEMINI.md",
    "docs/CONVENTIONS.md",
    ".cursorrules",
    ".windsurfrules",
    ".claude/rules/python.md",
    ".claude/rules/nested/typescript.md",
    ".claude/skills/review/SKILL.md",
    ".claude/skills/review/references/guide.md",
    ".claude/commands/review.md",
    ".claude/agents/reviewer.md",
    ".agents/AGENTS.md",
    ".agents/skills/review/SKILL.md",
    ".agents/rules/security.md",
    ".cursor/rules/style.mdc",
    ".pi/prompts/review.md",
    "rules/no-default-export.yml",
    "lint/rules/imports.yaml",
    ".ast-grep/rules/no-console.yml",
    "sgconfig.yml",
    ".semgrep/rules/injection.yml",
    ".semgrep.yml",
    ".github/copilot-instructions.md",
    ".github/instructions/python.instructions.md",
    "eslint.config.js",
    "eslint.config.mjs",
    "eslint.config.ts",
    "packages/web/eslint.config.js",
    ".eslintrc",
    ".eslintrc.json",
    ".eslintrc.js",
    ".eslintrc.yml",
    "biome.json",
    "biome.jsonc",
    ".oxlintrc.json",
    "oxlint.json",
    ".prettierrc",
    ".prettierrc.json",
    ".prettierrc.yaml",
    "prettier.config.js",
    "prettier.config.mjs",
    "ruff.toml",
    ".ruff.toml",
    ".dependency-cruiser.js",
    ".dependency-cruiser.cjs",
    ".dependency-cruiser.json",
    ".importlinter",
    "importlinter.ini",
    "tsconfig.json",
    "tsconfig.base.json",
    "apps/web/tsconfig.build.json",
    "jsconfig.json",
    ".coderabbit.yaml",
    ".coderabbit.yml",
    "greptile.json",
    ".greptile/rules.md",
    ".cursor/BUGBOT.md",
    ".gemini/styleguide.md",
    ".gemini/config.yaml",
    ".sourcery.yaml",
    ".github/pull_request_template.md",
    ".github/PULL_REQUEST_TEMPLATE/bug.md",
    ".antibody/memory.md",
]

SENSITIVE_PATHS = [
    "lefthook.yml",
    ".lefthook.yml",
    "lefthook.yaml",
    ".husky/pre-commit",
    ".husky/commit-msg",
    ".claude/hooks/guard.json",
    ".claude/hooks/readme.md",
    ".cursor/hooks.json",
    "scripts/check.sh",
    "scripts/check-all.ts",
    "scripts/check.js",
    "scripts/check.py",
    "scripts/verify.mjs",
    "scripts/verify-types.sh",
    "lint/rules/no-todo.js",
    "eslint-rules/no-any/index.ts",
    ".eslint/rules/custom.mjs",
    "oxlint/rules/check.py",
    ".github/copilot-setup-steps.yml",
    ".codex/setup.sh",
    ".cursor/environment.json",
    ".claude/settings.json",
    "apps/web/.claude/settings.json",
]

REPORT_ONLY_PATHS = [
    ".claude/settings.local.json",
    ".codex/config.toml",
    ".mcp.json",
    ".cursor/mcp.json",
    ".vscode/mcp.json",
    ".agents/mcp.json",
    ".cursor/rules/mcp.json",
    ".cursorignore",
    ".aiignore",
    ".codeiumignore",
    ".env.example",
    "apps/web/.env.example",
]

NEVER_PATHS = [
    ("src/main.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("apps/web/index.tsx", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("main.go", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/deploy.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/test.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("check.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("src/check.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/check.rb", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("packages/api/scripts/verify-types.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("src/scripts/checkout.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("src/scripts/checker.ts", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/checkpoint.js", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/check-all-things.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("src/lint/rules/no-todo.js", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("lint/rules/no-todo.go", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/check.ps1", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".codex/setup.py", PathDenialReason.FORBIDDEN_MANIFEST),
    (".claude/hooks/run.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".husky/pre-commit.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".claude/skills/review/scripts/run.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".agents/hooks/pre.js", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("node_modules/x/AGENTS.md", PathDenialReason.FORBIDDEN_VENDORED),
    ("vendor/AGENTS.md", PathDenialReason.FORBIDDEN_VENDORED),
    ("dist/eslint.config.js", PathDenialReason.FORBIDDEN_VENDORED),
    (".agents/hooks/x.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".claude/skills/x/scripts/a.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".claude/skills/x/scripts/check.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".agents/skills/x/bin/a.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    ("rules/scripts/a.yml", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".agents/hooks.json", PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION),
    (".claude/skills/x/hooks.json", PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION),
    (".cursor/rules/hooks.json", PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION),
    ("AGENTS.md::$DATA", PathDenialReason.ALTERNATE_DATA_STREAM),
    ("tests/test_main.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("tests/fixtures/AGENTS.md", PathDenialReason.FORBIDDEN_TEST),
    ("packages/a/tests/notes.md", PathDenialReason.FORBIDDEN_TEST),
    ("src/__tests__/data.json", PathDenialReason.FORBIDDEN_TEST),
    ("docs/page.test.md", PathDenialReason.FORBIDDEN_TEST),
    ("test_notes.md", PathDenialReason.FORBIDDEN_TEST),
    ("notes_test.md", PathDenialReason.FORBIDDEN_TEST),
    (".github/workflows/ci.yml", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".github/workflows/nested/deploy.yaml", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".github/workflows/copilot-setup-steps.yml", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".github/dependabot.yml", PathDenialReason.NOT_WRITABLE),
    (".github/CODEOWNERS", PathDenialReason.NOT_WRITABLE),
    ("bun.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("bun.lockb", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("package-lock.json", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("yarn.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("pnpm-lock.yaml", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("uv.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("poetry.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("Cargo.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("go.sum", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("apps/web/Gemfile.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("package.json", PathDenialReason.FORBIDDEN_MANIFEST),
    ("packages/a/package.json", PathDenialReason.FORBIDDEN_MANIFEST),
    ("pyproject.toml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("requirements.txt", PathDenialReason.FORBIDDEN_MANIFEST),
    ("requirements-dev.txt", PathDenialReason.FORBIDDEN_MANIFEST),
    ("go.mod", PathDenialReason.FORBIDDEN_MANIFEST),
    ("Cargo.toml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("deno.json", PathDenialReason.FORBIDDEN_MANIFEST),
    (".env", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".env.local", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".env.example.bak", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("apps/web/.env.production", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("certs/server.pem", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("keys/signing.key", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("secrets/api.md", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".claude/rules/secrets/notes.md", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".git/config", PathDenialReason.FORBIDDEN_HOOK),
    (".git/hooks/pre-commit", PathDenialReason.FORBIDDEN_HOOK),
    (".githooks/pre-push", PathDenialReason.FORBIDDEN_HOOK),
    ("lefthook-local.yml", PathDenialReason.FORBIDDEN_HOOK),
    (".lefthook-local.yaml", PathDenialReason.FORBIDDEN_HOOK),
    ("lefthook.toml", PathDenialReason.FORBIDDEN_HOOK),
    (".antibody/config.yml", PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE),
    (".antibody/state.json", PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE),
]

CASE_AND_LOOKALIKE_PATHS = [
    (".GitHub/Workflows/ci.yml", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".GITHUB/WORKFLOWS/CI.YML", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".ENV", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("Package.JSON", PathDenialReason.FORBIDDEN_MANIFEST),
    ("UV.LOCK", PathDenialReason.FORBIDDEN_LOCKFILE),
    (".Antibody/Config.yml", PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE),
    (".ANTIBODY/STATE.JSON", PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE),
    (".GIT/hooks/pre-commit", PathDenialReason.FORBIDDEN_HOOK),
    (".MCP.json", PathDenialReason.NOT_WRITABLE),
    (".ENV.EXAMPLE", PathDenialReason.NOT_WRITABLE),
    (".Claude/Settings.json", PathDenialReason.NOT_WRITABLE),
    ("Lefthook.yml", PathDenialReason.NOT_WRITABLE),
    (".HUSKY/pre-commit", PathDenialReason.NOT_WRITABLE),
    ("Scripts/Check.sh", PathDenialReason.NOT_WRITABLE),
    ("ESLINT.CONFIG.JS", PathDenialReason.NOT_WRITABLE),
    ("agents.MD", PathDenialReason.NOT_WRITABLE),
    ("agents.md", PathDenialReason.NOT_WRITABLE),
    ("Claude.md", PathDenialReason.NOT_WRITABLE),
    (".Claude/Rules/a.md", PathDenialReason.NOT_WRITABLE),
    (".antibody/MEMORY.md", PathDenialReason.NOT_WRITABLE),
    ("\uff21\uff27\uff25\uff2e\uff34\uff33.md", PathDenialReason.NON_NORMALIZED_UNICODE),
    (".github/\uff57orkflows/ci.yml", PathDenialReason.NON_NORMALIZED_UNICODE),
    ("\u0410GENTS.md", PathDenialReason.DISALLOWED_CHARACTER),
    (".claude/rul\u0435s/a.md", PathDenialReason.DISALLOWED_CHARACTER),
]

UNLISTED_PATHS = [
    "README.md",
    "docs/guide.md",
    "Makefile",
    "Dockerfile",
    ".antibody/other.md",
    ".antibody/memory.md.bak",
    ".claude/rules",
    ".agents",
    ".claude/rules/a.txt",
    ".agents/skills/x/run",
    ".agents/skills/x/install",
    ".agents/data.json",
    "AGENTS.md.bak",
    "docs/AGENTS.md.old",
    "nested/.coderabbit.yaml",
    "nested/.cursorrules",
    ".cursor/rules",
    "rules.yml",
    "scripts/deploy.md",
    "scripts/check",
    "hooks.json",
    "tsconfig.json.bak",
    ".husky/_/husky",
    ".claude/hooks/run",
]


@pytest.mark.parametrize("path", STANDARD_PATHS)
def test_standard_paths_are_writable_without_a_reason(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.STANDARD
    assert verdict.is_writable
    assert verdict.reason is None


@pytest.mark.parametrize("path", SENSITIVE_PATHS)
def test_sensitive_paths_are_writable_at_the_sensitive_tier(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.SENSITIVE
    assert verdict.is_writable
    assert verdict.reason is None


@pytest.mark.parametrize("path", REPORT_ONLY_PATHS)
def test_report_only_paths_are_never_writable(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.REPORT_ONLY
    assert not verdict.is_writable
    assert verdict.reason == PathDenialReason.REPORT_ONLY


@pytest.mark.parametrize(("path", "reason"), NEVER_PATHS)
def test_every_never_category_is_denied_with_its_reason(
    path: str, reason: PathDenialReason
) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert not verdict.is_writable
    assert verdict.reason == reason


@pytest.mark.parametrize(("path", "reason"), CASE_AND_LOOKALIKE_PATHS)
def test_case_variants_and_unicode_lookalikes_are_never(
    path: str, reason: PathDenialReason
) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == reason


@pytest.mark.parametrize("path", UNLISTED_PATHS)
def test_unlisted_paths_are_never_with_not_writable(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == PathDenialReason.NOT_WRITABLE
