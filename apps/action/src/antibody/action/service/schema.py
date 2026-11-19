from pydantic import BaseModel, ConfigDict, Field, SecretStr

from antibody.contracts.base.patterns import REPOSITORY_PATTERN


class DiagnosisRequest(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    repository: str = Field(pattern=REPOSITORY_PATTERN)
    installation_token: SecretStr = Field(alias="installationToken", min_length=1)
