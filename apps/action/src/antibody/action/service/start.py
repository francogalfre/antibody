import os

from antibody.action.dotenv.load import load_dotenv_file
from antibody.action.service.limits import APPLICATION_PATH
from antibody.action.service.schema import ServerRunner, ServiceSettings


def start_service(settings: ServiceSettings, run_server: ServerRunner) -> None:
    """Load the .env file of a folder and start the diagnosis service.

    Variables already set in the process win over the file, so a deployed service keeps its own.

    Args:
        settings: The folder that may hold the .env file, the host and the port.
        run_server: Starts an ASGI application, in production code uvicorn.
    """
    load_dotenv_file(settings.environment_directory, os.environ)

    run_server(APPLICATION_PATH, host=settings.host, port=settings.port)
