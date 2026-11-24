from antibody.action.artifact.schema import UnpublishedPatch
from antibody.action.steps.publish.schema import PreparedPullRequest, PublishOutcome


def render_pull_request(prepared: PreparedPullRequest) -> str:
    """Render one prepared pull request for a dry run."""
    paths = "\n".join(f"  {change.path}" for change in prepared.files)

    return (
        f"=== {prepared.branch_name} [{', '.join(prepared.label_names)}]\n"
        f"title: {prepared.title}\nfiles:\n{paths}\n\n{prepared.body}"
    )


def render_unpublished_patch(unpublished: UnpublishedPatch) -> str:
    """Render a patch that was proposed but is not published, with why it stopped."""
    files = "\n".join(
        f"--- {change.path} ({change.action.value})\n{change.content or ''}"
        for change in unpublished.patch.files
    )
    reasons = "; ".join(unpublished.reasons)

    heading = f"=== unpublished patch (never opened): {unpublished.patch.title}"

    return f"{heading}\nreasons: {reasons}\n{files}"


def render_outcome(outcome: PublishOutcome) -> str:
    """Render the pull requests a run would open and the patches it refused."""
    parts = [render_pull_request(prepared) for prepared in outcome.pull_requests]
    parts.extend(render_unpublished_patch(item) for item in outcome.unpublished)
    parts.extend(f"refused: {item.patch.title}: {item.reason}" for item in outcome.refused)

    return "\n".join(parts) or "No pull request to open."
