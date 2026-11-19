from pydantic import ValidationError

from antibody.harness.manifest.schema import PackageManifest


def parse_package_manifest(text: str) -> PackageManifest:
    """Parse the text of a package.json file.

    Args:
        text: Content of the file.

    Returns:
        The manifest, or an empty one when the content is not a valid package.json.
    """
    try:
        return PackageManifest.model_validate_json(text)

    except ValidationError:
        return PackageManifest()


def list_node_dependency_names(manifest: PackageManifest) -> frozenset[str]:
    """List every dependency name, runtime and development.

    Args:
        manifest: A parsed package.json.

    Returns:
        The dependency package names.
    """
    return frozenset(manifest.dependencies) | frozenset(manifest.development_dependencies)
