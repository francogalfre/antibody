import re

from antibody.memory.file.errors import MemoryVerbatimCopyError
from antibody.memory.file.limits import MINIMUM_VERBATIM_WORD_COUNT

WORD_PATTERN = re.compile(r"\w+")


def _split_words(text: str) -> list[str]:
    return WORD_PATTERN.findall(text.casefold())


def _build_word_runs(words: list[str]) -> set[tuple[str, ...]]:
    run_length = MINIMUM_VERBATIM_WORD_COUNT
    return {
        tuple(words[start : start + run_length]) for start in range(len(words) - run_length + 1)
    }


def ensure_no_verbatim_copy(lines: tuple[str, ...], comment_bodies: tuple[str, ...]) -> None:
    """Refuse memory lines that repeat a long run of words from a comment body.

    Words are compared case-insensitively and ignoring punctuation.

    Args:
        lines: Memory lines about to be stored.
        comment_bodies: Bodies of the comments the memory edit comes from.

    Raises:
        MemoryVerbatimCopyError: When a line shares a run of the minimum word count with a body.
    """
    body_runs: set[tuple[str, ...]] = set()
    for body in comment_bodies:
        body_runs |= _build_word_runs(_split_words(body))
    for line in lines:
        if _build_word_runs(_split_words(line)) & body_runs:
            message = f"Memory line copies comment text verbatim: {line}"
            raise MemoryVerbatimCopyError(message)
