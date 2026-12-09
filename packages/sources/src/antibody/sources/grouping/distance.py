from collections.abc import Sequence

from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.central import compute_norm
from antibody.sources.grouping.folder import is_same_folder
from antibody.sources.grouping.lexical import compute_stem_overlap, extract_content_stems
from antibody.sources.grouping.limits import SAME_FOLDER_BONUS, WORD_OVERLAP_BONUS
from antibody.sources.grouping.words import select_embedding_text


def build_cosine_distance_matrix(vectors: list[list[float]]) -> list[list[float]]:
    """Measure the cosine distance between every pair of vectors.

    Args:
        vectors: One embedding per finding.

    Returns:
        A symmetric matrix with zeros on the diagonal.
    """
    unit_vectors = [[value / compute_norm(vector) for value in vector] for vector in vectors]
    size = len(vectors)
    distances = [[0.0] * size for _ in range(size)]

    for row in range(size):
        for column in range(row):
            dot_product = sum(
                left * right
                for left, right in zip(unit_vectors[row], unit_vectors[column], strict=True)
            )
            distances[row][column] = distances[column][row] = max(0.0, 1.0 - dot_product)

    return distances


def build_distance_matrix(
    findings: Sequence[Finding], vectors: list[list[float]]
) -> list[list[float]]:
    """Measure how far apart every pair of findings is, meaning first.

    The embedding distance carries the meaning. Shared content words pull two findings
    closer, and a shared folder pulls them a little closer, as a weak tie breaker. The path
    never separates findings.

    Args:
        findings: The findings that were embedded.
        vectors: The embedding of each finding.

    Returns:
        A symmetric matrix of distances from 0 up, with zeros on the diagonal.
    """
    distances = build_cosine_distance_matrix(vectors)
    stems = [extract_content_stems(select_embedding_text(finding)) for finding in findings]

    for row, first in enumerate(findings):
        for column in range(row):
            bonus = WORD_OVERLAP_BONUS * compute_stem_overlap(stems[row], stems[column])

            if is_same_folder(first.path, findings[column].path):
                bonus += SAME_FOLDER_BONUS

            adjusted = max(0.0, distances[row][column] - bonus)
            distances[row][column] = adjusted
            distances[column][row] = adjusted

    return distances
