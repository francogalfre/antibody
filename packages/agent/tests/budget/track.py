import pytest

from antibody.agent.budget.schema import ModelPrices, SequentialBudget
from antibody.agent.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    record_spend,
    remaining_budget_in_dollars,
)
from antibody.agent.budget.usage import build_usage_limits
from antibody.agent.errors.exceptions import BudgetExhaustedError, InvalidPricesError
from antibody.agent.preset.enums import AgentRole

PRICES = ModelPrices(2.0, 10.0)


def test_cost_uses_separate_input_and_output_prices() -> None:
    assert calculate_cost_in_dollars(1_000_000, 500_000, PRICES) == pytest.approx(7.0)


def test_spending_reduces_the_remaining_budget() -> None:
    budget = SequentialBudget(limit_in_dollars=1.0)

    record_spend(budget, 0.25)

    assert remaining_budget_in_dollars(budget) == pytest.approx(0.75)


def test_spending_past_the_limit_stops_the_run() -> None:
    budget = SequentialBudget(limit_in_dollars=1.0)
    record_spend(budget, 1.5)

    with pytest.raises(BudgetExhaustedError):
        ensure_budget_remains(budget)


def test_token_limit_cannot_cost_more_than_the_remaining_dollars() -> None:
    limits = build_usage_limits(SequentialBudget(limit_in_dollars=1.0), PRICES, AgentRole.CRITIC)

    assert limits.total_tokens_limit == 100_000


def test_each_role_has_its_own_request_limit() -> None:
    budget = SequentialBudget(limit_in_dollars=1.0)

    engineer_limits = build_usage_limits(budget, PRICES, AgentRole.ENGINEER)
    reader_limits = build_usage_limits(budget, PRICES, AgentRole.READER)

    assert engineer_limits.request_limit is not None
    assert reader_limits.request_limit is not None
    assert engineer_limits.request_limit > reader_limits.request_limit


@pytest.mark.parametrize("prices", [(0.0, 0.0), (-1.0, 2.0)])
def test_zero_or_negative_prices_are_rejected(prices: tuple[float, float]) -> None:
    with pytest.raises(InvalidPricesError):
        ModelPrices(*prices)
