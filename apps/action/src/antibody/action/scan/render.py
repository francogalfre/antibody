from antibody.contracts.group.schema import Group


def render_group_line(rank: int, group: Group) -> str:
    """Render one ranked group as a line of the report."""
    return (
        f"{rank}. {group.label} "
        f"({group.pull_request_count} pull requests, {len(group.findings)} findings)"
    )


def render_scan_report(repository: str, groups: tuple[Group, ...]) -> str:
    """Render the ranked list of recurring problems for the terminal."""
    if not groups:
        return f"No recurring problems found in {repository}."

    lines = [f"Recurring problems in {repository}:"]
    lines.extend(render_group_line(rank, group) for rank, group in enumerate(groups, start=1))

    return "\n".join(lines)
