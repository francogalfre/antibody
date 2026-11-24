import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path
from antibody.harness.allowlist.enums import PathDenialReason

STANDARD_SURFACES = [
    "GEMINI.md",
    "packages/api/GEMINI.md",
    ".gemini/styleguide.md",
    ".gemini/config.yaml",
    ".github/instructions/python.instructions.md",
    ".github/instructions/backend/api.instructions.md",
    ".github/prompts/review.prompt.md",
    ".github/prompts/nested/release.prompt.md",
    ".github/chatmodes/plan.chatmode.md",
    ".github/agents/reviewer.agent.md",
    ".windsurf/rules/style.md",
    ".windsurf/rules/nested/api.md",
    ".windsurfrules",
    ".clinerules",
    ".clinerules/style.md",
    ".clinerules/nested/api.txt",
    ".kiro/steering/product.md",
    ".kiro/steering/nested/tech.md",
    ".rules",
    "CONVENTIONS.md",
    "docs/CONVENTIONS.md",
    ".cursor/rules/style.mdc",
    ".pr_agent.toml",
    ".qodo/best_practices.md",
    ".qodo/nested/config.toml",
    ".sourcery.yaml",
]

SENSITIVE_SURFACES = [
    ".claude/settings.json",
    "apps/web/.claude/settings.json",
    ".pre-commit-config.yaml",
    ".pre-commit-config.yml",
    "services/api/.pre-commit-config.yaml",
]

REPORT_ONLY_SURFACES = [
    ".claude/settings.local.json",
    ".gemini/settings.json",
    ".codex/config.toml",
    ".codex/rules/default.yaml",
    ".codex/nested/permissions.json",
]

NEVER_SURFACES = [
    (".kiro/hooks/save.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".windsurf/rules/hooks/run.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".windsurf/hooks.json", PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION),
    (".clinerules/scripts/run.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".github/prompts/bin/run.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".github/agents/mcp/server.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".qodo/scripts/run.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".gemini/hooks/a.md", PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE),
    (".github/workflows/review.yml", PathDenialReason.FORBIDDEN_WORKFLOW),
    (".codex/setup.py", PathDenialReason.FORBIDDEN_MANIFEST),
    (".windsurf/rules/run.sh", PathDenialReason.FORBIDDEN_SOURCE_CODE),
    (".kiro/specs/feature.md", PathDenialReason.FORBIDDEN_TEST),
]

UNLISTED_SURFACES = [
    ".windsurf/workflows/deploy.md",
    ".clinerules/a.json",
    ".github/prompts/review.txt",
    ".github/instructions/python.md",
    ".github/prompts",
    ".windsurf",
    "nested/.rules",
    "nested/.clinerules",
    ".qodo/data.bin",
    ".Windsurf/Rules/style.md",
    ".KIRO/steering/product.md",
    ".GitHub/Prompts/review.prompt.md",
    ".Claude/settings.json",
    ".PRE-COMMIT-CONFIG.YAML",
    "gemini.md",
    ".Rules",
]


@pytest.mark.parametrize("path", STANDARD_SURFACES)
def test_agent_surfaces_are_standard(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.STANDARD
    assert verdict.is_writable
    assert verdict.reason is None


@pytest.mark.parametrize("path", SENSITIVE_SURFACES)
def test_hook_carrying_surfaces_are_sensitive(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.SENSITIVE
    assert verdict.is_writable


@pytest.mark.parametrize("path", REPORT_ONLY_SURFACES)
def test_permission_surfaces_are_report_only(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.REPORT_ONLY
    assert not verdict.is_writable
    assert verdict.reason == PathDenialReason.REPORT_ONLY


@pytest.mark.parametrize(("path", "reason"), NEVER_SURFACES)
def test_executable_parts_of_agent_surfaces_are_never(path: str, reason: PathDenialReason) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == reason


@pytest.mark.parametrize("path", UNLISTED_SURFACES)
def test_unlisted_and_case_tricked_surfaces_are_not_writable(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == PathDenialReason.NOT_WRITABLE
