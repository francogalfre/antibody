import re

from antibody.ai.memory.file.errors import MemoryVerbatimCopyError
from antibody.ai.memory.file.limits import (
    MINIMUM_VERBATIM_CHARACTER_COUNT,
    MINIMUM_VERBATIM_WORD_COUNT,
)

WORD_PATTERN = re.compile(r"\w+")


def _split_words(text: str) -> list[str]:
    return WORD_PATTERN.findall(text.casefold())


def _build_word_runs(words: list[str]) -> set[tuple[str, ...]]:
    run_length = MINIMUM_VERBATIM_WORD_COUNT
    return {
        tuple(words[start : start + run_length]) for start in range(len(words) - run_length + 1)
    }


def _shares_character_run(line_text: str, body_text: str) -> bool:
    run_length = MINIMUM_VERBATIM_CHARACTER_COUNT
    return any(
        line_text[start : start + run_length] in body_text
        for start in range(len(line_text) - run_length + 1)
    )


def _copies_body(line_words: list[str], body_words: list[str]) -> bool:
    if _build_word_runs(line_words) & _build_word_runs(body_words):
        return True

    return _shares_character_run(" ".join(line_words), " ".join(body_words))


def ensure_no_verbatim_copy(lines: tuple[str, ...], comment_bodies: tuple[str, ...]) -> None:
    """Refuse memory lines that repeat a long run of words or characters from a comment body.

    Text is compared case-insensitively, ignoring punctuation and spacing.

    Args:
        lines: Memory lines about to be stored.
        comment_bodies: Bodies of the comments the memory edit comes from.

    Raises:
        MemoryVerbatimCopyError: When a line shares a word run or a character run with a body.
    """
    bodies_words = [_split_words(body) for body in comment_bodies]

    for line in lines:
        line_words = _split_words(line)

        if any(_copies_body(line_words, body_words) for body_words in bodies_words):
            message = f"Memory line copies comment text verbatim: {line}"
            raise MemoryVerbatimCopyError(message)
