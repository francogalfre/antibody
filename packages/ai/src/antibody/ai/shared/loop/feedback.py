from antibody.ai.shared.safety.block import escape_untrusted_text


def render_revision_feedback(reasons: tuple[str, ...]) -> str:
    """Render the reviewer rejection as the message that asks for one revision.

    Args:
        reasons: Why the reviewer rejected the patch.

    Returns:
        Text asking the engineer to fix exactly those problems.
    """
    reason_lines = [f"- {escape_untrusted_text(reason)}" for reason in reasons]

    return "\n".join(
        [
            "The reviewer rejected your patch. Fix these problems and submit again:",
            *reason_lines,
        ]
    )
