from antibody.sources.ci.limits import (
    ERROR_LINE_MAXIMUM_LENGTH_IN_CHARACTERS,
    ERROR_LINES_MAXIMUM_COUNT,
)
from antibody.sources.ci.patterns import (
    ANSI_ESCAPE_PATTERN,
    ERROR_LINE_PATTERN,
    GENERIC_EXIT_CODE_PATTERN,
    TIMESTAMP_PREFIX_PATTERN,
)


def clean_log_line(line: str) -> str:
    """Remove color codes and the timestamp prefix from a log line.

    Args:
        line: One line of job output.

    Returns:
        The readable text of the line, capped in length.
    """
    without_color = ANSI_ESCAPE_PATTERN.sub("", line)
    without_timestamp = TIMESTAMP_PREFIX_PATTERN.sub("", without_color)

    return without_timestamp.strip()[:ERROR_LINE_MAXIMUM_LENGTH_IN_CHARACTERS]


def extract_error_lines(text: str | None) -> tuple[str, ...]:
    """Pick the first lines of job output that describe an error.

    Args:
        text: Check run output, annotation details or a log excerpt.

    Returns:
        Up to a few distinct lines that mention an error, without the generic exit code line.
    """
    if not text:
        return ()

    lines = dict.fromkeys(clean_log_line(line) for line in text.splitlines())

    meaningful = (
        line
        for line in lines
        if line
        and ERROR_LINE_PATTERN.search(line)
        and GENERIC_EXIT_CODE_PATTERN.match(line) is None
    )

    return tuple(meaningful)[:ERROR_LINES_MAXIMUM_COUNT]
