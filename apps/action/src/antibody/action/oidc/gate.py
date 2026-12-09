from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.request import build_run_gate_request
from antibody.action.oidc.schema import HttpTransport, RunGateResponse
from antibody.action.oidc.token import fetch_oidc_token


def fetch_run_gate(
    environment: StepEnvironment, transport: HttpTransport
) -> RunGateResponse | None:
    """Ask the Antibody API whether this run should happen, when an API url is configured."""
    if not environment.api_url:
        return None

    oidc_token = fetch_oidc_token(environment, transport)
    response_text = transport.send(build_run_gate_request(environment.api_url, oidc_token))

    return RunGateResponse.model_validate_json(response_text)
