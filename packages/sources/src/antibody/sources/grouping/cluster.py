from sklearn.cluster import AgglomerativeClustering

from antibody.sources.grouping.limits import MINIMUM_VECTORS_TO_CLUSTER
from antibody.sources.grouping.schema import ClusterModel


def label_distances(
    model: ClusterModel, distances: list[list[float]], distance_threshold: float
) -> list[int]:
    """Configure a model for threshold clustering on precomputed distances and read its labels.

    Args:
        model: An agglomerative clustering model.
        distances: The distance between every pair of findings.
        distance_threshold: Clusters merge while their average distance is below this.

    Returns:
        A cluster label for each finding, in the same order.
    """
    model.set_params(
        n_clusters=None,
        metric="precomputed",
        linkage="average",
        distance_threshold=distance_threshold,
    )

    return model.fit_predict(distances).tolist()


def cluster_distances(distances: list[list[float]], distance_threshold: float) -> list[int]:
    """Cluster findings with average-linkage agglomerative clustering on a distance matrix.

    Average linkage compares whole clusters, so a chain of loosely related findings does
    not merge into one giant group.

    Args:
        distances: The distance between every pair of findings.
        distance_threshold: Clusters merge while their average distance is below this.

    Returns:
        A cluster label for each finding, in the same order.
    """
    if len(distances) < MINIMUM_VECTORS_TO_CLUSTER:
        return [0] * len(distances)

    return label_distances(AgglomerativeClustering(), distances, distance_threshold)
