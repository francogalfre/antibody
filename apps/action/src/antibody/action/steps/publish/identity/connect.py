from typing import TextIO

import structlog

from antibody.action.connection.connect import connect_with_token
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.mask import mask_secret
from antibody.action.steps.publish.identity.app import mint_app_token
from antibody.action.steps.publish.identity.limits import (
    FALLBACK_WARNING_EVENT,
    FALLBACK_WARNING_MESSAGE,
)
from antibody.action.steps.publish.identity.schema import AppTokenMinter
from antibody.action.steps.publish.identity.select import select_publish_token
from antibody.action.steps.schema import StepContext
from antibody.github.client.schema import GitHubClient

logger = structlog.get_logger()


async def connect_for_publish(
    context: StepContext,
    transport: HttpTransport,
    output: TextIO,
    mint_token: AppTokenMinter = mint_app_token,
) -> GitHubClient:
    """Build the client that writes, authenticated as the Antibody app when possible.

    The token is masked in the logs of GitHub Actions and never written anywhere.

    Args:
        context: The step context.
        transport: The HTTP transport for the Antibody API.
        output: The stream the runner reads workflow commands from.
        mint_token: Mints the app installation token. Tests pass a fake.

    Returns:
        A client holding the write token.
    """
    publish_token = await select_publish_token(context, transport, mint_token)
    secret = publish_token.token.get_secret_value()

    mask_secret(secret, output, context.process_environment)

    if publish_token.fallback_reason is not None:
        logger.warning(
            FALLBACK_WARNING_EVENT,
            reason=publish_token.fallback_reason,
            message=FALLBACK_WARNING_MESSAGE,
        )

    return connect_with_token(publish_token.token)
