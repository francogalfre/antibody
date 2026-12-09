from antibody.action.coverage.eligible import is_file_able_to_cover
from antibody.action.coverage.limits import (
    CHUNK_SEPARATOR,
    ENFORCED_KINDS,
    MAXIMUM_CHUNK_CHARACTERS,
    MAXIMUM_CHUNKS,
    MINIMUM_CHUNK_CHARACTERS,
)
from antibody.action.coverage.schema import HarnessChunk
from antibody.contracts.harness.schema import HarnessFile


def split_harness_file(harness_file: HarnessFile) -> tuple[HarnessChunk, ...]:
    """Split a harness file into paragraphs that can be compared with a comment.

    Args:
        harness_file: A harness file with its text.

    Returns:
        One chunk per paragraph that is long enough, cut to the chunk length limit.
    """
    is_enforced = harness_file.kind in ENFORCED_KINDS
    paragraphs = (item.strip() for item in harness_file.content.split(CHUNK_SEPARATOR))

    return tuple(
        HarnessChunk(harness_file.path, paragraph[:MAXIMUM_CHUNK_CHARACTERS], is_enforced)
        for paragraph in paragraphs
        if len(paragraph) >= MINIMUM_CHUNK_CHARACTERS
    )


def build_chunks(harness_files: tuple[HarnessFile, ...]) -> tuple[HarnessChunk, ...]:
    """Split every harness file, keeping at most the chunk cap.

    Args:
        harness_files: The harness files of the checkout.

    Returns:
        The chunks in file order, only from files that can cover a repository rule.
    """
    chunks = tuple(
        chunk
        for harness_file in harness_files
        if is_file_able_to_cover(harness_file)
        for chunk in split_harness_file(harness_file)
    )

    return chunks[:MAXIMUM_CHUNKS]
