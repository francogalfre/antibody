import structlog

from antibody.action.adapters.commands import detect_check_commands
from antibody.action.adapters.runner import build_command_runner
from antibody.action.steps.schema import StepContext
from antibody.action.steps.trial.judge import CheckTrialJudge
from antibody.action.steps.trial.limits import (
    CODING_AGENT_UNAVAILABLE_NOTE,
    CODING_AGENT_VARIABLES,
    NO_TASK_NOTE,
)
from antibody.action.steps.trial.pick import list_task_pull_request_numbers, select_trial_candidate
from antibody.action.steps.trial.schema import TaskCommit, TrialCandidate, TrialOutcome
from antibody.action.steps.trial.task import find_first_task
from antibody.action.steps.trial.undetermined import describe_problem, list_undetermined_runs
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.group.schema import Group
from antibody.contracts.report.schema import RunReport
from antibody.trial.agent.errors import CodingAgentUnavailableError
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
    runner: CommandRunner, judge: CheckTrialJudge, request: TrialRequest, group: Group
) -> TrialOutcome:
    """Run the trial, and say so in the report when the coding agent cannot start.

    Runs no check could decide are kept with their report for the judge step.
    """
    try:
        result = await run_trial(runner, judge, request)
        return TrialOutcome(
            results=(result,),
            notes=(),
            problem_statement=describe_problem(group),
            undetermined_runs=list_undetermined_runs(0, result, judge.report_excerpts),
        )

    except CodingAgentUnavailableError as error:
        logger.warning("trial_coding_agent_unavailable", agent=str(error))

        return TrialOutcome(results=(), notes=(CODING_AGENT_UNAVAILABLE_NOTE,))


async def run_selected_trial(
    context: StepContext, configuration: AntibodyConfiguration, report: RunReport
) -> TrialOutcome:
    """Run the trial for the best patch of the run, when it has an old task to repeat."""
    candidate = select_trial_candidate(report)

    if candidate is None:
        return TrialOutcome(results=(), notes=())

    commands = detect_check_commands(context.checkout_directory)
    runner = build_command_runner(context.checkout_directory, commands, context.process_environment)
    numbers = list_task_pull_request_numbers(candidate.group)
    task = find_first_task(runner, context.checkout_directory, numbers)

    if task is None:
        return TrialOutcome(results=(), notes=(NO_TASK_NOTE,))

    judge = CheckTrialJudge(runner, commands, candidate.patch)
    request = build_trial_request(context, configuration, candidate, task)

    return await run_guarded_trial(runner, judge, request, candidate.group)
