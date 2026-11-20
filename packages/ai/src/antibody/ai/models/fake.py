from collections.abc import Mapping

from pydantic_ai.exceptions import ModelAPIError
from pydantic_ai.models.decision import (
    DecisionAnswer,
    DecisionModel,
    DecisionModelSettings,
    DecisionRequest,
    DecisionResponse,
    NoulAnswer,
)

SCRIPTED_MODEL_NAME = "scripted-decision"
SCRIPTED_SYSTEM_NAME = "scripted"
CERTAIN_YES_PROBABILITY = 1.0


class ScriptedDecisionModel(DecisionModel[None]):
    def __init__(self, probabilities: Mapping[str, float], *, is_unavailable: bool = False) -> None:
        super().__init__()
        self.probabilities = probabilities
        self.is_unavailable = is_unavailable
        self.requests: list[DecisionRequest] = []
        self.received_settings: list[DecisionModelSettings] = []

    @property
    def model_name(self) -> str:
        """Name the scripted model."""
        return SCRIPTED_MODEL_NAME

    @property
    def system(self) -> str:
        """Name the scripted provider."""
        return SCRIPTED_SYSTEM_NAME

    @property
    def base_url(self) -> str | None:
        """Tell that the scripted model has no service."""
        return None

    async def decide(
        self, request: DecisionRequest, model_settings: DecisionModelSettings
    ) -> DecisionResponse:
        """Answer every yes or no question with its scripted probability, or fail like a service.

        Args:
            request: The questions and the state the agent sent.
            model_settings: The settings of the run, kept for tests to read.

        Returns:
            One yes or no answer per question. Questions without a script are certain yes.

        Raises:
            ModelAPIError: When the model is scripted as unavailable.
        """
        self.requests.append(request)
        self.received_settings.append(model_settings)

        if self.is_unavailable:
            raise ModelAPIError(SCRIPTED_MODEL_NAME, "The scripted service is down.")

        answers: dict[str, DecisionAnswer] = {
            name: NoulAnswer(noul=self.probabilities.get(name, CERTAIN_YES_PROBABILITY))
            for name in request.questions
        }

        return DecisionResponse(answers=answers, model_name=SCRIPTED_MODEL_NAME)
