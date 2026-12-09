def truncate_at_word_boundary(text: str, maximum_length: int) -> str:
    """Cut text to a maximum length without ending in the middle of a word.

    Args:
        text: One line of text.
        maximum_length: The most characters the result may have.

    Returns:
        The text itself when it fits, otherwise the longest whole words that fit. A single
        word longer than the maximum is cut hard.
    """
    if len(text) <= maximum_length:
        return text

    cut = text[:maximum_length]
    is_boundary = text[maximum_length].isspace()

    if is_boundary or " " not in cut:
        return cut.rstrip()

    return cut.rsplit(" ", 1)[0].rstrip()
