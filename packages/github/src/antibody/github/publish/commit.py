import structlog

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    CommitRequest,
    TreeRequest,
)
from antibody.github.transport.schema import RestTransport

logger = structlog.get_logger()


async def commit_files(transport: RestTransport, request: CommitRequest) -> str | None:
    """Write one commit with every file change on top of the branch head.

    Args:
        transport: The REST transport.
        request: The repository, branch, message and file changes.

    Returns:
        The new commit sha, or None in dry-run mode.
    """
    if request.is_dry_run:
        logger.info("github.commit.dry_run", file_count=len(request.files))
        return None
    parent_sha = await transport.read_branch_head_sha(request.repository, request.branch_name)
    base_tree_sha = await transport.read_commit_tree_sha(request.repository, parent_sha)
    tree_sha = await transport.create_tree(
        TreeRequest(repository=request.repository, base_tree_sha=base_tree_sha, files=request.files)
    )
    commit_sha = await transport.create_commit(
        CommitCreation(
            repository=request.repository,
            message=request.message,
            tree_sha=tree_sha,
            parent_sha=parent_sha,
        )
    )
    await transport.move_branch_reference(
        BranchReference(
            repository=request.repository, branch_name=request.branch_name, commit_sha=commit_sha
        )
    )
    logger.info("github.commit.created", commit_sha=commit_sha)
    return commit_sha
