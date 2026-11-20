from pathlib import Path

from antibody.action.adapters.limits import (
    SEARCH_FILE_MAX_CHARACTERS,
    SEARCH_FILES_MAX_COUNT,
    SEARCH_HITS_MAX_COUNT,
)
from antibody.ai.engineer.schema import SearchHit
from antibody.harness.allowlist.secret import is_path_secret
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.inventory.walk import list_relative_file_paths


def find_hits_in_text(path: str, text: str, query: str) -> tuple[SearchHit, ...]:
    """Find the lines of one text that contain the query, ignoring case."""
    needle = query.casefold()

    return tuple(
        SearchHit(path=path, line=number, text=line.strip())
        for number, line in enumerate(text.splitlines(), start=1)
        if needle in line.casefold()
    )


def search_checkout(checkout_directory: Path, query: str) -> tuple[SearchHit, ...]:
    """Search regular files of the checkout, bounded by file count and hit count."""
    hits: list[SearchHit] = []

    for index, relative_path in enumerate(list_relative_file_paths(checkout_directory)):
        if index >= SEARCH_FILES_MAX_COUNT or len(hits) >= SEARCH_HITS_MAX_COUNT:
            break

        if is_path_secret(relative_path):
            continue

        text = read_regular_text_file(checkout_directory, relative_path)

        if text is None or len(text) > SEARCH_FILE_MAX_CHARACTERS:
            continue

        hits.extend(find_hits_in_text(relative_path, text, query))

    return tuple(hits[:SEARCH_HITS_MAX_COUNT])
