from antibody.contracts.state.schema import StateFile
from antibody.github.client.schema import GitHubClient


async def read_remote_state(client: GitHubClient, repository: str) -> StateFile:
    """Read the state from the state branch, or a fresh state when the branch does not exist.

    Args:
        client: The GitHub client.
        repository: The repository as `owner/name`.

    Returns:
        The stored state, or an empty one.

    Raises:
        pydantic.ValidationError: When the stored file is not a valid state file.
    """
    text = await client.read_state_text(repository)

    if text is None:
        return StateFile()

    return StateFile.model_validate_json(text)
