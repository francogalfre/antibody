"""Base model for every contract: immutable and strict about unknown fields."""

from pydantic import BaseModel, ConfigDict


class ContractModel(BaseModel):
    """Immutable model that rejects unknown fields."""

    model_config = ConfigDict(frozen=True, extra="forbid")
