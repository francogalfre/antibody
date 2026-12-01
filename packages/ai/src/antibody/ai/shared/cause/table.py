from antibody.ai.shared.cause.messages import (
    CONFLICTING_INSTRUCTIONS_REASON,
    IGNORED_INSTRUCTION_REASON,
    MISPLACED_INSTRUCTION_REASON,
    MISSING_VERIFICATION_REASON,
    NEEDS_ENFORCEMENT_REASON,
    PRODUCT_CODE_REASON,
)
from antibody.ai.shared.cause.schema import CauseRule
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung

ENFORCEMENT_RUNGS = frozenset(
    {
        GuardrailRung.TYPE_OR_STRUCTURE,
        GuardrailRung.LINT_RULE,
        GuardrailRung.VERIFICATION,
        GuardrailRung.HOOK_OR_CI,
    }
)

CAUSE_RULES: dict[FailureCause, CauseRule] = {
    FailureCause.IGNORED_INSTRUCTION: CauseRule(ENFORCEMENT_RUNGS, IGNORED_INSTRUCTION_REASON),
    FailureCause.NEEDS_ENFORCEMENT: CauseRule(ENFORCEMENT_RUNGS, NEEDS_ENFORCEMENT_REASON),
    FailureCause.MISSING_VERIFICATION: CauseRule(
        frozenset({GuardrailRung.VERIFICATION, GuardrailRung.HOOK_OR_CI}),
        MISSING_VERIFICATION_REASON,
    ),
    FailureCause.MISPLACED_INSTRUCTION: CauseRule(
        frozenset(
            {
                GuardrailRung.SCOPED_INSTRUCTION,
                GuardrailRung.REPOSITORY_SKILL,
                GuardrailRung.DELETE,
            }
        ),
        MISPLACED_INSTRUCTION_REASON,
    ),
    FailureCause.CONFLICTING_INSTRUCTIONS: CauseRule(
        frozenset({GuardrailRung.DELETE, GuardrailRung.SCOPED_INSTRUCTION}),
        CONFLICTING_INSTRUCTIONS_REASON,
    ),
    FailureCause.PRODUCT_CODE: CauseRule(frozenset(), PRODUCT_CODE_REASON),
}
