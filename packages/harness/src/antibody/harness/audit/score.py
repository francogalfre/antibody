from antibody.contracts.audit.schema import AuditCheck
from antibody.harness.audit.limits import MAXIMUM_SCORE
from antibody.harness.audit.rules import RULES


def calculate_score(checks: tuple[AuditCheck, ...]) -> int:
    """Turn the checks into a score from 0 to 100.

    Each rule has a weight and the weights sum to 100, so the score is the total
    weight of the passing checks.

    Args:
        checks: One check per rule.

    Returns:
        The score, rounded to a whole number.
    """
    weights = {rule.id: rule.weight for rule in RULES}
    passing_weight = sum(weights[check.id] for check in checks if check.is_passing)
    total_weight = sum(weights.values())

    return round(MAXIMUM_SCORE * passing_weight / total_weight)
