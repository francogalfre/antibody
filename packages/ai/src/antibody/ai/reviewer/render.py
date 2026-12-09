from antibody.ai.reviewer.excerpt import render_excerpts
from antibody.ai.reviewer.limits import (
    LAYOUT_OVERHEAD_CHARACTERS,
    REVIEW_HARNESS_PATHS_MAX_COUNT,
    REVIEW_INPUT_MAX_CHARACTERS,
    REVIEW_MEMORY_MAX_CHARACTERS,
)
from antibody.ai.reviewer.schema import CitedFile
from antibody.ai.reviewer.truncate import truncate_text
from antibody.ai.shared.safety.block import escape_untrusted_text, render_untrusted_block
from antibody.ai.shared.safety.evidence import render_audit, render_group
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


def render_harness_paths(case_file: CaseFile) -> list[str]:
    """List the harness paths, capped, so the reviewer knows what exists without reading it.

    Args:
        case_file: The case file holding the harness files.

    Returns:
        One line per shown path, then a line counting the hidden ones.
    """
    shown_files = case_file.harness_files[:REVIEW_HARNESS_PATHS_MAX_COUNT]
    hidden_count = len(case_file.harness_files) - len(shown_files)

    lines = [f"- {escape_untrusted_text(file.path)} ({file.kind.value})" for file in shown_files]

    if hidden_count > 0:
        lines.append(f"- {hidden_count} more")

    return lines


def render_review_prefix(case_file: CaseFile) -> str:
    """Render the part of the review message that is the same for every case of a repository.

    It comes first so provider prompt caching reuses it across cases.

    Args:
        case_file: The case file holding the harness files and the memory.

    Returns:
        The capped list of harness paths and the bounded repository memory.
    """
    memory_text = truncate_text(
        "\n".join(render_memory(case_file)), REVIEW_MEMORY_MAX_CHARACTERS, "memory"
    )

    return "\n".join(
        [
            "Existing harness files (paths only):",
            *render_harness_paths(case_file),
            "",
            "Repository memory:",
            memory_text,
        ]
    )


def render_cited_files(cited_files: tuple[CitedFile, ...]) -> list[str]:
    """Render the repository code around the cited paths as quoted blocks.

    Args:
        cited_files: The excerpts of the files the findings cite.

    Returns:
        One block per cited file.
    """
    return [render_untrusted_block("cited_code", file.path, file.excerpt) for file in cited_files]


def render_review_request(
    case_file: CaseFile, patch: Patch, cited_files: tuple[CitedFile, ...] = ()
) -> str:
    """Render the user message for the reviewer, never longer than the input limit.

    The patch is always whole. When the rest does not fit around it, the end of the rest is cut.

    Args:
        case_file: The evidence the patch must address, with the memory.
        patch: The proposed patch.
        cited_files: Excerpts of the repository code the findings cite.

    Returns:
        The stable prefix, the evidence, the cited code, excerpts of the harness files that
        matter, then the patch.
    """
    patch_json = escape_untrusted_text(patch.model_dump_json(indent=2))
    patch_block = f"<proposed_patch>\n{patch_json}\n</proposed_patch>"

    context = "\n".join(
        [
            render_review_prefix(case_file),
            "",
            *render_evidence(case_file),
            "",
            *render_cited_files(cited_files),
            "",
            *render_excerpts(case_file, patch),
        ]
    )
    context_limit = REVIEW_INPUT_MAX_CHARACTERS - len(patch_block) - LAYOUT_OVERHEAD_CHARACTERS

    return f"{truncate_text(context, context_limit, 'context')}\n\n{patch_block}"
