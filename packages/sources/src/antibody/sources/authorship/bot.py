from collections.abc import Sequence

from antibody.contracts.finding.schema import Finding
from antibody.sources.authorship.logins import CODING_AGENT_LOGINS, MAINTENANCE_BOT_LOGINS
from antibody.sources.authorship.schema import PullRequestAuthorship
from antibody.sources.identify.classify import normalize_login
from antibody.sources.identify.logins import BOT_LOGIN_SUFFIX


def is_pull_request_bot_authored(authorship: PullRequestAuthorship) -> bool:
    """Tell whether a maintenance bot such as Dependabot or Renovate opened a pull request.

    Args:
        authorship: The author of the pull request.

    Returns:
        True when the author is a bot account that is not a coding agent. Pull requests of
        coding agents stay, because their review comments are a signal.
    """
    login = normalize_login(authorship.author_login)

    if login in CODING_AGENT_LOGINS:
        return False

    return (
        authorship.is_author_bot
        or authorship.author_login.lower().endswith(BOT_LOGIN_SUFFIX)
        or login in MAINTENANCE_BOT_LOGINS
    )


def drop_bot_authored_findings(
    findings: Sequence[Finding], authorships: Sequence[PullRequestAuthorship]
) -> tuple[Finding, ...]:
    """Remove the findings of pull requests a maintenance bot opened.

    Args:
        findings: Findings from the collection window, review bot comments included.
        authorships: Author of each pull request of the window.

    Returns:
        The findings of every other pull request, in the same order.
    """
    bot_pull_requests = {
        authorship.pull_request_number
        for authorship in authorships
        if is_pull_request_bot_authored(authorship)
    }

    return tuple(
        finding for finding in findings if finding.pull_request_number not in bot_pull_requests
    )
