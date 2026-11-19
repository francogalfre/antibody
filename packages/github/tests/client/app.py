import pytest
from pydantic import ValidationError

from antibody.github.client.app import issue_installation_token
from antibody.github.client.authenticate import load_app_settings
from antibody.github.testing.fake import FakeAppTransport

PRIVATE_KEY = "-----BEGIN KEY-----secret-----END KEY-----"


def test_app_credentials_are_read_without_exposing_the_key() -> None:
    settings = load_app_settings({"GITHUB_APP_ID": "123", "GITHUB_APP_PRIVATE_KEY": PRIVATE_KEY})

    assert settings.github_app_id == "123"
    assert settings.github_app_private_key.get_secret_value() == PRIVATE_KEY
    assert "secret" not in repr(settings)
    assert "secret" not in str(settings)


def test_missing_private_key_is_rejected() -> None:
    with pytest.raises(ValidationError):
        load_app_settings({"GITHUB_APP_ID": "123"})


async def test_installation_token_is_scoped_to_the_repository_and_hidden() -> None:
    transport = FakeAppTransport()

    token = await issue_installation_token(transport, "acme/widgets")

    assert token.get_secret_value() == "installation-token"
    assert "installation-token" not in repr(token)
    assert transport.operations == [
        "read_installation_id:acme/widgets",
        "create_installation_token:42:acme/widgets",
    ]
