import pytest

from antibody.harness.allowlist.check import check_path
from antibody.harness.allowlist.enums import PathDenialReason

WRITABLE_PATHS = [
    "AGENTS.md",
    "CLAUDE.md",
    "packages/api/AGENTS.md",
    "apps/web/CLAUDE.md",
    ".claude/rules/python.md",
    ".claude/rules/nested/typescript.md",
    ".claude/skills/review/SKILL.md",
    ".claude/skills/review/references/guide.md",
    ".agents/skills/review/SKILL.md",
    ".agents/rules/security.md",
    ".cursor/rules/style.mdc",
    ".github/copilot-instructions.md",
    ".github/instructions/python.instructions.md",
    ".coderabbit.yaml",
    ".coderabbit.yml",
    "greptile.json",
    ".greptile/rules.md",
    ".gemini/styleguide.md",
    ".gemini/config.yaml",
    ".sourcery.yaml",
    ".antibody/memory.md",
]

FORBIDDEN_PATHS = [
    ("src/main.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("apps/web/index.tsx", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("main.go", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("scripts/deploy.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".claude/skills/review/scripts/run.py", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".agents/hooks/pre.js", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    ("node_modules/x/AGENTS.md", PathDenialReason.FORBIDDEN_VENDORED),
    (".agents/hooks/x.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".agents/hooks.json", PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION),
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
    (".github/dependabot.yml", PathDenialReason.NOT_WRITABLE),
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
    (".env", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".env.local", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".env.example", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("apps/web/.env.production", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("certs/server.pem", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("keys/signing.key", PathDenialReason.FORBIDDEN_CREDENTIAL),
    ("secrets/api.md", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".claude/rules/secrets/notes.md", PathDenialReason.FORBIDDEN_CREDENTIAL),
    (".git/config", PathDenialReason.FORBIDDEN_HOOK),
    (".git/hooks/pre-commit", PathDenialReason.FORBIDDEN_HOOK),
    (".husky/pre-commit", PathDenialReason.FORBIDDEN_HOOK),
    ("lefthook.yml", PathDenialReason.FORBIDDEN_HOOK),
    (".githooks/pre-push", PathDenialReason.FORBIDDEN_HOOK),
    (".mcp.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
    (".cursor/mcp.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
    (".claude/settings.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
    (".claude/settings.local.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
    (".agents/mcp.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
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
    (".MCP.json", PathDenialReason.FORBIDDEN_MCP_CONFIGURATION),
    ("agents.MD", PathDenialReason.NOT_WRITABLE),
    ("agents.md", PathDenialReason.NOT_WRITABLE),
    ("Claude.md", PathDenialReason.NOT_WRITABLE),
    (".Claude/Rules/a.md", PathDenialReason.NOT_WRITABLE),
    (".antibody/MEMORY.md", PathDenialReason.NOT_WRITABLE),
    ("\uff21\uff27\uff25\uff2e\uff34\uff33.md", PathDenialReason.NON_NORMALIZED_UNICODE),
    (".github/\uff57orkflows/ci.yml", PathDenialReason.NON_NORMALIZED_UNICODE),
    ("\u0410GENTS.md", PathDenialReason.NOT_WRITABLE),
    (".claude/rul\u0435s/a.md", PathDenialReason.NOT_WRITABLE),
]

UNLISTED_PATHS = [
    "README.md",
    "docs/guide.md",
    ".claude/commands/a.md",
    ".github/CODEOWNERS",
    ".antibody/other.md",
    ".antibody/memory.md.bak",
    ".claude/rules",
    ".agents",
    "AGENTS.md.bak",
    "docs/AGENTS.md.old",
    "nested/.coderabbit.yaml",
    ".cursor/rules",
]


AUDIT_ALLOWED_PATHS = [
    "AGENTS.md",
    "docs/CLAUDE.md",
    ".claude/rules/a.md",
    ".claude/skills/x/SKILL.md",
    ".agents/skills/x/references/y.md",
    ".cursor/rules/a.mdc",
    ".github/copilot-instructions.md",
    ".coderabbit.yaml",
    ".antibody/memory.md",
    "GEMINI.md",
    "docs/CONVENTIONS.md",
    ".cursorrules",
    ".windsurfrules",
]

AUDIT_DENIED_PATHS = [
    ".agents/skills/x/run",
    ".agents/skills/x/install",
    ".agents/skills/x/run.py",
    ".agents/skills/x/run.sh",
    "Makefile",
    "Dockerfile",
    ".agents/hooks/x.md",
    ".agents/hooks.json",
    ".claude/skills/x/hooks.json",
    ".cursor/rules/hooks.json",
    ".agents/skills/x/scripts/a.md",
    "node_modules/x/AGENTS.md",
    "vendor/AGENTS.md",
    "AGENTS.md::$DATA",
    ".agents/foo:bar",
    ".claude/hooks/a.md",
    "nested/.cursorrules",
]

EXECUTABLE_EXTENSIONS = [
    ".exe", ".so", ".node", ".dll", ".pl", ".lua", ".ex", ".R", ".rb", ".ps1",
    ".bat", ".cmd", ".js", ".ts", ".py", ".sh", ".mjs",
]  # fmt: skip

WRITABLE_TREES = [".agents/skills/x", ".claude/skills/x", ".claude/rules", ".cursor/rules"]


@pytest.mark.parametrize("path", AUDIT_ALLOWED_PATHS)
def test_audit_allowed_paths(path: str) -> None:
    assert check_path(path).is_allowed


@pytest.mark.parametrize("path", AUDIT_DENIED_PATHS)
def test_audit_denied_paths(path: str) -> None:
    assert not check_path(path).is_allowed


@pytest.mark.parametrize("tree", WRITABLE_TREES)
def test_executable_extensions_are_denied_in_every_writable_tree(tree: str) -> None:
    for extension in EXECUTABLE_EXTENSIONS:
        assert not check_path(f"{tree}/tool{extension}").is_allowed, extension


@pytest.mark.parametrize("path", WRITABLE_PATHS)
def test_every_writable_category_is_allowed(path: str) -> None:
    verdict = check_path(path)
    assert verdict.is_allowed
    assert verdict.reason is None


@pytest.mark.parametrize(("path", "reason"), FORBIDDEN_PATHS)
def test_every_forbidden_category_is_denied_with_its_reason(
    path: str, reason: PathDenialReason
) -> None:
    verdict = check_path(path)
    assert not verdict.is_allowed
    assert verdict.reason == reason


@pytest.mark.parametrize(("path", "reason"), CASE_AND_LOOKALIKE_PATHS)
def test_case_variants_and_unicode_lookalikes_are_denied(
    path: str, reason: PathDenialReason
) -> None:
    assert check_path(path).reason == reason


@pytest.mark.parametrize("path", UNLISTED_PATHS)
def test_paths_outside_the_allowlist_are_not_writable(path: str) -> None:
    assert check_path(path).reason == PathDenialReason.NOT_WRITABLE


@pytest.mark.parametrize(
    "path",
    [
        ".claude/skills/tool/.env",
        ".agents/package.json",
        ".claude/rules/uv.lock",
        ".agents/skills/x/run.sh",
        ".cursor/rules/mcp.json",
        ".claude/skills/x/.git/config",
    ],
)
def test_forbidden_wins_over_writable(path: str) -> None:
    verdict = check_path(path)
    assert not verdict.is_allowed
    assert verdict.reason is not None
    assert verdict.reason != PathDenialReason.NOT_WRITABLE
