from dataclasses import dataclass

from antibody.contracts.patch.enums import GuardrailRung


@dataclass(frozen=True)
class CauseRule:
    allowed_rungs: frozenset[GuardrailRung]
    contradiction_reason: str
