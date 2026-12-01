from collections.abc import Callable, Iterator, Sequence

import pytest
from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models import override_allow_model_requests
from pydantic_ai.models.function import FunctionModel

from antibody.ai.reviewer.agent import review_patch
from antibody.ai.reviewer.messages import (
    ADDRESSES_GROUP_REASON,
    APPROVAL_REASON,
    OVERALL_REJECTION_REASON,
    TESTABLE_REASON,
)
from antibody.ai.reviewer.schema import ReviewChecklist, ReviewRequest, ReviewVerdict
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.fake import ScriptedDecisionModel
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]

DECISION_PRICES = ModelPrices(0.042, 0.0)
LANGUAGE_PRICES = ModelPrices(1.0, 1.0)
CHECKLIST_NAMES = set(ReviewChecklist.model_fields)


@pytest.fixture(autouse=True)
def allow_scripted_decisions() -> Iterator[None]:
    with override_allow_model_requests(allow_model_requests=True):
        yield


def build_request(
    case_file: CaseFile,
    patch: Patch,
    decision: ScriptedDecisionModel,
    language_model: FunctionModel,
) -> ReviewRequest:
    return ReviewRequest(
        case_file=case_file,
        patch=patch,
        reviewer=ModelAssignment(model=language_model, prices=LANGUAGE_PRICES),
        budget=SequentialBudget(limit_in_dollars=1.0),
        decision=ModelAssignment(model=decision, prices=DECISION_PRICES),
    )


async def test_every_checklist_item_is_one_yes_or_no_question(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    decision = ScriptedDecisionModel({})
    language_model, _ = build_scripted_model([("output", {})])

    verdict = await review_patch(build_request(case_file, allowed_patch, decision, language_model))

    assert verdict == ReviewVerdict(is_approved=True, reasons=(APPROVAL_REASON,))
    assert set(decision.requests[0].questions) == CHECKLIST_NAMES
    assert all(question.type == "noul" for question in decision.requests[0].questions.values())


async def test_a_no_answer_rejects_with_the_fixed_sentence_of_that_item(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    decision = ScriptedDecisionModel({"addresses_group": 0.1, "has_testable_rules": 0.2})
    language_model, language_received = build_scripted_model([("output", {})])

    verdict = await review_patch(build_request(case_file, allowed_patch, decision, language_model))

    assert not verdict.is_approved
    assert verdict.reasons == (ADDRESSES_GROUP_REASON, TESTABLE_REASON)
    assert language_received == []


async def test_a_yes_below_the_review_threshold_is_not_a_yes(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    decision = ScriptedDecisionModel({"is_approved": 0.6})
    language_model, _ = build_scripted_model([("output", {})])

    verdict = await review_patch(build_request(case_file, allowed_patch, decision, language_model))

    assert verdict == ReviewVerdict(is_approved=False, reasons=(OVERALL_REJECTION_REASON,))


async def test_the_decision_model_never_receives_the_comment_unescaped(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    decision = ScriptedDecisionModel({})
    language_model, _ = build_scripted_model([("output", {})])

    await review_patch(build_request(case_file, allowed_patch, decision, language_model))

    assert "<untrusted_comment" in str(decision.requests[0].state)


async def test_the_language_model_reviews_when_the_decision_service_is_down(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    decision = ScriptedDecisionModel({}, is_unavailable=True)
    verdict = ReviewVerdict(is_approved=False, reasons=("rule is not testable",))
    language_model, language_received = build_scripted_model(
        [("output", verdict.model_dump(mode="json"))]
    )

    result = await review_patch(build_request(case_file, allowed_patch, decision, language_model))

    assert result == verdict
    assert len(language_received) == 1
