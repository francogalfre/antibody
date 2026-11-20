def extract_model_family(model_id: str) -> str:
    """Name the vendor of a model id.

    Args:
        model_id: Model id in vendor/model form.

    Returns:
        The vendor part, such as anthropic or openai.
    """
    return model_id.split("/", 1)[0]
