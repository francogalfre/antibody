from pydantic import SecretStr
from starlette.testclient import TestClient

from antibody.action.service.app import create_app
from antibody.action.service.limits import DIAGNOSIS_AUTH_VARIABLE
from antibody.action.testing.client import FakeGitHubClient
from antibody.action.testing.embedder import ConstantEmbedder
from antibody.github.client.schema import GitHubClient

CALLER_PROOF = "diagnosis-secret"
ENVIRONMENT = {DIAGNOSIS_AUTH_VARIABLE: CALLER_PROOF}
AUTHORIZED = {"Authorization": f"Bearer {CALLER_PROOF}"}
VALID_BODY = {"repository": "acme/widgets", "installationToken": "token-1"}


class RecordingConnector:
    def __init__(self) -> None:
        self.tokens: list[str] = []

    def __call__(self, token: SecretStr) -> GitHubClient:
        """Record the token and return a fake client."""
        self.tokens.append(token.get_secret_value())

        return FakeGitHubClient()


def build_client(
    connector: RecordingConnector | None = None, environment: dict[str, str] | None = None
) -> TestClient:
    app = create_app(
        ConstantEmbedder(),
        connector or RecordingConnector(),
        ENVIRONMENT if environment is None else environment,
    )

    return TestClient(app)


def test_diagnosis_returns_the_audit_as_json_using_the_given_token() -> None:
    connector = RecordingConnector()

    response = build_client(connector).post("/diagnosis", json=VALID_BODY, headers=AUTHORIZED)

    body = response.json()
    assert response.status_code == 200
    assert body["audit"]["repository"] == "acme/widgets"
    assert body["top_problems"] == []
    assert connector.tokens == ["token-1"]


def test_a_request_without_the_secret_is_refused_and_never_connects() -> None:
    connector = RecordingConnector()

    response = build_client(connector).post("/diagnosis", json=VALID_BODY)

    assert response.status_code == 401
    assert connector.tokens == []


def test_a_wrong_secret_is_refused() -> None:
    headers = {"Authorization": "Bearer wrong-secret"}

    response = build_client().post("/diagnosis", json=VALID_BODY, headers=headers)

    assert response.status_code == 401


def test_a_secret_of_another_length_is_refused() -> None:
    headers = {"Authorization": f"Bearer {CALLER_PROOF}-and-more"}

    response = build_client().post("/diagnosis", json=VALID_BODY, headers=headers)

    assert response.status_code == 401


def test_a_header_without_the_bearer_scheme_is_refused() -> None:
    headers = {"Authorization": CALLER_PROOF}

    response = build_client().post("/diagnosis", json=VALID_BODY, headers=headers)

    assert response.status_code == 401


def test_an_unconfigured_secret_refuses_every_request() -> None:
    for headers in (AUTHORIZED, {"Authorization": "Bearer "}):
        response = build_client(environment={}).post("/diagnosis", json=VALID_BODY, headers=headers)

        assert response.status_code == 401


def test_invalid_repository_is_rejected() -> None:
    body = {"repository": "not a repository", "installationToken": "token"}

    response = build_client().post("/diagnosis", json=body, headers=AUTHORIZED)

    assert response.status_code == 422


def test_missing_token_is_rejected() -> None:
    response = build_client().post(
        "/diagnosis", json={"repository": "acme/widgets"}, headers=AUTHORIZED
    )

    assert response.status_code == 422
