from typing import Literal

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.configuration.defaults import (
    DEFAULT_BUDGET_IN_DOLLARS_PER_RUN,
    DEFAULT_FREQUENCY_IN_DAYS,
    DEFAULT_GROUPS_PER_RUN,
    DEFAULT_LOOKBACK_IN_DAYS,
    DEFAULT_MAXIMUM_OPEN_PULL_REQUESTS,
    DEFAULT_MAXIMUM_RUN_MINUTES,
    DEFAULT_MINIMUM_PULL_REQUESTS_PER_GROUP,
    MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN,
    MAXIMUM_FREQUENCY_IN_DAYS,
    MAXIMUM_LOOKBACK_IN_DAYS,
    MAXIMUM_RUN_MINUTES,
    MINIMUM_BUDGET_IN_DOLLARS_PER_RUN,
)
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider, SupportedAgent
from antibody.contracts.configuration.patterns import MODEL_ID_PATTERN
from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.trial.enums import TrialAgent


class ModelPlan(ContractModel):
    reader: str = Field(pattern=MODEL_ID_PATTERN)
    engineer: str = Field(pattern=MODEL_ID_PATTERN)
    reviewer: str = Field(pattern=MODEL_ID_PATTERN)
    rough_cost_per_run_in_dollars: float = Field(gt=0)


class AntibodyConfiguration(ContractModel):
    version: Literal[1] = 1
    supported_agents: tuple[SupportedAgent, ...] = (SupportedAgent.CLAUDE_CODE,)
    frequency_in_days: int = Field(
        default=DEFAULT_FREQUENCY_IN_DAYS, ge=1, le=MAXIMUM_FREQUENCY_IN_DAYS
    )
    lookback_in_days: int = Field(
        default=DEFAULT_LOOKBACK_IN_DAYS, ge=1, le=MAXIMUM_LOOKBACK_IN_DAYS
    )
    minimum_pull_requests_per_group: int = Field(
        default=DEFAULT_MINIMUM_PULL_REQUESTS_PER_GROUP, ge=2
    )
    groups_per_run: int = Field(default=DEFAULT_GROUPS_PER_RUN, ge=1)
    maximum_open_pull_requests: int = Field(default=DEFAULT_MAXIMUM_OPEN_PULL_REQUESTS, ge=1)
    sources: tuple[FindingSource, ...] = tuple(FindingSource)
    ignored_authors: tuple[str, ...] = ()
    model_preset: ModelPreset = ModelPreset.ECONOMY
    model_provider: ModelProvider = ModelProvider.OPENROUTER
    budget_in_dollars_per_run: float = Field(
        default=DEFAULT_BUDGET_IN_DOLLARS_PER_RUN,
        ge=MINIMUM_BUDGET_IN_DOLLARS_PER_RUN,
        le=MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN,
    )
    maximum_run_minutes: int = Field(
        default=DEFAULT_MAXIMUM_RUN_MINUTES, ge=1, le=MAXIMUM_RUN_MINUTES
    )
    is_trial_enabled: bool = False
    trial_agent: TrialAgent = TrialAgent.CLAUDE_CODE
    is_dry_run: bool = True
