from collections import Counter
from itertools import combinations

from antibody.trial.history.limits import PAIR_MINIMUM_COMMIT_COUNT, PAIRS_MAX_COUNT
from antibody.trial.history.schema import CoChangePair


def count_co_changes(
    file_sets: tuple[frozenset[str], ...], focus_paths: tuple[str, ...]
) -> tuple[CoChangePair, ...]:
    """Count how often two files changed in the same commit.

    Args:
        file_sets: Files touched by each commit.
        focus_paths: When not empty, keep only pairs that include one of these paths.

    Returns:
        The most frequent pairs, most frequent first, never below the minimum count.
    """
    counts: Counter[tuple[str, str]] = Counter()

    for files in file_sets:
        counts.update(combinations(sorted(files), 2))

    pairs = (
        CoChangePair(first_path=first, second_path=second, commit_count=commit_count)
        for (first, second), commit_count in counts.most_common()
        if commit_count >= PAIR_MINIMUM_COMMIT_COUNT
        and (not focus_paths or first in focus_paths or second in focus_paths)
    )

    return tuple(pairs)[:PAIRS_MAX_COUNT]
