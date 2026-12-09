from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.tool.enums import ToolCategory
from antibody.harness.audit.kinds import INSTRUCTION_KINDS, REVIEWER_CONFIGURATION_KINDS
from antibody.harness.audit.patterns import DECISION_LOG_PATH_PATTERN, MEMORY_REFERENCE_PATTERN
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import build_outcome, select_files, select_tools_in_category


def _evaluate_kind_exists(
    audit_input: AuditInput, kind: HarnessFileKind, passing_detail: str, failing_detail: str
) -> RuleOutcome:
    files = select_files(audit_input, frozenset({kind}))

    return build_outcome(tuple(file.path for file in files), passing_detail, failing_detail)


def evaluate_permissions_configured(audit_input: AuditInput) -> RuleOutcome:
    """Check that agent permission settings or agent ignore files exist."""
    return _evaluate_kind_exists(
        audit_input,
        HarnessFileKind.AGENT_PERMISSIONS,
        "Agent permissions or ignore files exist.",
        "No agent permission settings or ignore files were found.",
    )


def evaluate_environment_documented(audit_input: AuditInput) -> RuleOutcome:
    """Check that a setup script or an environment example exists."""
    return _evaluate_kind_exists(
        audit_input,
        HarnessFileKind.ENVIRONMENT_SETUP,
        "Environment setup is documented for agents.",
        "No cloud agent setup script or .env.example was found.",
    )


def evaluate_memory_exists(audit_input: AuditInput) -> RuleOutcome:
    """Check that the Antibody memory file exists."""
    return _evaluate_kind_exists(
        audit_input,
        HarnessFileKind.MEMORY,
        "The memory file exists.",
        "No .antibody/memory.md was found.",
    )


def evaluate_reviewer_configured(audit_input: AuditInput) -> RuleOutcome:
    """Check that every detected reviewer bot has its configuration file."""
    reviewers = select_tools_in_category(audit_input, ToolCategory.REVIEWER)
    present_kinds = {file.kind for file in audit_input.harness_files}
    missing = tuple(
        tool.name.value
        for tool in reviewers
        if REVIEWER_CONFIGURATION_KINDS[tool.name] not in present_kinds
    )

    if not reviewers:
        return RuleOutcome(
            is_passing=True, detail="No reviewer bot detected, nothing to configure."
        )

    if missing:
        return RuleOutcome(
            is_passing=False, detail=f"No configuration file for: {', '.join(missing)}."
        )

    return RuleOutcome(
        is_passing=True,
        detail="Every detected reviewer bot has a configuration file.",
        evidence_paths=tuple(tool.evidence_path for tool in reviewers),
    )


def evaluate_shared_memory_referenced(audit_input: AuditInput) -> RuleOutcome:
    """Check that agents are pointed to the memory file or that a decision log exists."""
    instruction_files = select_files(audit_input, INSTRUCTION_KINDS)
    referencing_paths = tuple(
        file.path for file in instruction_files if MEMORY_REFERENCE_PATTERN.search(file.content)
    )
    decision_log_paths = tuple(
        path for path in audit_input.repository_paths if DECISION_LOG_PATH_PATTERN.search(path)
    )

    return build_outcome(
        referencing_paths + decision_log_paths,
        "Agents are pointed to a shared memory or a decision log.",
        "No instruction file points to .antibody/memory.md and no decision log (adr or"
        " decisions folder) exists, so agents repeat decisions the team already made.",
    )
