import sys

from antibody.action.connection.connect import connect_with_token
from antibody.action.oidc.transport import HttpxTransport
from antibody.action.steps.agent.gate import should_run_agent_step
from antibody.action.steps.agent.run import run_agent_step
from antibody.action.steps.collect.run import run_collect_step
from antibody.action.steps.enums import StepName
from antibody.action.steps.judge.run import run_judge_step
from antibody.action.steps.publish.identity.connect import connect_for_publish
from antibody.action.steps.publish.run import run_publish_step
from antibody.action.steps.schema import StepContext
from antibody.action.steps.trial.guard import ensure_no_decision_key
from antibody.action.steps.trial.run import run_trial_step
from antibody.sources.grouping.embed import FastEmbedEmbedder


async def execute_step(name: StepName, context: StepContext) -> None:
    """Run the one job the workflow asked for."""
    token = context.environment.github_token

    match name:
        case StepName.COLLECT:
            await run_collect_step(context, connect_with_token(token))
        case StepName.AGENT:
            transport = HttpxTransport()

            if should_run_agent_step(context, transport):
                await run_agent_step(context, transport, FastEmbedEmbedder())
        case StepName.TRIAL:
            ensure_no_decision_key(context.environment)
            await run_trial_step(context)
        case StepName.JUDGE:
            await run_judge_step(context)
        case StepName.PUBLISH:
            transport = HttpxTransport()
            client = await connect_for_publish(context, transport, sys.stdout)

            await run_publish_step(context, client, transport, is_dry_run=False)
