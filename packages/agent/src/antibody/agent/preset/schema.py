from dataclasses import dataclass

from pydantic_ai.models import Model

from antibody.agent.budget.schema import ModelPrices


@dataclass(frozen=True)
class ModelChoice:
    name: str
    prices: ModelPrices


@dataclass(frozen=True)
class ModelAssignment:
    model: Model | str
    prices: ModelPrices
