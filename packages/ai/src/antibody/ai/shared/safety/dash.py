import re

EM_DASH_PATTERN = re.compile("[ \\t]*\u2014[ \\t]*")
EM_DASH_REPLACEMENT = ", "


def remove_em_dashes(text: str) -> str:
    """Replace every em dash with a comma, because generated text never carries one.

    Args:
        text: Text written by a model.

    Returns:
        The same text with each em dash and its surrounding spaces turned into a comma and a space.
    """
    return EM_DASH_PATTERN.sub(EM_DASH_REPLACEMENT, text)
