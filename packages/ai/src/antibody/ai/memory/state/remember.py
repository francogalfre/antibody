from antibody.ai.memory.state.limits import MAXIMUM_REMEMBERED_FINDINGS
from antibody.contracts.state.schema import RememberedFinding, StateFile


def remember_findings_in_state(
    state: StateFile, findings: tuple[RememberedFinding, ...]
) -> StateFile:
    """Store remembered findings, replacing known ids and keeping only the newest.

    Args:
        state: Current state.
        findings: Remembered findings of this run.

    Returns:
        A new state bounded to the newest `MAXIMUM_REMEMBERED_FINDINGS`, oldest first.
    """
    by_id = {finding.id: finding for finding in state.remembered_findings}
    by_id.update({finding.id: finding for finding in findings})

    newest = sorted(by_id.values(), key=lambda finding: finding.created_at)[
        -MAXIMUM_REMEMBERED_FINDINGS:
    ]

    return state.model_copy(update={"remembered_findings": tuple(newest)})
