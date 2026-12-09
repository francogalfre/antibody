from antibody.action.adapters.dependencies import build_engineer_dependencies
from antibody.action.adapters.schema import DependenciesRequest
from antibody.action.steps.agent.schema import CaseTools
from antibody.ai.shared.clock.create import create_run_deadline
from antibody.ai.shared.clock.monotonic import MonotonicClock
from antibody.ai.shared.loop.run import handle_case_file
from antibody.ai.shared.loop.schema import CaseOutcome, CaseRunInput
from antibody.contracts.case.schema import CaseFile


async def decide_case_file(case_file: CaseFile, tools: CaseTools) -> CaseOutcome:
    """Run the engineer and the reviewer on one case file, within its own time limit."""
    dependencies = build_engineer_dependencies(
        DependenciesRequest(
            case_file=case_file,
            checkout_directory=tools.checkout_directory,
            runner=tools.runner,
            created_workflow_paths=tools.created_workflow_paths,
            dependency_names=tools.dependency_names,
            documentation_client=tools.documentation_client,
            registry_client=tools.registry_client,
            research_usage=tools.research_usage,
        )
    )
    deadline = create_run_deadline(MonotonicClock(), tools.maximum_run_minutes)

    return await handle_case_file(
        CaseRunInput(
            dependencies=dependencies,
            roles=tools.roles,
            budget=tools.budget,
            deadline=deadline,
        )
    )


async def decide_case_files(
    case_files: tuple[CaseFile, ...], tools: CaseTools
) -> tuple[CaseOutcome, ...]:
    """Run the case files one after the other, sharing one budget and one time limit each."""
    return tuple([await decide_case_file(case_file, tools) for case_file in case_files])
