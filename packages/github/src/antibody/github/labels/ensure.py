from antibody.github.labels.defaults import (
    FALLBACK_LABEL_COLOR,
    FALLBACK_LABEL_DESCRIPTION,
    LABEL_COLORS,
    LABEL_DESCRIPTIONS,
)
from antibody.github.labels.schema import LabelCreation
from antibody.github.transport.schema import PullRequestTransport


async def ensure_label_exists(
    transport: PullRequestTransport, repository: str, label_name: str
) -> None:
    """Create a label in the repository when it is missing.

    Args:
        transport: The pull request transport.
        repository: The repository as `owner/name`.
        label_name: The label name.
    """
    if await transport.has_label(repository, label_name):
        return

    await transport.create_label(
        LabelCreation(
            repository=repository,
            name=label_name,
            color=LABEL_COLORS.get(label_name, FALLBACK_LABEL_COLOR),
            description=LABEL_DESCRIPTIONS.get(label_name, FALLBACK_LABEL_DESCRIPTION),
        )
    )
