from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from antibody.action.adapters.dependencies import DependenciesRequest, build_engineer_dependencies
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.loop.run import handle_case_file
from antibody.agent.loop.schema import CaseRunInput
from antibody.agent.outcome.schema import CaseOutcome
from antibody.agent.preset.schema import RoleAssignments
from antibody.agent.tools.enums import CheckKind
from antibody.contracts.case.schema import CaseFile
from antibody.trial.command.schema import CommandRunner


@dataclass(frozen=True)
class CaseTools:
    checkout_directory: Path
    runner: CommandRunner
    commands: Mapping[CheckKind, str]
    created_workflow_paths: frozenset[str]
    roles: RoleAssignments
    budget: SequentialBudget


async def decide_case_file(case_file: CaseFile, tools: CaseTools) -> CaseOutcome:
    """Run the engineer and the critic on one case file."""
    dependencies = build_engineer_dependencies(
        DependenciesRequest(
            case_file=case_file,
            checkout_directory=tools.checkout_directory,
            runner=tools.runner,
            commands=tools.commands,
            created_workflow_paths=tools.created_workflow_paths,
        )
    )

    return await handle_case_file(
        CaseRunInput(dependencies=dependencies, roles=tools.roles, budget=tools.budget)
    )


async def decide_case_files(
    case_files: tuple[CaseFile, ...], tools: CaseTools
) -> tuple[CaseOutcome, ...]:
    """Run the case files one after the other, so they share one budget."""
    return tuple([await decide_case_file(case_file, tools) for case_file in case_files])
