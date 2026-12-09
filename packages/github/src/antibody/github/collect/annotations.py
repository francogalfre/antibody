from datetime import datetime

from antibody.github.collect.conclusions import FAILED_CHECK_CONCLUSIONS
from antibody.github.collect.documents import CHECK_RUNS_SELECTION
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CheckRun,
    CheckSuite,
    CollectionRequest,
    PullRequestCommits,
    PullRequestFailedChecks,
)
from antibody.github.transport.schema import GraphQLTransport

CHECK_RUNS_QUERY = build_query(CHECK_RUNS_SELECTION)


def is_check_run_failed_in_window(check_run: CheckRun, since: datetime) -> bool:
    """Tell whether a check run failed at or after `since`.

    Args:
        check_run: A check run.
        since: The start of the collection window.

    Returns:
        True when the conclusion is a failure and the run completed inside the window.
    """
    if check_run.conclusion not in FAILED_CHECK_CONCLUSIONS:
        return False

    return check_run.completed_at is not None and check_run.completed_at >= since


def name_workflow(check_run: CheckRun, suite: CheckSuite) -> CheckRun:
    """Copy the workflow name of a check suite onto its check run.

    Args:
        check_run: A check run of the suite.
        suite: The check suite that holds the check run.

    Returns:
        The check run with the workflow name, unchanged when the suite has no workflow run.
    """
    if suite.workflow_run is None:
        return check_run

    return check_run.model_copy(update={"workflow_name": suite.workflow_run.workflow.name})


def flatten_failed_check_runs(
    pull_request: PullRequestCommits, since: datetime
) -> PullRequestFailedChecks:
    """Keep only the failed check runs of the latest commit of a pull request.

    Args:
        pull_request: A pull request with its latest commit and check suites.
        since: The start of the collection window.

    Returns:
        The pull request with a flat tuple of failed check runs.
    """
    check_runs = tuple(
        name_workflow(check_run, suite)
        for commit_node in pull_request.commits.nodes
        for suite in commit_node.commit.check_suites.nodes
        for check_run in suite.check_runs.nodes
        if is_check_run_failed_in_window(check_run, since)
    )

    return PullRequestFailedChecks(
        number=pull_request.number,
        url=pull_request.url,
        updated_at=pull_request.updated_at,
        check_runs=check_runs,
    )


async def collect_failed_annotations(
    transport: GraphQLTransport, repository: str, since: datetime
) -> tuple[PullRequestFailedChecks, ...]:
    """Collect failed check runs with their annotations, grouped by pull request.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        One entry per pull request that has failed check runs inside the window.
    """
    request = CollectionRequest[PullRequestCommits](
        collector_name="failed_annotations",
        repository=repository,
        since=since,
        query=CHECK_RUNS_QUERY,
        node_model=PullRequestCommits,
    )

    pull_requests = await collect_pull_requests(transport, request)

    flattened = tuple(
        flatten_failed_check_runs(pull_request, since) for pull_request in pull_requests
    )

    return tuple(pull_request for pull_request in flattened if pull_request.check_runs)
