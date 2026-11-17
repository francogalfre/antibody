import structlog

from antibody.github.publish.schema import OpenedPullRequest, PullRequestRequest
from antibody.github.transport.schema import RestTransport

logger = structlog.get_logger()


async def open_pull_request(
    transport: RestTransport, request: PullRequestRequest
) -> OpenedPullRequest | None:
    """Open a pull request from the head branch into the base branch.

    Args:
        transport: The REST transport.
        request: The repository, title, body and branches.

    Returns:
        The opened pull request, or None in dry-run mode.
    """
    if request.is_dry_run:
        logger.info("github.pull_request.dry_run", title=request.title)
        return None

    opened = await transport.create_pull_request(request)
    logger.info("github.pull_request.opened", number=opened.number)

    return opened
