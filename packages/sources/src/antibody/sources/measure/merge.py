from antibody.contracts.state.schema import MergedPullRequest, TrackedRule


def apply_merge_dates(
    rules: tuple[TrackedRule, ...], merges: tuple[MergedPullRequest, ...]
) -> tuple[TrackedRule, ...]:
    """Set the merge date on the tracked rules whose pull request was merged.

    Args:
        rules: The tracked rules from state.
        merges: The merged Antibody pull requests, by head branch.

    Returns:
        The rules, where a rule without a merge date takes the date of the merged
        pull request that has its branch.
    """
    merged_at_by_branch = {merge.branch_name: merge.merged_at for merge in merges}

    return tuple(
        rule.model_copy(update={"merged_at": merged_at_by_branch[rule.branch_name]})
        if rule.merged_at is None and rule.branch_name in merged_at_by_branch
        else rule
        for rule in rules
    )
