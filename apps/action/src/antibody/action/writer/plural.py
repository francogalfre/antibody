def count_noun(count: int, singular: str) -> str:
    """Write a count with its noun in the right number, like `1 gap` or `3 gaps`."""
    if count == 1:
        return f"{count} {singular}"

    return f"{count} {singular}s"
