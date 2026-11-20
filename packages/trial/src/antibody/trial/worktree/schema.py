from pathlib import Path

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.trial.worktree.patterns import COMMIT_SHA_PATTERN


class WorktreeRequest(ContractModel):
    repository_directory: Path
    workspace_directory: Path
    worktree_directory: Path
    commit_sha: str = Field(pattern=COMMIT_SHA_PATTERN)
