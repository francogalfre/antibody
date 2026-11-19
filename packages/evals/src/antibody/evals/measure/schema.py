from pydantic import Field

from antibody.contracts.base.model import ContractModel

type FindingPair = tuple[str, str]


class PairScore(ContractModel):
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    predicted_pair_count: int = Field(ge=0)
    expected_pair_count: int = Field(ge=0)
    correct_pair_count: int = Field(ge=0)
