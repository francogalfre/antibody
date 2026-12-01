from antibody.action.adapters.runner import build_command_runner
from antibody.action.adapters.workflows import list_created_workflow_paths
from antibody.action.manifests.collect import collect_dependency_names
from antibody.action.steps.agent.schema import AgentInputs, AgentServices, CaseTools
from antibody.action.steps.schema import StepContext
from antibody.ai.engineer.research.schema import ResearchUsage
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.clock.schema import RunDeadline


def build_case_tools(
    context: StepContext,
    inputs: AgentInputs,
    services: AgentServices,
    budget: SequentialBudget,
    deadline: RunDeadline,
) -> CaseTools:
    """Build the sandbox runner and the rest of what the engineer's adapters need."""
    directory = context.checkout_directory
    return CaseTools(
        checkout_directory=directory,
        runner=build_command_runner(directory, {}, context.process_environment),
        created_workflow_paths=list_created_workflow_paths(inputs.state),
        roles=services.roles,
        budget=budget,
        deadline=deadline,
        dependency_names=collect_dependency_names(directory),
        documentation_client=services.documentation_client,
        registry_client=services.registry_client,
        research_usage=ResearchUsage(),
    )
