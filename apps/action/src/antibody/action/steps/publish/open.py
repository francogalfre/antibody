from antibody.action.steps.publish.limits import COMMIT_MESSAGE_MAX_LENGTH, COMMIT_MESSAGE_PREFIX
from antibody.action.steps.publish.schema import PreparedPullRequest
from antibody.github.client.schema import GitHubClient
from antibody.github.labels.schema import LabelRequest
from antibody.github.publish.schema import BranchRequest, CommitRequest, PullRequestRequest


async def commit_to_new_branch(
    client: GitHubClient, repository: str, base_branch: str, prepared: PreparedPullRequest
) -> None:
    """Create the branch from the base branch and commit the files to it."""
    await client.create_branch(
        BranchRequest(
            repository=repository,
            branch_name=prepared.branch_name,
            base_branch=base_branch,
            is_dry_run=False,
        )
    )
    message = f"{COMMIT_MESSAGE_PREFIX}{prepared.patch.title}"[:COMMIT_MESSAGE_MAX_LENGTH]

    await client.commit_files(
        CommitRequest(
            repository=repository,
            branch_name=prepared.branch_name,
            base_branch=base_branch,
            message=message,
            files=prepared.files,
            is_dry_run=False,
        )
    )


async def add_labels(
    client: GitHubClient, repository: str, pull_request_number: int, label_names: tuple[str, ...]
) -> None:
    """Label a pull request."""
    for label_name in label_names:
        await client.add_label(
            LabelRequest(
                repository=repository,
                pull_request_number=pull_request_number,
                label_name=label_name,
                is_dry_run=False,
            )
        )


async def open_prepared_pull_request(
    client: GitHubClient, repository: str, base_branch: str, prepared: PreparedPullRequest
) -> PreparedPullRequest:
    """Create the branch, commit the files, open the pull request and label it."""
    await commit_to_new_branch(client, repository, base_branch, prepared)

    opened = await client.open_pull_request(
        PullRequestRequest(
            repository=repository,
            title=prepared.title,
            body=prepared.body,
            head_branch=prepared.branch_name,
            base_branch=base_branch,
            is_dry_run=False,
        )
    )

    if opened is None:
        return prepared

    await add_labels(client, repository, opened.number, prepared.label_names)

    return prepared.model_copy(update={"url": opened.url})
