from dataclasses import dataclass


@dataclass(frozen=True)
class ModelPrices:
    input_dollars_per_million_tokens: float
    output_dollars_per_million_tokens: float


@dataclass
class BudgetState:
    limit_in_dollars: float
    spent_in_dollars: float = 0.0
