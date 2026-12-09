from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, SecretStr


class StepEnvironment(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", populate_by_name=True)

    repository: str = Field(default="", alias="GITHUB_REPOSITORY")
    workspace_directory: Path = Field(default=Path(), alias="GITHUB_WORKSPACE")
    github_token: SecretStr = Field(default=SecretStr(""), alias="GITHUB_TOKEN")
    model_key: SecretStr = Field(default=SecretStr(""), alias="ANTIBODY_MODEL_KEY")
    decision_key: SecretStr = Field(default=SecretStr(""), alias="ANTIBODY_DECISION_KEY")
    coding_agent_token: SecretStr = Field(
        default=SecretStr(""), alias="ANTIBODY_CODING_AGENT_TOKEN"
    )
    context7_key: SecretStr = Field(default=SecretStr(""), alias="ANTIBODY_CONTEXT7_KEY")
    app_id: str = Field(default="", alias="ANTIBODY_APP_ID")
    app_private_key_path: str = Field(default="", alias="ANTIBODY_APP_PRIVATE_KEY_PATH")
    output_path: str = Field(default="", alias="GITHUB_OUTPUT")
    api_url: str = Field(default="", alias="ANTIBODY_API_URL")
    oidc_request_url: str = Field(default="", alias="ACTIONS_ID_TOKEN_REQUEST_URL")
    oidc_request_token: SecretStr = Field(
        default=SecretStr(""), alias="ACTIONS_ID_TOKEN_REQUEST_TOKEN"
    )
