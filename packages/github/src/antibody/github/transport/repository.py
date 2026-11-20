def split_repository(repository: str) -> tuple[str, str]:
    """Split a repository full name into owner and name.

    Args:
        repository: The repository as `owner/name`.

    Returns:
        The owner and the name.
    """
    owner, name = repository.split("/", maxsplit=1)
    return owner, name
