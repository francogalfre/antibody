from collections.abc import Sequence
from dataclasses import dataclass

from pydantic_ai.messages import ModelMessage

from antibody.ai.budget.exceptions import InvalidPricesError
from antibody.ai.models.enums import AgentRole


@dataclass(frozen=True)
class ModelPrices:
    input_dollars_per_million_tokens: float
    output_dollars_per_million_tokens: float
    cached_input_dollars_per_million_tokens: float | None = None

    def __post_init__(self) -> None:
        """Reject prices that are negative or all zero.

        Raises:
            InvalidPricesError: When a price is negative or the highest price is zero.
        """
        prices = (self.input_dollars_per_million_tokens, self.output_dollars_per_million_tokens)
        cached_price = self.cached_input_dollars_per_million_tokens

        if min(prices) < 0 or max(prices) == 0 or (cached_price is not None and cached_price < 0):
            raise InvalidPricesError


@dataclass(frozen=True)
class TokenCounts:
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int


@dataclass
class SequentialBudget:
    limit_in_dollars: float
    spent_in_dollars: float = 0.0


@dataclass(frozen=True)
class BudgetedCall[DependenciesT]:
    role: AgentRole
    prompt: str
    prices: ModelPrices
    budget: SequentialBudget
    dependencies: DependenciesT
    history: Sequence[ModelMessage] = ()
