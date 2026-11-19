from antibody.action.steps.trial.limits import TASK_CANDIDATES_MAX_COUNT
from antibody.action.steps.trial.schema import TrialCandidate
from antibody.contracts.group.schema import Group
from antibody.contracts.report.schema import RunReport


def select_trial_candidate(report: RunReport) -> TrialCandidate | None:
    """Pick the first patch that answers a recurring group. The trial runs for one patch only."""
    groups_by_fingerprint = {group.fingerprint: group for group in report.groups}

    for patch in report.patches:
        group = groups_by_fingerprint.get(patch.group_fingerprint or "")

        if group is not None:
            return TrialCandidate(patch=patch, group=group)

    return None


def list_task_pull_request_numbers(group: Group) -> tuple[int, ...]:
    """List the oldest pull requests of a group, the best old tasks to repeat."""
    numbers = sorted({finding.pull_request_number for finding in group.findings})

    return tuple(numbers[:TASK_CANDIDATES_MAX_COUNT])
