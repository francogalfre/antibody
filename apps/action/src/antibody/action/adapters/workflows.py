from antibody.contracts.state.schema import StateFile

WORKFLOW_DIRECTORY_PREFIX = ".github/workflows/"


def list_created_workflow_paths(state: StateFile) -> frozenset[str]:
    """List the workflow files Antibody created, from the rules it tracks in state."""
    return frozenset(
        rule.path for rule in state.tracked_rules if rule.path.startswith(WORKFLOW_DIRECTORY_PREFIX)
    )
