import tomllib


def is_valid_toml(text: str) -> bool:
    """Tell whether text parses as TOML.

    Args:
        text: The file content.

    Returns:
        True when it parses.
    """
    try:
        tomllib.loads(text)

    except tomllib.TOMLDecodeError:
        return False

    return True
