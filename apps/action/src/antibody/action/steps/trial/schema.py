from pydantic import Field

from antibody.action.artifact.schema import UndeterminedRun
from antibody.contracts.base.model import ContractModel
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.schema import TrialResult


class TrialCandidate(ContractModel):
    patch: Patch
    group: Group


class TaskCommit(ContractModel):
    pull_request_number: int = Field(ge=1)
    base_commit_sha: str
    title: str
    description: str


class TrialOutcome(ContractModel):
    results: tuple[TrialResult, ...]
    notes: tuple[str, ...]
    problem_statement: str = ""
    undetermined_runs: tuple[UndeterminedRun, ...] = ()
