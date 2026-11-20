from antibody.ai.safety.block import escape_untrusted_text
from antibody.ai.safety.evidence import render_audit, render_group
from antibody.contracts.case.schema import CaseFile


def render_case_file(case_file: CaseFile) -> str:
    """Render the case file as the user message for the engineer.

    Args:
        case_file: The group or audit, the harness files and the memory.

    Returns:
        Text the engineer can work from, with untrusted text quoted.
    """
    agents = ", ".join(agent.value for agent in case_file.supported_agents)

    harness_lines = [
        f"- {escape_untrusted_text(file.path)} ({file.kind.value})"
        for file in case_file.harness_files
    ]

    mode_lines = render_group(case_file.group) if case_file.group else []
    audit_lines = render_audit(case_file.audit) if case_file.audit else []

    return "\n".join(
        [
            f"Repository: {escape_untrusted_text(case_file.repository)}",
            f"Mode: {case_file.mode.value}",
            f"Coding agents the team uses: {agents}",
            "",
            *mode_lines,
            *audit_lines,
            "",
            "Harness files you can read with the tools:",
            *harness_lines,
        ]
    )
