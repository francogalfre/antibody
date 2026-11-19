import structlog

from antibody.action.adapters.runner import build_command_runner
from antibody.action.oidc.key import resolve_model_key
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.key import export_model_key
from antibody.action.steps.schema import StepContext
from antibody.action.steps.trial.judge import ModelTrialJudge
from antibody.action.steps.trial.limits import CODING_AGENT_VARIABLES
from antibody.action.steps.trial.pick import list_task_pull_request_numbers, select_trial_candidate
from antibody.action.steps.trial.schema import TaskCommit, TrialCandidate
from antibody.action.steps.trial.task import find_first_task
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.preset.select import select_role_assignments
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.report.schema import RunReport
from antibody.contracts.trial.schema import TrialResult
from antibody.trial.command.schema import CommandRunner
from antibody.trial.compare.schema import TrialRequest
from antibody.trial.compare.trial import run_trial

logger = structlog.get_logger()


def build_trial_request(
    context: StepContext,
    configuration: AntibodyConfiguration,
    candidate: TrialCandidate,
    task: TaskCommit,
) -> TrialRequest:
    """Build the trial of one patch on one old task, with the coding agent credential."""
    credential = context.environment.coding_agent_token.get_secret_value()
    variable = CODING_AGENT_VARIABLES[configuration.trial_agent]

    return TrialRequest(
        group_fingerprint=candidate.group.fingerprint,
        agent=configuration.trial_agent,
        task_pull_request_number=task.pull_request_number,
        task_title=task.title,
        task_description=task.description,
        repository_directory=context.checkout_directory,
        workspace_directory=context.checkout_directory,
        base_commit_sha=task.base_commit_sha,
        patch=candidate.patch,
        credential_environment={variable: credential},
    )


async def run_guarded_trial(
    runner: CommandRunner, judge: ModelTrialJudge, request: TrialRequest
) -> tuple[TrialResult, ...]:
    """Run the trial, and report no result when the coding agent cannot start."""
    try:
        return (await run_trial(runner, judge, request),)

    except OSError as error:
        logger.warning("trial_coding_agent_unavailable", error=str(error))

        return ()


async def run_selected_trial(
    context: StepContext,
    transport: HttpTransport,
    configuration: AntibodyConfiguration,
    report: RunReport,
) -> tuple[TrialResult, ...]:
    """Run the trial for the best patch of the run, when it has an old task to repeat."""
    candidate = select_trial_candidate(report)

    if candidate is None:
        return ()

    runner = build_command_runner(context.checkout_directory, {}, context.process_environment)
    numbers = list_task_pull_request_numbers(candidate.group)
    task = find_first_task(runner, context.checkout_directory, numbers)

    if task is None:
        return ()

    key = resolve_model_key(context.environment, transport)
    export_model_key(configuration.model_provider, key, context.process_environment)
    roles = select_role_assignments(configuration.model_provider, configuration.model_preset)
    budget = SequentialBudget(limit_in_dollars=configuration.budget_in_dollars_per_run)
    judge = ModelTrialJudge(judge=roles.judge, budget=budget, rubric=candidate.group.label)

    request = build_trial_request(context, configuration, candidate, task)

    return await run_guarded_trial(runner, judge, request)
