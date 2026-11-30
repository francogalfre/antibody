MODEL_BEHAVIOR_REASON = "The model could not produce a valid result."
FORBIDDEN_PATH_DROP_REASON = "The patch touches a path outside the write allowlist."
TIER_MISMATCH_DROP_REASON = "The patch risk tier does not match the tier of its files."
BUDGET_BEFORE_REVIEW_REASON = "The budget ran out before the review."
MEMORY_EMPTIED_DROP_REASON = (
    "The patch deletes or empties memory sections that have lines. "
    "Edit memory one section at a time and keep what is there."
)
TIME_EXPIRED_REASON = "The time limit of the run passed before the engineer finished."
TIME_EXPIRED_UNREVIEWED_REASON = (
    "The time limit of the run passed before the review. The patch was not reviewed."
)
UNREVISABLE_REASONS = frozenset(
    {
        BUDGET_BEFORE_REVIEW_REASON,
        MODEL_BEHAVIOR_REASON,
        TIME_EXPIRED_REASON,
        TIME_EXPIRED_UNREVIEWED_REASON,
    }
)
