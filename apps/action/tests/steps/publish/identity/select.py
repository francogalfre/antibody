from dataclasses import replace
from io import StringIO
from pathlib import Path

import httpx
from pydantic import SecretStr

from antibody.action.environment.load import load_step_environment
from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.schema import HttpRequest
from antibody.action.steps.publish.identity.connect import connect_for_publish
from antibody.action.steps.publish.identity.limits import (
    APP_FAILED_REASON,
    NO_APP_REASON,
    WEB_FAILED_REASON,
)
from antibody.action.steps.publish.identity.select import select_publish_token
from antibody.action.steps.schema import StepContext
from antibody.action.testing.builders import build_context
from antibody.action.testing.transport import FakeHttpTransport
from antibody.ai.memory.storage.schema import TextFileSystem

APP_CREDENTIAL = "ghs_app_installation_token"
WORKFLOW_CREDENTIAL = "ghs_workflow_token"
WEB_RESPONSE = '{"token": "ghs_web_installation_token", "expires_at": "2026-11-24T13:00:00Z"}'
BASE_ENVIRONMENT = {"GITHUB_REPOSITORY": "acme/widgets", "GITHUB_TOKEN": WORKFLOW_CREDENTIAL}
APP_ENVIRONMENT = {
    **BASE_ENVIRONMENT,
    "ANTIBODY_APP_ID": "123",
    "ANTIBODY_APP_PRIVATE_KEY_PATH": "/keys/app.pem",
}
WEB_ENVIRONMENT = {
    **BASE_ENVIRONMENT,
    "ANTIBODY_API_URL": "https://antibody.example",
    "ACTIONS_ID_TOKEN_REQUEST_URL": "https://token.example/token",
    "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "request-secret",
}


class FailingTransport:
    def send(self, request: HttpRequest) -> str:
        """Fail like a network that is down."""
        message = f"network down for {request.url}"
        raise httpx.ConnectError(message)


async def mint_working_token(
    _environment: StepEnvironment, _file_system: TextFileSystem
) -> SecretStr | None:
    """Return a fixed app token."""
    return SecretStr(APP_CREDENTIAL)


async def mint_refused_token(
    _environment: StepEnvironment, _file_system: TextFileSystem
) -> SecretStr | None:
    """Return nothing, like an app that is not installed."""
    return None


def read_all_text(directory: Path) -> str:
    return "".join(path.read_text() for path in directory.rglob("*") if path.is_file())


def build_context_with(
    tmp_path: Path, values: dict[str, str], *, is_actions: bool = False
) -> StepContext:
    context = build_context(tmp_path)
    process_environment = {"GITHUB_ACTIONS": "true"} if is_actions else {}

    return replace(
        context,
        environment=load_step_environment(values),
        process_environment=process_environment,
    )


async def test_the_app_token_wins_when_the_app_is_configured(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, APP_ENVIRONMENT)

    selected = await select_publish_token(context, FakeHttpTransport(), mint_working_token)

    assert selected.is_app_token
    assert selected.token.get_secret_value() == APP_CREDENTIAL
    assert selected.fallback_reason is None


async def test_a_refused_app_falls_back_to_the_workflow_token_with_a_reason(
    tmp_path: Path,
) -> None:
    context = build_context_with(tmp_path, APP_ENVIRONMENT)

    selected = await select_publish_token(context, FakeHttpTransport(), mint_refused_token)

    assert not selected.is_app_token
    assert selected.token.get_secret_value() == WORKFLOW_CREDENTIAL
    assert selected.fallback_reason == APP_FAILED_REASON


async def test_without_app_or_api_the_workflow_token_is_used_with_a_reason(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, BASE_ENVIRONMENT)

    selected = await select_publish_token(context, FakeHttpTransport(), mint_working_token)

    assert not selected.is_app_token
    assert selected.fallback_reason == NO_APP_REASON


async def test_the_web_endpoint_returns_the_token_for_the_repository(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, WEB_ENVIRONMENT)
    transport = FakeHttpTransport(['{"value": "oidc-token"}', WEB_RESPONSE])

    selected = await select_publish_token(context, transport, mint_working_token)

    request = transport.requests[-1]
    assert request.url == "https://antibody.example/api/keys/github"
    assert request.body == '{"repository":"acme/widgets"}'
    assert request.headers["Authorization"] == "Bearer oidc-token"
    assert selected.is_app_token
    assert selected.token.get_secret_value() == "ghs_web_installation_token"


async def test_a_failing_web_endpoint_falls_back_to_the_workflow_token(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, WEB_ENVIRONMENT)

    selected = await select_publish_token(context, FailingTransport(), mint_working_token)

    assert not selected.is_app_token
    assert selected.token.get_secret_value() == WORKFLOW_CREDENTIAL
    assert selected.fallback_reason == WEB_FAILED_REASON


async def test_an_answer_without_a_token_falls_back_to_the_workflow_token(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, WEB_ENVIRONMENT)
    transport = FakeHttpTransport(['{"value": "oidc-token"}', '{"error": "not installed"}'])

    selected = await select_publish_token(context, transport, mint_working_token)

    assert selected.fallback_reason == WEB_FAILED_REASON


async def test_the_token_is_masked_in_github_actions_and_never_written_to_disk(
    tmp_path: Path,
) -> None:
    context = build_context_with(tmp_path, APP_ENVIRONMENT, is_actions=True)
    output = StringIO()

    await connect_for_publish(context, FakeHttpTransport(), output, mint_working_token)

    assert output.getvalue() == f"::add-mask::{APP_CREDENTIAL}\n"
    assert APP_CREDENTIAL not in read_all_text(tmp_path)


async def test_the_token_is_not_printed_outside_github_actions(tmp_path: Path) -> None:
    context = build_context_with(tmp_path, APP_ENVIRONMENT)
    output = StringIO()

    await connect_for_publish(context, FakeHttpTransport(), output, mint_working_token)

    assert output.getvalue() == ""
