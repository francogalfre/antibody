import os
from pathlib import Path

from antibody.action.service.schema import ServiceSettings
from antibody.action.service.start import start_service

VARIABLE_NAME = "ANTIBODY_START_TEST_VARIABLE"


class RecordingServerRunner:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, int]] = []

    def __call__(self, application: str, /, *, host: str, port: int) -> None:
        """Record the start request."""
        self.calls.append((application, host, port))


def test_the_service_reads_the_env_file_and_starts_on_the_given_port(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text(f"{VARIABLE_NAME}=from-the-file\n", encoding="utf-8")
    runner = RecordingServerRunner()
    settings = ServiceSettings(environment_directory=tmp_path, host="127.0.0.1", port=8123)

    start_service(settings, runner)

    assert os.environ[VARIABLE_NAME] == "from-the-file"
    assert runner.calls == [("antibody.action.service.main:app", "127.0.0.1", 8123)]
    del os.environ[VARIABLE_NAME]
