from collections.abc import Sequence

from sklearn.metrics.pairwise import cosine_distances

from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.folder import is_same_folder
from antibody.sources.grouping.lexical import compute_stem_overlap, extract_content_stems
from antibody.sources.grouping.limits import SAME_FOLDER_BONUS, WORD_OVERLAP_BONUS
from antibody.sources.grouping.words import select_embedding_text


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
    distances = cosine_distances(vectors).tolist()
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
