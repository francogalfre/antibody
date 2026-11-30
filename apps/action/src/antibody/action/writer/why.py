from antibody.action.writer.limits import NOTES_MAX_CHARACTERS
from antibody.action.writer.names import CAUSE_DESCRIPTIONS, RUNG_DESCRIPTIONS
from antibody.action.writer.neutralize import neutralize_text
from antibody.action.writer.reasoning import split_reasoning
from antibody.action.writer.schema import BodyInput


def render_chosen_fix(body_input: BodyInput, first_sentence: str) -> str:
    """Name the rung in plain words, then the engineer's one-sentence reason for it."""
    description = f"{RUNG_DESCRIPTIONS[body_input.patch.rung]}."

    if not first_sentence:
        return description

    return f"{description} {neutralize_text(first_sentence, body_input.repository)}"


def render_alternatives(body_input: BodyInput, alternatives: tuple[str, ...]) -> str:
    """List the rejected options, one bullet each."""
    return "\n".join(
        f"  - {neutralize_text(alternative, body_input.repository)}" for alternative in alternatives
    )


def render_notes(body_input: BodyInput, notes: tuple[str, ...]) -> str:
    """Join the leftover sentences into one short paragraph."""
    text = neutralize_text(" ".join(notes), body_input.repository)

    return text[:NOTES_MAX_CHARACTERS].rstrip()


def render_why(body_input: BodyInput) -> str:
    """Render the three labeled lines of the fix, plus a short notes paragraph when needed."""
    patch = body_input.patch
    parts = split_reasoning(patch.reasoning, patch.summary)

    lines = [
        f"- **Chosen fix:** {render_chosen_fix(body_input, parts.first_sentence)}",
        f"- **Why agents got this wrong:** {CAUSE_DESCRIPTIONS[patch.failure_cause]}",
    ]

    if parts.alternatives:
        lines.append("- **Alternatives not chosen:**")
        lines.append(render_alternatives(body_input, parts.alternatives))

    if parts.notes:
        lines.extend(["", render_notes(body_input, parts.notes)])

    return "\n".join(lines)
