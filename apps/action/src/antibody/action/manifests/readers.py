from collections.abc import Callable

from antibody.action.manifests.cargo import read_cargo_dependency_names
from antibody.action.manifests.composer import read_composer_dependency_names
from antibody.action.manifests.textual import (
    read_gem_names,
    read_go_module_names,
    read_gradle_names,
    read_maven_names,
    read_package_reference_names,
    read_requirements_names,
)
from antibody.harness.manifest.node import list_node_dependency_names, parse_package_manifest
from antibody.harness.manifest.python import list_python_dependency_names, parse_pyproject

type NameReader = Callable[[str], frozenset[str]]


def read_node_names(text: str) -> frozenset[str]:
    """Read the package names of a package.json.

    Args:
        text: Content of the file.

    Returns:
        Runtime and development names as written.
    """
    return list_node_dependency_names(parse_package_manifest(text))


def read_pyproject_names(text: str) -> frozenset[str]:
    """Read the package names of a pyproject.toml.

    Args:
        text: Content of the file.

    Returns:
        Normalized names from dependencies, optional dependencies and dependency groups.
    """
    return list_python_dependency_names(parse_pyproject(text))


READERS_BY_FILE_NAME: dict[str, NameReader] = {
    "package.json": read_node_names,
    "pyproject.toml": read_pyproject_names,
    "requirements.txt": read_requirements_names,
    "go.mod": read_go_module_names,
    "Cargo.toml": read_cargo_dependency_names,
    "pom.xml": read_maven_names,
    "build.gradle": read_gradle_names,
    "build.gradle.kts": read_gradle_names,
    "Gemfile": read_gem_names,
    "composer.json": read_composer_dependency_names,
}
READERS_BY_SUFFIX: dict[str, NameReader] = {".csproj": read_package_reference_names}
