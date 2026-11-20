from enum import StrEnum


class TrialAgent(StrEnum):
    CLAUDE_CODE = "claude_code"
    CODEX = "codex"


class JudgeMethod(StrEnum):
    LINT_RULE = "lint_rule"
    TEST = "test"
    MODEL = "model"
    UNDETERMINED = "undetermined"
