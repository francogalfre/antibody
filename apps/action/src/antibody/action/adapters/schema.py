from dataclasses import dataclass
from pathlib import Path

from antibody.contracts.case.schema import CaseFile
from antibody.trial.command.schema import CommandRunner


@dataclass(frozen=True)
class DependenciesRequest:
    case_file: CaseFile
    checkout_directory: Path
    runner: CommandRunner
    created_workflow_paths: frozenset[str]
