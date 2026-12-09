from pydantic import BaseModel, ConfigDict

from antibody.github.publish.schema import FileChange


class DryRunDocument(BaseModel):
    model_config = ConfigDict(frozen=True)

    title: str
    body: str
    files: tuple[FileChange, ...]
    unpublished_reasons: tuple[str, ...] = ()
