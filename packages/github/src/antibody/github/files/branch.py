from antibody.github.transport.schema import FileTransport


async def read_repository_default_branch(transport: FileTransport, repository: str) -> str:
    """Read the default branch name of a repository from the GitHub API.

    Args:
        transport: The file transport.
        repository: The repository as `owner/name`.

    Returns:
        The default branch name.
    """
    return await transport.read_default_branch_name(repository)
