from antibody.action.steps.agent.redact import redact_report
from antibody.action.steps.publish.schema import PreparedPullRequest, RefusedPatch
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.contracts.report.schema import GroupOutcome, RunReport
from antibody.contracts.trial.schema import TrialResult


def attach_pull_request_url(
    outcome: GroupOutcome, pull_requests: tuple[PreparedPullRequest, ...]
) -> GroupOutcome:
    """Give a ready outcome the url of the pull request opened for its group."""
    if outcome.kind is not GroupOutcomeKind.PATCH_READY:
        return outcome

    for pull_request in pull_requests:
        if pull_request.patch.group_fingerprint == outcome.group_fingerprint and pull_request.url:
            return outcome.model_copy(update={"pull_request_url": pull_request.url})

    return outcome


def describe_refusal(refused: RefusedPatch) -> GroupOutcome:
    """Report a patch that publish refused."""
    return GroupOutcome(
        group_fingerprint=refused.patch.group_fingerprint,
        kind=GroupOutcomeKind.DROPPED,
        reasons=(refused.reason,),
    )


def finalize_report(
    report: RunReport,
    pull_requests: tuple[PreparedPullRequest, ...],
    refused: tuple[RefusedPatch, ...],
    trials: tuple[TrialResult, ...],
    trial_notes: tuple[str, ...],
) -> RunReport:
    """Add the pull request urls, the refusals and the trials to the report of the agent."""
    outcomes = tuple(attach_pull_request_url(item, pull_requests) for item in report.outcomes)
    refusals = tuple(describe_refusal(item) for item in refused)

    return redact_report(report).model_copy(
        update={
            "patches": tuple(item.patch for item in pull_requests),
            "outcomes": (*outcomes, *refusals),
            "trials": trials,
            "trial_notes": trial_notes,
        }
    )
