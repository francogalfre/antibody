from dataclasses import replace

from pydantic_ai import Agent
from pydantic_ai.capabilities import Caching
from pydantic_ai.usage import UsageLimits

from antibody.ai.engineer.fanout import ResponseToolCallsGuard
from antibody.ai.engineer.finish import FinalAnswerGuard
from antibody.ai.engineer.limits import (
    FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT,
    READ_TOOL_CALLS_MAX_COUNT,
    TOOL_RETRIES_MAX_COUNT,
)
from antibody.ai.engineer.paths import PROMPT_PATH
from antibody.ai.engineer.schema import (
    EngineerActivity,
    EngineerDependencies,
    EngineerRequest,
    NoChangeNeeded,
    Proposal,
)
from antibody.ai.engineer.skills.load import load_skill_capabilities
from antibody.ai.engineer.tools import CHECK_TOOLS, ENGINEER_OUTPUTS, ENGINEER_TOOLS
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.budget.usage import build_usage_limits
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.patch.schema import Patch


def select_read_tool_calls_limit(*, is_revision: bool) -> int:
    """Pick how many tool calls the engineer may spend on reading before it must answer.

    Args:
        is_revision: Whether the call answers reviewer feedback.

    Returns:
        The first pass reads least, so it writes its change with what it found.
    """
    if is_revision:
        return READ_TOOL_CALLS_MAX_COUNT

    return FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT


def build_engineer(
    engineer: ModelAssignment,
    usage_limits: UsageLimits | None = None,
    read_tool_calls_max_count: int = FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT,
    *,
    is_check_available: bool = True,
) -> Agent[EngineerDependencies, Patch | NoChangeNeeded]:
    """Create the engineer with its typed tools, its playbooks and prompt caching.

    Args:
        engineer: The model assignment of the engineer.
        usage_limits: The limits of the call, which the final answer guard counts down.
        read_tool_calls_max_count: The tool calls after which the read tools disappear.
        is_check_available: Whether run_check is offered, false when it could only refuse.

    Returns:
        An agent that ends by submitting a patch or declining to change anything.
    """
    return Agent(
        engineer.model,
        deps_type=EngineerDependencies,
        output_type=ENGINEER_OUTPUTS,
        instructions=PROMPT_PATH.read_text(encoding="utf-8"),
        tools=[*ENGINEER_TOOLS, *(CHECK_TOOLS if is_check_available else [])],
        capabilities=[
            Caching(),
            ResponseToolCallsGuard(),
            FinalAnswerGuard(usage_limits, read_tool_calls_max_count),
            *load_skill_capabilities(),
        ],
        retries=TOOL_RETRIES_MAX_COUNT,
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
        RunTimeExpiredError: When the wall-clock limit passes between two requests.
    """
    call = BudgetedCall(
        role=AgentRole.ENGINEER,
        prompt=request.prompt,
        prices=request.engineer.prices,
        budget=request.budget,
        dependencies=replace(request.dependencies, activity=EngineerActivity()),
        history=request.history,
        output_tokens_limit=request.engineer.max_output_tokens,
        is_revision=request.is_revision,
        deadline=request.deadline,
    )

    usage_limits = build_usage_limits(AgentRole.ENGINEER, is_revision=request.is_revision)
    read_tool_calls_max_count = select_read_tool_calls_limit(is_revision=request.is_revision)
    agent = build_engineer(
        request.engineer,
        usage_limits,
        read_tool_calls_max_count,
        is_check_available=request.dependencies.check_runner.is_available,
    )
    run = await run_with_budget(agent, call)

    return Proposal(output=run.output, messages=run.all_messages())
