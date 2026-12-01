from antibody.evals.run.schema import AgentReport, AgentResult, GroupingReport, GroupingResult

GROUPING_HEADER = "fixture        findings  groups  expected  precision  recall"
AGENT_HEADER = "fixture        groups  ready  dropped  no change  budget  cost"


def render_grouping_row(result: GroupingResult) -> str:
    """Render the grouping numbers of one fixture as a table row."""
    return (
        f"{result.fixture_name:<14} {result.finding_count:>8}  {result.group_count:>6}  "
        f"{result.expected_problem_count:>8}  {result.score.precision:>9.2f}  "
        f"{result.score.recall:>6.2f}"
    )


def render_agent_row(result: AgentResult) -> str:
    """Render the agent numbers of one fixture as a table row."""
    return (
        f"{result.fixture_name:<14} {result.group_count:>6}  {result.patch_ready_count:>5}  "
        f"{result.dropped_count:>7}  {result.no_change_count:>9}  "
        f"{result.budget_exceeded_count:>6}  ${result.cost_in_dollars:.4f}"
    )


def render_patch_lines(result: AgentResult) -> list[str]:
    """Render the paths and risk tiers of the approved patches of one fixture."""
    return [
        f"  {result.fixture_name}: {patch.risk_tier.value}: {', '.join(patch.paths)}"
        for patch in result.patches
    ]


def render_grouping_table(report: GroupingReport) -> str:
    """Render the grouping report as a short plain text table."""
    rows = [render_grouping_row(result) for result in report.results]

    return "\n".join([GROUPING_HEADER, *rows])


def render_agent_table(report: AgentReport) -> str:
    """Render the agent report as a plain text table followed by the patch paths."""
    rows = [render_agent_row(result) for result in report.results]
    patch_lines = [line for result in report.results for line in render_patch_lines(result)]
    patches = ["", "patches:", *patch_lines] if patch_lines else []

    return "\n".join([AGENT_HEADER, *rows, *patches])
