from dataclasses import dataclass

from pydantic_ai.models import Model
from pydantic_ai.settings import ModelSettings

from antibody.ai.shared.budget.schema import ModelPrices
from antibody.contracts.configuration.enums import ModelProvider
from antibody.contracts.configuration.schema import ModelPlan


@dataclass(frozen=True)
class ModelAssignment:
    model: Model | str
    prices: ModelPrices
    model_settings: ModelSettings | None = None
    max_output_tokens: int | None = None


@dataclass(frozen=True)
class ModelName:
    prefix: str
    identifier: str


@dataclass(frozen=True)
class ModelOverrides:
    reader: str | None = None
    engineer: str | None = None
    light_engineer: str | None = None
    reviewer: str | None = None
    decision: str | None = None


@dataclass(frozen=True)
class ModelSelection:
    model_provider: ModelProvider
    plan_name: str
    plan: ModelPlan
    overrides: ModelOverrides


@dataclass(frozen=True)
class RoleAssignments:
    reader: ModelAssignment
    engineer: ModelAssignment
    reviewer: ModelAssignment
    judge: ModelAssignment
    decision: ModelAssignment | None = None
    light_engineer: ModelAssignment | None = None
