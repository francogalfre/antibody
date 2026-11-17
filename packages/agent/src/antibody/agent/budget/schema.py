from dataclasses import dataclass

from antibody.agent.errors.exceptions import InvalidPricesError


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
