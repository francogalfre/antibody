from pathlib import Path

from antibody.contracts.trial.limits import RUNS_PER_SIDE
from antibody.contracts.trial.schema import JudgeVerdict
from antibody.trial.agent.run import run_coding_agent
from antibody.trial.agent.schema import CodingAgentRequest
from antibody.trial.command.schema import CommandRunner
from antibody.trial.compare.enums import TrialSide
from antibody.trial.compare.schema import RunToJudge, TrialJudge, TrialRequest
from antibody.trial.worktree.apply import apply_patch_to_worktree
from antibody.trial.worktree.create import add_worktree, remove_worktree
from antibody.trial.worktree.schema import WorktreeRequest


def build_worktree_request(
    request: TrialRequest, side: TrialSide, run_index: int
) -> WorktreeRequest:
    """Name a fresh worktree for one run, inside the workspace.

    Args:
        request: The trial being run.
        side: Which side the run belongs to.
        run_index: Position of the run on its side.

    Returns:
        The worktree request for the base commit.
    """
    return WorktreeRequest(
        repository_directory=request.repository_directory,
        workspace_directory=request.workspace_directory,
        worktree_directory=request.workspace_directory / f"{side.value}-{run_index}",
        commit_sha=request.base_commit_sha,
    )


def build_agent_request(request: TrialRequest, worktree_directory: Path) -> CodingAgentRequest:
    """Build the coding agent request from the old task, never from review comments.

    Args:
        request: The trial being run.
        worktree_directory: The worktree the agent works in.

    Returns:
        The coding agent request.
    """
    return CodingAgentRequest(
        agent=request.agent,
        task_title=request.task_title,
        task_description=request.task_description,
        worktree_directory=worktree_directory,
        credential_environment=request.credential_environment,
    )


def run_agent_in_worktree(
    runner: CommandRunner, request: TrialRequest, side: TrialSide, worktree_directory: Path
) -> RunToJudge:
    """Apply the patch when this is the patched side, then run the coding agent.

    Args:
        runner: Runs the coding agent.
        request: The trial being run.
        side: Which side the run belongs to.
        worktree_directory: A fresh worktree at the base commit.

    Returns:
        What the judge needs to look at.
    """
    is_patch_applied = side is TrialSide.WITH_PATCH

    if is_patch_applied:
        apply_patch_to_worktree(worktree_directory, request.patch)

    report = run_coding_agent(runner, build_agent_request(request, worktree_directory))

    return RunToJudge(
        worktree_directory=worktree_directory,
        is_patch_applied=is_patch_applied,
        agent_report=report,
    )


async def run_once(
    runner: CommandRunner, judge: TrialJudge, request: TrialRequest, side: TrialSide, run_index: int
) -> JudgeVerdict:
    """Run the coding agent once in a clean worktree and ask the judge about it.

    Args:
        runner: Runs git and the coding agent.
        judge: Decides whether the problem repeated.
        request: The trial being run.
        side: Which side the run belongs to.
        run_index: Position of the run on its side.

    Returns:
        The judge's verdict for this run.
    """
    worktree_request = build_worktree_request(request, side, run_index)
    add_worktree(runner, worktree_request)

    try:
        run = run_agent_in_worktree(runner, request, side, worktree_request.worktree_directory)

        return await judge.judge_run(run)

    finally:
        remove_worktree(runner, worktree_request)


async def run_side(
    runner: CommandRunner, judge: TrialJudge, request: TrialRequest, side: TrialSide
) -> tuple[JudgeVerdict, ...]:
    """Run every run of one side, one after the other, each in its own worktree.

    Args:
        runner: Runs git and the coding agent.
        judge: Decides whether the problem repeated.
        request: The trial being run.
        side: Which side to run.

    Returns:
        One verdict per run.
    """
    verdicts = [
        await run_once(runner, judge, request, side, run_index)
        for run_index in range(RUNS_PER_SIDE)
    ]

    return tuple(verdicts)
