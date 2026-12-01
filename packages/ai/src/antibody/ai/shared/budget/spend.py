from antibody.ai.shared.budget.schema import RequestCharge, RoleSpend, SequentialBudget
from antibody.ai.shared.budget.track import record_spend


def record_role_request(budget: SequentialBudget, charge: RequestCharge) -> RoleSpend:
    """Charge one model request to the budget and to the ledger of its role.

    Args:
        budget: The run budget.
        charge: The role, the tokens and the cost of the request.

    Returns:
        The running totals of that role.
    """
    record_spend(budget, charge.cost_in_dollars)

    spend = budget.spend_by_role.setdefault(charge.role, RoleSpend())
    spend.request_count += 1
    spend.input_tokens += charge.counts.input_tokens
    spend.cached_input_tokens += charge.counts.cached_input_tokens
    spend.output_tokens += charge.counts.output_tokens
    spend.reasoning_tokens += charge.reasoning_tokens
    spend.cost_in_dollars += charge.cost_in_dollars

    return spend
