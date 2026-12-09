from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.harness.audit.evaluate import evaluate_rule
from antibody.harness.audit.rules import RULES
from antibody.harness.audit.schema import AuditInput, AuditRule
from antibody.harness.audit.score import calculate_score
from antibody.harness.exclusion.check import is_path_excluded
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.harness.language.detect import detect_languages_from_paths


def _build_check(rule: AuditRule, audit_input: AuditInput) -> AuditCheck:
    outcome = evaluate_rule(rule, audit_input)
    known_paths = set(audit_input.repository_paths)
    evidence_paths = tuple(path for path in outcome.evidence_paths if path in known_paths)

    return AuditCheck(
        id=rule.id,
        layer=rule.layer,
        title=rule.title,
        is_passing=outcome.is_passing,
        detail=outcome.detail,
        evidence_paths=evidence_paths,
    )


def _resolve_audit_input(audit_input: AuditInput) -> AuditInput:
    repository_paths = audit_input.repository_paths or tuple(
        list_relative_file_paths(audit_input.checkout_directory)
    )
    kept_paths = tuple(path for path in repository_paths if not is_path_excluded(path))
    languages = audit_input.languages or detect_languages_from_paths(kept_paths)

    return audit_input.model_copy(
        update={
            "repository_paths": kept_paths,
            "languages": languages,
            "harness_files": tuple(
                file for file in audit_input.harness_files if not is_path_excluded(file.path)
            ),
            "detected_tools": tuple(
                tool
                for tool in audit_input.detected_tools
                if not is_path_excluded(tool.evidence_path)
            ),
        }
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
        detected_tools=resolved_input.detected_tools,
        harness_paths=tuple(sorted(file.path for file in resolved_input.harness_files)),
        checks=checks,
        score=calculate_score(checks),
    )
