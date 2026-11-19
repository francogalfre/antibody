from antibody.action.oidc.schema import HttpRequest


class FakeHttpTransport:
    def __init__(self, responses: list[str] | None = None) -> None:
        self.responses = list(responses or [])
        self.requests: list[HttpRequest] = []

    def send(self, request: HttpRequest) -> str:
        """Record the request and return the next scripted response."""
        self.requests.append(request)

        return self.responses.pop(0) if self.responses else "{}"
