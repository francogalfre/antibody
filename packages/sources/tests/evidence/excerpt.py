from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.evidence.excerpt import (
    attach_code_excerpt,
    strip_code_excerpt,
    trim_diff_hunk,
)

HUNK = "\n".join(f"+line {number}" for number in range(30))


def build_finding() -> Finding:
    return Finding(
        id="a",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=1,
        author_login="maintainer-one",
        body="Validate the request body with zod.",
        path="src/api/users.ts",
        line=12,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_only_the_lines_next_to_the_comment_are_kept() -> None:
    excerpt = trim_diff_hunk(HUNK)

    assert excerpt.splitlines()[-1] == "+line 29"
    assert len(excerpt.splitlines()) == 8


def test_excerpt_follows_the_comment_text_and_can_be_stripped() -> None:
    finding = attach_code_excerpt(build_finding(), HUNK)

    assert finding is not None
    assert finding.body.startswith("Validate the request body with zod.")
    assert "+line 29" in finding.body
    assert strip_code_excerpt(finding.body) == "Validate the request body with zod."


def test_finding_without_a_hunk_is_unchanged() -> None:
    finding = build_finding()

    assert attach_code_excerpt(finding, None) == finding
    assert attach_code_excerpt(finding, "  ") == finding
