from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.schema import Patch


class NoChangeNeeded(ContractModel):
    reason: str


class PatchReady(ContractModel):
    patch: Patch


class PatchDropped(ContractModel):
    reasons: tuple[str, ...]


class BudgetExceeded(ContractModel):
    spent_in_dollars: float
    limit_in_dollars: float


GroupOutcome = PatchReady | NoChangeNeeded | PatchDropped | BudgetExceeded
