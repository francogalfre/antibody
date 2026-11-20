from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.run import run_agent_step
from antibody.action.steps.collect.run import run_collect_step
from antibody.action.steps.judge.run import run_judge_step
from antibody.action.steps.publish.run import run_publish_step
from antibody.action.steps.publish.schema import PublishOutcome
from antibody.action.steps.schema import StepContext
from antibody.action.steps.trial.run import run_trial_step
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.schema import Embedder


async def run_pipeline(
    context: StepContext,
    client: GitHubClient,
    transport: HttpTransport,
    embedder: Embedder,
    *,
    is_dry_run: bool,
) -> PublishOutcome:
    """Run the jobs and steps one after the other, for a local run."""
    await run_collect_step(context, client)
    await run_agent_step(context, transport, embedder)
    await run_trial_step(context)
    await run_judge_step(context)

    return await run_publish_step(context, client, transport, is_dry_run=is_dry_run)
