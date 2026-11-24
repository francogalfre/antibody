from antibody.action.steps.agent.redact import redact_finding
from antibody.action.steps.agent.schema import BundleInput
from antibody.action.writer.schema import Reading


def build_reading(bundle_input: BundleInput) -> Reading:
    """Gather what the pull request body says Antibody read: counts and interpreted findings.

    Comment text is removed, so the publish job only gets the reader's words and the numbers.
    """
    inputs = bundle_input.inputs
    collected = inputs.collected
    analysis = bundle_input.analysis

    return Reading(
        findings=tuple(redact_finding(finding) for finding in analysis.findings),
        lookback_in_days=inputs.configuration.lookback_in_days,
        window_start=collected.window_start,
        window_end=collected.collected_until,
        scanned_pull_request_count=collected.collected_pull_request_count,
        ignored_author_count=collected.ignored_author_count,
        environment_noise_count=analysis.environment_noise_count,
        recurring_group_count=len(analysis.groups),
        minimum_pull_requests_per_group=inputs.configuration.minimum_pull_requests_per_group,
    )
