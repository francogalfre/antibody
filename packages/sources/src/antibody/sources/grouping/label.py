from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.limits import (
    LABEL_MAXIMUM_LENGTH_IN_CHARACTERS,
    NEUTRAL_LABEL_WITH_PATH,
    NEUTRAL_LABEL_WITHOUT_PATH,
    SOURCE_LABEL_NAMES,
)


def build_neutral_label(central: Finding) -> str:
    """Build a label from the source and the path only, never from comment text.

    Args:
        central: The most central finding of the group.

    Returns:
        A neutral phrase such as `Repeated CodeRabbit feedback on src/api.py`.
    """
    source = SOURCE_LABEL_NAMES[central.source]

    if central.path is None:
        return NEUTRAL_LABEL_WITHOUT_PATH.format(source=source)

    label = NEUTRAL_LABEL_WITH_PATH.format(source=source, path=central.path)

    return label[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()


def build_group_label(central: Finding) -> str:
    """Name a group after its most central finding.

    Args:
        central: The most central finding of the group.

    Returns:
        The interpreted problem when set, otherwise a neutral phrase built from the source
        and the path. Comment text is never used.
    """
    if central.interpretation is not None:
        return central.interpretation.problem[:LABEL_MAXIMUM_LENGTH_IN_CHARACTERS].rstrip()

    return build_neutral_label(central)
