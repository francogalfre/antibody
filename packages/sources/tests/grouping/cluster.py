from antibody.sources.grouping.cluster import cluster_vectors

THRESHOLD = 0.25


def test_vectors_in_the_same_direction_share_a_cluster() -> None:
    vectors = [[1.0, 0.0], [0.99, 0.05], [0.0, 1.0], [0.05, 0.99]]

    labels = cluster_vectors(vectors, THRESHOLD)

    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]


def test_chain_of_loosely_related_vectors_does_not_collapse_into_one_cluster() -> None:
    vectors = [[1.0, 0.0], [0.8192, 0.5736], [0.3420, 0.9397]]

    labels = cluster_vectors(vectors, THRESHOLD)

    assert len(set(labels)) == 2


def test_fewer_than_two_vectors_get_one_label_each() -> None:
    assert cluster_vectors([], THRESHOLD) == []
    assert cluster_vectors([[1.0, 0.0]], THRESHOLD) == [0]
