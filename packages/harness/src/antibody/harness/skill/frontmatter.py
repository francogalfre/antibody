from antibody.harness.skill.patterns import BLOCK_SCALAR_INDICATORS, FIELD_PATTERN, QUOTES


def _strip_quotes(text: str) -> str:
    stripped = text.strip()

    for quote in QUOTES:
        if stripped.startswith(quote) and stripped.endswith(quote) and stripped != quote:
            return stripped[1:-1]

    return stripped


def _collect_indented_lines(lines: list[str], start: int) -> str:
    collected: list[str] = []

    for line in lines[start:]:
        if line.strip() and not line.startswith((" ", "\t")):
            break

        collected.append(line.strip())

    return " ".join(part for part in collected if part)


def parse_frontmatter_fields(frontmatter: str) -> dict[str, str]:
    """Read the top-level `key: value` pairs of a skill frontmatter block.

    Args:
        frontmatter: The text between the two `---` lines.

    Returns:
        Each key with its text. Folded and literal block values are joined on one line.
    """
    lines = frontmatter.splitlines()
    fields: dict[str, str] = {}

    for index, line in enumerate(lines):
        match = FIELD_PATTERN.match(line)

        if match is None:
            continue

        key, value = match.group(1), match.group(2).strip()

        if value in BLOCK_SCALAR_INDICATORS or not value:
            fields[key] = _collect_indented_lines(lines, index + 1)

        else:
            fields[key] = _strip_quotes(value)

    return fields
