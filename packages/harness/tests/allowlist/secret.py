import pytest

from antibody.harness.allowlist.secret import is_path_secret


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        "apps/web/.env.production",
        ".ENV",
        "certs/server.pem",
        "id_rsa",
        "keys/app.key",
        "secrets/token.txt",
        "config/secret/a.txt",
        ".git/config",
        "sub/.git/HEAD",
        ".antibody/config.yml",
        ".antibody/state.json",
        ".npmrc",
    ],
)
def test_credential_and_internal_paths_are_secret(path: str) -> None:
    assert is_path_secret(path)


@pytest.mark.parametrize(
    "path", [".env.example", "AGENTS.md", "src/main.py", ".antibody/memory.md", ".github/ci.yml"]
)
def test_ordinary_paths_are_not_secret(path: str) -> None:
    assert not is_path_secret(path)
