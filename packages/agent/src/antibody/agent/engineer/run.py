from pydantic_ai import Agent, ToolOutput
from pydantic_ai.capabilities import Caching

from antibody.agent.budget.call import run_with_budget
from antibody.agent.budget.schema import BudgetedCall
from antibody.agent.engineer.schema import EngineerRequest, Proposal
from antibody.agent.outcome.schema import NoChangeNeeded
from antibody.agent.preset.enums import AgentRole
from antibody.agent.preset.schema import ModelAssignment
from antibody.agent.prompt.load import load_role_prompt
from antibody.agent.skills.load import load_skill_capabilities
from antibody.agent.tools.check import run_check
from antibody.agent.tools.harness import list_harness, write_harness_file
from antibody.agent.tools.memory import read_memory, update_memory
from antibody.agent.tools.repository import read_file, read_history, search_code
from antibody.agent.tools.schema import EngineerDependencies
from antibody.agent.tools.submit import decline_changes, submit_changes
from antibody.contracts.patch.schema import Patch

ENGINEER_TOOLS = [
    read_memory,
    update_memory,
    list_harness,
    read_file,
    search_code,
    read_history,
    write_harness_file,
    run_check,
]
ENGINEER_OUTPUTS = [
    ToolOutput(submit_changes, name="submit_changes"),
    ToolOutput(decline_changes, name="decline_changes"),
]


def build_engineer(
    engineer: ModelAssignment,
) -> Agent[EngineerDependencies, Patch | NoChangeNeeded]:
    """Create the engineer with its typed tools, its playbooks and prompt caching.

    Args:
        engineer: The model assignment of the engineer.

    Returns:
        An agent that ends by submitting a patch or declining to change anything.
    """
    return Agent(
        engineer.model,
        deps_type=EngineerDependencies,
        output_type=ENGINEER_OUTPUTS,
        instructions=load_role_prompt(AgentRole.ENGINEER),
        tools=ENGINEER_TOOLS,
        capabilities=[Caching(), *load_skill_capabilities()],
        model_settings=engineer.model_settings,
        name="antibody_engineer",
    )


async def run_engineer(request: EngineerRequest) -> Proposal:
    """Run the engineer once and charge its cost to the budget.

    Args:
        request: The prompt, the message history, the dependencies and the budget.

    Returns:
        The patch or no-change outcome, with the messages for a later revision.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
        ModelBehaviorError: When the model cannot produce a valid result.
    """
    call = BudgetedCall(
        role=AgentRole.ENGINEER,
        prompt=request.prompt,
        prices=request.engineer.prices,
        budget=request.budget,
        dependencies=request.dependencies,
        history=request.history,
    )

    run = await run_with_budget(build_engineer(request.engineer), call)

    return Proposal(output=run.output, messages=run.all_messages())
