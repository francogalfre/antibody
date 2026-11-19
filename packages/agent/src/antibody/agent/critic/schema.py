from dataclasses import dataclass

from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch


class CriticVerdict(ContractModel):
    is_approved: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class ReviewRequest:
    case_file: CaseFile
    patch: Patch
    critic: ModelAssignment
    budget: SequentialBudget
