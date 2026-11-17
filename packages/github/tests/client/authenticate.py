import pytest
from pydantic import ValidationError

from antibody.github.client.authenticate import authenticate, load_settings


def test_token_is_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "token-value")

    settings = load_settings()

    assert settings.github_token.get_secret_value() == "token-value"
    assert "token-value" not in repr(settings)


def test_missing_token_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    with pytest.raises(ValidationError):
        load_settings()


def test_authenticate_builds_a_client(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "token-value")

    client = authenticate(load_settings())

    assert hasattr(client, "collect_review_threads")
