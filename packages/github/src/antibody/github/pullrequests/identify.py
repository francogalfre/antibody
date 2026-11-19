from antibody.github.labels.names import ANTIBODY_LABEL_NAME
from antibody.github.pullrequests.limits import ANTIBODY_BRANCH_PREFIX
from antibody.github.pullrequests.schema import PullRequestSummary


def is_antibody_pull_request(pull_request: PullRequestSummary) -> bool:
    """Tell whether a pull request was opened by Antibody.

    Args:
        pull_request: The pull request summary.

    Returns:
        True when the head branch starts with `antibody/` or the `antibody` label is set.
    """
    return (
        pull_request.head_branch.startswith(ANTIBODY_BRANCH_PREFIX)
        or ANTIBODY_LABEL_NAME in pull_request.label_names
    )
