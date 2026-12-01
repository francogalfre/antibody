from collections.abc import Callable

from pydantic import ValidationError

from antibody.ai.engineer.research.enums import Ecosystem
from antibody.ai.engineer.research.patterns import STABLE_VERSION_PATTERN
from antibody.ai.engineer.research.schema import (
    CratesPayload,
    GoPayload,
    LibrarySearchPayload,
    MavenPayload,
    NugetPayload,
    PackagistPayload,
    PypiPayload,
    VersionPayload,
)


def pick_latest_stable(versions: list[str]) -> str | None:
    """Pick the newest stable version from a list, newest last or first as given.

    Args:
        versions: Version strings in the order a registry lists them.

    Returns:
        The last stable one, or None when none is stable.
    """
    stable_versions = [version for version in versions if STABLE_VERSION_PATTERN.match(version)]

    return stable_versions[-1] if stable_versions else None


def read_latest_version(ecosystem: Ecosystem, text: str) -> str | None:
    """Read the latest version out of a registry answer.

    Args:
        ecosystem: The ecosystem the answer comes from.
        text: The JSON body of the answer.

    Returns:
        The version, or None when the body does not have the expected shape.
    """
    try:
        return VERSION_READERS[ecosystem](text)

    except ValidationError:
        return None


def read_maven_version(text: str) -> str | None:
    """Read the latest version out of a Maven Central search answer.

    Args:
        text: The JSON body.

    Returns:
        The latest version of the first match, or None when there is no match.
    """
    documents = MavenPayload.model_validate_json(text).response.docs

    return documents[0].latest_version if documents else None


def read_packagist_version(text: str) -> str | None:
    """Read the newest stable version out of a Packagist answer, which lists newest first.

    Args:
        text: The JSON body.

    Returns:
        The newest stable version, or None when none is stable.
    """
    packages = PackagistPayload.model_validate_json(text).packages
    newest_first = [entry.version for entries in packages.values() for entry in entries]

    return pick_latest_stable(newest_first[::-1])


def read_nuget_version(text: str) -> str | None:
    """Read the newest stable version out of a NuGet answer, which lists oldest first.

    Args:
        text: The JSON body.

    Returns:
        The newest stable version, or None when none is stable.
    """
    return pick_latest_stable(NugetPayload.model_validate_json(text).versions)


VERSION_READERS: dict[Ecosystem, Callable[[str], str | None]] = {
    Ecosystem.NPM: lambda text: VersionPayload.model_validate_json(text).version,
    Ecosystem.RUBYGEMS: lambda text: VersionPayload.model_validate_json(text).version,
    Ecosystem.PYPI: lambda text: PypiPayload.model_validate_json(text).info.version,
    Ecosystem.CRATES: lambda text: CratesPayload.model_validate_json(text).crate.max_stable_version,
    Ecosystem.GO: lambda text: GoPayload.model_validate_json(text).version,
    Ecosystem.MAVEN: read_maven_version,
    Ecosystem.PACKAGIST: read_packagist_version,
    Ecosystem.NUGET: read_nuget_version,
}


def read_first_library_id(text: str) -> str | None:
    """Read the id of the best library match out of a Context7 search answer.

    Args:
        text: The JSON body of the search answer.

    Returns:
        The id of the first result, or None when there is none or the body is malformed.
    """
    try:
        results = LibrarySearchPayload.model_validate_json(text).results

    except ValidationError:
        return None

    return results[0].id if results else None
