import pytest

from antibody.ai.shared.budget.create import create_run_budget
from antibody.ai.shared.budget.estimate import estimate_review_cost_in_dollars
from antibody.ai.shared.budget.exceptions import BudgetExhaustedError, InvalidPricesError
from antibody.ai.shared.budget.limits import REVISION_REQUEST_LIMIT, REVISION_TOOL_CALLS_LIMIT
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget, TokenCounts
from antibody.ai.shared.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    record_spend,
    remaining_budget_in_dollars,
    should_stop_after_request,
)
from antibody.ai.shared.budget.usage import build_usage_limits
from antibody.ai.shared.models.enums import AgentRole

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


def test_each_role_has_its_own_request_limit() -> None:
    engineer_limits = build_usage_limits(AgentRole.ENGINEER)
    reader_limits = build_usage_limits(AgentRole.READER)

    assert engineer_limits.request_limit is not None
    assert reader_limits.request_limit is not None
    assert engineer_limits.request_limit > reader_limits.request_limit


def test_prices_are_per_million_tokens() -> None:
    prices = ModelPrices(0.07, 1.40)

    cost = calculate_cost_in_dollars(TokenCounts(100_000, 0, 10_000), prices)

    assert cost == pytest.approx(0.007 + 0.014)


@pytest.mark.parametrize("prices", [(0.0, 0.0), (-1.0, 2.0)])
def test_zero_or_negative_prices_are_rejected(prices: tuple[float, float]) -> None:
    with pytest.raises(InvalidPricesError):
        ModelPrices(*prices)


def test_a_run_budget_has_no_reserve_held_back() -> None:
    budget = create_run_budget(1.0)
    record_spend(budget, 0.7)

    ensure_budget_remains(budget)

    assert remaining_budget_in_dollars(budget) == pytest.approx(0.3)


def test_a_review_that_costs_more_than_what_remains_is_refused_before_it_runs() -> None:
    budget = create_run_budget(1.0)
    record_spend(budget, 0.99)
    prompt = "x" * 4_000_000

    with pytest.raises(BudgetExhaustedError):
        ensure_budget_remains(budget, estimate_review_cost_in_dollars(prompt, PRICES))


def test_the_reviewer_is_not_stopped_after_a_request_that_crossed_the_limit() -> None:
    budget = create_run_budget(1.0)
    record_spend(budget, 1.5)

    assert should_stop_after_request(budget, AgentRole.ENGINEER)
    assert not should_stop_after_request(budget, AgentRole.REVIEWER)


def test_a_revision_pass_gets_fewer_requests_and_tool_calls() -> None:
    first_pass = build_usage_limits(AgentRole.ENGINEER)
    revision = build_usage_limits(AgentRole.ENGINEER, is_revision=True)

    assert revision.request_limit == REVISION_REQUEST_LIMIT
    assert revision.tool_calls_limit == REVISION_TOOL_CALLS_LIMIT
    assert first_pass.request_limit is not None
    assert revision.request_limit < first_pass.request_limit
