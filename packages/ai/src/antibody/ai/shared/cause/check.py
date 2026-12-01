from antibody.ai.shared.cause.table import CAUSE_RULES
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung


def find_cause_contradiction(failure_cause: FailureCause, rung: GuardrailRung) -> str | None:
    """Find the fixed sentence that says a rung cannot fix a failure cause.

    Args:
        failure_cause: Why coding agents keep failing, as the engineer declared it.
        rung: The strongest rung of the guardrail ladder the patch uses.

    Returns:
        The fixed reason when the rung contradicts the cause, or None when it is allowed.
    """
    rule = CAUSE_RULES.get(failure_cause)

    if rule is None or rung in rule.allowed_rungs:
        return None

    return rule.contradiction_reason
