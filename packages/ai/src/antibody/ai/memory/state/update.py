from antibody.ai.memory.state.schema import GroupRecording
from antibody.contracts.state.schema import SeenGroup, StateFile


def has_seen_group_unchanged(state: StateFile, group_fingerprint: str) -> bool:
    """Tell whether a group with this fingerprint was already recorded.

    Args:
        state: Current state.
        group_fingerprint: Fingerprint of the group.

    Returns:
        True when the fingerprint is in the seen groups.
    """
    return any(group.fingerprint == group_fingerprint for group in state.seen_groups)


def _refresh_seen_group(group: SeenGroup, recording: GroupRecording) -> SeenGroup:
    return group.model_copy(
        update={
            "last_seen_at": recording.seen_at,
            "pull_request_url": recording.pull_request_url or group.pull_request_url,
        }
    )


def record_group(state: StateFile, recording: GroupRecording) -> StateFile:
    """Record a group as seen, refreshing it when it was already known.

    Args:
        state: Current state.
        recording: Fingerprint, time and optional pull request of the group.

    Returns:
        A new state with the group recorded.
    """
    if has_seen_group_unchanged(state, recording.fingerprint):
        groups = tuple(
            _refresh_seen_group(group, recording)
            if group.fingerprint == recording.fingerprint
            else group
            for group in state.seen_groups
        )
    else:
        new_group = SeenGroup(
            fingerprint=recording.fingerprint,
            first_seen_at=recording.seen_at,
            last_seen_at=recording.seen_at,
            pull_request_url=recording.pull_request_url,
        )
        groups = (*state.seen_groups, new_group)

    return state.model_copy(update={"seen_groups": groups})


def advance_cursor(state: StateFile, cursor: str) -> StateFile:
    """Move the cursor forward.

    Args:
        state: Current state.
        cursor: New cursor.

    Returns:
        A new state with the cursor set.
    """
    return state.model_copy(update={"cursor": cursor})
