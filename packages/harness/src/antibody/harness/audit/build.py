from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.harness.audit.evaluate import evaluate_rule
from antibody.harness.audit.rules import RULES
from antibody.harness.audit.schema import AuditInput, AuditRule
from antibody.harness.audit.score import calculate_score
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.harness.language.detect import detect_languages_from_paths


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


def _resolve_audit_input(audit_input: AuditInput) -> AuditInput:
    repository_paths = audit_input.repository_paths or tuple(
        list_relative_file_paths(audit_input.checkout_directory)
    )
    languages = audit_input.languages or detect_languages_from_paths(repository_paths)

    return audit_input.model_copy(
        update={"repository_paths": repository_paths, "languages": languages}
    )


def build_harness_audit(audit_input: AuditInput) -> HarnessAudit:
    """Audit a repository's harness against the rules of a healthy one.

    Args:
        audit_input: Repository name, checkout, harness inventory and detected tools.
            Languages and repository paths are detected from the checkout when empty.

    Returns:
        The audit with one check per rule and a score from 0 to 100.
    """
    resolved_input = _resolve_audit_input(audit_input)
    checks = tuple(_build_check(rule, resolved_input) for rule in RULES)

    return HarnessAudit(
        repository=audit_input.repository,
        detected_tools=audit_input.detected_tools,
        harness_paths=tuple(sorted(file.path for file in audit_input.harness_files)),
        checks=checks,
        score=calculate_score(checks),
    )
