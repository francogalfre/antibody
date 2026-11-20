import structlog

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    CommitRequest,
    TreeRequest,
)
from antibody.github.transport.errors import ProtectedBranchError
from antibody.github.transport.schema import RestTransport

logger = structlog.get_logger()


def ensure_branch_is_not_base(request: CommitRequest) -> None:
    """Refuse a commit that targets the base branch.

    Args:
        request: The commit request.

    Raises:
        ProtectedBranchError: When the branch name equals the base branch.
    """
    if request.branch_name == request.base_branch:
        raise ProtectedBranchError(request.branch_name)


async def create_commit_on_head(
    transport: RestTransport, request: CommitRequest, parent_sha: str
) -> str:
    """Build a tree from the file changes and commit it on top of the parent.

    Args:
        transport: The REST transport.
        request: The repository, message and file changes.
        parent_sha: The commit the new commit builds on.

    Returns:
        The new commit sha.
    """
    base_tree_sha = await transport.read_commit_tree_sha(request.repository, parent_sha)

    tree_sha = await transport.create_tree(
        TreeRequest(repository=request.repository, base_tree_sha=base_tree_sha, files=request.files)
    )

    return await transport.create_commit(
        CommitCreation(
            repository=request.repository,
            message=request.message,
            tree_sha=tree_sha,
            parent_sha=parent_sha,
        )
    )


async def commit_files(transport: RestTransport, request: CommitRequest) -> str | None:
    """Write one commit with every file change on top of the branch head.

    The caller must validate every file path against the write allowlist
    before calling: this package sits below the harness and cannot check it.

    Args:
        transport: The REST transport.
        request: The repository, branch, base branch, message and file changes.

    Returns:
        The new commit sha, or None in dry-run mode.

    Raises:
        ProtectedBranchError: When the branch is the base branch.
    """
    ensure_branch_is_not_base(request)

    if request.is_dry_run:
        logger.info("github.commit.dry_run", file_count=len(request.files))
        return None

    parent_sha = await transport.read_branch_head_sha(request.repository, request.branch_name)

    commit_sha = await create_commit_on_head(transport, request, parent_sha)

    reference = BranchReference(
        repository=request.repository, branch_name=request.branch_name, commit_sha=commit_sha
    )

    await transport.move_branch_reference(reference)
    logger.info("github.commit.created", commit_sha=commit_sha)

    return commit_sha
