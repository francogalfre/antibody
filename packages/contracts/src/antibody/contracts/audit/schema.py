from pydantic import Field

from antibody.contracts.audit.limits import (
    CHECK_DETAIL_MAX_LENGTH,
    CHECK_TITLE_MAX_LENGTH,
    MAXIMUM_SCORE,
    MINIMUM_SCORE,
)
from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.harness.enums import HarnessLayer
from antibody.contracts.tool.schema import DetectedTool


class AuditCheck(ContractModel):
    id: str
    layer: HarnessLayer
    title: str = Field(max_length=CHECK_TITLE_MAX_LENGTH)
    is_passing: bool
    detail: str = Field(max_length=CHECK_DETAIL_MAX_LENGTH)
    evidence_paths: tuple[str, ...] = ()


class HarnessAudit(ContractModel):
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    detected_tools: tuple[DetectedTool, ...]
    harness_paths: tuple[str, ...]
    checks: tuple[AuditCheck, ...]
    score: int = Field(ge=MINIMUM_SCORE, le=MAXIMUM_SCORE)
