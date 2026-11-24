from collections import Counter
from collections.abc import Iterable
from itertools import islice
from pathlib import Path, PurePosixPath

from antibody.contracts.language.enums import Language
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.harness.language.limits import (
    MAXIMUM_PATHS_SAMPLED,
    MINIMUM_FILES_PER_EXTENSION_LANGUAGE,
)
from antibody.harness.language.registry import COMPILED_LANGUAGE_MARKERS, LANGUAGE_BY_EXTENSION


def _count_files_per_language(relative_paths: Iterable[str]) -> Counter[Language]:
    counts: Counter[Language] = Counter()

    for relative_path in relative_paths:
        extension = PurePosixPath(relative_path).suffix.removeprefix(".").lower()
        language = LANGUAGE_BY_EXTENSION.get(extension)

        if language is not None:
            counts[language] += 1

    return counts


def _find_marker_languages(relative_paths: Iterable[str]) -> set[Language]:
    return {
        language
        for relative_path in relative_paths
        for language, pattern in COMPILED_LANGUAGE_MARKERS
        if pattern.fullmatch(relative_path)
    }


def detect_languages_from_paths(relative_paths: Iterable[str]) -> frozenset[Language]:
    """Detect languages from manifest markers and from file extensions.

    A manifest marker proves a language alone. A language known only by extension
    needs a few files, so one stray script does not count. At most a fixed number of
    paths is sampled.

    Args:
        relative_paths: Paths relative to the repository root, with forward slashes.

    Returns:
        The languages found.
    """
    sampled_paths = tuple(islice(relative_paths, MAXIMUM_PATHS_SAMPLED))
    counts = _count_files_per_language(sampled_paths)

    extension_languages = {
        language
        for language, count in counts.items()
        if count >= MINIMUM_FILES_PER_EXTENSION_LANGUAGE
    }

    return frozenset(extension_languages | _find_marker_languages(sampled_paths))


def detect_languages(checkout_directory: Path) -> frozenset[Language]:
    """Detect the languages of a checkout.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        The languages found, from markers and sampled file extensions.
    """
    return detect_languages_from_paths(list_relative_file_paths(checkout_directory))
