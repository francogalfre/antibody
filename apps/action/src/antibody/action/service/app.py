from collections.abc import Callable
from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from antibody.action.diagnosis.run import diagnose_repository
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.schema import Embedder

INVALID_REQUEST_STATUS = 422


class DiagnosisRequest(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    repository: str = Field(pattern=REPOSITORY_PATTERN)
    installation_token: SecretStr = Field(alias="installationToken", min_length=1)


def create_app(embedder: Embedder, connect: Callable[[SecretStr], GitHubClient]) -> Starlette:
    """Build the ASGI app with the one route the web app calls."""

    async def diagnose(request: Request) -> Response:
        try:
            payload = DiagnosisRequest.model_validate_json(await request.body())

        except ValidationError as error:
            return JSONResponse(
                {"error": error.errors(include_input=False, include_url=False)},
                INVALID_REQUEST_STATUS,
            )

        client = connect(payload.installation_token)
        diagnosis = await diagnose_repository(
            client, payload.repository, datetime.now(UTC), embedder
        )

        return JSONResponse(diagnosis.model_dump(mode="json"))

    return Starlette(routes=[Route("/diagnosis", diagnose, methods=["POST"])])
