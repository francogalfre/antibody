from antibody.ai.shared.syntax.yamlsyntax import is_valid_yaml

FRONTMATTER_FENCE = "---"


def is_frontmatter_valid(text: str) -> bool:
    """Tell whether the YAML frontmatter of a Markdown file parses.

    Args:
        text: The file content.

    Returns:
        True when there is no frontmatter, or it is closed and parses.
    """
    lines = text.splitlines()

    if not lines or lines[0].strip() != FRONTMATTER_FENCE:
        return True

    closing_index = next(
        (index for index, line in enumerate(lines[1:], 1) if line.strip() == FRONTMATTER_FENCE),
        None,
    )

    if closing_index is None:
        return False

    return is_valid_yaml("\n".join(lines[1:closing_index]))
