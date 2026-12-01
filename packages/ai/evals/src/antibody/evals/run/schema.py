from dataclasses import dataclass

from pydantic import Field

from antibody.ai.shared.models.schema import RoleAssignments
from antibody.contracts.base.model import ContractModel
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider
from antibody.contracts.harness.enums import RiskTier
from antibody.evals.measure.schema import PairScore
from antibody.sources.grouping.schema import Embedder


class GroupingResult(ContractModel):
    fixture_name: str
    finding_count: int = Field(ge=0)
    group_count: int = Field(ge=0)
    expected_problem_count: int = Field(ge=0)
    score: PairScore


class GroupingReport(ContractModel):
    results: tuple[GroupingResult, ...]


class PatchSummary(ContractModel):
    group_label: str
    risk_tier: RiskTier
    paths: tuple[str, ...]


class AgentResult(ContractModel):
    fixture_name: str
    group_count: int = Field(ge=0)
    patch_ready_count: int = Field(ge=0)
    dropped_count: int = Field(ge=0)
    no_change_count: int = Field(ge=0)
    budget_exceeded_count: int = Field(ge=0)
    cost_in_dollars: float = Field(ge=0)
    patches: tuple[PatchSummary, ...]


class AgentReport(ContractModel):
    model_provider: ModelProvider
    model_preset: ModelPreset
    budget_in_dollars_per_fixture: float = Field(gt=0)
    results: tuple[AgentResult, ...]


@dataclass(frozen=True)
class AgentRunRequest:
    embedder: Embedder
    roles: RoleAssignments
    budget_in_dollars: float
    groups_per_fixture: int
