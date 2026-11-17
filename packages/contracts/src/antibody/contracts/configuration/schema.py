"""Model for the user's configuration file."""

from enum import StrEnum
from typing import Literal

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.configuration.defaults import (
    DEFAULT_BUDGET_IN_DOLLARS_PER_RUN,
    DEFAULT_LOOKBACK_IN_DAYS,
    DEFAULT_MINIMUM_PULL_REQUESTS_PER_GROUP,
    DEFAULT_MODEL_PROVIDER,
    MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN,
    MAXIMUM_LOOKBACK_IN_DAYS,
)
from antibody.contracts.finding.schema import FindingSource


class ModelPreset(StrEnum):
    """How much to spend on model quality."""

    ECONOMY = "economy"
    BALANCED = "balanced"
    MAX = "max"


class AntibodyConfiguration(ContractModel):
    """Settings a repository gives Antibody."""

    version: Literal[1] = 1
    lookback_in_days: int = Field(
        default=DEFAULT_LOOKBACK_IN_DAYS, ge=1, le=MAXIMUM_LOOKBACK_IN_DAYS
    )
    minimum_pull_requests_per_group: int = Field(
        default=DEFAULT_MINIMUM_PULL_REQUESTS_PER_GROUP, ge=2
    )
    sources: tuple[FindingSource, ...] = tuple(FindingSource)
    ignored_authors: tuple[str, ...] = ()
    model_preset: ModelPreset = ModelPreset.BALANCED
    model_provider: str = DEFAULT_MODEL_PROVIDER
    budget_in_dollars_per_run: float = Field(
        default=DEFAULT_BUDGET_IN_DOLLARS_PER_RUN, gt=0, le=MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN
    )
    is_dry_run: bool = True
