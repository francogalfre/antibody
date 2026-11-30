from antibody.action.coverage.attach import attach_harness_coverage
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.sources.cause.guess import guess_failure_cause
from antibody.sources.grouping.schema import Embedder


def attach_failure_cause_hint(group: Group) -> Group:
    """Give a group the first guess of why its problem keeps coming back.

    Args:
        group: A group with its harness coverage filled.

    Returns:
        The group with the cause and its fixed sentence.
    """
    hint = guess_failure_cause(group)

    return group.model_copy(
        update={"failure_cause_hint": hint.cause, "failure_cause_reason": hint.reason}
    )


def enrich_groups(
    groups: tuple[Group, ...], harness_files: tuple[HarnessFile, ...], embedder: Embedder
) -> tuple[Group, ...]:
    """Add the harness coverage and the failure cause hint to the groups the engineer gets.

    Args:
        groups: The selected groups.
        harness_files: The harness files of the checkout.
        embedder: Turns texts into vectors.

    Returns:
        The groups in the same order, covered and hinted.
    """
    covered = attach_harness_coverage(groups, harness_files, embedder)

    return tuple(attach_failure_cause_hint(group) for group in covered)
