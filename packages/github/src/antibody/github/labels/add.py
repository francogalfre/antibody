import structlog

from antibody.github.labels.ensure import ensure_label_exists
from antibody.github.labels.schema import LabelAttachment, LabelRequest
from antibody.github.transport.schema import PullRequestTransport

logger = structlog.get_logger()


async def add_label(transport: PullRequestTransport, request: LabelRequest) -> bool:
    """Add a label to a pull request, creating the label first when missing.

    Args:
        transport: The pull request transport.
        request: The repository, pull request number and label name.

    Returns:
        True when the label was added, False in dry-run mode.
    """
    if request.is_dry_run:
        logger.info("github.label.dry_run", label_name=request.label_name)
        return False

    await ensure_label_exists(transport, request.repository, request.label_name)

    await transport.attach_label(
        LabelAttachment(
            repository=request.repository,
            pull_request_number=request.pull_request_number,
            label_name=request.label_name,
        )
    )
    logger.info("github.label.added", label_name=request.label_name)

    return True
