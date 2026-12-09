from pydantic import BaseModel, ConfigDict, Field, field_validator

from antibody.action.overrides.messages import (
    DECISION_PREFIX_MESSAGE,
    INVALID_MODEL_NAME_MESSAGE,
)
from antibody.ai.shared.models.exceptions import InvalidModelNameError
from antibody.ai.shared.models.parse import parse_model_name
from antibody.ai.shared.models.providers import DECISION_MODEL_PREFIX, DEFAULT_DECISION_MODEL
from antibody.contracts.configuration.defaults import (
    MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN,
    MINIMUM_BUDGET_IN_DOLLARS_PER_RUN,
)
from antibody.contracts.configuration.enums import ModelProvider


class EnvironmentOverrides(BaseModel):
    model_config = ConfigDict(
        frozen=True, extra="ignore", populate_by_name=True, protected_namespaces=()
    )

    model_provider: ModelProvider | None = Field(default=None, alias="ANTIBODY_MODEL_PROVIDER")
    model_preset: str | None = Field(default=None, alias="ANTIBODY_MODEL_PRESET")
    model_plans: str | None = Field(default=None, alias="ANTIBODY_MODEL_PLANS")
    reader_model: str | None = Field(default=None, alias="ANTIBODY_READER_MODEL")
    engineer_model: str | None = Field(default=None, alias="ANTIBODY_ENGINEER_MODEL")
    light_engineer_model: str | None = Field(default=None, alias="ANTIBODY_LIGHT_ENGINEER_MODEL")
    reviewer_model: str | None = Field(default=None, alias="ANTIBODY_REVIEWER_MODEL")
    decision_model: str = Field(default=DEFAULT_DECISION_MODEL, alias="ANTIBODY_DECISION_MODEL")
    budget_in_dollars_per_run: float | None = Field(
        default=None,
        alias="ANTIBODY_BUDGET_IN_DOLLARS",
        ge=MINIMUM_BUDGET_IN_DOLLARS_PER_RUN,
        le=MAXIMUM_BUDGET_IN_DOLLARS_PER_RUN,
    )

    @field_validator(
        "model_provider",
        "model_preset",
        "model_plans",
        "budget_in_dollars_per_run",
        "reader_model",
        "engineer_model",
        "light_engineer_model",
        "reviewer_model",
        mode="before",
    )
    @classmethod
    def treat_blank_as_unset(cls, value: str | None) -> str | None:
        """Read an empty variable, such as an unset workflow variable, as not set.

        Args:
            value: The raw text of the variable.

        Returns:
            None for blank text, otherwise the text.
        """
        return value or None

    @field_validator("decision_model", mode="before")
    @classmethod
    def treat_blank_decision_model_as_default(cls, value: str | None) -> str:
        """Read an empty decision model variable as the default decision model.

        Args:
            value: The raw text of the variable.

        Returns:
            The default decision model for blank text, otherwise the text.
        """
        return value or DEFAULT_DECISION_MODEL

    @field_validator(
        "reader_model",
        "engineer_model",
        "light_engineer_model",
        "reviewer_model",
        "decision_model",
    )
    @classmethod
    def require_valid_model_name(cls, value: str | None) -> str | None:
        """Require a provider prefix and a non-empty model name.

        Args:
            value: The model name, or None when not set.

        Returns:
            The same name.

        Raises:
            ValueError: When the prefix or the name is missing.
        """
        if value is None:
            return None

        try:
            parse_model_name(value)

        except InvalidModelNameError as error:
            raise ValueError(INVALID_MODEL_NAME_MESSAGE.format(name=value)) from error

        return value

    @field_validator("decision_model")
    @classmethod
    def require_decision_prefix(cls, value: str) -> str:
        """Require the decision model to come from the decision provider.

        Args:
            value: The decision model name.

        Returns:
            The same name.

        Raises:
            ValueError: When the prefix is not the decision provider.
        """
        if parse_model_name(value).prefix != DECISION_MODEL_PREFIX:
            raise ValueError(DECISION_PREFIX_MESSAGE.format(prefix=DECISION_MODEL_PREFIX))

        return value
