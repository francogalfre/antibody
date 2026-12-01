from pydantic_ai import Agent

from antibody.ai.judge.paths import PROMPT_PATH
from antibody.ai.judge.schema import DeterministicSignal, JudgeRequest, ModelJudgment
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.safety.block import render_untrusted_block
from antibody.contracts.trial.enums import JudgeMethod
from antibody.contracts.trial.schema import JudgeVerdict


def render_judge_request(request: JudgeRequest) -> str:
    """Render the rubric and the trial output as quoted blocks.

    Args:
        request: The original comment and the trial output.

    Returns:
        Text for the judge, with both texts escaped.
    """
    return "\n".join(
        [
            render_untrusted_block("original_comment", "rubric", request.original_comment),
            render_untrusted_block("trial_output", "output", request.trial_output),
        ]
    )


def judge_from_signal(signal: DeterministicSignal) -> JudgeVerdict:
    """Turn a lint rule or test result into the verdict.

    Args:
        signal: The deterministic result passed in by the pipeline.

    Returns:
        A verdict that repeats the problem when the check found it.
    """
    return JudgeVerdict(
        is_problem_repeated=signal.has_problem, method=signal.method, explanation=signal.detail
    )


async def judge_with_model(request: JudgeRequest) -> JudgeVerdict:
    """Ask the cheap model, with the original comment as the rubric.

    Args:
        request: The original comment, the trial output, the model and the budget.

    Returns:
        A verdict with the model method.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
        ModelBehaviorError: When the model cannot produce a valid judgment.
    """
    agent = Agent(
        request.judge.model,
        output_type=ModelJudgment,
        instructions=PROMPT_PATH.read_text(encoding="utf-8"),
        model_settings=request.judge.model_settings,
        name="antibody_judge",
    )

    call = BudgetedCall(
        role=AgentRole.JUDGE,
        prompt=render_judge_request(request),
        prices=request.judge.prices,
        budget=request.budget,
        dependencies=None,
    )

    run = await run_with_budget(agent, call)

    return JudgeVerdict(
        is_problem_repeated=run.output.is_problem_repeated,
        method=JudgeMethod.MODEL,
        explanation=run.output.explanation,
    )


async def decide_if_problem_repeated(request: JudgeRequest) -> JudgeVerdict:
    """Decide whether the problem came back, deterministic checks first.

    Args:
        request: The signal when one exists, otherwise the rubric for the model.

    Returns:
        The verdict. No model is called when a lint rule or test gave a signal.
    """
    if request.signal is not None:
        return judge_from_signal(request.signal)

    return await judge_with_model(request)
