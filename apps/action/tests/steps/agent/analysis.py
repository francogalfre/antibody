from dataclasses import replace

from antibody.action.artifact.schema import CollectedFindings
from antibody.action.steps.agent.analysis import analyze_findings
from antibody.action.steps.agent.limits import VACCINE_FIRST_REASON
from antibody.action.steps.agent.schema import AgentInputs, AnalysisRequest
from antibody.action.testing.builders import NOW, REPOSITORY, build_finding
from antibody.action.testing.embedder import ConstantEmbedder
from antibody.action.testing.model import ScriptedRole, refuse_every_call
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment, RoleAssignments
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.contracts.state.schema import StateFile
from antibody.sources.grouping.limits import ENVIRONMENT_NOISE_REASON


def build_roles() -> RoleAssignments:
    assignment = ModelAssignment(
        model=ScriptedRole(refuse_every_call).build(), prices=ModelPrices(1.0, 1.0)
    )

    return RoleAssignments(
        reader=assignment, engineer=assignment, reviewer=assignment, judge=assignment
    )


def build_request(
    findings: tuple[Finding, ...], collected_pull_request_count: int
) -> AnalysisRequest:
    memory = MemoryFile(sections=())

    return AnalysisRequest(
        inputs=AgentInputs(
            collected=CollectedFindings(
                collected_until=NOW,
                window_start=NOW,
                findings=findings,
                open_pull_request_count=0,
                collected_pull_request_count=collected_pull_request_count,
            ),
            configuration=AntibodyConfiguration(),
            state=StateFile(is_vaccinated=True),
            memory=memory,
            stored_memory=memory,
            harness_files=(),
        ),
        repository=REPOSITORY,
        now=NOW,
        roles=build_roles(),
        budget=SequentialBudget(1.0),
        embedder=ConstantEmbedder(),
    )


def build_ci_findings(pull_request_count: int) -> tuple[Finding, ...]:
    return tuple(
        build_finding(f"f{number}", number).model_copy(update={"source": FindingSource.CI})
        for number in range(1, pull_request_count + 1)
    )


async def test_ci_group_on_most_pull_requests_is_dropped_as_environment_noise() -> None:
    request = build_request(build_ci_findings(12), collected_pull_request_count=14)

    analysis = await analyze_findings(request)

    assert analysis.groups == ()
    assert analysis.selected_groups == ()
    assert [outcome.kind for outcome in analysis.skipped] == [GroupOutcomeKind.DROPPED]
    assert analysis.skipped[0].reasons == (ENVIRONMENT_NOISE_REASON,)


async def test_chosen_groups_are_reported_when_the_vaccine_runs_first() -> None:
    request = build_request(build_ci_findings(12), collected_pull_request_count=36)
    unvaccinated = replace(request, inputs=replace(request.inputs, state=StateFile()))

    analysis = await analyze_findings(unvaccinated)

    assert [outcome.kind for outcome in analysis.skipped] == [GroupOutcomeKind.DROPPED]
    assert analysis.skipped[0].reasons == (VACCINE_FIRST_REASON,)


async def test_ci_group_on_a_third_of_the_pull_requests_is_selected() -> None:
    request = build_request(build_ci_findings(12), collected_pull_request_count=36)

    analysis = await analyze_findings(request)

    assert len(analysis.selected_groups) == 1
    assert analysis.skipped == ()
