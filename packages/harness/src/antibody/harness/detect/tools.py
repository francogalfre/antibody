from pathlib import Path

from antibody.contracts.tool.schema import DetectedTool
from antibody.harness.detect.dependencies import detect_tools_from_manifests
from antibody.harness.detect.hints import detect_tools_from_manifest_hints
from antibody.harness.detect.markers import detect_tools_from_markers
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.harness.language.registry import CATEGORY_BY_TOOL


def detect_tools(checkout_directory: Path) -> tuple[DetectedTool, ...]:
    """Detect the reviewers, linters, checkers, hooks, CI and coding agents of a checkout.

    Marker files win over manifest declarations, which win over text hints, as evidence.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        One entry per tool, sorted by tool name.
    """
    relative_paths = tuple(list_relative_file_paths(checkout_directory))

    evidence_paths = detect_tools_from_manifest_hints(checkout_directory, relative_paths)
    evidence_paths.update(detect_tools_from_manifests(checkout_directory, relative_paths))
    evidence_paths.update(detect_tools_from_markers(relative_paths))

    return tuple(
        DetectedTool(name=name, category=CATEGORY_BY_TOOL[name], evidence_path=evidence_path)
        for name, evidence_path in sorted(evidence_paths.items(), key=lambda pair: pair[0].value)
    )
