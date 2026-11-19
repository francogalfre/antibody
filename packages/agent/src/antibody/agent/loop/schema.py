from dataclasses import dataclass

from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.schema import RoleAssignments
from antibody.agent.tools.schema import EngineerDependencies


@dataclass(frozen=True)
class CaseRunInput:
    dependencies: EngineerDependencies
    roles: RoleAssignments
    budget: SequentialBudget
