from antibody.ai.engineer.limits import PREFIX_HARNESS_PATHS_MAX_COUNT
from antibody.ai.engineer.seed import render_seed
from antibody.ai.shared.safety.block import escape_untrusted_text
from antibody.ai.shared.safety.evidence import render_audit, render_group
from antibody.contracts.case.schema import CaseFile


def render_case_prefix(case_file: CaseFile) -> str:
    """Render the part of the user message that is the same for every case of a repository.

    It comes first so provider prompt caching reuses it across cases.

    Args:
        case_file: The case file whose repository facts are rendered.

    Returns:
        The repository, the coding agents and the harness files.
    """
    agents = ", ".join(agent.value for agent in case_file.supported_agents)

    shown_files = case_file.harness_files[:PREFIX_HARNESS_PATHS_MAX_COUNT]
    hidden_count = len(case_file.harness_files) - len(shown_files)

    harness_lines = [
        f"- {escape_untrusted_text(file.path)} ({file.kind.value})" for file in shown_files
    ]

    if hidden_count > 0:
        harness_lines.append(f"- {hidden_count} more, see list_harness")

    return "\n".join(
        [
            f"Repository: {escape_untrusted_text(case_file.repository)}",
            f"Coding agents the team uses: {agents}",
            "",
            "Harness files you can read with the tools:",
            *harness_lines,
        ]
    )


def render_agent_setup(case_file: CaseFile) -> list[str]:
    """Render the instruction to set up the entry points of every coding agent the team uses."""
    agents = ", ".join(agent.value for agent in case_file.supported_agents)

    return [
        "",
        (
            f"Set up each coding agent the team uses ({agents}): its entry points must exist "
            "and point at the shared instructions."
        ),
    ]


def render_case_file(case_file: CaseFile) -> str:
    """Render the case file as the user message for the engineer.

    Args:
        case_file: The group or audit, the harness files and the memory.

    Returns:
        The stable prefix first, then the evidence of this case, with untrusted text quoted.
    """
    mode_lines = render_group(case_file.group) if case_file.group else []
    audit_lines = render_audit(case_file.audit) if case_file.audit else []
    agent_lines = render_agent_setup(case_file) if case_file.audit else []

    return "\n".join(
        [
            render_case_prefix(case_file),
            "",
            f"Mode: {case_file.mode.value}",
            *mode_lines,
            *audit_lines,
            *agent_lines,
            "",
            *render_seed(case_file),
        ]
    )
