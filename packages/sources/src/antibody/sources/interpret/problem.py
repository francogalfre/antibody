import re

from antibody.contracts.finding.limits import PROBLEM_MAX_LENGTH

SENTENCE_END_PATTERN = re.compile(r"(?<=[.!?])\s")
MARKUP_PATTERN = re.compile(r"[*`]+")
WHITESPACE_PATTERN = re.compile(r"\s+")


def build_problem(text: str) -> str | None:
    """Turn the first sentence of a complaint into the problem of an interpretation.

    Args:
        text: A cleaned complaint, possibly with markdown.

    Returns:
        The first sentence without markdown, cut to the contract length, or None when
        nothing readable is left.
    """
    plain = MARKUP_PATTERN.sub("", text).strip()
    first_sentence = SENTENCE_END_PATTERN.split(plain, maxsplit=1)[0]
    problem = WHITESPACE_PATTERN.sub(" ", first_sentence).strip()

    return problem[:PROBLEM_MAX_LENGTH].rstrip() or None
