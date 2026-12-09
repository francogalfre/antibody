from enum import StrEnum


class PatchAction(StrEnum):
    CREATE = "create"
    REPLACE = "replace"
    DELETE = "delete"


class GuardrailRung(StrEnum):
    TYPE_OR_STRUCTURE = "type_or_structure"
    LINT_RULE = "lint_rule"
    VERIFICATION = "verification"
    HOOK_OR_CI = "hook_or_ci"
    REPOSITORY_SKILL = "repository_skill"
    SCOPED_INSTRUCTION = "scoped_instruction"
    REVIEWER_CONFIGURATION = "reviewer_configuration"
    DELETE = "delete"


class RunMode(StrEnum):
    INITIAL_VACCINE = "initial_vaccine"
    IMPROVEMENT = "improvement"
    UPKEEP = "upkeep"
