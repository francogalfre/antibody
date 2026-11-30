from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict

from antibody.action.artifact.schema import PatchBundle, UnpublishedPatch
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import StateFile
from antibody.contracts.trial.schema import TrialResult
from antibody.github.publish.schema import FileChange


class PatchCheck(BaseModel):
    model_config = ConfigDict(frozen=True)

    tier: RiskTier | None
    refusal_reason: str | None


class PreparedPullRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    patch: Patch
    branch_name: str
    title: str
    body: str
    label_names: tuple[str, ...]
    files: tuple[FileChange, ...]
    url: str | None = None


class RefusedPatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    patch: Patch
    reason: str


class PublishOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    pull_requests: tuple[PreparedPullRequest, ...]
    refused: tuple[RefusedPatch, ...]
    report: RunReport
    unpublished: tuple[UnpublishedPatch, ...] = ()


@dataclass(frozen=True)
class PublishInputs:
    configuration: AntibodyConfiguration
    bundle: PatchBundle
    trials: tuple[TrialResult, ...]
    trial_notes: tuple[str, ...]
    state: StateFile
    feedback_url: str = ""
