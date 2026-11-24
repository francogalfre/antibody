import pytest
from pydantic import ValidationError

from antibody.action.remote.read import read_remote_state
from antibody.action.remote.write import write_remote_state
from antibody.action.testing.client import FakeGitHubClient
from antibody.contracts.state.schema import StateFile

REPOSITORY = "acme/widgets"


async def test_a_missing_state_branch_means_a_fresh_state() -> None:
    state = await read_remote_state(FakeGitHubClient(), REPOSITORY)

    assert state == StateFile()


async def test_a_stored_state_is_read_back() -> None:
    client = FakeGitHubClient()
    client.state_text = StateFile(cursor="2026-11-24T00:00:00+00:00").model_dump_json()

    state = await read_remote_state(client, REPOSITORY)

    assert state.cursor == "2026-11-24T00:00:00+00:00"


async def test_a_stored_file_that_is_not_a_state_is_refused() -> None:
    client = FakeGitHubClient()
    client.state_text = '{"version": 2}'

    with pytest.raises(ValidationError):
        await read_remote_state(client, REPOSITORY)


async def test_a_written_state_is_valid_json_for_the_contract() -> None:
    client = FakeGitHubClient()

    await write_remote_state(client, REPOSITORY, StateFile(cursor="c"), is_dry_run=False)

    assert StateFile.model_validate_json(client.state_writes[0].text).cursor == "c"


async def test_a_state_that_breaks_the_contract_is_never_written() -> None:
    client = FakeGitHubClient()
    broken = StateFile().model_copy(update={"version": 2})

    with pytest.raises(ValidationError):
        await write_remote_state(client, REPOSITORY, broken, is_dry_run=False)

    assert client.state_writes == []


async def test_a_dry_run_writes_nothing() -> None:
    client = FakeGitHubClient()

    await write_remote_state(client, REPOSITORY, StateFile(), is_dry_run=True)

    assert client.state_writes == []
