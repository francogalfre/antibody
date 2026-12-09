from antibody.ai.engineer.limits import SEED_FILE_MAX_CHARACTERS, SEED_FILES_MAX_COUNT
from antibody.ai.engineer.messages import ALLOWLIST_TEXT, SEED_HEADING
from antibody.ai.shared.safety.block import render_untrusted_block
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.harness.schema import HarnessFile


def pick_seed_files(case_file: CaseFile) -> tuple[HarnessFile, ...]:
    """Pick the harness files the engineer most likely edits.

    Args:
        case_file: The case with its group coverage and harness files.

    Returns:
        The files that best cover the group, or the first harness files for an audit.
    """
    files_by_path = {file.path: file for file in case_file.harness_files}

    if case_file.group is None or not case_file.group.harness_coverage:
        return case_file.harness_files[:SEED_FILES_MAX_COUNT]

    covered_paths = [coverage.path for coverage in case_file.group.harness_coverage]
    covered_files = [files_by_path[path] for path in covered_paths if path in files_by_path]

    return tuple(covered_files[:SEED_FILES_MAX_COUNT])


def render_seed(case_file: CaseFile) -> list[str]:
    """Render the seeded files and the allowlist, so the engineer needs few reads.

    Args:
        case_file: The case to seed.

    Returns:
        Lines with the current content of the chosen files in quoted blocks, then the allowlist.
    """
    seed_files = pick_seed_files(case_file)
    blocks = [
        render_untrusted_block("file", file.path, file.content[:SEED_FILE_MAX_CHARACTERS])
        for file in seed_files
    ]

    heading = [SEED_HEADING, *blocks, ""] if blocks else []

    return [*heading, ALLOWLIST_TEXT]
