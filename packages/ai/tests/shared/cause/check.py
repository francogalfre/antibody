import pytest

from antibody.ai.shared.cause.check import find_cause_contradiction
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung

PROSE_RUNGS = (GuardrailRung.SCOPED_INSTRUCTION, GuardrailRung.REVIEWER_CONFIGURATION)
ENFORCEMENT_RUNGS = (
    GuardrailRung.TYPE_OR_STRUCTURE,
    GuardrailRung.LINT_RULE,
    GuardrailRung.VERIFICATION,
    GuardrailRung.HOOK_OR_CI,
)


@pytest.mark.parametrize("rung", PROSE_RUNGS)
def test_an_ignored_instruction_is_never_fixed_with_more_prose(rung: GuardrailRung) -> None:
    assert find_cause_contradiction(FailureCause.IGNORED_INSTRUCTION, rung) is not None


@pytest.mark.parametrize("rung", ENFORCEMENT_RUNGS)
def test_an_ignored_instruction_may_climb_to_enforcement(rung: GuardrailRung) -> None:
    assert find_cause_contradiction(FailureCause.IGNORED_INSTRUCTION, rung) is None


def test_conflicting_instructions_prefer_deleting() -> None:
    conflicting = FailureCause.CONFLICTING_INSTRUCTIONS

    assert find_cause_contradiction(conflicting, GuardrailRung.DELETE) is None
    assert find_cause_contradiction(conflicting, GuardrailRung.LINT_RULE) is not None


def test_missing_verification_needs_a_check_or_a_hook() -> None:
    missing = FailureCause.MISSING_VERIFICATION

    assert find_cause_contradiction(missing, GuardrailRung.HOOK_OR_CI) is None
    assert find_cause_contradiction(missing, GuardrailRung.SCOPED_INSTRUCTION) is not None


@pytest.mark.parametrize("rung", list(GuardrailRung))
def test_a_product_code_cause_allows_no_rung(rung: GuardrailRung) -> None:
    assert find_cause_contradiction(FailureCause.PRODUCT_CODE, rung) is not None


@pytest.mark.parametrize("cause", [FailureCause.MISSING_CONVENTION, FailureCause.UNDETERMINED])
def test_open_causes_allow_every_rung(cause: FailureCause) -> None:
    assert all(find_cause_contradiction(cause, rung) is None for rung in GuardrailRung)
