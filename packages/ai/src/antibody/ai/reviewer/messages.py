APPROVAL_REASON = "Every review question was answered yes."
OVERALL_REJECTION_REASON = "The reviewer decided the patch should not ship."
ADDRESSES_GROUP_REASON = "The patch does not address the problem in the evidence."
STRONGEST_RUNG_REASON = "A stronger rung of the guardrail ladder would work: use it."
SMALLEST_CHANGE_REASON = "The patch is larger than the fix needs: reduce it."
CONSISTENT_REASON = "The patch repeats or contradicts the existing harness or the memory."
CAUSE_REASON = "The rung of the patch does not fit why agents keep failing: change the rung."
TESTABLE_REASON = "At least one rule is vague: make every rule specific and testable."
REVIEW_RETRY_NUDGE = (
    "Your last reply was not a valid verdict. Answer again with the verdict fields only, "
    "with no extra reasoning."
)
