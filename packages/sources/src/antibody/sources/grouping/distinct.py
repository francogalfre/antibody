from antibody.contracts.group.schema import Group
from antibody.sources.grouping.limits import (
    LABEL_DISTINCT_SUFFIX_WITH_COUNT,
    LABEL_DISTINCT_SUFFIX_WITH_FINGERPRINT,
    LABEL_FINGERPRINT_LENGTH_IN_CHARACTERS,
)


def build_distinct_label(group: Group, taken_labels: set[str]) -> str:
    """Make the label of a group differ from every label already taken.

    Args:
        group: A group.
        taken_labels: The labels of the groups before it.

    Returns:
        The label itself when free, otherwise the label with the pull request count, and
        with the fingerprint when even that is taken.
    """
    if group.label not in taken_labels:
        return group.label

    counted = group.label + LABEL_DISTINCT_SUFFIX_WITH_COUNT.format(count=group.pull_request_count)

    if counted not in taken_labels:
        return counted

    fingerprint = group.fingerprint[:LABEL_FINGERPRINT_LENGTH_IN_CHARACTERS]

    return group.label + LABEL_DISTINCT_SUFFIX_WITH_FINGERPRINT.format(fingerprint=fingerprint)


def make_labels_distinct(groups: tuple[Group, ...]) -> tuple[Group, ...]:
    """Give every group a label no other group has.

    Args:
        groups: Groups in order, the first one with a label keeps it.

    Returns:
        The groups, relabeled where a label repeated.
    """
    taken_labels: set[str] = set()
    distinct: list[Group] = []

    for group in groups:
        label = build_distinct_label(group, taken_labels)
        taken_labels.add(label)
        distinct.append(group.model_copy(update={"label": label}))

    return tuple(distinct)
