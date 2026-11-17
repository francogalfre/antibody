from typing import Self

from pydantic import Field, model_validator

from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.enums import FixKind, PatchAction
from antibody.contracts.patch.limits import TITLE_MAX_LENGTH
from antibody.contracts.patch.messages import (
    DELETE_WITH_CONTENT_MESSAGE,
    WRITE_WITHOUT_CONTENT_MESSAGE,
)


class PatchFile(ContractModel):
    path: str
    action: PatchAction
    content: str | None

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
    summary: str
    files: tuple[PatchFile, ...] = Field(min_length=1)
    evidence_urls: tuple[str, ...] = Field(min_length=1)
