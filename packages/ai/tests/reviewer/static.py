from collections.abc import Callable, Iterator, Sequence

import pytest
from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage, ModelRequest
from pydantic_ai.models import override_allow_model_requests
from pydantic_ai.models.function import FunctionModel

from antibody.ai.reviewer.agent import review_patch
from antibody.ai.reviewer.paths import PROMPT_PATH
from antibody.ai.reviewer.questions import REVIEW_FRAMING, TESTABLE_QUESTION
from antibody.ai.reviewer.schema import ReviewRequest
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.fake import ScriptedDecisionModel
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]

REVIEW_PRICES = ModelPrices(1.0, 1.0)


@pytest.fixture(autouse=True)
def allow_scripted_requests() -> Iterator[None]:
    with override_allow_model_requests(allow_model_requests=True):
        yield


def test_the_reviewer_prompt_forbids_rejecting_for_missing_execution() -> None:
    prompt = PROMPT_PATH.read_text().casefold()

    assert "static review only" in prompt
    assert "never reject because a check" in prompt


def test_the_decision_framing_says_nothing_was_executed() -> None:
    assert "never executed" in REVIEW_FRAMING
    assert "never fail an item because nothing was run" in REVIEW_FRAMING
    assert "without running anything" in TESTABLE_QUESTION


async def test_the_language_reviewer_receives_the_static_review_rule(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    assert allowed_patch.check_results == ()

    decision = ScriptedDecisionModel({}, is_unavailable=True)
    language_model, received = build_scripted_model(
        [("output", {"is_approved": True, "reasons": ["The rule reads as correct."]})]
    )
    request = ReviewRequest(
        case_file=case_file,
        patch=allowed_patch,
        reviewer=ModelAssignment(model=language_model, prices=REVIEW_PRICES),
        budget=SequentialBudget(limit_in_dollars=1.0),
        decision=ModelAssignment(model=decision, prices=REVIEW_PRICES),
    )

    verdict = await review_patch(request)

    first_request = received[0][0]
    assert isinstance(first_request, ModelRequest)
    assert first_request.instructions is not None
    assert "Static review only" in first_request.instructions
    assert verdict.is_approved
