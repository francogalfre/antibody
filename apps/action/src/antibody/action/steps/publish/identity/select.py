from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.publish.identity.app import is_app_configured, mint_app_token
from antibody.action.steps.publish.identity.limits import (
    APP_FAILED_REASON,
    NO_APP_REASON,
    WEB_FAILED_REASON,
)
from antibody.action.steps.publish.identity.schema import AppTokenMinter, PublishToken
from antibody.action.steps.publish.identity.web import is_web_available, request_web_token
from antibody.action.steps.schema import StepContext


async def select_publish_token(
    context: StepContext, transport: HttpTransport, mint_token: AppTokenMinter = mint_app_token
) -> PublishToken:
    """Pick the token that writes: the app token when possible, else GITHUB_TOKEN.

    The order is the local app credentials, then the Antibody API through OIDC, then the
    workflow token. A fallback carries the reason, so the caller can warn.
    """
    environment = context.environment

    if is_app_configured(environment):
        app_token = await mint_token(environment, context.file_system)

        if app_token is not None:
            return PublishToken(token=app_token, is_app_token=True)

        return PublishToken(
            token=environment.github_token, is_app_token=False, fallback_reason=APP_FAILED_REASON
        )

    if is_web_available(environment):
        web_token = request_web_token(environment, transport)

        if web_token is not None:
            return PublishToken(token=web_token, is_app_token=True)

        return PublishToken(
            token=environment.github_token, is_app_token=False, fallback_reason=WEB_FAILED_REASON
        )

    return PublishToken(
        token=environment.github_token, is_app_token=False, fallback_reason=NO_APP_REASON
    )
