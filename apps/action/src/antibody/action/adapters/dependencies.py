from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from antibody.action.adapters.catalog import CheckoutHarnessCatalog
from antibody.action.adapters.checker import SandboxCheckRunner
from antibody.action.adapters.memory import RunMemoryStore
from antibody.action.adapters.policy import CheckoutPathPolicy
from antibody.action.adapters.reader import CheckoutRepositoryReader
from antibody.agent.tools.enums import CheckKind
from antibody.agent.tools.schema import EngineerDependencies
from antibody.contracts.case.schema import CaseFile
from antibody.trial.command.schema import CommandRunner


@dataclass(frozen=True)
class DependenciesRequest:
    case_file: CaseFile
    checkout_directory: Path
    runner: CommandRunner
    commands: Mapping[CheckKind, str]
    created_workflow_paths: frozenset[str]


def list_comment_bodies(case_file: CaseFile) -> tuple[str, ...]:
    """List the comment texts the engineer must never copy into memory."""
    if case_file.group is None:
        return ()

    return tuple(finding.body for finding in case_file.group.findings)


def build_engineer_dependencies(request: DependenciesRequest) -> EngineerDependencies:
    """Wire every engineer tool Protocol to its real adapter."""
    checkout = request.checkout_directory

    return EngineerDependencies(
        case_file=request.case_file,
        path_policy=CheckoutPathPolicy(checkout, request.created_workflow_paths),
        memory_store=RunMemoryStore(
            request.case_file.memory, list_comment_bodies(request.case_file)
        ),
        harness_catalog=CheckoutHarnessCatalog(checkout),
        repository_reader=CheckoutRepositoryReader(checkout, request.runner),
        check_runner=SandboxCheckRunner(checkout, request.runner, request.commands),
    )
