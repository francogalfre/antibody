from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from antibody.action.artifact.schema import CollectedFindings
from antibody.ai.engineer.research.schema import DocumentationClient, RegistryClient, ResearchUsage
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.clock.schema import RunDeadline
from antibody.ai.shared.loop.schema import CaseOutcome
from antibody.ai.shared.models.schema import RoleAssignments
from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import AntibodyMeasurement, GroupOutcome
from antibody.contracts.state.schema import StateFile
from antibody.sources.grouping.schema import Embedder
from antibody.trial.command.schema import CommandRunner


@dataclass(frozen=True)
class AgentInputs:
    collected: CollectedFindings
    configuration: AntibodyConfiguration
    state: StateFile
    memory: MemoryFile
    stored_memory: MemoryFile
    harness_files: tuple[HarnessFile, ...]


@dataclass(frozen=True)
class AgentServices:
    roles: RoleAssignments
    documentation_client: DocumentationClient | None
    registry_client: RegistryClient | None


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
    environment_noise_count: int = 0


@dataclass(frozen=True)
class CaseBase:
    repository: str
    supported_agents: tuple[SupportedAgent, ...]
    harness_files: tuple[HarnessFile, ...]
    memory: MemoryFile
    checkout_directory: Path


@dataclass(frozen=True)
class CasePlan:
    mode: RunMode
    audit: HarnessAudit | None
    case_files: tuple[CaseFile, ...]


@dataclass(frozen=True)
class CaseTools:
    checkout_directory: Path
    runner: CommandRunner
    created_workflow_paths: frozenset[str]
    roles: RoleAssignments
    budget: SequentialBudget
    deadline: RunDeadline
    dependency_names: frozenset[str] = frozenset()
    documentation_client: DocumentationClient | None = None
    registry_client: RegistryClient | None = None
    research_usage: ResearchUsage = field(default_factory=ResearchUsage)


@dataclass(frozen=True)
class ReportInput:
    repository: str
    mode: RunMode
    started_at: datetime
    finished_at: datetime
    findings_count: int
    audit: HarnessAudit | None
    analysis: Analysis
    patches: tuple[Patch, ...]
    outcomes: tuple[GroupOutcome, ...]
    measurements: tuple[AntibodyMeasurement, ...]
    cost_in_dollars: float


@dataclass(frozen=True)
class BundleInput:
    inputs: AgentInputs
    repository: str
    started_at: datetime
    finished_at: datetime
    plan: CasePlan
    analysis: Analysis
    outcomes: tuple[CaseOutcome, ...]
    budget: SequentialBudget
