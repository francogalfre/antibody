MODEL_BEHAVIOR_REASON = "The model could not produce a valid result."
FORBIDDEN_PATH_DROP_REASON = "The patch touches a path outside the write allowlist."
TIER_MISMATCH_DROP_REASON = "The patch risk tier does not match the tier of its files."
BUDGET_BEFORE_REVIEW_REASON = "The budget ran out before the review."
UNREVISABLE_REASONS = frozenset({BUDGET_BEFORE_REVIEW_REASON, MODEL_BEHAVIOR_REASON})
