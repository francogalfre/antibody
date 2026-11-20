from collections.abc import Iterable
from pathlib import Path, PurePosixPath

from antibody.contracts.tool.enums import ToolName
from antibody.harness.detect.patterns import (
    NODE_DEPENDENCY_TOOLS,
    PACKAGE_MANIFEST_NAME,
    PYPROJECT_NAME,
    PYTHON_DEPENDENCY_TOOLS,
)
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.node import list_node_dependency_names, parse_package_manifest
from antibody.harness.manifest.python import list_python_dependency_names, parse_pyproject


def _list_tools_in_package_manifest(text: str) -> frozenset[ToolName]:
    names = list_node_dependency_names(parse_package_manifest(text))

    return frozenset(NODE_DEPENDENCY_TOOLS[name] for name in names if name in NODE_DEPENDENCY_TOOLS)


def _list_tools_in_pyproject(text: str) -> frozenset[ToolName]:
    manifest = parse_pyproject(text)
    names = list_python_dependency_names(manifest)
    tools = {PYTHON_DEPENDENCY_TOOLS[name] for name in names if name in PYTHON_DEPENDENCY_TOOLS}

    for is_present, tool_name in (
        (manifest.tool.ruff is not None, ToolName.RUFF),
        (manifest.tool.pytest is not None, ToolName.PYTEST),
        (manifest.tool.pyright is not None, ToolName.PYRIGHT),
        (manifest.tool.mypy is not None, ToolName.MYPY),
    ):
        if is_present:
            tools.add(tool_name)

    return frozenset(tools)


MANIFEST_READERS = {
    PACKAGE_MANIFEST_NAME: _list_tools_in_package_manifest,
    PYPROJECT_NAME: _list_tools_in_pyproject,
}


def detect_tools_from_manifests(
    checkout_directory: Path, relative_paths: Iterable[str]
) -> dict[ToolName, str]:
    """Find tools declared as dependencies or configured in package.json and pyproject.toml.

    Args:
        checkout_directory: Directory the repository is checked out in.
        relative_paths: Paths relative to the repository root, with forward slashes.

    Returns:
        For each detected tool, the first manifest path that declares it.
    """
    evidence_paths: dict[ToolName, str] = {}

    for relative_path in relative_paths:
        read_tools = MANIFEST_READERS.get(PurePosixPath(relative_path).name)

        if read_tools is None:
            continue

        text = read_regular_text_file(checkout_directory, relative_path)

        if text is None:
            continue

        for tool_name in read_tools(text):
            evidence_paths.setdefault(tool_name, relative_path)

    return evidence_paths
