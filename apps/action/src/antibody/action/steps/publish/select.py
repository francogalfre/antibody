from pathlib import Path

from antibody.action.steps.publish.schema import RefusedPatch
from antibody.action.steps.publish.validate import check_patch
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch
from antibody.github.client.schema import GitHubClient


def validate_patches(
    patches: tuple[Patch, ...], checkout_directory: Path, created_workflow_paths: frozenset[str]
) -> tuple[tuple[Patch, ...], tuple[RefusedPatch, ...]]:
    """Split the patches into the ones that pass the allowlist again and the refused ones."""
    accepted: list[Patch] = []
    refused: list[RefusedPatch] = []

    for patch in patches:
        check = check_patch(patch, checkout_directory, created_workflow_paths)

        if check.refusal_reason is None:
            accepted.append(patch)
        else:
            refused.append(RefusedPatch(patch=patch, reason=check.refusal_reason))

    return tuple(accepted), tuple(refused)


async def limit_to_open_slots(
    client: GitHubClient,
    repository: str,
    configuration: AntibodyConfiguration,
    patches: tuple[Patch, ...],
) -> tuple[Patch, ...]:
    """Keep only as many improvement patches as the open pull request limit leaves room for."""
    if not patches or patches[0].mode is RunMode.INITIAL_VACCINE:
        return patches

    open_pull_requests = await client.list_open_antibody_pull_requests(repository)
    slots = max(0, configuration.maximum_open_pull_requests - len(open_pull_requests))

    return patches[:slots]
