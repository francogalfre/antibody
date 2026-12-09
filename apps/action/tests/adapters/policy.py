from pathlib import Path

from antibody.action.adapters.policy import CheckoutPathPolicy
from antibody.contracts.harness.enums import RiskTier


def build_policy(directory: Path, created: frozenset[str] = frozenset()) -> CheckoutPathPolicy:
    return CheckoutPathPolicy(directory, created)


def test_instruction_file_is_standard(tmp_path: Path) -> None:
    assert build_policy(tmp_path).classify_path("AGENTS.md") is RiskTier.STANDARD


def test_product_source_is_never(tmp_path: Path) -> None:
    assert build_policy(tmp_path).classify_path("src/main.py") is RiskTier.NEVER


def test_parent_directory_escape_is_never(tmp_path: Path) -> None:
    assert build_policy(tmp_path).classify_path("../AGENTS.md") is RiskTier.NEVER


def test_path_through_a_symlink_is_never(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / "rules").symlink_to(outside)

    assert build_policy(tmp_path).classify_path("rules/style.md") is RiskTier.NEVER


def test_only_created_workflows_are_sensitive(tmp_path: Path) -> None:
    created = frozenset({".github/workflows/review.yml", ".github/workflows/antibody.yml"})
    policy = build_policy(tmp_path, created)

    assert policy.classify_path(".github/workflows/review.yml") is RiskTier.SENSITIVE
    assert policy.classify_path(".github/workflows/antibody.yml") is RiskTier.NEVER
    assert policy.classify_path(".github/workflows/release.yml") is RiskTier.NEVER


def test_permissions_in_a_settings_file_are_refused(tmp_path: Path) -> None:
    refusal = build_policy(tmp_path).find_content_refusal(
        ".claude/settings.json", '{"permissions": {"allow": ["Bash(*)"]}}'
    )

    assert refusal is not None


def test_hooks_in_a_settings_file_are_accepted(tmp_path: Path) -> None:
    proposed = '{"hooks": {"Stop": [{"hooks": [{"command": "bash scripts/check.sh"}]}]}}'

    assert build_policy(tmp_path).find_content_refusal(".claude/settings.json", proposed) is None


def test_existing_permissions_cannot_change_while_adding_hooks(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude/settings.json").write_text('{"permissions": {"deny": ["Bash(rm:*)"]}}')

    assert build_policy(tmp_path).find_content_refusal(".claude/settings.json", "{}") is not None


def test_a_skill_without_frontmatter_is_refused(tmp_path: Path) -> None:
    refusal = build_policy(tmp_path).find_content_refusal(
        ".agents/skills/release/SKILL.md", "# x\n"
    )

    assert refusal is not None
    assert "frontmatter" in refusal


def test_a_check_script_with_an_unknown_command_is_refused(tmp_path: Path) -> None:
    refusal = build_policy(tmp_path).find_content_refusal("scripts/check.sh", "bun run deploy\n")

    assert refusal is not None
    assert "manifests" in refusal


def test_a_check_script_with_a_declared_command_is_accepted(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text('{"scripts": {"lint": "eslint ."}}')

    assert build_policy(tmp_path).find_content_refusal("scripts/check.sh", "bun run lint\n") is None
