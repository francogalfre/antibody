import math


def compute_cosine_similarity(first: list[float], second: list[float]) -> float:
    """Measure how close two vectors point, from 0 to 1.

    Args:
        first: A vector.
        second: A vector of the same length.

    Returns:
        The cosine similarity clamped to 0 and 1, or 0 when a vector has no length.
    """
    first_length = math.sqrt(sum(number * number for number in first))
    second_length = math.sqrt(sum(number * number for number in second))

    if first_length == 0 or second_length == 0:
        return 0.0

    dot_product = sum(a * b for a, b in zip(first, second, strict=True))

    return min(1.0, max(0.0, dot_product / (first_length * second_length)))
