from pydantic_ai.usage import UsageLimits

from antibody.ai.budget.limits import REQUEST_LIMIT_PER_ROLE
from antibody.ai.models.enums import AgentRole


def build_usage_limits(role: AgentRole) -> UsageLimits:
    """Derive the limits of one call from its role.

    Dollars are enforced request by request by the spend meter, so only the number of
    requests is limited here.

    Args:
        role: The role making the call, which sets its request limit.

    Returns:
        Usage limits for one agent run.
    """
    return UsageLimits(request_limit=REQUEST_LIMIT_PER_ROLE[role])
