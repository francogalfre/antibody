import structlog

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    FileChange,
    TreeRequest,
)
from antibody.github.state.errors import StateTooLargeError
from antibody.github.state.limits import (
    MAXIMUM_STATE_BYTES,
    STATE_BRANCH_NAME,
    STATE_COMMIT_MESSAGE,
    STATE_FILE_PATH,
    STATE_TOO_LARGE_MESSAGE,
)
from antibody.github.state.schema import StateWrite
from antibody.github.transport.schema import RestTransport

logger = structlog.get_logger()


def ensure_state_fits(text: str) -> None:
    """Refuse a state file larger than the cap.

    Args:
        text: The state file text.

    Raises:
        StateTooLargeError: When the encoded text is over the cap.
    """
    if len(text.encode("utf-8")) > MAXIMUM_STATE_BYTES:
        raise StateTooLargeError(STATE_TOO_LARGE_MESSAGE)


async def commit_state(transport: RestTransport, request: StateWrite, head_sha: str | None) -> str:
    """Commit the state file on top of the branch head, or as a root commit without one."""
    base_tree_sha = (
        None
        if head_sha is None
        else await transport.read_commit_tree_sha(request.repository, head_sha)
    )

    tree_sha = await transport.create_tree(
        TreeRequest(
            repository=request.repository,
            base_tree_sha=base_tree_sha,
            files=(FileChange(path=STATE_FILE_PATH, content=request.text),),
        )
    )

    return await transport.create_commit(
        CommitCreation(
            repository=request.repository,
            message=STATE_COMMIT_MESSAGE,
            tree_sha=tree_sha,
            parent_sha=head_sha,
        )
    )


async def write_state_text(transport: RestTransport, request: StateWrite) -> str | None:
    """Commit the state file to the state branch, creating the orphan branch on first use.

    The branch name and the file path are fixed here, so a caller cannot write anywhere else.

    Args:
        transport: The REST transport.
        request: The repository and the state file text.

    Returns:
        The new commit sha, or None in dry-run mode.

    Raises:
        StateTooLargeError: When the text is over the size cap.
    """
    ensure_state_fits(request.text)

    if request.is_dry_run:
        logger.info("github.state.dry_run")
        return None

    head_sha = await transport.find_branch_head_sha(request.repository, STATE_BRANCH_NAME)

    commit_sha = await commit_state(transport, request, head_sha)

    reference = BranchReference(
        repository=request.repository, branch_name=STATE_BRANCH_NAME, commit_sha=commit_sha
    )

    if head_sha is None:
        await transport.create_branch_reference(reference)
    else:
        await transport.move_branch_reference(reference)

    logger.info("github.state.committed", commit_sha=commit_sha)

    return commit_sha
