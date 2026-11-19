import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path
from antibody.harness.allowlist.enums import PathDenialReason

CREATED_WORKFLOW = ".github/workflows/antibody.yml"


OTHER_CREATED_WORKFLOW = ".github/workflows/review.yml"


def test_a_workflow_antibody_created_is_sensitive() -> None:
    verdict = check_path(OTHER_CREATED_WORKFLOW, frozenset({OTHER_CREATED_WORKFLOW}))

    assert verdict.tier == RiskTier.SENSITIVE
    assert verdict.is_writable
    assert verdict.reason is None


def test_a_workflow_antibody_did_not_create_is_never() -> None:
    verdict = check_path(".github/workflows/ci.yml", frozenset({CREATED_WORKFLOW}))

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == PathDenialReason.FORBIDDEN_WORKFLOW


@pytest.mark.parametrize(
    "path",
    [CREATED_WORKFLOW, ".github/workflows/antibody.yaml", ".GitHub/Workflows/Antibody.YML"],
)
def test_the_antibody_workflow_is_never_even_when_listed_as_created(path: str) -> None:
    verdict = check_path(path, frozenset({path}))

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == PathDenialReason.FORBIDDEN_WORKFLOW


def test_the_same_workflow_is_never_without_a_created_set() -> None:
    assert check_path(CREATED_WORKFLOW).tier == RiskTier.NEVER


@pytest.mark.parametrize(
    "path",
    [
        ".github/workflows/nested/antibody.yml",
        ".github/workflows/antibody.json",
        ".GitHub/Workflows/antibody.yml",
        "src/antibody.yml",
        ".github/workflows/test_antibody.yml",
    ],
)
def test_created_set_cannot_widen_what_a_created_workflow_is(path: str) -> None:
    assert check_path(path, frozenset({path})).tier == RiskTier.NEVER


def test_a_created_workflow_still_loses_to_a_path_trick() -> None:
    path = ".github/workflows/../workflows/antibody.yml"

    assert check_path(path, frozenset({path})).reason == PathDenialReason.PARENT_SEGMENT
