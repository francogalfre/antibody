import re

from antibody.ai.memory.rejected.defaults import MAXIMUM_TOPIC_LENGTH_IN_CHARACTERS, TITLE_PREFIX

NON_WORD_PATTERN = re.compile(r"\W+")


def extract_topic(pull_request_title: str) -> str:
    """Turn a pull request title into the topic it proposed.

    Args:
        pull_request_title: The closed pull request title, usually `Antibody: <what it prevents>`.

    Returns:
        The title without the Antibody prefix, on one line and within the topic limit.
    """
    title = " ".join(pull_request_title.split())

    if title.casefold().startswith(TITLE_PREFIX):
        title = title[len(TITLE_PREFIX) :].strip()

    return title[:MAXIMUM_TOPIC_LENGTH_IN_CHARACTERS].rstrip()


def normalize_topic(topic: str) -> str:
    """Reduce a topic to lowercase words so two phrasings of it compare equal.

    Args:
        topic: A topic or a memory line.

    Returns:
        The lowercase words joined by single spaces.
    """
    return NON_WORD_PATTERN.sub(" ", topic.casefold()).strip()
