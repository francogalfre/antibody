from dataclasses import dataclass

from antibody.ai.budget.schema import SequentialBudget
from antibody.ai.clock.schema import RunDeadline
from antibody.ai.engineer.schema import EngineerDependencies, NoChangeNeeded
from antibody.ai.models.schema import RoleAssignments
from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.schema import Patch


class PatchReady(ContractModel):
    patch: Patch


class PatchDropped(ContractModel):
    reasons: tuple[str, ...]
    unpublished_patch: Patch | None = None


class BudgetExceeded(ContractModel):
    spent_in_dollars: float
    limit_in_dollars: float


CaseOutcome = PatchReady | NoChangeNeeded | PatchDropped | BudgetExceeded


@dataclass(frozen=True)
class CaseRunInput:
    dependencies: EngineerDependencies
    roles: RoleAssignments
    budget: SequentialBudget
    deadline: RunDeadline
