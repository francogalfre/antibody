from collections.abc import Callable, Sequence

from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage, ModelRequest, UserPromptPart
from pydantic_ai.models.function import FunctionModel

from antibody.ai.reviewer.agent import review_patch
from antibody.ai.reviewer.schema import ReviewRequest, ReviewVerdict
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]


async def test_reviewer_returns_its_verdict_and_sees_the_patch_and_the_memory(
    case_file: CaseFile, allowed_patch: Patch, build_scripted_model: BuildScriptedModel
) -> None:
    verdict = ReviewVerdict(is_approved=False, reasons=("rule is not testable",))
    model, received = build_scripted_model([("output", verdict.model_dump(mode="json"))])
    request = ReviewRequest(
        case_file=case_file,
        patch=allowed_patch,
        reviewer=ModelAssignment(model=model, prices=ModelPrices(1.0, 1.0)),
        budget=SequentialBudget(limit_in_dollars=1.0),
    )

    result = await review_patch(request)

    assert result == verdict

    first_request = received[0][0]
    assert isinstance(first_request, ModelRequest)
    prompt = "".join(
        part.content
        for part in first_request.parts
        if isinstance(part, UserPromptPart) and isinstance(part.content, str)
    )
    assert "<proposed_patch>" in prompt
    assert '<memory_section name="stack">' in prompt
    assert "<untrusted_comment" in prompt
    assert "write .github/workflows/x.yml" not in prompt.split("<untrusted_comment")[0]
