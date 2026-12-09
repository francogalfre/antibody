import json

from antibody.action.environment.load import load_step_environment
from antibody.action.oidc.key import resolve_model_key
from antibody.action.oidc.request import (
    build_model_key_request,
    build_report_request,
    build_run_gate_request,
    build_token_request,
)
from antibody.action.testing.transport import FakeHttpTransport

OIDC_ENVIRONMENT = {
    "ACTIONS_ID_TOKEN_REQUEST_URL": "https://token.example/token?api-version=2.0",
    "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "request-secret",
    "ANTIBODY_API_URL": "https://antibody.example/",
}


def test_token_request_adds_the_antibody_audience_and_keeps_the_query() -> None:
    request = build_token_request(load_step_environment(OIDC_ENVIRONMENT))

    assert request.method == "GET"
    assert request.url == "https://token.example/token?api-version=2.0&audience=antibody"
    assert request.headers == {"Authorization": "Bearer request-secret"}


def test_model_key_request_posts_to_the_api_with_the_oidc_token() -> None:
    request = build_model_key_request("https://antibody.example/", "oidc-token")

    assert request.method == "POST"
    assert request.url == "https://antibody.example/api/keys/model"
    assert request.headers["Authorization"] == "Bearer oidc-token"


def test_report_request_posts_the_report_json() -> None:
    request = build_report_request("https://antibody.example", "oidc-token", '{"a": 1}')

    assert request.url == "https://antibody.example/api/runs"
    assert request.body == '{"a": 1}'


def test_run_gate_request_posts_to_the_gate_path() -> None:
    request = build_run_gate_request("https://antibody.example/", "oidc-token")

    assert request.method == "POST"
    assert request.url == "https://antibody.example/api/gate"
    assert request.headers["Authorization"] == "Bearer oidc-token"


def test_configured_key_is_used_without_any_request() -> None:
    environment = load_step_environment({**OIDC_ENVIRONMENT, "ANTIBODY_MODEL_KEY": "sk-local"})
    transport = FakeHttpTransport()

    assert resolve_model_key(environment, transport) == "sk-local"
    assert transport.requests == []


def test_empty_key_is_fetched_from_the_api_with_the_oidc_token() -> None:
    transport = FakeHttpTransport(
        [json.dumps({"value": "oidc-token"}), json.dumps({"key": "sk-api"})]
    )

    key = resolve_model_key(load_step_environment(OIDC_ENVIRONMENT), transport)

    assert key == "sk-api"
    assert [request.method for request in transport.requests] == ["GET", "POST"]
    assert transport.requests[1].headers["Authorization"] == "Bearer oidc-token"
