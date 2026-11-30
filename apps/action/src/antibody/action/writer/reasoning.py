from antibody.action.writer.patterns import SENTENCE_BOUNDARY_PATTERN
from antibody.action.writer.schema import ReasoningParts

BULLET_PREFIXES = ("- ", "* ", "• ")


def strip_bullet(line: str) -> str | None:
    """Return the text of a bullet line, or None when the line is not a bullet."""
    stripped = line.strip()

    for prefix in BULLET_PREFIXES:
        if stripped.startswith(prefix):
            return stripped[len(prefix) :].strip()

    return None


def split_reasoning(reasoning: str, summary: str) -> ReasoningParts:
    """Split free reasoning text into its first sentence, its alternatives and its notes.

    Args:
        reasoning: What the engineer wrote.
        summary: The summary, so that repeated sentences can be dropped.

    Returns:
        The first sentence, the bullet lines, and any other sentence not already in the summary.
    """
    alternatives: list[str] = []
    sentences: list[str] = []

    for line in reasoning.splitlines():
        bullet = strip_bullet(line)

        if bullet:
            alternatives.append(bullet)
        elif line.strip():
            sentences.extend(SENTENCE_BOUNDARY_PATTERN.split(line.strip()))

    shown = summary.casefold()
    notes = [sentence for sentence in sentences[1:] if sentence.casefold() not in shown]

    return ReasoningParts(
        first_sentence=sentences[0] if sentences else "",
        alternatives=tuple(alternatives),
        notes=tuple(notes),
    )
