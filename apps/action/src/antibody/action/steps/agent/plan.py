from antibody.action.steps.agent.cases import (
    CaseBase,
    audit_checkout,
    build_improvement_case,
    build_upkeep_cases,
    build_vaccine_cases,
)
from antibody.action.steps.agent.schema import AgentInputs, Analysis, CasePlan
from antibody.action.steps.schema import StepContext
from antibody.contracts.patch.enums import RunMode


def plan_case_files(context: StepContext, inputs: AgentInputs, analysis: Analysis) -> CasePlan:
    """Plan the vaccine until vaccinated, then upkeep, always with the selected improvements."""
    base = CaseBase(
        repository=context.environment.repository,
        supported_agents=inputs.configuration.supported_agents,
        harness_files=inputs.harness_files,
        memory=inputs.memory,
        checkout_directory=context.checkout_directory,
    )

    improvements = tuple(build_improvement_case(base, group) for group in analysis.selected_groups)

    if not inputs.state.is_vaccinated:
        audit = audit_checkout(base)

        return CasePlan(
            mode=RunMode.INITIAL_VACCINE,
            audit=audit,
            case_files=(*build_vaccine_cases(base, audit), *improvements),
        )

    if not should_run_upkeep(inputs, analysis):
        return CasePlan(mode=RunMode.IMPROVEMENT, audit=None, case_files=improvements)

    audit = audit_checkout(base)
    upkeep = build_upkeep_cases(base, audit)

    if not upkeep:
        return CasePlan(mode=RunMode.IMPROVEMENT, audit=None, case_files=improvements)

    mode = RunMode.IMPROVEMENT if improvements else RunMode.UPKEEP

    return CasePlan(mode=mode, audit=audit, case_files=(*improvements, *upkeep))


def should_run_upkeep(inputs: AgentInputs, analysis: Analysis) -> bool:
    """Tell whether the run has spare group slots and no open pull request."""
    has_spare_groups = len(analysis.selected_groups) < inputs.configuration.groups_per_run
    has_open_pull_requests = inputs.collected.open_pull_request_count > 0

    return has_spare_groups and not has_open_pull_requests
