"""Models for files of the repository's AI harness."""

from enum import StrEnum

from antibody.contracts.base.model import ContractModel


class HarnessFileKind(StrEnum):
    """The role a harness file plays."""

    AGENTS_INSTRUCTIONS = "agents_instructions"
    CLAUDE_INSTRUCTIONS = "claude_instructions"
    CLAUDE_RULE = "claude_rule"
    SKILL = "skill"
    CURSOR_RULE = "cursor_rule"
    COPILOT_INSTRUCTIONS = "copilot_instructions"
    REVIEWER_CONFIGURATION = "reviewer_configuration"
    MEMORY = "memory"


class HarnessFile(ContractModel):
    """A harness file read from the repository."""

    path: str
    kind: HarnessFileKind
    content: str
