from antibody.ai.safety.block import escape_untrusted_text, render_untrusted_block
from antibody.ai.safety.evidence import render_audit, render_group
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch


def render_memory(case_file: CaseFile) -> list[str]:
    """Render the repository memory as quoted blocks.

    Args:
        case_file: The case file holding the memory.

    Returns:
        One block per memory section.
    """
    return [
        render_untrusted_block("memory_section", section.name.value, "\n".join(section.lines))
        for section in case_file.memory.sections
    ]


def render_evidence(case_file: CaseFile) -> list[str]:
    """Render the group or the audit the patch must address.

    Args:
        case_file: The case file of the run.

    Returns:
        Lines for whichever of the group and the audit the case file holds.
    """
    group_lines = render_group(case_file.group) if case_file.group else []
    audit_lines = render_audit(case_file.audit) if case_file.audit else []

    return [*group_lines, *audit_lines]


def render_review_prefix(case_file: CaseFile) -> str:
    """Render the part of the review message that is the same for every case of a repository.

    It comes first so provider prompt caching reuses it across cases.

    Args:
        case_file: The case file holding the harness files and the memory.

    Returns:
        The existing harness files and the repository memory.
    """
    harness_blocks = [
        render_untrusted_block("harness_file", file.path, file.content)
        for file in case_file.harness_files
    ]

    return "\n".join(
        [
            "Existing harness files:",
            *harness_blocks,
            "",
            "Repository memory:",
            *render_memory(case_file),
        ]
    )


def render_review_request(case_file: CaseFile, patch: Patch) -> str:
    """Render the user message for the reviewer.

    Args:
        case_file: The evidence the patch must address, with the memory.
        patch: The proposed patch.

    Returns:
        The stable prefix first, then the evidence and the patch of this case.
    """
    patch_json = escape_untrusted_text(patch.model_dump_json(indent=2))

    return "\n".join(
        [
            render_review_prefix(case_file),
            "",
            *render_evidence(case_file),
            "",
            f"<proposed_patch>\n{patch_json}\n</proposed_patch>",
        ]
    )
