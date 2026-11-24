from antibody.contracts.tool.enums import ToolCategory
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import build_outcome, select_tools_in_category


def evaluate_structural_rules(audit_input: AuditInput) -> RuleOutcome:
    """Check that a structural rule engine (Semgrep or ast-grep) is configured."""
    tools = select_tools_in_category(audit_input, ToolCategory.STRUCTURAL_SEARCH)

    return build_outcome(
        tuple(tool.evidence_path for tool in tools),
        "A structural rule engine is configured.",
        "No Semgrep or ast-grep configuration was found. A pattern reviewers keep flagging"
        " needs one to become a rule in any language.",
    )
