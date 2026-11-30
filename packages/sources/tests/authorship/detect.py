from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.authorship.detect import is_pull_request_agent_authored
from antibody.sources.authorship.mark import mark_agent_authored_findings
from antibody.sources.authorship.schema import PullRequestAuthorship


def build_authorship(
    pull_request_number: int, author_login: str, *commit_messages: str
) -> PullRequestAuthorship:
    return PullRequestAuthorship(
        pull_request_number=pull_request_number,
        author_login=author_login,
        commit_messages=commit_messages,
    )


def build_finding(pull_request_number: int) -> Finding:
    return Finding(
        id=f"f{pull_request_number}",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body="Body.",
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_known_agent_accounts_are_agents() -> None:
    for login in ("Copilot", "copilot-swe-agent[bot]", "devin-ai-integration[bot]", "cursoragent"):
        assert is_pull_request_agent_authored(build_authorship(1, login))


def test_human_without_trailers_is_not_an_agent() -> None:
    assert not is_pull_request_agent_authored(
        build_authorship(1, "maintainer-one", "fix: rounding")
    )


def test_co_author_trailers_are_agents() -> None:
    trailers = (
        "feat: add cart\n\nCo-Authored-By: Claude <noreply@anthropic.com>",
        "fix: total\n\nCo-authored-by: Cursor Agent <cursoragent@cursor.com>",
        "chore: tidy\n\nCo-authored-by: aider (gpt-5) <noreply@aider.chat>",
        "docs: notes\n\nCo-Authored-By: Gemini <gemini@google.com>",
    )

    for message in trailers:
        assert is_pull_request_agent_authored(build_authorship(1, "maintainer-one", message))


def test_generated_with_line_is_an_agent() -> None:
    message = "feat: x\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"

    assert is_pull_request_agent_authored(build_authorship(1, "maintainer-one", message))


def test_human_co_author_is_not_an_agent() -> None:
    message = "feat: x\n\nCo-authored-by: Jane Doe <jane@example.com>"

    assert not is_pull_request_agent_authored(build_authorship(1, "maintainer-one", message))


def test_only_findings_of_agent_pull_requests_are_marked() -> None:
    findings = [build_finding(1), build_finding(2)]
    authorships = [build_authorship(1, "copilot-swe-agent"), build_authorship(2, "maintainer-one")]

    marked = mark_agent_authored_findings(findings, authorships)

    assert [finding.is_agent_authored for finding in marked] == [True, False]
