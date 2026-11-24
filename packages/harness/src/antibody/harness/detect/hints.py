from collections.abc import Iterable
from pathlib import Path

from antibody.contracts.tool.enums import ToolName
from antibody.harness.detect.limits import MAXIMUM_HINT_MANIFESTS_READ
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.language.registry import COMPILED_MANIFEST_HINTS


def detect_tools_from_manifest_hints(
    checkout_directory: Path, relative_paths: Iterable[str]
) -> dict[ToolName, str]:
    """Find tools named inside manifests and config files of any language.

    Reads at most a fixed number of files so a huge monorepo stays cheap.

    Args:
        checkout_directory: Directory the repository is checked out in.
        relative_paths: Paths relative to the repository root, with forward slashes.

    Returns:
        For each detected tool, the first file whose text names it.
    """
    evidence_paths: dict[ToolName, str] = {}
    files_read = 0

    for relative_path in relative_paths:
        matching_hints = [
            (tool_name, text_pattern)
            for tool_name, manifest_pattern, text_pattern in COMPILED_MANIFEST_HINTS
            if manifest_pattern.fullmatch(relative_path)
        ]

        if not matching_hints:
            continue

        if files_read >= MAXIMUM_HINT_MANIFESTS_READ:
            break

        files_read += 1
        text = read_regular_text_file(checkout_directory, relative_path)

        if text is None:
            continue

        for tool_name, text_pattern in matching_hints:
            if text_pattern.search(text):
                evidence_paths.setdefault(tool_name, relative_path)

    return evidence_paths
