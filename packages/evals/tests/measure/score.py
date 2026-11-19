from antibody.evals.measure.pairs import list_pairs
from antibody.evals.measure.score import score_pairs


def test_pairs_are_unordered_and_unique() -> None:
    pairs = list_pairs([("b", "a", "c"), ("a", "b")])

    assert pairs == {("a", "b"), ("a", "c"), ("b", "c")}


def test_half_right_grouping_scores_half_precision_and_full_recall() -> None:
    expected = list_pairs([("a", "b")])
    predicted = list_pairs([("a", "b", "c")])

    score = score_pairs(predicted, expected)

    assert score.precision == 1 / 3
    assert score.recall == 1.0
    assert score.correct_pair_count == 1
    assert score.predicted_pair_count == 3
    assert score.expected_pair_count == 1


def test_no_predicted_pairs_scores_zero_without_dividing_by_zero() -> None:
    score = score_pairs(frozenset(), list_pairs([("a", "b")]))

    assert score.precision == 0.0
    assert score.recall == 0.0
