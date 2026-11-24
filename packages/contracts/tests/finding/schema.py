import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.finding.schema import Finding


def build_finding_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    payload: dict[str, JsonValue] = {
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
    return payload | overrides


def test_valid_finding_is_accepted() -> None:
    finding = Finding.model_validate(build_finding_payload())

    assert finding.pull_request_number == 7


def test_repository_without_owner_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Finding.model_validate(build_finding_payload(repository="antibody"))


def test_naive_datetime_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Finding.model_validate(build_finding_payload(created_at="2026-01-01T00:00:00"))


def test_line_zero_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Finding.model_validate(build_finding_payload(line=0))


def test_finding_is_not_agent_authored_by_default() -> None:
    assert Finding.model_validate(build_finding_payload()).is_agent_authored is False


def test_finding_can_be_marked_agent_authored() -> None:
    finding = Finding.model_validate(build_finding_payload(is_agent_authored=True))

    assert finding.is_agent_authored is True
