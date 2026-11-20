import math


def compute_norm(vector: list[float]) -> float:
    """Compute the length of a vector.

    Args:
        vector: The coordinates.

    Returns:
        The euclidean norm.
    """
    return math.sqrt(sum(coordinate * coordinate for coordinate in vector))


def compute_cosine_distance(first: list[float], second: list[float]) -> float:
    """Compute the cosine distance between two vectors.

    Args:
        first: A vector.
        second: A vector of the same length.

    Returns:
        Zero for identical directions, up to two for opposite ones.
    """
    dot_product = sum(left * right for left, right in zip(first, second, strict=True))
    norm_product = compute_norm(first) * compute_norm(second)

    return 1.0 - dot_product / norm_product


def find_most_central_index(vectors: list[list[float]], member_indexes: tuple[int, ...]) -> int:
    """Pick the member closest to all the others by total cosine distance.

    Args:
        vectors: One embedding per finding.
        member_indexes: The positions of the cluster members in `vectors`.

    Returns:
        The position in `vectors` of the most central member. Ties go to the first member.
    """
    total_distances = [
        sum(compute_cosine_distance(vectors[index], vectors[other]) for other in member_indexes)
        for index in member_indexes
    ]

    return member_indexes[total_distances.index(min(total_distances))]
