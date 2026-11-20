from enum import StrEnum


class GroupOutcomeKind(StrEnum):
    PATCH_READY = "patch_ready"
    NO_CHANGE_NEEDED = "no_change_needed"
    DROPPED = "dropped"
    BUDGET_EXCEEDED = "budget_exceeded"
    SKIPPED_UNCHANGED = "skipped_unchanged"
    SKIPPED_OPEN_LIMIT = "skipped_open_limit"
