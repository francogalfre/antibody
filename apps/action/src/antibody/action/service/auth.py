import hmac
from collections.abc import Mapping

from antibody.action.service.limits import BEARER_PREFIX, DIAGNOSIS_AUTH_VARIABLE


def is_request_authorized(authorization_header: str | None, environment: Mapping[str, str]) -> bool:
    """Tell whether a request carries the shared secret of the diagnosis service.

    Args:
        authorization_header: The `Authorization` header, or None when absent.
        environment: The environment holding `ANTIBODY_DIAGNOSIS_SECRET`.

    Returns:
        True only when the secret is configured and the bearer token matches it. The
        comparison takes the same time whatever the token is.
    """
    secret = environment.get(DIAGNOSIS_AUTH_VARIABLE, "")

    if not secret or authorization_header is None:
        return False

    if not authorization_header.startswith(BEARER_PREFIX):
        return False

    token = authorization_header.removeprefix(BEARER_PREFIX)

    return hmac.compare_digest(token.encode(), secret.encode())
