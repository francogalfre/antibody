from dataclasses import dataclass

from antibody.ai.budget.schema import SequentialBudget
from antibody.ai.models.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch


class ReviewVerdict(ContractModel):
    is_approved: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class ReviewRequest:
    case_file: CaseFile
    patch: Patch
    reviewer: ModelAssignment
    budget: SequentialBudget
