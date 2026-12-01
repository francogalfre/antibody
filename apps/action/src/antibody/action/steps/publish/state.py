from datetime import datetime

from antibody.action.artifact.schema import PatchBundle
from antibody.action.steps.publish.branch import build_branch_name
from antibody.action.steps.publish.limits import MEMORY_FILE_PATH
from antibody.ai.memory.state.remember import remember_findings_in_state
from antibody.ai.memory.state.schema import GroupRecording
from antibody.ai.memory.state.track import apply_measurements, track_rule
from antibody.ai.memory.state.update import advance_cursor, record_group
from antibody.ai.memory.state.vaccinate import mark_vaccinated
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch
from antibody.contracts.state.schema import StateFile, TrackedRule
from antibody.sources.measure.merge import apply_merge_dates


def build_tracked_rules(patch: Patch, group: Group, now: datetime) -> tuple[TrackedRule, ...]:
    """Track each file a patch writes, with the findings it answers."""
    return tuple(
        TrackedRule(
            path=file.path,
            group_fingerprint=group.fingerprint,
            created_at=now,
            findings_before_count=len(group.findings),
            findings_after_count=None,
            rung=patch.rung,
            branch_name=build_branch_name(patch),
            finding_ids=tuple(finding.id for finding in group.findings),
        )
        for file in patch.files
        if file.path != MEMORY_FILE_PATH
    )


def record_patch(
    state: StateFile, patch: Patch, groups: dict[str, Group], now: datetime
) -> StateFile:
    """Record the group a patch answers and the rules it adds."""
    group = groups.get(patch.group_fingerprint or "")

    if group is None:
        return state

    recorded = record_group(state, GroupRecording(fingerprint=group.fingerprint, seen_at=now))

    for rule in build_tracked_rules(patch, group, now):
        recorded = track_rule(recorded, rule)

    return recorded


def build_next_state(
    state: StateFile, bundle: PatchBundle, patches: tuple[Patch, ...], now: datetime
) -> StateFile:
    """Build the state file that ships in the same pull request as the change."""
    groups = {group.fingerprint: group for group in bundle.report.groups}

    merged_state = state.model_copy(
        update={
            "tracked_rules": apply_merge_dates(state.tracked_rules, bundle.merged_pull_requests)
        }
    )

    next_state = advance_cursor(merged_state, bundle.cursor)
    next_state = remember_findings_in_state(next_state, bundle.remembered_findings)
    next_state = apply_measurements(next_state, bundle.report.measurements)

    for patch in patches:
        next_state = record_patch(next_state, patch, groups, now)

    if patches and bundle.report.mode is RunMode.INITIAL_VACCINE:
        next_state = mark_vaccinated(next_state)

    return next_state
