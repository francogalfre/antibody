from antibody.action.adapters.runner import build_command_runner
from antibody.action.adapters.workflows import list_created_workflow_paths
from antibody.action.steps.agent.schema import AgentInputs, CaseTools
from antibody.action.steps.schema import StepContext
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.schema import RoleAssignments


def build_case_tools(
    context: StepContext, inputs: AgentInputs, roles: RoleAssignments, budget: SequentialBudget
) -> CaseTools:
    """Build the sandbox runner and the rest of what the engineer's adapters need."""
    directory = context.checkout_directory
    return CaseTools(
        checkout_directory=directory,
        runner=build_command_runner(directory, {}, context.process_environment),
        created_workflow_paths=list_created_workflow_paths(inputs.state),
        roles=roles,
        budget=budget,
    )
