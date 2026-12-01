from collections.abc import Sequence
from dataclasses import dataclass, field

from pydantic_ai.messages import ModelMessage

from antibody.ai.shared.budget.exceptions import InvalidPricesError
from antibody.ai.shared.clock.schema import RunDeadline
from antibody.ai.shared.models.enums import AgentRole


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


@dataclass(frozen=True)
class RequestCharge:
    role: AgentRole
    model_name: str
    counts: TokenCounts
    reasoning_tokens: int
    cost_in_dollars: float


@dataclass
class RoleSpend:
    request_count: int = 0
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    cost_in_dollars: float = 0.0


@dataclass
class SequentialBudget:
    limit_in_dollars: float
    spent_in_dollars: float = 0.0
    spend_by_role: dict[AgentRole, RoleSpend] = field(default_factory=dict[AgentRole, RoleSpend])


@dataclass(frozen=True)
class BudgetedCall[DependenciesT]:
    role: AgentRole
    prompt: str
    prices: ModelPrices
    budget: SequentialBudget
    dependencies: DependenciesT
    history: Sequence[ModelMessage] = ()
    estimated_cost_in_dollars: float = 0.0
    output_tokens_limit: int | None = None
    is_revision: bool = False
    deadline: RunDeadline | None = None
