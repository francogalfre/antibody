from antibody.sources.grouping.limits import (
    MINIMUM_WORD_LENGTH_IN_CHARACTERS,
    WORD_STEM_LENGTH_IN_CHARACTERS,
)
from antibody.sources.grouping.patterns import WORD_PATTERN
from antibody.sources.grouping.stopwords import STOPWORDS


def extract_content_stems(text: str) -> frozenset[str]:
    """Reduce a comment to the stems of its meaningful words.

    Args:
        text: A comment body or a reader interpretation.

    Returns:
        Lowercase word stems, without stop words and without very short words.
    """
    words = WORD_PATTERN.findall(text.lower())

    return frozenset(
        word[:WORD_STEM_LENGTH_IN_CHARACTERS]
        for word in words
        if len(word) >= MINIMUM_WORD_LENGTH_IN_CHARACTERS and word not in STOPWORDS
    )


def compute_stem_overlap(first: frozenset[str], second: frozenset[str]) -> float:
    """Measure how much of the smaller word set the other one contains.

    Args:
        first: The stems of one comment.
        second: The stems of another comment.

    Returns:
        A number from 0 to 1, zero when either set is empty.
    """
    smaller_size = min(len(first), len(second))

    if smaller_size == 0:
        return 0.0

    return len(first & second) / smaller_size
