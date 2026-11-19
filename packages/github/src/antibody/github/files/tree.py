from antibody.github.transport.schema import FileTransport


async def list_default_branch_paths(transport: FileTransport, repository: str) -> tuple[str, ...]:
    """List every file path on the default branch of a repository.

    Args:
        transport: The file transport.
        repository: The repository as `owner/name`.

    Returns:
        The repository-relative file paths.
    """
    branch_name = await transport.read_default_branch_name(repository)

    return await transport.read_tree_paths(repository, branch_name)
