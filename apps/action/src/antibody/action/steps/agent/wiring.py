from antibody.action.adapters.commands import detect_check_commands
from antibody.action.adapters.runner import build_command_runner
from antibody.action.adapters.workflows import list_created_workflow_paths
from antibody.action.steps.agent.decide import CaseTools
from antibody.action.steps.agent.inputs import AgentInputs
from antibody.action.steps.schema import StepContext
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.schema import RoleAssignments


def build_case_tools(
    context: StepContext, inputs: AgentInputs, roles: RoleAssignments, budget: SequentialBudget
) -> CaseTools:
    """Build the sandbox runner and the rest of what the engineer's adapters need."""
    directory = context.checkout_directory
    commands = detect_check_commands(directory)

    return CaseTools(
        checkout_directory=directory,
        runner=build_command_runner(directory, commands, context.process_environment),
        commands=commands,
        created_workflow_paths=list_created_workflow_paths(inputs.state),
        roles=roles,
        budget=budget,
    )
