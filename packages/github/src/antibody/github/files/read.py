from antibody.github.transport.schema import FileTransport


async def read_repository_file(transport: FileTransport, repository: str, path: str) -> str | None:
    """Read a text file from the default branch of a repository.

    Args:
        transport: The file transport.
        repository: The repository as `owner/name`.
        path: The repository-relative path.

    Returns:
        The file text, or None when the path is not a file.
    """
    return await transport.read_file_text(repository, path)
