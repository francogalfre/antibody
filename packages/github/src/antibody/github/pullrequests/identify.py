from antibody.github.pullrequests.limits import ANTIBODY_AUTHOR_LOGINS, ANTIBODY_BRANCH_PREFIX
from antibody.github.pullrequests.schema import PullRequestSummary


def is_antibody_pull_request(pull_request: PullRequestSummary) -> bool:
    """Tell whether a pull request was opened by Antibody.

    A fork can name its branch `antibody/` and add any label, so neither counts alone.

    Args:
        pull_request: The pull request summary.

    Returns:
        True when the head repository is the base repository, the author is the Antibody
        GitHub App bot or `github-actions[bot]`, and the head branch starts with `antibody/`.
    """
    if pull_request.head_repository is None:
        return False

    is_same_repository = (
        pull_request.head_repository.casefold() == pull_request.base_repository.casefold()
    )

    return (
        is_same_repository
        and pull_request.author_login in ANTIBODY_AUTHOR_LOGINS
        and pull_request.head_branch.startswith(ANTIBODY_BRANCH_PREFIX)
    )
