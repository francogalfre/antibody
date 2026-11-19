from pathlib import Path
from typing import Protocol

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.enums import TrialAgent
from antibody.contracts.trial.schema import JudgeVerdict
from antibody.trial.agent.schema import CodingAgentReport
from antibody.trial.worktree.patterns import COMMIT_SHA_PATTERN


class TrialRequest(ContractModel):
    group_fingerprint: str
    agent: TrialAgent
    task_pull_request_number: int = Field(ge=1)
    task_title: str
    task_description: str
    repository_directory: Path
    workspace_directory: Path
    base_commit_sha: str = Field(pattern=COMMIT_SHA_PATTERN)
    patch: Patch
    credential_environment: dict[str, str] = Field(default_factory=dict)


class RunToJudge(ContractModel):
    worktree_directory: Path
    is_patch_applied: bool
    agent_report: CodingAgentReport


class TrialJudge(Protocol):
    async def judge_run(self, run: RunToJudge) -> JudgeVerdict:
        """Decide whether the problem came back in one coding agent run."""
        ...
