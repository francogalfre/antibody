from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, SecretStr


class HttpRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    method: Literal["GET", "POST"]
    url: str
    headers: dict[str, str]
    body: str | None = None


class HttpTransport(Protocol):
    def send(self, request: HttpRequest) -> str:
        """Send one request and return the response text, raising when the status is an error."""
        ...


class OidcTokenResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    value: SecretStr


class ModelKeyResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    key: SecretStr


class RunGateResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    should_run: bool
    reason: str
