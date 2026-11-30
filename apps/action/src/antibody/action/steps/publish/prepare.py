from antibody.action.steps.publish.branch import build_branch_name
from antibody.action.steps.publish.limits import MEMORY_FILE_PATH
from antibody.action.steps.publish.schema import PreparedPullRequest
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import StateFile
from antibody.contracts.trial.schema import TrialResult
from antibody.github.labels.names import ANTIBODY_LABEL_NAME, SENSITIVE_LABEL_NAME
from antibody.github.publish.schema import FileChange
from antibody.memory.state.defaults import STATE_FILE_PATH, STATE_JSON_INDENT_IN_SPACES


def build_file_changes(
    patch: Patch, next_state: StateFile, memory_text: str | None
) -> tuple[FileChange, ...]:
    """Turn the patch files, the new state file and pending memory into the changes of a commit."""
    changes = tuple(
        FileChange(
            path=file.path, content=None if file.action is PatchAction.DELETE else file.content
        )
        for file in patch.files
    )
    state_text = next_state.model_dump_json(indent=STATE_JSON_INDENT_IN_SPACES) + "\n"

    state_change = FileChange(path=STATE_FILE_PATH.as_posix(), content=state_text)

    if memory_text is None or any(file.path == MEMORY_FILE_PATH for file in patch.files):
        return (*changes, state_change)

    return (*changes, FileChange(path=MEMORY_FILE_PATH, content=memory_text), state_change)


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


def build_body_input(patch: Patch, report: RunReport, trials: tuple[TrialResult, ...]) -> BodyInput:
    """Gather what the pull request body needs: the group, the audit, the trial and the cost."""
    groups = {group.fingerprint: group for group in report.groups}

    return BodyInput(
        repository=report.repository,
        patch=patch,
        group=groups.get(patch.group_fingerprint or ""),
        cost_in_dollars=report.cost_in_dollars,
        trial=find_trial(patch, trials),
        audit=report.audit,
    )


def prepare_pull_request(
    patch: Patch,
    report: RunReport,
    next_state: StateFile,
    trials: tuple[TrialResult, ...],
    memory_text: str | None,
) -> PreparedPullRequest:
    """Prepare the branch, title, body, labels and files of one pull request."""
    body = render_pull_request_body(build_body_input(patch, report, trials))

    return PreparedPullRequest(
        patch=patch,
        branch_name=build_branch_name(patch),
        title=build_pull_request_title(patch, report.repository),
        body=body,
        label_names=build_label_names(patch),
        files=build_file_changes(patch, next_state, memory_text),
    )
