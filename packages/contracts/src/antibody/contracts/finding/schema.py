"""Models for one recurring-problem signal. Holds no collection logic."""

from enum import StrEnum

from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN


class FindingSource(StrEnum):
    """Who produced a finding."""

    CODERABBIT = "coderabbit"
    GREPTILE = "greptile"
    COPILOT = "copilot"
    BOT = "bot"
    HUMAN = "human"
    CI = "ci"


class FindingOrigin(StrEnum):
    """Where on GitHub a finding was read from."""

    REVIEW_THREAD = "review_thread"
    REVIEW = "review"
    ISSUE_COMMENT = "issue_comment"
    CHECK_ANNOTATION = "check_annotation"


class Finding(ContractModel):
    """One review comment or CI failure."""

    id: str
    source: FindingSource
    origin: FindingOrigin
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    pull_request_number: int = Field(ge=1)
    author_login: str
    body: str
    path: str | None
    line: int | None = Field(ge=1)
    url: str
    created_at: AwareDatetime
