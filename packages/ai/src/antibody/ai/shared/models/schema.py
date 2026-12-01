from dataclasses import dataclass
from typing import Self

from pydantic import Field, model_validator
from pydantic_ai.models import Model
from pydantic_ai.settings import ModelSettings

from antibody.ai.shared.budget.schema import ModelPrices
from antibody.ai.shared.models.messages import INCOMPLETE_PRESETS_MESSAGE
from antibody.contracts.base.model import ContractModel
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


class RoleModels(ContractModel):
    reader: str
    engineer: str
    reviewer: str
    judge: str
    light_engineer: str


class PresetFile(ContractModel):
    version: int = Field(ge=1)
    providers: dict[ModelProvider, dict[ModelPreset, RoleModels]]

    @model_validator(mode="after")
    def require_every_provider_and_preset(self) -> Self:
        """Require a full preset table for every provider.

        Returns:
            The validated preset file.

        Raises:
            ValueError: When a provider or a preset is missing.
        """
        has_every_provider = set(self.providers) == set(ModelProvider)
        has_every_preset = all(set(table) == set(ModelPreset) for table in self.providers.values())

        if not has_every_provider or not has_every_preset:
            raise ValueError(INCOMPLETE_PRESETS_MESSAGE)

        return self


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
class RoleAssignments:
    reader: ModelAssignment
    engineer: ModelAssignment
    reviewer: ModelAssignment
    judge: ModelAssignment
    decision: ModelAssignment | None = None
    light_engineer: ModelAssignment | None = None
