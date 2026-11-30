from dataclasses import dataclass


@dataclass(frozen=True)
class HarnessChunk:
    path: str
    text: str
    is_enforced: bool
