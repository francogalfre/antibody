from antibody.contracts.finding.schema import Finding
from antibody.sources.evidence.limits import (
    CODE_EXCERPT_MARKER,
    CODE_EXCERPT_MAXIMUM_LENGTH_IN_CHARACTERS,
    CODE_EXCERPT_MAXIMUM_LINES,
)


def trim_diff_hunk(diff_hunk: str) -> str:
    """Keep the lines of a diff hunk that sit next to the commented line.

    Args:
        diff_hunk: The hunk GitHub shows above a review comment.

    Returns:
        The last lines of the hunk, capped in length. They are the ones closest to the
        comment.
    """
    lines = diff_hunk.strip().splitlines()[-CODE_EXCERPT_MAXIMUM_LINES:]
    excerpt = "\n".join(lines)

    return excerpt[-CODE_EXCERPT_MAXIMUM_LENGTH_IN_CHARACTERS:]


def attach_code_excerpt(finding: Finding | None, diff_hunk: str | None) -> Finding | None:
    """Add the code a comment points at after the comment text.

    Args:
        finding: A parsed finding, or None when the parser dropped the comment.
        diff_hunk: The diff hunk of the review thread, or None.

    Returns:
        The finding with the excerpt after its body, unchanged when there is no excerpt.
    """
    if finding is None or not diff_hunk or not diff_hunk.strip():
        return finding

    body = f"{finding.body}{CODE_EXCERPT_MARKER}{trim_diff_hunk(diff_hunk)}"

    return finding.model_copy(update={"body": body})


def strip_code_excerpt(body: str) -> str:
    """Remove the code excerpt from a body so only the comment text is left.

    Args:
        body: A finding body that may carry a code excerpt.

    Returns:
        The comment text before the excerpt marker.
    """
    return body.split(CODE_EXCERPT_MARKER, maxsplit=1)[0]
