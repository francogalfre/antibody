from enum import StrEnum


class FailureCause(StrEnum):
    MISSING_CONVENTION = "missing_convention"
    IGNORED_INSTRUCTION = "ignored_instruction"
    MISPLACED_INSTRUCTION = "misplaced_instruction"
    CONFLICTING_INSTRUCTIONS = "conflicting_instructions"
    MISSING_VERIFICATION = "missing_verification"
    NEEDS_ENFORCEMENT = "needs_enforcement"
    PRODUCT_CODE = "product_code"
    UNDETERMINED = "undetermined"
