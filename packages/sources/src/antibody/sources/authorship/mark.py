from collections.abc import Sequence

from antibody.contracts.finding.schema import Finding
from antibody.sources.authorship.detect import is_pull_request_agent_authored
from antibody.sources.authorship.schema import PullRequestAuthorship


def mark_agent_authored_findings(
    findings: Sequence[Finding], authorships: Sequence[PullRequestAuthorship]
) -> tuple[Finding, ...]:
    """Set `is_agent_authored` on the findings of pull requests a coding agent wrote.

    Args:
        findings: Findings from the collection window.
        authorships: Author and commit messages of the pull requests.

    Returns:
        The findings in the same order, flagged when their pull request is agent authored.
    """
    agent_pull_requests = {
        authorship.pull_request_number
        for authorship in authorships
        if is_pull_request_agent_authored(authorship)
    }

    return tuple(
        finding.model_copy(update={"is_agent_authored": True})
        if finding.pull_request_number in agent_pull_requests
        else finding
        for finding in findings
    )
