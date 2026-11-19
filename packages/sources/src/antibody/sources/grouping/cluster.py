from sklearn.cluster import AgglomerativeClustering

from antibody.sources.grouping.limits import MINIMUM_VECTORS_TO_CLUSTER
from antibody.sources.grouping.schema import ClusterModel


def label_vectors(
    model: ClusterModel, vectors: list[list[float]], distance_threshold: float
) -> list[int]:
    """Configure a model for threshold clustering on cosine distance and read its labels.

    Args:
        model: An agglomerative clustering model.
        vectors: One embedding per finding.
        distance_threshold: Clusters merge while their average cosine distance is below this.

    Returns:
        A cluster label for each vector, in the same order.
    """
    model.set_params(
        n_clusters=None, metric="cosine", linkage="average", distance_threshold=distance_threshold
    )

    return model.fit_predict(vectors).tolist()


def cluster_vectors(vectors: list[list[float]], distance_threshold: float) -> list[int]:
    """Cluster vectors with average-linkage agglomerative clustering on cosine distance.

    Average linkage compares whole clusters, so a chain of loosely related findings does
    not merge into one giant group.

    Args:
        vectors: One embedding per finding.
        distance_threshold: Clusters merge while their average cosine distance is below this.

    Returns:
        A cluster label for each vector, in the same order.
    """
    if len(vectors) < MINIMUM_VECTORS_TO_CLUSTER:
        return [0] * len(vectors)

    return label_vectors(AgglomerativeClustering(), vectors, distance_threshold)
