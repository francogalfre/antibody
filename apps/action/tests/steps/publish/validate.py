from pathlib import Path

from antibody.action.steps.publish.limits import TIER_MISMATCH_REASON
from antibody.action.steps.publish.validate import check_patch
from antibody.action.testing.builders import build_group, build_patch
from antibody.contracts.harness.enums import RiskTier

GROUP = build_group((1, 2, 3))


def test_standard_instruction_file_passes(tmp_path: Path) -> None:
    check = check_patch(build_patch(("AGENTS.md",), GROUP), tmp_path, frozenset())

    assert check.refusal_reason is None
    assert check.tier is RiskTier.STANDARD


def test_product_source_is_refused_even_when_the_agent_claims_standard(tmp_path: Path) -> None:
    patch = build_patch(("AGENTS.md", "src/main.py"), GROUP, RiskTier.STANDARD)

    check = check_patch(patch, tmp_path, frozenset())

    assert check.tier is None
    assert check.refusal_reason is not None
    assert "src/main.py" in check.refusal_reason


def test_parent_directory_escape_is_refused(tmp_path: Path) -> None:
    check = check_patch(build_patch(("../AGENTS.md",), GROUP), tmp_path, frozenset())

    assert check.refusal_reason is not None


def test_workflow_not_created_by_antibody_is_refused(tmp_path: Path) -> None:
    patch = build_patch((".github/workflows/release.yml",), GROUP, RiskTier.SENSITIVE)

    assert check_patch(patch, tmp_path, frozenset()).refusal_reason is not None


def test_sensitive_path_claimed_as_standard_is_refused(tmp_path: Path) -> None:
    patch = build_patch(("lefthook.yml",), GROUP, RiskTier.STANDARD)

    check = check_patch(patch, tmp_path, frozenset())

    assert check.refusal_reason is not None


def test_sensitive_patch_with_the_right_claim_passes(tmp_path: Path) -> None:
    patch = build_patch(("lefthook.yml", ".husky/pre-commit"), GROUP, RiskTier.SENSITIVE)

    assert check_patch(patch, tmp_path, frozenset()).tier is RiskTier.SENSITIVE


def test_a_patch_mixing_two_tiers_is_refused_whatever_it_claims(tmp_path: Path) -> None:
    for claimed in (RiskTier.SENSITIVE, RiskTier.STANDARD):
        patch = build_patch(("lefthook.yml", "AGENTS.md"), GROUP, claimed)

        check = check_patch(patch, tmp_path, frozenset())

        assert check.tier is None
        assert check.refusal_reason == TIER_MISMATCH_REASON


def test_symlinked_parent_is_refused(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / ".claude").symlink_to(outside)
    patch = build_patch((".claude/rules/api.md",), GROUP)

    assert check_patch(patch, tmp_path, frozenset()).refusal_reason is not None


def test_the_memory_file_travels_with_a_sensitive_patch(tmp_path: Path) -> None:
    patch = build_patch(("lefthook.yml", ".antibody/memory.md"), GROUP, RiskTier.SENSITIVE)

    check = check_patch(patch, tmp_path, frozenset())

    assert check.refusal_reason is None
    assert check.tier is RiskTier.SENSITIVE


def test_a_check_script_with_an_undeclared_command_is_refused_at_publish(tmp_path: Path) -> None:
    patch = build_patch(("scripts/check.sh",), GROUP, RiskTier.SENSITIVE)

    check = check_patch(patch, tmp_path, frozenset())

    assert check.tier is None
    assert check.refusal_reason is not None
