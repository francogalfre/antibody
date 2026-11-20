from pathlib import Path
from typing import Annotated

import typer
import uvicorn

from antibody.action.service.limits import DEFAULT_HOST, DEFAULT_PORT
from antibody.action.service.schema import ServiceSettings
from antibody.action.service.start import start_service


def serve(
    environment_directory: Annotated[
        Path, typer.Option(help="Folder with the .env file the service reads.")
    ] = Path(),
    host: Annotated[str, typer.Option(help="Interface to listen on.")] = DEFAULT_HOST,
    port: Annotated[int, typer.Option(help="Port to listen on.")] = DEFAULT_PORT,
) -> None:
    """Start the diagnosis service the web app calls, reading a .env file for its secret."""
    settings = ServiceSettings(environment_directory=environment_directory, host=host, port=port)

    start_service(settings, uvicorn.run)
