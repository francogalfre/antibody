import json


def is_valid_json(text: str) -> bool:
    """Tell whether text parses as JSON.

    Args:
        text: The file content.

    Returns:
        True when it parses.
    """
    try:
        json.loads(text)

    except ValueError:
        return False

    return True
