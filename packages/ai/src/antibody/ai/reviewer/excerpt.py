from antibody.ai.reviewer.limits import (
    REVIEW_EXCERPT_FILES_MAX_COUNT,
    REVIEW_EXCERPT_MAX_CHARACTERS,
)
from antibody.ai.reviewer.truncate import truncate_text
from antibody.ai.shared.safety.block import render_untrusted_block
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch


def list_excerpt_paths(case_file: CaseFile, patch: Patch) -> tuple[str, ...]:
    """List the paths worth quoting: the files the patch touches, then the ones coverage matched.

    Args:
        case_file: The case file holding the group and its harness coverage.
        patch: The proposed patch.

    Returns:
        Distinct paths, in priority order, capped at the excerpt file limit.
    """
    group = case_file.group
    coverage_paths = [item.path for item in group.harness_coverage] if group else []
    wanted_paths = [file.path for file in patch.files] + coverage_paths
    existing_paths = {file.path for file in case_file.harness_files}

    distinct_paths = dict.fromkeys(path for path in wanted_paths if path in existing_paths)

    return tuple(distinct_paths)[:REVIEW_EXCERPT_FILES_MAX_COUNT]


def render_excerpts(case_file: CaseFile, patch: Patch) -> list[str]:
    """Render a short excerpt of each existing harness file the review needs.

    Args:
        case_file: The case file holding the harness files.
        patch: The proposed patch.

    Returns:
        One quoted block per file, each cut to the excerpt limit.
    """
    contents = {file.path: file.content for file in case_file.harness_files}

    return [
        render_untrusted_block(
            "harness_file",
            path,
            truncate_text(contents[path], REVIEW_EXCERPT_MAX_CHARACTERS, "harness_excerpt"),
        )
        for path in list_excerpt_paths(case_file, patch)
    ]
