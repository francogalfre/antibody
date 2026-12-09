from pydantic import AwareDatetime, Field

from antibody.action.writer.schema import Reading
from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import MergedPullRequest, RememberedFinding, StateFile
from antibody.contracts.trial.schema import TrialResult


class CollectedFindings(ContractModel):
    collected_until: AwareDatetime
    window_start: AwareDatetime
    ignored_author_count: int = Field(default=0, ge=0)
    findings: tuple[Finding, ...]
    changed_paths_by_pull_request: dict[int, tuple[str, ...]] = Field(
        default_factory=dict[int, tuple[str, ...]]
    )
    open_pull_request_count: int = Field(ge=0)
    collected_pull_request_count: int = Field(default=0, ge=0)
    rejected_pull_request_titles: tuple[str, ...] = ()
    merged_pull_requests: tuple[MergedPullRequest, ...] = ()
    state: StateFile = StateFile()


class UnpublishedPatch(ContractModel):
    patch: Patch
    reasons: tuple[str, ...]


class PatchBundle(ContractModel):
    cursor: str
    report: RunReport
    remembered_findings: tuple[RememberedFinding, ...]
    merged_pull_requests: tuple[MergedPullRequest, ...] = ()
    memory_text: str | None = None
    unpublished_patches: tuple[UnpublishedPatch, ...] = ()
    reading: Reading | None = None


class UndeterminedRun(ContractModel):
    result_index: int = Field(ge=0)
    verdict_index: int = Field(ge=0)
    report_excerpt: str


class TrialBundle(ContractModel):
    results: tuple[TrialResult, ...]
    notes: tuple[str, ...] = ()
    problem_statement: str = ""
    undetermined_runs: tuple[UndeterminedRun, ...] = ()
