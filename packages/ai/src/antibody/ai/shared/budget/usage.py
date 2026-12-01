from pydantic_ai.usage import UsageLimits

from antibody.ai.shared.budget.limits import (
    REQUEST_LIMIT_PER_ROLE,
    REVISION_REQUEST_LIMIT,
    REVISION_TOOL_CALLS_LIMIT,
    TOOL_CALL_LIMIT_PER_ROLE,
)
from antibody.ai.shared.models.enums import AgentRole


def build_usage_limits(role: AgentRole, *, is_revision: bool = False) -> UsageLimits:
    """Derive the limits of one call from its role.

    Dollars are enforced request by request by the spend meter, so only the number of
    requests and of tool calls is limited here. The tool call limit stops a response that
    asks for a flood of calls before any of them runs. A revision pass gets fewer of both.

    Args:
        role: The role making the call, which sets its request and tool call limits.
        is_revision: Whether the call answers reviewer feedback.

    Returns:
        Usage limits for one agent run.
    """
    if is_revision:
        return UsageLimits(
            request_limit=REVISION_REQUEST_LIMIT, tool_calls_limit=REVISION_TOOL_CALLS_LIMIT
        )

    return UsageLimits(
        request_limit=REQUEST_LIMIT_PER_ROLE[role],
        tool_calls_limit=TOOL_CALL_LIMIT_PER_ROLE[role],
    )
