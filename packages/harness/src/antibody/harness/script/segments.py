from antibody.harness.script.patterns import ASSIGNMENT_PATTERN, SEGMENT_SEPARATOR_PATTERN


def split_segments(line: str) -> tuple[tuple[str, ...], ...]:
    """Split one shell line into the commands chained by `&&`, `||`, `;` and `|`.

    Args:
        line: One line of a shell script.

    Returns:
        The words of each command, with leading `NAME=value` assignments removed. Empty
        commands are dropped.
    """
    segments: list[tuple[str, ...]] = []

    for segment in SEGMENT_SEPARATOR_PATTERN.split(line):
        words = segment.split()

        while words and ASSIGNMENT_PATTERN.match(words[0]):
            words = words[1:]

        if words:
            segments.append(tuple(words))

    return tuple(segments)


def list_script_lines(text: str) -> tuple[str, ...]:
    """List the lines of a shell script that are neither blank nor comments.

    Args:
        text: The script content.

    Returns:
        The stripped lines, in order.
    """
    return tuple(
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    )
