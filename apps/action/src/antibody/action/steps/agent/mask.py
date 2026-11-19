from typing import TextIO

MASK_COMMAND_PREFIX = "::add-mask::"


def mask_secret(secret: str, output: TextIO) -> None:
    """Tell GitHub Actions to mask a secret in every later log line.

    Args:
        secret: A secret fetched at run time, such as the model key from OIDC.
        output: The stream the runner reads workflow commands from. The secret is never logged.
    """
    output.write(f"{MASK_COMMAND_PREFIX}{secret}\n")
    output.flush()
