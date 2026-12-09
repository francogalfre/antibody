from typing import Self

from pydantic import Field, field_validator, model_validator

from antibody.contracts.base.model import ContractModel
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.limits import (
    AGENT_BEHAVIOR_MAX_LENGTH,
    CHECK_OUTPUT_MAX_LENGTH,
    EVIDENCE_URLS_MAX_COUNT,
    FILE_CONTENT_MAX_LENGTH,
    FILE_PATH_MAX_LENGTH,
    FILE_PATH_MIN_LENGTH,
    FILES_MAX_COUNT,
    REASONING_MAX_LENGTH,
    REPORT_ONLY_NOTES_MAX_COUNT,
    SUMMARY_MAX_LENGTH,
    TITLE_MAX_LENGTH,
)
from antibody.contracts.patch.messages import (
    DELETE_WITH_CONTENT_MESSAGE,
    IMPROVEMENT_WITHOUT_GROUP_MESSAGE,
    NEVER_TIER_PATCH_MESSAGE,
    PATCH_WITHOUT_EVIDENCE_MESSAGE,
    REPORT_ONLY_TIER_PATCH_MESSAGE,
    WRITE_WITHOUT_CONTENT_MESSAGE,
)
from antibody.contracts.patch.validate import reject_unsafe_characters


class PatchFile(ContractModel):
    path: str = Field(min_length=FILE_PATH_MIN_LENGTH, max_length=FILE_PATH_MAX_LENGTH)
    action: PatchAction
    content: str | None = Field(max_length=FILE_CONTENT_MAX_LENGTH)
    reason: str = Field(min_length=1, max_length=SUMMARY_MAX_LENGTH)

    @field_validator("path")
    @classmethod
    def require_safe_path(cls, path: str) -> str:
        """Reject paths with control, bidirectional or zero-width characters."""
        return reject_unsafe_characters(path)

    @model_validator(mode="after")
    def require_content_to_match_action(self) -> Self:
        """Require content for create and replace, and none for delete.

        Returns:
            The validated file change.

        Raises:
            ValueError: When content and action disagree.
        """
        is_delete = self.action is PatchAction.DELETE

        if is_delete and self.content is not None:
            raise ValueError(DELETE_WITH_CONTENT_MESSAGE)

        if not is_delete and self.content is None:
            raise ValueError(WRITE_WITHOUT_CONTENT_MESSAGE)

        return self


class CheckResult(ContractModel):
    command: str
    is_passing: bool
    output_excerpt: str = Field(max_length=CHECK_OUTPUT_MAX_LENGTH)


class Patch(ContractModel):
    mode: RunMode
    group_fingerprint: str | None
    rung: GuardrailRung
    failure_cause: FailureCause = FailureCause.UNDETERMINED
    risk_tier: RiskTier
    title: str = Field(max_length=TITLE_MAX_LENGTH)
    summary: str = Field(max_length=SUMMARY_MAX_LENGTH)
    reasoning: str = Field(max_length=REASONING_MAX_LENGTH)
    agent_before: str = Field(default="", max_length=AGENT_BEHAVIOR_MAX_LENGTH)
    agent_after: str = Field(default="", max_length=AGENT_BEHAVIOR_MAX_LENGTH)
    files: tuple[PatchFile, ...] = Field(min_length=1, max_length=FILES_MAX_COUNT)
    evidence_urls: tuple[str, ...] = Field(max_length=EVIDENCE_URLS_MAX_COUNT)
    audit_check_ids: tuple[str, ...] = ()
    check_results: tuple[CheckResult, ...] = ()
    report_only_notes: tuple[str, ...] = Field(default=(), max_length=REPORT_ONLY_NOTES_MAX_COUNT)

    @field_validator("title")
    @classmethod
    def require_safe_title(cls, title: str) -> str:
        """Reject titles with control, newline, bidirectional or zero-width characters."""
        return reject_unsafe_characters(title)

    @model_validator(mode="after")
    def require_evidence_and_publishable_tier(self) -> Self:
        """Require evidence, a group for improvements and a tier that can ship.

        Returns:
            The validated patch.

        Raises:
            ValueError: When evidence, the group or the tier is not valid.
        """
        if not self.evidence_urls and not self.audit_check_ids:
            raise ValueError(PATCH_WITHOUT_EVIDENCE_MESSAGE)

        if self.mode is RunMode.IMPROVEMENT and self.group_fingerprint is None:
            raise ValueError(IMPROVEMENT_WITHOUT_GROUP_MESSAGE)

        if self.risk_tier is RiskTier.NEVER:
            raise ValueError(NEVER_TIER_PATCH_MESSAGE)

        if self.risk_tier is RiskTier.REPORT_ONLY:
            raise ValueError(REPORT_ONLY_TIER_PATCH_MESSAGE)

        return self
