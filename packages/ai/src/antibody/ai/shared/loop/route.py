from antibody.ai.engineer.schema import Proposal
from antibody.ai.shared.loop.limits import LIGHT_ENGINEER_RUNGS
from antibody.ai.shared.models.schema import ModelAssignment, RoleAssignments
from antibody.contracts.patch.schema import Patch


def select_engineer_assignment(
    roles: RoleAssignments, previous_proposal: Proposal | None
) -> ModelAssignment:
    """Pick the engineer model for the next call: the main one first, a cheaper one to revise.

    Args:
        roles: The model assignment of every role.
        previous_proposal: The proposal being revised, or None for the first call.

    Returns:
        The light engineer when the proposal being revised sits on a light rung, otherwise the
        main engineer.
    """
    if previous_proposal is None or roles.light_engineer is None:
        return roles.engineer

    previous_output = previous_proposal.output

    if isinstance(previous_output, Patch) and previous_output.rung in LIGHT_ENGINEER_RUNGS:
        return roles.light_engineer

    return roles.engineer
