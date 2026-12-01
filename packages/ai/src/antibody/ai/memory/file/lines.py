from antibody.ai.memory.file.errors import (
    MemoryLineBreakError,
    MemoryLineHeadingError,
    MemoryLineTooLongError,
)
from antibody.ai.memory.file.limits import MAXIMUM_LINE_LENGTH_IN_CHARACTERS


def _ensure_line_is_well_formed(line: str) -> None:
    if "\n" in line or "\r" in line:
        message = "Memory line contains a line break"
        raise MemoryLineBreakError(message)

    if line.startswith("#"):
        message = "Memory line starts with a heading marker"
        raise MemoryLineHeadingError(message)

    if len(line) > MAXIMUM_LINE_LENGTH_IN_CHARACTERS:
        message = f"Memory line is longer than {MAXIMUM_LINE_LENGTH_IN_CHARACTERS} characters"
        raise MemoryLineTooLongError(message)


def ensure_lines_are_well_formed(lines: tuple[str, ...]) -> None:
    """Refuse memory lines that could break the file format or the line budget.

    Args:
        lines: Memory lines about to be stored.

    Raises:
        MemoryLineBreakError: When a line contains a line break.
        MemoryLineHeadingError: When a line starts with a heading marker.
        MemoryLineTooLongError: When a line exceeds the maximum length.
    """
    for line in lines:
        _ensure_line_is_well_formed(line)
