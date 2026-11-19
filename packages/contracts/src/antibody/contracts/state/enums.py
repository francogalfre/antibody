from enum import StrEnum


class AntibodyEffect(StrEnum):
    PENDING = "pending"
    EFFECTIVE = "effective"
    INEFFECTIVE = "ineffective"
