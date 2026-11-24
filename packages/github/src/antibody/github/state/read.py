from antibody.github.state.limits import STATE_BRANCH_NAME, STATE_FILE_PATH
from antibody.github.transport.schema import FileTransport


async def read_state_text(transport: FileTransport, repository: str) -> str | None:
    """Read the state file from the state branch.

    Args:
        transport: The file transport.
        repository: The repository as `owner/name`.

    Returns:
        The file text, or None when the branch or the file does not exist yet.
    """
    return await transport.read_branch_file_text(repository, STATE_BRANCH_NAME, STATE_FILE_PATH)
