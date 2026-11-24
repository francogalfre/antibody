from pydantic_ai.usage import UsageLimits

from antibody.ai.budget.limits import REQUEST_LIMIT_PER_ROLE, TOOL_CALL_LIMIT_PER_ROLE
from antibody.ai.models.enums import AgentRole


def build_usage_limits(role: AgentRole) -> UsageLimits:
    """Derive the limits of one call from its role.

    Dollars are enforced request by request by the spend meter, so only the number of
    requests and of tool calls is limited here. The tool call limit stops a response that
    asks for a flood of calls before any of them runs.

    Args:
        role: The role making the call, which sets its request and tool call limits.

    Returns:
        Usage limits for one agent run.
    """
    return UsageLimits(
        request_limit=REQUEST_LIMIT_PER_ROLE[role],
        tool_calls_limit=TOOL_CALL_LIMIT_PER_ROLE[role],
    )
