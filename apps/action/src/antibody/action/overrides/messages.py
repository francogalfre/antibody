INVALID_MODEL_NAME_MESSAGE = (
    "{name!r} is not a model name. "
    "Use provider:name, for example openrouter:anthropic/claude-haiku-5.5."
)
DECISION_PREFIX_MESSAGE = "The decision model must start with {prefix}:."
INVALID_PLANS_MESSAGE = "ANTIBODY_MODEL_PLANS is invalid. {details}"
UNPRICED_PLAN_MODEL_MESSAGE = (
    "Plan {plan_name!r} uses {model_id!r}, which has no price. Add the model to prices.py "
    "or choose another model, because the budget needs a price."
)
SAME_FAMILY_PLAN_MESSAGE = (
    "Plan {plan_name!r} uses the same model family for the engineer and the reviewer. "
    "The reviewer must come from another family."
)
UNKNOWN_PLAN_MESSAGE = (
    "Plan {plan_name!r} is not defined. Defined plans: {defined_names}. "
    "Set ANTIBODY_MODEL_PRESET to one of them."
)
