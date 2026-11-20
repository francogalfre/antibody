from collections.abc import Callable, Mapping
from datetime import UTC, datetime

from pydantic import SecretStr, ValidationError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from antibody.action.diagnosis.run import diagnose_repository
from antibody.action.service.auth import is_request_authorized
from antibody.action.service.limits import (
    INVALID_REQUEST_STATUS,
    UNAUTHORIZED_BODY,
    UNAUTHORIZED_STATUS,
)
from antibody.action.service.schema import DiagnosisRequest
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.schema import Embedder


def create_app(
    embedder: Embedder,
    connect: Callable[[SecretStr], GitHubClient],
    environment: Mapping[str, str],
) -> Starlette:
    """Build the ASGI app with the one route the web app calls.

    Args:
        embedder: Embeds finding text for grouping.
        connect: Builds a GitHub client from an installation token.
        environment: The environment holding `ANTIBODY_DIAGNOSIS_SECRET`.

    Returns:
        The app. Every request without the shared bearer secret is refused with 401.
    """

    async def diagnose(request: Request) -> Response:
        """Diagnose one repository for an authorized caller."""
        if not is_request_authorized(request.headers.get("authorization"), environment):
            return JSONResponse(UNAUTHORIZED_BODY, UNAUTHORIZED_STATUS)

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
