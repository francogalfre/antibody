from antibody.contracts.state.schema import StateFile


def mark_vaccinated(state: StateFile) -> StateFile:
    """Mark the repository as vaccinated after the first Antibody pull request merged.

    Args:
        state: Current state.

    Returns:
        A new state with `is_vaccinated` set.
    """
    return state.model_copy(update={"is_vaccinated": True})
