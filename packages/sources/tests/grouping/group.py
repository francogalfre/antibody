from collections.abc import Sequence
from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.fingerprint.compute import compute_group_fingerprint
from antibody.sources.grouping.group import group_findings

TOPIC_VECTORS = {
    "logging": [1.0, 0.0, 0.0],
    "naming": [0.0, 1.0, 0.0],
    "typing": [0.0, 0.0, 1.0],
}


class KeywordEmbedder:
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Return the vector of the first topic named in each text."""
        return [
            next(vector for topic, vector in TOPIC_VECTORS.items() if topic in text)
            for text in texts
        ]


def build_finding(finding_id: str, pull_request_number: int, body: str) -> Finding:
    return Finding(
        id=finding_id,
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body=body,
        path=None,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{pull_request_number}#r{finding_id}",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def build_findings() -> list[Finding]:
    return [
        build_finding("a", 1, "Use structured logging here. It helps."),
        build_finding("b", 2, "Use structured logging in this module."),
        build_finding("c", 3, "Prefer structured logging over print."),
        build_finding("d", 4, "Fix the naming of this function. It is vague."),
        build_finding("e", 4, "Another naming problem in the same pull request."),
    ]


def test_groups_span_the_minimum_number_of_pull_requests() -> None:
    groups = group_findings(build_findings(), KeywordEmbedder(), minimum_pull_requests_per_group=2)

    assert len(groups) == 1
    assert groups[0].pull_request_count == 3
    assert {finding.id for finding in groups[0].findings} == {"a", "b", "c"}


def test_findings_from_one_pull_request_do_not_make_a_group() -> None:
    groups = group_findings(build_findings(), KeywordEmbedder(), minimum_pull_requests_per_group=2)

    assert all("naming" not in group.label for group in groups)


def test_fingerprint_is_the_hash_of_the_sorted_finding_ids() -> None:
    groups = group_findings(build_findings(), KeywordEmbedder(), minimum_pull_requests_per_group=2)

    assert groups[0].fingerprint == compute_group_fingerprint(("a", "b", "c"))
    assert groups[0].id == f"group-{groups[0].fingerprint[:12]}"


def test_label_is_the_first_sentence_of_the_most_central_finding() -> None:
    groups = group_findings(build_findings(), KeywordEmbedder(), minimum_pull_requests_per_group=2)

    assert groups[0].label == "Use structured logging here."


def test_fingerprint_does_not_depend_on_input_order() -> None:
    reversed_findings = list(reversed(build_findings()))

    groups = group_findings(reversed_findings, KeywordEmbedder(), minimum_pull_requests_per_group=2)

    assert groups[0].fingerprint == compute_group_fingerprint(("a", "b", "c"))


def test_no_findings_make_no_groups() -> None:
    assert group_findings([], KeywordEmbedder(), minimum_pull_requests_per_group=2) == ()


def test_a_single_finding_cannot_reach_the_minimum() -> None:
    findings = [build_finding("a", 1, "Use structured logging.")]

    assert group_findings(findings, KeywordEmbedder(), minimum_pull_requests_per_group=2) == ()
