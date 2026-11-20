from collections.abc import Sequence

from fastembed import TextEmbedding

from antibody.sources.grouping.limits import EMBEDDING_MODEL_NAME


class FastEmbedEmbedder:
    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME) -> None:
        self._model = TextEmbedding(model_name=model_name)

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Embed texts locally with an ONNX model. The first use downloads the model.

        Args:
            texts: The texts to embed.

        Returns:
            One vector per text, in the same order.
        """
        return [vector.tolist() for vector in self._model.embed(list(texts))]
