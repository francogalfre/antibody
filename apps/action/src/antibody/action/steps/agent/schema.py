from dataclasses import dataclass
from datetime import datetime

from antibody.action.steps.agent.inputs import AgentInputs
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.schema import RoleAssignments
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.report.schema import GroupOutcome
from antibody.sources.grouping.schema import Embedder


@dataclass(frozen=True)
class AnalysisRequest:
    inputs: AgentInputs
    repository: str
    now: datetime
    roles: RoleAssignments
    budget: SequentialBudget
    embedder: Embedder


@dataclass(frozen=True)
class Analysis:
    findings: tuple[Finding, ...]
    groups: tuple[Group, ...]
    selected_groups: tuple[Group, ...]
    skipped: tuple[GroupOutcome, ...]
