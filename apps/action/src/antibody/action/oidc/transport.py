import httpx

from antibody.action.oidc.limits import REQUEST_TIMEOUT_IN_SECONDS
from antibody.action.oidc.schema import HttpRequest


class HttpxTransport:
    def send(self, request: HttpRequest) -> str:
        """Send one request with httpx and return the response text.

        Args:
            request: Method, url, headers and optional body.

        Returns:
            The response text.

        Raises:
            HTTPStatusError: When the response status is an error.
        """
        response = httpx.request(
            request.method,
            request.url,
            headers=request.headers,
            content=request.body,
            timeout=REQUEST_TIMEOUT_IN_SECONDS,
        )
        response.raise_for_status()

        return response.text
