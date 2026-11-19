from typing import Protocol

from pydantic import JsonValue


class YamlLoader(Protocol):
    def load(self, stream: str) -> JsonValue:
        """Parse YAML text into plain Python values."""
        ...
