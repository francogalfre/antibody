from collections.abc import Iterable

from antibody.contracts.tool.enums import ToolName
from antibody.harness.language.registry import COMPILED_MARKER_PATTERNS


def detect_tools_from_markers(relative_paths: Iterable[str]) -> dict[ToolName, str]:
    """Find tools whose marker files exist.

    Args:
        relative_paths: Paths relative to the repository root, with forward slashes.

    Returns:
        For each detected tool, the first marker path that proves it, in the order given.
    """
    evidence_paths: dict[ToolName, str] = {}

    for relative_path in relative_paths:
        for tool_name, pattern in COMPILED_MARKER_PATTERNS:
            if tool_name not in evidence_paths and pattern.fullmatch(relative_path):
                evidence_paths[tool_name] = relative_path

    return evidence_paths
