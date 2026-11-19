import re

from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.limits import LABEL_MAXIMUM_LENGTH_IN_CHARACTERS

SENTENCE_END_PATTERN = re.compile(r"(?<=[.!?])\s")
MARKDOWN_EMPHASIS_PATTERN = re.compile(r"[*`]+")


def extract_first_sentence(text: str) -> str:
    """Take the first sentence of a finding body as a short label.

    Args:
        text: A cleaned finding body.

    Returns:
        The first sentence without markdown emphasis, truncated to the label limit.
    """
    plain = MARKDOWN_EMPHASIS_PATTERN.sub("", text).strip()
    first_sentence = SENTENCE_END_PATTERN.split(plain, maxsplit=1)[0]

    return " ".join(first_sentence.split())[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()


def build_group_label(central: Finding) -> str:
    """Name a group after its most central finding.

    Args:
        central: The most central finding of the group.

    Returns:
        The interpreted problem when set, otherwise the first sentence of the body.
    """
    if central.interpretation is not None:
        return central.interpretation.problem[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()

    return extract_first_sentence(central.body)
