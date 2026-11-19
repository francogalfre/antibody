from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.harness.audit.evaluate import evaluate_rule
from antibody.harness.audit.rules import RULES
from antibody.harness.audit.schema import AuditInput, AuditRule
from antibody.harness.audit.score import calculate_score


def _build_check(rule: AuditRule, audit_input: AuditInput) -> AuditCheck:
    outcome = evaluate_rule(rule, audit_input)

    return AuditCheck(
        id=rule.id,
        layer=rule.layer,
        title=rule.title,
        is_passing=outcome.is_passing,
        detail=outcome.detail,
        evidence_paths=outcome.evidence_paths,
    )


def build_harness_audit(audit_input: AuditInput) -> HarnessAudit:
    """Audit a repository's harness against the rules of a healthy one.

    Args:
        audit_input: Repository name, checkout, harness inventory and detected tools.

    Returns:
        The audit with one check per rule and a score from 0 to 100.
    """
    checks = tuple(_build_check(rule, audit_input) for rule in RULES)

    return HarnessAudit(
        repository=audit_input.repository,
        detected_tools=audit_input.detected_tools,
        harness_paths=tuple(sorted(file.path for file in audit_input.harness_files)),
        checks=checks,
        score=calculate_score(checks),
    )
