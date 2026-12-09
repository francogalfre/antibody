from antibody.action.writer.feedback import render_feedback
from antibody.action.writer.limits import (
    AGENT_BEHAVIOR_HEADING,
    NEXT_STEPS_TEXT,
    TITLE_MAX_LENGTH,
    TITLE_PREFIX,
)
from antibody.action.writer.neutralize import neutralize_text
from antibody.action.writer.reading import render_reading
from antibody.action.writer.schema import BodyInput
from antibody.action.writer.sections import (
    render_agent_behavior,
    render_changes,
    render_footer,
    render_not_fixed,
    render_risk,
    render_seen,
    render_sentence,
    render_tests,
)
from antibody.action.writer.truncate import truncate_at_word_boundary
from antibody.action.writer.unaddressed import render_unaddressed
from antibody.action.writer.why import render_why
from antibody.ai.shared.safety.dash import remove_em_dashes
from antibody.contracts.patch.schema import Patch


def build_pull_request_title(patch: Patch, repository: str) -> str:
    """Build `Antibody: <what the change prevents>`, within the title limit."""
    title = remove_em_dashes(neutralize_text(f"{TITLE_PREFIX}{patch.title}", repository))

    return truncate_at_word_boundary(title, TITLE_MAX_LENGTH)


def render_pull_request_body(body_input: BodyInput) -> str:
    """Render the pull request body from structured data, with no model involved."""
    reading = render_reading(body_input)
    agent_behavior = render_agent_behavior(body_input)

    sections = [
        f"## 💡 In one sentence\n\n{render_sentence(body_input)}",
        *([f"{AGENT_BEHAVIOR_HEADING}\n\n{agent_behavior}"] if agent_behavior else []),
        *([f"## 🔎 What Antibody read\n\n{reading}"] if reading else []),
        *([f"## 📋 Comments not addressed\n\n{render_unaddressed(body_input)}"] if reading else []),
        f"## 👀 What we saw\n\n{render_seen(body_input)}",
        f"## 🛠️ What changes\n\n{render_changes(body_input)}",
        f"## 🧠 Why this fix\n\n{render_why(body_input)}",
        f"## 🧪 How we tested it\n\n{render_tests(body_input)}",
        f"## 🚧 Not fixed and why\n\n{render_not_fixed(body_input)}",
        f"## 🚀 Next steps\n\n{NEXT_STEPS_TEXT}",
        *([f"## 💬 Feedback\n\n{render_feedback(body_input)}"] if body_input.feedback_url else []),
        f"## ⚠️ Risk\n\n{render_risk(body_input)}",
        render_footer(),
    ]

    return remove_em_dashes("\n\n".join(sections) + "\n")
