from pathlib import Path

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.trial.enums import TrialAgent
from antibody.trial.agent.limits import TASK_DESCRIPTION_MAX_LENGTH, TASK_TITLE_MAX_LENGTH


class CodingAgentRequest(ContractModel):
    agent: TrialAgent
    task_title: str = Field(max_length=TASK_TITLE_MAX_LENGTH)
    task_description: str = Field(max_length=TASK_DESCRIPTION_MAX_LENGTH)
    worktree_directory: Path
    credential_environment: dict[str, str] = Field(default_factory=dict)


class CodingAgentReport(ContractModel):
    is_completed: bool
    output_excerpt: str
