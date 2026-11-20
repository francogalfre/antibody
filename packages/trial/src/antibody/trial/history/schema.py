from pathlib import Path

from pydantic import Field

from antibody.contracts.base.model import ContractModel


class CoChangePair(ContractModel):
    first_path: str
    second_path: str
    commit_count: int = Field(ge=1)


class HistoryRequest(ContractModel):
    repository_directory: Path
    focus_paths: tuple[str, ...] = ()
