from collections.abc import Sequence
from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource, Severity
from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.words import select_embedding_text

TOPIC_VECTORS = {
    "logging": [1.0, 0.0],
    "naming": [0.0, 1.0],
}


class KeywordEmbedder:
    def __init__(self) -> None:
        self.texts_embedded: list[str] = []

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Record the texts and return the vector of the first topic named in each."""
        self.texts_embedded.extend(texts)

        return [
            next(vector for topic, vector in TOPIC_VECTORS.items() if topic in text)
            for text in texts
        ]


def build_finding(finding_id: str, pull_request_number: int, problem: str | None) -> Finding:
    interpretation = (
        Interpretation(problem=problem, severity=Severity.MEDIUM, suggested_layer=None)
        if problem
        else None
    )

    return Finding(
        id=finding_id,
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body="Please change this, it is not what we do here.",
        path=None,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{pull_request_number}#r{finding_id}",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
        interpretation=interpretation,
    )


def test_interpreted_problem_is_used_when_present() -> None:
    finding = build_finding("a", 1, "Missing structured logging.")

    assert select_embedding_text(finding) == "Missing structured logging."


def test_cleaned_body_is_used_without_interpretation() -> None:
    finding = build_finding("a", 1, None)

    assert select_embedding_text(finding) == finding.body


def test_grouping_embeds_the_interpretation_and_labels_with_it() -> None:
    findings = [
        build_finding("a", 1, "Missing structured logging in handlers."),
        build_finding("b", 2, "No structured logging in this module."),
    ]
    embedder = KeywordEmbedder()

    groups = group_findings(findings, embedder, minimum_pull_requests_per_group=2)

    assert embedder.texts_embedded == [
        "Missing structured logging in handlers.",
        "No structured logging in this module.",
    ]
    assert groups[0].label == "Missing structured logging in handlers."
