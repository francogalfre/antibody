from antibody.action.cli.schema import DryRunDocument
from antibody.action.steps.publish.prepare import build_body_input
from antibody.action.steps.publish.schema import PublishOutcome
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.contracts.patch.enums import PatchAction
from antibody.github.publish.schema import FileChange


def build_dry_run_documents(outcome: PublishOutcome) -> tuple[DryRunDocument, ...]:
    """List every proposed pull request of a run: the ones to open and the unpublished ones.

    Args:
        outcome: What the publish step decided.

    Returns:
        One document per proposed pull request, with its files and, when unpublished, why.
    """
    prepared = tuple(
        DryRunDocument(title=item.title, body=item.body, files=item.files)
        for item in outcome.pull_requests
    )
    unpublished = tuple(
        DryRunDocument(
            title=build_pull_request_title(item.patch, outcome.report.repository),
            body=render_pull_request_body(build_body_input(item.patch, outcome.report, ())),
            files=tuple(
                FileChange(
                    path=change.path,
                    content=None if change.action is PatchAction.DELETE else change.content,
                )
                for change in item.patch.files
            ),
            unpublished_reasons=item.reasons,
        )
        for item in outcome.unpublished
    )

    return (*prepared, *unpublished)
