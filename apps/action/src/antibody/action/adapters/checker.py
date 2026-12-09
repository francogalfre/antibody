from antibody.action.adapters.limits import CHECKS_NOT_EXECUTED_REASON
from antibody.ai.engineer.enums import CheckKind
from antibody.ai.engineer.schema import CheckOutcome


class RefusingCheckRunner:
    is_available = False

    def run_check(self, check_kind: CheckKind) -> CheckOutcome:
        """Refuse the check: this job holds the model key and never runs repository code."""
        reason = CHECKS_NOT_EXECUTED_REASON.format(check_kind=check_kind.value)

        return CheckOutcome(result=None, refusal_reason=reason)
