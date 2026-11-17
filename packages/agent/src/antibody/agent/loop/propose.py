from pydantic_ai import Agent
from pydantic_ai.models import Model

from antibody.agent.loop.budgeted import run_with_budget
from antibody.agent.loop.schema import BudgetedCall, Proposal, ProposalRequest
from antibody.agent.outcome.schema import NoChangeNeeded
from antibody.agent.prompt.load import load_proposer_prompt
from antibody.agent.tools.memory import read_memory_section
from antibody.agent.tools.propose import check_path_is_writable, reject_forbidden_paths
from antibody.agent.tools.read import list_relevant_harness_paths, read_harness_file
from antibody.agent.tools.schema import AgentDependencies
from antibody.agent.tools.search import search_skills
from antibody.contracts.patch.schema import Patch


def build_proposer(model: Model | str) -> Agent[AgentDependencies, Patch | NoChangeNeeded]:
    """Create the proposing agent with its typed tools and its path check.

    Args:
        model: A model instance or a provider:model name.

    Returns:
        An agent that returns a Patch or a NoChangeNeeded outcome.
    """
    agent = Agent(
        model,
        deps_type=AgentDependencies,
        output_type=[Patch, NoChangeNeeded],
        instructions=load_proposer_prompt(),
        tools=[
            read_harness_file,
            list_relevant_harness_paths,
            read_memory_section,
            search_skills,
            check_path_is_writable,
        ],
        name="antibody_proposer",
    )

    agent.output_validator(reject_forbidden_paths)

    return agent


async def request_proposal(request: ProposalRequest) -> Proposal:
    """Run the proposing agent once and charge its cost to the budget.

    Args:
        request: The prompt, the message history and the run input.

    Returns:
        The patch or no-change outcome, with the messages for a later revision.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
        ModelBehaviorError: When the model cannot produce a valid result.
    """
    run_input = request.run_input

    call = BudgetedCall(
        prompt=request.prompt,
        prices=run_input.proposer.prices,
        budget=run_input.budget,
        dependencies=run_input.dependencies,
        history=request.history,
    )

    run = await run_with_budget(build_proposer(run_input.proposer.model), call)

    return Proposal(output=run.output, messages=run.all_messages())
