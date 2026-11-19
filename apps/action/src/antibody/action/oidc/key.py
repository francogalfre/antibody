from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.request import build_model_key_request
from antibody.action.oidc.schema import HttpTransport, ModelKeyResponse
from antibody.action.oidc.token import fetch_oidc_token


def resolve_model_key(environment: StepEnvironment, transport: HttpTransport) -> str:
    """Use the model key from the environment, or fetch it from the Antibody API with OIDC."""
    configured_key = environment.model_key.get_secret_value()

    if configured_key:
        return configured_key

    oidc_token = fetch_oidc_token(environment, transport)
    response_text = transport.send(build_model_key_request(environment.api_url, oidc_token))

    return ModelKeyResponse.model_validate_json(response_text).key.get_secret_value()
