import structlog

from antibody.github.publish.schema import BranchReference, BranchRequest
from antibody.github.transport.schema import RestTransport

logger = structlog.get_logger()


async def create_branch(transport: RestTransport, request: BranchRequest) -> str | None:
    """Create a branch that starts at the head of the base branch.

    Args:
        transport: The REST transport.
        request: The repository, new branch name and base branch.

    Returns:
        The commit sha the branch points at, or None in dry-run mode.
    """
    if request.is_dry_run:
        logger.info("github.branch.dry_run", branch_name=request.branch_name)
        return None

    base_sha = await transport.read_branch_head_sha(request.repository, request.base_branch)

    reference = BranchReference(
        repository=request.repository, branch_name=request.branch_name, commit_sha=base_sha
    )

    await transport.create_branch_reference(reference)
    logger.info("github.branch.created", branch_name=request.branch_name)

    return base_sha
