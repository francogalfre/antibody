from datetime import UTC, datetime
from pathlib import Path

from antibody.action.artifact.schema import CollectedFindings
from antibody.action.steps.agent.cases import CaseBase, build_upkeep_cases
from antibody.action.steps.agent.plan import plan_case_files
from antibody.action.steps.agent.schema import AgentInputs, Analysis
from antibody.action.testing.builders import build_context
from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.harness.enums import HarnessLayer
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.state.schema import StateFile

NOW = datetime(2026, 12, 1, tzinfo=UTC)


def build_base(checkout_directory: Path) -> CaseBase:
    return CaseBase(
        repository="acme/widgets",
        supported_agents=(SupportedAgent.CODEX,),
        harness_files=(),
        memory=MemoryFile(sections=()),
        checkout_directory=checkout_directory,
    )


def build_audit(*, is_passing: bool, layer: HarnessLayer) -> HarnessAudit:
    check = AuditCheck(id="check", layer=layer, title="t", is_passing=is_passing, detail="d")

    return HarnessAudit(
        repository="acme/widgets", detected_tools=(), harness_paths=(), checks=(check,), score=50
    )


def test_an_audit_without_gaps_builds_no_upkeep_case(tmp_path: Path) -> None:
    audit = build_audit(is_passing=True, layer=HarnessLayer.INSTRUCTIONS)

    assert build_upkeep_cases(build_base(tmp_path), audit) == ()


def test_an_audit_with_a_gap_builds_exactly_one_upkeep_case(tmp_path: Path) -> None:
    audit = build_audit(is_passing=False, layer=HarnessLayer.INSTRUCTIONS)

    cases = build_upkeep_cases(build_base(tmp_path), audit)

    assert [case.mode for case in cases] == [RunMode.UPKEEP]


def test_a_sensitive_gap_builds_a_sensitive_upkeep_case(tmp_path: Path) -> None:
    audit = build_audit(is_passing=False, layer=HarnessLayer.HOOKS_AND_CI)

    cases = build_upkeep_cases(build_base(tmp_path), audit)

    assert [case.mode for case in cases] == [RunMode.UPKEEP]


def build_inputs(*, is_vaccinated: bool, open_pull_request_count: int) -> AgentInputs:
    collected = CollectedFindings(
        collected_until=NOW,
        window_start=NOW,
        findings=(),
        open_pull_request_count=open_pull_request_count,
    )

    return AgentInputs(
        collected=collected,
        configuration=AntibodyConfiguration(),
        state=StateFile(is_vaccinated=is_vaccinated),
        memory=MemoryFile(sections=()),
        stored_memory=MemoryFile(sections=()),
        harness_files=(),
    )


EMPTY_ANALYSIS = Analysis(findings=(), groups=(), selected_groups=(), skipped=())


def test_a_vaccinated_repository_with_gaps_gets_one_upkeep_case(tmp_path: Path) -> None:
    context = build_context(tmp_path)
    inputs = build_inputs(is_vaccinated=True, open_pull_request_count=0)

    plan = plan_case_files(context, inputs, EMPTY_ANALYSIS)

    assert plan.mode is RunMode.UPKEEP
    assert [case.mode for case in plan.case_files] == [RunMode.UPKEEP]


def test_an_open_pull_request_blocks_the_upkeep_case(tmp_path: Path) -> None:
    context = build_context(tmp_path)
    inputs = build_inputs(is_vaccinated=True, open_pull_request_count=1)

    plan = plan_case_files(context, inputs, EMPTY_ANALYSIS)

    assert plan.case_files == ()


def test_an_unvaccinated_repository_still_gets_the_vaccine(tmp_path: Path) -> None:
    context = build_context(tmp_path)
    inputs = build_inputs(is_vaccinated=False, open_pull_request_count=0)

    plan = plan_case_files(context, inputs, EMPTY_ANALYSIS)

    assert plan.mode is RunMode.INITIAL_VACCINE
