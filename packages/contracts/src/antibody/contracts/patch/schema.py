from typing import Self

from pydantic import Field, model_validator

from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.enums import FixKind, PatchAction
from antibody.contracts.patch.limits import (
    EVIDENCE_URLS_MAX_COUNT,
    FILE_CONTENT_MAX_LENGTH,
    FILE_PATH_MAX_LENGTH,
    FILE_PATH_MIN_LENGTH,
    FILES_MAX_COUNT,
    SUMMARY_MAX_LENGTH,
    TITLE_MAX_LENGTH,
)
from antibody.contracts.patch.messages import (
    DELETE_WITH_CONTENT_MESSAGE,
    WRITE_WITHOUT_CONTENT_MESSAGE,
)


class PatchFile(ContractModel):
    path: str = Field(min_length=FILE_PATH_MIN_LENGTH, max_length=FILE_PATH_MAX_LENGTH)
    action: PatchAction
    content: str | None = Field(max_length=FILE_CONTENT_MAX_LENGTH)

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


class Patch(ContractModel):
    group_fingerprint: str
    fix_kind: FixKind
    title: str = Field(max_length=TITLE_MAX_LENGTH)
    summary: str = Field(max_length=SUMMARY_MAX_LENGTH)
    files: tuple[PatchFile, ...] = Field(min_length=1, max_length=FILES_MAX_COUNT)
    evidence_urls: tuple[str, ...] = Field(min_length=1, max_length=EVIDENCE_URLS_MAX_COUNT)
