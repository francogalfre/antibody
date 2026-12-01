from pydantic import SecretStr

from antibody.action.environment.schema import StepEnvironment
from antibody.action.steps.publish.identity.key import read_private_key
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.github.client.authenticate import request_installation_token
from antibody.github.client.schema import GitHubAppSettings
from antibody.github.transport.errors import GitHubRequestError, TransientGitHubError


def is_app_configured(environment: StepEnvironment) -> bool:
    """Tell whether the GitHub App id and the private key path are both set."""
    return bool(environment.app_id and environment.app_private_key_path)


async def mint_app_token(
    environment: StepEnvironment, file_system: TextFileSystem
) -> SecretStr | None:
    """Mint an installation token for the repository from the app id and the key file.

    Returns:
        The token, or None when GitHub refuses (for example the app is not installed).
    """
    settings = GitHubAppSettings(
        github_app_id=environment.app_id,
        github_app_private_key=read_private_key(file_system, environment.app_private_key_path),
    )

    try:
        return await request_installation_token(settings, environment.repository)

    except (GitHubRequestError, TransientGitHubError):
        return None
