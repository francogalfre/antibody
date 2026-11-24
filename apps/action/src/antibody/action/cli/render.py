from antibody.action.artifact.schema import UnpublishedPatch
from antibody.action.steps.publish.prepare import build_body_input
from antibody.action.steps.publish.schema import PreparedPullRequest, PublishOutcome
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.contracts.report.schema import RunReport


def render_pull_request(prepared: PreparedPullRequest) -> str:
    """Render one prepared pull request for a dry run."""
    paths = "\n".join(f"  {change.path}" for change in prepared.files)

    return (
        f"=== {prepared.branch_name} [{', '.join(prepared.label_names)}]\n"
        f"title: {prepared.title}\nfiles:\n{paths}\n\n{prepared.body}"
    )


def render_unpublished_patch(unpublished: UnpublishedPatch, report: RunReport) -> str:
    """Render a patch that was proposed but is not published: why it stopped, title and body."""
    patch = unpublished.patch
    reasons = "; ".join(unpublished.reasons)
    title = build_pull_request_title(patch, report.repository)
    body = render_pull_request_body(build_body_input(patch, report, ()))
    files = "\n".join(
        f"--- {change.path} ({change.action.value})\n{change.content or ''}"
        for change in patch.files
    )

    return (
        f"=== unpublished patch (never opened): {patch.title}\n"
        f"reasons: {reasons}\ntitle: {title}\n\n{body}\n{files}"
    )


def render_outcome(outcome: PublishOutcome) -> str:
    """Render the pull requests a run would open and the patches it refused."""
    parts = [render_pull_request(prepared) for prepared in outcome.pull_requests]
    parts.extend(render_unpublished_patch(item, outcome.report) for item in outcome.unpublished)
    parts.extend(f"refused: {item.patch.title}: {item.reason}" for item in outcome.refused)

    return "\n".join(parts) or "No pull request to open."
