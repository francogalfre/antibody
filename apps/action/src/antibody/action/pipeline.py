from antibody.action.steps.agent.run import run_agent_step
from antibody.action.steps.collect.run import run_collect_step
from antibody.action.steps.judge.run import run_judge_step
from antibody.action.steps.publish.run import run_publish_step
from antibody.action.steps.publish.schema import PublishOutcome
from antibody.action.steps.schema import PipelineTools, StepContext
from antibody.action.steps.trial.run import run_trial_step


async def run_pipeline(
    context: StepContext, tools: PipelineTools, *, is_dry_run: bool
) -> PublishOutcome:
    """Run the jobs and steps one after the other, for a local run."""
    await run_collect_step(context, tools.client)
    await run_agent_step(context, tools.transport, tools.embedder, tools.services)
    await run_trial_step(context)
    await run_judge_step(context)

    publish_client = tools.client if tools.publish_client is None else tools.publish_client

    return await run_publish_step(context, publish_client, tools.transport, is_dry_run=is_dry_run)
