from antibody.action.adapters.workflows import list_created_workflow_paths
from antibody.action.oidc.report import post_run_report
from antibody.action.oidc.schema import HttpTransport
from antibody.action.remote.read import read_remote_state
from antibody.action.remote.write import write_remote_state
from antibody.action.steps.publish.batch import prepare_all_pull_requests
from antibody.action.steps.publish.finalize import finalize_report
from antibody.action.steps.publish.inputs import load_publish_inputs
from antibody.action.steps.publish.log import log_pull_request, log_unpublished_patch
from antibody.action.steps.publish.open import open_prepared_pull_request
from antibody.action.steps.publish.schema import PreparedPullRequest, PublishOutcome
from antibody.action.steps.publish.select import limit_to_open_slots, validate_patches
from antibody.action.steps.publish.state import build_next_state
from antibody.action.steps.schema import StepContext
from antibody.github.client.schema import GitHubClient


async def open_all(
    context: StepContext, client: GitHubClient, prepared: tuple[PreparedPullRequest, ...]
) -> tuple[PreparedPullRequest, ...]:
    """Open every prepared pull request, one after the other."""
    repository = context.environment.repository
    base_branch = await client.read_default_branch(repository)

    return tuple(
        [
            await open_prepared_pull_request(client, repository, base_branch, item)
            for item in prepared
        ]
    )


async def run_publish_step(
    context: StepContext, client: GitHubClient, transport: HttpTransport, *, is_dry_run: bool
) -> PublishOutcome:
    """Validate every patch again, open one pull request per patch and report the run.

    This step holds the write token, no model key, and never reads comment text.
    """
    stored_state = await read_remote_state(client, context.environment.repository)
    inputs = load_publish_inputs(context, stored_state)
    report = inputs.bundle.report
    should_write = not (is_dry_run or inputs.configuration.is_dry_run)

    created_workflows = list_created_workflow_paths(inputs.state)
    accepted, refused = validate_patches(
        report.patches, context.checkout_directory, created_workflows
    )
    patches = await limit_to_open_slots(
        client, context.environment.repository, inputs.configuration, accepted
    )

    next_state = build_next_state(inputs.state, inputs.bundle, patches, context.now)
    prepared = prepare_all_pull_requests(inputs, patches)
    opened = await open_all(context, client, prepared) if should_write else prepared

    await write_remote_state(
        client, context.environment.repository, next_state, is_dry_run=not should_write
    )

    final_report = finalize_report(report, opened, refused, inputs.trials, inputs.trial_notes)

    for item in opened:
        log_pull_request(item)

    for unpublished in inputs.bundle.unpublished_patches:
        log_unpublished_patch(unpublished, final_report)

    if should_write:
        post_run_report(context.environment, transport, final_report)

    return PublishOutcome(
        pull_requests=opened,
        refused=refused,
        report=final_report,
        unpublished=inputs.bundle.unpublished_patches,
    )
