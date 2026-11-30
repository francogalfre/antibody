import structlog

from antibody.action.artifact.schema import UnpublishedPatch
from antibody.action.steps.publish.prepare import build_body_input
from antibody.action.steps.publish.schema import PreparedPullRequest
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.contracts.report.schema import RunReport

logger = structlog.get_logger()


def log_pull_request(prepared: PreparedPullRequest) -> None:
    """Log the title and the whole body of a pull request, as it is or would be published."""
    logger.info(
        "publish.pull_request",
        branch=prepared.branch_name,
        url=prepared.url,
        title=prepared.title,
        body=prepared.body,
    )


def log_unpublished_patch(unpublished: UnpublishedPatch, report: RunReport) -> None:
    """Log the title and the body of a patch that was proposed but never opened."""
    patch = unpublished.patch

    logger.info(
        "publish.unpublished_patch",
        reasons=unpublished.reasons,
        title=build_pull_request_title(patch, report.repository),
        body=render_pull_request_body(build_body_input(patch, report, ())),
    )
