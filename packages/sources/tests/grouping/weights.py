from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.rank import compute_recurrence_score, rank_groups_by_recurrence


def build_group(fingerprint: str, agent_pull_requests: int, human_pull_requests: int) -> Group:
    numbers = range(1, agent_pull_requests + human_pull_requests + 1)
    findings = tuple(
        Finding(
            id=f"{fingerprint}{number}",
            source=FindingSource.HUMAN,
            origin=FindingOrigin.REVIEW_THREAD,
            repository="acme/widgets",
            pull_request_number=number,
            author_login="maintainer-one",
            body="Body.",
            path=None,
            line=None,
            url="https://github.com/acme/widgets/pull/1#r1",
            created_at=datetime(2026, 11, 12, tzinfo=UTC),
            is_agent_authored=number <= agent_pull_requests,
        )
        for number in numbers
    )

    return Group(
        id=f"group-{fingerprint}",
        fingerprint=fingerprint,
        label=fingerprint,
        findings=findings,
        pull_request_count=len(findings),
    )


def test_agent_authored_pull_requests_weigh_more() -> None:
    assert compute_recurrence_score(build_group("a", 2, 1)) == 5.0


def test_agent_authored_group_outranks_a_larger_human_group() -> None:
    human_group = build_group("h", 0, 4)
    agent_group = build_group("g", 3, 0)

    ranked = rank_groups_by_recurrence((human_group, agent_group))

    assert [group.fingerprint for group in ranked] == ["g", "h"]
