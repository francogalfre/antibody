from dataclasses import dataclass
from datetime import datetime

from antibody.action.artifact.schema import PatchBundle
from antibody.action.steps.agent.inputs import AgentInputs
from antibody.action.steps.agent.outcomes import describe_outcome, extract_patches
from antibody.action.steps.agent.plan import CasePlan
from antibody.action.steps.agent.report import ReportInput, build_run_report
from antibody.action.steps.agent.schema import Analysis
from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.outcome.schema import CaseOutcome
from antibody.contracts.report.schema import GroupOutcome, RunReport
from antibody.sources.measure.build import measure_rules
from antibody.sources.remember.convert import remember_findings


@dataclass(frozen=True)
class BundleInput:
    inputs: AgentInputs
    repository: str
    started_at: datetime
    finished_at: datetime
    plan: CasePlan
    analysis: Analysis
    outcomes: tuple[CaseOutcome, ...]
    budget: SequentialBudget


def describe_outcomes(bundle_input: BundleInput) -> tuple[GroupOutcome, ...]:
    """Turn the outcome of each case into its line of the report."""
    return tuple(
        describe_outcome(case_file, outcome)
        for case_file, outcome in zip(
            bundle_input.plan.case_files, bundle_input.outcomes, strict=True
        )
    )


def build_report(bundle_input: BundleInput) -> RunReport:
    """Build the run report of the agent job."""
    inputs = bundle_input.inputs
    measurements = measure_rules(
        inputs.state.tracked_rules, bundle_input.analysis.groups, bundle_input.finished_at
    )

    return build_run_report(
        ReportInput(
            repository=bundle_input.repository,
            mode=bundle_input.plan.mode,
            started_at=bundle_input.started_at,
            finished_at=bundle_input.finished_at,
            findings_count=len(inputs.collected.findings),
            audit=bundle_input.plan.audit,
            analysis=bundle_input.analysis,
            patches=extract_patches(bundle_input.outcomes),
            outcomes=describe_outcomes(bundle_input),
            measurements=measurements,
            cost_in_dollars=bundle_input.budget.spent_in_dollars,
        )
    )


def build_patch_bundle(bundle_input: BundleInput) -> PatchBundle:
    """Build the artifact the later jobs read: the patches, the report and what to remember."""
    return PatchBundle(
        cursor=bundle_input.inputs.collected.collected_until.isoformat(),
        report=build_report(bundle_input),
        remembered_findings=remember_findings(bundle_input.analysis.findings),
    )
