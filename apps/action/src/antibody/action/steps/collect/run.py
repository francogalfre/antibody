from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.artifact.write import write_artifact
from antibody.action.collection.authorship import read_authorship
from antibody.action.collection.findings import collect_findings
from antibody.action.collection.window import find_window_start
from antibody.action.configuration.load import load_configuration
from antibody.action.remote.read import read_remote_state
from antibody.action.steps.schema import StepContext
from antibody.contracts.state.schema import MergedPullRequest
from antibody.github.client.schema import GitHubClient
from antibody.github.collect.limits import MAXIMUM_PULL_REQUESTS_PER_COLLECTION
from antibody.github.pullrequests.schema import PullRequestSummary


def list_merges(pull_requests: tuple[PullRequestSummary, ...]) -> tuple[MergedPullRequest, ...]:
    """Keep the head branch and the merge date of each merged pull request."""
    return tuple(
        MergedPullRequest(branch_name=item.head_branch, merged_at=item.merged_at)
        for item in pull_requests
        if item.merged_at is not None
    )


async def run_collect_step(context: StepContext, client: GitHubClient) -> CollectedFindings:
    """Collect findings and pull request counts. This step holds no model key."""
    repository = context.environment.repository

    configuration = load_configuration(context.file_system, context.checkout_directory)
    state = await read_remote_state(client, repository)
    since = find_window_start(state, configuration, context.now)

    await client.ensure_points_budget(MAXIMUM_PULL_REQUESTS_PER_COLLECTION)

    collection = await collect_findings(client, repository, since, configuration)
    authorship = await read_authorship(client, repository, since, collection.findings)
    collected_pull_request_count = await client.count_pull_requests(repository, since)
    open_pull_requests = await client.list_open_antibody_pull_requests(repository)
    rejected_pull_requests = await client.list_rejected_antibody_pull_requests(repository, since)
    merged_pull_requests = await client.list_merged_antibody_pull_requests(repository, since)

    collected = CollectedFindings(
        collected_until=context.now,
        window_start=since,
        ignored_author_count=collection.ignored_author_count,
        findings=authorship.findings,
        changed_paths_by_pull_request=authorship.changed_paths_by_pull_request,
        open_pull_request_count=len(open_pull_requests),
        collected_pull_request_count=collected_pull_request_count,
        rejected_pull_request_titles=tuple(item.title for item in rejected_pull_requests),
        merged_pull_requests=list_merges(merged_pull_requests),
        state=state,
    )
    write_artifact(context.checkout_directory, FINDINGS_FILE_NAME, collected)

    return collected
