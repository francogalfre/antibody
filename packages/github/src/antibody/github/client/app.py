from pydantic import SecretStr

from antibody.github.transport.schema import AppTransport


async def issue_installation_token(transport: AppTransport, repository: str) -> SecretStr:
    """Issue an installation token limited to one repository.

    Args:
        transport: The app transport, authenticated as the GitHub App.
        repository: The repository as `owner/name`.

    Returns:
        The installation token, hidden from repr and logs.
    """
    installation_id = await transport.read_installation_id(repository)

    token = await transport.create_installation_token(installation_id, repository)

    return SecretStr(token)
