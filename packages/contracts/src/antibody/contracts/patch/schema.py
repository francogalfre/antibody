"""Models for the file changes the agent proposes."""

from enum import StrEnum
from typing import Self

from pydantic import Field, model_validator

from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.limits import TITLE_MAX_LENGTH
from antibody.contracts.patch.messages import (
    DELETE_WITH_CONTENT_MESSAGE,
    WRITE_WITHOUT_CONTENT_MESSAGE,
)


class PatchAction(StrEnum):
    """What a patch does to one file."""

    CREATE = "create"
    REPLACE = "replace"
    DELETE = "delete"


class FixKind(StrEnum):
    """The kind of harness improvement a patch makes."""

    EDIT_RULE = "edit_rule"
    ADD_SCOPED_RULE = "add_scoped_rule"
    INSTALL_SKILL = "install_skill"
    WRITE_SKILL = "write_skill"
    TUNE_REVIEWER = "tune_reviewer"
    DELETE_RULE = "delete_rule"


class PatchFile(ContractModel):
    """One file change inside a patch."""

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
    """A proposed harness improvement for one group."""

    group_fingerprint: str
    fix_kind: FixKind
    title: str = Field(max_length=TITLE_MAX_LENGTH)
    summary: str
    files: tuple[PatchFile, ...] = Field(min_length=1)
    evidence_urls: tuple[str, ...] = Field(min_length=1)
