from antibody.agent.errors.exceptions import MissingGroupError
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.group.schema import Group


def require_group(case_file: CaseFile) -> Group:
    """Return the group of an improvement case file.

    Args:
        case_file: The case file the agent is working on.

    Returns:
        The group of recurring findings.

    Raises:
        MissingGroupError: When the case file carries no group.
    """
    if case_file.group is None:
        raise MissingGroupError

    return case_file.group
