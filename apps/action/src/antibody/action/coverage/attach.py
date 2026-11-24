from antibody.action.coverage.chunks import build_chunks
from antibody.action.coverage.limits import MAXIMUM_COVERAGES_PER_GROUP, MINIMUM_SIMILARITY
from antibody.action.coverage.schema import HarnessChunk
from antibody.action.coverage.similarity import compute_cosine_similarity
from antibody.contracts.group.schema import Group, HarnessCoverage
from antibody.contracts.harness.schema import HarnessFile
from antibody.sources.grouping.schema import Embedder
from antibody.sources.grouping.words import select_embedding_text


def find_best_similarity_per_path(
    chunks: tuple[HarnessChunk, ...],
    chunk_vectors: list[list[float]],
    finding_vectors: list[list[float]],
) -> dict[str, tuple[float, bool]]:
    """Find how close each harness file gets to any finding of a group.

    Args:
        chunks: The harness paragraphs.
        chunk_vectors: The embedding of each paragraph.
        finding_vectors: The embedding of each finding.

    Returns:
        For each path, its best similarity and whether a tool enforces it.
    """
    best: dict[str, tuple[float, bool]] = {}

    for chunk, chunk_vector in zip(chunks, chunk_vectors, strict=True):
        similarity = max(
            compute_cosine_similarity(chunk_vector, vector) for vector in finding_vectors
        )

        if similarity > best.get(chunk.path, (0.0, False))[0]:
            best[chunk.path] = (similarity, chunk.is_enforced)

    return best


def attach_to_group(
    group: Group,
    chunks: tuple[HarnessChunk, ...],
    chunk_vectors: list[list[float]],
    embedder: Embedder,
) -> Group:
    """Give a group the harness files that already speak to its problem.

    Args:
        group: A recurring group.
        chunks: The harness paragraphs.
        chunk_vectors: The embedding of each paragraph.
        embedder: Turns finding texts into vectors.

    Returns:
        The group with its closest harness files, best first.
    """
    finding_vectors = embedder.embed([select_embedding_text(item) for item in group.findings])
    best = find_best_similarity_per_path(chunks, chunk_vectors, finding_vectors)

    ranked = sorted(best.items(), key=lambda entry: entry[1][0], reverse=True)
    coverage = tuple(
        HarnessCoverage(path=path, similarity=similarity, is_enforced=is_enforced)
        for path, (similarity, is_enforced) in ranked
        if similarity >= MINIMUM_SIMILARITY
    )

    return group.model_copy(update={"harness_coverage": coverage[:MAXIMUM_COVERAGES_PER_GROUP]})


def attach_harness_coverage(
    groups: tuple[Group, ...], harness_files: tuple[HarnessFile, ...], embedder: Embedder
) -> tuple[Group, ...]:
    """Attach to each group the harness files that already mention its problem.

    Args:
        groups: The groups the engineer may work on.
        harness_files: The harness files of the checkout.
        embedder: Turns texts into vectors.

    Returns:
        The groups in the same order. Nothing is embedded when there is no group or no text.
    """
    chunks = build_chunks(harness_files)

    if not groups or not chunks:
        return groups

    chunk_vectors = embedder.embed([chunk.text for chunk in chunks])

    return tuple(attach_to_group(group, chunks, chunk_vectors, embedder) for group in groups)
