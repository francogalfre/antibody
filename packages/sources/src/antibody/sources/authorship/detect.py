from antibody.sources.authorship.logins import CODING_AGENT_LOGINS
from antibody.sources.authorship.patterns import AGENT_TRAILER_PATTERN
from antibody.sources.authorship.schema import PullRequestAuthorship
from antibody.sources.identify.classify import normalize_login


def is_pull_request_agent_authored(authorship: PullRequestAuthorship) -> bool:
    """Tell whether a coding agent wrote a pull request.

    Args:
        authorship: The author and commit messages of the pull request.

    Returns:
        True when the author is a known coding agent account, or when a commit message
        carries an agent co-author trailer or a "generated with" line.
    """
    if normalize_login(authorship.author_login) in CODING_AGENT_LOGINS:
        return True

    return any(
        AGENT_TRAILER_PATTERN.search(message) is not None for message in authorship.commit_messages
    )
