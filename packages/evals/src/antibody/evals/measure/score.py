from antibody.evals.measure.limits import EMPTY_SCORE
from antibody.evals.measure.schema import FindingPair, PairScore


def divide_or_empty(numerator: int, denominator: int) -> float:
    """Divide two counts, giving the empty score when there is nothing to divide by."""
    if denominator == 0:
        return EMPTY_SCORE

    return numerator / denominator


def score_pairs(predicted: frozenset[FindingPair], expected: frozenset[FindingPair]) -> PairScore:
    """Compare the pairs a grouping produced with the pairs a human expects.

    Args:
        predicted: Pairs of findings the grouping put together.
        expected: Pairs of findings the fixture says belong together.

    Returns:
        Precision (predicted pairs that are expected) and recall (expected pairs that were found).
    """
    correct_count = len(predicted & expected)

    return PairScore(
        precision=divide_or_empty(correct_count, len(predicted)),
        recall=divide_or_empty(correct_count, len(expected)),
        predicted_pair_count=len(predicted),
        expected_pair_count=len(expected),
        correct_pair_count=correct_count,
    )
