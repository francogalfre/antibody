from pydantic import ValidationError

from antibody.action.manifests.schema import ComposerManifest


def read_composer_dependency_names(text: str) -> frozenset[str]:
    """Read the package names of a composer.json.

    Args:
        text: Content of the file.

    Returns:
        The vendor and package names, runtime and development. Nothing when the file is not
        valid or when a name is the PHP runtime or an extension.
    """
    try:
        manifest = ComposerManifest.model_validate_json(text)

    except ValidationError:
        return frozenset()

    names = frozenset(manifest.require) | frozenset(manifest.development_require)

    return frozenset(name for name in names if "/" in name)
