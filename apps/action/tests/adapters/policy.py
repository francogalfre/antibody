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
