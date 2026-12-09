import structlog

from antibody.ai.shared.budget.schema import RequestCharge, RoleSpend, SequentialBudget
from antibody.ai.shared.models.enums import AgentRole

logger = structlog.get_logger()


def log_model_request(charge: RequestCharge, budget: SequentialBudget) -> None:
    """Log the tokens and the cost of one model request, with the running total of the run."""
    logger.info(
        "budget.model_request",
        role=charge.role.value,
        model=charge.model_name,
        input_tokens=charge.counts.input_tokens,
        cached_input_tokens=charge.counts.cached_input_tokens,
        output_tokens=charge.counts.output_tokens,
        reasoning_tokens=charge.reasoning_tokens,
        cost_in_dollars=round(charge.cost_in_dollars, 6),
        spent_in_dollars=round(budget.spent_in_dollars, 6),
        limit_in_dollars=budget.limit_in_dollars,
    )


def log_tool_call(role: AgentRole, tool_name: str, response_characters: int) -> None:
    """Log one tool call and the size of the answer the model will read."""
    logger.info(
        "budget.tool_call", role=role.value, tool=tool_name, response_characters=response_characters
    )


def log_budget_exhausted(budget: SequentialBudget, role: AgentRole | None = None) -> None:
    """Log that the dollar budget ended the work, with what was spent and the limit."""
    logger.warning(
        "budget.exhausted",
        role=role.value if role else None,
        spent_in_dollars=round(budget.spent_in_dollars, 6),
        limit_in_dollars=budget.limit_in_dollars,
    )


def log_spend_summary(budget: SequentialBudget) -> None:
    """Log what every role spent, then the total of the run."""
    for role, spend in budget.spend_by_role.items():
        log_role_spend(role, spend)

    logger.info(
        "budget.run_summary",
        spent_in_dollars=round(budget.spent_in_dollars, 6),
        limit_in_dollars=budget.limit_in_dollars,
    )


def log_role_spend(role: AgentRole, spend: RoleSpend) -> None:
    """Log the totals of one role."""
    logger.info(
        "budget.role_summary",
        role=role.value,
        requests=spend.request_count,
        input_tokens=spend.input_tokens,
        cached_input_tokens=spend.cached_input_tokens,
        output_tokens=spend.output_tokens,
        reasoning_tokens=spend.reasoning_tokens,
        cost_in_dollars=round(spend.cost_in_dollars, 6),
    )
