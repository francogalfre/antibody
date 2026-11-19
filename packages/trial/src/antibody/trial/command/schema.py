from pathlib import Path
from typing import Protocol

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.trial.command.defaults import DEFAULT_COMMAND_TIMEOUT_IN_SECONDS


class CommandRequest(ContractModel):
    arguments: tuple[str, ...]
    working_directory: Path
    environment: dict[str, str] = Field(default_factory=dict)
    timeout_in_seconds: int = Field(default=DEFAULT_COMMAND_TIMEOUT_IN_SECONDS, ge=1)


class CommandOutcome(ContractModel):
    exit_code: int
    standard_output: str
    standard_error: str
    is_timed_out: bool
    has_failed_to_start: bool = False


class CommandRunner(Protocol):
    def run_command(self, request: CommandRequest) -> CommandOutcome:
        """Run one command and return how it ended."""
        ...
