from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.reviewer.limits import (
    CITED_CONTEXT_LINES,
    CITED_EXCERPT_MAX_CHARACTERS,
    CITED_FILES_MAX_COUNT,
)
from antibody.ai.reviewer.schema import CitedFile
from antibody.ai.reviewer.truncate import truncate_text
from antibody.contracts.group.schema import Group


def find_cited_locations(group: Group | None) -> dict[str, int | None]:
    """Map each repository path the findings cite to the first line cited in it.

    Args:
        group: The group of findings, or None for an audit.

    Returns:
        The cited paths in order of first mention, capped at the cited file limit.
    """
    if group is None:
        return {}

    locations: dict[str, int | None] = {}

    for finding in group.findings:
        if finding.path is not None and finding.path not in locations:
            locations[finding.path] = finding.line

    return dict(list(locations.items())[:CITED_FILES_MAX_COUNT])


def cut_around_line(content: str, line: int | None) -> str:
    """Quote the lines around a cited line, numbered, cut to the excerpt limit.

    Args:
        content: The whole file.
        line: The cited line, 1-based, or None to quote the start of the file.

    Returns:
        The numbered lines around the cited line.
    """
    lines = content.splitlines()
    center = (line or 1) - 1
    first_index = max(0, center - CITED_CONTEXT_LINES)
    last_index = center + CITED_CONTEXT_LINES + 1
    numbered = [
        f"{index + 1}: {lines[index]}"
        for index in range(first_index, last_index)
        if index < len(lines)
    ]

    return truncate_text("\n".join(numbered), CITED_EXCERPT_MAX_CHARACTERS, "cited_code")


def read_cited_files(reader: RepositoryReader, group: Group | None) -> tuple[CitedFile, ...]:
    """Read the repository code around every path the findings cite.

    Args:
        reader: The repository reader of the run, which never leaves the checkout.
        group: The group of findings, or None for an audit.

    Returns:
        One excerpt per cited file that exists in the checkout.
    """
    cited_files: list[CitedFile] = []

    for path, line in find_cited_locations(group).items():
        content = reader.read_file(path)

        if content is not None:
            cited_files.append(CitedFile(path=path, excerpt=cut_around_line(content, line)))

    return tuple(cited_files)
