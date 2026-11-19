import re
import tomllib

from pydantic import ValidationError

from antibody.harness.manifest.schema import PyprojectManifest

REQUIREMENT_NAME_PATTERN = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def parse_pyproject(text: str) -> PyprojectManifest:
    """Parse the text of a pyproject.toml file.

    Args:
        text: Content of the file.

    Returns:
        The manifest, or an empty one when the content is not a valid pyproject.toml.
    """
    try:
        return PyprojectManifest.model_validate(tomllib.loads(text))

    except tomllib.TOMLDecodeError:
        return PyprojectManifest()

    except ValidationError:
        return PyprojectManifest()


def _read_requirement_name(requirement: str) -> str | None:
    match = REQUIREMENT_NAME_PATTERN.match(requirement)

    if match is None:
        return None

    return match.group(1).lower().replace("_", "-")


def list_python_dependency_names(manifest: PyprojectManifest) -> frozenset[str]:
    """List the normalized names of every declared Python dependency.

    Args:
        manifest: A parsed pyproject.toml.

    Returns:
        Lowercase names with underscores replaced by hyphens, from project
        dependencies, optional dependencies and dependency groups.
    """
    requirements = list(manifest.project.dependencies)

    for optional_requirements in manifest.project.optional_dependencies.values():
        requirements.extend(optional_requirements)

    for group in manifest.dependency_groups.values():
        for entry in group:
            match entry:
                case str():
                    requirements.append(entry)

                case _:
                    continue

    names = (_read_requirement_name(requirement) for requirement in requirements)

    return frozenset(name for name in names if name is not None)
