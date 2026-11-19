from dataclasses import dataclass

from antibody.action.steps.agent.cases import (
    CaseBase,
    audit_checkout,
    build_improvement_case,
    build_vaccine_cases,
)
from antibody.action.steps.agent.inputs import AgentInputs
from antibody.action.steps.agent.schema import Analysis
from antibody.action.steps.schema import StepContext
from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.enums import RunMode


@dataclass(frozen=True)
class CasePlan:
    mode: RunMode
    audit: HarnessAudit | None
    case_files: tuple[CaseFile, ...]


def plan_case_files(context: StepContext, inputs: AgentInputs, analysis: Analysis) -> CasePlan:
    """Plan the initial vaccine until the repository is vaccinated, improvement cases after."""
    base = CaseBase(
        repository=context.environment.repository,
        supported_agents=inputs.configuration.supported_agents,
        harness_files=inputs.harness_files,
        memory=inputs.memory,
        checkout_directory=context.checkout_directory,
    )

    if inputs.state.is_vaccinated:
        case_files = tuple(
            build_improvement_case(base, group) for group in analysis.selected_groups
        )

        return CasePlan(mode=RunMode.IMPROVEMENT, audit=None, case_files=case_files)

    audit = audit_checkout(base)

    return CasePlan(
        mode=RunMode.INITIAL_VACCINE, audit=audit, case_files=build_vaccine_cases(base, audit)
    )
