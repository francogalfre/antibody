from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from antibody.contracts.base.patterns import REPOSITORY_PATTERN


class DiagnosisRequest(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    repository: str = Field(pattern=REPOSITORY_PATTERN)
    installation_token: SecretStr = Field(alias="installationToken", min_length=1)


class ServiceSettings(BaseModel):
    model_config = ConfigDict(frozen=True)

    environment_directory: Path
    host: str
    port: int = Field(ge=1, le=65535)


class ServerRunner(Protocol):
    def __call__(self, application: str, /, *, host: str, port: int) -> None:
        """Start an ASGI application given by its import path."""
        ...
