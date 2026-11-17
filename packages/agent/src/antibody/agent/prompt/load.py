from pathlib import Path

from antibody.agent.prompt.files import CRITIC_PROMPT_FILE_NAME, PROPOSER_PROMPT_FILE_NAME

PROMPT_DIRECTORY = Path(__file__).parent


def load_proposer_prompt() -> str:
    """Read the write rules the proposing agent follows.

    Returns:
        The text of prompt.md.
    """
    return (PROMPT_DIRECTORY / PROPOSER_PROMPT_FILE_NAME).read_text(encoding="utf-8")


def load_critic_prompt() -> str:
    """Read the review checklist the critic follows.

    Returns:
        The text of critic.md.
    """
    return (PROMPT_DIRECTORY / CRITIC_PROMPT_FILE_NAME).read_text(encoding="utf-8")
