from datetime import datetime

from antibody.action.collection.schema import AuthorshipReading
from antibody.contracts.finding.schema import Finding
from antibody.github.client.schema import GitHubClient
from antibody.github.collect.schema import PullRequestAuthorship as GitHubAuthorship
from antibody.sources.authorship.bot import drop_bot_authored_findings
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
        is_author_bot=authorship.is_author_bot,
        changed_paths=authorship.changed_paths,
    )


def list_changed_paths(
    authorships: tuple[GitHubAuthorship, ...], findings: tuple[Finding, ...]
) -> dict[int, tuple[str, ...]]:
    """Keep the changed files of the pull requests that still have findings."""
    pull_request_numbers = {finding.pull_request_number for finding in findings}

    return {
        authorship.pull_request_number: authorship.changed_paths
        for authorship in authorships
        if authorship.pull_request_number in pull_request_numbers and authorship.changed_paths
    }


async def read_authorship(
    client: GitHubClient, repository: str, since: datetime, findings: tuple[Finding, ...]
) -> AuthorshipReading:
    """Drop the findings of bot pull requests, flag the agent ones and list the changed files.

    Args:
        client: The GitHub client.
        repository: The repository as `owner/name`.
        since: The start of the collection window.
        findings: The findings of the window.

    Returns:
        The remaining findings in the same order, flagged when a coding agent wrote their
        pull request, and the changed files of each pull request that still has findings.
        No request is made when there are no findings.
    """
    if not findings:
        return AuthorshipReading(findings=findings, changed_paths_by_pull_request={})

    authorships = await client.collect_pull_request_authorship(repository, since)
    converted = tuple(map(convert_authorship, authorships))

    kept = drop_bot_authored_findings(findings, converted)
    marked = mark_agent_authored_findings(kept, converted)

    return AuthorshipReading(
        findings=marked, changed_paths_by_pull_request=list_changed_paths(authorships, marked)
    )
