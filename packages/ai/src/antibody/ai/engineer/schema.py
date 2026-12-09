from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol

from pydantic import Field
from pydantic_ai.messages import ModelMessage

from antibody.ai.engineer.enums import CheckKind
from antibody.ai.engineer.limits import NO_CHANGE_REASON_MAX_CHARACTERS
from antibody.ai.engineer.research.schema import DocumentationClient, RegistryClient, ResearchUsage
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.clock.schema import RunDeadline
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.harness.enums import HarnessFileKind, RiskTier
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.patch.enums import GuardrailRung
from antibody.contracts.patch.limits import (
    AGENT_BEHAVIOR_MAX_LENGTH,
    EVIDENCE_URLS_MAX_COUNT,
    REASONING_MAX_LENGTH,
    REPORT_ONLY_NOTES_MAX_COUNT,
    SUMMARY_MAX_LENGTH,
    TITLE_MAX_LENGTH,
)
from antibody.contracts.patch.schema import CheckResult, Patch, PatchFile
from antibody.contracts.tool.schema import DetectedTool


class NoChangeNeeded(ContractModel):
    reason: str


class HarnessEntry(ContractModel):
    path: str
    kind: HarnessFileKind


class HarnessInventory(ContractModel):
    entries: tuple[HarnessEntry, ...]
    detected_tools: tuple[DetectedTool, ...]


class HarnessListing(ContractModel):
    entries: tuple[HarnessEntry, ...]
    total_entry_count: int
    detected_tools: tuple[DetectedTool, ...]


class SearchHit(ContractModel):
    path: str
    line: int
    text: str


class CoChange(ContractModel):
    path: str
    changed_together_count: int


class MemoryRevision(ContractModel):
    content: str | None
    refusal_reason: str | None


class MemoryReadOutcome(ContractModel):
    block: str


class MemoryUpdateOutcome(ContractModel):
    is_staged: bool
    refusal_reason: str | None


class FileReadOutcome(ContractModel):
    path: str
    block: str | None
    refusal_reason: str | None


class SearchOutcome(ContractModel):
    block: str | None
    hit_count: int
    refusal_reason: str | None


class CheckOutcome(ContractModel):
    result: CheckResult | None
    refusal_reason: str | None


class HistoryOutcome(ContractModel):
    block: str


class WriteOutcome(ContractModel):
    path: str
    is_staged: bool
    risk_tier: RiskTier | None
    refusal_reason: str | None


class Submission(ContractModel):
    title: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)
    summary: str = Field(min_length=1, max_length=SUMMARY_MAX_LENGTH)
    reasoning: str = Field(min_length=1, max_length=REASONING_MAX_LENGTH)
    rung: GuardrailRung
    agent_before: str = Field(default="", max_length=AGENT_BEHAVIOR_MAX_LENGTH)
    agent_after: str = Field(default="", max_length=AGENT_BEHAVIOR_MAX_LENGTH)
    failure_cause: FailureCause = FailureCause.UNDETERMINED
    evidence_urls: tuple[str, ...] = Field(max_length=EVIDENCE_URLS_MAX_COUNT)
    audit_check_ids: tuple[str, ...] = ()
    not_fixed: tuple[str, ...] = Field(default=(), max_length=REPORT_ONLY_NOTES_MAX_COUNT)


class NoChangeReason(ContractModel):
    reason: str = Field(min_length=1, max_length=NO_CHANGE_REASON_MAX_CHARACTERS)


class PathPolicy(Protocol):
    def classify_path(self, path: str) -> RiskTier:
        """Return the risk tier the write allowlist gives a repository-relative path."""
        ...

    def find_content_refusal(self, path: str, proposed_text: str | None, /) -> str | None:
        """Return a fixed sentence when the proposed content of an allowed path is refused."""
        ...


class MemoryStore(Protocol):
    def read_section(self, section: MemorySectionName) -> tuple[str, ...]:
        """Return the lines of one memory section."""
        ...

    def revise_section(self, section: MemorySectionName, lines: tuple[str, ...]) -> MemoryRevision:
        """Return the whole memory file with one section replaced, or a refusal."""
        ...


class HarnessCatalog(Protocol):
    def list_harness(self) -> HarnessInventory:
        """Return the harness files and the tools detected in the checkout."""
        ...


class RepositoryReader(Protocol):
    def read_file(self, path: str) -> str | None:
        """Return a file inside the checkout, or None when missing or outside it."""
        ...

    def list_files(self, directory: str) -> tuple[str, ...]:
        """Return the files under a directory of the checkout, relative to its root."""
        ...

    def search_code(self, query: str) -> tuple[SearchHit, ...]:
        """Return text matches inside the checkout."""
        ...

    def read_history(self, path: str | None) -> tuple[CoChange, ...]:
        """Return files that change together in git history, around a path when given."""
        ...


class CheckRunner(Protocol):
    is_available: bool

    def run_check(self, check_kind: CheckKind) -> CheckOutcome:
        """Return the check result, or the reason the check is not run in this job."""
        ...


@dataclass
class StagedChanges:
    files: dict[str, PatchFile] = field(default_factory=dict[str, PatchFile])
    tiers: dict[str, RiskTier] = field(default_factory=dict[str, RiskTier])
    check_results: list[CheckResult] = field(default_factory=list[CheckResult])
    report_only_notes: list[str] = field(default_factory=list[str])


@dataclass
class EngineerActivity:
    written_paths: set[str] = field(default_factory=set[str])
    read_paths: set[str] = field(default_factory=set[str])
    memory_update_count: int = 0
    check_call_count: int = 0


@dataclass(frozen=True)
class EngineerDependencies:
    case_file: CaseFile
    path_policy: PathPolicy
    memory_store: MemoryStore
    harness_catalog: HarnessCatalog
    repository_reader: RepositoryReader
    check_runner: CheckRunner
    staged: StagedChanges = field(default_factory=StagedChanges)
    activity: EngineerActivity = field(default_factory=EngineerActivity)
    dependency_names: frozenset[str] = frozenset()
    documentation_client: DocumentationClient | None = None
    registry_client: RegistryClient | None = None
    research_usage: ResearchUsage = field(default_factory=ResearchUsage)


@dataclass(frozen=True)
class EngineerRequest:
    prompt: str
    history: Sequence[ModelMessage]
    dependencies: EngineerDependencies
    engineer: ModelAssignment
    budget: SequentialBudget
    deadline: RunDeadline
    is_revision: bool = False


@dataclass(frozen=True)
class Proposal:
    output: Patch | NoChangeNeeded
    messages: Sequence[ModelMessage]
