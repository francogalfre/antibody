from collections.abc import Callable, Sequence

from pydantic import JsonValue
from pydantic_ai.models.function import FunctionModel

from antibody.ai.engineer.schema import NoChangeReason, Submission
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.ai.reviewer.schema import ReviewVerdict
from antibody.ai.shared.models.schema import RoleAssignments
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile
from antibody.evals.fixture.schema import Fixture
from antibody.evals.report.render import render_agent_table
from antibody.evals.run.agent import run_agent
from antibody.evals.run.schema import AgentReport, AgentRunRequest
from antibody.sources.grouping.schema import Embedder

OUTPUT_STEP_NAME = "output"

type Step = tuple[str, dict[str, JsonValue]]
type BuildModel = Callable[[Sequence[Step]], FunctionModel]
type MakeRoles = Callable[[FunctionModel, FunctionModel], RoleAssignments]


def verdict_step(*, is_approved: bool) -> Step:
    verdict = ReviewVerdict(is_approved=is_approved, reasons=("reviewed",))

    return (OUTPUT_STEP_NAME, verdict.model_dump(mode="json"))


def write_step() -> Step:
    change = PatchFile(
        path="AGENTS.md", action=PatchAction.REPLACE, content="No any.", reason="Covers types."
    )

    return ("write_harness_file", change.model_dump(mode="json"))


def submit_step() -> Step:
    submission = Submission(
        title="Forbid any",
        summary=SAMPLE_SUMMARY,
        reasoning=SAMPLE_REASONING,
        agent_before=SAMPLE_AGENT_BEFORE,
        agent_after=SAMPLE_AGENT_AFTER,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        evidence_urls=("https://github.com/acme/widgets/pull/1#a1",),
    )

    return ("submit_changes", {"submission": submission.model_dump(mode="json")})


def decline_step() -> Step:
    reason = NoChangeReason(reason="already covered")

    return ("decline_changes", {"no_change": reason.model_dump(mode="json")})


async def test_report_counts_a_ready_patch_and_a_no_change(
    tiny_fixture: Fixture,
    keyword_embedder: Embedder,
    build_model: BuildModel,
    make_roles: MakeRoles,
) -> None:
    engineer = build_model([write_step(), submit_step(), decline_step()])
    reviewer = build_model([verdict_step(is_approved=True)])
    request = AgentRunRequest(keyword_embedder, make_roles(engineer, reviewer), 1.0, 2)

    result = await run_agent(tiny_fixture, request)

    assert result.group_count == 2
    assert result.patch_ready_count == 1
    assert result.no_change_count == 1
    assert result.dropped_count == 0
    assert result.budget_exceeded_count == 0
    assert result.cost_in_dollars > 0
    assert result.patches[0].paths == ("AGENTS.md",)
    assert result.patches[0].risk_tier is RiskTier.STANDARD


async def test_report_counts_a_patch_dropped_by_the_critic(
    tiny_fixture: Fixture,
    keyword_embedder: Embedder,
    build_model: BuildModel,
    make_roles: MakeRoles,
) -> None:
    engineer = build_model([write_step(), submit_step()])
    reviewer = build_model([verdict_step(is_approved=False)])
    request = AgentRunRequest(keyword_embedder, make_roles(engineer, reviewer), 1.0, 1)

    result = await run_agent(tiny_fixture, request)

    assert result.group_count == 1
    assert result.dropped_count == 1
    assert result.patch_ready_count == 0
    assert result.patches == ()


async def test_report_counts_a_stopped_budget(
    tiny_fixture: Fixture,
    keyword_embedder: Embedder,
    build_model: BuildModel,
    make_roles: MakeRoles,
) -> None:
    engineer = build_model([decline_step()])
    reviewer = build_model([verdict_step(is_approved=True)])
    request = AgentRunRequest(keyword_embedder, make_roles(engineer, reviewer), 0.0, 2)

    result = await run_agent(tiny_fixture, request)

    assert result.budget_exceeded_count == 2
    assert result.cost_in_dollars == 0.0


async def test_table_lists_patch_paths_with_their_tier(
    tiny_fixture: Fixture,
    keyword_embedder: Embedder,
    build_model: BuildModel,
    make_roles: MakeRoles,
) -> None:
    engineer = build_model([write_step(), submit_step()])
    reviewer = build_model([verdict_step(is_approved=True)])
    request = AgentRunRequest(keyword_embedder, make_roles(engineer, reviewer), 1.0, 1)
    result = await run_agent(tiny_fixture, request)

    report = AgentReport(
        model_provider=ModelProvider.OPENROUTER,
        model_preset=ModelPreset.ECONOMY,
        budget_in_dollars_per_fixture=1.0,
        results=(result,),
    )

    assert "widgets: standard: AGENTS.md" in render_agent_table(report)
