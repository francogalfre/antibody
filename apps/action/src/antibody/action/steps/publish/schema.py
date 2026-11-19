from pydantic import BaseModel, ConfigDict

from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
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
