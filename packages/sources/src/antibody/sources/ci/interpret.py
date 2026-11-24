from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Interpretation
from antibody.contracts.harness.enums import HarnessLayer
from antibody.sources.ci.patterns import RULE_IDENTIFIER_PATTERN, TYPE_ERROR_PATTERN
from antibody.sources.interpret.problem import build_problem

CI_FAILURE_SEVERITY = Severity.HIGH


def interpret_check_failure_body(body: str) -> Interpretation | None:
    """Read the rule identifier of a failed check annotation.

    A failed check blocks the merge, so every interpreted failure is high severity.

    Args:
        body: The annotation title and message, as built from the check run.

    Returns:
        The interpretation, or None when the first line carries no rule identifier.
    """
    first_line = body.strip().splitlines()[0] if body.strip() else ""

    if RULE_IDENTIFIER_PATTERN.search(first_line) is None:
        return None

    problem = build_problem(first_line)

    if problem is None:
        return None

    is_type_error = TYPE_ERROR_PATTERN.search(first_line) is not None
    layer = HarnessLayer.TYPES_AND_STRUCTURE if is_type_error else HarnessLayer.LINT_AND_FORMAT

    return Interpretation(problem=problem, severity=CI_FAILURE_SEVERITY, suggested_layer=layer)
