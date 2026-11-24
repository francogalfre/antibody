from antibody.action.writer.limits import TITLE_MAX_LENGTH, TITLE_PREFIX
from antibody.action.writer.neutralize import neutralize_text
from antibody.action.writer.schema import BodyInput
from antibody.action.writer.sections import (
    render_changes,
    render_evidence,
    render_footer,
    render_not_fixed,
    render_risk,
    render_sentence,
    render_tests,
)
from antibody.contracts.patch.schema import Patch


def build_pull_request_title(patch: Patch, repository: str) -> str:
    """Build `Antibody: <what the change prevents>`, within the title limit."""
    title = neutralize_text(f"{TITLE_PREFIX}{patch.title}", repository)

    return title[:TITLE_MAX_LENGTH].rstrip()


def render_reasoning(patch: Patch, repository: str) -> str:
    """Render the reasoning in a collapsible section."""
    reasoning = neutralize_text(patch.reasoning, repository)

    return f"<details><summary>Why this fix</summary>\n\n{reasoning}\n\n</details>"


def render_pull_request_body(body_input: BodyInput) -> str:
    """Render the pull request body from structured data, with no model involved."""
    patch = body_input.patch
    not_fixed = render_not_fixed(body_input)
    not_fixed_sections = [f"## Not fixed and why\n\n{not_fixed}"] if not_fixed else []
    sections = [
        render_sentence(body_input),
        f"## What we saw\n\n{render_evidence(body_input)}",
        f"## What changes\n\n{render_changes(body_input)}",
        *not_fixed_sections,
        render_reasoning(patch, body_input.repository),
        f"## How we tested it\n\n{render_tests(body_input)}",
        f"## Risk\n\n{render_risk(body_input)}",
        render_footer(body_input),
    ]

    return "\n\n".join(sections) + "\n"
