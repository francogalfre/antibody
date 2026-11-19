from antibody.action.steps.publish.prepare import prepare_pull_request
from antibody.action.steps.publish.schema import PreparedPullRequest, PublishInputs
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch
from antibody.contracts.state.schema import StateFile


def find_memory_patch_index(patches: tuple[Patch, ...]) -> int | None:
    """Pick the first standard patch to carry the pending memory, so no tier is mixed."""
    for index, patch in enumerate(patches):
        if patch.risk_tier is RiskTier.STANDARD:
            return index

    return None


def prepare_all_pull_requests(
    inputs: PublishInputs, patches: tuple[Patch, ...], next_state: StateFile
) -> tuple[PreparedPullRequest, ...]:
    """Prepare one pull request per patch, the first standard one carrying the pending memory."""
    memory_index = find_memory_patch_index(patches)

    return tuple(
        prepare_pull_request(
            patch,
            inputs.bundle.report,
            next_state,
            inputs.trials,
            inputs.bundle.memory_text if index == memory_index else None,
        )
        for index, patch in enumerate(patches)
    )
