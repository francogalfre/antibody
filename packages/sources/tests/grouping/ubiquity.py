from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.ubiquity import split_environment_noise

TOTAL_PULL_REQUESTS = 50


def build_group(name: str, pull_request_count: int, source: FindingSource) -> Group:
    findings = tuple(
        Finding(
            id=f"{name}-{number}",
            source=source,
            origin=FindingOrigin.CHECK_ANNOTATION,
            repository="acme/widgets",
            pull_request_number=number,
            author_login="lint",
            body="E501 line too long",
            path="src/app.py",
            line=1,
            url=f"https://example.test/acme/widgets/pull/{number}",
            created_at=datetime(2026, 11, 12, tzinfo=UTC),
        )
        for number in range(1, pull_request_count + 1)
    )

    return Group(
        id=f"group-{name}",
        fingerprint=name,
        label=name,
        findings=findings,
        pull_request_count=pull_request_count,
    )


def test_ci_group_on_most_pull_requests_is_environment_noise() -> None:
    noisy = build_group("noisy", 40, FindingSource.CI)

    split = split_environment_noise((noisy,), TOTAL_PULL_REQUESTS)

    assert split.noise == (noisy,)
    assert split.kept == ()


def test_lint_group_on_thirty_percent_of_pull_requests_is_kept() -> None:
    recurring = build_group("recurring", 15, FindingSource.CI)

    split = split_environment_noise((recurring,), TOTAL_PULL_REQUESTS)

    assert split.kept == (recurring,)
    assert split.noise == ()


def test_human_group_on_most_pull_requests_is_kept() -> None:
    human = build_group("human", 40, FindingSource.HUMAN)

    assert split_environment_noise((human,), TOTAL_PULL_REQUESTS).kept == (human,)


def test_small_samples_are_never_noise() -> None:
    noisy = build_group("noisy", 3, FindingSource.CI)

    assert split_environment_noise((noisy,), 4).kept == (noisy,)
