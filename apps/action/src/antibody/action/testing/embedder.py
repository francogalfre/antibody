from collections.abc import Sequence


class ConstantEmbedder:
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Give every text the same vector, so all findings fall in one group."""
        return [[1.0, 0.0] for _ in texts]
