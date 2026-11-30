from antibody.action.steps.publish.branch import build_branch_name
from antibody.action.steps.publish.limits import MEMORY_FILE_PATH
from antibody.action.steps.publish.schema import PreparedPullRequest, PublishInputs
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.action.writer.schema import BodyInput, Reading
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.trial.schema import TrialResult
from antibody.github.labels.names import ANTIBODY_LABEL_NAME, SENSITIVE_LABEL_NAME
from antibody.github.publish.schema import FileChange


def build_file_changes(patch: Patch, memory_text: str | None) -> tuple[FileChange, ...]:
    """Turn the patch files and pending memory into the changes of a commit."""
    changes = tuple(
        FileChange(
            path=file.path, content=None if file.action is PatchAction.DELETE else file.content
        )
        for file in patch.files
    )

    if memory_text is None or any(file.path == MEMORY_FILE_PATH for file in patch.files):
        return changes

    return (*changes, FileChange(path=MEMORY_FILE_PATH, content=memory_text))


def find_trial(patch: Patch, trials: tuple[TrialResult, ...]) -> TrialResult | None:
    """Find the trial that ran for the group of a patch."""
    for trial in trials:
        if trial.group_fingerprint == patch.group_fingerprint:
            return trial

    return None


def build_label_names(patch: Patch) -> tuple[str, ...]:
    """Label every pull request, and the sensitive ones twice."""
    if patch.risk_tier is RiskTier.SENSITIVE:
        return (ANTIBODY_LABEL_NAME, SENSITIVE_LABEL_NAME)

    return (ANTIBODY_LABEL_NAME,)


def build_body_input(
    patch: Patch,
    report: RunReport,
    trials: tuple[TrialResult, ...],
    reading: Reading | None = None,
    feedback_url: str = "",
) -> BodyInput:
    """Gather what the pull request body needs: group, audit, trial, cost and what was read."""
    groups = {group.fingerprint: group for group in report.groups}

    return BodyInput(
        repository=report.repository,
        patch=patch,
        group=groups.get(patch.group_fingerprint or ""),
        cost_in_dollars=report.cost_in_dollars,
        trial=find_trial(patch, trials),
        audit=report.audit,
        reading=reading,
        feedback_url=feedback_url,
    )


def prepare_pull_request(
    patch: Patch, inputs: PublishInputs, memory_text: str | None
) -> PreparedPullRequest:
    """Prepare the branch, title, body, labels and files of one pull request."""
    report = inputs.bundle.report
    body_input = build_body_input(
        patch, report, inputs.trials, inputs.bundle.reading, inputs.feedback_url
    )

    return PreparedPullRequest(
        patch=patch,
        branch_name=build_branch_name(patch),
        title=build_pull_request_title(patch, report.repository),
        body=render_pull_request_body(body_input),
        label_names=build_label_names(patch),
        files=build_file_changes(patch, memory_text),
    )
