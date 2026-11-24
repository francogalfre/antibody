import httpx
from pydantic import SecretStr, ValidationError

from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.request import build_authorized_headers
from antibody.action.oidc.schema import HttpRequest, HttpTransport
from antibody.action.oidc.token import fetch_oidc_token
from antibody.action.steps.publish.identity.limits import INSTALLATION_PATH
from antibody.action.steps.publish.identity.schema import GitHubTokenRequest, GitHubTokenResponse


def is_web_available(environment: StepEnvironment) -> bool:
    """Tell whether an Antibody API url and a GitHub OIDC endpoint are both set."""
    return bool(environment.api_url and environment.oidc_request_url)


def build_github_token_request(environment: StepEnvironment, oidc_token: str) -> HttpRequest:
    """Build the request that asks the Antibody API for an installation token."""
    body = GitHubTokenRequest(repository=environment.repository).model_dump_json()

    return HttpRequest(
        method="POST",
        url=environment.api_url.rstrip("/") + INSTALLATION_PATH,
        headers=build_authorized_headers(oidc_token),
        body=body,
    )


def request_web_token(environment: StepEnvironment, transport: HttpTransport) -> SecretStr | None:
    """Ask the Antibody API for an installation token, using the OIDC token of this job.

    Returns:
        The token, or None when the API is unreachable, refuses or answers badly.
    """
    try:
        oidc_token = fetch_oidc_token(environment, transport)
        text = transport.send(build_github_token_request(environment, oidc_token))

        return GitHubTokenResponse.model_validate_json(text).token

    except (httpx.HTTPError, ValidationError):
        return None
