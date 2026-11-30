from collections import Counter

from antibody.action.writer.evidence import render_finding_lines
from antibody.action.writer.limits import (
    DESCRIPTION_COMMENTS_MAX_COUNT,
    NOTHING_READ_TEXT,
    NOTHING_RECURRED_TEXT,
    READ_INTRO_TEXT,
    RECURRED_TEXT,
    SOURCE_NAMES,
)
from antibody.action.writer.plural import count_noun
from antibody.action.writer.priority import rank_findings
from antibody.action.writer.schema import BodyInput, Reading
from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding


def render_window(reading: Reading) -> tuple[str, str, str]:
    """Give the lookback as words and the two dates of the window."""
    days = count_noun(reading.lookback_in_days, "day")

    return days, reading.window_start.date().isoformat(), reading.window_end.date().isoformat()


def render_pull_request_range(reading: Reading) -> str:
    """Name the lowest and highest pull request number the comments came from."""
    numbers = sorted({finding.pull_request_number for finding in reading.findings})

    if len(numbers) == 1:
        return f" (#{numbers[0]})"

    return f" (#{numbers[0]} to #{numbers[-1]})"


def render_intro(reading: Reading) -> str:
    """Say in one sentence how far back Antibody looked and how much it read."""
    days, start, end = render_window(reading)

    if not reading.findings:
        return NOTHING_READ_TEXT.format(days=days, start=start, end=end)

    pull_request_count = len({finding.pull_request_number for finding in reading.findings})

    return READ_INTRO_TEXT.format(
        days=days,
        start=start,
        end=end,
        comments=count_noun(len(reading.findings), "comment"),
        pull_requests=count_noun(pull_request_count, "pull request"),
        range=render_pull_request_range(reading),
    )


def render_outcome(reading: Reading) -> str:
    """Say plainly whether anything recurred, and where this pull request comes from."""
    minimum = count_noun(reading.minimum_pull_requests_per_group, "pull request")

    if reading.recurring_group_count == 0:
        return NOTHING_RECURRED_TEXT.format(minimum=minimum)

    return RECURRED_TEXT.format(
        groups=count_noun(reading.recurring_group_count, "problem"), minimum=minimum
    )


def render_source_table(reading: Reading) -> str:
    """Count the comments read per source, hiding the other-bots row when it is empty."""
    counts = Counter(finding.source for finding in reading.findings)
    sources = [
        source for source in FindingSource if source is not FindingSource.BOT or counts[source]
    ]
    rows = [f"| {SOURCE_NAMES[source]} | {counts[source]} |" for source in sources]

    return "\n".join(["| Source | Read |", "| --- | --- |", *rows])


def render_commented_count(reading: Reading) -> str:
    """Count the pull requests that had at least one comment or CI failure read."""
    commented = len({finding.pull_request_number for finding in reading.findings})

    return count_noun(commented, "pull request")


def render_facts(reading: Reading) -> str:
    """List the scan counts: pull requests scanned, what was ignored, what recurred."""
    ignored = (
        f"{count_noun(reading.ignored_author_count, 'comment')} from authors with no "
        f"relationship to the repository, "
        f"{count_noun(reading.environment_noise_count, 'CI failure')} classified as "
        "environment noise"
    )

    return "\n".join(
        [
            (
                f"- Pull requests scanned: {reading.scanned_pull_request_count} "
                f"({render_commented_count(reading)} with comments)"
            ),
            f"- Ignored: {ignored}",
            f"- Recurring problems found: {reading.recurring_group_count}",
        ]
    )


def select_described_findings(body_input: BodyInput, reading: Reading) -> tuple[Finding, ...]:
    """Pick the comments to name: the ones the change used, else the most important read."""
    if body_input.group is not None:
        return rank_findings(body_input.group.findings)

    return rank_findings(reading.findings)


def render_comments_considered(body_input: BodyInput, reading: Reading) -> str:
    """List the comments behind this change, the most important first, in a collapsed list."""
    selected = select_described_findings(body_input, reading)
    lines = render_finding_lines(selected, body_input.repository, DESCRIPTION_COMMENTS_MAX_COUNT)

    if body_input.group is not None:
        summary = f"Comments used for this change ({len(selected)})"
    else:
        shown_count = min(len(selected), DESCRIPTION_COMMENTS_MAX_COUNT)
        summary = f"Most important comments read ({shown_count} of {len(reading.findings)})"

    return "\n".join(["<details>", f"<summary>{summary}</summary>", "", *lines, "", "</details>"])


def render_reading(body_input: BodyInput) -> str | None:
    """Render what Antibody read, from pipeline counts only, or None when no data was given."""
    reading = body_input.reading

    if reading is None:
        return None

    parts = [
        f"{render_intro(reading)} {render_outcome(reading)}",
        render_source_table(reading),
        render_facts(reading),
    ]

    if reading.findings:
        parts.append(render_comments_considered(body_input, reading))

    return "\n\n".join(parts)
