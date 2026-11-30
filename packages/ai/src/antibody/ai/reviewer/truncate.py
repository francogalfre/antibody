import structlog

from antibody.ai.reviewer.limits import TRUNCATION_MARKER

logger = structlog.get_logger()


def truncate_text(text: str, maximum_characters: int, section: str) -> str:
    """Cut a text to a character limit and log when something was cut.

    Args:
        text: The text to bound.
        maximum_characters: The most characters to keep, marker excluded.
        section: Which part of the review message the text is, for the log.

    Returns:
        The text itself when it fits, otherwise its start followed by a marker.
    """
    if len(text) <= maximum_characters:
        return text

    logger.info(
        "reviewer.input_truncated",
        section=section,
        original_characters=len(text),
        kept_characters=max(maximum_characters, 0),
    )

    return f"{text[: max(maximum_characters, 0)]}\n{TRUNCATION_MARKER}"
