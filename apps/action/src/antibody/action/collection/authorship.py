from datetime import datetime

from antibody.contracts.finding.schema import Finding
from antibody.github.client.schema import GitHubClient
from antibody.github.collect.schema import PullRequestAuthorship as GitHubAuthorship
from antibody.sources.authorship.mark import mark_agent_authored_findings
from antibody.sources.authorship.schema import PullRequestAuthorship


def convert_authorship(authorship: GitHubAuthorship) -> PullRequestAuthorship:
    """Turn the GitHub authorship into the one the sources package reads.

    Args:
        authorship: The author and commit messages as GitHub reports them.

    Returns:
        The same facts, with a deleted author as an empty login that matches no agent account.
    """
    return PullRequestAuthorship(
        pull_request_number=authorship.pull_request_number,
        author_login=authorship.author_login or "",
        commit_messages=authorship.commit_messages,
    )


async def mark_findings_by_authorship(
    client: GitHubClient, repository: str, since: datetime, findings: tuple[Finding, ...]
) -> tuple[Finding, ...]:
    """Flag the findings of pull requests a coding agent wrote.

    Args:
        client: The GitHub client.
        repository: The repository as `owner/name`.
        since: The start of the collection window.
        findings: The findings of the window.

    Returns:
        The findings in the same order. No request is made when there are no findings.
    """
    if not findings:
        return findings

    authorships = await client.collect_pull_request_authorship(repository, since)

    return mark_agent_authored_findings(findings, tuple(map(convert_authorship, authorships)))
