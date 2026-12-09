from collections.abc import Sequence
from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.group import group_findings

TEST_COMMENTS = (
    "No test for this change",
    "Add a test for the failure path",
    "New handlers must ship with a test",
)
LOGGING_COMMENT = "Use structured logging instead of print"
VECTORS = {
    TEST_COMMENTS[0]: [1.0, 0.8, 0.0, 0.0, 0.0],
    TEST_COMMENTS[1]: [1.0, 0.0, 0.8, 0.0, 0.0],
    TEST_COMMENTS[2]: [1.0, 0.0, 0.0, 0.8, 0.0],
    LOGGING_COMMENT: [0.0, 0.0, 0.0, 0.0, 1.0],
}


class FixtureEmbedder:
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Return the fixed vector of each fixture comment."""
        return [VECTORS[text] for text in texts]


def build_finding(finding_id: str, pull_request_number: int, body: str, path: str) -> Finding:
    return Finding(
        id=finding_id,
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body=body,
        path=path,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{pull_request_number}#r{finding_id}",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_comments_about_one_theme_group_across_different_folders() -> None:
    findings = [
        build_finding("t1", 1, TEST_COMMENTS[0], "src/api/users.ts"),
        build_finding("t2", 2, TEST_COMMENTS[1], "src/billing/invoice.ts"),
        build_finding("t3", 3, TEST_COMMENTS[2], "web/pages/home.tsx"),
        build_finding("l1", 4, LOGGING_COMMENT, "src/api/users.ts"),
    ]

    groups = group_findings(findings, FixtureEmbedder(), minimum_pull_requests_per_group=3)

    assert len(groups) == 1
    assert {finding.id for finding in groups[0].findings} == {"t1", "t2", "t3"}


def test_a_shared_folder_does_not_merge_unrelated_comments() -> None:
    findings = [
        build_finding("t1", 1, TEST_COMMENTS[0], "src/api/users.ts"),
        build_finding("l1", 2, LOGGING_COMMENT, "src/api/users.ts"),
    ]

    groups = group_findings(findings, FixtureEmbedder(), minimum_pull_requests_per_group=1)

    assert len(groups) == 2
