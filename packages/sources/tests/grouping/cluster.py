from antibody.sources.grouping.cluster import cluster_distances

THRESHOLD = 0.25


def test_close_findings_share_a_cluster() -> None:
    distances = [
        [0.0, 0.1, 0.9, 0.9],
        [0.1, 0.0, 0.9, 0.9],
        [0.9, 0.9, 0.0, 0.1],
        [0.9, 0.9, 0.1, 0.0],
    ]

    labels = cluster_distances(distances, THRESHOLD)

    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]


def test_chain_of_loosely_related_findings_does_not_collapse_into_one_cluster() -> None:
    distances = [[0.0, 0.2, 0.5], [0.2, 0.0, 0.2], [0.5, 0.2, 0.0]]

    labels = cluster_distances(distances, THRESHOLD)

    assert len(set(labels)) == 2


def test_fewer_than_two_findings_get_one_label_each() -> None:
    assert cluster_distances([], THRESHOLD) == []
    assert cluster_distances([[0.0]], THRESHOLD) == [0]
