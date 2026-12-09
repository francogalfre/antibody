from pathlib import Path

from antibody.action.cli.checkout import read_checkout_text
from antibody.action.cli.diff import render_unified_diff
from antibody.action.cli.schema import DryRunDocument

DOCUMENT_FILE_NAME = "pull-request.md"
UNPUBLISHED_HEADING = "Unpublished, never opened: {reasons}"


def render_document(document: DryRunDocument, checkout_directory: Path) -> str:
    """Render a proposed pull request as markdown: title, body and the diff of every file."""
    diffs = "\n".join(
        render_unified_diff(
            change.path, read_checkout_text(checkout_directory, change.path), change.content
        )
        for change in document.files
    )
    unpublished = (
        UNPUBLISHED_HEADING.format(reasons="; ".join(document.unpublished_reasons)) + "\n\n"
        if document.unpublished_reasons
        else ""
    )

    return (
        f"{unpublished}# {document.title}\n\n{document.body}\n\n## Diff\n\n```diff\n{diffs}\n```\n"
    )


def save_dry_run_documents(
    documents: tuple[DryRunDocument, ...], checkout_directory: Path, output_directory: Path
) -> tuple[Path, ...]:
    """Write one pull-request.md per proposed pull request, each in its own numbered folder.

    Args:
        documents: The proposed pull requests.
        checkout_directory: The checkout the diffs are made against.
        output_directory: Where the folders are created.

    Returns:
        The paths of the written files.
    """
    paths: list[Path] = []

    for position, document in enumerate(documents, start=1):
        folder = output_directory / str(position)
        folder.mkdir(parents=True, exist_ok=True)

        path = folder / DOCUMENT_FILE_NAME
        path.write_text(render_document(document, checkout_directory), encoding="utf-8")
        paths.append(path)

    return tuple(paths)
