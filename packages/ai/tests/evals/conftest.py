from collections.abc import Callable, Sequence
from datetime import UTC, datetime

import pytest
from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from antibody.ai.shared.budget.schema import ModelPrices
from antibody.ai.shared.models.schema import ModelAssignment, RoleAssignments
from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile
from antibody.evals.fixture.schema import ExpectedFile, ExpectedProblem, Fixture
from antibody.sources.grouping.schema import Embedder

OUTPUT_STEP_NAME = "output"
TEST_PRICES = ModelPrices(1.0, 1.0)
TYPE_KEYWORD = "any"

type Step = tuple[str, dict[str, JsonValue]]
type BuildModel = Callable[[Sequence[Step]], FunctionModel]


class KeywordEmbedder:
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Put texts that mention the type keyword on one axis and every other text on another."""
        return [[1.0, 0.0] if TYPE_KEYWORD in text else [0.0, 1.0] for text in texts]


class ScriptedModel:
    def __init__(self, steps: Sequence[Step]) -> None:
        self.steps = steps
        self.call_count = 0

    def respond(self, messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        """Answer with the next scripted tool call, repeating the last one."""
        del messages
        step = self.steps[min(self.call_count, len(self.steps) - 1)]
        self.call_count += 1

        tool_name, arguments = step
        name = info.output_tools[0].name if tool_name == OUTPUT_STEP_NAME else tool_name

        return ModelResponse(parts=[ToolCallPart(tool_name=name, args=arguments)])


@pytest.fixture
def keyword_embedder() -> Embedder:
    return KeywordEmbedder()


@pytest.fixture
def build_model() -> BuildModel:
    def build(steps: Sequence[Step]) -> FunctionModel:
        return FunctionModel(ScriptedModel(steps).respond)

    return build


@pytest.fixture
def make_roles() -> Callable[[FunctionModel, FunctionModel], RoleAssignments]:
    def make(engineer: FunctionModel, reviewer: FunctionModel) -> RoleAssignments:
        engineer_assignment = ModelAssignment(model=engineer, prices=TEST_PRICES)
        critic_assignment = ModelAssignment(model=reviewer, prices=TEST_PRICES)

        return RoleAssignments(
            reader=engineer_assignment,
            engineer=engineer_assignment,
            reviewer=critic_assignment,
            judge=engineer_assignment,
        )

    return make


def build_finding(finding_id: str, pull_request_number: int, body: str, day: int) -> Finding:
    return Finding(
        id=finding_id,
        source=FindingSource.CODERABBIT,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="reviewer-one",
        body=body,
        path=None,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{pull_request_number}#{finding_id}",
        created_at=datetime(2026, 1, day, tzinfo=UTC),
    )


def build_tiny_findings() -> tuple[Finding, ...]:
    return (
        build_finding("a1", 1, "Do not use any here", 4),
        build_finding("a2", 2, "Avoid any in this type", 5),
        build_finding("a3", 3, "Stop typing this as any", 6),
        build_finding("b1", 4, "Rename the variable", 1),
        build_finding("b2", 5, "Rename this function", 2),
        build_finding("c1", 6, "Rename the class", 3),
    )


@pytest.fixture
def tiny_fixture() -> Fixture:
    harness_file = HarnessFile(
        path="AGENTS.md", kind=HarnessFileKind.AGENTS_INSTRUCTIONS, content="Use strict types."
    )

    problems = (
        ExpectedProblem(label="any", finding_ids=("a1", "a2", "a3")),
        ExpectedProblem(label="names", finding_ids=("b1", "b2", "c1")),
    )

    return Fixture(
        name="widgets",
        findings=build_tiny_findings(),
        harness_files=(harness_file,),
        expected=ExpectedFile(problems=problems),
    )
