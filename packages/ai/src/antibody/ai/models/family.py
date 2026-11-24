FAMILY_BY_VENDOR: dict[str, str] = {
    "z-ai": "glm",
    "zai": "glm",
    "moonshotai": "kimi",
    "x-ai": "grok",
    "xai": "grok",
    "spacexai": "grok",
    "alibaba": "qwen",
}


def extract_model_family(model_id: str) -> str:
    """Name the model family behind a model id, so reviewer and engineer can differ.

    Args:
        model_id: Model id in vendor/model form.

    Returns:
        The family: deepseek, glm, qwen, kimi, grok, minimax, anthropic, openai and so on.
    """
    vendor = model_id.split("/", 1)[0]

    return FAMILY_BY_VENDOR.get(vendor, vendor)
