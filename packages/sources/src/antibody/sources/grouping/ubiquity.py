from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.limits import (
    MINIMUM_PULL_REQUESTS_FOR_UBIQUITY,
    UBIQUITOUS_PULL_REQUEST_FRACTION,
)
from antibody.sources.grouping.schema import NoiseSplit


def is_environment_noise_group(group: Group, total_pull_request_count: int) -> bool:
    """Tell whether a CI group spans so many pull requests that it is environment noise.

    Args:
        group: A group.
        total_pull_request_count: How many pull requests were collected in all.

    Returns:
        True when every finding comes from CI and the group spans more than the ubiquity
        fraction of the collected pull requests. False for small samples.
    """
    if total_pull_request_count < MINIMUM_PULL_REQUESTS_FOR_UBIQUITY:
        return False

    is_from_ci = all(finding.source is FindingSource.CI for finding in group.findings)
    share = group.pull_request_count / total_pull_request_count

    return is_from_ci and share > UBIQUITOUS_PULL_REQUEST_FRACTION


def split_environment_noise(groups: tuple[Group, ...], total_pull_request_count: int) -> NoiseSplit:
    """Separate the groups worth ranking from the environment noise.

    Args:
        groups: The recurring groups.
        total_pull_request_count: How many pull requests were collected in all.

    Returns:
        The groups to rank and the ones excluded as environment noise.
    """
    noise = tuple(
        group for group in groups if is_environment_noise_group(group, total_pull_request_count)
    )
    kept = tuple(group for group in groups if group not in noise)

    return NoiseSplit(kept=kept, noise=noise)
