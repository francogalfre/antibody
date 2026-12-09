import re

EM_DASH_CHARACTER = "\u2014"
EM_DASH_PATTERN = re.compile(f"[ \\t]*{EM_DASH_CHARACTER}[ \\t]*")
EM_DASH_REPLACEMENT = ", "


def contains_em_dash(text: str) -> bool:
    """Tell whether a text carries an em dash.

    Args:
        text: Text of a proposed file.

    Returns:
        True when the text has at least one em dash.
    """
    return EM_DASH_CHARACTER in text


def remove_em_dashes(text: str) -> str:
    """Replace every em dash with a comma, because generated text never carries one.

    Args:
        text: Text written by a model.

    Returns:
        The same text with each em dash and its surrounding spaces turned into a comma and a space.
    """
    return EM_DASH_PATTERN.sub(EM_DASH_REPLACEMENT, text)
