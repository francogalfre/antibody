from collections.abc import Sequence
from typing import Protocol, Self

from pydantic import BaseModel, ConfigDict

from antibody.contracts.group.schema import Group


class NoiseSplit(BaseModel):
    model_config = ConfigDict(frozen=True)

    kept: tuple[Group, ...]
    noise: tuple[Group, ...]


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Turn each text into a vector, in the same order."""
        ...


class LabelArray(Protocol):
    def tolist(self) -> list[int]:
        """Return the labels as a plain list."""
        ...


class ClusterModel(Protocol):
    def set_params(self, **parameters: float | str | None) -> Self:
        """Set the model parameters."""
        ...

    def fit_predict(self, vectors: list[list[float]], /) -> LabelArray:
        """Cluster the vectors and return one label per vector."""
        ...
