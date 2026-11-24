from antibody.action.remote.limits import STATE_JSON_INDENT_IN_SPACES
from antibody.contracts.state.schema import StateFile
from antibody.github.client.schema import GitHubClient
from antibody.github.state.schema import StateWrite


async def write_remote_state(
    client: GitHubClient, repository: str, state: StateFile, *, is_dry_run: bool
) -> None:
    """Validate the state again and commit it to the state branch.

    Args:
        client: The GitHub client holding the write token.
        repository: The repository as `owner/name`.
        state: The state to store.
        is_dry_run: When true, nothing is written.

    Raises:
        pydantic.ValidationError: When the state is not a valid state file.
        StateTooLargeError: When the state is over the size cap.
    """
    text = state.model_dump_json(indent=STATE_JSON_INDENT_IN_SPACES) + "\n"

    StateFile.model_validate_json(text)

    await client.write_state_text(
        StateWrite(repository=repository, text=text, is_dry_run=is_dry_run)
    )
