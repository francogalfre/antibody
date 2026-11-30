import tomllib

from pydantic import ValidationError

from antibody.action.manifests.schema import CargoManifest


def read_cargo_dependency_names(text: str) -> frozenset[str]:
    """Read the crate names of a Cargo.toml.

    Args:
        text: Content of the file.

    Returns:
        The names of the dependencies, development, build and workspace ones included.
        Nothing when the file is not valid.
    """
    try:
        manifest = CargoManifest.model_validate(tomllib.loads(text))

    except (tomllib.TOMLDecodeError, ValidationError):
        return frozenset()

    return (
        frozenset(manifest.dependencies)
        | frozenset(manifest.development_dependencies)
        | frozenset(manifest.build_dependencies)
        | frozenset(manifest.workspace.dependencies)
    )
