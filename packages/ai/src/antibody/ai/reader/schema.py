from dataclasses import dataclass

from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding, Interpretation


class FindingLabel(ContractModel):
    finding_id: str
    interpretation: Interpretation


class ReaderOutput(ContractModel):
    labels: tuple[FindingLabel, ...]


@dataclass(frozen=True)
class ReaderDependencies:
    finding_ids: tuple[str, ...]


@dataclass(frozen=True)
class ReaderRequest:
    findings: tuple[Finding, ...]
    reader: ModelAssignment
    budget: SequentialBudget
