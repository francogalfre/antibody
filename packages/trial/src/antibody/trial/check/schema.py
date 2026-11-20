from pathlib import Path

from antibody.contracts.base.model import ContractModel


class CheckRequest(ContractModel):
    command: str
    worktree_directory: Path
