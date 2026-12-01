from antibody.action.artifact.schema import PatchBundle
from antibody.action.steps.agent.outcomes import (
    describe_outcome,
    extract_patches,
    extract_unpublished_patches,
)
from antibody.action.steps.agent.reading import build_reading
from antibody.action.steps.agent.report import build_run_report
from antibody.action.steps.agent.schema import BundleInput, ReportInput
from antibody.ai.memory.file.render import render_memory_text
from antibody.contracts.report.schema import GroupOutcome, RunReport
from antibody.sources.measure.build import measure_rules
from antibody.sources.remember.convert import remember_findings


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


def build_memory_text(bundle_input: BundleInput) -> str | None:
    """Render the memory with the new rejected topics, or None when nothing was added."""
    inputs = bundle_input.inputs

    if inputs.memory == inputs.stored_memory:
        return None

    return render_memory_text(inputs.memory)


def build_patch_bundle(bundle_input: BundleInput) -> PatchBundle:
    """Build the artifact the later jobs read: the patches, the report and what to remember."""
    return PatchBundle(
        cursor=bundle_input.inputs.collected.collected_until.isoformat(),
        report=build_report(bundle_input),
        remembered_findings=remember_findings(bundle_input.analysis.findings),
        merged_pull_requests=bundle_input.inputs.collected.merged_pull_requests,
        memory_text=build_memory_text(bundle_input),
        unpublished_patches=extract_unpublished_patches(bundle_input.outcomes),
        reading=build_reading(bundle_input),
    )
