from collections.abc import Awaitable, Callable

from pydantic import BaseModel, ConfigDict, SecretStr

from antibody.action.environment.schema import StepEnvironment
from antibody.ai.memory.storage.schema import TextFileSystem

type AppTokenMinter = Callable[[StepEnvironment, TextFileSystem], Awaitable[SecretStr | None]]


class GitHubTokenRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    repository: str


class GitHubTokenResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    token: SecretStr
    expires_at: str


class PublishToken(BaseModel):
    model_config = ConfigDict(frozen=True)

    token: SecretStr
    is_app_token: bool
    fallback_reason: str | None = None
