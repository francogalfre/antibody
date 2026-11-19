from collections.abc import Sequence
from dataclasses import dataclass

from pydantic_ai.messages import ModelMessage

from antibody.agent.errors.exceptions import InvalidPricesError
from antibody.agent.preset.enums import AgentRole


@dataclass(frozen=True)
class ModelPrices:
    input_dollars_per_million_tokens: float
    output_dollars_per_million_tokens: float

    def __post_init__(self) -> None:
        """Reject prices that are negative or all zero.

        Raises:
            InvalidPricesError: When a price is negative or the highest price is zero.
        """
        prices = (self.input_dollars_per_million_tokens, self.output_dollars_per_million_tokens)

        if min(prices) < 0 or max(prices) == 0:
            raise InvalidPricesError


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
