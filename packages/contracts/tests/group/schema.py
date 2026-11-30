import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.group.enums import FailureCause
from antibody.contracts.group.schema import Group, HarnessCoverage


def build_finding_payload() -> dict[str, JsonValue]:
    return {
        "id": "finding-1",
        "source": "coderabbit",
        "origin": "review_thread",
        "repository": "francogalfre/antibody",
        "pull_request_number": 7,
        "author_login": "coderabbitai",
        "body": "Prefer early returns.",
        "path": "src/main.py",
        "line": 12,
        "url": "https://github.com/francogalfre/antibody/pull/7#discussion_r1",
        "created_at": "2026-01-01T00:00:00+00:00",
    }


def build_group_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    findings: JsonValue = [build_finding_payload()]
    payload: dict[str, JsonValue] = {
        "id": "group-1",
        "fingerprint": "abc",
        "label": "Early returns",
        "findings": findings,
        "pull_request_count": 1,
    }

    return payload | overrides


def build_coverage_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    payload: dict[str, JsonValue] = {"path": "AGENTS.md", "similarity": 0.5, "is_enforced": False}

    return payload | overrides


def test_group_without_coverage_defaults_to_empty() -> None:
    assert Group.model_validate(build_group_payload()).harness_coverage == ()


def test_group_keeps_the_coverage_it_is_given() -> None:
    coverage: JsonValue = [build_coverage_payload()]
    group = Group.model_validate(build_group_payload(harness_coverage=coverage))

    assert group.harness_coverage[0].path == "AGENTS.md"


@pytest.mark.parametrize("similarity", [-0.01, 1.01])
def test_similarity_outside_zero_and_one_is_rejected(similarity: float) -> None:
    with pytest.raises(ValidationError):
        HarnessCoverage.model_validate(build_coverage_payload(similarity=similarity))


@pytest.mark.parametrize("similarity", [0, 1])
def test_similarity_at_the_bounds_is_accepted(similarity: float) -> None:
    assert HarnessCoverage.model_validate(build_coverage_payload(similarity=similarity))


def test_coverage_with_an_unknown_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        HarnessCoverage.model_validate(build_coverage_payload(extra="x"))


def test_unknown_failure_cause_is_rejected() -> None:
    with pytest.raises(ValueError, match="bad_luck"):
        FailureCause("bad_luck")


def test_group_without_a_hint_defaults_to_none() -> None:
    group = Group.model_validate(build_group_payload())

    assert group.failure_cause_hint is None
    assert group.failure_cause_reason is None


def test_group_keeps_the_failure_cause_hint_it_is_given() -> None:
    group = Group.model_validate(
        build_group_payload(failure_cause_hint="missing_convention", failure_cause_reason="Why.")
    )

    assert group.failure_cause_hint is FailureCause.MISSING_CONVENTION
    assert group.failure_cause_reason == "Why."


def test_group_with_an_unknown_failure_cause_hint_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Group.model_validate(build_group_payload(failure_cause_hint="bad_luck"))
