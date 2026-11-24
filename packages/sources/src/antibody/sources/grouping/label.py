from collections import Counter
from pathlib import PurePosixPath

from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.limits import (
    LABEL_FOLDER_SUFFIX,
    LABEL_MAXIMUM_LENGTH_IN_CHARACTERS,
    LABEL_MINIMUM_PROBLEM_LENGTH_IN_CHARACTERS,
    NEUTRAL_LABEL_WITH_PATH,
    NEUTRAL_LABEL_WITHOUT_PATH,
    SOURCE_LABEL_NAMES,
)
from antibody.sources.grouping.sanitize import is_instruction_shaped, sanitize_label_text
from antibody.sources.interpret.problem import build_problem

ROOT_FOLDER = PurePosixPath(".")


def build_neutral_label(central: Finding) -> str:
    """Build a label from the source and the path only, never from comment text.

    Args:
        central: The most central finding of the group.

    Returns:
        A neutral phrase such as `Repeated CodeRabbit feedback on src/api.py`.
    """
    source = SOURCE_LABEL_NAMES[central.source]

    if central.path is None:
        return NEUTRAL_LABEL_WITHOUT_PATH.format(source=source)

    label = NEUTRAL_LABEL_WITH_PATH.format(source=source, path=sanitize_label_text(central.path))

    return label[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()


def find_dominant_folder(members: tuple[Finding, ...]) -> str | None:
    """Find the folder that holds most of the findings that carry a path.

    Args:
        members: The findings of a group.

    Returns:
        The most common parent folder, the first seen on a tie, or None when no finding has a
        path outside the repository root.
    """
    folders = [PurePosixPath(member.path).parent for member in members if member.path is not None]
    counted = Counter(folder for folder in folders if folder != ROOT_FOLDER)

    if not counted:
        return None

    return sanitize_label_text(counted.most_common(1)[0][0].as_posix()) or None


def select_problem(central: Finding) -> str | None:
    """Pick the sentence that says what the problem is.

    Args:
        central: The most central finding of the group.

    Returns:
        The interpreted problem when set, otherwise the first sentence of the body.
    """
    if central.interpretation is not None:
        raw_problem = central.interpretation.problem
    else:
        raw_problem = build_problem(central.body) or ""

    if is_instruction_shaped(raw_problem):
        return None

    return sanitize_label_text(raw_problem).rstrip(".") or None


def build_group_label(central: Finding, members: tuple[Finding, ...]) -> str:
    """Name a group after what its most central finding complains about and where.

    Args:
        central: The most central finding of the group.
        members: Every finding of the group.

    Returns:
        The problem plus the dominant folder, such as `Unchecked error from os.Remove in
        internal/fsext`. A neutral phrase when no problem can be read.
    """
    problem = select_problem(central)

    if problem is None:
        return build_neutral_label(central)

    folder = find_dominant_folder(members)

    if folder is None:
        return problem[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()

    suffix = LABEL_FOLDER_SUFFIX.format(folder=folder)
    room = max(
        LABEL_MAXIMUM_LENGTH_IN_CHARACTERS - len(suffix), LABEL_MINIMUM_PROBLEM_LENGTH_IN_CHARACTERS
    )

    return f"{problem[:room].rstrip()}{suffix}"[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()
