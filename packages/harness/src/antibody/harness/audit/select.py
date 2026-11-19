from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.contracts.tool.schema import DetectedTool
from antibody.harness.audit.limits import EVIDENCE_PATH_LIMIT
from antibody.harness.audit.schema import AuditInput, RuleOutcome


def select_files(
    audit_input: AuditInput, kinds: frozenset[HarnessFileKind]
) -> tuple[HarnessFile, ...]:
    """Pick the harness files whose kind is in a set."""
    return tuple(file for file in audit_input.harness_files if file.kind in kinds)


def select_tools(audit_input: AuditInput, names: frozenset[ToolName]) -> tuple[DetectedTool, ...]:
    """Pick the detected tools whose name is in a set."""
    return tuple(tool for tool in audit_input.detected_tools if tool.name in names)


def select_tools_in_category(
    audit_input: AuditInput, category: ToolCategory
) -> tuple[DetectedTool, ...]:
    """Pick the detected tools of one category."""
    return tuple(tool for tool in audit_input.detected_tools if tool.category == category)


def build_outcome(
    evidence_paths: tuple[str, ...], passing_detail: str, failing_detail: str
) -> RuleOutcome:
    """Build an outcome that passes exactly when there is evidence.

    Args:
        evidence_paths: Paths that prove the rule, empty when the rule fails.
        passing_detail: Detail shown when the rule passes.
        failing_detail: Detail shown when the rule fails.

    Returns:
        The outcome, with the evidence capped to the evidence limit.
    """
    return RuleOutcome(
        is_passing=len(evidence_paths) > 0,
        detail=passing_detail if evidence_paths else failing_detail,
        evidence_paths=evidence_paths[:EVIDENCE_PATH_LIMIT],
    )
