from pydantic import SecretStr
from starlette.testclient import TestClient

from antibody.action.service.app import create_app
from antibody.action.testing.client import FakeGitHubClient
from antibody.action.testing.embedder import ConstantEmbedder
from antibody.github.client.schema import GitHubClient


class RecordingConnector:
    def __init__(self) -> None:
        self.tokens: list[str] = []

    def __call__(self, token: SecretStr) -> GitHubClient:
        """Record the token and return a fake client."""
        self.tokens.append(token.get_secret_value())

        return FakeGitHubClient()


def test_diagnosis_returns_the_audit_as_json_using_the_given_token() -> None:
    connector = RecordingConnector()
    client = TestClient(create_app(ConstantEmbedder(), connector))

    response = client.post(
        "/diagnosis", json={"repository": "acme/widgets", "installationToken": "token-1"}
    )

    body = response.json()
    assert response.status_code == 200
    assert body["audit"]["repository"] == "acme/widgets"
    assert body["top_problems"] == []
    assert connector.tokens == ["token-1"]


def test_invalid_repository_is_rejected() -> None:
    client = TestClient(create_app(ConstantEmbedder(), RecordingConnector()))

    response = client.post(
        "/diagnosis", json={"repository": "not a repository", "installationToken": "token"}
    )

    assert response.status_code == 422


def test_missing_token_is_rejected() -> None:
    client = TestClient(create_app(ConstantEmbedder(), RecordingConnector()))

    response = client.post("/diagnosis", json={"repository": "acme/widgets"})

    assert response.status_code == 422
