from pathlib import Path

from pydantic_ai.capabilities import Capability

from antibody.ai.engineer.schema import EngineerDependencies
from antibody.ai.engineer.skills.descriptions import SKILL_DESCRIPTIONS

SKILL_DIRECTORY = Path(__file__).parent


def build_skill_capability(skill_name: str) -> Capability[EngineerDependencies]:
    """Build one playbook as a capability the model loads on demand.

    Args:
        skill_name: The one-word name of a markdown file in this folder.

    Returns:
        A deferred capability whose instructions are the playbook.
    """
    playbook = (SKILL_DIRECTORY / f"{skill_name}.md").read_text(encoding="utf-8")

    return Capability[EngineerDependencies](
        id=skill_name,
        description=SKILL_DESCRIPTIONS[skill_name],
        instructions=playbook,
        defer_loading=True,
    )


def load_skill_capabilities() -> tuple[Capability[EngineerDependencies], ...]:
    """Build every engineer playbook as a deferred capability.

    Returns:
        One capability per skill, in the order of the descriptions.
    """
    return tuple(build_skill_capability(name) for name in SKILL_DESCRIPTIONS)
