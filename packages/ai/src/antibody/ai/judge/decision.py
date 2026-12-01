from typing import Annotated

import structlog
from pydantic import Field, create_model
from pydantic_ai import Agent, BoolCriteria
from pydantic_ai.exceptions import ModelAPIError
from pydantic_ai.models.decision import DecisionModelSettings

from antibody.ai.judge.limits import (
    JUDGE_BOOLEAN_THRESHOLD,
    PROBLEM_STATEMENT_MAX_CHARACTERS,
    REPORT_EXCERPT_MAX_CHARACTERS,
)
from antibody.ai.judge.messages import (
    DECISION_NOT_REPEATED_EXPLANATION,
    DECISION_REPEATED_EXPLANATION,
    JUDGE_FRAMING,
    REPETITION_FALSE,
    REPETITION_QUESTION,
    REPETITION_TRUE,
)
from antibody.ai.judge.schema import DecisionJudgeRequest, RepetitionAnswer
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.safety.block import escape_untrusted_text, render_untrusted_block
from antibody.contracts.trial.enums import JudgeMethod
from antibody.contracts.trial.schema import JudgeVerdict

logger = structlog.get_logger()


def build_repetition_question(problem_statement: str) -> type[RepetitionAnswer]:
    """Build the one yes or no question, with the original problem as its criteria.

    Args:
        problem_statement: The problem the original review comments described.

    Returns:
        An output model with one bool field whose yes outcome names the problem.
    """
    problem = escape_untrusted_text(problem_statement[:PROBLEM_STATEMENT_MAX_CHARACTERS])
    criteria = BoolCriteria(true=REPETITION_TRUE.format(problem=problem), false=REPETITION_FALSE)

    return create_model(
        "RepetitionAnswer",
        __base__=RepetitionAnswer,
        is_problem_repeated=(Annotated[bool, criteria], Field(description=REPETITION_QUESTION)),
    )


def build_decision_judge(request: DecisionJudgeRequest) -> Agent[None, RepetitionAnswer]:
    """Create the judge that answers whether the problem came back, on a decision model.

    Args:
        request: The problem statement and the decision model assignment.

    Returns:
        An agent with a single yes or no output. It writes no text.
    """
    return Agent(
        request.decision.model,
        output_type=build_repetition_question(request.problem_statement),
        instructions=JUDGE_FRAMING,
        model_settings=DecisionModelSettings(decision_boolean_threshold=JUDGE_BOOLEAN_THRESHOLD),
        name="antibody_judge_decision",
    )


async def judge_with_decision_model(request: DecisionJudgeRequest) -> JudgeVerdict:
    """Ask a decision model one question about an agent report no check could decide.

    Args:
        request: The problem statement, a short excerpt of the report, the model and the budget.

    Returns:
        A model verdict whose explanation is a fixed sentence.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
        ModelBehaviorError: When the decision model cannot produce a valid answer.
    """
    excerpt = request.report_excerpt[-REPORT_EXCERPT_MAX_CHARACTERS:]

    call = BudgetedCall(
        role=AgentRole.JUDGE,
        prompt=render_untrusted_block("agent_report", "report", excerpt),
        prices=request.decision.prices,
        budget=request.budget,
        dependencies=None,
    )

    run = await run_with_budget(build_decision_judge(request), call)

    is_repeated = run.output.is_problem_repeated
    explanation = (
        DECISION_REPEATED_EXPLANATION if is_repeated else DECISION_NOT_REPEATED_EXPLANATION
    )

    return JudgeVerdict(
        is_problem_repeated=is_repeated, method=JudgeMethod.MODEL, explanation=explanation
    )


async def try_judge_with_decision_model(request: DecisionJudgeRequest) -> JudgeVerdict | None:
    """Ask the decision model, and give up quietly when it cannot answer.

    Args:
        request: The problem statement, a short excerpt of the report, the model and the budget.

    Returns:
        A model verdict, or None when the service, the budget or the answer failed, so the run
        stays undetermined.
    """
    try:
        return await judge_with_decision_model(request)

    except (BudgetExhaustedError, ModelBehaviorError, ModelAPIError) as error:
        logger.warning("judge.decision_model_unavailable", reason=type(error).__name__)

    return None
