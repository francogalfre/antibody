from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung

RUNG_DESCRIPTIONS: dict[GuardrailRung, str] = {
    GuardrailRung.TYPE_OR_STRUCTURE: "a type or a code structure, so the mistake cannot compile",
    GuardrailRung.LINT_RULE: "a lint rule, so a tool flags the mistake automatically",
    GuardrailRung.VERIFICATION: "a verification step, so wrong work is caught when it is checked",
    GuardrailRung.HOOK_OR_CI: "a git hook or a CI check, so the mistake cannot be merged",
    GuardrailRung.REPOSITORY_SKILL: "a repository skill, a short playbook agents load when needed",
    GuardrailRung.SCOPED_INSTRUCTION: "a short instruction placed next to the code it is about",
    GuardrailRung.REVIEWER_CONFIGURATION: "a setting of the review bot, so it stops raising this",
    GuardrailRung.DELETE: "removing an instruction that was stale or in the way",
}
CAUSE_DESCRIPTIONS: dict[FailureCause, str] = {
    FailureCause.MISSING_CONVENTION: "no instruction said this yet, so agents had to guess.",
    FailureCause.IGNORED_INSTRUCTION: (
        "an instruction already exists but agents did not follow it, so a check must enforce it."
    ),
    FailureCause.MISPLACED_INSTRUCTION: (
        "the instruction exists but sits too far from the code it is about."
    ),
    FailureCause.CONFLICTING_INSTRUCTIONS: "two instructions disagree, so agents pick one.",
    FailureCause.MISSING_VERIFICATION: "agents had no way to tell that their work was wrong.",
    FailureCause.NEEDS_ENFORCEMENT: "the rule is clear and a machine can check it.",
    FailureCause.PRODUCT_CODE: "only a change to the product code can fix it.",
    FailureCause.UNDETERMINED: "the evidence does not say why agents keep getting it wrong.",
}
