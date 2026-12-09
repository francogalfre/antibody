from collections.abc import Mapping

from antibody.action.coverage.attach import attach_harness_coverage
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.sources.cause.guess import guess_failure_cause
from antibody.sources.grouping.directories import infer_affected_directories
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


def attach_affected_directories(
    group: Group, changed_paths_by_pull_request: Mapping[int, tuple[str, ...]]
) -> Group:
    """Give a group the folders its findings are about, from their files or their pull requests."""
    directories = infer_affected_directories(group.findings, changed_paths_by_pull_request)

    return group.model_copy(update={"affected_directories": directories})


def enrich_groups(
    groups: tuple[Group, ...],
    harness_files: tuple[HarnessFile, ...],
    embedder: Embedder,
    changed_paths_by_pull_request: Mapping[int, tuple[str, ...]],
) -> tuple[Group, ...]:
    """Add folders, harness coverage and the failure cause hint to the groups the engineer gets.

    Args:
        groups: The selected groups.
        harness_files: The harness files of the checkout.
        embedder: Turns texts into vectors.
        changed_paths_by_pull_request: The files each pull request changed.

    Returns:
        The groups in the same order, scoped to folders, covered and hinted.
    """
    scoped = tuple(
        attach_affected_directories(group, changed_paths_by_pull_request) for group in groups
    )
    covered = attach_harness_coverage(scoped, harness_files, embedder)

    return tuple(attach_failure_cause_hint(group) for group in covered)
