from collections.abc import Iterable
from typing import Protocol


class YamlLoader(Protocol):
    def load_all(self, stream: str) -> Iterable[object]:
        """Parse every document of a YAML text."""
        ...
