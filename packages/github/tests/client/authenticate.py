import pytest
from pydantic import ValidationError

from antibody.github.client.authenticate import authenticate, load_settings


def test_token_is_read_from_the_environment() -> None:
    settings = load_settings({"GITHUB_TOKEN": "token-value"})

    assert settings.github_token.get_secret_value() == "token-value"
    assert "token-value" not in repr(settings)


def test_missing_token_is_rejected() -> None:
    with pytest.raises(ValidationError):
        load_settings({})


def test_authenticate_builds_a_client() -> None:
    client = authenticate(load_settings({"GITHUB_TOKEN": "token-value"}))

    assert hasattr(client, "collect_review_threads")
