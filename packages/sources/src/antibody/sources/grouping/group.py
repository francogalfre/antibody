from collections.abc import Sequence
from time import perf_counter

import structlog

from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.sources.fingerprint.compute import compute_group_fingerprint
from antibody.sources.grouping.central import find_most_central_index
from antibody.sources.grouping.cluster import cluster_distances
from antibody.sources.grouping.distance import build_distance_matrix
from antibody.sources.grouping.distinct import make_labels_distinct
from antibody.sources.grouping.label import build_group_label
from antibody.sources.grouping.limits import (
    DISTANCE_THRESHOLD,
    GROUP_IDENTIFIER_LENGTH_IN_CHARACTERS,
    MAXIMUM_FINDINGS_TO_GROUP,
)
from antibody.sources.grouping.partition import partition_indexes_by_label
from antibody.sources.grouping.recent import keep_most_recent_findings
from antibody.sources.grouping.schema import Embedder
from antibody.sources.grouping.words import select_embedding_text

logger = structlog.get_logger()


def build_group(
    findings: Sequence[Finding], vectors: list[list[float]], member_indexes: tuple[int, ...]
) -> Group:
    """Build one group from the positions of its member findings.

    Args:
        findings: Every finding that was embedded.
        vectors: The embedding of each finding.
        member_indexes: The positions of the group members.

    Returns:
        The group, labeled after its most central finding.
    """
    members = tuple(findings[index] for index in member_indexes)
    central = findings[find_most_central_index(vectors, member_indexes)]
    fingerprint = compute_group_fingerprint(tuple(member.id for member in members))

    return Group(
        id=f"group-{fingerprint[:GROUP_IDENTIFIER_LENGTH_IN_CHARACTERS]}",
        fingerprint=fingerprint,
        label=build_group_label(central, members),
        findings=members,
        pull_request_count=len({member.pull_request_number for member in members}),
    )


def group_findings(
    findings: Sequence[Finding], embedder: Embedder, minimum_pull_requests_per_group: int
) -> tuple[Group, ...]:
    """Group similar findings and keep the groups that recur across pull requests.

    Args:
        findings: The findings of the collection window.
        embedder: Turns finding bodies into vectors.
        minimum_pull_requests_per_group: Groups spanning fewer pull requests are dropped.

    Returns:
        The recurring groups, in the order of their first finding.
    """
    if not findings:
        return ()

    findings = keep_most_recent_findings(findings, MAXIMUM_FINDINGS_TO_GROUP)

    started_at = perf_counter()
    vectors = embedder.embed([select_embedding_text(finding) for finding in findings])
    logger.info(
        "sources.grouping.embedded",
        findings=len(findings),
        seconds=round(perf_counter() - started_at, 1),
    )

    started_at = perf_counter()
    labels = cluster_distances(build_distance_matrix(findings, vectors), DISTANCE_THRESHOLD)
    logger.info("sources.grouping.clustered", seconds=round(perf_counter() - started_at, 1))

    groups = (
        build_group(findings, vectors, member_indexes)
        for member_indexes in partition_indexes_by_label(labels)
    )

    recurring = tuple(
        group for group in groups if group.pull_request_count >= minimum_pull_requests_per_group
    )

    return make_labels_distinct(recurring)
