from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.request import build_token_request
from antibody.action.oidc.schema import HttpTransport, OidcTokenResponse


def fetch_oidc_token(environment: StepEnvironment, transport: HttpTransport) -> str:
    """Ask GitHub for the OIDC token of this job."""
    response_text = transport.send(build_token_request(environment))

    return OidcTokenResponse.model_validate_json(response_text).value.get_secret_value()
