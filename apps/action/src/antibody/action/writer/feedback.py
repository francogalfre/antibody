from antibody.action.writer.schema import BodyInput

FEEDBACK_TEXT = "Tell Antibody what you think of this run: [send feedback]({url})."


def render_feedback(body_input: BodyInput) -> str:
    """Link to the dashboard page where people send feedback on this repository's runs."""
    return FEEDBACK_TEXT.format(url=body_input.feedback_url)
