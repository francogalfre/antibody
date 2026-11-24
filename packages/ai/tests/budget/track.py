import pytest

from antibody.ai.budget.exceptions import BudgetExhaustedError, InvalidPricesError
from antibody.ai.budget.schema import ModelPrices, SequentialBudget, TokenCounts
from antibody.ai.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    record_spend,
    remaining_budget_in_dollars,
)
from antibody.ai.budget.usage import build_usage_limits
from antibody.ai.models.enums import AgentRole

PRICES = ModelPrices(2.0, 10.0)


def test_cost_uses_separate_input_and_output_prices() -> None:
    assert calculate_cost_in_dollars(TokenCounts(1_000_000, 0, 500_000), PRICES) == pytest.approx(
        7.0
    )


def test_cached_input_tokens_are_charged_at_the_cached_price() -> None:
    prices = ModelPrices(2.0, 10.0, 0.5)

    cost = calculate_cost_in_dollars(TokenCounts(1_000_000, 800_000, 0), prices)

    assert cost == pytest.approx(0.2 * 2.0 + 0.8 * 0.5)


def test_cached_tokens_cost_the_input_price_when_no_cached_price_is_known() -> None:
    cost = calculate_cost_in_dollars(TokenCounts(1_000_000, 800_000, 0), PRICES)

    assert cost == pytest.approx(2.0)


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
    limits = build_usage_limits(SequentialBudget(limit_in_dollars=1.0), PRICES, AgentRole.REVIEWER)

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
