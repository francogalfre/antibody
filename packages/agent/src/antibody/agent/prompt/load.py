from pathlib import Path

from antibody.agent.preset.enums import AgentRole

PROMPT_DIRECTORY = Path(__file__).parent


def load_role_prompt(role: AgentRole) -> str:
    """Read the instructions of one role.

    Args:
        role: The role whose prompt to read.

    Returns:
        The text of the role's markdown file.
    """
    return (PROMPT_DIRECTORY / f"{role.value}.md").read_text(encoding="utf-8")
