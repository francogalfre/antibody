from collections.abc import Iterable, Sequence
from itertools import combinations

from antibody.evals.measure.schema import FindingPair


def list_pairs(finding_id_groups: Iterable[Sequence[str]]) -> frozenset[FindingPair]:
    """List every unordered pair of finding ids that share a group.

    Args:
        finding_id_groups: The finding ids of each group.

    Returns:
        Pairs written with the smaller id first, so a pair has one spelling.
    """
    return frozenset(
        (first, second)
        for finding_ids in finding_id_groups
        for first, second in combinations(sorted(set(finding_ids)), 2)
    )
