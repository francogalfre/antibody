from pydantic_ai import Agent
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.models import Model

from antibody.agent.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    mark_budget_exhausted,
    record_spend,
)
from antibody.agent.budget.usage import build_usage_limits
from antibody.agent.errors.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.agent.loop.schema import Proposal, ProposalRequest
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
    ensure_budget_remains(run_input.budget)
    limits = build_usage_limits(run_input.budget, run_input.proposer.prices)
    try:
        run = await build_proposer(run_input.proposer.model).run(
            request.prompt,
            deps=run_input.dependencies,
            message_history=request.history,
            usage_limits=limits,
        )
    except UsageLimitExceeded as error:
        mark_budget_exhausted(run_input.budget)
        raise BudgetExhaustedError from error
    except UnexpectedModelBehavior as error:
        raise ModelBehaviorError(str(error)) from error
    usage = run.usage
    cost = calculate_cost_in_dollars(
        usage.input_tokens, usage.output_tokens, run_input.proposer.prices
    )
    record_spend(run_input.budget, cost)
    return Proposal(output=run.output, messages=run.all_messages())
