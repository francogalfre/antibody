import json
from dataclasses import replace
from pathlib import Path

from antibody.action.environment.load import load_step_environment
from antibody.action.steps.agent.gate import should_run_agent_step
from antibody.action.steps.schema import StepContext
from antibody.action.testing.builders import REPOSITORY, build_context
from antibody.action.testing.transport import FakeHttpTransport

OIDC_ENVIRONMENT = {
    "GITHUB_REPOSITORY": REPOSITORY,
    "ACTIONS_ID_TOKEN_REQUEST_URL": "https://token.example/token",
    "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "request-secret",
    "ANTIBODY_API_URL": "https://antibody.example",
}


def build_gate_context(tmp_path: Path, extra: dict[str, str]) -> StepContext:
    environment = load_step_environment({**OIDC_ENVIRONMENT, **extra})

    return replace(build_context(tmp_path), environment=environment)


def build_gate_transport(*, should_run: bool, reason: str) -> FakeHttpTransport:
    answer = json.dumps({"should_run": should_run, "reason": reason})

    return FakeHttpTransport([json.dumps({"value": "oidc-token"}), answer])


def test_an_inactive_repository_stops_the_step_and_writes_the_output(tmp_path: Path) -> None:
    output_file = tmp_path / "output"
    context = build_gate_context(tmp_path, {"GITHUB_OUTPUT": str(output_file)})
    transport = build_gate_transport(should_run=False, reason="inactive")

    assert should_run_agent_step(context, transport) is False
    assert output_file.read_text() == "should_run=false\n"
    assert transport.requests[1].url == "https://antibody.example/api/gate"


def test_an_active_repository_lets_the_step_run(tmp_path: Path) -> None:
    output_file = tmp_path / "output"
    context = build_gate_context(tmp_path, {"GITHUB_OUTPUT": str(output_file)})
    transport = build_gate_transport(should_run=True, reason="active")

    assert should_run_agent_step(context, transport) is True
    assert output_file.read_text() == "should_run=true\n"


def test_without_an_api_url_the_step_runs_and_no_request_is_sent(tmp_path: Path) -> None:
    context = build_context(tmp_path)
    transport = FakeHttpTransport()

    assert should_run_agent_step(context, transport) is True
    assert transport.requests == []
