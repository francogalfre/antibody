import structlog

from antibody.action.steps.agent.enrich import enrich_groups
from antibody.action.steps.agent.interpret import interpret_pending_findings
from antibody.action.steps.agent.limits import REJECTED_TOPIC_REASON, VACCINE_FIRST_REASON
from antibody.action.steps.agent.rank import select_strongest_groups
from antibody.action.steps.agent.schema import Analysis, AnalysisRequest
from antibody.ai.memory.rejected.check import was_topic_rejected
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.contracts.report.schema import GroupOutcome
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.limits import ENVIRONMENT_NOISE_REASON
from antibody.sources.grouping.ubiquity import split_environment_noise
from antibody.sources.remember.merge import merge_remembered_findings
from antibody.sources.remember.schema import MergeRequest

logger = structlog.get_logger()


async def interpret_and_merge(request: AnalysisRequest) -> tuple[Finding, ...]:
    """Label the new findings with the reader, then add the ones remembered from earlier runs."""
    inputs = request.inputs
    interpreted = await interpret_pending_findings(
        inputs.collected.findings, request.roles.reader, request.budget
    )

    return merge_remembered_findings(
        MergeRequest(
            findings=interpreted,
            remembered_findings=inputs.state.remembered_findings,
            repository=request.repository,
            lookback_in_days=inputs.configuration.lookback_in_days,
            now=request.now,
        )
    )


def describe_skipped_group(
    request: AnalysisRequest, group: Group, *, is_rejected: bool
) -> GroupOutcome:
    """Say why a recurring group was not worked on in this run."""
    if is_rejected:
        return GroupOutcome(
            group_fingerprint=group.fingerprint,
            kind=GroupOutcomeKind.DROPPED,
            reasons=(REJECTED_TOPIC_REASON,),
        )

    seen = {item.fingerprint for item in request.inputs.state.seen_groups}
    is_unchanged = group.fingerprint in seen
    kind = (
        GroupOutcomeKind.SKIPPED_UNCHANGED if is_unchanged else GroupOutcomeKind.SKIPPED_OPEN_LIMIT
    )

    return GroupOutcome(group_fingerprint=group.fingerprint, kind=kind)


def describe_noise_groups(noise: tuple[Group, ...]) -> tuple[GroupOutcome, ...]:
    """Record the groups left out because they appear on most pull requests."""
    return tuple(
        GroupOutcome(
            group_fingerprint=group.fingerprint,
            kind=GroupOutcomeKind.DROPPED,
            reasons=(ENVIRONMENT_NOISE_REASON,),
        )
        for group in noise
    )


def describe_groups_waiting_for_vaccine(
    request: AnalysisRequest, chosen: tuple[Group, ...]
) -> tuple[GroupOutcome, ...]:
    """Say why the chosen groups are not worked on when the run builds the initial vaccine."""
    if request.inputs.state.is_vaccinated or not chosen:
        return ()

    logger.warning("analysis.groups_wait_for_vaccine", group_count=len(chosen))

    return tuple(
        GroupOutcome(
            group_fingerprint=group.fingerprint,
            kind=GroupOutcomeKind.DROPPED,
            reasons=(VACCINE_FIRST_REASON,),
        )
        for group in chosen
    )


def count_open_slots(request: AnalysisRequest) -> int:
    """Count how many more pull requests this run may open."""
    limit = request.inputs.configuration.maximum_open_pull_requests

    return max(0, limit - request.inputs.collected.open_pull_request_count)


async def analyze_findings(request: AnalysisRequest) -> Analysis:
    """Interpret, merge, group and pick the groups the engineer works on."""
    inputs = request.inputs
    findings = await interpret_and_merge(request)
    recurring = group_findings(
        findings, request.embedder, inputs.configuration.minimum_pull_requests_per_group
    )
    split = split_environment_noise(recurring, inputs.collected.collected_pull_request_count)
    groups = split.kept

    rejected = {g.fingerprint for g in groups if was_topic_rejected(inputs.memory, g.label)}
    seen = frozenset(item.fingerprint for item in inputs.state.seen_groups) | rejected
    groups_per_run = min(inputs.configuration.groups_per_run, count_open_slots(request))
    chosen = select_strongest_groups(groups, seen, groups_per_run)

    skipped = (
        *describe_noise_groups(split.noise),
        *describe_groups_waiting_for_vaccine(request, chosen),
        *(
            describe_skipped_group(request, group, is_rejected=group.fingerprint in rejected)
            for group in groups
            if group not in chosen
        ),
    )

    selected = enrich_groups(chosen, inputs.harness_files, request.embedder)

    return Analysis(
        findings=findings,
        groups=groups,
        selected_groups=selected,
        skipped=skipped,
        environment_noise_count=sum(len(group.findings) for group in split.noise),
    )
