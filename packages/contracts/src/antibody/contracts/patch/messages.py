DELETE_WITH_CONTENT_MESSAGE = "A delete action must not carry content."
WRITE_WITHOUT_CONTENT_MESSAGE = "A create or replace action must carry content."
PATCH_WITHOUT_EVIDENCE_MESSAGE = "A patch must cite evidence urls or audit checks."
IMPROVEMENT_WITHOUT_GROUP_MESSAGE = "An improvement patch must name its group fingerprint."
UNSAFE_CHARACTER_MESSAGE = (
    "Text must not contain control, newline, bidirectional or zero-width characters."
)
NEVER_TIER_PATCH_MESSAGE = "A patch can never carry the never tier."
REPORT_ONLY_TIER_PATCH_MESSAGE = "Report only items are notes, never files of a patch."
