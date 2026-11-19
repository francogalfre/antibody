from antibody.agent.budget.schema import ModelPrices
from antibody.agent.errors.exceptions import UnknownModelPriceError
from antibody.agent.preset.prices import MODEL_PRICES


def look_up_model_prices(model_id: str) -> ModelPrices:
    """Find the dollars per million tokens of a model.

    Args:
        model_id: Model id in vendor/model form, as the presets file writes it.

    Returns:
        The prices of that model.

    Raises:
        UnknownModelPriceError: When the model has no price, so no budget can be kept for it.
    """
    prices = MODEL_PRICES.get(model_id)

    if prices is None:
        raise UnknownModelPriceError(model_id)

    return prices
