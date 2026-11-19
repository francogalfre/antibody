from enum import StrEnum


class FindingSource(StrEnum):
    CODERABBIT = "coderabbit"
    GREPTILE = "greptile"
    COPILOT = "copilot"
    BOT = "bot"
    HUMAN = "human"
    CI = "ci"


class FindingOrigin(StrEnum):
    REVIEW_THREAD = "review_thread"
    REVIEW = "review"
    ISSUE_COMMENT = "issue_comment"
    CHECK_ANNOTATION = "check_annotation"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
